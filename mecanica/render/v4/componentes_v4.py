"""Componentes comprados de la v4, con patillas y soldaduras. Cada uno devuelve [(material, sólido)] y sus terminales."""
import csv
import json
import math
import re

import numpy as np

from piezas_v4 import AQUI, G, Cotas, caja, cil, cilz, giro, hexa, m3, tubo, u_col, une, z_fila
from componentes import Marco, bandas, barrido, curva

RAIZ = AQUI.parents[2]
SOLD = 1.0          # lo que sobresale una soldadura por detrás
MH = 1.5            # hueco entre módulo y placa (una tira sobrante de placa perforada sirve de galga)
DR, LR = 2.4, 6.5   # resistencias de tamaño 0207
REDES = json.load((RAIZ / "hardware/redes_previstas.json").open(encoding="utf-8"))["cansat"]
RED = {k: v for k, v in REDES["redes"].items() if k != "U3.4"}      # el elevador de 12 V nuevo tiene 3 patillas
VAL = dict(REDES["valores"], U3="U3V16F12 (12 V)", Q1="IRFU9024N", Q2="IRFU9024N")
PLACA = {r: k for k, l in dict(
    A="C7 C8 C9 C10 C11 C13 C14 Q5 R4 R7 R8 R9 R28 R29 U4 U5",
    B="C1 C2 C3 C4 C5 C6 C12 C15 C16 C17 C18 C19 C20 C21 C22 C23 C24 D1 D4 D5 D6 D7 D8 D9 F1 F2 FB1 FB2 Q1 Q2 Q3 Q4 "
      "R1 R2 R3 R5 R6 R10 R11 R12 R13 R14 R15 R16 R17 R18 R19 R20 R21 R22 R23 R24 R25 R26 R32 U2 U3 U7").items() for r in l.split()}


def npat(ref):
    return max(int(k.split(".")[1]) for k in REDES["redes"] if k.split(".")[0] == ref) if ref not in ("U3",) else 3


# ------------------------------------------------------------ formas: patillas (dc, df), caja (u0, u1, v0, v1) desde la patilla 1 y altura
def formas(ref):
    t, val = re.match(r"[A-Z]+", ref)[0], VAL.get(ref, "")
    ax = lambda n, d, h: ("tumbada", [(0, 0), (n, 0)], (-.95, n * G + .95, -max(d / 2, .95), max(d / 2, .95)), h)
    pie = lambda r, h: ("de pie", [(0, 0), (1, 0)], (-max(r, .95), G + .95, -max(r, .95), max(r, .95)), h)
    if t == "R":
        return [ax(4, DR + .1, 2.75), pie(DR / 2 + .05, 8.9)]
    if t == "D" and val.startswith("P6KE"):
        return [ax(4, 3.1, 3.3), pie(1.55, 9.0)]
    if t == "D" and val == "1N5817":
        return [ax(4, 2.8, 3.0), pie(1.4, 7.2)]
    if t == "D":
        return [ax(3, 2.0, 2.2), pie(1.0, 5.9)]
    if t == "FB":
        return [ax(4, 3.8, 4.0), pie(1.9, 9.0)]
    if t == "C" and "uF" in val and val != "1 uF":
        d = (6.3 if val.startswith("100") else 5.0) + .1
        return [("de pie", [(0, 0), (1, 0)], (G / 2 - d / 2, G / 2 + d / 2, -d / 2, d / 2), 11.5),
                ("tumbado", [(0, 0), (1, 0)], (G / 2 - max(d / 2, 2.25), G / 2 + max(d / 2, 2.25), -.95, 13.2), d + .4)]
    if t == "C":
        a = (5.8 if val == "1 uF" else 5.0) / 2
        a = max(a, G + .95)
        return [("de pie", [(0, 0), (2, 0)], (G - a, G + a, -1.25, 1.25), 5.8)]
    if t == "F":
        d = dict(F1=12.0, F2=7.9)[ref] + .2
        tum = ("tumbado", [(0, 0), (2, 0)], (G - d / 2, G + d / 2, -.95, d + 2.2), 3.5)
        return [tum] if ref == "F1" else [tum, ("de pie", [(0, 0), (2, 0)], (G - d / 2, G + d / 2, -1.6, 1.6), d + 1.6)]   # F1 de pie no cabe
    if ref in ("Q1", "Q2"):   # IPAK (TO-251): 1 puerta, 2 drenador, 3 fuente, igual que el IRF9540N
        return [("de pie", [(0, 0), (1, 0), (2, 0)], (G - 3.5, G + 3.5, -1.3, 1.3), 9.0), ("tumbado", [(0, 0), (1, 0), (2, 0)], (G - 3.5, G + 3.5, -.95, 9.6), 3.2)]
    if t == "Q":
        return [("de pie", [(0, 0), (1, 0), (2, 0)], (G - 3.5, G + 3.5, -2.35, 2.35), 7.8)]
    if ref in ("U2", "U3"):
        return [("plano", [(0, 0), (1, 0), (2, 0)], (G - 6.6, G + 6.6, -1.1, 7.1), MH + 3.1)]
    if ref == "U7":
        return [("plano", [(i, 0) for i in range(10)], (-2.6, 25.5, -1.4, 15.15), MH + 2.7)]
    if ref == "U4":   # Joy-it de 48 x 26 mm, USB arriba: patillas 30..16 y 15..1
        n = 14
        return [("vertical, USB arriba", [(9, n - i) for i in range(15)] + [(0, n - i) for i in range(15)], (-1.57, 9 * G + 1.57, -n * G - 6.22, 6.22), MH + 4.8)]
    if ref == "U5":
        return [("vertical", [(0, i) for i in range(8)], (-1.5, 17.3, -7 * G - 4.31, 4.31), MH + 4.6)]
    raise KeyError(ref)


