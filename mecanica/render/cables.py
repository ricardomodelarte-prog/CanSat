"""Trazado automático de los cables (tabla-de-cables.csv) y de los puentes (cableado.csv).

Busca con A* un camino por el hueco libre entre los terminales de cada cable y luego lo suaviza.
Atravesar una pieza no está prohibido sino muy penalizado: si un cable no tiene hueco, pasa por
donde menos molesta y comprobar.py lo denuncia. Así ningún cable desaparece del dibujo.
"""
import csv
import hashlib
import heapq
import math
import re
import time
from concurrent.futures import ThreadPoolExecutor

import numba as nb
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, map_coordinates
from scipy.spatial import cKDTree

import piezas as pz
from componentes import H, PASO, RAIZ, W, barrido, curva, uv

VOX = 0.5
O = np.array([-34.0, -34.0, 2.0])
DIM = (136, 136, 232)
PESO = 3.0   # >1: A* más rápido a cambio de caminos algo menos cortos


def leer_tabla_cables():
    return list(csv.DictReader((pz.AQUI / "datos-14-piezas/tabla-de-cables.csv").open(encoding="utf-8-sig"), delimiter=";"))


def leer_puentes():
    return [f for f in csv.DictReader((pz.AQUI / "datos-14-piezas/cableado.csv").open(encoding="utf-8-sig"), delimiter=";")
            if f["dibujo"] == "cansat" and f["tipo"] == "puente"]


def pata(txt):
    """'U4.15 (placa A, VIN)' -> 'U4.15'."""
    return "U10.malla" if txt.startswith("malla de cobre") else re.match(r"[A-Z]+\d+\.\d+", txt)[0]


def rasterizar(solidos):
    vol = np.zeros(DIM, bool)
    k = 4
    for m in solidos:
        x0, y0, z0, x1, y1, z1 = m.bounding_box()
        for iz in range(max(0, int((z0 - O[2]) / VOX)), min(DIM[2], int((z1 - O[2]) / VOX) + 1)):
            for dz in ((.12, .37) if z1 - z0 < 4 else (.25,)):
                z = O[2] + iz * VOX + dz
                if not z0 < z < z1:
                    continue
                pol = m.slice(z).to_polygons()
                if not pol:
                    continue
                im = Image.new("1", (DIM[0], DIM[1]))
                d = ImageDraw.Draw(im)
                ar = [0.5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]) for p in pol]
                for i in np.argsort([-abs(a) for a in ar]):
                    q = (pol[i] - O[:2]) / VOX - .5
                    d.polygon([tuple(x) for x in q], fill=1 if ar[i] > 0 else 0)
                vol[:, :, iz] |= np.array(im, bool).T
    return vol


