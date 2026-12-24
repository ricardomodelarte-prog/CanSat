"""Traza los puentes por la cara de soldadura y los cables, con su grosor real.

Los dos usan la misma idea: cada hilo busca el camino más corto, los que se pisan se quitan y se repiten
pagando cada vez más por acercarse a otro, hasta que ninguno se toca.
"""
import csv
import heapq
import inspect
import math
import pickle
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numba as nb
import numpy as np
from PIL import Image, ImageDraw
from scipy.optimize import linear_sum_assignment

import colocar_v4 as co
import componentes_v4 as cp
import piezas_v4 as pz
from cables import Campo, _astar, relajar, remuestrea
from piezas_v4 import AQUI, G, Cotas, u_col, z_fila

RP = .25                                    # puentes: hilo de wire-wrap de 0,5 mm con su funda
R22, R30 = .85, .40                         # silicona de 22 AWG (1,7 mm) y de 30 AWG (0,8 mm)
GRUESOS = "W01 W03 W04 W05 W06 W07".split()
FUERA = {"S1", "D2", "D3", "D10", "J1", "BZ1", "X1", "MASA+y", "MASA-y", "U10", "R31"}      # se sueldan por la cara de componentes: es la única a la que llega el soldador con todo montado
ABAJO = {"W46": ("B", 11), "W50": ("B", 13), "W51": ("A", 7)}                  # se sueldan en la fila de abajo


# ------------------------------------------------------------------ puentes
@nb.njit(cache=True, nogil=True)
def _sella(occ, marca, sello, pts, n, R, s, signo, ex, ndc):
    """Suma signo a todos los puntos a menos de R de la línea (una vez por hilo). Salta lo que queda dentro de sus soldaduras."""
    k = int(R / s) + 1
    a, b, c = occ.shape
    for t in range(n):
        x, y, z = pts[t]
        if z < ndc and min((x - ex[0]) ** 2 + (y - ex[1]) ** 2, (x - ex[2]) ** 2 + (y - ex[3]) ** 2) * s * s < .81:
            continue
        for i in range(max(0, x - k), min(a, x + k + 1)):
            for j in range(max(0, y - k), min(b, y + k + 1)):
                for q in range(max(0, z - k), min(c, z + k + 1)):
                    if marca[i, j, q] != sello and ((i - x) ** 2 + (j - y) ** 2 + (q - z) ** 2) * s * s < R * R:
                        marca[i, j, q] = sello
                        occ[i, j, q] += signo


@nb.njit(cache=True, nogil=True)
def _coste(base, hist, occ, pf, duro):
    c = np.empty(base.shape, np.float32)
    for i in range(c.shape[0]):
        for j in range(c.shape[1]):
            for k in range(c.shape[2]):
                c[i, j, k] = base[i, j, k] + (duro if base[i, j, k] > 99 else 0.) + hist[i, j, k] + pf * max(0, occ[i, j, k])
    return c


