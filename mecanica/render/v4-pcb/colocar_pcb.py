"""Coloca los componentes en las dos PCB con el mismo programa de la v4 (colocar_v4.py) y tres reglas más.

  1. Debajo de la antena del ESP32 no va nada.
  2. Cada condensador, junto a las patillas de alimentación de su módulo (o a los agujeros de su cable).
  3. Los agujeros de los cables ocupan 5,9 mm arriba, en dos filas con su rótulo.

    python colocar_pcb.py [AB] [pasos] [semillas]     escribe posiciones-pcb.csv  («-»: solo recoloca la franja de la radio)
"""
import csv
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import variante   # noqa: F401  (primero: prepara los programas de la v4)
import colocar_v4 as co
import componentes_v4 as cp
import numpy as np
from piezas_v4 import G, z_fila

AQUI = variante.AQUI
CSV = AQUI / "posiciones-pcb.csv"
P = co.P
CABLES = 5.9 / G         # filas de arriba que se quedan los cables
# condensador (u otra pieza) -> módulo al que sirve: (patilla +, patilla GND, peso)
JUNTO = dict(C7=("U5.1", "U5.2", 3), C8=("U5.1", "U5.2", 5), C1=("U2.1", "U2.2", 1.5), C2=("U2.1", "U2.2", 3), C3=("D1.1", "U2.2", 1.5), C4=("D1.1", "U2.2", 2), C15=("U3.1", "U3.2", 1.5),
             C16=("U3.3", "U3.2", 1.5), C17=("U3.3", "U3.2", 3), C12=("U7.1", "U7.2", 4), C19=("R24.1", "R24.2", 1), C20=("U7.10", "U7.2", 1.5), C21=("U7.7", "U7.10", 2), C22=("U7.8", "U7.10", .7), C23=("U7.8", "U7.10", 2),
             C24=("U7.9", "U7.2", 2), C18=("FB2.1", None, 1.5))
ARRIBA = dict(C9=2, C10=3, C11=3, C13=2, C14=3)      # su módulo va con cables: lo más cerca posible de la fila de cables


def zonas(k):
    q = [list(x) for x in ZONAS_V4(k)]
    for x in q:
        if x[:2] == [-99, 99] and x[3] == 200:
            x[2] = P.zPl1 - CABLES * G
    if k == "A":         # antena del ESP32: 18 mm de ancho y desde 6,5 mm por encima del borde del módulo hasta el borde de la placa
        q.append([1.16, 19.16, 0, ANT1, 0])
        q.append([-24, -2.9, P.zPl1 - 17.2, P.zPl1 - 6, 0] if buscando else [0, 0, 0, 0, 0])       # la franja de la radio ya está colocada a mano
    return q


ANT0 = z_fila(4, P) - 14 * G - 6.22       # borde de abajo del módulo ESP32
ANT1 = ANT0 + 6.5
ZONAS_V4, FIJOS_V4 = co.prohibidas, co.fijos
co.prohibidas = zonas
FILA_RADIO = 8            # la radio baja cuatro filas respecto a la v4: encima caben C7 y C8, junto a su patilla de 3,3 V, y los de los módulos con cable


def fijos():
    q = FIJOS_V4()
    q["U5"] = (*q["U5"][:2], FILA_RADIO, *q["U5"][3:])
    return dict(q, **{r: (k, round(c), round(f), fo, g) for r, (k, c, f, fo, g) in FRANJA.items()})


_c = lambda u: round(u / G + (P.cols - 1) / 2, 4)
_f = lambda y: round((y - G / 2) / G, 4)
# Franja de 11,4 mm entre los cables y la radio, colocada a mano: la búsqueda solo usa la rejilla de 2,54 mm y no la aprovecha.
# (u de la patilla 1, distancia de la patilla 1 al borde de arriba, forma, giro)
FRANJA = {r: ("A", _c(u), _f(y), fo, g) for r, (u, y, fo, g) in dict(
    C14=(-14.68, 8.20, 0, 2), C10=(-19.76, 10.75, 0, 0), C11=(-19.76, 13.30, 0, 0), C8=(-19.76, 15.86, 0, 0), C7=(-8.83, 15.26, 0, 3), C13=(-8.83, 7.62, 0, 1)).items()}
