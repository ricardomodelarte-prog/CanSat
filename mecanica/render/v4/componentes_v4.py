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
# Hueco entre la placa y cada módulo. 2,54 mm es el plástico negro de su tira de pines, que se deja puesto. En U4 no cabe: se quita el plástico
# y se apoya sobre una galga (ver hardware/pcb/datos-reales.csv, de donde salen todas las medidas de los módulos).
HUECO = dict(U2=2.54, U3=2.54, U4=1.5, U5=2.54, U7=2.54)
SUELTA = False      # U5: False, Ra-02 con placa adaptadora de dos filas; True, Ra-02 soldada por sus bordes (versión con PCB)
FILAS4 = 10         # separación de las dos filas de U4, en pasos de 2,54 mm. Joy-it da 25,25 mm; en la placa perforada, 25,4
# Los 16 contactos de la Ra-02, en su orden real (1 arriba a la izquierda, 9 abajo a la derecha), con la patilla que tienen en el circuito.
# GND está en cuatro sitios; los DIO del 1 al 5 no se usan.
PIN = {"U5": ["2", "2b", "1", "7", "8", "DIO1", "DIO2", "DIO3", "2c", "DIO4", "DIO5", "3", "4", "5", "6", "2d"]}
CERAMICO = {"1 uF": (7.62, 3.81, 9.14), "100 nF": (5.08, 3.18, 6.6)}      # largo, grueso y alto máximos: Kemet C330 y C320. El 100 nF comprado puede ser menor
ALTO_F = dict(F1=18.4, F2=13.7)      # fusibles: del doblez de las patas a lo alto del disco
DR, LR = 2.4, 6.8   # resistencias de tamaño 0207 (Yageo: 2,4 ±0,2 x 6,3 ±0,5 mm)
REDES = json.load((RAIZ / "hardware/redes_previstas.json").open(encoding="utf-8"))["cansat"]
RED = {k: v for k, v in REDES["redes"].items() if k != "U3.4"}      # el elevador de 12 V nuevo tiene 3 patillas
VAL = dict(REDES["valores"], U3="U3V16F12 (12 V)", Q1="IRFU9024N", Q2="IRFU9024N")
PLACA = {r: k for k, l in dict(
    A="C7 C8 C9 C10 C11 C13 C14 Q5 R4 R7 R8 R9 R28 R29 U4 U5",
    B="C1 C2 C3 C4 C5 C6 C12 C15 C16 C17 C18 C19 C20 C21 C22 C23 C24 D1 D4 D5 D6 D7 D8 D9 F1 F2 FB1 FB2 Q1 Q2 Q3 Q4 "
      "R1 R2 R3 R5 R6 R10 R11 R12 R13 R14 R15 R16 R17 R18 R19 R20 R21 R22 R23 R24 R25 R26 R32 U2 U3 U7").items() for r in l.split()}


def pin(ref, i):
    """Nombre en el circuito del contacto i (0, 1, 2...) de la forma."""
    return f"{ref}.{PIN[ref][i] if ref in PIN else i + 1}"


def indice(q):
    """Qué contacto de la forma es una patilla del circuito."""
    r, n = q.split(".")
    return PIN[r].index(n) if r in PIN else int(n) - 1


def red(q):
    """Red de una patilla: «U5.2c» es otra patilla de GND, igual que «U5.2»; «U5.DIO1» no va a ningún sitio."""
    r, n = q.split(".")
    return None if n.startswith("DIO") else RED.get(f"{r}.{n.rstrip('bcd')}")