class Puentes:
    S = .254

    def __init__(s, k, P, pines, red):
        """pines: (c, f) -> red;  red: nombre -> [(c, f)]"""
        s.k, s.P, s.pines, s.redes = k, P, pines, red
        s.n = (190, 238, 11)
        s.o = np.array([-24.1, P.zPl0 + .25, .15])
        u, v, d = [s.o[i] + (np.arange(s.n[i]) + .5) * s.S for i in range(3)]
        s.u, s.v, s.d = u, v, d
        x = u if k == "B" else -u
        b = np.full(s.n, 1.0, np.float32)
        libre = P.yIn - P.yBox
        lim = np.where((x < P.xBox1 + .5)[:, None] & (v < P.zTapaCaja + .5)[None, :], libre, P.yIn - 12.95)
        b[(d + RP + .06)[None, None, :] > lim[:, :, None]] = 500
        b += (.10 * np.arange(s.n[2]))[None, None, :].astype(np.float32)       # mejor cerca de la placa
        s.base = b
        for q in pines:
            s._cono(q, 500)
        s.occ, s.marca, s.sello = np.zeros(s.n, np.int32), np.zeros(s.n, np.int32), 0
        s.hist = np.zeros(s.n, np.float32)

    def xy(s, q):
        return u_col(q[0], s.P), z_fila(q[1], s.P)

    def _cono(s, q, v):
        x, y = s.xy(q)
        i0, j0 = int((x - s.o[0]) / s.S - 5), int((y - s.o[1]) / s.S - 5)
        i, j = slice(max(0, i0), i0 + 12), slice(max(0, j0), j0 + 12)
        di = np.hypot(s.u[i][:, None] - x, s.v[j][None, :] - y)[:, :, None]
        rad = np.interp(s.d, [0, cp.SOLD], [.85, .35])[None, None, :]
        s.base[i, j] += np.where((s.d[None, None, :] < cp.SOLD + RP + .04) & (di < rad + RP + .05), v, 0)

    def arbol(s):
        """Uniones: el árbol más corto de cada red, con tres hilos por soldadura como mucho."""
        L = []
        for red, q in s.redes.items():
            q = sorted(set(q))
            p = np.array([s.xy(a) for a in q])
            ar = sorted((np.hypot(*(p[i] - p[j])), i, j) for i in range(len(q)) for j in range(i))
            pad, gr = list(range(len(q))), [0] * len(q)

            def raiz(i):
                while pad[i] != i:
                    i = pad[i]
                return i
            for d, i, j in ar:
                if raiz(i) != raiz(j) and gr[i] < 3 and gr[j] < 3:
                    pad[raiz(i)] = raiz(j)
                    gr[i] += 1
                    gr[j] += 1
                    L.append(dict(red=red, a=q[i], b=q[j], d=d))
            assert len({raiz(i) for i in range(len(q))}) == 1, red
        return sorted(L, key=lambda w: w["d"])

    def idx(s, p):
        return np.clip(np.round((np.asarray(p) - s.o) / s.S - .5).astype(int), 0, np.array(s.n) - 1)

    def _pinta(s, w, signo):
        s.sello += 1
        a, b = s.idx((*s.xy(w["a"]), 0)), s.idx((*s.xy(w["b"]), 0))
        _sella(s.occ, s.marca, s.sello, w["q"], len(w["q"]), 2 * RP + .005, s.S, signo, np.array([a[0], a[1], b[0], b[1]]), int(1.0 / s.S))

    def traza(s, w, pf):
        s._cono(w["a"], -500), s._cono(w["b"], -500)
        a, b = [s.idx((*s.xy(q), .55)) for q in (w["a"], w["b"])]
        m = 34
        lo, hi = np.maximum(np.minimum(a, b) - m, 0), np.minimum(np.maximum(a, b) + m + 1, s.n)
        lo[2], hi[2] = 0, s.n[2]
        v = tuple(slice(i, j) for i, j in zip(lo, hi))
        c = _coste(np.ascontiguousarray(s.base[v]), np.ascontiguousarray(s.hist[v]), np.ascontiguousarray(s.occ[v]), pf, 500.)
        q = np.array(_astar(c, (a - lo)[None], np.zeros(1, np.float32), (b - lo)[None], np.zeros(1, np.float32))[::-1], np.int64) + lo
        s._cono(w["a"], 500), s._cono(w["b"], 500)
        w["q"] = q

    def malos(s, L):
        out = []
        for w in L:
            s._pinta(w, -1)
            a, b = s.idx((*s.xy(w["a"]), 0)), s.idx((*s.xy(w["b"]), 0))
            q = w["q"]
            le = np.minimum(np.hypot(q[:, 0] - a[0], q[:, 1] - a[1]), np.hypot(q[:, 0] - b[0], q[:, 1] - b[1])) * s.S > .9
            le |= q[:, 2] >= int(1.0 / s.S)
            pisa = (s.occ[q[:, 0], q[:, 1], q[:, 2]] > 0) & le
            s._cono(w["a"], -500), s._cono(w["b"], -500)
            duro = (s.base[q[:, 0], q[:, 1], q[:, 2]] > 99) & le
            s._cono(w["a"], 500), s._cono(w["b"], 500)
            if pisa.any() or duro.any():
                out.append(w)
                w["duro"] = int(duro.sum())
                s.hist[tuple(q[pisa].T)] += .6
            s._pinta(w, 1)
        return out

    def resuelve(s, vueltas=60):
        L = s.arbol()
        for w in L:
            s.traza(w, .6)
            s._pinta(w, 1)
        t, pf = time.time(), 1.0
        for n in range(vueltas):
            M = s.malos(L)
            if not M or time.time() - t > 45:
                break
            for w in M:
                s._pinta(w, -1)
                s.traza(w, pf)
                s._pinta(w, 1)
            pf = min(pf * 1.35, 60)
        print(f"  puentes placa {s.k}: {len(L)} hilos, {len(M)} sin resolver, {n} vueltas, {time.time() - t:.0f} s", flush=True)
        s.L = L
        s._asienta(L)
        fr = cp.marco(s.k, s.P)
        return [dict(id=f"P{s.k}{i + 1:03d}", red=w["red"], placa=s.k, a=w["a"], b=w["b"], r=RP, clase="puente", mal=w in M,
                     pts=np.array([fr((x, y, -s.P.gPl - z)) for x, y, z in w["pts"]]), color="puente_negro" if w["red"] == "GND" else "puente") for i, w in enumerate(L)]

    def _asienta(s, L):
        from scipy.spatial import cKDTree
        for w in L:
            p = s.o + (w["q"] + .5) * s.S
            p[0, :2], p[-1, :2] = s.xy(w["a"]), s.xy(w["b"])
            w["pts"], w["r"], w["fijos"] = p, RP, (1, 1)
        q = list(s.pines)
        C = np.array([s.xy(x) for x in q])
        ar = cKDTree(C)
        num = {x: i for i, x in enumerate(q)}
        propias = np.array([(num[w["a"]], num[w["b"]]) for w in L])
        libre, sg = s.P.yIn - s.P.yBox, 1 if s.k == "B" else -1

        def empuje(X, R, ide):
            F = np.zeros_like(X)
            d2, n2 = ar.query(X[:, :2], k=2)
            for c in (0, 1):
                n, d = n2[:, c], np.maximum(d2[:, c], 1e-3)
                k = (n != propias[ide, 0]) & (n != propias[ide, 1])
                falta = np.interp(X[:, 2], [0, cp.SOLD], [.85, .40]) + RP + .04 - d
                bajo = X[:, 2] < cp.SOLD + .1
                k1 = k & bajo & (falta > 0)
                F[k1, :2] += (.5 * falta[k1] / d[k1])[:, None] * (X[k1, :2] - C[n[k1]])
                k2 = k & ~bajo & (d < .5) & (X[:, 2] < cp.SOLD + RP + .03)
                F[k2, 2] += .5 * (cp.SOLD + RP + .03 - X[k2, 2])
            lim = np.where((sg * X[:, 0] < s.P.xBox1 + .5) & (X[:, 1] < s.P.zTapaCaja + .5), libre, s.P.yIn - 12.95) - RP - .03
            F[:, 2] += .6 * np.minimum(0, lim - X[:, 2]) + .6 * np.maximum(0, .1 + RP - X[:, 2])
            return F
        asienta(L, empuje, 220, lambda R: 0 * R + .3, .16, sep=.015, tension=.18)