def gira(fo, g):
    n, p, (a, b, c, d), h = fo
    for _ in range(g):
        p = [(-df, dc) for dc, df in p]
        a, b, c, d = c, d, -b, -a
    return n, p, (a, b, c, d), h


def patilla(u, h1, gp=1.5, r=.3):
    return cil((u, 0, -gp - SOLD), (u, 0, h1), r, seg=10)


def cuerpo(ref, k):
    """Sólidos de la forma k sin girar, con la patilla 1 en el origen (u derecha, v arriba, h hacia fuera)."""
    t, val, gp = re.match(r"[A-Z]+", ref)[0], VAL.get(ref, ""), 1.5
    out = []
    ad = lambda m, s: out.append((m, s))
    if t in ("R", "D", "FB"):
        if t == "R":
            r, l, col = DR / 2, LR, "res_azul" if "%" in val else "res_beige"
        elif t == "FB":
            r, l, col = 1.85, 6.6, "ferrita"
        elif val.startswith("P6KE"):
            r, l, col = 1.5, 6.4, "epoxi_negro"
        elif val == "1N5817":
            r, l, col = 1.35, 4.7, "epoxi_negro"
        else:
            r, l, col = .95, 3.6, "vidrio_naranja"
        if k == 0:
            n = 3 if (t == "D" and not val.startswith("P6KE") and val != "1N5817") else 4
            L, h = n * G, r + .15
            e = lambda x: (x, 0, h)
            x0, x1 = (L - l) / 2, (L + l) / 2
            al = une([patilla(0, h - .3), patilla(L, h - .3), barrido(curva([(0, 0, .2), (0, 0, h - .5), (.45, 0, h), (x0 + .2, 0, h)], 5), .27, 8), barrido(curva([(L, 0, .2), (L, 0, h - .5), (L - .45, 0, h), (x1 - .2, 0, h)], 5), .27, 8)])
        else:
            h0 = .7
            e = lambda z: (0, 0, z)
            x0, x1 = h0, h0 + l
            al = une([patilla(0, h0 + .1), patilla(G, 1.0), barrido(curva([(0, 0, x1 - .1), (0, 0, x1 + .5), (G * .25, 0, x1 + 1.05), (G * .75, 0, x1 + 1.05), (G, 0, x1 + .4), (G, 0, .8)], 6), .27, 8)])
        ad(col, cil(e(x0), e(x1), r, seg=28))
        if t == "R":
            bs = bandas(val)
            for i, b in enumerate(bs):
                z = x0 + .5 + i * (l - 1.5) / (len(bs) - 1)
                ad("banda_" + b, cil(e(z), e(z + .5), r + .04, seg=28))
        elif t == "D":
            ad("banda_negro" if col == "vidrio_naranja" else "banda_gris", cil(e(x0 + .4), e(x0 + 1.1), r + .04, seg=28))
        ad("estano", al)
    elif t == "C" and "uF" in val and val != "1 uF":
        r, a = (3.15 if val.startswith("100") else 2.5), 11.0
        s = cil((0, 0, 0), (0, 0, a), r, seg=48)
        fra = caja(0, 9, -1.2, 1.2, -1, a + 1)
        tap = cil((0, 0, a), (0, 0, a + .05), r - .4, seg=40)
        if k == 0:
            T = lambda q: q.translate((G / 2, 0, .4))
            ad("estano", patilla(0, .6) + patilla(G, .6))
        else:
            T = lambda q: q.rotate((-90, 0, 0)).translate((G / 2, 1.9, r + .15))
            h = r + .15
            ad("estano", une([patilla(x, h - .4) for x in (0, G)] + [barrido(curva([(x, 0, .3), (x, 0, h - .6), (x, .5, h), (x, 2.0, h)], 5), .25, 8) for x in (0, G)]))
        ad("elco_funda", T(s - fra)), ad("elco_banda", T(s ^ fra)), ad("aluminio", T(tap))
    elif t == "C":
        an = 5.6 if val == "1 uF" else 4.4
        ad("cer_azul" if "50 V" in val else "cer_naranja", m3.Manifold.sphere(1, 32).scale((an / 2, 1.15, 1.9)).translate((G, 0, 3.7)))
        ad("estano", une([patilla(x, 1.1, r=.25) for x in (0, 2 * G)] + [barrido([(x, 0, 1.0), (G + s * 1.6, 0, 2.6), (G + s * 1.4, 0, 3.4)], .25, 8) for x, s in ((0, -1), (2 * G, 1))]))
    elif t == "F":
        d = dict(F1=12.0, F2=7.9)[ref]
        dis = cil((0, 0, -1.5), (0, 0, 1.5), d / 2, seg=56)
        if k == 0:
            ad("ptc_amarillo", dis.translate((G, d / 2 + 1.9, 1.75)))
            ad("estano", une([patilla(x, 1.3, r=.35) for x in (0, 2 * G)] + [barrido(curva([(x, 0, .3), (x, 0, 1.3), (x, .5, 1.75), (x, 3.4, 1.75)], 5), .35, 8) for x in (0, 2 * G)]))
        else:
            ad("ptc_amarillo", dis.rotate((90, 0, 0)).translate((G, 0, d / 2 + 1.4)))
            ad("estano", patilla(0, 3.2, r=.35) + patilla(2 * G, 3.2, r=.35))
    elif ref in ("Q1", "Q2"):
        c = une([caja(-3.3, 3.3, 0, 6.1, -1.15, 1.0)])
        al = caja(-2.65, 2.65, 5.9, 7.1, .55, 1.05) + caja(-2.65, 2.65, .4, 6.0, .9, 1.12)
        if k == 0:
            T = lambda q: q.rotate((90, 0, 0)).translate((G, 0, 1.8))
            ad("estano", une([caja(x - .38, x + .38, -.25, .25, -gp - SOLD, 2.0) for x in (0, G, 2 * G)]))
        else:
            T = lambda q: q.translate((G, 2.3, 1.55))
            ad("estano", une([caja(x - .38, x + .38, -.25, .25, -gp - SOLD, 1.8) + caja(x - .38, x + .38, -.25, 2.4, 1.3, 1.8) for x in (0, G, 2 * G)]))
        ad("epoxi_negro", T(c)), ad("metal", T(al - c))
    elif t == "Q":
        ad("epoxi_negro", cil((G, 0, 3), (G, 0, 7.6), 2.3, seg=40) - caja(G - 4, G + 4, -5, -1.25, 0, 9))
        ad("estano", une([patilla(i * G, .9, r=.24) for i in range(3)] + [barrido([(i * G, 0, .8), (G + (i - 1) * 1.27, 0, 2.6), (G + (i - 1) * 1.27, 0, 3.2)], .24, 8) for i in range(3)]))
    elif ref in ("U2", "U3"):
        ad("pcb_azul", caja(G - 6.55, G + 6.55, -1.05, 7.05, MH, MH + 1.0))
        ad("ferrita", caja(G - 4.6, G - .6, 2.0, 6.0, MH + 1.0, MH + 2.95))
        ad("plastico_negro", caja(G + 1.0, G + 4.2, 3.0, 5.6, MH + 1.0, MH + 1.8))
        ad("cer_smd", une([caja(G + x, G + x + 1.3, 1.6, 2.5, MH + 1.0, MH + 2.0) for x in (1.0, 3.0)]))
        ad("oro", une([patilla(i * G, MH + 1.6, r=.32) for i in range(3)]))
    elif ref == "U7":
        ad("pcb_azul", caja(-2.57, 25.43, -1.35, 15.1, MH, MH + 1.6))
        ad("plastico_negro", caja(9.9, 12.9, 6, 9, MH + 1.6, MH + 2.6))
        ad("cer_smd", une([caja(x, x + 1.6, 4, 4.9, MH + 1.6, MH + 2.2) for x in (4, 7, 15, 18)]))
        ad("oro", une([patilla(i * G, MH + 2.1, r=.32) for i in range(10)]))
    elif ref == "U4":
        x0, x1, y0, y1, h = -1.57, 9 * G + 1.57, -14 * G - 6.22, 6.22, MH + 1.6
        xc = (x0 + x1) / 2
        ad("pcb_modulo", caja(x0, x1, y0, y1, MH, h))
        ad("metal_blindaje", caja(xc - 8.0, xc + 8.0, y0 + 7.0, y0 + 24.5, h + .75, h + 3.1))
        ad("pcb_negra", caja(xc - 9, xc + 9, y0 + .05, y0 + 25.5, h, h + .8))
        ad("metal", caja(xc - 3.75, xc + 3.75, y1 - 5.6, y1 + .5, h, h + 2.7))
        ad("plastico_negro", une([caja(xc + s * 9.0 - 1.7, xc + s * 9.0 + 1.7, y1 - 5.0, y1 - .8, h, h + 1.9) for s in (-1, 1)] + [caja(xc - 6.2, xc - 1.2, y1 - 14.5, y1 - 9.5, h, h + 1.0), caja(xc + 2, xc + 7.5, y1 - 13.8, y1 - 10.2, h, h + 1.7)]))
        ad("oro", une([cil((c * G, -f * G, -gp - SOLD), (c * G, -f * G, h + .8), .32, seg=8) for c in (0, 9) for f in range(15)]))
    elif ref == "U5":
        h = MH + 1.6
        ad("pcb_azul", caja(-1.45, 17.25, -7 * G - 4.26, 4.26, MH, h))
        yc = -3.5 * G
        ad("pcb_negra", caja(1.4, 16.9, yc - 8.4, yc + 8.4, h, h + .8))
        ad("metal_blindaje", caja(2.6, 15.0, yc - 7.0, yc + 6.2, h + .75, h + 2.9))
        ad("oro", une([cil((0, -f * G, -gp - SOLD), (0, -f * G, h + .8), .32, seg=8) for f in range(8)]))
    return out


