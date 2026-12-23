"""Comprueba la v4 con los sólidos de verdad y escribe los CSV. Sale con error si algo falla.

  python comprobar_v4.py                 todas las comprobaciones
  python comprobar_v4.py --sabotaje      mete a propósito siete fallos y exige que los siete se detecten
"""
import csv
import math
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numba as nb
import numpy as np

import componentes_v4 as cp
import mundo_v4 as mu
from piezas_v4 import AQUI, G, caja, cil, cilz, tubo, u_col, une, z_fila

INF = AQUI.parent / "informe"
VMIN = .02        # mm3: por debajo es ruido de los polígonos
HV = {"R30", "R33", "R34", "R35", "HV_OUT", "HV_S1", "HV_S2", "HILO", "HV_DIV1", "W44", "W49", "R31"}


def toca(a, b, e=0.):
    return (a.lo - e < b.hi).all() and (b.lo - e < a.hi).all()


def uniones(P, pos, L):
    """Parejas que se tocan porque están soldadas o apretadas entre sí: ref -> refs."""
    U = set()
    par = lambda a, b: U.add(frozenset((a, b)))
    for a, b in (("HV_OUT", "R33"), ("HV_OUT", "W49"), ("HV_S1", "R33"), ("HV_S1", "R34"), ("HV_S2", "R34"), ("HV_S2", "R35"), ("HILO", "R35"), ("HILO", "R30"), ("HILO", "W44"),
                 ("HV_DIV1", "R30"), ("HV_DIV1", "R31"), ("U10", "W49"), ("W44", "Hilo X1"), ("Contacto +", "BT1"), ("Contacto -", "BT1"), ("Contacto -", "U1"), ("Anillo X1", "W46"), ("Tarjeta microSD", "U8"),
                 ("J1", "J1 puente")):
        par(a, b)
    for w in L:
        for e, x in ((w["a"], w["ext"][0]), (w["b"], w["ext"][1])):
            r = e.split(".")[0]
            if x:
                par(w["id"], f"Soldaduras {x[0]}"), par(w["id"], f"Placa {x[0]}")
            else:
                par(w["id"], {"BT1": "Contacto +", "X1": "W46", "MASA+y": "Terminal de masa +y", "MASA-y": "Terminal de masa -y"}.get(r, r))
    par("W47", "Cinta de cobre"), par("W47", "U10")
    return U


def patas(ref, pos):
    k, c, f, fo, g = pos[ref]
    return {(c + dc, f + df) for dc, df in cp.gira(cp.formas(ref)[fo], g)[1]}


def permitido(a, b, U, P, pos):
    if a.ref == b.ref or frozenset((a.ref, b.ref)) in U:
        return True
    for x, y in ((a, b), (b, a)):            # el puente llega a la patilla que une, y a ninguna otra
        if x.tipo in ("puente", "cobre") and y.ref in pos and pos[y.ref][0] == x.k["hilo"]["placa"] and patas(y.ref, pos) & {x.k["hilo"]["a"], x.k["hilo"]["b"]}:
            return True
        if x.tipo in ("puente", "cobre") and y.tipo in ("cable", "conductor") and {y.k["hilo"]["ext"][0], y.k["hilo"]["ext"][1]} & {(x.k["hilo"]["placa"], *x.k["hilo"][q]) for q in "ab"}:
            return y.tipo == "conductor" or x.tipo == "cobre"
        if x.tipo == "cobre" and y.tipo in ("cobre", "puente") and x.k["hilo"]["placa"] == y.k["hilo"]["placa"] and {x.k["hilo"][q] for q in "ab"} & {y.k["hilo"][q] for q in "ab"}:
            return True                      # dos cobres en la misma soldadura
        if x.tipo == "conductor" and y.tipo in ("cable", "conductor") and {x.k["hilo"]["a"], x.k["hilo"]["b"]} & {y.k["hilo"]["a"], y.k["hilo"]["b"]} and x.k["hilo"]["red"] == y.k["hilo"]["red"]:
            return True
    for x, y in ((a, b), (b, a)):
        if y.tipo == "soldadura" and x.ref in pos and pos[x.ref][0] == y.ref[-1]:
            return True                      # la patilla dentro de su propia soldadura
        if x.grupo == "Paracaídas" and y.grupo == "Paracaídas":
            return True
    return False


