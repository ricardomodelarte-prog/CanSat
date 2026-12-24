"""Rigidez de las dos PCB sujetas por sus carriles, con el peso de cada componente en su sitio, y comparación de 0,8, 1,0 y 1,6 mm.

    python grosores.py      escribe ../informe/solucion-pcb-rigidez.csv y ../informe/solucion-pcb-grosor.csv. Falla si algún factor de seguridad baja de 4

Cada placa se calcula por elementos finitos (placa delgada, elementos rectangulares de 16 variables con funciones cúbicas de Hermite).
Antes de usarlo, el programa se prueba con dos placas cuya solución está en los libros.
"""
import math
import os
import sys
from concurrent.futures import ThreadPoolExecutor

for v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[v] = "3"                  # cuatro casos a la vez, con tres hilos cada uno: con más se estorban y tarda varias veces más
import numpy as np  # noqa: E402
from scipy.linalg import eigh, qr
from scipy.sparse import bmat, csr_array, kron
from scipy.sparse.linalg import splu

import variante
import colocar_pcb
import componentes_v4 as cp
import placas_pcb as pp
from comprobar_v4 import escribe
from masa_v4 import FR4
from piezas_v4 import Cotas, u_col, z_fila

NU, ROTURA = .14, 300.         # FR4: Poisson y resistencia a flexión, MPa. SUPUESTOS y prudentes: la hoja del laminado Shengyi S1141 da 345 MPa como mínimo
E0 = 22000.                    # módulo del FR4, MPa: SUPUESTO, lo típico va de 21.000 a 24.000. Se le quita lo que quitan los agujeros
G20 = 20 * 9.81e-3             # N por gramo
APOYO = 24.95                  # del centro de la placa al borde del labio de dentro, mm: es la luz más larga que puede quedar
SILICONA = (10., 50.96)        # alto de los cuatro puntos de silicona, mm desde el borde de abajo
# gramos: los máximos de solucion-pcb-masa.csv
PESO = dict(U4=10.5, U5=.6 + .6, U7=3.0, U2=1.0, U3=1.0, Q1=.45, Q2=.45)      # la Ra-02, con su latiguillo
MENUDO, SOLDADURA, CABLES = 12.0, 3.3, 5.6                                     # se reparten por tamaño, por agujeros y en los 6,4 mm de arriba
# regla de Steinberg para fatiga por vibración: https://www.vibrationdata.com/tutorials2/electronic_rd_n.pdf
C_RA02, L_RA02 = 2.25, 17.0    # pieza soldada por los bordes, sin patas: es el valor más duro de su tabla. Largo de la Ra-02, mm
NX, NY = 20, 24


def hermite(x, h):
    """Las cuatro funciones de un tramo (valor y giro en cada extremo) y sus dos derivadas."""
    s = x / h
    return np.array([[1 - 3 * s**2 + 2 * s**3, h * (s - 2 * s**2 + s**3), 3 * s**2 - 2 * s**3, h * (s**3 - s**2)],
                     [(-6 * s + 6 * s**2) / h, 1 - 4 * s + 3 * s**2, (6 * s - 6 * s**2) / h, 3 * s**2 - 2 * s],
                     [(-6 + 12 * s) / h**2, (-4 + 6 * s) / h, (6 - 12 * s) / h**2, (6 * s - 2) / h]])


def tira(n, L, i, j, a=0., b=None):
    """Integral de (derivada i) x (derivada j) entre a y b, en una dirección."""
    h, M = L / n, np.zeros((2 * n + 2, 2 * n + 2))
    b = L if b is None else b
    gx, gw = np.polynomial.legendre.leggauss(4)
    for e in range(n):
        x0, x1 = max(a, e * h), min(b, (e + 1) * h)
        if x1 > x0:
            for t, w in zip(gx, gw):
                H = hermite((x0 + x1) / 2 + t * (x1 - x0) / 2 - e * h, h)
                M[2 * e:2 * e + 4, 2 * e:2 * e + 4] += np.outer(H[i], H[j]) * w * (x1 - x0) / 2
    return M


