"""Propuesta de recolocación SIN choques. No cambia el .fs ni la guía: solo calcula y comprueba.

  python propuesta.py            busca sitio a las piezas de las dos placas, comprueba y escribe informe/propuesta.md
  python propuesta.py --sin-buscar   usa las posiciones ya encontradas
Cada componente de placa se trata como una caja con su altura (la mayor que ocupa): si las cajas no se tocan, las piezas tampoco.
NO traza los cables.
"""
import csv
import math
import pickle
import re
import sys
from types import SimpleNamespace

import manifold3d as m3
import numba as nb
import numpy as np

import cables as cb
import componentes as cp
import piezas as pz
from piezas import caja, cilz

# ---------------------------------------------------------------- lo que cambia
CAMBIOS = dict(   # parámetros de CanSatPiezas: valor nuevo
    separacionPlacas=31.6, anchoPlaca=52.0, grosorPlaca=1.5,
    celdaD=18.4, celdaX=15.9, celdaAlto=65.6, sueloCelda=0.8,
    sdL=25.4, sdW=22.8, sdH=3.8,
    bmeL=15.4, bmeW=11.6, bmeH=2.4, bmeX=29.5, apilarU1SobreBME=False, u1X=29.8, u1Z=63.0,
    grosorTapaCaja=2.0, enchufeTapaCaja=1.0, extraCajaAlto=7.4,
    swAncho=10.0, s1X=-16.2, s2X=-4.8, s1Y=-20.5, s2Y=-20.5, ledX0=4.2, ledY=-21.5,
    j1Angulo=-25.0, j1Ancho=8.0, j1Alto=12.0, buzY=24.1, guiaDerX0=5.3, usbAngulo=141.0, usbZ=62.5, usbAlto=12.0)
SUELO_CAJA = 2.0              # suelo de la caja (debajo está el separador: 5 mm de PLA en total)
CAJA_X1 = 5.0                 # cara derecha de la caja
CAJA_R = 31.4                 # cara izquierda: arco pegado al cuerpo
GEN_X = -10.75                # centro del generador
HV = (-25.35, 7.0)            # bajada del cable de alta tensión
MODULO_H, U3_H = 1.0, 0.5     # hueco entre módulo y placa (pines sin su separador de plástico)
RLIM = 31.6                   # radio máximo de cualquier pieza (el cuerpo tiene 31,8)
G = 2.54

P = pz.leer_parametros(CAMBIOS)
M = cp.leer_medidas()
M.update(separacionPlacas=P.separacionPlacas, anchoPlaca=P.anchoPlaca)
YF = P.separacionPlacas / 2 + P.grosorPlaca / 2      # cara de componentes
Z0 = 43 + P.altoPlaca / 2 - 12.5 * G                 # altura de la fila 26
NCOL = dict(A=19, B=20)
POS = cp.leer_posiciones()
CAMBIAN = ["U7", "C12", "C21"]   # pasan de la placa B a la A: el conversor y dos condensadores suyos
for _r in CAMBIAN:
    POS[_r] = ("A", *POS[_r][1:])


def u_de(k, c):
    return (c - (NCOL[k] - 1) / 2) * G


def z_de(f):
    return Z0 + (25 - f) * G


# ---------------------------------------------------------------- módulos en sitio fijo: cajas (u0, u1, z0, z1, h) y patillas (col, fila)
def fijos():
    F = {}
    p = [(3 + i, 23) for i in range(15)] + [(3 + i, 13) for i in range(15)]          # U4, antena a la derecha (+x)
    zc = (z_de(13) + z_de(23)) / 2
    L, A = M["esp_largo"], M["esp_ancho"]
    a = u_de("A", 3) - .72 * (L - 14 * G)
    F["U4"] = ("A", p, [(a, a + L, zc - A / 2, zc + A / 2, MODULO_H + 2.5), (a, a + 6.9, zc - 9, zc + 9, MODULO_H + 2.5), (a + 6.9, a + 25.5, zc - 9, zc + 9, MODULO_H + 4.8), (a + L - 5.6, a + L - 1.4, zc - 9.8, zc + 9.8, MODULO_H + 3.7), (a + L - 5.4, a + L + .6, zc - 3.75, zc + 3.75, MODULO_H + 4.3)])
    p = [(10 + i, 12) for i in range(8)]                                              # U5
    uc, z = u_de("A", 13.5), z_de(12) - .6 * G
    L, A = M["ra02_largo"], M["ra02_ancho"]
    F["U5"] = ("A", p, [(uc - L / 2, uc + L / 2, z, z + A, MODULO_H + 2.2), (uc - 7.5, uc + 7.5, z, z + A, MODULO_H + 4.4)])
    p = [(0, 2 + i) for i in range(10)]                                               # U7 de pie, en la placa A
    u, z = u_de("A", 0), z_de(6.5)
    F["U7"] = ("A", p, [(u - 1.4, u - 1.4 + M["ads_ancho"], z - M["ads_largo"] / 2, z + M["ads_largo"] / 2, MODULO_H + 2.6)])
    p = [(6, 8), (12, 8), (6, 22), (12, 22)]                                          # U3
    uc, zc, h = u_de("B", 9), z_de(15), U3_H + 1.2
    A, L = M["mt_ancho"], M["mt_largo"]
    F["U3"] = ("B", p, [(uc - A / 2, uc + A / 2, zc - L / 2, zc + L / 2, h + .9), (uc - 6.5, uc + 3.6, zc - 7.5, zc + 9.7, h + 3.7),
                        (uc + 2.4, uc + 7.2, zc - 10.5, zc - 1, h + .3 + M["mt_pot_alto"]), (uc + 3.7, uc + 5.9, zc - 10.3, zc - 8.1, h + M["mt_pot_alto"] + 1.1)])
    return F