def asienta(hilos, empuje, it, rmin, paso, sep=.02, tension=.3):
    """Tensa los hilos, los separa entre sí y de las piezas, y abre las curvas más cerradas que rmin(r)."""
    from scipy.spatial import cKDTree
    for w in hilos:
        w["pts"] = np.vstack([w["pts"][:w["fijos"][0]], remuestrea(w["pts"][w["fijos"][0] - 1:len(w["pts"]) - w["fijos"][1] + 1], paso)[1:-1], w["pts"][len(w["pts"]) - w["fijos"][1]:]])
    X = np.vstack([w["pts"] for w in hilos])
    n = [len(w["pts"]) for w in hilos]
    ini = np.r_[0, np.cumsum(n)]
    ide = np.repeat(np.arange(len(n)), n)
    R = np.repeat([w["r"] for w in hilos], n)
    loc = np.concatenate([np.arange(k) for k in n])
    N = np.repeat(n, n)
    libre = np.concatenate([(np.arange(k) >= w["fijos"][0]) & (np.arange(k) < k - w["fijos"][1]) for k, w in zip(n, hilos)])
    cab = np.array([np.r_[w["pts"][0], w["pts"][-1]] for w in hilos])[ide]
    junta = np.minimum(np.linalg.norm(X - cab[:, :3], axis=1), np.linalg.norm(X - cab[:, 3:], axis=1))
    V = [int(max(1, round(1.1 * max(w["r"], .3) / paso))) for w in hilos]
    m = np.minimum(np.repeat(V, n), np.minimum(loc, N - 1 - loc))
    I = np.arange(len(X))
    for t in range(it):
        F = np.zeros_like(X)
        k = libre & (m > 0)
        F[k] += tension * (.5 * (X[I[k] - 1] + X[I[k] + 1]) - X[k])
        a, b, c = X[I - m], X, X[I + m]          # curvas cerradas: hacia la cuerda
        ab, bc, ac = [np.linalg.norm(q, axis=1) for q in (b - a, c - b, c - a)]
        Rc = ab * bc * ac / np.maximum(2 * np.linalg.norm(np.cross(b - a, c - a), axis=1), 1e-6)
        k = libre & (m > 0) & (Rc < rmin(R))
        F[k] += .25 * (.5 * (a[k] + c[k]) - b[k])
        F += empuje(X, R, ide)
        par = cKDTree(X).query_pairs(2 * R.max() + sep, output_type="ndarray")
        i, j = par[:, 0], par[:, 1]
        k = ide[i] != ide[j]
        i, j = i[k], j[k]
        d = X[i] - X[j]
        L = np.maximum(np.linalg.norm(d, axis=1), 1e-3)
        e = R[i] + R[j] + sep - L
        k = e > 0
        d = d[k] / L[k][:, None] * (.35 * e[k])[:, None]
        np.add.at(F, i[k], d), np.add.at(F, j[k], -d)
        X[libre] += np.clip(F[libre], -.12, .12)
    for w, a, b in zip(hilos, ini, ini[1:]):
        w["pts"] = X[a:b].copy()