def fila_(n, L, x, d=0):
    """Funciones de todos los nudos en el punto x."""
    h, v = L / n, np.zeros(2 * n + 2)
    e = min(n - 1, max(0, int(x / h)))
    v[2 * e:2 * e + 4] = hermite(x - e * h, h)[d]
    return v


class Placa:
    def __init__(s, a, b, g, E, nu, masa, zonas=(), nx=NX, ny=NY):
        """a x b mm, grueso g. masa: gramos repartidos por igual. zonas: (gramos, x0, x1, y0, y1)."""
        s.a, s.b, s.g, s.E, s.nu, s.nx, s.ny = a, b, g, E, nu, nx, ny
        s.D = E * g**3 / 12 / (1 - nu**2)
        X = lambda i, j: csr_array(tira(nx, a, i, j))       # casi todo son ceros: se guarda solo lo demás
        Y = lambda i, j: csr_array(tira(ny, b, i, j))
        c = kron(X(2, 0), Y(0, 2))
        s.K = s.D * (kron(X(2, 2), Y(0, 0)) + kron(X(0, 0), Y(2, 2)) + nu * (c + c.T) + 2 * (1 - nu) * kron(X(1, 1), Y(1, 1)))
        s.M = masa / a / b * kron(X(0, 0), Y(0, 0))
        for m, x0, x1, y0, y1 in zonas:
            s.M = s.M + m / (x1 - x0) / (y1 - y0) * kron(csr_array(tira(nx, a, 0, 0, x0, x1)), csr_array(tira(ny, b, 0, 0, y0, y1)))
        s.masa = masa + sum(z[0] for z in zonas)
        s.C, s.lu = np.zeros((0, s.K.shape[0])), None

    def apoya(s, x, y, dx=0, dy=0):
        s.lu = None
        s.C = np.vstack([s.C, np.kron(fila_(s.nx, s.a, x, dx), fila_(s.ny, s.b, y, dy))])

    def resuelve(s, F):
        """Movimientos con las fuerzas F, respetando los apoyos (multiplicadores de Lagrange)."""
        if s.lu is None:
            r, p = qr(s.C.T, mode="r", pivoting=True)          # quita los apoyos repetidos, como las esquinas
            d = np.abs(np.diag(r))
            C = csr_array(s.C[p[:(d > 1e-9 * d[0]).sum()]])
            s.lu = splu(bmat([[s.K, C.T], [C, None]], format="csc"))
        n = len(F)
        return s.lu.solve(np.concatenate([F, np.zeros((s.lu.shape[0] - n, *F.shape[1:]))]))[:n]

    def carga(s, ace):
        """Todo pesa «ace» N por gramo, hacia el mismo lado."""
        uno = np.zeros(s.K.shape[0])
        uno.reshape(2 * s.nx + 2, 2 * s.ny + 2)[::2, ::2] = 1.
        s.w = s.resuelve(s.M @ uno * ace)
        return s

    def en(s, x, y, dx=0, dy=0):
        return float(np.kron(fila_(s.nx, s.a, x, dx), fila_(s.ny, s.b, y, dy)) @ s.w)

    def malla(s, dx, dy, r=2):
        xs, ys = np.linspace(0, s.a, r * s.nx + 1), np.linspace(0, s.b, r * s.ny + 1)
        A = np.array([fila_(s.nx, s.a, x, dx) for x in xs])
        B = np.array([fila_(s.ny, s.b, y, dy) for y in ys])
        return xs, ys, A @ s.w.reshape(2 * s.nx + 2, 2 * s.ny + 2) @ B.T

    def tension(s):
        """Tensión principal mayor en la cara de la placa (MPa) y curvatura mayor en cada punto (1/mm)."""
        xs, ys, xx = s.malla(2, 0)
        yy, xy = s.malla(0, 2)[2], s.malla(1, 1)[2]
        sx, sy, t = (s.E / (1 - s.nu**2) * s.g / 2 * q for q in (xx + s.nu * yy, yy + s.nu * xx, (1 - s.nu) * xy))
        k = np.abs((xx + yy) / 2) + np.hypot((xx - yy) / 2, xy)
        return xs, ys, np.abs((sx + sy) / 2) + np.hypot((sx - sy) / 2, t), k

    def frecuencia(s):
        """Primera frecuencia propia, Hz. Masas en gramos, rigidez en N/mm: por eso el 1e6."""
        x, antes = np.random.default_rng(0).normal(size=(s.K.shape[0], 8)), 0.
        for _ in range(200):                                     # iteración de subespacios con ocho formas de vibrar
            x = s.resuelve(s.M @ x)
            v, q = eigh(x.T @ (s.K @ x), x.T @ (s.M @ x))
            x = x @ q
            if abs(v[0] - antes) < 1e-10 * v[0]:
                return math.sqrt(v[0] * 1e6) / 2 / math.pi
            antes = v[0]
        raise RuntimeError("la frecuencia no converge")