# Retoques a mano después de la búsqueda: la PCB es 0,1 mm más gruesa que la placa perforada y su cara de fuera queda 0,05 mm más
# cerca del tubo. Lo alto se acerca al centro lo justo. (columna y fila de la búsqueda, mm que se mueve hacia +u, mm que baja)
RETOQUE = dict(C3=(6, 12, .69, .40), C16=(6, 16, .69, 0), C1=(6, 19, .69, 0), C15=(6, 21, .69, 0), C2=(8, 17, .20, 0), C4=(9, 15, .20, 0), D1=(8, 14, .35, 0), R32=(10, 14, .19, 0),
               U2=(8, 19, .40, 0), Q4=(3, 15, .66, 0), Q3=(16, 17, -.66, 0), C19=(5, 10, 2.48, 0), R25=(7, 10, -5.20, 0), R24=(4, 10, -.15, 0), R23=(8, 12, .15, 0))
co.fijos = fijos
co.RESERVA = CABLES


def extra(redes, ix):
    """Redes de mentira que tiran de cada condensador hacia su módulo."""
    n = []
    for c, (mas, gnd, w) in JUNTO.items():
        for i, p in ((0, mas), (1, gnd)):
            if p and c in ix and p.split(".")[0] in ix:
                redes[f"*{c}{i}"] = [(ix[c], i), (ix[p.split(".")[0]], int(p.split(".")[1]) - 1)]
                PESO[f"*{c}{i}"] = w if i == 0 else .6 * w
                n.append(f"*{c}{i}")
    for c, w in ARRIBA.items():
        if c in ix:
            redes[f"*{c}^"] = [(ix[c], 0)]
            PESO[f"*{c}^"] = w
            SUBE.add(f"*{c}^")
            n.append(f"*{c}^")
    return n


PESO, SUBE, buscando = {}, set(), True
co.extra, co.PESO, co.SUBE = extra, PESO, SUBE


def lee(f=None):
    return {f["pieza"]: (f["placa"], *(float(f[k]) for k in ("columna", "fila")), *(int(f[k]) for k in ("forma", "giro"))) for f in csv.DictReader((f or CSV).open(encoding="utf-8"), delimiter=";")}


def distancias(pos):
    """De cada condensador a la patilla que alimenta, en mm."""
    pin = lambda q: (lambda r, i: (lambda v: np.array([cp.u_col(v[1] + cp.gira(cp.formas(r)[v[3]], v[4])[1][i][0], P), z_fila(v[2] + cp.gira(cp.formas(r)[v[3]], v[4])[1][i][1], P)]))(pos[r]))(q.split(".")[0], int(q.split(".")[1]) - 1)
    return {c: round(float(np.linalg.norm(pin(c + ".1") - pin(m))), 1) for c, (m, *_) in JUNTO.items()}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    cuales = sys.argv[1] if len(sys.argv) > 1 else "AB"
    pasos = int(float(sys.argv[2])) if len(sys.argv) > 2 else 16_000_000
    semillas = int(sys.argv[3]) if len(sys.argv) > 3 else 12
    t = time.time()
    co.coloca("A", 1, 1000)
    pos = lee() if CSV.exists() else {}
    for k in cuales.strip("-"):
        o, m, l = co.coloca(k, semillas, pasos)
        print(f"  placa {k}: solape {m:.2f}, conexiones {l:.0f} mm")
        pos.update(o)
    pos.update(FRANJA)
    for r, (c, f, mm, baja) in RETOQUE.items():
        pos[r] = (pos[r][0], round(c + mm / G, 4), round(f + baja / G, 4), *pos[r][3:])
    co.SAL, buscando = CSV, False
    co.guarda({r: pos[r] for r in cp.PLACA})
    print(f"  {time.time() - t:.0f} s")
    for x in co.detalle(pos):
        print("   ", *x)
    print("  del condensador a su módulo (mm):", distancias(pos))