# ------------------------------------------------------------ marcos de las placas
def marco(k, P):
    if k == "A":
        return Marco((0, P.yOut, 0), (-1, 0, 0), (0, 0, 1), (0, 1, 0))
    return Marco((0, -P.yOut, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0))


def agujero(k, c, f, P):
    """Punto del mundo en la cara de soldadura."""
    u = u_col(c, P)
    return np.array([-u if k == "A" else u, P.yIn if k == "A" else -P.yIn, z_fila(f, P)])


class Mundo:
    def __init__(s):
        s.partes, s.term = [], {}

    def add(s, ref, mat, sol, grupo=None, clase="componente"):
        s.partes.append(dict(ref=ref, mat=mat, m=sol, grupo=grupo or ref, clase=clase))


def monta_placas(W, P, pos, extra):
    """pos: ref -> (placa, col, fila, forma, giro). extra: placa -> [(col, fila)] de los cables."""
    pines = {}
    for ref, (k, c, f, fo, g) in pos.items():
        Mk = marco(k, P)
        gi = gira(formas(ref)[fo], g)
        for i, (dc, df) in enumerate(gi[1]):
            pines[f"{ref}.{i + 1}"] = (k, c + dc, f + df)
        if ref == "U5":
            W.term["U5.9"] = [(Mk((u_col(c, P) + 15.9, z_fila(f, P) + 2.6, MH + 1.75)), Mk.dir((0, .6, 1)))]
        for mat, s in cuerpo(ref, fo):
            s = s.rotate((0, 0, -90 * g)).translate((u_col(c, P), z_fila(f, P), 0))
            W.add(ref, mat, Mk.m(s), f"Placa {k}")
    for k in "AB":
        Mk = marco(k, P)
        us = {(c, f) for q, c, f in pines.values() if q == k} | set(extra.get(k, []))
        pun = [(u_col(c, P), z_fila(f, P)) for c in range(P.cols) for f in range(P.filas)]
        ag = m3.CrossSection.batch_boolean([m3.CrossSection.circle(.5, 12).translate(p) for p in pun], m3.OpType.Add)
        pad = m3.CrossSection.batch_boolean([m3.CrossSection.circle(.93, 20).translate(p) for p in pun], m3.OpType.Add)
        bor = m3.CrossSection.square((P.wPl, P.zPl1 - P.zPl0), False).translate((-P.wPl / 2, P.zPl0))
        W.add(f"Placa {k}", "fr4", Mk.m(m3.Manifold.extrude(bor - ag, P.gPl).translate((0, 0, -P.gPl))), f"Placa {k}")
        W.add(f"Placa {k}", "cobre", Mk.m(m3.Manifold.extrude((pad - ag) ^ bor, .04).translate((0, 0, -P.gPl - .04))), f"Placa {k}")
        W.add(f"Soldaduras {k}", "estano", Mk.m(une([cil((u_col(c, P), z_fila(f, P), -P.gPl - .04), (u_col(c, P), z_fila(f, P), -P.gPl - SOLD), .85, .35, 16) for c, f in sorted(us)])), f"Placa {k}")
    return pines