# ------------------------------------------------------------------ dónde se suelda cada cable
def cables(P, pos, W):
    """Lista de cables: extremos (punto, dirección), red, radio y agujero de cada placa."""
    T = W.term
    filas = [f for f in csv.DictReader((cp.RAIZ / "hardware/tabla-de-cables.csv").open(encoding="utf-8-sig"), delimiter=";")]
    L = []
    for f in filas:
        if f["id"] in ("W02", "W44", "W48", "W49", "W50", "W51", "M01", "M02"):      # los cuatro últimos se añaden abajo
            continue
        a, b = f["de"].split(" ")[0], f["a"].split(" ")[0]
        if f["id"] == "W47":
            a = "U10.4"
        L.append(dict(id=f["id"], a=a, b=b, red=f["red"], color="cable_" + f["color"].strip("()").split(" ")[0]))
    L += [dict(id="W50", a="MASA-y", b="C2.2", red="GND", color="cable_negro"), dict(id="W51", a="MASA+y", b="C7.2", red="GND", color="cable_negro"),
          dict(id="M01", a="U6.5", b="U6.1", red="+3V3", color="puente"), dict(id="M02", a="U6.6", b="U6.2", red="GND", color="puente")]
    piezas = {}
    for ref, (k, c, f, fo, g) in pos.items():
        for i, (dc, df) in enumerate(cp.gira(cp.formas(ref)[fo], g)[1]):
            red = cp.red(cp.pin(ref, i))
            if red:
                piezas.setdefault((k, red), []).append((c + dc, f + df))
    # extremos de placa que hay que repartir entre las dos filas de arriba
    ext = {"A": [], "B": []}
    for w in L:
        w["r"] = R22 if w["id"] in GRUESOS else RP if w["id"] in ("M01", "M02") else R30
        w["ext"] = [None, None]
        for i, e in enumerate((w["a"], w["b"])):
            r = e.split(".")[0]
            if r in pos:
                ext[pos[r][0]].append((w, i))
    for k in "AB":
        sg = -1 if k == "A" else 1
        cand = [(c, f) for f in (0, 1) for c in range(1, P.cols - 1)]
        E = [x for x in ext[k] if x[0]["id"] not in ABAJO]
        M = np.zeros((len(E), len(cand)))
        for i, (w, lado) in enumerate(E):
            otro = w["b"] if lado == 0 else w["a"]
            ro = otro.split(".")[0]
            q = piezas[(k, w["red"])]
            if ro in pos:       # cable entre placas: que quede enfrente de su otra punta
                ko = pos[ro][0]
                xo = np.mean([(-1 if ko == "A" else 1) * u_col(c, P) for c, f in piezas[(ko, w["red"])]])
                xo, z = np.clip(xo, 4, 14), 0
            else:
                xo = T[otro][0][0][0]
            for j, (c, f) in enumerate(cand):
                u = u_col(c, P)
                M[i, j] = 1.0 * abs(sg * u - xo) + .8 * min(math.hypot((c - a) * G, (f - b) * G) for a, b in q) + (.5 if f == 1 else 0)
                if w["r"] > .5:           # los gruesos, en la fila de arriba y no pegados a su otra punta: si no, no caben las curvas
                    M[i, j] += 3 * (f == 1)
                    if ro not in pos:
                        M[i, j] += 4 * max(0., 6.5 - np.linalg.norm(cp.agujero(k, c, f, P) - T[otro][0][0]))
        fi, cj = linear_sum_assignment(M)
        for i, j in zip(fi, cj):
            w, lado = E[i]
            w["ext"][lado] = (k, *cand[j])
    for w in L:
        if w["id"] in ABAJO:
            k, c = ABAJO[w["id"]]
            w["ext"][1] = (k, c, P.filas - 1)
    return L