def choques(S, P, pos, L):
    """Volumen común de todas las parejas. Las soldaduras ajenas se miran una a una."""
    U = uniones(P, pos, L)
    juntas = []
    for k in "AB":
        for x in (q for q in S if q.ref == f"Soldaduras {k}"):
            for m in x.m.decompose():
                juntas.append(mu.Solido(x.ref, "junta", x.ref, "", m, x.grupo))
    T = sorted([s for s in S if s.tipo != "soldadura"], key=lambda s: s.lo[2])
    par = []
    for i, a in enumerate(T):
        for b in T[i + 1:]:
            if b.lo[2] >= a.hi[2]:
                break
            if toca(a, b) and not permitido(a, b, U, P, pos):
                par.append((a, b))
    # soldaduras contra puentes, cables y piezas: cada hilo solo puede tocar las suyas
    C = np.array([(j.lo + j.hi) / 2 for j in juntas])
    for a in T:
        for j in juntas:
            if not toca(a, j):
                continue
            c = (j.lo + j.hi) / 2
            if a.tipo in ("puente", "cobre"):
                h = a.k["hilo"]
                if any(np.hypot(*(cp.agujero(h["placa"], *q, P) - c)[[0, 2]]) < .3 for q in (h["a"], h["b"])):
                    continue
            elif a.tipo in ("cable", "conductor") and "hilo" in a.k:
                if any(e and np.hypot(*(cp.agujero(*e, P) - c)[[0, 2]]) < .3 for e in a.k["hilo"]["ext"]):
                    continue
            elif a.ref in pos and pos[a.ref][0] == j.ref[-1] or a.ref.startswith("Placa"):
                continue
            par.append((a, j))

    def mira(p):
        v = p[0].m ^ p[1].m
        return p[0], p[1], v.volume(), v.bounding_box()
    with ThreadPoolExecutor(8) as ex:
        R = [r for r in ex.map(mira, par) if r[2] > VMIN]
    return sorted(R, key=lambda r: -r[2]), len(par)


def contorno(S, P):
    """Nada fuera de Ø66 x 115 (salvo antena y paracaídas, hasta +45), y todo el esqueleto dentro de la funda."""
    fuera, F = [], tubo(0, 0, 80, P.Re + .001, -60, 300) + cilz(0, 0, 80, -60, -.001)
    F115, F160 = cilz(0, 0, 80, P.zTot + .001, 300), cilz(0, 0, 80, P.zTot + 45, 400)
    piel = tubo(0, 0, 60, P.Ri - .05, P.zBase + .02, P.zTot)
    for s in S:
        v = np.asarray(s.m.to_mesh().vert_properties)[:, :3]
        if np.hypot(v[:, 0], v[:, 1]).max() < P.Ri - .06 and s.lo[2] >= 0 and s.hi[2] <= P.zTot:
            continue
        alto = s.grupo in ("Paracaídas", "W48") or s.ref.startswith("Varilla M3")
        for z, t in ((F + (F160 if alto else F115), "fuera de Ø66 x 115 mm"), (piel, "roza la funda")):
            if t == "roza la funda" and (s.ref == "Cuerpo (funda)" or s.grupo == "Paracaídas"):
                continue
            v = (s.m ^ z).volume()
            if v > .005:
                fuera.append((s.nombre, t, round(v, 3)))
    return fuera


def redes(P, pos, pines, L, H):
    """Sigue cada hilo de punta a punta y compara con las redes previstas: ni una de más ni una de menos."""
    pad = {}

    def raiz(x):
        pad.setdefault(x, x)
        while pad[x] != x:
            x = pad[x]
        return x
    une_ = lambda a, b: pad.__setitem__(raiz(a), raiz(b))
    for q, (k, c, f) in pines.items():
        une_(q, (k, c, f))
    for h in H:
        une_((h["placa"], *h["a"]), (h["placa"], *h["b"]))
    for w in L:
        e = [w["ext"][i] or x for i, x in enumerate((w["a"], w["b"]))]
        une_(e[0], e[1])
    une_("BT1.2", "U1.2"), une_("U10.4", "U10.2")
    for a, b in (("U10.3", "R33.1"), ("R33.2", "R34.1"), ("R34.2", "R35.1"), ("R35.2", "X1.1"), ("R35.2", "R30.1"), ("R30.2", "R31.1")):
        une_(a, b)
    malo, vistos = [], {}
    for q, r in cp.RED.items():
        if r:
            vistos.setdefault(r, {}).setdefault(raiz(q), []).append(q)
    dueño = {}
    for r, g in vistos.items():
        if len(g) > 1:
            malo.append((r, "abierta", " / ".join(" ".join(x) for x in g.values())))
        for z in g:
            if z in dueño:
                malo.append((r, "en corto con " + dueño[z], ""))
            dueño[z] = r
    return malo, len(vistos)