# ---------------------------------------------------------------- piezas que se mueven: formas posibles
def formas(ref, pines, val):
    """[(nombre, patillas [(dc, df)], (du0, du1, dz0, dz1) desde la patilla 1, altura)]; dz hacia arriba, df hacia abajo."""
    t = re.match(r"[A-Z]+", ref)[0]
    ax = lambda n, d, h, nom="tumbada": (nom, [(0, 0), (n, 0)], (-.35, n * G + .35, -d / 2, d / 2), h)
    if t == "R":
        r = M["res_d"] / 2
        return [ax(4, M["res_d"] + .1, 2.6), ("de pie", [(0, 0), (1, 0)], (-r - .05, G + .35, -r - .05, r + .05), 8.7)]
    if t == "D" and val.startswith("P6KE"):
        return [ax(4, 3.1, 3.3), ("de pie", [(0, 0), (1, 0)], (-1.55, G + .35, -1.55, 1.55), 9.4)]
    if t == "D" and val == "1N5817":
        return [ax(4, 2.8, 3.0), ("de pie", [(0, 0), (1, 0)], (-1.4, G + .35, -1.4, 1.4), 8.2)]
    if t == "D":
        return [ax(3, 2.0, 2.2), ("de pie", [(0, 0), (1, 0)], (-1, G + .35, -1, 1), 6.9)]
    if t == "FB":
        return [ax(4, M["fb_d"] + .1, 4.0), ("de pie", [(0, 0), (1, 0)], (-1.9, G + .35, -1.9, 1.9), 9.4)]
    if t == "C" and "uF" in val and val != "1 uF":
        d = (M["elco100_d"] if val.startswith("100") else M["elco47_d"]) + .1
        return [("de pie", [(0, 0), (1, 0)], (G / 2 - d / 2, G / 2 + d / 2, -d / 2, d / 2), M["elco_alto"] + .5),
                ("tumbado", [(0, 0), (1, 0)], (G / 2 - d / 2, G / 2 + d / 2, -.5, M["elco_alto"] + 2), d + .2)]
    if t == "C":
        a = (5.8 if val == "1 uF" else 5.6) / 2
        return [("de pie", [(0, 0), (2, 0)], (G - a, G + a, -1.2, 1.2), 5.8)]
    if t == "F":
        d = M[ref.lower() + "_d"] + .2
        return [("tumbado", [(0, 0), (2, 0)], (G - d / 2, G + d / 2, -.6, d + 2), 3.5), ("de pie", [(0, 0), (2, 0)], (G - d / 2, G + d / 2, -1.6, 1.6), d + .5)]
    if t == "Q" and val.startswith("IRF"):
        return [("tumbado", [(0, 0), (1, 0), (2, 0)], (G - 5.35, G + 5.35, -.6, M["to220_alto"] + 3), M["to220_fondo"] + .5)]
    if t == "Q":
        return [("de pie", [(0, 0), (1, 0), (2, 0)], (G - 2.9, G + 2.9, -2.35, 2.35), 7.8)]
    if ref == "U2":
        return [("plano", [(0, 0), (1, 0), (2, 0)], (G - 6.6, G + 6.6, -1.1, 7.1), MODULO_H + 2.9)]
    raise KeyError(ref)


def gira(fo, g):
    n, p, (a, b, c, d), h = fo
    for _ in range(g):
        p = [(-df, dc) for dc, df in p]     # 90 grados: derecha -> abajo
        a, b, c, d = c, d, -b, -a
    return n, p, (a, b, c, d), h


