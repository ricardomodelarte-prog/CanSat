"""Coloca los componentes en las dos PCB con el mismo programa de la v4 (colocar_v4.py) y cuatro reglas más.

  1. Debajo de la antena del ESP32 no va nada.
  2. Cada condensador, junto a las patillas de alimentación de su módulo (o a los agujeros de su cable).
  3. Los agujeros de los cables y sus números ocupan 6,4 mm arriba, en dos filas con su rótulo.

  4. Al final, las piezas que han quedado casi pegadas se separan unas décimas (afloja).

    python colocar_pcb.py [AB] [pasos] [semillas] [primera] [--guarda]

Busca al azar, así que cada vez sale una colocación distinta. La escribe en salida/posiciones-nuevas.csv y dice si es buena. La que se usa
es posiciones-pcb.csv (A: semilla 62; B: semilla 500); solo se cambia con --guarda, y entonces hay que repetir hacer_pcb.py y hacer_v4_pcb.py.
"""
import csv
import math
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import variante   # noqa: F401  (primero: prepara los programas de la v4)
import colocar_v4 as co
import componentes_v4 as cp
import numba as nb
import numpy as np
from piezas_v4 import G, z_fila

AQUI = variante.AQUI
CSV = AQUI / "posiciones-pcb.csv"
P = co.P
CABLES = 6.4 / G         # filas de arriba que se quedan los cables y sus números
# condensador (u otra pieza) -> módulo al que sirve: (patilla +, patilla GND, peso)
JUNTO = dict(C7=("U5.1", "U5.2", 3), C8=("U5.1", "U5.2", 8), C1=("U2.1", "U2.2", 3), C2=("U2.1", "U2.2", 4), C3=("D1.1", "U2.2", 3), C4=("D1.1", "U2.2", 4), C15=("U3.1", "U3.2", 5),
             C16=("U3.3", "U3.2", 3), C17=("U3.3", "U3.2", 4), C12=("U7.1", "U7.2", 5), C19=("R24.1", "R24.2", 1.5), C20=("U7.10", "U7.2", 3), C21=("U7.7", "U7.10", 5), C22=("U7.8", "U7.10", 1.5), C23=("U7.8", "U7.10", 3),
             C24=("U7.9", "U7.2", 3), C18=("FB2.1", None, 2))
ARRIBA = dict(C9=2, C10=3, C11=3, C13=2, C14=3)      # su módulo va con cables: lo más cerca posible de la fila de cables


def zonas(k):
    q = [list(x) for x in ZONAS_V4(k)]
    for x in q:
        if x[:2] == [-99, 99] and x[3] == 200:
            x[2] = P.zPl1 - CABLES * G
    if k == "A":         # antena del ESP32: 18 mm de ancho y desde 6,5 mm por encima del borde del módulo hasta el borde de la placa
        q.append([U4_U - 9, U4_U + 9, 0, ANT1, 0])
    return q


_c = lambda u: round(u / G + (P.cols - 1) / 2, 4)
_f = lambda y: round((y - G / 2) / G, 4)
U4_U, U4_Y = 9.8, 14.76                   # ESP32: centro de la placa (lo más a la derecha que deja la funda) y patillas de arriba, a 14,76 mm del borde
U5_U, U5_Y = -22.7, 27.0                  # Ra-02: centro de su primera almohadilla
ANT0 = P.zPl1 - U4_Y - 14 * G - 6.15      # borde de abajo del módulo ESP32
ANT1 = ANT0 + 6.5
ZONAS_V4, FIJOS_V4 = co.prohibidas, co.fijos
co.prohibidas = zonas


def fijos():
    q = FIJOS_V4()
    q["U4"] = ("A", _c(U4_U - 25.25 / 2), _f(U4_Y), 0, 0)
    q["U5"] = ("A", _c(U5_U), _f(U5_Y), 0, 0)
    return q


co.fijos = fijos
co.RESERVA = CABLES
co.CANTO.update(U4=2.4, U5=1.0)