def extremos(P, W, L):
    """Pone punto, dirección y cara de soldadura a cada punta."""
    for w in L:
        w["pun"] = []
        for i, e in enumerate((w["a"], w["b"])):
            if w["ext"][i]:
                k, c, f = w["ext"][i]
                otro = (w["b"] if i == 0 else w["a"]).split(".")[0]
                p = cp.agujero(k, c, f, P)
                s = 1 if k == "A" else -1
                if otro in FUERA:       # por la cara de componentes
                    w["pun"].append((p + (0, s * (P.gPl + .1), 0), np.array([0, s, 0.]), 1.0))
                else:
                    w["pun"].append((p - (0, s * (cp.SOLD - .2), 0), np.array([0, -s, 0.]), 1.0))
            else:
                p, d = W.term[e][-1 if w["id"][0] == "M" else 0]
                w["pun"].append((np.asarray(p, float), np.asarray(d, float) / np.linalg.norm(d), .8))


VOX, O = .4, np.array([-32.4, -32.4, 40.2])
DIM = (162, 162, 184)


def rasteriza(sol):
    vol = np.zeros(DIM, bool)

    def uno(m):
        x0, y0, z0, x1, y1, z1 = m.bounding_box()
        for iz in range(max(0, int((z0 - O[2]) / VOX)), min(DIM[2], int((z1 - O[2]) / VOX) + 1)):
            for dz in ((.1, .3) if z1 - z0 < 3 else (.2,)):
                z = O[2] + iz * VOX + dz
                pol = m.slice(z).to_polygons() if z0 < z < z1 else []
                if not pol:
                    continue
                im = Image.new("1", DIM[:2])
                d = ImageDraw.Draw(im)
                ar = [.5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]) for p in pol]
                for i in np.argsort([-abs(a) for a in ar]):
                    d.polygon([tuple(x) for x in (pol[i] - O[:2]) / VOX - .5], fill=1 if ar[i] > 0 else 0)
                vol[:, :, iz] |= np.array(im, bool).T
    grandes = sorted(sol, key=lambda m: -m.num_tri())
    with ThreadPoolExecutor(12) as ex:
        list(ex.map(uno, grandes))
    X, Y = np.meshgrid(*[o + (np.arange(n) + .5) * VOX for o, n in zip(O[:2], DIM[:2])], indexing="ij")
    vol[np.hypot(X, Y) > 31.75] = True
    return vol