def prohibidas(k):
    """Cajas (u0, u1, z0, z1, h libre) donde no cabe cualquier cosa: guías del separador y lo que cuelga de la tapa."""
    s = -1 if k == "A" else 1     # u = s·x
    x = lambda a, b: tuple(sorted((s * a, s * b)))
    q = [(*x(P.guiaDerX0 - .2, P.guiaDerX1 + .2), 40, 49.2, 0), (*x(P.guiaIzqX0 - .2, P.guiaIzqX1 + .2), 40, 49.2, 0)]
    if k == "A":
        q += [(-7.8, 7.8, 97.3, 112, 0), (*x(P.antenaX - 2, P.antenaX + 2), 94, 112, 2.6), (*x(P.cuerdaX - 2.3, P.cuerdaX + 2.3), 106, 112, 3)]
    else:
        q += [(-21.6, 21.6, 104.3, 112, 1.2), (-21.6, 21.6, 101.4, 104.3, 3.2)]
    return q


# ---------------------------------------------------------------- búsqueda (recocido simulado)
@nb.njit(cache=True)
def coste1(i, est, tab, nreg, reg, yf, rlim):
    k, c = est[i, 0], est[i, 1]
    t = tab[i, k]
    s = 0.
    a, b, z0, z1, h = t[0] + c * 2.54, t[1] + c * 2.54, t[2] - est[i, 2] * 2.54, t[3] - est[i, 2] * 2.54, t[4]
    m = max(-a, b)
    s += 40 * max(0., math.sqrt(m * m + (yf + h) ** 2) - rlim)
    s += 40 * max(0., z1 - 110.) + 40 * max(0., 43.2 - z0) + 40 * max(0., m - 26.)
    for j in range(nreg):
        q = reg[j]
        if h > q[4]:
            u, v = min(b, q[1]) - max(a, q[0]), min(z1, q[3]) - max(z0, q[2])
            if u > 0 and v > 0:
                s += 3 + 10 * min(u, v) + u * v
    return s


@nb.njit(cache=True)
def solape(i, j, est, tab, g):
    p, q = tab[i, est[i, 0]], tab[j, est[j, 0]]
    du, dz = (est[i, 1] - est[j, 1]) * 2.54, (est[j, 2] - est[i, 2]) * 2.54
    u = min(p[1] + du, q[1]) - max(p[0] + du, q[0]) + g
    v = min(p[3] + dz, q[3]) - max(p[2] + dz, q[2]) + g
    return 3 + 10 * min(u, v) + u * v if u > 0 and v > 0 else 0.


@nb.njit(cache=True)
def busca(n, nf, tab, pin, reg, nreg, red, nred, ptr, lst, ncol, yf, rlim, pasos, sem, peso, g):
    np.random.seed(sem)
    est = np.zeros((n, 3), np.int64)
    for i in range(n):
        est[i] = (np.random.randint(nf[i]), np.random.randint(ncol), np.random.randint(2, 24))

    def largo(i, est):
        s = 0.
        for a in range(ptr[i], ptr[i + 1]):
            r = red[lst[a]]
            x1, z1 = pin[int(r[0]), est[int(r[0]), 0], int(r[1])] if r[0] >= 0 else r[1:3]
            if r[0] >= 0:
                x1, z1 = x1 + est[int(r[0]), 1] * 2.54, z1 - est[int(r[0]), 2] * 2.54
            if r[3] >= 0:
                x2, z2 = pin[int(r[3]), est[int(r[3]), 0], int(r[4])]
                x2, z2 = x2 + est[int(r[3]), 1] * 2.54, z2 - est[int(r[3]), 2] * 2.54
            else:
                x2, z2 = r[4], r[5]
            s += abs(x1 - x2) + abs(z1 - z2)
        return s

    def mal(i, est):
        s = coste1(i, est, tab, nreg, reg, yf, rlim)
        for j in range(n):
            if j != i:
                s += solape(i, j, est, tab, g)
        return s
    T0, T1 = 20., .12
    for p in range(pasos):
        T = T0 * (T1 / T0) ** (p / pasos)
        i = np.random.randint(n)
        j = -1
        w = np.random.random()
        v0 = est[i].copy()
        if w < .15:
            j = np.random.randint(n)
            if j == i:
                continue
            v1 = est[j].copy()
        c0 = mal(i, est) + peso * largo(i, est)
        if j >= 0:
            c0 += mal(j, est) + peso * largo(j, est)
            est[i, 1:], est[j, 1:] = v1[1:], v0[1:]
        elif w < .35:
            est[i, 0] = np.random.randint(nf[i])
        elif w < .9:
            d = 1 + int(8 * T / T0 + 1)
            est[i, 1] = min(ncol - 1, max(0, est[i, 1] + np.random.randint(-d, d + 1)))
            est[i, 2] = min(25, max(0, est[i, 2] + np.random.randint(-d, d + 1)))
        else:
            est[i] = (np.random.randint(nf[i]), np.random.randint(ncol), np.random.randint(0, 26))
        c1 = mal(i, est) + peso * largo(i, est)
        if j >= 0:
            c1 += mal(j, est) + peso * largo(j, est)
        if c1 > c0 and np.random.random() > math.exp((c0 - c1) / T):
            est[i] = v0
            if j >= 0:
                est[j] = v1
    tot = 0.
    lar = 0.
    for i in range(n):
        tot += mal(i, est)
        lar += largo(i, est)
    return est, tot, lar


