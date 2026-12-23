"""Junta piezas impresas, componentes, puentes y cables en una sola lista de sólidos."""
import pickle

import numpy as np

import componentes_v4 as cp
import piezas_v4 as pz
import rutas_v4 as ru
from componentes import barrido, curva
from piezas_v4 import AQUI, Cotas, une


class Solido:
    """Un sólido con nombre, tipo (impresa, componente, soldadura, puente, cable, conductor), pieza a la que pertenece y material."""

    def __init__(s, nombre, tipo, ref, mat, m, grupo, **k):
        s.nombre, s.tipo, s.ref, s.mat, s.m, s.grupo = nombre, tipo, ref, mat, m, grupo
        s.k = k
        b = m.bounding_box()
        s.lo, s.hi = np.array(b[:3]), np.array(b[3:])


def carga(paracaidas=True):
    d = pickle.load((AQUI / "salida/hilos.pkl").open("rb"))
    P = Cotas()
    W, L0, pines = ru.monta(P, d["pos"])
    if paracaidas:
        cp.paracaidas(W, P)
    S = [Solido(n, "impresa", n, "pla", m, n) for n, m in pz.crear(P)]
    for q in W.partes:
        S.append(Solido(q["ref"], "soldadura" if q["ref"].startswith("Soldaduras") else q["clase"], q["ref"], q["mat"], q["m"], q["grupo"]))
    for h in d["H"]:
        # la funda empieza a 0,8 mm del centro de cada soldadura; dentro solo entra el cobre
        p = h["pts"]
        e = [cp.agujero(h["placa"], *h[q], P) for q in "ab"]
        dis = np.min([np.hypot(*(p - x).T[[0, 2]]) for x in e], axis=0)
        i = np.where((dis > .8) | (np.abs(p[:, 1]) < P.yIn - 1.25))[0]
        p2 = p[i[0]:i[-1] + 1]
        if len(p2) > 2:
            S.append(Solido(h["id"], "puente", h["id"], h["color"], barrido(p2, h["r"], 10), "Placa " + h["placa"], hilo=h))
        S.append(Solido(h["id"], "cobre", h["id"], "cobre", barrido(p, .13, 6), "Placa " + h["placa"], hilo=h))
    for w in d["L"]:
        p, r = w["pts"], w["r"]
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        f = curva(p, 3)
        t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(f, axis=0), axis=1))]
        a, b = w["pun"][0][2], w["pun"][1][2]
        if w["id"] == "W48":
            q = np.vstack([f[t >= a], [P.ant[0], P.ant[1], P.zTot + 4], [P.ant[0], P.ant[1], P.zTot + 30]])
            S.append(Solido("W48", "cable", "W48", w["color"], barrido(q, r, 14), "W48", hilo=w))
        else:
            S.append(Solido(w["id"], "cable", w["id"], w["color"], barrido(f[(t >= a) & (t <= t[-1] - b)], r, 14), w["id"], hilo=w))
        c = barrido(f if w["id"] != "W48" else f[t <= a + .3], min(.4, r * .5), 8)
        S.append(Solido(w["id"], "conductor", w["id"], "estano", c, w["id"], hilo=w))
        w["largo"] = float(s[-1])
    return P, W, d["L"], d["H"], pines, S