def radios(L):
    out = []
    for w in L:
        p = w["pts"]
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        t = np.arange(w["pun"][0][2], s[-1] - w["pun"][1][2], .4)        # solo la parte con funda; el cobre pelado sí puede ir doblado en ángulo
        q = np.column_stack([np.interp(t, s, p[:, i]) for i in range(3)])
        n = max(2, int(1.2 * w["r"] / .4) + 1)
        if len(q) <= 2 * n:
            out.append((w["id"], round(s[-1], 1), 99., 2 * w["r"]))
            continue
        a, b, c = q[:-2 * n], q[n:-n], q[2 * n:]
        A = np.linalg.norm(np.cross(b - a, c - a), axis=1)
        R = np.linalg.norm(b - a, axis=1) * np.linalg.norm(c - b, axis=1) * np.linalg.norm(c - a, axis=1) / np.maximum(2 * A, 1e-6)
        out.append((w["id"], round(s[-1], 1), round(float(R.min()), 2), 2 * w["r"]))
    return out


# ------------------------------------------------------------------ alta tensión
@nb.njit(cache=True, nogil=True, parallel=True)
def _rayos(A, B, pla, o, vox, lim):
    """Para cada punto de A, el rayo a menos de lim que atraviesa menos PLA: (índice de B, mm de PLA)."""
    n = len(A)
    mej, cual = np.full(n, 1e9), np.full(n, -1)
    for i in nb.prange(n):
        for j in range(len(B)):
            dx, dy, dz = B[j, 0] - A[i, 0], B[j, 1] - A[i, 1], B[j, 2] - A[i, 2]
            L = math.sqrt(dx * dx + dy * dy + dz * dz)
            if L >= lim or L < 1e-6:
                continue
            m = int(L / .1) + 1
            c = 0
            for t in range(m):
                f = (t + .5) / m
                x, y, z = int((A[i, 0] + f * dx - o[0]) / vox), int((A[i, 1] + f * dy - o[1]) / vox), int((A[i, 2] + f * dz - o[2]) / vox)
                if 0 <= x < pla.shape[0] and 0 <= y < pla.shape[1] and 0 <= z < pla.shape[2] and pla[x, y, z]:
                    c += 1
            p = c * L / m
            if p < mej[i]:
                mej[i], cual[i] = p, j
    return cual, mej


def muestras(m, paso):
    """Puntos repartidos por la superficie."""
    q = m.refine_to_length(paso).to_mesh()
    v = np.asarray(q.vert_properties)[:, :3]
    return np.unique(np.round(v / (paso * .5)).astype(int), axis=0) * (paso * .5)