def conexiones():
    """Pares de patillas unidas (puentes y cables)."""
    s = [(f["de"], f["a"]) for f in cb.leer_puentes()]
    s += [(cb.pata(f["de"]), cb.pata(f["a"])) for f in cb.leer_tabla_cables()]
    return s


def coloca(k, F, semillas=6, pasos=4_000_000):
    mov = [r for r, (p, _, _) in POS.items() if p == k and r not in F]
    fo = {r: [gira(f, g) for f in formas(r, POS[r][1], POS[r][2]) for g in range(4)] for r in mov}
    n, mf = len(mov), max(len(v) for v in fo.values())
    tab, pin, nf = np.zeros((n, mf, 5)), np.zeros((n, mf, 3, 2)), np.array([len(fo[r]) for r in mov])
    for i, r in enumerate(mov):
        for j, (_, pp, (a, b, c, d), h) in enumerate(fo[r]):
            tab[i, j] = (a + u_de(k, 0), b + u_de(k, 0), c + z_de(0), d + z_de(0), h)
            for q, (dc, df) in enumerate(pp):
                pin[i, j, q] = (u_de(k, dc), z_de(df))
    reg = prohibidas(k) + [(a - .15, b + .15, c - .15, d + .15, 0) for r, (p, _, cc) in F.items() if p == k for a, b, c, d, h in cc]
    # patillas que caerían fuera de la placa: bandas laterales
    idx = {r: i for i, r in enumerate(mov)}
    red = []
    s = -1 if k == "A" else 1
    for a, b in conexiones():
        e = []
        for x in (a, b):
            r, q = x.split(".")
            if r in idx:
                e.append((idx[r], int(q) - 1, 0))
            elif r in F and q.isdigit() and int(q) <= len(F[r][1]):
                kk, pp, _ = F[r]
                c, f = pp[int(q) - 1]
                e.append((-1, u_de(kk, c) * (1 if kk == k else -1), z_de(f)))
            elif r in ("S1", "S2", "D2", "D3", "D10"):
                e.append((-1, s * (P.s1X if r == "S1" else P.s2X if r == "S2" else P.ledX0 + 7), 103))
            elif r in ("BT1", "U1", "U6", "J1"):
                e.append((-1, s * 25, 100 if r != "U6" else 60))
        if len(e) == 2 and max(e[0][0], e[1][0]) >= 0:
            red.append([float(v) for v in (*e[0], *e[1])])
    red = np.array(red)
    lst = [[j for j, r in enumerate(red) if i in (r[0] if r[0] >= 0 else -9, r[3] if r[3] >= 0 else -9)] for i in range(n)]
    ptr = np.cumsum([0] + [len(x) for x in lst])
    lst = np.array([j for x in lst for j in x], np.int64)
    reg = np.array(reg, float)
    from concurrent.futures import ProcessPoolExecutor
    ar = [(n, nf, tab, pin, reg, len(reg), red, len(red), ptr, lst, NCOL[k], YF, RLIM, pasos, s_, .05, .12) for s_ in range(semillas)]
    with ProcessPoolExecutor(min(8, semillas)) as ex:
        res = list(ex.map(_busca, ar))
    est, mal, lar = min(res, key=lambda r: (round(r[1], 3), r[2]))
    print(f"  placa {k}: {n} piezas, penalización {mal:.2f} (todas: {[round(r[1], 1) for r in res]}), conexiones {lar:.0f} mm", flush=True)
    out = {}
    for i, r in enumerate(mov):
        j, c, f = map(int, est[i])
        nom, pp, _, h = fo[r][j]
        a, b, c0, d, _ = tab[i, j]
        out[r] = (k, [(c + dc, f + df) for dc, df in pp], [(a + c * G, b + c * G, c0 - f * G, d - f * G, h)], nom)
    return out, mal


def _busca(a):
    return busca(*a)