def smd(ref):
    """¿Se suelda sobre la placa, sin agujeros?"""
    return ref == "U5" and SUELTA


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
        return [ax(4, 3.6, 3.8), pie(1.8, 10.0)]      # DO-204AC: hasta Ø3,6 x 7,6 mm (Littelfuse)
    if t == "D" and val == "1N5817":
        return [ax(4, 2.8, 3.0), pie(1.4, 7.7)]
    if t == "D":
        return [ax(3, 2.0, 2.2), pie(1.0, 5.9)]
    if t == "FB":
        return [ax(4, 3.8, 4.0), pie(1.9, 9.0)]
    if t == "C" and "uF" in val and val != "1 uF":
        d = (6.3 if val.startswith("100") else 5.0) + .1
        return [("de pie", [(0, 0), (1, 0)], (G / 2 - d / 2, G / 2 + d / 2, -d / 2, d / 2), 11.5),
                ("tumbado", [(0, 0), (1, 0)], (G / 2 - max(d / 2, 2.25), G / 2 + max(d / 2, 2.25), -.95, 13.2), d + .4)]
    if t == "C":
        l, g, h = CERAMICO["1 uF" if val == "1 uF" else "100 nF"]
        a = max(l / 2 + .05, G + .95)
        return [("de pie", [(0, 0), (2, 0)], (G - a, G + a, -g / 2 - .05, g / 2 + .05), h + 1.35)]
    if t == "F":
        # Tumbados: del doblez de las patas a lo alto del disco hay 18,4 y 13,7 mm como mucho (cota B de Bourns). De pie no caben.
        d = dict(F1=12.0, F2=7.9)[ref] + .2
        return [("tumbado", [(0, 0), (2, 0)], (G - d / 2, G + d / 2, -.95, ALTO_F[ref] + .1), 3.5)]
    if ref in ("Q1", "Q2"):   # IPAK (TO-251): 1 puerta, 2 drenador, 3 fuente, igual que el IRF9540N
        return [("de pie", [(0, 0), (1, 0), (2, 0)], (G - 3.5, G + 3.5, -1.3, 1.45), 9.0), ("tumbado", [(0, 0), (1, 0), (2, 0)], (G - 3.5, G + 3.5, -.95, 9.6), 3.2)]
    if t == "Q":
        return [("de pie", [(0, 0), (1, 0), (2, 0)], (G - 3.5, G + 3.5, -1.85, 2.75), 7.8)]
    # Módulos: contorno y patillas de los planos. Se miran con los componentes hacia ti.
    if ref in ("U2", "U3"):   # Pololu U3V16Fx: patillas en el lado corto; con ellas abajo, de izquierda a derecha: VOUT, GND y VIN. La 1 del circuito es VIN
        return [("plano", [(0, 0), (-1, 0), (-2, 0)], (-2 * G - 1.55, 1.55, -1.3, 11.85), HUECO[ref] + 2.85)]
    if ref == "U7":
        return [("plano", [(i, 0) for i in range(10)], (-2.65, 25.45, -1.8, 15.3), HUECO[ref] + 2.7)]
    if ref == "U4":   # Joy-it de 28,17 x 51,31 mm, USB arriba: patillas 30..16 (izquierda) y 15..1 (derecha)
        n, m = 14, (28.17 - FILAS4 * G) / 2
        return [("vertical, USB arriba", [(FILAS4, n - i) for i in range(15)] + [(0, n - i) for i in range(15)], (-m, FILAS4 * G + m, -n * G - 6.15, 9.6), HUECO[ref] + 4.8)]
    if ref == "U5" and SUELTA:      # Ra-02 de 16 x 17 mm: almohadillas de 2,4 x 1,2 mm, de 0,8 mm por dentro del borde a 1,6 mm por fuera
        p = 2 / G
        return [("soldada por los bordes", [(0, i * p) for i in range(8)] + [(16.8 / G, (7 - i) * p) for i in range(8)], (-1.2, 18.0, -15.55, 2.45), 3.4)]     # arriba, 0,9 mm para la clavija del latiguillo
    if ref == "U5":                 # con adaptador de 27,7 x 20,4 mm: dos filas de 8 a 25,4 mm
        return [("con adaptador", [(0, i) for i in range(8)] + [(10, 7 - i) for i in range(8)], (-1.15, 10 * G + 1.15, -7 * G - 1.31, 1.31), HUECO[ref] + 4.9)]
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
            r, l, col = 1.85, 7.0, "ferrita"
        elif val.startswith("P6KE"):
            r, l, col = 1.8, 7.6, "epoxi_negro"
        elif val == "1N5817":
            r, l, col = 1.35, 5.2, "epoxi_negro"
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
        l, g, h = CERAMICO["1 uF" if val == "1 uF" else "100 nF"]
        r = .6
        ad("cer_azul" if "50 V" in val else "cer_naranja", m3.Manifold.batch_hull([m3.Manifold.sphere(r, 20).translate((G + i * (l / 2 - r), j * (g / 2 - r), 1.3 + h / 2 + k * (h / 2 - r))) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]))
        ad("estano", une([patilla(x, 1.1, r=.25) for x in (0, 2 * G)] + [barrido([(x, 0, 1.0), (G + s * 1.8, 0, 1.6), (G + s * 1.6, 0, 2.2)], .25, 8) for x, s in ((0, -1), (2 * G, 1))]))
    elif t == "F":
        d = dict(F1=12.0, F2=7.9)[ref]
        y = ALTO_F[ref] - d / 2
        ad("ptc_amarillo", cil((G, y, .25), (G, y, 3.25), d / 2, seg=56))
        ad("estano", une([patilla(x, 1.3, r=.26) for x in (0, 2 * G)] + [barrido(curva([(x, 0, .3), (x, 0, 1.3), (x, .5, 1.75), (x, y - d / 2 + 1.8, 1.75)], 5), .26, 8) for x in (0, 2 * G)]))
    elif ref in ("Q1", "Q2"):
        c = une([caja(-3.3, 3.3, 0, 6.1, -1.15, 1.0)])
        al = caja(-2.65, 2.65, 5.9, 7.1, .55, 1.05) + caja(-2.65, 2.65, .4, 6.0, .9, 1.12)
        if k == 0:
            T = lambda q: q.scale((1, 1, -1)).rotate((90, 0, 0)).translate((G, 0, 1.8))        # la aleta, hacia +v: así 1, 2, 3 son G, D, S de izquierda a derecha
            ad("estano", une([caja(x - .38, x + .38, -.25, .25, -gp - SOLD, 2.0) for x in (0, G, 2 * G)]))
        else:
            T = lambda q: q.scale((1, 1, -1)).translate((G, 2.3, 1.55))       # letras hacia arriba y aleta contra la placa (con Kapton debajo)
            ad("estano", une([caja(x - .38, x + .38, -.25, .25, -gp - SOLD, 1.8) + caja(x - .38, x + .38, -.25, 2.4, 1.3, 1.8) for x in (0, G, 2 * G)]))
        ad("epoxi_negro", T(c)), ad("metal", T(al - c))
    elif t == "Q":
        ad("epoxi_negro", cil((G, .05, 2.4), (G, .05, 7.7), 2.67, seg=40) - caja(G - 4, G + 4, -5, -1.8, 0, 9))     # onsemi: hasta 5,33 x 4,19 mm
        ad("estano", une([patilla(i * G, .9, r=.24) for i in range(3)] + [barrido([(i * G, 0, .8), (G + (i - 1) * 1.27, 0, 2.1), (G + (i - 1) * 1.27, 0, 2.6)], .24, 8) for i in range(3)]))
    elif ref in ("U2", "U3"):
        x0, y1, h, z = -2 * G - 1.51, 11.83, HUECO[ref], HUECO[ref] + 1.02
        ad("pcb_azul", caja(x0, 1.51, -1.27, y1, h, z))
        ad("ferrita", caja(x0 + 3.6, x0 + 7.6, y1 - 4.5, y1 - .5, z, z + 1.8))
        ad("plastico_negro", caja(x0 + 3.1, x0 + 4.3, y1 - 8.2, y1 - 6.0, z, z + 1.1))
        ad("cer_smd", une([caja(x0 + a, x0 + a + 2.1, y1 - 10.3, y1 - 9.0, z, z + 1.35) for a in (.95, 5.1)] + [caja(x0 + a, x0 + a + 1.7, y1 - b, y1 - b + 1.0, z, z + .7) for a, b in ((1.1, 2.5), (2.7, 5.7))]))
        ad("plastico_negro", caja(-2 * G - 1.25, 1.25, -1.25, 1.25, .05, h))
        ad("oro", une([patilla(-i * G, z + .6, r=.32) for i in range(3)]))
    elif ref == "U7":
        h = HUECO[ref]
        ad("pcb_azul", caja(-2.6, 25.4, -1.76, 15.24, h, h + 1.6))
        ad("plastico_negro", caja(17.2, 20.2, 6.2, 9.2, h + 1.6, h + 2.6) + caja(-1.25, 9 * G + 1.25, -1.25, 1.25, .05, h))
        ad("cer_smd", une([caja(x, x + 1.4, 6.6, 9.9, h + 1.6, h + 2.2) for x in (-.6, 1.9, 4.4, 7.0, 9.5, 12.0)]))
        ad("oro", une([patilla(i * G, h + 2.1, r=.32) for i in range(10)]))
    elif ref == "U4":
        W4, h = FILAS4 * G, HUECO[ref] + 1.6
        xc, y0, y1 = W4 / 2, -14 * G - 6.15, 9.6          # y0: canto de la antena; y1: canto del USB
        ad("pcb_modulo", caja(xc - 14.085, xc + 14.085, y0, y1, HUECO[ref], h))
        ad("metal_blindaje", caja(xc - 8.0, xc + 8.0, y0 + 7.0, y0 + 24.5, h + .75, h + 3.1))
        ad("pcb_negra", caja(xc - 9, xc + 9, y0 + .05, y0 + 25.5, h, h + .8))
        ad("metal", caja(xc - 3.9, xc + 3.9, y1 - 5.3, y1 + .5, h, h + 2.7))
        ad("plastico_negro", une([caja(xc + s * 8.0 - 1.6, xc + s * 8.0 + 1.6, y1 - 5.7, y1 - 1.7, h, h + 1.9) for s in (-1, 1)] + [caja(xc - 6.2, xc - 1.2, y1 - 14.5, y1 - 9.5, h, h + 1.0), caja(xc + 2, xc + 5.6, y1 - 15.5, y1 - 9, h, h + 1.7)]))
        ad("oro", une([cil((c * G, -f * G, -gp - SOLD), (c * G, -f * G, h + .8), .32, seg=8) for c in (0, FILAS4) for f in range(15)]))
    elif ref == "U5":
        x0, y1, h = (.4, 1.5, .05) if SUELTA else (5 * G - 8, 1.31 - .5, HUECO[ref] + 1.6)          # esquina de arriba a la izquierda de la Ra-02
        if not SUELTA:
            ad("pcb_azul", caja(-1.15, 10 * G + 1.15, -7 * G - 1.31, 1.31, HUECO[ref], h))
            ad("plastico_negro", une([caja(c * G - 1.25, c * G + 1.25, -7 * G - 1.25, 1.25, .05, HUECO[ref]) for c in (0, 10)]))
            ad("oro", une([cil((c * G, -f * G, -gp - SOLD), (c * G, -f * G, h + .8), .32, seg=8) for c in (0, 10) for f in range(8)]))
        else:
            ad("estano", une([m3.Manifold.batch_hull([caja(*sorted((x - s * 1.0, x + s * .9)), y - .45, y + .45, .05, .1), caja(*sorted((x + s * .25, x + s * .45)), y - .45, y + .45, .05, .8)]) for x, s in ((0, 1), (16.8, -1)) for y in (-2. * i for i in range(8))]))
        ad("pcb_negra", caja(x0, x0 + 16, y1 - 17, y1, h, h + .8))
        ad("metal_blindaje", caja(x0 + .8, x0 + 15.2, y1 - 16.2, y1 - 4.3, h + .75, h + 3.2) + caja(x0 + 5.6, x0 + 15.2, y1 - 4.4, y1 - .6, h + .75, h + 3.2))
        ad("metal", caja(x0 + 1.2, x0 + 4.2, y1 - 3.3, y1 - .3, h + .8, h + 2.0))                    # conector IPEX
        ad("metal_blindaje", cil((x0 + 2.7, y1 - 1.8, h + 2.0), (x0 + 2.7, y1 - 1.8, h + 3.3), 1.5, seg=20) + caja(x0 + 1.9, x0 + 3.5, y1 - 1.8, y1 + .9, h + 2.0, h + 3.3))      # clavija del latiguillo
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
            pines[pin(ref, i)] = (k, c + dc, f + df)
        if ref == "U5":
            q = (3.1, 2.4, 2.65) if SUELTA else (5 * G - 5.3, 1.7, HUECO[ref] + 4.25)       # donde sale el cable de la clavija IPEX, hacia arriba
            a = -math.pi / 2 * g
            ro = lambda x, y: (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))
            x, y = ro(*q[:2])
            W.term["U5.9"] = [(Mk((u_col(c, P) + x, z_fila(f, P) + y, q[2])), Mk.dir((*ro(0, 1), .15)))]
        for mat, s in cuerpo(ref, fo):
            s = s.rotate((0, 0, -90 * g)).translate((u_col(c, P), z_fila(f, P), 0))
            W.add(ref, mat, Mk.m(s), f"Placa {k}")
    for k in "AB":
        Mk = marco(k, P)
        us = {(v[1], v[2]) for n, v in pines.items() if v[0] == k and not smd(n.split(".")[0])} | set(extra.get(k, []))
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
        W.add(n, "res_slim", caja(xr - 1.27, xr + 1.27, -3.0, 5.64, z, z + 27.43))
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
        W.add(n, "metal", r(caja(-5, 5, -1.25, 1.25, 106.8, 112.8))), W.add(n, "plastico_negro", r(caja(-2.2, .2, -.7, .7, 112.8, 114.9)))
        W.add(n, "estano", r(une([caja(k * G - .3, k * G + .3, -.3, .3, 103.8, 106.9) for k in (-1, 0, 1)])))
        for i, k in ((1, 0), (2, 1)):
            d = (k * G, 0) if eje == "x" else (0, k * G)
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
    W.add("U8", "pcb_negra", caja(X - lx / 2, X + lx / 2, -ly / 2, ly / 2, z, z + 1.6)), W.add("U8", "metal", caja(X - lx / 2 + .6, X - lx / 2 + 16.0, -7.2, 7.2, z + 1.6, z + 3.45))
    W.add("Tarjeta microSD", "microsd", caja(X - lx / 2 - 1.2, X - lx / 2 + .55, -5.5, 5.5, z + 2.0, z + 2.7))
    for i in range(6):          # las nueve son 3V, GND, CLK, SO, SI, CS, D1, D2 y DET; se usan las seis primeras
        x_, y_ = X + lx / 2 - G, (i - 4) * G
        W.add("U8", "estano", cilz(x_, y_, .8, z - .7, z + 1.85))
        T[f"U8.{i + 1}"] = [(v(x_, y_, z + 1.85), v(.3, 0, 1))]
    X, Y, lx, ly, lz = P.gps
    zg = t0 - lz - .05
    W.add("U9", "ceramica", caja(X - lx / 2, X + lx / 2, -ly / 2, ly / 2, zg + 1.6, t0 - .1)), W.add("U9", "pcb_verde", caja(X - lx / 2, X + lx / 2, -ly / 2, ly / 2, zg, zg + 1.6))
    for i, n in enumerate((2, 3, 4, 1)):      # conector de 4 vías a 1,0 mm: GND, TX, RX y VCC (la 1 del circuito es VCC)
        x_ = X + (i - 1.5) * 1.0
        W.add("U9", "estano", caja(x_ - .3, x_ + .3, ly / 2 - 1.8, ly / 2 - .6, zg - .12, zg + .01))
        T[f"U9.{n}"] = [(v(x_, ly / 2 - 1.0, zg - .1), v(0, .6, -1))]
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