@nb.njit(cache=True, nogil=True)
def _astar(cost, src, scost, dst, dcost):
    nx, ny, nz = cost.shape
    N = nx * ny * nz
    g = np.full(N, np.float32(1e30))
    prev = np.full(N, np.int8(-1))
    fin = np.full(N, np.float32(-1))
    cerrado = np.zeros(N, np.bool_)
    lo = np.array([10 ** 6] * 3)
    hi = np.array([-1] * 3)
    for i in range(len(dst)):
        fin[(dst[i, 0] * ny + dst[i, 1]) * nz + dst[i, 2]] = dcost[i]
        for a in range(3):
            lo[a] = min(lo[a], dst[i, a])
            hi[a] = max(hi[a], dst[i, a])
    D = [(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) if (i, j, k) != (0, 0, 0)]
    h = [(np.float32(0), np.float32(0), 0)]
    h.pop()
    for i in range(len(src)):
        n = (src[i, 0] * ny + src[i, 1]) * nz + src[i, 2]
        g[n] = scost[i]
        heapq.heappush(h, (np.float32(scost[i]), np.float32(scost[i]), n))
    best, bn = 1e30, -1
    while h:
        f, gg, n = heapq.heappop(h)
        if f >= best:
            break
        if gg > g[n] or cerrado[n]:
            continue
        cerrado[n] = True
        if fin[n] >= 0 and gg + fin[n] < best:
            best, bn = gg + fin[n], n
            if fin[n] <= 0:
                break
        z = n % nz
        y = (n // nz) % ny
        x = n // (ny * nz)
        for q in range(26):
            i, j, k = D[q]
            a, b, c = x + i, y + j, z + k
            if a < 0 or b < 0 or c < 0 or a >= nx or b >= ny or c >= nz:
                continue
            m = (a * ny + b) * nz + c
            ng = np.float32(gg + math.sqrt(i * i + j * j + k * k) * cost[a, b, c])
            if ng < g[m] and not cerrado[m]:
                g[m] = ng
                prev[m] = q
                dx = max(lo[0] - a, 0, a - hi[0])
                dy = max(lo[1] - b, 0, b - hi[1])
                dz = max(lo[2] - c, 0, c - hi[2])
                heapq.heappush(h, (np.float32(ng + PESO * math.sqrt(dx * dx + dy * dy + dz * dz)), ng, m))
    out = []
    n = bn
    while n >= 0:
        z = n % nz
        y = (n // nz) % ny
        x = n // (ny * nz)
        out.append((x, y, z))
        q = prev[n]
        if q < 0:
            break
        i, j, k = D[q]
        n = ((x - i) * ny + (y - j)) * nz + z - k
    return out


@nb.njit(cache=True)
def _sellar(occ, pts, R, paso, signo):
    """Suma (o quita) a occ cuánto se acercaría otro cable a menos de R de esta línea."""
    nx, ny, nz = occ.shape
    n = int(R / paso) + 1
    tocado = {}
    for t in range(len(pts)):
        cx, cy, cz = pts[t]
        for i in range(int(cx) - n, int(cx) + n + 2):
            for j in range(int(cy) - n, int(cy) + n + 2):
                for k in range(int(cz) - n, int(cz) + n + 2):
                    if 0 <= i < nx and 0 <= j < ny and 0 <= k < nz:
                        d = math.sqrt((i - cx) ** 2 + (j - cy) ** 2 + (k - cz) ** 2) * paso
                        if d < R:
                            m = (i * ny + j) * nz + k
                            v = R - d
                            if m not in tocado or tocado[m] < v:
                                tocado[m] = v
    for m, v in tocado.items():
        occ[m // (ny * nz), (m // nz) % ny, m % nz] += signo * v


@nb.njit(cache=True, nogil=True)
def _coste(r, peso, fuera, dentro, vol, occ, extra):
    c = np.empty(vol.shape, np.float32)
    for i in range(c.shape[0]):
        for j in range(c.shape[1]):
            for k in range(c.shape[2]):
                v = 1 + 14 * max(0., r + .1 - fuera[i, j, k]) + peso * max(0., occ[i, j, k]) + extra[i, j, k]
                if vol[i, j, k]:
                    v += 600 + 100 * dentro[i, j, k]
                c[i, j, k] = v
    return c


class Campo:
    """Rejilla de costes: distancia a las piezas y a los demás cables."""

    def __init__(s, vol, paso, origen):
        s.paso, s.o = paso, np.asarray(origen, float)
        s.fuera = (distance_transform_edt(~vol) * paso - paso / 2).astype(np.float32)
        s.dentro = (distance_transform_edt(vol) * paso).astype(np.float32)
        s.vol = vol
        s.z0, s.z1 = 0, 0
        s.peso = 30.0   # lo que cuesta apretarse contra otro cable; sube en cada vuelta
        s.fijo = []   # columnas de la rejilla con coste impuesto (agujeros de paso)
        s.occ = np.zeros(vol.shape, np.float32)
        s.extra = np.zeros(vol.shape, np.float32)
        s.sdf = np.where(vol, -s.dentro + paso / 2, s.fuera)
        s.grad = np.stack(np.gradient(s.sdf, paso), 0).astype(np.float32)

    def idx(s, p):
        i = np.round((np.asarray(p) - s.o) / s.paso - .5).astype(int)
        return np.clip(i, 0, np.array(s.vol.shape) - 1)

    def mundo(s, i):
        return s.o + (np.asarray(i, float) + .5) * s.paso

    def coste(s, r):
        c = _coste(r, s.peso, s.fuera, s.dentro, s.vol, s.occ, s.extra)
        for x, ys, z in s.fijo:
            c[x, ys, z] = 12 + 30 * np.maximum(s.occ[x, ys, z], 0)
        return c

    def ruta(s, r, src, sc, dst, dc):
        a, b = [np.array([s.idx(p) for p in x]) for x in (src, dst)]
        z0, z1 = max(0, min(a[:, 2].min(), b[:, 2].min(), s.z0) - 1), max(a[:, 2].max(), b[:, 2].max(), s.z1) + 2   # solo la parte de la rejilla que hace falta
        q = _astar(np.ascontiguousarray(s.coste(r)[:, :, z0:z1]), a - (0, 0, z0), np.array(sc, np.float32), b - (0, 0, z0), np.array(dc, np.float32))
        return s.mundo(np.array(q[::-1]) + (0, 0, z0))

    def sella(s, pts, R, signo=1):
        _sellar(s.occ, (np.asarray(pts, float) - s.o) / s.paso - .5, R, s.paso, signo)

    def muestra(s, a, p):
        return map_coordinates(a, ((p - s.o) / s.paso - .5).T, order=1, mode="nearest")


def remuestrea(p, paso=.7):
    p = np.asarray(p, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    n = max(4, int(d[-1] / paso) + 1)
    s = np.linspace(0, d[-1], n)
    return np.column_stack([np.interp(s, d, p[:, i]) for i in range(3)])


def relajar(cs, campo, it=260):
    """Tensa y separa los cables: tensión + repulsión de las piezas + repulsión entre cables."""
    fijo = [c["fijos"] for c in cs]
    cs = [c for c in cs if len(c["pts"]) > sum(c["fijos"]) + 2]
    fijo = [c["fijos"] for c in cs]
    for n in range(it):
        P = np.vstack([c["pts"] for c in cs])
        ide = np.concatenate([np.full(len(c["pts"]), c["ide"]) for c in cs])
        R = np.concatenate([np.full(len(c["pts"]), c["r"]) for c in cs])
        F = np.zeros_like(P)
        a = 0
        for c in cs:
            q = c["pts"]
            b = a + len(q)
            F[a + 1:b - 1] += .42 * (.5 * (q[:-2] + q[2:]) - q[1:-1])
            a = b
        d = campo.muestra(campo.sdf, P)
        G = np.stack([campo.muestra(campo.grad[i], P) for i in range(3)], 1)
        G /= np.maximum(np.linalg.norm(G, axis=1), 1e-3)[:, None]
        F += .55 * np.clip(R + .08 - d, 0, .6)[:, None] * G
        par = cKDTree(P).query_pairs(2 * R.max() + .1, output_type="ndarray")
        par = par[ide[par[:, 0]] != ide[par[:, 1]]]
        v = P[par[:, 0]] - P[par[:, 1]]
        L = np.maximum(np.linalg.norm(v, axis=1), 1e-3)
        e = np.maximum(0, R[par[:, 0]] + R[par[:, 1]] + .06 - L)
        v = v / L[:, None] * (.3 * e)[:, None]
        np.add.at(F, par[:, 0], v)
        np.add.at(F, par[:, 1], -v)
        F = np.clip(F, -.25, .25)
        # cerca de una pieza se puede resbalar por ella, pero no entrar
        hacia = np.minimum(0, (F * G).sum(1)) * (d < R + .15)
        F -= hacia[:, None] * G
        a = 0
        for c, (k0, k1) in zip(cs, fijo):
            b = a + len(c["pts"])
            c["pts"][k0:len(c["pts"]) - k1] += F[a + k0:b - k1]
            a = b
        if n % 40 == 39 and n < it - 45:
            for c, (k0, k1) in zip(cs, fijo):
                m = c["pts"][k0 - 1:len(c["pts"]) - k1 + 1]
                c["pts"] = np.vstack([c["pts"][:k0 - 1], remuestrea(m), c["pts"][len(c["pts"]) - k1 + 1:]])


# ------------------------------------------------------------------ puentes por la cara de soldadura
class Trasera:
    """Rejilla fina pegada a la cara de soldadura de una placa."""
    P = PASO / 10

    def __init__(s, placa, E, P, m):
        s.placa, s.E, s.m, s.fr = placa, E, m, E.marcos[placa]
        s.r = m["puente_d"] / 2
        s.o = np.array([-m["anchoPlaca"] / 2, 0, 0.05])
        s.n = (int(m["anchoPlaca"] / s.P), int(m["altoPlaca"] / s.P), 11)
        g = pz.derivadas(P)
        u, v, d = [s.o[i] + (np.arange(s.n[i]) + .5) * s.P for i in range(3)]
        libre = m["separacionPlacas"] / 2 - m["grosorPlaca"] / 2 - g.oy / 2   # hueco hasta la caja
        x = u if placa == "B" else -u
        s.caja = ((x > P.cajaX - g.ox / 2) & (x < P.cajaX + g.ox / 2))[:, None, None] & (v < g.zLid - g.zSep1)[None, :, None] & (d + s.r > libre)[None, None, :]
        s.pines = {q: uv(*q, m) for q in E.usados[placa]}
        s.u, s.v, s.d = u, v, d
        s.campo = Campo(np.zeros(s.n, bool), s.P, s.o)
        s.campo.extra = np.where(s.caja, 2.0, 0).astype(np.float32)

    def une(s, a, b):
        """Hilo entre los agujeros a y b esquivando las demás soldaduras."""
        c = s.campo.coste(s.r) - 0
        for q, (x, y) in s.pines.items():
            if q in (a, b):
                continue
            i0, j0 = [int(max(0, (w - o) / s.P - 6)) for w, o in zip((x, y), s.o)]
            U, V = np.meshgrid(s.u[i0:i0 + 13], s.v[j0:j0 + 13], indexing="ij")
            dist = np.hypot(U - x, V - y)[:, :, None]
            rad = np.interp(s.d, [0, s.m["soldadura_alto"]], [.85, .35])[None, None, :]
            alto = s.d[None, None, :] < s.m["soldadura_alto"] + s.r
            c[i0:i0 + 13, j0:j0 + 13] += np.where(alto & (dist < rad + s.r + .03), 80, 0)
        pa, pb = [np.array([*uv(*q, s.m), .55]) for q in (a, b)]
        i, j = s.campo.idx(pa), s.campo.idx(pb)
        q = _astar(c.astype(np.float32), i[None], np.zeros(1, np.float32), j[None], np.zeros(1, np.float32))
        L = np.vstack([pa, s.campo.mundo(q[::-1][1:-1]), pb])
        for _ in range(3):   # quitar escalones
            L[1:-1] = .5 * L[1:-1] + .25 * (L[:-2] + L[2:])
        s.campo.sella(L, 2 * s.r + .04)
        gp = s.m["grosorPlaca"]
        return np.array([s.fr((x, y, -gp - z)) for x, y, z in L])


# ------------------------------------------------------------------ todo junto
def candidatos(pin, E, m, ocupados, vecinos=10):
    """Sitios donde se puede soldar un cable a esa patilla: (tipo, punto, dirección, coste, agujero)."""
    out = [(k, np.asarray(p, float), np.asarray(d, float), 0.0, None) for k, p, d in E.term.get(pin, [])]
    ref, i = pin.split(".")
    if ref in E.pos and i.isdigit() and int(i) <= len(E.pos[ref][1]):
        placa, pp, _ = E.pos[ref]
        fr, q = E.marcos[placa], pp[int(i) - 1]
        gp, sol = m["grosorPlaca"], m["soldadura_alto"]
        out.append(("sol", fr((*uv(*q, m), -gp - sol + .1)), fr.dir((0, 0, -1)), 6.0, q))
        if not E.term.get(pin):
            lib = [(math.hypot(c - q[0], f - q[1]), (c, f)) for c in range(W) for f in range(H) if (c, f) not in E.usados[placa] and (placa, c, f) not in ocupados]
            for d, h in sorted(lib)[:vecinos]:
                out.append(("agujero", fr((*uv(*h, m), 0.0)), fr.dir((0, 0, 1)), 2 + 4 * d, h))
    return out


def trazar(P, m, E, impresas, vueltas=4, log=print):
    t0 = time.time()
    g = pz.derivadas(P)
    tras = {k: Trasera(k, E, P, m) for k in "AB"}
    HILOS = 6
    hilos = []
    pines = lambda pin: E.pos[pin.split(".")[0]][1][int(pin.split(".")[1]) - 1]
    def largo(f):
        (a, b), (c, d) = pines(f["de"]), pines(f["a"])
        return math.hypot(a - c, b - d)

    def tanda(k):   # las dos placas son independientes: una por hilo de ejecución
        l = sorted((f for f in todos if f["cable"][0] == k), key=largo)
        return [(f, tras[k].une(pines(f["de"]), pines(f["a"]))) for f in l]

    todos = leer_puentes()
    with ThreadPoolExecutor(2) as ex:
        hechos = [x for l in ex.map(tanda, "AB") for x in l]
    for f in (f for f in todos if f["cable"][0] == "M"):   # puente corto soldado en el propio BME280
        a, b = [np.asarray(E.term[f[x]][0][1]) for x in ("de", "a")]
        s = .35 if f["cable"] == "M01" else 0
        alt = .45 + .55 * (f["cable"] == "M02")
        hechos.append((f, curva([a, a + (alt * .7, 0, -s), (a + b) / 2 + (alt, 0, -.9 - 2 * s), b + (alt * .7, 0, -s), b], 8)))
    for f, pts in hechos:
        hilos.append(dict(id=f["cable"], de=f["de"], a=f["a"], red=f["red"], clase="puente", placa=f["cable"][0], r=m["puente_d"] / 2, pts=pts, color="puente_negro" if f["red"] == "GND" else "puente"))
    log(f"  {len(hilos)} puentes trazados ({time.time() - t0:.0f} s)")

    solidos = [x for x in impresas] + [(p["m"] if p["mat"] != "fr4" else E.marcos[p["ref"][-1]].m(pz.caja(-m["anchoPlaca"] / 2, m["anchoPlaca"] / 2, 0, m["altoPlaca"], -m["grosorPlaca"], 0))) for p in E.partes if p["ref"] not in ("Cuerda del paracaídas", "Mosquetón", "Giratorio")]
    # la rejilla tarda: se guarda y se reutiliza si no ha cambiado nada de lo que la produce
    ficha = hashlib.sha1(repr(sorted(m.items())).encode() + b"".join((pz.AQUI / f).read_bytes() for f in ("piezas.py", "componentes.py", "../cansat_piezas.fs"))
                         + (pz.AQUI / "datos-14-piezas/apendice-a.md").read_bytes()).hexdigest()
    cache = pz.AQUI / "salida" / "rejilla.npz"
    cache.parent.mkdir(exist_ok=True)
    vol = None
    if cache.exists():
        with np.load(cache) as z:
            if str(z["ficha"]) == ficha:
                vol = z["vol"]
    if vol is None:
        vol = rasterizar(solidos)
        np.savez_compressed(cache, vol=vol, ficha=ficha)
    xx, yy = np.meshgrid(*[O[i] + (np.arange(DIM[i]) + .5) * VOX for i in (0, 1)], indexing="ij")
    zz = O[2] + (np.arange(DIM[2]) + .5) * VOX
    vol |= (np.hypot(xx, yy) > g.Ri)[:, :, None] & (zz < g.H)[None, None, :]
    campo = Campo(vol, VOX, O)
    # los cables de baja tensión no bajan al conducto, y nada sale por encima de la tapa salvo la antena
    campo.extra[:, :, zz > g.H] = 40
    log(f"  rejilla lista ({time.time() - t0:.0f} s)")
    campo.z0, campo.z1 = int((g.zSep1 - O[2]) / VOX), int((g.H - O[2]) / VOX)
    # Cruzar una placa: solo por un agujero libre (que habrá que ensanchar), nunca por otro sitio
    libres = {k: [(q, E.marcos[k]((*uv(*q, m), -m["grosorPlaca"] / 2))) for q in ((c, f) for c in range(1, W - 1) for f in range(H)) if q not in E.usados[k]] for k in "AB"}
    yp, gp = m["separacionPlacas"] / 2, m["grosorPlaca"]
    yy_ = O[1] + (np.arange(DIM[1]) + .5) * VOX
    zp = (zz > g.zSep1) & (zz < g.zSep1 + m["altoPlaca"])
    xp = np.abs(O[0] + (np.arange(DIM[0]) + .5) * VOX) < m["anchoPlaca"] / 2
    for k, s in (("A", 1), ("B", -1)):
        muro = np.abs(yy_ - s * yp) < gp / 2 + .1
        campo.extra[np.ix_(xp, muro, zp)] = 300
        for q, p in libres[k]:
            i = campo.idx(p)
            campo.fijo.append((i[0], np.where(muro)[0], i[2]))
    for h in hilos:
        if h["placa"] in "AB":
            campo.sella(h["pts"], .25 + .75)

    cs = []
    for f in leer_tabla_cables():
        a, b = pata(f["de"]), pata(f["a"])
        r = m["cable22_d"] / 2 if f["seccion"].startswith("22") else m["cable26_d"] / 2
        if "alta tensi" in f["color"]:
            r, col = m["cableAT_d"] / 2, "cable_at"
        elif f["id"] == "W48":
            r, col = m["antena_d"] / 2, "cable_antena"
        else:
            col = "cable_" + f["color"]
        cs.append(dict(id=f["id"], de=a, a=b, red=f["red"], clase="cable", r=r, color=col, est=float(f["longitud_mm_est"]), pts=None))
    por = {c["id"]: c for c in cs}

    # alta tensión: a mano, porque no hay hueco (ver README): va por dentro de la pared de la caja
    c = por["W49"]
    a, da = [np.asarray(x, float) for x in E.term[c["de"]][0][1:]]
    b, db = [np.asarray(x, float) for x in E.term[c["a"]][0][1:]]
    c["pts"] = curva([a, a + da * .9, (a + b) / 2 + (-1.0, 0, .6), b + db * .6, b], 10)
    c = por["W44"]
    a, b = [np.asarray(E.term[c[x]][0][1], float) for x in ("de", "a")]
    xw = P.cajaX + g.ix / 2 + P.paredAT / 2
    c["pts"] = curva([a, a + (2.2, .4, .3), (xw - .6, 3.4, g.zInt1 - .2), (xw, 6.2, g.zInt1 - 5), (xw, 6.4, g.zInt1 - 15), (xw, 6.4, g.zInt0 + 8), (xw - .8, 6, g.zInt0),
                      (xw - 5, 4, g.zSep1 + 1.5), (P.cajaX + 3, .8, g.zSep1 + 1.4), (P.cajaX, 0, g.zSep0 + .5), (P.cajaX - .6, 0, g.zSep0 - 5), (b[0] + .8, 0, b[2] + 8), b + (0, 0, 3), b], 10)
    for x in ("W44", "W49"):
        por[x]["puntas"] = [("mod", None), ("mod", None)]
        campo.sella(por[x]["pts"], por[x]["r"] + .8)

    ocupados = set()
    sal = {"mod": 2.4, "sol": 1.4, "agujero": 2.4}   # lo que sale recto el cable de cada tipo de terminal
    orden = [c for c in cs if c["pts"] is None]
    zfin = np.array((P.antenaX, P.antenaY, g.H + 3.0))

    def opciones(c):
        A = candidatos(c["de"], E, m, ocupados)
        if c["id"] == "W48":
            A = [x for x in candidatos(c["a"], E, m, ocupados) if x[0] == "mod"]
            B = [("mod", zfin, np.array((0, 0, -1.)), 0, None)]
        else:
            B = candidatos(c["a"], E, m, ocupados)
        for l in (A, B):
            assert l, f"{c['id']}: patilla sin terminal"
        return A, B

    def busca(x):
        c, A, B = x
        pa, pb = [[x[1] + x[2] * sal[x[0]] for x in l] for l in (A, B)]
        return c, A, B, pa, pb, campo.ruta(c["r"], pa, [x[3] for x in A], pb, [x[3] for x in B])

    def fija(c, A, B, pa, pb, L):
        ia, ib = [min(range(len(l)), key=lambda i: (np.linalg.norm(campo.mundo(campo.idx(p[i])) - e), l[i][3])) for l, p, e in ((A, pa, L[0]), (B, pb, L[-1]))]
        c["puntas"] = [A[ia], B[ib]]
        c["bruta"] = L
        ini = [A[ia][1], A[ia][1] + A[ia][2] * .5 * sal[A[ia][0]]]
        fin = [B[ib][1] + B[ib][2] * .5 * sal[B[ib][0]], B[ib][1]]
        # donde cruza una placa, el cable va recto por el centro de un agujero libre
        c["pasos"], trozos, ant = [], [], 0
        for k, s in (("A", 1), ("B", -1)):
            lado = np.sign(L[:, 1] * s - yp)
            for i in np.where((lado[1:] != lado[:-1]) & (L[1:, 2] < g.zSep1 + m["altoPlaca"]) & (L[1:, 2] > g.zSep1))[0]:
                usadas = {(x[1], x[2]) for o in orden if o is not c for x in o.get("pasos", [])} | {(k, x[2]) for x in c["pasos"]}
                q, p = min((x for x in libres[k] if (k, x[0]) not in usadas), key=lambda x: np.linalg.norm(x[1] - L[i]))
                c["pasos"].append((i, k, q, p, s * (1 if lado[i + 1] > 0 else -1)))
        if c["id"] == "W46":   # agujero del separador para el cable del anillo
            i = int(np.argmin(np.abs(L[:, 2] - (g.zSep0 + g.zSep1) / 2)))
            c["pasos"].append((i, None, None, np.array((P.pasoAnilloX, P.pasoAnilloY, (g.zSep0 + g.zSep1) / 2)), 1))
        if c["id"] == "W48":   # agujero de la tapa superior para la antena
            i = int(np.argmin(np.abs(L[:, 2] - (g.zTapa0 - 1))))
            c["pasos"].append((i, None, None, np.array((P.antenaX, P.antenaY, (g.zTapa0 + g.H) / 2)), 1))
        for i, k, q, p, s in sorted(c["pasos"], key=lambda x: x[0]):
            e = np.array((0, 0, 1.)) if k is None else np.array((0, float(s), 0))
            trozos += [L[ant:max(ant, i - 2)], p - 2.0 * e, p - 1.0 * e, p, p + 1.0 * e, p + 2.0 * e]
            ant = i + 4
        trozos.append(L[ant:])
        c["pts"] = np.vstack([ini, remuestrea(np.vstack([x for x in trozos if len(x)])), fin])
        c["fijos"] = (2, 2)
        for x, pin in zip(c["puntas"], (c["de"], c["a"])):
            if x[0] == "agujero":
                assert (E.pos[pin.split(".")[0]][0], *x[4]) not in ocupados, "dos cables en el mismo agujero"
                ocupados.add((E.pos[pin.split(".")[0]][0], *x[4]))

    def conflicto(c):
        """¿Toca una pieza o se aprieta contra otro cable? (sin contar las puntas)"""
        campo.sella(c["pts"], c["r"] + .8, -1)
        q = c["pts"][8:-8]
        mal = len(q) and ((campo.muestra(campo.sdf, q) < c["r"] - .55).any() or (campo.muestra(campo.occ, q) > .8 - c["r"] + .4).any())
        campo.sella(c["pts"], c["r"] + .8)
        return mal

    for v in range(vueltas):
        campo.peso = 25.0 * (v + 1)
        # tandas de 6 cables a la vez; los choques entre ellos se corrigen en la vuelta siguiente
        pend = [c for c in orden if c["pts"] is None or conflicto(c)]   # desde la 2.ª vuelta, solo los que estorban
        for i in range(0, len(pend), HILOS):
            t = pend[i:i + HILOS]
            for c in t:
                if c["pts"] is not None:
                    campo.sella(c["pts"], c["r"] + .8, -1)
                    for x, pin in zip(c["puntas"], (c["de"], c["a"])):
                        if x[0] == "agujero":
                            ocupados.discard((E.pos[pin.split(".")[0]][0], *x[4]))
            ops, pedidos = [], set()
            for c in t:   # dentro de una tanda no se ofrece el mismo agujero a dos cables
                A, B = opciones(c)
                A, B = [[x for x in l if x[0] != "agujero" or (tuple(np.round(x[1], 2)) not in pedidos)] for l in (A, B)]
                for l in (A, B):
                    n = [x for x in l if x[0] == "agujero"]
                    l[:] = [x for x in l if x[0] != "agujero"] + n[:4]
                    pedidos |= {tuple(np.round(x[1], 2)) for x in n[:4]}
                ops.append((c, A, B))
            with ThreadPoolExecutor(HILOS) as ex:
                res = list(ex.map(busca, ops))
            for x in res:
                fija(*x)
                campo.sella(x[0]["pts"], x[0]["r"] + .8)
        log(f"  cables: vuelta {v + 1} de {vueltas} {len(pend)} cables ({time.time() - t0:.0f} s)")
    tramos = []
    for i, c in enumerate(orden):
        cortes = [0]
        for _, k, q, p, s in sorted(c["pasos"], key=lambda x: x[0]):
            cortes.append(int(np.argmin(np.linalg.norm(c["pts"] - p, axis=1))))
        cortes.append(len(c["pts"]) - 1)
        c["tr"] = [dict(pts=c["pts"][a:b + 1].copy(), r=c["r"], ide=i, fijos=(3 if a else 2, 3 if b < len(c["pts"]) - 1 else 2)) for a, b in zip(cortes, cortes[1:]) if b > a]
        tramos += c["tr"]
    relajar(tramos, campo)
    for c in orden:
        c["pts"] = np.vstack([c["tr"][0]["pts"]] + [t["pts"][1:] for t in c["tr"][1:]])
        del c["tr"]

    # antena: se prolonga hasta los 165 mm exactos, sujeta a la cuerda del paracaídas
    c = por["W48"]
    q = c["pts"]
    cu = E.cuerda
    lib = curva([q[-1], q[-1] + (0.3, -.5, 6), (-9.5, 15, g.H + 24), (-4, 5, g.H + 45)] + [cu[i] + (-1.9, 0, 0) for i in range(30, len(cu), 6)], 24)
    q = np.vstack([q, lib[1:]])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    n = int(np.searchsorted(d, m["antena_largo"]))
    t = (m["antena_largo"] - d[n - 1]) / (d[n] - d[n - 1])
    c["pts"] = np.vstack([q[:n], q[n - 1] + t * (q[n] - q[n - 1])])
    c["de"], c["a"] = c["a"], c["de"]    # se dibuja de la soldadura a la punta
    c["puntas"] = [c["puntas"][0], ("libre", c["pts"][-1])]

    # enlaces por detrás de la placa entre el agujero del cable y su patilla
    enl = []
    for c in cs:
        for lado, pin in ((0, c["de"]), (1, c["a"])):
            x = c["puntas"][lado]
            if x[0] == "agujero":
                placa = E.pos[pin.split(".")[0]][0]
                tras[placa].pines[x[4]] = uv(*x[4], m)
                enl.append((c, pin, placa, x[4]))
    for c, pin, placa, h in enl:
        hilos.append(dict(id=c["id"] + "·" + pin, de=pin, a="agujero " + chr(65 + h[0]) + str(h[1] + 1), red=c["red"], clase="enlace", placa=placa, r=m["puente_d"] / 2,
                          pts=tras[placa].une(h, pines(pin)), color="puente_negro" if c["red"] == "GND" else "puente", agujero=h))
    return cs, hilos, campo
