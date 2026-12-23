"""Busca sitio a los componentes de las dos placas (recocido simulado) y lo guarda en posiciones-v4.csv."""
import csv
import math
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numba as nb
import numpy as np

import componentes_v4 as cp
from piezas_v4 import AQUI, G, Cotas, u_col, z_fila

P = Cotas()
SAL = AQUI / "posiciones-v4.csv"
FIJOS = {"U4": ("A", 1, 4, 0, 0), "U5": ("A", 1, 4, 0, 0)}     # se rellena abajo con la columna buena
CANTO = dict(U4=3.1, U5=3.1, U7=3.55)   # altura en los bordes de los módulos (lo alto queda en el centro); luego se comprueba con sólidos
RESERVA = 2      # filas de arriba para los cables


def fijos():
    # U4: patillas en x = 1,27 (30..16) y -21,59 (15..1). La patilla 1 (EN) es la de abajo de la columna de -x.
    # En la placa A, u = -x.  U5: patillas en x = 21,59, la 1 arriba.
    c4 = round(-1.27 / G + (P.cols - 1) / 2)
    c5 = round(-21.59 / G + (P.cols - 1) / 2)
    return {"U4": ("A", c4, 4, 0, 0), "U5": ("A", c5, 4, 0, 0)}


def prohibidas(k):
    """(u0, u1, z0, z1, altura libre): varillas, tuercas, cables y lo que cuelga de la tapa."""
    y = P.yOut
    s = -1 if k == "A" else 1
    x = lambda a, b: sorted((s * a, s * b))
    q = [(-1.9, 1.9, 0, 200, P.rv - 1.5 - .4 - y), (-3.6, 3.6, 40, 46.4, P.rv - 2.75 - .4 - y),
         (*x(1.8, 5.2), 40, 48.5, P.rv - 3.4 - y)]     # el terminal de masa y su cable
    q += [(-99, 99, P.zPl1 - RESERVA * G, 200, 0)]
    if k == "B":
        q += [(2.6, 4.9, 40, 49.5, 5.5)]               # W46 sube junto a la varilla
    q += [(-99, 99, 0, P.zPl0 + 2.3, 0.0)]             # fila de abajo: para W46 y las masas de las varillas
    return q


@nb.njit(cache=True, nogil=True)
def _pon(i, est, tab, bx):
    u, z = est[i, 1] * 2.54, est[i, 2] * 2.54
    k = est[i, 0]
    bx[i, 0], bx[i, 1], bx[i, 2], bx[i, 3], bx[i, 4] = tab[i, k, 0] + u, tab[i, k, 1] + u, tab[i, k, 2] - z, tab[i, k, 3] - z, tab[i, k, 4]


@nb.njit(cache=True, nogil=True, fastmath=True)
def _malo(i, bx, n, reg, yf, rl, g):
    a, b, z0, z1, h = bx[i, 0], bx[i, 1], bx[i, 2], bx[i, 3], bx[i, 4]
    m = max(-a, b)
    s = 0.
    e = math.sqrt(m * m + (yf + h) ** 2) - rl
    if e > 0:
        s += 3 + 40 * e
    if m > 23.9:
        s += 3 + 40 * (m - 23.9)
    for q in range(reg.shape[0]):
        if h > reg[q, 4]:
            u, v = min(b, reg[q, 1]) - max(a, reg[q, 0]), min(z1, reg[q, 3]) - max(z0, reg[q, 2])
            if u > 0 and v > 0:
                s += 3 + 10 * min(u, v) + u * v
    for j in range(n):
        if j != i:
            u, v = min(b, bx[j, 1]) - max(a, bx[j, 0]), min(z1, bx[j, 3]) - max(z0, bx[j, 2])
            if u > -g and v > -g:
                s += 3 + 10 * min(u, v) + u * v if u > .001 and v > .001 else .5      # pisarse / quedar a menos de g
    return s


@nb.njit(cache=True, nogil=True)
def _red(r, est, pin, rp, ru, ri, pes, top):
    a = c = 1e9
    b = d = -1e9
    for t in range(rp[r], rp[r + 1]):
        i, q = ru[t], ri[t]
        x, z = pin[i, est[i, 0], q, 0] + est[i, 1] * 2.54, pin[i, est[i, 0], q, 1] - est[i, 2] * 2.54
        a, b, c, d = min(a, x), max(b, x), min(c, z), max(d, z)
    if top[r] > 0:
        d = max(d, top[r])
    return pes[r] * (b - a + d - c)


