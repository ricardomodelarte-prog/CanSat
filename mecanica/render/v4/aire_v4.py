"""Paso de aire del propulsor: compara la v4 con el diseño actual (v3).

El aire entra por la rejilla de abajo, cruza el conducto y sale por las seis ventanas, detrás de las pantallas del laberinto.
Se parte el conducto en cubitos y se busca su estrechamiento: la menor superficie que habría que tapar para cortar el paso
(«corte mínimo» de una red de tuberías). Si esa superficie no baja, el camino del aire no se ha estrechado.
NO es un cálculo del caudal: el caudal real se mide en el ensayo del propulsor.

    python aire_v4.py      escribe informe/solucion-aire.csv y falla si la v4 deja menos paso que la v3
"""
import math
import sys
import time

import numpy as np
from PIL import Image, ImageDraw
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_flow

import piezas_v4 as p4      # va antes que «piezas»: es quien añade su carpeta a la ruta
import piezas as p3
from comprobar_v4 import escribe

H = 1.0       # lado del cubito, mm
N = 76        # cubitos por lado
Z0, Z1 = -3.0, 40.0


def anillo_x1(z):
    t = np.linspace(0, 2 * math.pi, 49)
    return p4.une([p4.cil((22.5 * math.cos(a), 22.5 * math.sin(a), z), (22.5 * math.cos(b), 22.5 * math.sin(b), z), 2.0, seg=16) for a, b in zip(t[:-1], t[1:])])


def rejilla(partes):
    """True donde hay plástico. Cada capa se dibuja con 4 x 4 puntos por cubito y se da por llena si se tapa la mitad."""
    s = p4.une(partes)
    k = 4
    nz = round((Z1 - Z0) / H)
    lleno = np.zeros((nz, N, N), bool)
    for i in range(nz):
        im = Image.new("L", (N * k, N * k), 0)
        d = ImageDraw.Draw(im)
        c = s.slice(Z0 + (i + .5) * H)
        ps = c.to_polygons()
        ar = [.5 * float(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - p[:, 1] * np.roll(p[:, 0], -1))) for p in ps]
        for j in np.argsort([-abs(a) for a in ar]):      # de fuera a dentro: contorno lleno, hueco vacío
            d.polygon([((x / H + N / 2) * k, (y / H + N / 2) * k) for x, y in ps[j]], fill=255 if ar[j] > 0 else 0)
        a = np.asarray(im, float).reshape(N, k, N, k).mean((1, 3)) / 255
        lleno[i] = a > .5
    return lleno


def corte(lleno, origen, destino):
    """Superficie mínima (mm2) que separa los cubitos de origen de los de destino."""
    libre = ~lleno
    ids = np.full(lleno.shape, -1)
    ids[libre] = np.arange(libre.sum())
    n = int(libre.sum())
    f, c = [], []
    for e in range(3):
        a = np.take(ids, range(0, lleno.shape[e] - 1), e).ravel()
        b = np.take(ids, range(1, lleno.shape[e]), e).ravel()
        m = (a >= 0) & (b >= 0)
        f += [a[m], b[m]]
        c += [b[m], a[m]]
    o, t = ids[origen & libre], ids[destino & libre]
    cap = 10**6
    f += [np.full(len(o), n), t]
    c += [o, np.full(len(t), n + 1)]
    f, c = np.concatenate(f), np.concatenate(c)
    w = np.ones(len(f), np.int32)
    w[-len(o) - len(t):] = cap
    g = csr_matrix((w, (f, c)), shape=(n + 2, n + 2), dtype=np.int32)
    # en una rejilla de cubitos una superficie inclinada cuenta de más: sirve para comparar dos diseños, no como medida exacta
    return maximum_flow(g, n, n + 1).flow_value * H * H


def mide(partes):
    L = rejilla(partes)
    z, y, x = np.meshgrid(Z0 + (np.arange(L.shape[0]) + .5) * H, (np.arange(N) - N / 2 + .5) * H, (np.arange(N) - N / 2 + .5) * H, indexing="ij")
    r = np.hypot(x, y)
    abajo = z < -1
    fuera = (r > 34.5) & (z > 3)
    dentro = (r < 19) & (z > 13) & (z < 38)
    L = L | ((r > 33) & (z < 3) & (z > -1))        # que el aire no rodee el cuerpo por fuera
    return dict(entrada=corte(L, abajo, dentro), salida=corte(L, dentro, fuera), todo=corte(L, abajo, fuera))


def disenos():
    P3 = p3.leer_parametros()
    L3 = dict(zip([n for n, _ in p3.leer_tabla()[0]], p3.crear(P3)))
    P = p4.Cotas()
    L4 = dict(p4.crear(P))
    return {"v3": [L3[k] for k in ("Cuerpo", "Tapa inferior con rejilla", "Laberinto de salidas", "Soporte del anillo", "Soporte del hilo", "Placa separadora con ranuras de placas")] + [anillo_x1(8.0)],
            "v4": [L4[k] for k in ("Cuerpo (funda)", "Base del conducto", "Soporte del hilo", "Separador")] + [anillo_x1(P.zAnillo)]}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    R = {k: mide(v) for k, v in disenos().items()}
    filas, mal = [], False
    for q, t in (("entrada", "De la rejilla al interior del conducto"), ("salida", "Del interior a las seis ventanas"), ("todo", "Camino completo")):
        a, b = R["v3"][q], R["v4"][q]
        ok = b >= .98 * a
        mal |= not ok
        filas.append([t, round(a), round(b), round(100 * (b / a - 1), 1), "sí" if ok else "NO"])
        print(f"  {t:42s} v3 {a:6.0f} mm2; v4 {b:6.0f} mm2 ({100 * (b / a - 1):+.0f} %) {'' if ok else '  <<< PASA MENOS AIRE'}")
    escribe("solucion-aire.csv", ["tramo", "estrechamiento_v3_mm2", "estrechamiento_v4_mm2", "cambio_por_ciento", "bien"], filas)
    print(f"  {'MAL' if mal else 'BIEN'}: aire, {time.time() - t0:.0f} s")
    sys.exit(mal)