def extra(redes, ix):
    """Redes de mentira que tiran de cada condensador hacia su módulo."""
    n = []
    for c, (mas, gnd, w) in JUNTO.items():
        for i, p in ((0, mas), (1, gnd)):
            if p and c in ix and p.split(".")[0] in ix:
                redes[f"*{c}{i}"] = [(ix[c], i), (ix[p.split(".")[0]], cp.indice(p))]
                PESO[f"*{c}{i}"] = w if i == 0 else .6 * w
                n.append(f"*{c}{i}")
    for c, w in ARRIBA.items():
        if c in ix:
            redes[f"*{c}^"] = [(ix[c], 0)]
            PESO[f"*{c}^"] = w
            SUBE.add(f"*{c}^")
            n.append(f"*{c}^")
    return n


PESO, SUBE = {}, set()
co.extra, co.PESO, co.SUBE = extra, PESO, SUBE


def lee(f=None):
    return {f["pieza"]: (f["placa"], *(float(f[k]) for k in ("columna", "fila")), *(int(f[k]) for k in ("forma", "giro"))) for f in csv.DictReader((f or CSV).open(encoding="utf-8"), delimiter=";")}


@nb.njit(cache=True, nogil=True)
def _separa(B, m, lim, reg, hueco, vueltas):
    n = len(B)
    X, D = np.zeros((n, 2)), np.zeros((n, 2))
    for _ in range(vueltas):
        D[:] = 0
        for i in range(n):
            if m[i] == 0:
                continue
            a0, a1, c0, c1 = B[i, 0] + X[i, 0], B[i, 1] + X[i, 0], B[i, 2] + X[i, 1], B[i, 3] + X[i, 1]
            D[i, 0] += max(0., -lim[i] - a0) - max(0., a1 - lim[i])
            for q in range(len(reg)):
                if B[i, 4] > reg[q, 4]:
                    e, f = min(a1, reg[q, 1]) - max(a0, reg[q, 0]), min(c1, reg[q, 3]) - max(c0, reg[q, 2])
                    if min(e, f) > -.01:
                        if e < f:
                            D[i, 0] += (e + .01) * (1. if a0 + a1 > reg[q, 0] + reg[q, 1] else -1.)
                        else:
                            D[i, 1] += (f + .01) * (1. if c0 + c1 > reg[q, 2] + reg[q, 3] else -1.)
            for k in range(n):
                if k != i:
                    b0, b1, d0, d1 = B[k, 0] + X[k, 0], B[k, 1] + X[k, 0], B[k, 2] + X[k, 1], B[k, 3] + X[k, 1]
                    e, f = min(a1, b1) - max(a0, b0), min(c1, d1) - max(c0, d0)
                    if min(e, f) > -hueco:
                        w = .25 if m[k] else .5
                        if e < f:
                            D[i, 0] += w * (e + hueco) * (1. if a0 + a1 > b0 + b1 else -1.)
                        else:
                            D[i, 1] += w * (f + hueco) * (1. if c0 + c1 > d0 + d1 else -1.)
        X += .8 * D
        if np.abs(D).max() < 1e-3:
            break
    return X


def afloja(pos, hueco=.30, vueltas=20000):
    """La búsqueda deja algunas piezas casi pegadas. En una PCB no hace falta seguir la rejilla: aquí se separan unas décimas, hasta que haya
    «hueco» mm entre las cajas de dos piezas vecinas (o lo que quepa). Devuelve las posiciones y lo que más se ha movido una pieza."""
    pos, mas = dict(pos), 0.
    for k in "AB":
        R = [r for r in pos if pos[r][0] == k]
        if not R:
            continue
        fijas = set(fijos())
        B = []
        for r in R:
            _, c, f, fo, g = pos[r]
            _, _, (a, b, c0, d), h = cp.gira(cp.formas(r)[fo], g)
            B.append((a + cp.u_col(c, P), b + cp.u_col(c, P), c0 + z_fila(f, P), d + z_fila(f, P), co.CANTO.get(r, h)))
        B = np.array(B)
        lim = np.minimum(23.9, np.sqrt(np.maximum(1., (P.Resq - .1) ** 2 - (P.yOut + B[:, 4]) ** 2))) - .01
        X = _separa(B, np.array([0. if r in fijas else 1. for r in R]), lim, prohibidas_de(k), hueco, vueltas)
        for r, (x, z) in zip(R, X):
            v = pos[r]
            pos[r] = (k, round(v[1] + float(x) / G, 4), round(v[2] - float(z) / G, 4), *v[3:])
        mas = max(mas, float(np.abs(X).max()))
    return pos, mas