@nb.njit(cache=True, nogil=True, fastmath=True)
def _ruta(fuera, vol, occ, r, peso, a, b):
    """A* que solo calcula el coste de las celdas que visita."""
    nx, ny, nz = vol.shape
    N = nx * ny * nz
    g = np.full(N, np.float32(1e30))
    prev = np.full(N, np.int8(-1))
    D = [(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) if (i, j, k) != (0, 0, 0)]
    ini, fin = (a[0] * ny + a[1]) * nz + a[2], (b[0] * ny + b[1]) * nz + b[2]
    g[ini] = 0
    h = [(np.float32(0), np.float32(0), ini)]
    while h:
        f, gg, n = heapq.heappop(h)
        if n == fin:
            break
        if gg > g[n]:
            continue
        z, y, x = n % nz, (n // nz) % ny, n // (ny * nz)
        for q in range(26):
            i, j, k = D[q]
            u, v, w = x + i, y + j, z + k
            if u < 0 or v < 0 or w < 0 or u >= nx or v >= ny or w >= nz:
                continue
            m = (u * ny + v) * nz + w
            if g[m] <= gg:
                continue
            c = 1. + peso * max(0., occ[u, v, w])
            d = fuera[u, v, w]
            if d < r + .3:
                c += 1.2 * (r + .3 - d)
                if d < r + .06:
                    c += 40 + 100 * (r + .06 - d)
            if vol[u, v, w]:
                c += 400
            ng = np.float32(gg + math.sqrt(i * i + j * j + k * k) * c)
            if ng < g[m]:
                g[m] = ng
                prev[m] = q
                heapq.heappush(h, (np.float32(ng + 1.05 * math.sqrt((u - b[0]) ** 2 + (v - b[1]) ** 2 + (w - b[2]) ** 2)), ng, m))
    out = []
    n = fin
    while n != ini:
        x, y, z = n // (ny * nz), (n // nz) % ny, n % nz
        out.append((x, y, z))
        i, j, k = D[prev[n]]
        n = ((x - i) * ny + (y - j)) * nz + z - k
    out.append((a[0], a[1], a[2]))
    return out


@nb.njit(cache=True, nogil=True)
def _sella2(occ, pts, R, paso, signo):
    """Suma a occ cuánto se metería otro cable a menos de R de esta línea."""
    nx, ny, nz = occ.shape
    n = int(R / paso) + 1
    lo = [0, 0, 0]
    hi = [0, 0, 0]
    for e in range(3):
        lo[e] = max(0, int(pts[:, e].min()) - n)
        hi[e] = min(occ.shape[e], int(pts[:, e].max()) + n + 2)
    t = np.zeros((hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]), np.float32)
    for q in range(len(pts)):
        x, y, z = pts[q]
        for i in range(max(lo[0], int(x) - n), min(hi[0], int(x) + n + 2)):
            for j in range(max(lo[1], int(y) - n), min(hi[1], int(y) + n + 2)):
                for k in range(max(lo[2], int(z) - n), min(hi[2], int(z) + n + 2)):
                    v = R - math.sqrt((i - x) ** 2 + (j - y) ** 2 + (k - z) ** 2) * paso
                    if v > t[i - lo[0], j - lo[1], k - lo[2]]:
                        t[i - lo[0], j - lo[1], k - lo[2]] = v
    for i in range(t.shape[0]):
        for j in range(t.shape[1]):
            for k in range(t.shape[2]):
                if t[i, j, k] > 0:
                    occ[i + lo[0], j + lo[1], k + lo[2]] += signo * t[i, j, k]


def _cerca(p, q, d):
    from scipy.spatial import cKDTree
    return cKDTree(p).query(q, distance_upper_bound=d)[0].min() < d