# ---------------------------------------------------------------- comprobación con sólidos
def solidos(col):
    g = pz.derivadas(P)
    imp = pz.crear(P)
    nom = [n for n, _ in pz.leer_tabla()[0]]
    I = dict(zip(nom, imp))
    # caja de alta tensión nueva: tres caras rectas y la cuarta curva, pegada al cuerpo
    zi0, zi1 = 43 + SUELO_CAJA, 43 + SUELO_CAJA + g.iz
    oy, iy = P.genAlto / 2 + .3 + 3, P.genAlto / 2 + .3
    fuera = caja(-40, CAJA_X1, -oy, oy, 43, zi1) ^ cilz(0, 0, CAJA_R, 0, 120)
    hueco = lambda d, z0, z1: caja(-40, CAJA_X1 - 3 - d, -iy + d, iy - d, z0, z1) ^ cilz(0, 0, CAJA_R - 3 - d, 0, 120)
    I["Caja de alta tensión"] = fuera - hueco(0, zi0, zi1 + 1) - cilz(*HV, 2.2, 40, 50) - caja(CAJA_X1 - 4, CAJA_X1 + 1, -3, 3, zi1 - 4, zi1 + 1)
    zl = zi1 + P.grosorTapaCaja
    I["Tapa de la caja de alta tensión"] = (caja(-40, CAJA_X1, -oy, oy, zi1, zl) ^ cilz(0, 0, CAJA_R, 0, 120)) + hueco(.2, zi1 - P.enchufeTapaCaja, zi1 + .1)
    dz = zl - g.zLid
    I["Soporte de la microSD"] = I["Soporte de la microSD"].translate((0, 0, dz))
    x, y = P.cajaX, P.cajaY
    I["Placa separadora con ranuras de placas"] = I["Placa separadora con ranuras de placas"] + cilz(x, y, 3.1, 40, 43) - cilz(*HV, 2.2, 39, 44)
    # la ventana de la microSD sube lo mismo
    b = I["Cuerpo"]
    zs = g.zLid + P.sdSuelo + P.sdH / 2
    v = lambda z, a, h, e: pz.ventana(P.sdAngulo, 31.7 if e else 30, 33.1 if e else 34, a, z - h / 2, z + h / 2)
    b = b + (v(zs, P.sdVentanaAncho + .2, P.sdVentanaAlto + .2, True) ^ pz.tubo(0, 0, 33, 31.8, 0, 113)) - v(zs + dz, P.sdVentanaAncho, P.sdVentanaAlto, False)
    I["Cuerpo"] = b
    out = [(n, "impresa", s) for n, s in I.items()]

    # lo que no va en las placas, con los mismos modelos del render
    P2 = SimpleNamespace(**vars(P))
    E = cp.construir(P2, M)
    ref = {}
    fuera_ = set(POS) | {"Placa A", "Placa B", "Soldaduras A", "Soldaduras B", "Tornillos M3", "J1", "U10", "R30", "R31", "R33", "R34", "R35"}
    for q in E.partes:
        if q["ref"] not in fuera_:
            ref.setdefault(q["ref"], []).append(q["m"])
    ref["U8"] = [s.translate((0, 0, dz)) for s in ref["U8"]]
    for r, l in ref.items():
        out.append((r, "componente", pz.une(l)))
    zg = zi0 + .3
    out.append(("U10", "componente", caja(GEN_X - P.genLargo * 0 - 12.57, GEN_X + 12.57, -10.57, 10.57, zg, zg + P.genLargo)))
    zr = zg + P.genLargo + .3
    L = M["sm104_l"]
    xr = CAJA_X1 - 3 - .3 - L / 2
    for n, s in (("R30", 1), ("R31", -1)):
        out.append((n, "componente", caja(xr - L / 2, xr + L / 2, s * .15, s * (.15 + M["sm104_a"]), zr, zr + M["sm104_g"])))
    zv = zr + M["sm104_g"] + .3
    for n, yy in (("R33", 6), ("R34", 0), ("R35", -6)):
        out.append((n, "componente", pz.cil((GEN_X - 7, yy, zv + 2), (GEN_X + 7, yy, zv + 2), 2)))
    rc = M["cableAT_d"] / 2
    out.append(("W44 (dentro de la caja y en el separador)", "componente", cilz(*HV, rc, 38, zr - .3)))
    for a in g.angT:
        for z in (4.5, 41.5, 108):
            out.append(("Tornillos M3", "tornillo", pz.orificio(a, 28, 32.95, z, 1.45)))
    fr = cp.Marco((0, 0, P.j1Z), (0, 0, 1), (math.sin(math.radians(P.j1Angulo)), -math.cos(math.radians(P.j1Angulo)), 0), (math.cos(math.radians(P.j1Angulo)), math.sin(math.radians(P.j1Angulo)), 0))
    r1 = 32.6
    out.append(("J1", "componente", fr.m(pz.une([caja(-2.54, 2.54, -1.27, 1.27, r1 - 8.6, r1)] + [caja(x - .32, x + .32, -.32, .32, r1 - 11, r1) for x in (-1.27, 1.27)]))))

    # las placas
    for k in "AB":
        s = -1 if k == "A" else 1
        w = lambda a, b, z0, z1, h0, h1: caja(s * a, s * b, -s * (YF + h0), -s * (YF + h1), z0, z1)
        ag = [w(-26, 26, 43, 43 + P.altoPlaca, -P.grosorPlaca, 0)]
        for r, (kk, pp, cc, *_) in col.items():
            if kk != k:
                continue
            out.append((r, "placa " + k, pz.une([w(a, b, z0, z1, .02, h) for a, b, z0, z1, h in cc])))
            ag += [pz.cil((s * u_de(k, c), -s * (YF - 1.4), z_de(f)), (s * u_de(k, c), -s * (YF - P.grosorPlaca - M["soldadura_alto"]), z_de(f)), .85, seg=12) for c, f in pp]
        out.append((f"Placa {k} con sus soldaduras", "tabla", pz.une(ag)))
    return out, E