@nb.njit(cache=True, nogil=True)
def _coste(i, j, est, bx, n, reg, yf, rl, g, marca, sello, pin, rp, ru, ri, pes, top, cp_, cr, peso):
    """Coste de lo que tocan las piezas i y j (j = -1: solo i). Cada red se cuenta una vez."""
    s = _malo(i, bx, n, reg, yf, rl, g)
    for t in range(cp_[i], cp_[i + 1]):
        marca[cr[t]] = sello
        s += peso * _red(cr[t], est, pin, rp, ru, ri, pes, top)
    if j >= 0:
        s += _malo(j, bx, n, reg, yf, rl, g)
        for t in range(cp_[j], cp_[j + 1]):
            if marca[cr[t]] != sello:
                s += peso * _red(cr[t], est, pin, rp, ru, ri, pes, top)
    return s


@nb.njit(cache=True, nogil=True)
def recuece(n, mov, nf, tab, pin, reg, rp, ru, ri, pes, top, cp_, cr, yf, rl, g, pasos, sem, est, peso, cols, filas):
    np.random.seed(sem)
    nr, nm, sello = len(rp) - 1, len(mov), 0
    for i in mov:
        est[i, 0], est[i, 1], est[i, 2] = np.random.randint(nf[i]), np.random.randint(2, cols - 2), np.random.randint(3, filas - 2)
    marca = np.zeros(nr, np.int64)
    bx = np.zeros((n, 5))
    for i in range(n):
        _pon(i, est, tab, bx)
    T0, T1 = 12., .05
    for p in range(pasos):
        T = T0 * (T1 / T0) ** (p / pasos)
        i, j, w = mov[np.random.randint(nm)], -1, np.random.random()
        a0, a1, a2 = est[i, 0], est[i, 1], est[i, 2]
        b1 = b2 = 0
        if w < .15:
            j = mov[np.random.randint(nm)]
            if j == i:
                continue
            b1, b2 = est[j, 1], est[j, 2]
        sello += 1
        c0 = _coste(i, j, est, bx, n, reg, yf, rl, g, marca, sello, pin, rp, ru, ri, pes, top, cp_, cr, peso)
        if j >= 0:
            est[i, 1], est[i, 2], est[j, 1], est[j, 2] = b1, b2, a1, a2
        elif w < .35:
            est[i, 0] = np.random.randint(nf[i])
        elif w < .92:
            d = 1 + int(9 * math.sqrt(T / T0))
            est[i, 1] = min(cols - 1, max(0, a1 + np.random.randint(-d, d + 1)))
            est[i, 2] = min(filas - 1, max(0, a2 + np.random.randint(-d, d + 1)))
        else:
            est[i, 0], est[i, 1], est[i, 2] = np.random.randint(nf[i]), np.random.randint(1, cols - 1), np.random.randint(2, filas)
        _pon(i, est, tab, bx)
        if j >= 0:
            _pon(j, est, tab, bx)
        sello += 1
        c1 = _coste(i, j, est, bx, n, reg, yf, rl, g, marca, sello, pin, rp, ru, ri, pes, top, cp_, cr, peso)
        if c1 > c0 and np.random.random() > math.exp((c0 - c1) / T):
            est[i, 0], est[i, 1], est[i, 2] = a0, a1, a2
            if j >= 0:
                est[j, 1], est[j, 2] = b1, b2
                _pon(j, est, tab, bx)
            _pon(i, est, tab, bx)
    m = l = 0.
    for i in range(n):
        m += _malo(i, bx, n, reg, yf, rl, g)
    for r in range(nr):
        l += _red(r, est, pin, rp, ru, ri, pes, top)
    return m, l