def prueba():
    """Dos placas cuadradas de libro: apoyada en los cuatro lados y solo en dos (Leissa, NASA SP-160)."""
    a, g, E, nu, m = 100., 1., 70000., .3, 27.
    out = []
    for lados, lam, que in ((4, 2 * math.pi**2, "apoyada en los cuatro lados"), (2, 9.6314, "apoyada en dos lados y libre en los otros dos")):
        p = Placa(a, a, g, E, nu, m, nx=8, ny=8)
        for t in np.linspace(0, a, 9):
            for x in (0, a):
                p.apoya(x, t), p.apoya(x, t, 0, 1)
                if lados == 4:
                    p.apoya(t, x), p.apoya(t, x, 1, 0)
        libro = lam / 2 / math.pi * math.sqrt(p.D * 1e6 / (m / a / a)) / a**2
        out.append((que, "frecuencia, Hz", p.frecuencia(), libro))
        if lados == 4:
            out.append((que, "flecha en el centro, mm", p.carga(G20).en(a / 2, a / 2), .00406 * m * G20 / a**2 * a**4 / p.D))
    for q, n, v, l in out:
        print(f"  prueba, placa {q}: {n} {v:.4g}; en el libro, {l:.4g}")
        assert abs(v / l - 1) < .01, q
    return out


def piezas(k, P):
    """Peso y contorno de cada componente de la placa k, en mm desde la esquina de abajo a la izquierda de la cara de componentes."""
    caja, out = {}, []
    pos = colocar_pcb.lee()
    for ref, (q, c, f, fo, g) in pos.items():
        n, _, (a, b, c0, d), h = cp.gira(cp.formas(ref)[fo], g)
        u, v = u_col(c, P) + P.wPl / 2, z_fila(f, P) - P.zPl0
        caja[ref] = (q, max(0., u + a), min(P.wPl, u + b), max(0., v + c0), min(P.zPl1 - P.zPl0, v + d), h)
    vol = {r: (x[2] - x[1]) * (x[4] - x[3]) * x[5] for r, x in caja.items() if r not in PESO}
    for r, x in caja.items():
        if x[0] == k:
            out.append((r, PESO.get(r) or MENUDO * vol[r] / sum(vol.values()), *x[1:5]))
    n = {q: len(pp.cobre(q)["pads"]) for q in "AB"}
    return out + [("soldadura", SOLDADURA * n[k] / sum(n.values()), 0, P.wPl, 0, P.zPl1 - P.zPl0), ("cables", CABLES / 2, 0, P.wPl, P.zPl1 - P.zPl0 - 6.4, P.zPl1 - P.zPl0)]


