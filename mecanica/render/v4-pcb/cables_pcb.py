"""Agujeros de los cables en las PCB.

Los nueve cables que unen las placas (W09 a W17) van en el mismo orden y a la misma altura en las dos: salen
rectos, miden lo mismo y no se cruzan. Los demás se reparten para que el cable sea lo más corto posible.
"""
import math

import numpy as np
from scipy.optimize import linear_sum_assignment

import componentes_v4 as cp
from piezas_v4 import G, u_col

ENTRE = "W10 W09 W11 W12 W13 W14 W15 W16 W17".split()       # W09 (5 V) en la fila de dentro: su pista es la más ancha y no pasa entre dos agujeros
CINTA_X, CINTA_PASO = -11.7, 2.4                     # centro y paso de los nueve cables (x del CanSat, mm)
FILA1, FILA2, FILA_GORDA = 1.15, 4.25, 1.40          # del borde de arriba al centro del agujero, mm
PATA = dict(A=(-6.3, -1.0), B=(-6.3, -1.3))          # x de las dos patas de la tapa que sujetan la microSD: delante de ellas no sale ningún cable
Y_REPARTO = 16.05                                    # cara de soldadura de la v1.1: el reparto se hace desde ahí para que un cambio de grosor no mueva agujeros ni pistas
ABAJO = {"W46": ("B", 11), "W50": ("B", 13), "W51": ("A", 7)}      # como en la v4: junto a las varillas


def fila(mm):
    return (mm - G / 2) / G


def reparte(P, pos, W, L):
    """Cambia los agujeros que propone la v4 (w["ext"]) por los de la PCB."""
    T = W.term
    pads = {}
    for ref, (k, c, f, fo, g) in pos.items():
        for i, (dc, df) in enumerate(cp.gira(cp.formas(ref)[fo], g)[1]):
            red = cp.red(cp.pin(ref, i))
            if red:
                pads.setdefault((k, red), []).append((u_col(c + dc, P), P.zPl1 - G / 2 - (f + df) * G))
    col = lambda u: u / G + (P.cols - 1) / 2
    por = {w["id"]: w for w in L}
    ocupa = {"A": [], "B": []}
    for i, n in enumerate(ENTRE):
        x = CINTA_X + (i // 2 - 2) * CINTA_PASO
        for lado, e in enumerate((por[n]["a"], por[n]["b"])):
            k = pos[e.split(".")[0]][0]
            u = -x if k == "A" else x
            por[n]["ext"][lado] = (k, round(col(u), 4), round(fila(FILA1 if i % 2 == 0 else FILA2), 4))
            ocupa[k].append(u)
    for k in "AB":
        sg = -1 if k == "A" else 1
        E = [(w, i) for w in L for i in (0, 1) if w["ext"][i] and w["ext"][i][0] == k and w["id"] not in ENTRE and w["id"] not in ABAJO]
        us = [u for u in (u_col(c, P) for c in range(1, P.cols - 1)) if all(abs(u - v) > 2.3 for v in ocupa[k]) and not PATA[k][0] < sg * u < PATA[k][1]]
        gord = [x for x in E if x[0]["r"] > .5]
        fino = [x for x in E if x[0]["r"] <= .5]

        def coste(w, i, u, mm):
            otro = w["b"] if i == 0 else w["a"]
            z = P.zPl1 - mm
            p = np.array([sg * u, -sg * Y_REPARTO, z])
            q = min(math.hypot(u - a, z - b) for a, b in pads[(k, w["red"])])
            if otro in T:
                d = float(np.linalg.norm(p - T[otro][0][0]))
                return d + .25 * q + (4 * max(0., 6.5 - d) if w["r"] > .5 else 0)
            return q
        M = np.array([[coste(w, i, u, FILA_GORDA) for u in us] for w, i in gord]).reshape(len(gord), len(us))
        a, b = linear_sum_assignment(M)
        for i, j in zip(a, b):
            w, lado = gord[i]
            w["ext"][lado] = (k, round(col(us[j]), 4), round(fila(FILA_GORDA), 4))
        libres = [(u, mm) for j, u in enumerate(us) if j not in set(b) for mm in (FILA1, FILA2)]
        M = np.array([[coste(w, i, u, mm) for u, mm in libres] for w, i in fino])
        a, b = linear_sum_assignment(M)
        for i, j in zip(a, b):
            w, lado = fino[i]
            w["ext"][lado] = (k, round(col(libres[j][0]), 4), round(fila(libres[j][1]), 4))
    return L