# ------------------------------------------------------------ lo que no va en las placas
def resto(W, P):
    T = W.term
    v = lambda *a: np.array(a, float)
    # celda y contactos
    cx = P.cx
    W.add("BT1", "funda_celda", cilz(cx, 0, P.rCelda, P.zCelda0 + .3, P.zCelda1 - .3))
    W.add("BT1", "niquel", cilz(cx, 0, 8.6, P.zCelda0, P.zCelda0 + .3) + cilz(cx, 0, 4.0, P.zCelda1 - .3, P.zCelda1))
    zf = P.zSep1 + .02
    W.add("Contacto -", "niquel", une([caja(cx - 6, 23.5, -4, 4, zf, zf + .15), caja(23.4, 28.8, -3.9, -.5, zf, zf + .15), caja(28.65, 28.8, -3.9, -.5, zf, P.zU1 + 2.9),
                                       cilz(cx, 0, 1.2, zf, P.zCelda0 - .02), cilz(cx + 4, 0, 1.0, zf, P.zCelda0 - .02)]))      # es W02: la tira llega sola hasta B- de U1
    w, zi = 3.95, 111.6
    p = [(4.45, zi + 1.62), (4.45 + .3, zi + 1.3), (4.45 + .3, zi - .6), (2.6, zi - 2.85), (.8, P.zCelda1 + .16), (-1.0, P.zCelda1 + .5), (-2.6, zi - 1.6)]
    lam = lambda q: une([m3.Manifold.batch_hull([cil((cx - w, *a), (cx + w, *a), .15, seg=8), cil((cx - w, *b), (cx + w, *b), .15, seg=8)]) for a, b in zip(q, q[1:])])
    W.add("Contacto +", "niquel", lam([(4.75, 113.38), (4.75, 111.2)] + p[3:]) + lam([(4.75, 113.38), (-4.0, 113.38), (-5.2, 113.9)]))
    T["BT1.1"] = [(v(cx + 4.3, 4.75, 111.0), v(1, 0, -.4))]
    # U1 y BME280, en la pared vertical
    x = P.xPlaca1 + .05
    z0 = P.zU1
    W.add("U1", "pcb_verde", caja(x, x + 1.2, -4, 4, z0, z0 + 22)), W.add("U1", "epoxi_negro", caja(x + 1.2, x + 2.4, -2.2, 2.2, z0 + 6, z0 + 9.5) + caja(x + 1.2, x + 2.4, -2.2, 2.2, z0 + 12, z0 + 15.5))
    pads = {"U1.2": (-2.0, z0 + 1.6), "U1.1": (2.0, z0 + 1.6), "U1.4": (-2.0, z0 + 20.4), "U1.3": (2.0, z0 + 20.4)}
    W.add("U1", "estano", une([caja(x + 1.2, x + 1.35, y - 1.4, y + 1.4, z - 1.2, z + 1.2) for y, z in pads.values()]))
    for n, (y, z) in pads.items():
        T[n] = [(v(x + 1.35 + .5, y, z), v(.18, 1 if y > 0 else -1, -.3 if n in ("U1.3", "U1.4") else 0))]
    z0 = P.zBme
    W.add("U6", "pcb_violeta", caja(x, x + 1.6, -5.8, 5.8, z0, z0 + 15.4)), W.add("U6", "metal", caja(x + 1.6, x + 2.5, -3.0, -.5, z0 + 6.4, z0 + 8.9))
    for i in range(6):
        y, z = 4.5, z0 + 1.35 + i * G
        W.add("U6", "estano", cil((x - .0, y, z), (x + 1.75, y, z), .8, seg=16))
        T[f"U6.{i + 1}"] = [(v(x + 1.75, y, z), v(1, .8, 0)), (v(x + 1.75, y, z), v(.7, -1, 0))]
    # generador con su cinta de cobre: la cinta tapa solo la parte de arriba, a 20 mm o más de la salida de -HV
    gx, gz = (P.xCam0 + P.xCam1) / 2, P.zGen0 + .3
    W.add("U10", "epoxi_negro", caja(gx - 12.5, gx + 12.5, -10.5, 10.5, gz, gz + 42))
    ci = caja(gx - 12.57, gx + 12.57, -10.57, 10.57, gz + 21, gz + 41.0) - caja(gx - 12.5, gx + 12.5, -10.5, 10.5, 0, 120) - caja(gx - 1, gx + 1, 5, 12, 0, 120)
    W.add("Cinta de cobre", "cobre", ci)
    T["U10.1"], T["U10.2"], T["U10.4"] = [(v(gx + 9.0, -4.6, gz + 42.5), v(1, 0, .22))], [(v(gx + 9.0, -6.4, gz + 42.5), v(1, 0, .22))], [(v(gx + 12.57, -8.0, gz + 39.5), v(1, 0, .6))]
    # cadena de alta tensión: R33-R35 tumbadas en el compartimento y R30, R31 de pie en su canal
    zr = P.zSep1 + 2.35
    ej = [("R33", 7.2, -1), ("R34", 0.0, 1), ("R35", -7.2, -1)]
    for n, y, s in ej:
        xc = -8.6
        W.add(n, "res_at", cil((xc - 4.5, y, zr), (xc + 4.5, y, zr), 2.0, seg=36))
        W.add(n, "estano", cil((xc - 7.0, y, zr), (xc - 4.4, y, zr), .35, seg=10) + cil((xc + 4.4, y, zr), (xc + 7.0, y, zr), .35, seg=10))
    a, b = -8.6 - 7.0, -8.6 + 7.0
    hv = [("HV_OUT", [(-.4, 5.6, zr + 1.0), (-.6, 7.2, zr), (b - .1, 7.2, zr)]), ("HV_S1", [(a + .1, 7.2, zr), (a - .7, 6.5, zr), (a - .7, .7, zr), (a + .1, 0, zr)]),
          ("HV_S2", [(b - .1, 0, zr), (b + .7, -.7, zr), (b + .7, -6.5, zr), (b - .1, -7.2, zr)]),
          ("HILO", [(a + .1, -7.2, zr), (a - .9, -6.2, zr), (a - 1.8, -2.5, zr), (P.xHV + .9, -.4, zr + .3), (P.xHV, 0, zr - .3)])]
    for n, q in hv:
        W.add(n, "estano", barrido(curva(q, 6), .35, 8), "Alta tensión")
    xr = (P.xCanal1 - 28.0) / 2 - .02
    for n, z in (("R30", P.zSep1 + .5), ("R31", P.zSep1 + 28.3)):
        W.add(n, "res_slim", caja(xr - 1.27, xr + 1.27, -3.0, 5.0, z, z + 27.43))
        W.add(n, "estano", une([barrido(curva([(xr, -2.9, z + 13.715 + s * 11.43), (xr, -4.2, z + 13.715 + s * 11.43), (xr, -5.0, z + 13.715 + s * 11.43)], 4), .41, 10) for s in (-1, 1)]))
    zq = [P.zSep1 + .5 + 13.715 + s * 11.43 for s in (-1, 1)] + [P.zSep1 + 28.3 + 13.715 + s * 11.43 for s in (-1, 1)]
    W.add("HILO", "estano", barrido(curva([(xr, -4.9, zq[0]), (xr + .3, -5.7, zq[0] - .3), (xr + 2.0, -5.2, zr), (P.xHV - 1.2, -2.0, zr), (P.xHV - .2, -.3, zr - .1)], 8), .41, 10), "Alta tensión")
    W.add("HV_DIV1", "estano", barrido(curva([(xr, -4.9, zq[1]), (xr, -5.6, zq[1] + .8), (xr, -5.6, zq[2] - .8), (xr, -4.9, zq[2])], 6), .41, 10), "Alta tensión")
    T["R31.2"] = [(v(xr, -5.0, zq[3]), v(0, -1, .3))]
    # W44: del nudo HILO recto hacia abajo; W49: salida del generador, recta hacia abajo
    ze = P.zHilo + 5            # W44 acaba en un pin torneado que entra solo en el enchufe del hilo al juntar las dos mitades
    W.add("W44", "cable_at", cilz(P.xHV, 0, 2.0, ze + .5, P.zSep1 + .3), "Alta tensión", "cable")
    W.add("W44", "estano", cilz(P.xHV, 0, .4, ze + .2, zr - .2) + cilz(P.xHV, 0, .24, P.zHilo + 1.2, ze + .3), "Alta tensión", "cable")
    W.add("W49", "cable_at", cil((-.4, 5.6, zr + 2.6), (-.4, 5.6, gz), 1.6, seg=24), "Alta tensión", "cable"), W.add("W49", "estano", cil((-.4, 5.6, zr + .9), (-.4, 5.6, zr + 2.7), .4, seg=10), "Alta tensión", "cable")
    # hilo caliente y anillo
    q = [(P.lado + 1.8) * np.array([math.cos(math.radians(60 * i)), math.sin(math.radians(60 * i))]) for i in range(6)]
    W.add("Hilo X1", "nicrom", une([cil((*q[i], P.zHilo), (*q[(i + 1) % 6], P.zHilo), .08, seg=8) for i in range(6)]), "Propulsor")
    W.add("Hilo X1", "oro", cilz(P.xHV, 0, P.dEnchufe / 2, P.zHilo, ze) - cilz(P.xHV, 0, .3, P.zHilo + .8, 60), "Propulsor")
    an = [(P.rAnillo * math.cos(t), P.rAnillo * math.sin(t), P.zAnillo) for t in np.linspace(math.radians(-87), math.radians(267), 73)]
    W.add("Anillo X1", "aluminio", barrido(np.array(an), 2.0, 20), "Propulsor")
    T["X1.2"] = [(v(P.xW46, -P.rv, P.zSep1 - 1.0), v(0, 0, 1))]       # sale del canal de la base; el tramo de abajo es fijo:
    x_, y_ = P.xW46, -P.rv
    bajo = curva([(2.9, -P.rAnillo - .1, P.zAnillo - 1.9), (2.95, -P.rAnillo - .5, 5.3), (3.05, -P.rAnillo - 1.6, 5.0), (3.45, y_ + 1.6, 5.0), (x_, y_ + .3, 5.4), (x_, y_, 6.8), (x_, y_, 12.0), (x_, y_, P.zSep1 - 1.0)], 8)
    W.add("W46", "cable_marrón", barrido(bajo, .4, 10), "W46", "cable")
    for a_ in P.angNylon:
        x_, y_ = P.rNylon * math.cos(math.radians(a_)), P.rNylon * math.sin(math.radians(a_))
        W.add("Varillas de nailon", "nailon", cilz(x_, y_, 1.5, .2, 21.5), "Propulsor")
        W.add("Tuercas de nailon", "nailon", hexa(x_, y_, 5.5, 12.4, 14.9, 30) - cilz(x_, y_, 1.5, 0, 30) + hexa(x_, y_, 5.5, 18.1, 20.5, 30) - cilz(x_, y_, 1.5, 0, 30), "Propulsor")
    # varillas de acero, tuercas y tuercas de ojo
    for s, n in ((1, "+y"), (-1, "-y")):
        y = s * P.rv
        W.add(f"Varilla M3 {n}", "acero", cilz(0, y, P.dv / 2, P.zVar0, P.zVar1), "Varillas")
        tu = lambda z: hexa(0, y, P.afT, z, z + P.hT, 30) - cilz(0, y, P.dv / 2 + .01, 0, 130)
        W.add(f"Tuercas M3 {n}", "acero", une([tu(P.zVar0), tu(P.zSep1 + .6)]), "Varillas")
        W.add(f"Terminal de masa {n}", "estano", tubo(0, y, 2.7, 1.55, P.zSep1 + .02, P.zSep1 + .55) + caja(1.8, 4.6, *sorted((y - s * 2.4, y - s * .6)), P.zSep1 + .02, P.zSep1 + .5) - cilz(0, y, 1.55, 0, 60), "Varillas")
        T["MASA" + n] = [(v(4.4, y - s * 1.5, P.zSep1 + .5), v(.4, -s * .5, 1))]
        b = cilz(0, y, 3.75, P.zTot, P.zTot + 3.0) - cilz(0, y, P.dv / 2 + .01, 0, 130)
        ojo = cil((0, y - 1.5, P.zTot + 9.2), (0, y + 1.5, P.zTot + 9.2), 6.5) - cil((0, y - 4, P.zTot + 9.2), (0, y + 4, P.zTot + 9.2), 3.5)
        W.add(f"Tuerca de ojo {n}", "acero", b + (ojo - cilz(0, y, 1.6, 0, P.zVar1 + .4)), "Paracaídas")
    # J1, interruptores, LED, zumbador
    t0, t1 = P.zTapa0, P.zTapa1
    j = lambda q: giro(q.translate((*P.j1, 0)), P.j1ang, *P.j1)
    W.add("J1", "oro", j(une([caja(k * 1.27 - .32, k * 1.27 + .32, -.32, .32, 104.4, 113.4) for k in (-1, 1)])))
    W.add("J1", "plastico_negro", j(caja(-2.54, 2.54, -1.25, 1.25, 107.1, 109.4) - une([caja(k * 1.27 - .33, k * 1.27 + .33, -.33, .33, 90, 120) for k in (-1, 1)])))
    W.add("J1 puente", "jumper_rojo", j(caja(-2.5, 2.5, -1.2, 1.2, 109.6, 114.9) - une([caja(k * 1.27 - .4, k * 1.27 + .4, -.4, .4, 90, 113.5) for k in (-1, 1)])))
    a_ = math.radians(P.j1ang)
    for i, k, d in ((1, -1, (-1, -.25, -.25)), (2, 1, (-.35, .65, -.75))):
        T[f"J1.{i}"] = [(v(P.j1[0] + k * 1.27 * math.cos(a_), P.j1[1] + k * 1.27 * math.sin(a_), 105.0), v(*d))]
    for n, (x_, y_), eje in (("S1", P.s1, "x"), ("S2", P.s2, "y")):
        r = lambda q: (q if eje == "x" else q.rotate((0, 0, 90))).translate((x_, y_, 0))
        W.add(n, "metal", r(caja(-5, 5, -2, 2, 106.8, 112.8))), W.add(n, "plastico_negro", r(caja(-2.2, .2, -1.0, 1.0, 112.8, 114.9)))
        W.add(n, "estano", r(une([caja(k * 2.5 - .3, k * 2.5 + .3, -.2, .2, 103.8, 106.9) for k in (-1, 0, 1)])))
        for i, k in ((1, 0), (2, 1)):
            d = (k * 2.5, 0) if eje == "x" else (0, k * 2.5)
            T[f"{n}.{i}"] = [(v(x_ + d[0], y_ + d[1], 104.4), v(0, 0, -1))]
    for n, (x_, y_), c in (("D2", P.d2, "led_rojo"), ("D3", P.d3, "led_ambar"), ("D10", P.d10, "led_verde")):
        W.add(n, c, cilz(x_, y_, 2.5, 107.2, 112.2) + (m3.Manifold.sphere(2.5, 40).translate((x_, y_, 112.2)) ^ caja(-40, 40, -40, 40, 112.2, 120)) + cilz(x_, y_, 2.9, 106.2, 107.2))
        a_ = math.atan2(y_, x_) + math.pi / 2
        for i, k in ((1, -1), (2, 1)):
            px, py = x_ + k * 1.27 * math.cos(a_), y_ + k * 1.27 * math.sin(a_)
            W.add(n, "estano", cilz(px, py, .28, 103.6, 106.4))
            T[f"{n}.{i}"] = [(v(px, py, 104.2), v(0, 0, -1))]
    W.add("BZ1", "plastico_negro", cilz(*P.bz, 6.0, 105.0, 114.5) - cilz(*P.bz, 1.2, 113.5, 115))
    a_ = math.radians(-60)
    for i, k in ((1, -1), (2, 1)):
        px, py = P.bz[0] + k * 3.8 * math.cos(a_), P.bz[1] + k * 3.8 * math.sin(a_)
        W.add("BZ1", "estano", cilz(px, py, .3, 102.6, 105.1))
        T[f"BZ1.{i}"] = [(v(px, py, 103.2), v(0, 0, -1))]
    # microSD y GPS
    X, Y, lx, ly, _ = P.sd
    z = P.zSd
    W.add("U8", "pcb_negra", caja(X - lx / 2, X + lx / 2, -ly / 2, ly / 2, z, z + 1.6)), W.add("U8", "metal", caja(X - lx / 2 + .6, X + 3, -7.2, 7.2, z + 1.6, z + 3.45))
    W.add("Tarjeta microSD", "microsd", caja(X - lx / 2 - 1.2, X - lx / 2 + .55, -5.5, 5.5, z + 2.0, z + 2.7))
    for i in range(6):
        x_, y_ = X + lx / 2 - 1.4, (i - 2.5) * G
        W.add("U8", "estano", cilz(x_, y_, .8, z - .7, z + 1.85))
        T[f"U8.{i + 1}"] = [(v(x_, y_, z + 1.85), v(.3, 0, 1))]
    X, Y, lx, ly, lz = P.gps
    zg = t0 - lz - .05
    W.add("U9", "ceramica", caja(X - lx / 2, X + lx / 2, -ly / 2, ly / 2, zg + 1.6, t0 - .1)), W.add("U9", "pcb_verde", caja(X - lx / 2, X + lx / 2, -ly / 2, ly / 2, zg, zg + 1.6))
    for i in range(4):
        x_ = X + (i - 1.5) * 1.8
        W.add("U9", "estano", caja(x_ - .5, x_ + .5, ly / 2 - 1.8, ly / 2 - .6, zg - .12, zg + .01))
        T[f"U9.{i + 1}"] = [(v(x_, ly / 2 - 1.0, zg - .1), v(0, .6, -1))]
    # tornillos de la tapita: M3 x 8 avellanados con tuerca
    for x_, y_ in P.tor:
        W.add("Tornillos de la tapita", "acero", cilz(x_, y_, 1.5, 107.0, 113.4) + cil((x_, y_, 113.3), (x_, y_, 114.98), 1.5, 3.0))
        W.add("Tuercas de la tapita", "acero", hexa(x_, y_, 5.5, 108.1, 110.5) - cilz(x_, y_, 1.51, 0, 130))
    return W


def paracaidas(W, P):
    """Brida en V de cordón de 2 mm y mosquetón: solo en la zona de +45 mm."""
    zo, zc = P.zTot + 9.2 + 3.2, P.zTot + 9.2 + 34
    for s in (1, -1):
        y = s * P.rv
        W.add("Brida del paracaídas", "cuerda", barrido(curva([(0, y - s * 2.6, zo - 1.0), (0, y - s * 6, zo + 2.5), (0, s * 3.4, zc - 2.0), (0, s * 1.2, zc)], 8), 1.0, 10), "Paracaídas")
        W.add("Brida del paracaídas", "cuerda", barrido(np.array([(0, y + 2.6 * math.cos(t), zo - 1.6 + 2.4 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]), 1.0, 10, True), "Paracaídas")
    return W