def traza_cables(P, L, solidos, vueltas=12):
    t = time.time()
    fr = AQUI / "salida/rejilla.npz"
    clave = huella([(round(m.volume(), 3), [round(x, 3) for x in m.bounding_box()]) for m in solidos], VOX, DIM)
    d = np.load(fr) if fr.exists() else {}
    if "clave" in d and str(d["clave"]) == clave:
        vol = d["vol"]
    else:
        vol = rasteriza(solidos)
        np.savez_compressed(fr, vol=vol, clave=clave)
    print(f"  piezas en la rejilla: {time.time() - t:.0f} s", flush=True)
    campo = Campo(vol, VOX, O)
    fuera = campo.fuera
    print(f"  distancias: {time.time() - t:.0f} s", flush=True)
    for i, w in enumerate(L):
        w["ide"] = i
        w["cab"] = [np.array([p, p + d * pel * .7, p + d * (pel + .7)]) for p, d, pel in w["pun"]]
    orden = sorted(L, key=lambda w: (-w["r"], np.linalg.norm(w["pun"][0][0] - w["pun"][1][0])))
    radios = sorted({w["r"] for w in L})
    occ = {r: np.zeros(DIM, np.float32) for r in radios}     # una por grosor: guarda la separación exacta entre centros

    def ruta(w, peso):
        a, b = campo.idx(w["cab"][0][2]), campo.idx(w["cab"][1][2])
        return campo.mundo(np.array(_ruta(fuera, vol, occ[w["r"]], w["r"], peso, a, b)[::-1]))

    def pinta(w, signo):
        for r in radios:
            _sella2(occ[r], (w["bruta"] - O) / VOX - .5, w["r"] + r + .08, VOX, signo)
    with ThreadPoolExecutor(12) as ex:           # primera vuelta: cada uno por su cuenta
        for w, q in zip(orden, ex.map(lambda w: ruta(w, 0.), orden)):
            w["bruta"] = q
            pinta(w, 1)
    for w in orden:      # avisa de los que no tienen paso
        q = w["bruta"]
        f = campo.muestra(fuera, q) - w["r"]
        w["paso"] = float(f.min())
        if f.min() < -.05:
            i = int(np.argmin(f))
            print(f"    sin paso: {w['id']} {w['a']}-{w['b']} falta {-f.min():.2f} mm en {np.round(q[i], 1)} ({(f < -.05).sum()} celdas); va de {np.round(q[0], 1)} a {np.round(q[-1], 1)}", flush=True)
    choca = lambda w: any(x is not w and _cerca(w["bruta"], x["bruta"], w["r"] + x["r"]) for x in L)
    quedan = [w for w in orden if choca(w)]
    print(f"    vuelta 0: {len(quedan)} cables se tocan, {time.time() - t:.0f} s", flush=True)
    for n in range(1, vueltas):
        for w in quedan:
            pinta(w, -1)
            w["bruta"] = ruta(w, 3. * 1.5 ** n)
            pinta(w, 1)
        quedan = [w for w in orden if choca(w)]
        print(f"    vuelta {n}: {len(quedan)} cables se tocan, {time.time() - t:.0f} s", flush=True)
        if not quedan:
            break
    for w in L:
        w["pts"] = np.vstack([w["cab"][0], remuestrea(w["bruta"], .6)[1:-1], w["cab"][1][::-1]])
        w["fijos"] = (2, 2)
        w["aprieta"] = float(np.min(campo.muestra(fuera, w["bruta"])) - w["r"])

    def empuje(X, R, ide):
        d = campo.muestra(campo.sdf, X)
        g = np.stack([campo.muestra(campo.grad[i], X) for i in range(3)], 1)
        g /= np.maximum(np.linalg.norm(g, axis=1), 1e-3)[:, None]
        return .6 * np.clip(R + .24 - d, 0, .5)[:, None] * g
    asienta(L, empuje, 600, lambda R: np.where(R > .5, 3.3, 2.6) * R, .4, sep=.05)
    print(f"  {len(L)} cables en {time.time() - t:.0f} s", flush=True)
    for w in L:
        w["largo"] = float(np.linalg.norm(np.diff(w["pts"], axis=0), axis=1).sum())
    return L