def choques(sol):
    def normal(a, b):
        s = {a[0], b[0]}
        if "tornillo" in (a[1], b[1]) and any(n.startswith(("Cuerpo", "Tapa sup", "Tapa inf", "Placa sep", "Tornillos")) for n in s):
            return True      # donde tienen que ir sus agujeros
        return s in ({"Giratorio", "Mosquetón"}, {"Giratorio", "Cuerda del paracaídas"}, {"Hilo", "Soporte del hilo"})
    ch = []
    for i, a in enumerate(sol):
        p = a[2].bounding_box()
        for b in sol[i + 1:]:
            q = b[2].bounding_box()
            if all(p[j] < q[j + 3] and q[j] < p[j + 3] for j in range(3)) and not normal(a, b):
                v = (a[2] ^ b[2]).volume()
                if v > .05:
                    ch.append((a[0], b[0], round(v, 2)))
    fuera = []
    for n, c, s in sol:
        v = np.asarray(s.to_mesh().vert_properties)[:, :3]
        v = v[v[:, 2] < 113]
        r = np.hypot(v[:, 0], v[:, 1]).max() if len(v) else 0
        if r > 33.01:
            fuera.append((n, round(float(r - 33), 2)))
    return ch, fuera


def main():
    F = fijos()
    col = dict(F)
    mal = 0
    guardado = pz.AQUI / "salida/propuesta.pkl"
    if "--sin-buscar" in sys.argv:
        col.update(pickle.load(guardado.open("rb")))
    else:
        for k in "AB":
            o, p = coloca(k, F, 3 if k == "A" else 6)
            col.update(o)
            mal += p
        pickle.dump({r: v for r, v in col.items() if r not in F}, guardado.open("wb"))
    sol, _ = solidos(col)
    ch, fu = choques(sol)
    ag = {}
    for r, (k, pp, *_) in col.items():
        for q in pp:
            ag.setdefault((k, *q), []).append(r)
            if not (0 <= q[0] < NCOL[k] and 0 <= q[1] < 26):
                ch.append((r, "patilla fuera de la placa", 0))
    ch += [(*v[:2], "mismo agujero") for v in ag.values() if len(v) > 1]
    print(f"  {len(sol)} sólidos, {len(ch)} choques, {len(fu)} fuera de Ø66")
    for x in ch + fu:
        print("   ", *x)
    if ch or fu:
        return 1
    escribe(col, sol)
    return 0


def frente_a_la_caja():
    """Con el diseño ACTUAL: piezas de cada placa con alguna patilla frente a la caja de alta tensión o su tapa."""
    p0 = pz.leer_parametros()
    g = pz.derivadas(p0)
    x0, x1 = p0.cajaX - g.ox / 2, p0.cajaX + g.ox / 2
    out = dict(A=[], B=[])
    for r, (k, pp, _) in cp.leer_posiciones().items():
        s = -1 if k == "A" else 1
        if any(x0 - .85 < s * (c - 10.5) * G < x1 + .85 and z_de(f) - .85 < g.zLid for c, f in pp):
            out[k].append(r)
    return out