def nota(m, l, o):
    """Lo buena que es una colocación (menos es mejor): lo que queda entre las piezas al separarlas, los condensadores lejos de su módulo y el largo de las conexiones."""
    q, _ = afloja(o)
    k = next(iter(o.values()))[0]
    g = hueco_minimo(q)[k][0]
    s = sum((2 if cp.VAL[c].startswith("100 nF") else 1) * max(0., d - (6 if cp.VAL[c].startswith("100 nF") else 10)) for c, d in distancias(q).items())
    return 400 * max(0., .15 - g) + 40 * max(0., .3 - g) + 100 * len([x for x in co.detalle(q) if x[1] not in fijos()]) + s + .01 * l


def prohibidas_de(k):
    return np.array(co.prohibidas(k), float)


def hueco_minimo(pos):
    """El par de cajas más cercano de cada placa: (mm, pieza, pieza)."""
    out = {}
    for k in sorted({v[0] for v in pos.values()}):
        L = []
        for r, (kk, c, f, fo, g) in pos.items():
            if kk == k:
                _, _, (a, b, c0, d), _ = cp.gira(cp.formas(r)[fo], g)
                L.append((r, a + cp.u_col(c, P), b + cp.u_col(c, P), c0 + z_fila(f, P), d + z_fila(f, P)))
        out[k] = min((round(max(max(p[1], q[1]) - min(p[2], q[2]), max(p[3], q[3]) - min(p[4], q[4])), 2), p[0], q[0]) for i, p in enumerate(L) for q in L[i + 1:])
    return out


def distancias(pos):
    """De cada condensador a la patilla que alimenta, en mm."""
    pin = lambda q: (lambda r, i: (lambda v: np.array([cp.u_col(v[1] + cp.gira(cp.formas(r)[v[3]], v[4])[1][i][0], P), z_fila(v[2] + cp.gira(cp.formas(r)[v[3]], v[4])[1][i][1], P)]))(pos[r]))(q.split(".")[0], cp.indice(q))
    return {c: round(float(np.linalg.norm(pin(c + ".1") - pin(m))), 1) for c, (m, *_) in JUNTO.items() if c in pos and m.split(".")[0] in pos}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    a = [x for x in sys.argv[1:] if x != "--guarda"] + [None] * 4
    cuales, pasos, semillas, desde = a[0] or "AB", int(float(a[1] or 32e6)), int(a[2] or 8), int(a[3] or 0)
    t = time.time()
    pos = lee()
    for k in cuales:
        co.coloca(k, 1, 1000)                     # calienta el compilador
        o, m, l = co.coloca(k, semillas, pasos, nota=nota, desde=desde)
        o, mas = afloja(o, dict(A=.35, B=.26)[k])
        print(f"  placa {k}: conexiones {l:.0f} mm; nota {nota(m, l, o):.0f} (menos de 200 suele valer); piezas separadas hasta {mas:.2f} mm")
        pos.update(o)
    print(f"  cajas más cercanas: {hueco_minimo(pos)}")
    co.SAL = CSV if "--guarda" in sys.argv else AQUI / "salida/posiciones-nuevas.csv"
    co.guarda({r: pos[r] for r in cp.PLACA})
    for x in co.detalle(pos):
        if x[1] not in fijos():
            print("    FUERA DE SITIO", *x)
    print("  del condensador a su módulo (mm):", distancias(pos))
    print(f"  {co.SAL.name}, {time.time() - t:.0f} s")