def antena(P, W):
    p, d = W.term["U5.9"][0]
    return dict(id="W48", a="U5.9", b="AE1.1", red="ANT", color="cable_antena", r=.8, ext=[None, None],
                pun=[(np.asarray(p, float), np.asarray(d) / np.linalg.norm(d), .8), (np.array([*P.ant, 112.6]), np.array([0, 0, -1.]), 1.9)])


def monta(P, pos, hacer=True):
    """Mundo con todo menos los hilos; devuelve también la lista de cables con sus agujeros."""
    W = cp.Mundo()
    cp.resto(W, P)
    L = cables(P, pos, W)
    extra = {k: [tuple(e[1:]) for w in L for e in w["ext"] if e and e[0] == k] for k in "AB"}
    pines = cp.monta_placas(W, P, pos, extra)
    extremos(P, W, L)
    return W, L, pines


def etapa_puentes(P, pos):
    W, L, pines = monta(P, pos)
    pq = {}
    for k in "AB":
        red, pin = {}, {}
        for q, (kk, c, f) in pines.items():
            if kk == k:
                assert (c, f) not in pin, (q, c, f)
                pin[(c, f)] = cp.red(q)
                if cp.red(q):
                    red.setdefault(cp.red(q), []).append((c, f))
        for w in L:
            for e in w["ext"]:
                if e and e[0] == k:
                    assert e[1:] not in pin, (w["id"], e)
                    pin[e[1:]] = w["red"]
                    red.setdefault(w["red"], []).append(e[1:])
        pq[k] = Puentes(k, P, pin, red)
    _calienta()
    with ThreadPoolExecutor(2) as ex:
        return [h for l in ex.map(lambda k: pq[k].resuelve(), "AB") for h in l]


def etapa_cables(P, pos, H, vueltas=12):
    from componentes import barrido
    W, L, _ = monta(P, pos)
    L.append(antena(P, W))
    sol = [s for _, s in pz.crear(P)[1:]] + [q["m"] for q in W.partes if not q["ref"].startswith(("Hilo", "Anillo", "Placa"))]
    for s_ in (1, -1):      # para la rejilla, las placas sin sus agujeros
        sol.append(pz.caja(-P.wPl / 2, P.wPl / 2, *sorted((s_ * P.yIn, s_ * P.yOut)), P.zPl0, P.zPl1))
    sol += [barrido(h["pts"][::2] if len(h["pts"]) > 8 else h["pts"], h["r"], 6) for h in H]
    return traza_cables(P, L, sol, vueltas)


def huella(*o):
    import hashlib
    return hashlib.md5(repr(o).encode()).hexdigest()


def todo(P=None, pos=None, vueltas=12, guarda=True):
    P = P or Cotas()
    pos = pos or co.lee()
    sal = AQUI / "salida"
    sal.mkdir(exist_ok=True)
    fuente = lambda *n: [(AQUI / x).read_bytes() for x in n]
    t = time.time()
    fp = sal / "puentes.pkl"
    clave = huella(sorted(pos.items()), sorted(vars(P).items()), fuente("componentes_v4.py"), [inspect.getsource(x) for x in (Puentes, asienta, cables, _sella, _coste)])
    d = pickle.load(fp.open("rb")) if fp.exists() else {}
    if d.get("clave") == clave:
        H = d["H"]
    else:
        H = etapa_puentes(P, pos)
        pickle.dump(dict(clave=clave, H=H), fp.open("wb"))
    print(f"  puentes listos en {time.time() - t:.0f} s", flush=True)
    L = etapa_cables(P, pos, H, vueltas)
    if guarda:
        pickle.dump(dict(H=H, L=L, pos=pos), (sal / "hilos.pkl").open("wb"))
    print(f"  todo en {time.time() - t:.0f} s; puentes {sum(np.linalg.norm(np.diff(h['pts'], axis=0), axis=1).sum() for h in H):.0f} mm, cables {sum(w['largo'] for w in L):.0f} mm")
    return P, L, H


def _calienta():
    c = np.ones((4, 4, 4), np.float32)
    _astar(c, np.zeros((1, 3), np.int64), np.zeros(1, np.float32), np.ones((1, 3), np.int64), np.zeros(1, np.float32))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    todo(vueltas=int(sys.argv[1]) if len(sys.argv) > 1 else 12)