def coloca(k, semillas=8, pasos=6_000_000, g=.25, peso=.15):
    F = {r: v for r, v in fijos().items() if v[0] == k}
    refs = [r for r, q in cp.PLACA.items() if q == k]
    n = len(refs)
    fo = [[cp.gira(f, F[r][4] if r in F else a) for f in cp.formas(r) for a in (range(1) if r in F else range(4))] for r in refs]
    mf = max(map(len, fo))
    mp = max(len(f[0][1]) for f in fo)
    tab, pin, nf = np.zeros((n, mf, 5)), np.zeros((n, mf, mp, 2)), np.array([len(x) for x in fo])
    for i, x in enumerate(fo):
        for j, (_, pp, (a, b, c, d), h) in enumerate(x):
            h = CANTO.get(refs[i], h)
            tab[i, j] = (a + u_col(0, P), b + u_col(0, P), c + z_fila(0, P), d + z_fila(0, P), h)
            for q, (dc, df) in enumerate(pp):
                pin[i, j, q] = (u_col(dc, P), z_fila(df, P))
    ix = {r: i for i, r in enumerate(refs)}
    redes = {}
    for pt, red in cp.RED.items():
        r, q = pt.split(".")
        if red and r in ix and int(q) <= len(fo[ix[r]][0][1]):
            redes.setdefault(red, []).append((ix[r], int(q) - 1))
    fuera = {red for pt, red in cp.RED.items() if red and pt.split(".")[0] not in ix}
    nom = [r for r in redes if len(redes[r]) > 1 or r in fuera]
    rp = np.cumsum([0] + [len(redes[r]) for r in nom])
    ru, ri = np.array([a for r in nom for a, _ in redes[r]]), np.array([b for r in nom for _, b in redes[r]])
    pes = np.array([.35 if r == "GND" else .7 if r in ("+3V3", "VBIAS", "+5V") else 1. for r in nom])
    top = np.array([P.zPl1 - G if r in fuera and r != "GND" else 0. for r in nom])
    cr = [[j for j, r in enumerate(nom) if any(a == i for a, _ in redes[r])] for i in range(n)]
    cpp = np.cumsum([0] + [len(x) for x in cr])
    crr = np.array([j for x in cr for j in x], np.int64)
    mov = np.array([i for i, r in enumerate(refs) if r not in F])
    est0 = np.zeros((n, 3), np.int64)
    for r, (_, c, f, a, b) in F.items():
        est0[ix[r]] = (0, c, f)
    reg = np.array(prohibidas(k), float)
    ar = [(n, mov, nf, tab, pin, reg, rp, ru, ri, pes, top, cpp, crr, P.yOut, P.Resq - .1, g, pasos, s, est0.copy(), peso, P.cols, P.filas) for s in range(semillas)]
    with ThreadPoolExecutor(semillas) as ex:
        res = list(ex.map(_uno, ar))
    print(f"  placa {k}: {n} piezas; solape y longitud por semilla: {[(round(m, 2), round(l)) for m, l, _ in res]}", flush=True)
    m, l, est = min(res, key=lambda r: (round(r[0], 2), r[1]))
    nfm = {r: len(cp.formas(r)) for r in refs}
    out = {}
    for i, r in enumerate(refs):
        j, c, f = map(int, est[i])
        out[r] = (k, c, f, *((0, 0) if r in F else divmod(j, 4)))
    return out, m, l


def _uno(a):
    m, l = recuece(*a)
    return m, l, a[18]


def guarda(pos):
    with SAL.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["pieza", "placa", "columna", "fila", "forma", "giro"])
        for r, v in pos.items():
            w.writerow([r, *v])


def lee():
    return {f["pieza"]: (f["placa"], *(int(f[k]) for k in ("columna", "fila", "forma", "giro"))) for f in csv.DictReader(SAL.open(encoding="utf-8"), delimiter=";")}


def detalle(pos):
    """Qué pieza estorba a cuál (cajas)."""
    out = []
    for k in "AB":
        L = []
        for r, (kk, c, f, fo, g) in pos.items():
            if kk == k:
                _, _, (a, b, c0, d), h = cp.gira(cp.formas(r)[fo], g)
                h = CANTO.get(r, h)
                L.append((r, a + u_col(c, P), b + u_col(c, P), c0 + z_fila(f, P), d + z_fila(f, P), h))
        for i, (r, a, b, c0, d, h) in enumerate(L):
            m = max(-a, b)
            e = math.hypot(m, P.yOut + h) - (P.Resq - .1)
            if e > 0 or m > 23.9:
                out.append((k, r, f"radio +{e:.2f}, borde {m:.1f}"))
            for q in prohibidas(k):
                u, v = min(b, q[1]) - max(a, q[0]), min(d, q[3]) - max(c0, q[2])
                if h > q[4] and u > 0 and v > 0:
                    out.append((k, r, f"zona {[round(float(x), 1) for x in q]} pisa {u:.2f} x {v:.2f}, alto {h}"))
            for r2, a2, b2, c2, d2, _ in L[i + 1:]:
                u, v = min(b, b2) - max(a, a2), min(d, d2) - max(c0, c2)
                if u > 0 and v > 0:
                    out.append((k, r, f"{r2} {u:.2f} x {v:.2f}"))
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    pasos = int(float(sys.argv[1])) if len(sys.argv) > 1 else 6_000_000
    t = time.time()
    coloca("A", 1, 1000)            # compila una sola vez antes de repartir
    pos = {}
    with ThreadPoolExecutor(2) as ex:   # las dos placas a la vez: 2 x 7 hilos
        for k, (o, m, l) in zip("AB", ex.map(lambda k: coloca(k, 4 if k == "A" else 10, pasos if k == "B" else pasos // 3), "AB")):
            print(f"  placa {k}: solape {m:.2f}, conexiones {l:.0f} mm")
            pos.update(o)
    guarda(pos)
    print(f"  {time.time() - t:.0f} s")
    for x in detalle(pos):
        print("   ", *x)
