"""Comprueba la v4 con los sólidos de verdad y escribe los CSV en informe/. Sale con error si algo falla.

  python comprobar_v4.py choques     sólidos, contorno, redes y radios de curva
  python comprobar_v4.py tension     distancias a la alta tensión
  python comprobar_v4.py holguras    hueco mínimo de cada zona y qué deja de caber primero
  python comprobar_v4.py sabotaje    mete fallos a propósito y exige que todos se detecten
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
        if x.grupo == "Paracaídas" and y.grupo == "Paracaídas":
            return True
    return False


def choques(S, P, pos, L, solo=None):
    """Volumen común de todas las parejas. Las soldaduras ajenas se miran una a una. solo: refs cambiadas (en el sabotaje)."""
    mira_ = lambda a, b: solo is None or a.ref in solo or b.ref in solo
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
            if mira_(a, b) and toca(a, b) and not permitido(a, b, U, P, pos):
                par.append((a, b))
    # soldaduras contra puentes, cables y piezas: cada hilo solo puede tocar las suyas
    propias = {r: [cp.agujero(v[0], *q, P) for q in patas(r, pos)] for r, v in pos.items()}
    for a in T:
        for j in juntas:
            if not mira_(a, j) or not toca(a, j):
                continue
            c = (j.lo + j.hi) / 2
            if a.tipo in ("puente", "cobre"):
                h = a.k["hilo"]
                if any(np.hypot(*(cp.agujero(h["placa"], *q, P) - c)[[0, 2]]) < .3 for q in (h["a"], h["b"])):
                    continue
            elif a.tipo in ("cable", "conductor") and "hilo" in a.k:
                if any(e and np.hypot(*(cp.agujero(*e, P) - c)[[0, 2]]) < .3 for e in a.k["hilo"]["ext"]):
                    continue
            elif a.ref.startswith("Placa") or a.ref in propias and any(np.hypot(*(q - c)[[0, 2]]) < .3 for q in propias[a.ref]):
                continue                     # cada patilla, solo en sus agujeros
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


def alta_tension(S, P, vox=.2, zmax=116.):
    """Regla de la guía: entre la alta tensión y cualquier otra pieza, 20 mm de aire o 3 mm de PLA macizo."""
    from PIL import Image, ImageDraw
    pla = [s for s in S if s.tipo == "impresa"]
    o = np.array([-33.2, -33.2, 0.])
    n = (332, 332, int(zmax / vox))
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


# ------------------------------------------------------------------ holguras
def hueco(A, B, salta=lambda a, b: False):
    """Hueco más pequeño entre dos grupos de sólidos y qué piezas lo dan. Busca primero muy cerca y va abriendo."""
    def uno(p):
        a, b, lim = p
        lo, hi = np.maximum(a.lo, b.lo) - lim - .01, np.minimum(a.hi, b.hi) + lim + .01
        c = caja(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])
        x, y = a.m ^ c, b.m ^ c
        return lim if x.is_empty() or y.is_empty() else x.min_gap(y, lim)
    for lim in (.12, .3, .7, 1.5, 4.):
        par = [(a, b, lim) for a in A for b in B if a is not b and a.nombre != b.nombre and toca(a, b, lim) and not salta(a, b)]
        with ThreadPoolExecutor(12) as ex:
            R = list(ex.map(uno, par))
        if R and min(R) < lim - 1e-6:
            i = int(np.argmin(R))
            return R[i], par[i][0].nombre, par[i][1].nombre
    return lim, "", ""


ZONAS = [       # nombre, grupo a, grupo b, holgura mínima que se busca (mm), de qué medida depende
    ("Esqueleto con la funda", "resto impreso", "funda", .2, "impresión: una pieza de Ø62,8 a 63,2 en un tubo de Ø63,6"),
    ("Componentes y cables con la funda", "dentro", "funda", .3, "alto de cada componente (hojas de datos) y altura de soldado"),
    ("Componentes con las varillas y sus tuercas", "placas", "varillas", .3, "alto de los componentes de la columna central"),
    ("Componentes entre sí, misma placa", "comp", "comp", .05, "resistencias vecinas: Ø2,4 mm cada 2,54 mm; pueden tocarse, están barnizadas"),
    ("Soldaduras y puentes con la caja de alta tensión", "cobre", "nucleo", .2, "alto de soldadura supuesto: 1,0 mm"),
    ("Cables con piezas", "cable", "piezas", .0, "se apoyan en ellas; funda de Ø0,8 mm, supuesta"),
    ("Cables con cables", "cable", "cable", .0, "son blandos: pueden tocarse, pero no atravesarse"),
    ("Placa en su carril", "fr4", "nucleo", .1, "grueso de la placa: 1,5 mm (Reichelt)"),
    ("Celda con su cuna y con el agujero de la tapa", "BT1", "impresas", .2, "diámetro de la celda: 18,4 mm como máximo (Samsung)"),
    ("Generador con su cámara", "U10", "nucleo", .2, "medidas del vendedor: 42 x 25 x 21 mm, sin hoja de datos"),
    ("R30 y R31 en su canal", "R30R31", "nucleo", .3, "hoja de datos de Ohmite, medidas máximas"),
    ("R33, R34 y R35 en su compartimento", "R33", "nucleo", .2, "hoja de datos de Vishay, medidas máximas"),
    ("GPS en su marco", "U9", "impresas", .05, "medidas de tiendas: 22 x 20 x 6 mm; falta la hoja de datos de Beitian"),
    ("microSD en sus patas", "U8", "impresas", .05, "ficha de Adafruit"),
    ("BME280 y U1 entre sus pestañas", "U1U6", "impresas", .04, "medidas de tiendas; U1, supuesta"),
    ("Piezas de la tapa en sus agujeros", "tapa", "impresas", .05, "interruptores de 10 x 2,5 mm (APEM); zumbador: Ø12 (Mallory)"),
    ("Anillo en su rebaje", "anillo", "impresas", .15, "tubo de Ø4 doblado a mano"),
    ("Varillas de acero en sus agujeros", "varilla", "impresas", .15, "varilla M3 normalizada"),
]


def grupos(S, pos):
    es = lambda *n: [s for s in S if s.ref in n]
    imp = [s for s in S if s.tipo == "impresa"]
    fu = [s for s in imp if s.ref == "Cuerpo (funda)"]
    comp = [s for s in S if s.ref in pos]
    cab = [s for s in S if s.tipo == "cable" and s.ref not in ("W44", "W49")]
    corta = lambda s: mu.Solido(s.nombre, s.tipo, s.ref, s.mat, s.m ^ caja(-50, 50, -50, 50, 2.6, 111.8), s.grupo)      # sin los apoyos previstos: el labio y el borde de la base
    blando = {"cable", "conductor", "puente", "cobre"}
    return {
        "resto impreso": [corta(s) for s in imp if s.ref not in ("Cuerpo (funda)", "Tapita de la celda", "Soporte del hilo")], "funda": [corta(s) for s in fu], "impresas": [s for s in imp if s.ref != "Cuerpo (funda)"],
        "dentro": [s for s in S if s.tipo not in ("impresa", "cobre", "conductor") and s.grupo != "Paracaídas" and not s.ref.startswith("Placa")],
        "placas": comp, "comp": comp, "varillas": [s for s in S if s.ref.startswith(("Varilla M3", "Tuercas M3", "Terminal de masa"))],
        "cobre": [s for s in S if s.tipo == "puente" or s.ref.startswith("Soldaduras")], "nucleo": [s for s in imp if s.ref in ("Núcleo", "Tapa de la caja de alta tensión", "Separador")],
        "cable": cab, "piezas": [s for s in S if s.tipo not in blando | {"soldadura"} and not s.ref.startswith("Placa")], "fr4": [s for s in S if s.mat == "fr4"],
        "BT1": es("BT1"), "U10": es("U10"), "R30R31": es("R30", "R31"), "R33": es("R33", "R34", "R35"), "U9": es("U9"), "U8": es("U8"), "U1U6": es("U1", "U6"),
        "tapa": es("S1", "S2", "D2", "D3", "D10", "BZ1", "J1"), "anillo": es("Anillo X1"), "varilla": [s for s in S if s.ref.startswith("Varilla M3")]}


def holguras(S, P, pos, L):
    U = uniones(P, pos, L)
    D = grupos(S, pos)
    filas = []
    for n, a, b, busca, nota in ZONAS:
        salta = lambda x, y: frozenset((x.ref, y.ref)) in U or x.ref == y.ref or (a == "comp" and pos[x.ref][0] != pos[y.ref][0])
        g, x, y = hueco(D[a], D[b], salta)
        filas.append([n, round(g, 2), busca, f"{x} / {y}", nota, "sí" if g >= busca - 1e-3 else "NO"])
    return filas


# medida supuesta de cada pieza y cuánto podría variar de verdad (mm), según las fichas de otras tiendas
DUDA = dict(U10=("42 x 25 x 21 mm, del vendedor", 1.0), U7=("28 x 17 mm; otros anuncios dan 30 x 20 x 5", 3.0), U5=("adaptador de 27,7 x 20,4 mm, de otro vendedor", 1.0), U4=("51,31 x 28,17 mm, dibujo de Joy-it", .3),
            U9=("22 x 20 x 6 mm, de tiendas", .5), U8=("22,86 x 25,4 x 3,5 mm, archivos de Adafruit", .3), U6=("15,4 x 11,6 x 2,4 mm, de tiendas", .5), U1=("22 x 8 x 3 mm, supuesto", 2.0), BT1=("Ø18,4 x 65,0 mm como máximo, Samsung", .1),
            BZ1=("Ø12 x 9,5 mm, plano de Mallory", .2), S1=("10 x 2,5 x 6 mm, plano de APEM", .2), S2=("10 x 2,5 x 6 mm, plano de APEM", .2), J1=("cabecera de 5,1 x 2,5 mm, típica", .3), F1=("Ø12,0 x 3,0 mm como máximo, Bourns", .1),
            F2=("Ø7,9 x 3,1 mm como máximo, Bourns", .1), Q1=("IPAK, hoja de datos", .2), Q2=("IPAK, hoja de datos", .2), U2=("13,1 x 8,1 x 3 mm, Pololu", .2), U3=("13,1 x 8,1 x 3 mm, Pololu", .2), C1=("Ø6,3 x 11 mm, típico", .5), C16=("Ø6,3 x 11 mm, típico", .5),
            C3=("Ø6,3 x 11 mm, típico", .5), C15=("Ø6,3 x 11 mm, típico", .5), C19=("Ø5 x 11 mm, típico", .5), R30=("27,4 x 8,6 x 2,5 mm, máximo de Ohmite", .1), R31=("27,4 x 8,6 x 2,5 mm, máximo de Ohmite", .1), R33=("Ø4,0 x 9,0 mm, máximo de Vishay", .1))
JUNTAS = dict(U10=("U10", "Cinta de cobre"), J1=("J1", "J1 puente"))
EJES = {"+x": (1, 0, 0), "-x": (-1, 0, 0), "+y": (0, 1, 0), "-y": (0, -1, 0), "+z": (0, 0, 1), "-z": (0, 0, -1)}
PASOS = (.1, .2, .3, .5, .75, 1., 1.5, 2., 3.)


def crece(S, P, pos, L):
    """Cuánto puede crecer cada pieza hacia cada lado antes de tocar a otra: se empuja su cuerpo poco a poco."""
    U = uniones(P, pos, L)
    CUERPO = {"estano", "oro"}       # patillas y soldaduras no crecen
    tareas = []
    for r in DUDA:
        yo = [s for s in S if s.ref in JUNTAS.get(r, (r,)) and s.mat not in CUERPO]
        m = une([s.m for s in yo])
        b = np.array(m.bounding_box())
        lo, hi = b[:3] - 3.2, b[3:] + 3.2
        otros = [s for s in S if s.ref not in JUNTAS.get(r, (r,)) and (s.lo < hi).all() and (s.hi > lo).all() and frozenset((s.ref, r)) not in U and not s.ref.startswith("Soldaduras")
                 and s.tipo not in ("cobre", "conductor") and not (r in pos and s.ref == "Placa " + pos[r][0])]
        for e, d in EJES.items():
            tareas.append((r, e, np.array(d, float), m, otros))

    def uno(t):
        r, e, d, m, otros = t
        for p in PASOS:
            for s in otros:
                if s.tipo in ("cable", "puente") and p < .3:      # los cables son blandos: ceden un poco
                    continue
                if (m.translate(tuple(d * p)) ^ s.m).volume() > .03:
                    return r, e, p, s.nombre
        return r, e, None, ""
    with ThreadPoolExecutor(12) as ex:
        R = list(ex.map(uno, tareas))
    out = []
    for r, (nota, duda) in DUDA.items():
        f = {e: (p, c) for q, e, p, c in R if q == r}
        # cada eje: lo que puede crecer en total es la suma de los dos lados
        ejes = []
        for a in "xyz":
            (p1, c1), (p2, c2) = f["+" + a], f["-" + a]
            libre = sum(0 if p == PASOS[0] else PASOS[PASOS.index(p) - 1] if p else PASOS[-1] for p in (p1, p2))
            ejes.append((round(libre, 2), a, c1 if p1 and (not p2 or p1 <= p2) else c2 or c1))
        m = min(ejes)
        out.append([r, nota, duda, *[x[0] for x in ejes], m[0], m[2], round(m[0] / duda, 1)])
    return sorted(out, key=lambda x: x[-1])


# ------------------------------------------------------------------ sabotaje
def sabotaje(P, W, L, H, pines, S, pos):
    """Fallos metidos a propósito. Cada uno tiene que hacer saltar la comprobación que le toca."""
    import copy
    por = lambda r: [s for s in S if s.ref == r]

    def movida(ref, d):
        return [mu.Solido(s.nombre, s.tipo, s.ref, s.mat, s.m.translate(d), s.grupo, **s.k) if s.ref == ref else s for s in S]
    pr = []
    c = lambda n, S2, solo: pr.append((n, "choques", (lambda R: (len(R), f"{R[0][0].nombre} con {R[0][1].nombre}, {R[0][2]:.2f} mm3" if R else ""))(choques(S2, P, pos, L, solo)[0])))
    c("El generador, 0,5 mm movido hacia +y", movida("U10", (0, .5, 0)), {"U10"})
    c("Una resistencia (R4) soldada una fila más arriba", movida("R4", (0, 0, 2.54)), {"R4"})
    c("La celda, 0,5 mm movida hacia la caja", movida("BT1", (-.5, 0, 0)), {"BT1"})
    c("Un cable (W09) subido 1 mm", movida("W09", (0, 0, 1.)), {"W09"})
    c("Un puente (PA010) corrido 1 mm", movida("PA010", (1.0, 0, 0)), {"PA010"})
    f = contorno([s for s in movida("S2", (-3., 0, 0)) if s.ref == "S2"], P)
    pr.append(("El interruptor S2, 3 mm hacia fuera", "contorno", (len(f), f"{f[0][0]}: {f[0][1]}" if f else "")))
    H2 = [h for h in H if h is not H[20]]
    f = redes(P, pos, pines, L, H2)[0]
    pr.append((f"Falta un puente ({H[20]['id']})", "redes", (len(f), f"{f[0][0]} {f[0][1]}" if f else "")))
    H2 = copy.copy(H)
    H2[20] = dict(H[20], b=next(h for h in H if h["placa"] == H[20]["placa"] and h["red"] != H[20]["red"])["a"])
    f = redes(P, pos, pines, L, H2)[0]
    pr.append((f"Un puente soldado en el agujero de otra red ({H[20]['id']})", "redes", (len(f), f"{f[0][0]} {f[0][1]}" if f else "")))
    w = copy.copy(L[0])
    q = np.array(w["pts"])
    i = len(q) // 2
    w["pts"] = np.vstack([q[:i], q[i] + [1.2, 0, .2], q[i] + [0, 0, .5], q[i + 1:]])
    f = [r for r in radios([w]) if r[2] < r[3]]
    pr.append((f"Un cable ({w['id']}) doblado en pico", "radios", (len(f), f"radio de {f[0][2]} mm" if f else "")))
    S2 = [mu.Solido(s.nombre, s.tipo, s.ref, s.mat, s.m - caja(4.0, 6.2, -5, 5, 43, 47.6), s.grupo, **s.k) if s.ref == "Núcleo" else s for s in S]
    f = [x for x in alta_tension(S2, P, zmax=60.) if x[3] < LIM_AT]
    pr.append(("La pared entre la caja y la celda, 2 mm más fina", "alta tensión", (len(f), f"{f[0][0]} a {f[0][1]}: {f[0][3]} mm de PLA" if f else "")))
    return pr


LIM_AT = 2.95        # 3 mm menos la precisión del cálculo (polígonos)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    que = sys.argv[1] if len(sys.argv) > 1 else "choques"
    t = time.time()
    P, W, L, H, pines, S = mu.carga()
    pos = __import__("pickle").load((AQUI / "salida/hilos.pkl").open("rb"))["pos"]
    print(f"  {len(S)} sólidos, {time.time() - t:.0f} s", flush=True)
    malo = False
    if que == "choques":
        R, n = choques(S, P, pos, L)
        for a, b, v, c in R:
            print(f"    CHOCAN {a.nombre} ({a.tipo}) | {b.nombre} ({b.tipo}) {v:.2f} mm3 en {np.round(c, 1)}")
        escribe("solucion-choques.csv", ["pieza_a", "tipo_a", "pieza_b", "tipo_b", "volumen_mm3", "zona_xyz"], [[a.nombre, a.tipo, b.nombre, b.tipo, round(v, 3), " ".join(f"{x:.1f}" for x in c)] for a, b, v, c in R])
        f = contorno(S, P)
        r, nr = redes(P, pos, pines, L, H)
        rad = radios(L)
        cerr = [x for x in rad if x[2] < x[3]]
        largo = {x[0]: x for x in rad}
        escribe("solucion-cables.csv", ["cable", "de", "a", "red", "diametro_mm", "largo_mm", "radio_de_curva_minimo_mm", "agujero_de", "agujero_a"],
                [[w["id"], w["a"], w["b"], w["red"], round(2 * w["r"], 2), largo[w["id"]][1], "recto" if largo[w["id"]][2] > 50 else largo[w["id"]][2], *[" ".join(map(str, e)) if e else "" for e in w["ext"]]] for w in L])
        escribe("solucion-puentes.csv", ["puente", "placa", "red", "de_columna", "de_fila", "a_columna", "a_fila", "largo_mm"],
                [[h["id"], h["placa"], h["red"], *h["a"], *h["b"], round(float(np.linalg.norm(np.diff(h["pts"], axis=0), axis=1).sum()), 1)] for h in H])
        escribe("solucion-comprobacion.csv", ["comprobacion", "resultado", "limite", "bien"],
                [["parejas de sólidos comparadas", n, "", "sí"], ["choques", len(R), 0, "NO" if R else "sí"], ["piezas fuera de Ø66 x 115 mm o rozando la funda", len(f), 0, "NO" if f else "sí"],
                 ["redes con un fallo de conexión", len(r), f"0 de {nr}", "NO" if r else "sí"], ["cables con un radio de curva menor que su diámetro", len(cerr), 0, "NO" if cerr else "sí"]])
        print(f"  {n} parejas miradas: {len(R)} choques; contorno: {f or 'bien'}; {nr} redes: {r or 'bien'}; curvas: {cerr or 'bien'}")
        malo = R or f or r or cerr
    elif que == "tension":
        F = alta_tension(S, P)
        escribe("solucion-alta-tension.csv", ["parte_en_tension", "pieza_cercana", "distancia_mm", "pla_que_atraviesa_mm", "desde_xyz", "hasta_xyz", "cumple_3_mm"],
                [[a, b, d, m, *[" ".join(f"{x:.1f}" for x in q) for q in (p1, p2)], "sí" if m >= LIM_AT else "NO"] for a, b, d, m, p1, p2 in F])
        malo = [f for f in F if f[3] < LIM_AT]
        print(f"  alta tensión: {len(F)} parejas a menos de 20 mm; mínimo {F[0][3]} mm de PLA ({F[0][0]} - {F[0][1]}); {len(malo)} no cumplen")
        for f in malo:
            print("   ", *f)
    elif que == "holguras":
        F = holguras(S, P, pos, L)
        for f in F:
            print("   ", *f)
        escribe("solucion-holguras.csv", ["zona", "hueco_minimo_mm", "hueco_buscado_mm", "entre", "de_que_depende", "bien"], F)
        C = crece(S, P, pos, L)
        for f in C:
            print("   ", *f)
        escribe("solucion-que-deja-de-caber.csv", ["pieza", "medida_usada", "duda_mm", "libre_x_mm", "libre_y_mm", "libre_z_mm", "libre_minimo_mm", "con_que_toca", "libre_entre_duda"], C)
        malo = [f for f in F if f[-1] == "NO"]
    elif que == "sabotaje":
        R = sabotaje(P, W, L, H, pines, S, pos)
        for n, k, (v, d) in R:
            print(f"    {'DETECTADO' if v else 'NO DETECTADO'}  {n}  [{k}]  {d}")
        escribe("solucion-sabotaje.csv", ["fallo_metido_a_proposito", "comprobacion", "detectado", "que_dice"], [[n, k, "sí" if v else "NO", d] for n, k, (v, d) in R])
        malo = [r for r in R if not r[2][0]]
    print(f"  {'MAL' if malo else 'BIEN'}: {que}, {time.time() - t:.0f} s")
    sys.exit(bool(malo))