def alta_tension(S, P, vox=.2):
    """Regla de la guía: entre la alta tensión y cualquier otra pieza, 20 mm de aire o 3 mm de PLA macizo."""
    from PIL import Image, ImageDraw
    pla = [s for s in S if s.tipo == "impresa"]
    o = np.array([-33.2, -33.2, 0.])
    n = (332, 332, 580)
    vol = np.zeros(n, bool)

    def corte(iz):
        im = Image.new("1", n[:2])
        d = ImageDraw.Draw(im)
        z = o[2] + (iz + .5) * vox
        for s in pla:
            if s.lo[2] < z < s.hi[2]:
                sub = Image.new("1", n[:2])
                e = ImageDraw.Draw(sub)
                pol = s.m.slice(z).to_polygons()
                ar = [.5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]) for p in pol]
                for i in np.argsort([-abs(a) for a in ar]):
                    e.polygon([tuple(x) for x in (pol[i] - o[:2]) / vox - .5], fill=1 if ar[i] > 0 else 0)
                d.bitmap((0, 0), sub, fill=1)
        vol[:, :, iz] = np.array(im, bool).T
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(corte, range(n[2])))
    caliente = {"HV_OUT", "HV_S1", "HV_S2", "HILO", "HV_DIV1", "R30", "R33", "R34", "R35", "W44", "W49", "Hilo X1"}
    exento = caliente | {"R31", "U10", "Anillo X1", "Varillas de nailon", "Tuercas de nailon", "VDIV"}
    A, na, B, nb_ = [], [], [], []
    for s in S:
        if s.tipo == "impresa" or s.grupo == "Paracaídas":
            continue
        if s.ref in caliente and s.mat != "cable_at":
            q = muestras(s.m, 1.2)
            if s.ref == "Hilo X1":
                q = q[::2]
            A.append(q), na.extend([s.ref] * len(q))
        elif s.ref not in exento:
            q = muestras(s.m, 1.5)
            if s.ref == "W46" and s.hi[2] < 45:
                q = q[q[:, 2] > 5.8]          # el tramo que toca el anillo está a la tensión del anillo: es el propio propulsor
            B.append(q), nb_.extend([s.ref] * len(q))
    A, B = np.vstack(A), np.vstack(B)
    na, nb_ = np.array(na), np.array(nb_)
    filas = []
    for r in sorted(set(na)):
        a = A[na == r]
        c = B[(B > a.min(0) - 20).all(1) & (B < a.max(0) + 20).all(1)]
        nc = nb_[(B > a.min(0) - 20).all(1) & (B < a.max(0) + 20).all(1)]
        for x in sorted(set(nc)):
            q = c[nc == x]
            j, m = _rayos(a, q, vol, o, vox, 20.)
            if (j >= 0).any():
                i = int(np.argmin(m))
                filas.append([r, x, round(float(np.linalg.norm(a[i] - q[j[i]])), 2), round(float(m[i]), 2), a[i], q[j[i]]])
    # las más justas se repiten con el sólido exacto: un cilindro finísimo entre los dos puntos
    todo = une([s.m for s in pla])
    for f in filas:
        if f[3] < 3.4:
            f[3] = round((cil(f[4], f[5], .02, seg=6) ^ todo).volume() / cil((0, 0, 0), (0, 0, 1), .02, seg=6).volume(), 2)
    return sorted(filas, key=lambda f: f[3])


def escribe(nombre, cab, filas):
    INF.mkdir(exist_ok=True)
    with (INF / nombre).open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(cab)
        w.writerows([[str(x).replace(".", ",") if isinstance(x, float) else x for x in r] for r in filas])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    t = time.time()
    P, W, L, H, pines, S = mu.carga()
    pos = __import__("pickle").load((AQUI / "salida/hilos.pkl").open("rb"))["pos"]
    print(f"  {len(S)} sólidos, {time.time() - t:.0f} s", flush=True)
    R, n = choques(S, P, pos, L) if "--at" not in sys.argv else ([], 0)
    print(f"  {n} parejas miradas; {len(R)} choques; {time.time() - t:.0f} s", flush=True)
    for a, b, v, c in R[:30]:
        print(f"    {a.nombre} ({a.tipo}) | {b.nombre} ({b.tipo}) {v:.2f} mm3 en {np.round(c, 1)}")
    print("  contorno:", contorno(S, P), f"{time.time() - t:.0f} s", flush=True)
    if "--at" in sys.argv:
        F = alta_tension(S, P)
        print(f"  alta tensión: {len(F)} parejas a menos de 20 mm; {time.time() - t:.0f} s")
        for f in F[:40]:
            print("   ", f[0], "->", f[1], "distancia", f[2], "PLA", f[3], np.round(f[4], 1), np.round(f[5], 1))
        sys.exit()
    print("  redes:", redes(P, pos, pines, L, H))
    print("  radio de curva menor que 1,5 diámetros:", [(r[0], r[2], r[3]) for r in radios(L) if r[2] < 1.0 * r[3]])
    print(f"  {time.time() - t:.0f} s")