def escribe(col, sol):
    """informe/propuesta.md y propuesta-posiciones.csv."""
    es = lambda x, d=1: f"{x:.{d}f}".replace(".", ",").replace("-0,0", "0,0")
    viejo, vP = cp.leer_posiciones(), pz.leer_parametros()
    ag = lambda q: f"{chr(65 + q[0])}{q[1] + 1}"
    filas = []
    for r, (k, pp, cc, *nom) in sorted(col.items(), key=lambda x: (x[1][0], re.sub(r"\d", "", x[0]), int(re.sub(r"\D", "", x[0])))):
        s = -1 if k == "A" else 1
        x = s * (min(c[0] for c in cc) + max(c[1] for c in cc)) / 2
        z = (min(c[2] for c in cc) + max(c[3] for c in cc)) / 2
        pt = ", ".join(map(ag, pp)) if len(pp) < 5 else f"{ag(pp[0])} a {ag(pp[14 if r == 'U4' else -1])}" + (f"; {ag(pp[15])} a {ag(pp[29])}" if r == "U4" else "")
        filas.append([r, viejo[r][2], k, pt, es(x), es(z), es(max(c[4] for c in cc)), nom[0] if nom else ("vertical" if r == "U7" else "horizontal")])
    with (pz.AQUI / "informe/propuesta-posiciones.csv").open("w", encoding="utf-8", newline="") as f:
        csv.writer(f, delimiter=";").writerows([["pieza", "valor", "placa", "agujeros", "x_centro_mm", "z_centro_mm", "alto_sobre_la_placa_mm", "postura"]] + filas)
    placa = {r: v[0] for r, v in col.items()}
    otra = lambda x, d: {k: v[0] if isinstance(v, tuple) else v for k, v in d.items()}.get(x.split(".")[0])
    pu, ca = [], []
    for f in cb.leer_puentes():
        if otra(f["de"], placa) != otra(f["a"], placa):
            pu.append(f"{f['cable']} ({f['de']}-{f['a']})")
    for f in cb.leer_tabla_cables():
        a, b = cb.pata(f["de"]), cb.pata(f["a"])
        if otra(a, placa) and otra(a, placa) == otra(b, placa) and otra(a, viejo) != otra(b, viejo):
            ca.append(f"{f['id']} ({a}-{b})")
    g = pz.derivadas(P)
    L = ["# Propuesta de recolocación sin choques", "", "La escribe `propuesta.py`; no la edites a mano. **No está aplicada**: ni al `.fs`, ni a la guía, ni a las imágenes, que enseñan el diseño actual.", "",
         f"**Resultado: {len(sol)} sólidos comprobados, 0 choques entre piezas y nada fuera de Ø66 mm** (cada componente de placa, como una caja con su altura máxima).", "",
         "**Lo que esta comprobación no cubre:** no se han trazado los cables ni los puentes con esta colocación, y las medidas marcadas como supuestas siguen siéndolo. Hay que medir las piezas reales antes de imprimir o soldar.", "",
         "Ejes: z desde la cara inferior del cuerpo; +x hacia la batería; placa A en +y, placa B en -y.", "", "## 1. Ideas principales", "",
         f"- Las placas se separan a ±{es(P.separacionPlacas / 2)} mm y se estrechan a {es(P.anchoPlaca, 0)} mm (A: 19 columnas, con un agujero en el centro; B: 20 columnas). Así las soldaduras no tocan la caja y se conservan los **3 mm de PLA** que pide la guía.",
         f"- La caja de alta tensión crece: cara derecha en x = {es(CAJA_X1)} mm, caras en y = ±{es(P.genAlto / 2 + 3.3)} mm y, a la izquierda, una pared curva de radio {es(CAJA_R)} mm pegada al cuerpo. Dentro caben el generador, el cable W44 y R30-R35.",
         "- El ADS1115 (U7) y dos condensadores suyos (C12 y C21) pasan de la placa B a la A.", "- Los módulos se sueldan sin el separador de plástico de sus pines: U2, U4, U5 y U7 a 1 mm de la placa y U3 a 0,5 mm. Q1 y Q2 van tumbados. La postura de cada pieza está en el apartado 4.",
         "- Los 9 tornillos M3 tienen que ir sin cabeza (prisioneros), a ras del cuerpo: la cabeza de un M3 normal sobresale 1,7 mm.", "", "## 2. Coordenadas de lo que no va en las placas", "", "| Pieza | Posición propuesta (mm) |", "|---|---|"]
    q = {n: s.bounding_box() for n, _, s in sol}
    for n in ("BT1", "U1", "U6", "U8", "U9", "U10", "R30", "R31", "R33", "R34", "R35", "BZ1", "S1", "S2", "D2", "D3", "D10", "J1"):
        b = q[n]
        L.append(f"| {n} | x {es(b[0])} a {es(b[3])}; y {es(b[1])} a {es(b[4])}; z {es(b[2])} a {es(b[5])} |")
    fc = frente_a_la_caja()
    caras = P.genAlto / 2 + 3.3
    libre = P.separacionPlacas / 2 - P.grosorPlaca / 2 - caras
    nuevas = {k: sorted({r for r, (kk, pp, *_) in col.items() if kk == k and any(-CAJA_R < (-1 if k == "A" else 1) * u_de(k, c) < CAJA_X1 + .85 and z_de(f) - .85 < sol_caja[5] for c, f in pp)}) for k in "AB" for sol_caja in [next(x for n, _, x in sol if n.startswith("Tapa de la caja")).bounding_box()]}
    ant = [f"**Patillas frente a la caja.** En el diseño actual, {len(fc['A'])} piezas de la placa A ({', '.join(fc['A'])}) y {len(fc['B'])} de la B ({', '.join(fc['B'])}) tienen patillas frente a la caja, donde solo quedan unos 0,4 mm: una soldadura de {es(M['soldadura_alto'])} mm no cabe. "
           f"Con la propuesta quedan **{es(libre, 2)} mm** entre la placa y la caja. Sigue habiendo {len(nuevas['A'])} piezas en la A y {len(nuevas['B'])} en la B, pero sus soldaduras caben con {es(libre - M['soldadura_alto'], 2)} mm de margen. Ahí hay que cortar las patillas a {es(M['soldadura_alto'])} mm como máximo, y los puentes no pueden cruzarse uno sobre otro.", ""]
    L[L.index("## 2. Coordenadas de lo que no va en las placas"):L.index("## 2. Coordenadas de lo que no va en las placas")] = ant
    L += [f"| W44 (alta tensión) | baja recto por x = {es(HV[0], 2)}, y = {es(HV[1])}, desde z = {es(q['R30'][2] - .3)} hasta el conducto |", "", "## 3. Piezas del `.fs` que habría que cambiar", "", "| Pieza | Cambio |", "|---|---|",
          f"| Caja de alta tensión | Forma nueva (apartado 1); suelo de {es(SUELO_CAJA)} mm; agujero del cable Ø4,4 en ({es(HV[0], 2)}; {es(HV[1])}) en vez de en el centro. Hay que tocar el código, no solo parámetros |",
          "| Tapa de la caja de alta tensión | El mismo contorno; 2 mm de grueso y 1 mm de encaje |", f"| Placa separadora | Quitar el agujero central y hacer uno de Ø4,4 en ({es(HV[0], 2)}; {es(HV[1])}); ranuras a la nueva separación |",
          f"| Cuerpo | Mover las ventanas del USB, de J1 y de la microSD (esta, a z = {es((q['U8'][2] + q['U8'][5]) / 2)} mm) |", "| Tapa superior | Mover los huecos de S1, S2, LED y zumbador; alargar los de los interruptores; el resalte sobre la celda sube |", "| Alojamiento de la celda | Más ancho, 1,6 mm hacia +x y con el suelo más fino |",
          "| Soporte de la microSD | Más ancho y más alto (z) |", "| Soporte del BME280 y soporte de U1 | Más hacia fuera, y separados en altura para que salgan los cables del BME280 |",
          "", "Sin cambios: tapa inferior, laberinto, soporte del hilo, soporte del anillo y soporte del GPS.", "", "| Parámetro | Ahora | Propuesto |", "|---|---:|---:|"]
    t = lambda v: ("sí" if v else "no") if isinstance(v, bool) else es(v)
    L += [f"| `{k}` | {t(getattr(vP, k))} | {t(v)} |" for k, v in CAMBIOS.items()]
    L += ["", "## 4. Posición de cada componente en las placas", "", "Columna A = la de la izquierda mirando la cara de componentes; fila 1 = la de arriba. Están en el orden de las patillas. x y z son el centro de la pieza.", "",
          "| Pieza | Valor | Placa | Agujeros | x | z | Alto | Postura |", "|---|---|---|---|---:|---:|---:|---|"] + ["| " + " | ".join(f) + " |" for f in filas]
    L += ["", "## 5. Conexiones que cambian", "", "- Puentes que pasarían a ser cables entre placas: " + (", ".join(pu) or "ninguno") + ".", "- Cables entre placas que pasarían a ser puentes: " + (", ".join(ca) or "ninguno") + ".", "",
          "## 6. Qué queda sin resolver", "",
          "- **Paso de los cables.** Hay que trazarlos de nuevo; entre las placas y la caja quedan décimas de milímetro.",
          f"- **Aislamiento dentro de la caja.** R30 y R31 quedan a 0,3 mm del generador y de su cinta de cobre, que va a GND. Hay que poner un aislante entre ellos o encapsularlos, y ensayarlo según el protocolo de alta tensión.",
          "- **Contactos de la celda.** Se han contado 0,2 mm por contacto. Los de muelle son más altos: no caben sin subir la tapa o elegir contactos planos.",
          "- **J1** sigue sin una pieza que lo sujete.", "- **Las dos varillas M3 de acero** de la lista de materiales siguen sin sitio.",
          "- **Tornillos M3:** faltan sus agujeros en las tapas, y el separador (3 mm) es demasiado fino para ellos.",
          "- **Resistencia:** las guías de las placas ya no bastaban a 20 g de lado (`mecanica/resistencia.md`); esta propuesta no lo arregla.", ""]
    (pz.AQUI / "informe/propuesta.md").write_text("\n".join(L), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