def calcula(k, g, apoyo="carriles"):
    P = Cotas()
    P.gPl = g
    a, b, d = P.wPl, P.zPl1 - P.zPl0, pp.cobre(k)
    ag = sum(math.pi * x["t"] ** 2 / 4 for x in d["pads"] + d["vias"])
    fr = (a * b - ag) * g * FR4
    m = fr + sum(pp.pesa(P)) / 2
    Q = piezas(k, P)
    E = E0 * (1 - 3 * ag / a / b)                # una placa agujereada pierde unas tres veces el tanto por ciento de agujeros
    p = Placa(a, b, g, E, NU, m, [q[1:] for q in Q])
    x0, x1 = a / 2 - APOYO, a / 2 + APOYO
    for x in (x0, x1):
        for y in (np.linspace(0, b, NY + 1) if apoyo == "carriles" else SILICONA):
            p.apoya(x, y)
    p.carga(G20)
    xs, ys, T, K = p.tension()
    W = np.abs(p.malla(0, 0)[2])
    r = dict(k=k, g=g, apoyo=apoyo, masa=p.masa, placa=m, tension=float(T.max()), fs=ROTURA / float(T.max()), flecha=float(W.max()), f=p.frecuencia())
    # la Ra-02: cuánto se dobla la placa debajo de ella y hasta dónde deja la regla de Steinberg
    u5 = next((q for q in Q if q[0] == "U5"), None)
    r["limite"] = .00022 * (a / 25.4) / (C_RA02 * g / 25.4 * math.sqrt(L_RA02 / 25.4)) * 25.4
    r["aguanta_g"] = 20 * r["limite"] / r["flecha"]
    if u5:
        x = (xs >= u5[2]) & (xs <= u5[3])
        y = (ys >= u5[4]) & (ys <= u5[5])
        c = float(K[np.ix_(x, y)].max())
        r["alabeo"], r["estira"] = c * L_RA02**2 / 8 * 1000, c * g / 2 * 1e6
    return r


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    prueba()
    casos = [(k, g, "carriles") for g in (.8, .9, 1.0, 1.1, 1.6) for k in "AB"] + [(k, g, "cuatro puntos") for g in (1.0, 1.6) for k in "AB"]
    with ThreadPoolExecutor(4) as ex:
        R = list(ex.map(lambda c: calcula(*c), casos))
    F = [[r["k"], r["g"], r["apoyo"], round(r["masa"], 1), round(r["tension"], 2), round(r["fs"]), round(r["flecha"], 3), round(r["f"]),
          round(r["alabeo"], 1) if "alabeo" in r else "", round(r["estira"]) if "alabeo" in r else "", round(r["limite"], 3), round(r["aguanta_g"])] for r in R]
    cab = ["placa", "grosor_mm", "sujeta_por", "masa_con_componentes_g", "tension_a_20_g_MPa", "factor_de_seguridad", "flecha_a_20_g_mm", "frecuencia_propia_Hz",
           "alabeo_bajo_la_Ra-02_um", "estiramiento_bajo_la_Ra-02_ppm", "flecha_maxima_por_vibracion_mm", "aceleracion_de_la_placa_que_la_alcanza_g"]
    print("  " + " | ".join(cab))
    for f in F:
        print("  ", *f)
    escribe("solucion-rigidez.csv", cab, F)
    # resumen por grosor, con la peor de las dos placas
    por = lambda g, f, q: f(r[q] for r in R if r["g"] == g and r["apoyo"] == "carriles")
    T = [[g, round(por(g, sum, "placa"), 1), round(por(g, max, "tension"), 2), round(por(g, min, "fs")), round(por(g, max, "flecha"), 3), round(por(g, min, "f")), t]
         for g, t in ((.8, "±0,1 mm"), (1.0, "±0,1 mm"), (1.6, "±0,16 mm"))]
    escribe("solucion-grosor.csv", ["grosor_mm", "masa_de_las_dos_placas_g", "tension_a_20_g_MPa", "factor_de_seguridad", "flecha_a_20_g_mm", "frecuencia_propia_Hz", "tolerancia_del_fabricante"], T)
    for t in T:
        print("  ", *t)
    m = min(r["fs"] for r in R)
    print(f"  {'BIEN' if m >= 4 else 'MAL'}: factor de seguridad más bajo {m:.0f}")
    sys.exit(m < 4)
