"""Componentes comprados, modelados aquí con formas simples (sin modelos de terceros).

`construir(P, m)` devuelve las piezas (con material) y los terminales de cada patilla.
Las posiciones en las placas A y B salen de datos-14-piezas/apendice-a.md, copia del que tenía la guía de montaje.
"""
import csv
import math
import re
from pathlib import Path

import manifold3d as m3
import numpy as np

import piezas as pz
from piezas import caja, cil, cilz, pol, une

RAIZ = pz.AQUI.parent.parent
PASO = 2.54
W, H = 22, 26


# (referencia o componente, columna de medidas-componentes.csv, clave de medidas.csv, lo que se resta)
MAPA = [
    ("BT1", "ancho_mm", "celda_d", 0), ("BT1", "largo_mm", "celda_l", 0),
    ("U4", "largo_mm", "esp_largo", 0), ("U4", "ancho_mm", "esp_ancho", 0),
    ("Adaptador de 2,54 mm del Ra-02", "largo_mm", "ra02_largo", 0), ("Adaptador de 2,54 mm del Ra-02", "ancho_mm", "ra02_ancho", 0),
    ("U7", "largo_mm", "ads_largo", 0), ("U7", "ancho_mm", "ads_ancho", 0),
    ("U3", "largo_mm", "mt_largo", 0), ("U3", "ancho_mm", "mt_ancho", 0), ("U3", "alto_mm", "mt_pot_alto", 2),
    ("U2", "largo_mm", "pololu_largo", 0), ("U2", "ancho_mm", "pololu_ancho", 0),
    ("U1", "largo_mm", "u1_l", 0), ("U1", "ancho_mm", "u1_a", 0), ("U1", "alto_mm", "u1_h", 0),
    ("U6", "largo_mm", "bme_l", 0), ("U6", "ancho_mm", "bme_a", 0), ("U6", "alto_mm", "bme_h", 0),
    ("U8", "largo_mm", "sd_l", 0), ("U8", "ancho_mm", "sd_a", 0), ("U8", "alto_mm", "sd_h", 0),
    ("U9", "largo_mm", "gps_l", 0), ("U9", "ancho_mm", "gps_a", 0), ("U9", "alto_mm", "gps_h", 0),
    ("U10", "largo_mm", "gen_l", 0), ("U10", "ancho_mm", "gen_a", 0), ("U10", "alto_mm", "gen_h", 0),
    ("BZ1", "largo_mm", "zumb_d", 0), ("BZ1", "alto_mm", "zumb_h", 0),
    ("S1, S2", "largo_mm", "int_l", 0), ("S1, S2", "ancho_mm", "int_a", 0),
    ("D2, D3, D10", "ancho_mm", "led_d", 0), ("D2, D3, D10", "largo_mm", "led_l", 0),
    ("Q1, Q2", "largo_mm", "to220_ancho", 0), ("Q1, Q2", "ancho_mm", "to220_fondo", 0), ("Q1, Q2", "alto_mm", "to220_alto", 0),
    ("AE1", "ancho_mm", "antena_d", 0), ("AE1", "largo_mm", "antena_largo", 0),
    ("Cable de alta tensión", "ancho_mm", "cableAT_d", 0), ("S1, S2", "alto_mm", "int_h", 0),
    ("F1", "largo_mm", "f1_d", 0), ("F2", "largo_mm", "f2_d", 0), ("FB1, FB2", "largo_mm", "fb_l", 0), ("FB1, FB2", "ancho_mm", "fb_d", 0),
    ("R33, R34, R35", "largo_mm", "vr37_l", 0), ("R33, R34, R35", "ancho_mm", "vr37_d", 0),
    ("R30, R31", "largo_mm", "sm104_l", 0), ("R30, R31", "alto_mm", "sm104_a", 0), ("R30, R31", "ancho_mm", "sm104_g", 0),
    ("Placa perforada A", "alto_mm", "grosorPlaca", 0),
]


def leer_medidas():
    m = {}
    for f in csv.DictReader((pz.AQUI / "medidas.csv").open(encoding="utf-8"), delimiter=";"):
        m[f["clave"]] = float(f["valor"])
    f = pz.AQUI / "datos-14-piezas/medidas-componentes.csv"   # si está, manda sobre las supuestas de aquí
    if f.exists():
        for l in csv.DictReader(f.open(encoding="utf-8-sig"), delimiter=";"):
            if l["donde_va"] == "alternativa":
                continue
            for refe, campo, clave, resta in MAPA:
                if refe in (l["referencia"], l["componente"]) and l[campo]:
                    m[clave] = float(l[campo].replace(",", ".")) - resta
    return m


def leer_posiciones():
    """{ref: ('A'|'B', [(col, fila), ...])} del apéndice A que tenía la guía con las placas perforadas (datos-14-piezas/apendice-a.md)."""
    txt = (pz.AQUI / "datos-14-piezas/apendice-a.md").read_text(encoding="utf-8").split("## Apéndice A.")[-1]
    pos = {}
    ag = lambda s: (ord(s[0]) - 65, int(s[1:]) - 1)
    for placa in "AB":
        sec = txt.split(f"### Placa {placa}")[1].split("### Placa")[0]
        for l in sec.splitlines():
            c = [x.strip() for x in l.strip().strip("|").split("|")]
            if len(c) < 4 or not re.fullmatch(r"[A-Z]+\d+", c[0]):
                continue
            if "fila de arriba" in c[3]:
                (a0, a1), (b0, b1) = [(ag(x), ag(y)) for x, y in re.findall(r"([A-V]\d+) a ([A-V]\d+)", c[3])]
                pines = [(i, b0[1]) for i in range(b0[0], b1[0] + 1)] + [(i, a0[1]) for i in range(a0[0], a1[0] + 1)]
            else:
                pines = [ag(x) for x in re.findall(r"\b[A-V]\d+\b", c[3])]
            pos[c[0]] = (placa, pines, c[1])
    return pos


def barrido(pts, r, n=12, cerrado=False):
    """Tubo de radio r a lo largo de una línea de puntos."""
    p = np.asarray(pts, float)
    keep = [0] + [i for i in range(1, len(p)) if np.linalg.norm(p[i] - p[i - 1]) > 1e-6]
    p = p[keep]
    if cerrado:
        t = np.roll(p, -1, 0) - np.roll(p, 1, 0)
    else:
        t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    u = np.cross(t[0], [0, 0, 1] if abs(t[0][2]) < 0.9 else [1, 0, 0])
    aros = []
    a = np.arange(n) * 2 * math.pi / n
    for i in range(len(p)):
        u = u - t[i] * (u @ t[i])
        u /= np.linalg.norm(u)
        v = np.cross(t[i], u)
        aros.append(p[i] + r * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * v))
    V = np.concatenate(aros)
    L = len(p)
    i, k = np.meshgrid(np.arange(L if cerrado else L - 1), np.arange(n), indexing="ij")
    i, k = i.ravel(), k.ravel()
    j, q = (i + 1) % L, (k + 1) % n
    F = np.vstack([np.column_stack([i * n + k, i * n + q, j * n + q]), np.column_stack([i * n + k, j * n + q, j * n + k])])
    if not cerrado:
        V = np.vstack([V, p[0], p[-1]])
        c0, c1, k = len(V) - 2, len(V) - 1, np.arange(n)
        q = (k + 1) % n
        F = np.vstack([F, np.column_stack([0 * k + c0, q, k]), np.column_stack([0 * k + c1, (L - 1) * n + k, (L - 1) * n + q])])
    return m3.Manifold(m3.Mesh(V.astype(np.float32), F.astype(np.uint32)))


def curva(ctrl, n=10):
    """Catmull-Rom por los puntos de control."""
    p = np.asarray(ctrl, float)
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(1, len(q) - 2):
        for t in np.linspace(0, 1, n, endpoint=False):
            a, b, c, d = q[i - 1:i + 3]
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [p[-1]])


class Marco:
    """Sistema local (u derecha, v arriba, h hacia fuera) -> mundo."""

    def __init__(s, o, u, v, h):
        s.M = np.column_stack([u, v, h, o]).astype(float)

    def __call__(s, p):
        return s.M[:, :3] @ np.asarray(p, float) + s.M[:, 3]

    def dir(s, d):
        return s.M[:, :3] @ np.asarray(d, float)

    def m(s, x):
        return x.transform(s.M)


COL = "negro marrón rojo naranja amarillo verde azul violeta gris blanco".split()


def bandas(valor):
    """Colores de las bandas de una resistencia a partir de su valor ('4,7 k', '1 k 0,1 %')."""
    fino = "%" in valor
    t = valor.split("%")[0].replace(",", ".").split()
    ohm = float(t[0]) * {"k": 1e3, "M": 1e6, "G": 1e9}.get(t[1] if len(t) > 1 else "", 1)
    n = 3 if fino else 2
    e = math.floor(math.log10(ohm)) - (n - 1)
    dig = str(int(round(ohm / 10 ** e)))
    return [COL[int(x)] for x in dig] + [COL[e] if e >= 0 else "oro", "violeta" if fino else "oro"]


class Escena:
    def __init__(s):
        s.partes = []      # dict(ref, nombre, mat, m, grupo)
        s.term = {}        # 'U4.15' -> lista de (punto, dirección de salida)
        s.textos = []      # (texto, matriz, tamaño, material, grupo)

    def add(s, ref, mat, m, marco=None, grupo=None):
        if marco is not None:
            m = marco.m(m)
        s.partes.append(dict(ref=ref, mat=mat, m=m, grupo=grupo or ref))

    def texto(s, t, marco, p, tam, mat="serigrafia", grupo=None, giro=0):
        a = math.radians(giro)
        R = marco.M[:, :3]
        u = R @ [math.cos(a), math.sin(a), 0]
        v = R @ [-math.sin(a), math.cos(a), 0]
        s.textos.append(dict(t=t, M=np.column_stack([u, v, R[:, 2], marco(p)]).tolist(), tam=tam, mat=mat, grupo=grupo))


def prisma(pts, h0, h1):
    return m3.Manifold.extrude(m3.CrossSection([pts]), h1 - h0).translate((0, 0, h0))


def marco_placa(placa, P, m):
    g = pz.derivadas(P)
    y = m["separacionPlacas"] / 2 + m["grosorPlaca"] / 2
    if placa == "A":
        return Marco((0, y, g.zSep1), (-1, 0, 0), (0, 0, 1), (0, 1, 0))
    return Marco((0, -y, g.zSep1), (1, 0, 0), (0, 0, 1), (0, -1, 0))


def uv(c, f, m):
    return (c - (W - 1) / 2) * PASO, m["altoPlaca"] / 2 + ((H - 1) / 2 - f) * PASO


def construir(P, m):
    E = Escena()
    g = pz.derivadas(P)
    pos = leer_posiciones()
    F = {k: marco_placa(k, P, m) for k in "AB"}
    gp = m["grosorPlaca"]
    usados = {"A": set(), "B": set()}
    for placa, pines, _ in pos.values():
        usados[placa] |= set(pines)

    # ------------------------------------------------ placas perforadas
    w, al = m["anchoPlaca"], m["altoPlaca"]
    borde = m3.CrossSection.square((w, al), False).translate((-w / 2, 0))
    puntos = [uv(c, f, m) for c in range(W) for f in range(H)]
    c1 = m3.CrossSection.circle(0.5, 12)
    c2 = m3.CrossSection.circle(0.93, 20)
    ag = m3.CrossSection.batch_boolean([c1.translate(p) for p in puntos], m3.OpType.Add)
    pad = m3.CrossSection.batch_boolean([c2.translate(p) for p in puntos], m3.OpType.Add)
    pcb = m3.Manifold.extrude(borde - ag, gp).translate((0, 0, -gp))
    cob = (pad - ag) ^ borde
    for k in "AB":
        E.add(f"Placa {k}", "fr4", pcb, F[k])
        E.pcb = pcb
        E.add(f"Placa {k}", "estano", m3.Manifold.extrude(cob, 0.05), F[k])
        E.add(f"Placa {k}", "estano", m3.Manifold.extrude(cob, 0.05).translate((0, 0, -gp - 0.05)), F[k])
        s = []
        for c, f in usados[k]:
            u, v = uv(c, f, m)
            s.append(cil((u, v, -gp - 0.05), (u, v, -gp - m["soldadura_alto"]), 0.85, 0.35, 16))
        E.add(f"Soldaduras {k}", "estano", une(s), F[k], f"Placa {k}")
        E.texto(f"PLACA {k}", F[k], (-w / 2 + 1.3, al / 2 - 12 if k == "A" else 14, 0.03), 1.6, "serigrafia", f"Placa {k}", 90)

    def pin(ref, i, h1, r=0.3, h0=None):
        k, pp, _ = pos[ref]
        u, v = uv(*pp[i], m)
        return cil((u, v, -gp - m["soldadura_alto"] if h0 is None else h0), (u, v, h1), r, seg=10)

    # ------------------------------------------------ piezas pequeñas
    for ref, (k, pp, val) in pos.items():
        fr = F[k]
        q = [np.array(uv(*x, m)) for x in pp]
        add = lambda mat, s: E.add(ref, mat, s, fr)
        t = re.match(r"[A-Z]+", ref)[0]
        if t in ("R", "D", "FB") and len(q) == 2:
            a, b = q
            if t == "R":
                r, l, col = m["res_d"] / 2, m["res_l"], "res_azul" if "%" in val else "res_beige"
            elif t == "FB":
                r, l, col = m["fb_d"] / 2, m["fb_l"], "ferrita"
            elif val.startswith("P6KE"):
                r, l, col = 1.5, 7.0, "epoxi_negro"
            elif val == "1N5817":
                r, l, col = 1.35, 5.2, "epoxi_negro"
            else:
                r, l, col = 0.95, 3.9, "vidrio_naranja"
            h0 = 0.8
            c = lambda z: (a[0], a[1], z)
            if t == "R":
                cue = [cil(c(h0 + 0.3), c(h0 + l - 0.3), r * 0.86, seg=28)]
                for z in (h0, h0 + l - 1.6):
                    cue += [cil(c(z), c(z + 0.4), r * 0.7, r, 28), cil(c(z + 0.4), c(z + 1.2), r, seg=28), cil(c(z + 1.2), c(z + 1.6), r, r * 0.86, 28)]
                add(col, une(cue))
                bs = bandas(val)
                zz = [h0 + 0.5] + [h0 + 1.75 + j * (l - 3.5) / max(1, len(bs) - 3) for j in range(len(bs) - 2)] + [h0 + l - 1.1]
                for col_b, z in zip(bs, zz):
                    rr = r if z in (zz[0], zz[-1]) else r * 0.86
                    add("banda_" + col_b, cil(c(z), c(z + 0.5), rr + 0.04, seg=28))
            else:
                add(col, cil(c(h0), c(h0 + l), r, seg=28))
                if t == "D":   # la banda del cátodo, en el lado de la patilla 1
                    add("banda_negro" if col == "vidrio_naranja" else "banda_gris", cil(c(h0 + 0.5), c(h0 + 1.3), r + 0.04, seg=28))
            z1 = h0 + l
            arco = [(a[0], a[1], z1 - 0.1), (a[0], a[1], z1 + 0.5)]
            for j in range(1, 6):
                s = j / 6
                arco.append((*(a + (b - a) * s), z1 + 0.5 + 0.7 * math.sin(math.pi * s)))
            arco += [(b[0], b[1], z1 + 0.5), (b[0], b[1], 1), (b[0], b[1], -gp - m["soldadura_alto"])]
            add("estano", pin(ref, 0, h0 + 0.1, 0.27) + barrido(arco, 0.27, 8))
        elif t == "C" and "uF" in val and val != "1 uF":
            r = (m["elco100_d"] if val.startswith("100") else m["elco47_d"]) / 2
            ce = (q[0] + q[1]) / 2
            z0, z1 = 0.4, 0.4 + m["elco_alto"]
            c = lambda z: (ce[0], ce[1], z)
            fun = une([cil(c(z0), c(z0 + 0.9), r), cil(c(z0 + 0.9), c(z0 + 1.3), r, r - 0.25), cil(c(z0 + 1.3), c(z0 + 1.7), r - 0.25, r), cil(c(z0 + 1.7), c(z1 - 0.3), r), cil(c(z1 - 0.3), c(z1), r, r - 0.3)])
            lado = (q[1] - q[0]) / np.linalg.norm(q[1] - q[0])
            fra = pz.giro(caja(0, 9, -1.3, 1.3, z0 - 1, z1 + 1), math.degrees(math.atan2(lado[1], lado[0]))).translate((ce[0], ce[1], 0))
            add("elco_funda", fun - fra)
            add("elco_banda", fun ^ fra)
            corte = une([caja(ce[0] - r * .7, ce[0] + r * .7, ce[1] - .12, ce[1] + .12, z1 - .1, z1 + 1), caja(ce[0] - .12, ce[0] + .12, ce[1] - r * .7, ce[1] + r * .7, z1 - .1, z1 + 1)])
            add("aluminio", cil(c(z1), c(z1 + 0.06), r - 0.45) - corte)
            add("estano", pin(ref, 0, z0 + .1, .25) + pin(ref, 1, z0 + .1, .25))
        elif t == "C":
            ce = (q[0] + q[1]) / 2
            an = 5.6 if val == "1 uF" else 4.4
            f = m3.Manifold.sphere(1, 32).scale((an / 2, 1.15, 1.9)).translate((ce[0], ce[1], 3.7))
            add("cer_azul" if "50 V" in val else "cer_naranja", f)
            for j, s in ((0, -1), (1, 1)):
                add("estano", barrido([(*q[j], -gp - m["soldadura_alto"]), (*q[j], 1.0), (ce[0] + s * 1.6, ce[1], 2.6), (ce[0] + s * 1.5, ce[1], 3.4)], .25, 8))
        elif t == "F":
            ce = (q[0] + q[1]) / 2
            an = m[ref.lower() + "_d"]
            al_ = an + 2
            h1 = 2.0
            s = cil((0, -1.5, h1 + an / 2), (0, 1.5, h1 + an / 2), an / 2, seg=64) + caja(-3.2, 3.2, -1.2, 1.2, h1 - .6, h1 + 2)
            add("ptc_amarillo", s.translate((ce[0], ce[1], 0)))
            add("estano", pin(ref, 0, h1 + .5, .4) + pin(ref, 1, h1 + .5, .4))
            Mk = Marco(fr((ce[0], ce[1] - 1.53, h1 + al_ / 2 - 1)), fr.dir((1, 0, 0)), fr.dir((0, 0, 1)), fr.dir((0, -1, 0)))
            E.texto("R185" if ref == "F1" else "R050", Mk, (-2.6, -0.8, 0), 2, "tinta", ref)
        elif t == "Q" and val.startswith("IRF"):
            x, y = q[1]
            h0, h1 = m["to220_patas"], m["to220_patas"] + m["to220_alto"]
            hp = h0 + 8.9
            add("epoxi_negro", caja(x - m["to220_ancho"] / 2, x + m["to220_ancho"] / 2, y + 2.55 - m["to220_fondo"], y + 1.3, h0, hp))
            add("metal", caja(x - m["to220_ancho"] / 2, x + m["to220_ancho"] / 2, y + 1.3, y + 2.55, h0 + .5, h1) - cil((x, y, h1 - 2.9), (x, y + 5, h1 - 2.9), 1.9, seg=32))
            for i in range(3):
                u, v = q[i]
                add("estano", caja(u - .4, u + .4, v - .25, v + .25, -gp - m["soldadura_alto"], h0) + caja(u - .65, u + .65, v - .3, v + .3, 1.2, h0))
            Mk = Marco(fr((x, y + 2.53 - m["to220_fondo"], h0 + 4.5)), fr.dir((1, 0, 0)), fr.dir((0, 0, 1)), fr.dir((0, -1, 0)))
            E.texto("IRF9540N", Mk, (-3.9, 0, 0), 1.7, "serigrafia", ref)
        elif t == "Q":
            x, y = q[1]
            s = cil((x, y, 3), (x, y, 7.6), 2.3, seg=40) - caja(x - 4, x + 4, y - 5, y - 1.25, 0, 9)
            add("epoxi_negro", s)
            for i in range(3):
                add("estano", barrido([(*q[i], -gp - m["soldadura_alto"]), (*q[i], .8), (x + (i - 1) * 1.27, y, 2.6), (x + (i - 1) * 1.27, y, 3.2)], .24, 8))
            Mk = Marco(fr((x, y - 1.27, 5.3)), fr.dir((1, 0, 0)), fr.dir((0, 0, 1)), fr.dir((0, -1, 0)))
            E.texto("BC547B", Mk, (-1.8, -.4, 0), .95, "serigrafia", ref)

    hs = m["separador_pines"]

    def modulo(ref, u0, u1, v0, v1, mat, t=1.6, h=None, pines=None):
        """PCB de un módulo sobre tiras de pines; devuelve la altura de su cara de arriba."""
        fr = F[pos[ref][0]]
        q = [uv(*x, m) for x in pos[ref][1]]
        s = caja(u0, u1, v0, v1, hs, hs + t)
        add = lambda ma, x: E.add(ref, ma, x, fr)
        add(mat, s)
        add("plastico_negro", une([caja(u - 1.27, u + 1.27, v - 1.27, v + 1.27, 0.05, hs) for u, v in q]))
        add("oro", une([caja(u - .32, u + .32, v - .32, v + .32, -gp - m["soldadura_alto"], hs + t + .9) for u, v in q]))
        add("estano", une([cil((u, v, hs + t), (u, v, hs + t + .75), .85, .4, 16) for u, v in q]))
        for i, (u, v) in enumerate(q):
            E.term[f"{ref}.{i + 1}"] = [("mod", fr((u, v, hs + t + .8)), fr.dir((0, 0, 1)))]
        return hs + t, add, q, fr

    # ------------------------------------------------ ESP32 DevKit
    k, pp, _ = pos["U4"]
    vc = uv(0, (pp[0][1] + pp[15][1]) / 2, m)[1]
    L, A = m["esp_largo"], m["esp_ancho"]
    vuelo = L - 14 * PASO   # lo que sobresale de las filas de pines: 72 % por la antena y 28 % por el USB, como en la guía
    u_a = uv(pp[0][0], 0, m)[0] - .72 * vuelo
    top, add, q, fr = modulo("U4", u_a, u_a + L, vc - A / 2, vc + A / 2, "pcb_negra")
    hm = m["esp_modulo_alto"]
    add("pcb_modulo", caja(u_a, u_a + 25.5, vc - 9, vc + 9, top, top + .8))
    add("metal_blindaje", caja(u_a + 7, u_a + 24.3, vc - 7.9, vc + 7.9, top + .8, top + hm))
    pista, x0 = [], u_a + 1
    for j in range(6):   # antena impresa en zigzag
        y = vc - 7 + j * 2.3
        pista += [caja(x0, x0 + 4.4, y, y + .5, top + .8, top + .85), caja(x0 + (4 if j % 2 else 0), x0 + (4.4 if j % 2 else .5), y, y + 2.8, top + .8, top + .85)]
    add("oro", une(pista))
    ue = u_a + L
    add("metal", caja(ue - 5.3, ue + .6, vc - 3.75, vc + 3.75, top, top + 2.7) - caja(ue - 3, ue + 2, vc - 3.35, vc + 3.35, top + .45, top + 2.3))
    add("plastico_negro", caja(ue - 5, ue + .1, vc - 2.6, vc + 2.6, top + 1.1, top + 1.6))
    for s, n in ((1, "EN"), (-1, "BOOT")):
        add("metal", caja(ue - 5.5, ue - 1.5, vc + s * 8.2 - 1.5, vc + s * 8.2 + 1.5, top, top + 1.4))
        add("plastico_negro", cil((ue - 3.5, vc + s * 8.2, top + 1.4), (ue - 3.5, vc + s * 8.2, top + 2), .8, seg=20))
        E.texto(n, fr, (ue - 5.8, vc + s * 8.2 + (1.9 if s > 0 else -2.9), top + .02), 1, "serigrafia", "U4")
    add("epoxi_negro", caja(ue - 13.5, ue - 8.5, vc + 1.3, vc + 6.3, top, top + .9))
    add("epoxi_negro", caja(ue - 14, ue - 10.5, vc - 8, vc - 1.5, top, top + 1.6))
    add("metal", caja(ue - 10.5, ue - 8.8, vc - 6.3, vc - 3.2, top, top + .3))
    for i in range(7):
        add("cer_smd", caja(ue - 22 + i * 1.9, ue - 21 + i * 1.9, vc + 9.3, vc + 9.8, top, top + .5))
    add("led_rojo", caja(ue - 7.3, ue - 6.4, vc - 6, vc - 4.4, top, top + .6))
    add("led_azul", caja(ue - 7.3, ue - 6.4, vc + 4.4, vc + 6, top, top + .6))
    E.texto("ESP-WROOM-32", fr, (u_a + 8, vc + 2, top + hm + .02), 1.9, "tinta", "U4")
    E.texto("FCC ID · WiFi + BT", fr, (u_a + 8, vc - 1.5, top + hm + .02), 1.2, "tinta", "U4")
    nom = "EN VP VN 34 35 32 33 25 26 27 14 12 13 GND VIN 23 22 TX RX 21 19 18 5 17 16 4 2 15 GND 3V3".split()
    for i, (u, v) in enumerate(q):
        E.texto(nom[i], fr, (u + .4, v + (1.3 if i < 15 else -3.4), top + .02), .95, "serigrafia", "U4", 90)

    # ------------------------------------------------ Ra-02 con adaptador
    k, pp, _ = pos["U5"]
    L, A = m["ra02_largo"], m["ra02_ancho"]
    u0, v0 = uv(pp[0][0] + 3.5, pp[0][1] + .6, m)
    u0 -= L / 2
    top, add, q, fr = modulo("U5", u0, u0 + L, v0, v0 + A, "pcb_azul", 1.2)
    uc = u0 + L / 2
    add("pcb_modulo", caja(uc - 8.5, uc + 8.5, v0 + 2.2, v0 + A - .1, top, top + .8))
    add("metal_blindaje", caja(uc - 7.4, uc + 6.2, v0 + 3.2, v0 + 13.6, top + .8, top + 3.2))
    add("oro", une([caja(uc + s * 8.5 - .5, uc + s * 8.5 + .5, v0 + 2.8 + i * 1.8, v0 + 3.9 + i * 1.8, top, top + .86) for s in (-1, 1) for i in range(8)]))
    ax, ay = u0 + L - 1.3, v0 + A - 1.4
    add("oro", cil((ax, ay, top), (ax, ay, top + .1), 1.1, seg=32))
    add("estano", cil((ax, ay, top + .1), (ax, ay, top + .9), 1.0, .5, 20))
    add("oro", cil((uc + 5, v0 + 15.7, top + .8), (uc + 5, v0 + 15.7, top + 1.9), 1.2, seg=28))
    E.term["U5.9"] = [("mod", fr((ax, ay, top + .9)), fr.dir((0, 0, 1)))]
    E.texto("Ra-02", fr, (uc - 6.3, v0 + 9, top + 3.22), 2.6, "tinta", "U5")
    E.texto("SX1278 433 MHz", fr, (uc - 6.3, v0 + 6.4, top + 3.22), 1.25, "tinta", "U5")
    E.texto("ANT", fr, (ax - 1.1, ay - 2.7, top + .02), 1.1, "serigrafia", "U5")

    # ------------------------------------------------ ADS1115
    k, pp, _ = pos["U7"]
    u0, v0 = uv(pp[0][0], pp[0][1], m)
    uc = u0 + 4.5 * PASO
    L, A = m["ads_largo"], m["ads_ancho"]
    top, add, q, fr = modulo("U7", uc - L / 2, uc + L / 2, v0 - 1.4, v0 - 1.4 + A, "pcb_azul")
    add("epoxi_negro", caja(uc - 1.5, uc + 1.5, v0 + 6.5, v0 + 9.5, top, top + 1))
    add("estano", une([caja(uc - 1.2 + i * .5, uc - 1 + i * .5, v0 + 5.6, v0 + 10.4, top, top + .25) for i in range(5)]))
    for x in (-7, -5, 5, 7):
        add("cer_smd", caja(uc + x - .4, uc + x + .4, v0 + 6.8, v0 + 8.5, top, top + .5))
    E.texto("ADS1115", fr, (uc - 4.7, v0 + 11.6, top + .02), 2, "serigrafia", "U7")
    for i, n in enumerate("VDD GND SCL SDA ADR ALR A0 A1 A2 A3".split()):
        E.texto(n, fr, (q[i][0] + .4, v0 + 1.3, top + .02), .95, "serigrafia", "U7", 90)

    # ------------------------------------------------ MT3608
    k, pp, _ = pos["U3"]
    q4 = [uv(*x, m) for x in pp]
    uc, vc = sum(x[0] for x in q4) / 4, sum(x[1] for x in q4) / 4
    A, L = m["mt_ancho"], m["mt_largo"]
    top, add, q, fr = modulo("U3", uc - A / 2, uc + A / 2, vc - L / 2, vc + L / 2, "pcb_azul", 1.2)
    add("epoxi_negro", caja(uc - 3.6, uc + 3.6, vc + 2.5, vc + 9.7, top, top + 3.6))
    add("cobre", cil((uc, vc + 6.1, top + 3.6), (uc, vc + 6.1, top + 3.7), 2.3) - cil((uc, vc + 6.1, top + 3), (uc, vc + 6.1, top + 4), 1.2))
    add("epoxi_negro", caja(uc - 5.7, uc - 2.9, vc - 1.2, vc + 1.6, top, top + 1.1))
    add("epoxi_negro", caja(uc - 6.5, uc - 4, vc - 7.5, vc - 3, top, top + 2.1))
    pa = m["mt_pot_alto"]
    add("pot_azul", caja(uc + 2.4, uc + 7.2, vc - 10.5, vc - 1, top + .3, top + .3 + pa))
    add("laton", cil((uc + 4.8, vc - 9.2, top + .3 + pa), (uc + 4.8, vc - 9.2, top + pa + 1.1), 1.1, seg=24) - caja(uc + 3, uc + 7, vc - 9.4, vc - 9, top + pa + .7, top + pa + 3))
    for s in (1, -1):
        add("cer_smd", caja(uc - 2, uc + 1.2, vc + s * 12.2 - .8, vc + s * 12.2 + .8, top, top + 1.4))
    for i, n in enumerate(("IN+", "IN-", "OUT+", "OUT-")):
        E.texto(n, fr, (q[i][0] - 1.3, q[i][1] + (-2.6 if i < 2 else 1.4), top + .02), 1.2, "serigrafia", "U3")
    E.texto("MT3608", fr, (uc - 7, vc - 11.5, top + .02), 1.5, "serigrafia", "U3")

    # ------------------------------------------------ Pololu U3V16F5
    k, pp, _ = pos["U2"]
    u0, v0 = uv(*pp[1], m)
    L, A = m["pololu_largo"], m["pololu_ancho"]
    top, add, q, fr = modulo("U2", u0 - L / 2, u0 + L / 2, v0 - 1.1, v0 - 1.1 + A, "pcb_verde", 1.0)
    add("ferrita", caja(u0 - 5.6, u0 - 1.8, v0 + 2, v0 + 6, top, top + 1.8))
    add("epoxi_negro", caja(u0 - .8, u0 + 1.2, v0 + 2.6, v0 + 5.4, top, top + .9))
    for i in range(3):
        add("cer_smd", caja(u0 + 2.2 + i * 1.4, u0 + 3 + i * 1.4, v0 + 2.6, v0 + 5.2, top, top + 1))

    # ------------------------------------------------ batería
    x, y = P.celdaX, P.celdaY
    r = m["celda_d"] / 2
    z0 = g.zCelda0 + .2
    z1 = z0 + m["celda_l"]
    fr = Marco((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    cu = une([cilz(x, y, r - .12, z0, z1 - 4.2), cilz(x, y, r - .45, z1 - 4.3, z1 - 3.4), cilz(x, y, r - .12, z1 - 3.5, z1 - .1)])
    E.add("BT1", "metal", cu)
    E.add("BT1", "funda_celda", pz.tubo(x, y, r, r - .11, z0 + .1, z1 - 4.2) + pz.tubo(x, y, r, r - 2.6, z1 - .5, z1 - .05))
    E.add("BT1", "metal", cilz(x, y, 4, z1 - .1, z1))
    # contactos (chapa de 0,2 mm): polo + arriba sale hacia +x, polo - abajo sale por el hueco del portapilas hacia +y
    E.add("BT1", "niquel", cilz(x, y, 4, z1, z1 + .2) + caja(x, x + r + .6, y - 2.5, y + 2.5, z1, z1 + .2) + caja(x + r + .4, x + r + .6, y - 2.5, y + 2.5, z1 - 7, z1 + .2), grupo="BT1")
    E.add("BT1", "niquel", cilz(x, y, 4, z0 - .2, z0) + caja(x - 2.5, x + 2.5, y, y + r + 2.3, z0 - .2, z0) + caja(x - 2.5, x + 2.5, y + r + 2.1, y + r + 2.3, z0 - .2, z0 + 7), grupo="BT1")
    E.term["BT1.1"] = [("mod", np.array((x + r + .6, y, z1 - 5)), np.array((1., 0, 0)))]
    E.term["BT1.2"] = [("mod", np.array((x, y + r + 2.3, z0 + 5)), np.array((0, 1., 0)))]
    Mk = Marco((x, y, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0))
    E.texto("INR18650-30Q 3000 mAh", Marco((x, y - r - .03, z0 + 20), (0, 0, 1), (-1, 0, 0), (0, -1, 0)), (0, -1.2, 0), 2.6, "serigrafia", "BT1")

    # ------------------------------------------------ U1 protección
    z = g.zU1 + P.sueloSoporte
    x0 = P.u1X - m["u1_h"] / 2
    b, l = m["u1_a"] / 2, m["u1_l"]
    E.add("U1", "pcb_verde", caja(x0, x0 + 1, -b, b, z, z + l))
    E.add("U1", "epoxi_negro", une([caja(x0 + 1, x0 + 2.1, -3, 0, z + 5, z + 9.5), caja(x0 + 1, x0 + 2.1, 0.6, 3.6, z + 5, z + 9.5), caja(x0 + 1, x0 + 2.1, -1.5, 1.5, z + 1, z + 3.6)]))
    for i, n in enumerate(("B+", "B-", "P+", "P-")):
        yy = -b + 1 + i * 2
        E.add("U1", "estano", caja(x0 + 1, x0 + 1.1, yy - .8, yy + .8, z + l - 3.4, z + l - .4) + cil((x0 + 1.1, yy, z + l - 1.6), (x0 + 1.7, yy, z + l - 1.6), .75, .4, 16))
        E.term[f"U1.{i + 1}"] = [("mod", np.array((x0 + 1.9, yy, z + l - 1.2)), np.array((0, 0, 1.)))]

    # ------------------------------------------------ BME280
    z = P.bmeZ + P.sueloSoporte
    x0 = P.bmeX - m["bme_h"] / 2
    b, l = m["bme_a"] / 2, m["bme_l"]
    fr = Marco((x0 + 1.2, 0, z), (0, 1, 0), (0, 0, 1), (1, 0, 0))
    E.add("U6", "pcb_violeta", caja(-b, b, 0, l, -1.2, 0) - cil((-b + 2, l - 2.4, -2), (-b + 2, l - 2.4, 1), 1.3, seg=24), fr)
    E.add("U6", "metal", caja(-1.2, 1.3, 8.6, 11.1, 0, .9) - cil((.6, 10.4, .5), (.6, 10.4, 2), .25, seg=12), fr)
    E.add("U6", "cer_smd", une([caja(-4, -3.2, 6, 7.6, 0, .5), caja(3.2, 4, 6, 7.6, 0, .5), caja(2.8, 3.6, 9.5, 11, 0, .5)]), fr)
    for i, n in enumerate("VCC GND SCL SDA CSB SDO".split()):
        yy = (i - 2.5) * 1.75
        E.add("U6", "estano", cil((yy, 1.4, 0), (yy, 1.4, .6), .7, .4, 16), fr)
        E.texto(n, fr, (yy + .35, 2.5, .02), .9, "serigrafia", "U6", 90)
        E.term[f"U6.{i + 1}"] = [("mod", fr((yy, 1.4, .7)), fr.dir((0, 1, 0)))]

    # ------------------------------------------------ GPS BN-220
    X, Y, a, b = P.gpsX, P.gpsY, m["gps_l"] / 2, m["gps_a"] / 2
    z1 = g.zTapa0 - P.holguraAlojamiento
    z0 = z1 - m["gps_h"]
    E.add("U9", "metal_blindaje", caja(X - a + 1, X + a - 4.5, Y - b + 1, Y + b - 1, z0, z0 + 1.2))
    E.add("U9", "pcb_negra", caja(X - a, X + a, Y - b, Y + b, z0 + 1.2, z0 + 2))
    E.add("U9", "ceramica", caja(X - a + .5, X - a + 18.5, Y - 9, Y + 9, z0 + 2, z1 - .05))
    E.add("U9", "plata", caja(X - a + 2.5, X - a + 16.5, Y - 7, Y + 7, z1 - .05, z1) - cilz(X - a + 8, Y, .9, z1 - 1, z1 + 1))
    E.add("U9", "estano", cilz(X - a + 8, Y, .7, z1 - .05, z1 + .15))
    E.add("U9", "conector", caja(X + a - 3.2, X + a, Y - 3, Y + 3, z0 + 2, z0 + 4.6))
    for i in range(4):
        E.term[f"U9.{i + 1}"] = [("mod", np.array((X + a, Y - 2.25 + 1.5 * i, z0 + 3.3)), np.array((1., 0, 0)))]

    # ------------------------------------------------ microSD
    X, Y, a, b = P.sdX, P.sdY, m["sd_l"] / 2, m["sd_a"] / 2
    z0 = g.zLid + P.sdSuelo
    fr = Marco((X, Y, z0), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    E.add("U8", "pcb_negra", caja(-a, a, -b, b, 0, 1.6) - cil((a - 2, b - 2, -1), (a - 2, b - 2, 3), 1.2, seg=24) - cil((a - 2, -b + 2, -1), (a - 2, -b + 2, 3), 1.2, seg=24), fr)
    E.add("U8", "metal", caja(-a + .5, -a + 15.3, -7.2, 7.2, 1.6, 3.5) - caja(-a - 1, -a + 14, -5.6, 5.6, 2.1, 3.1), fr)
    E.add("U8", "microsd", caja(-a - 1.6, -a + 13.4, -5.5, 5.5, 2.2, 3), fr)
    for i, n in enumerate("3V GND CLK SO SI CS".split()):
        yy = (2.5 - i) * PASO
        yy *= .95
        E.add("U8", "estano", cil((a - 5, yy, 1.6), (a - 5, yy, 2.4), .85, .4, 16), fr)
        E.texto(n, fr, (a - 3.6, yy - .4, 1.62), .95, "serigrafia", "U8")
        E.term[f"U8.{i + 1}"] = [("mod", fr((a - 5, yy, 2.5)), np.array((0, 0, 1.)))]

    # ------------------------------------------------ zumbador, interruptores, LED y tapón J1
    zt = g.zTapa0
    x, y = P.buzX, P.buzY
    E.add("BZ1", "plastico_negro", cilz(x, y, m["zumb_d"] / 2, zt - .3 - m["zumb_h"], zt - .3) - cilz(x, y, 1, zt - 1.5, zt))
    E.add("BZ1", "estano", une([cilz(x + s * 3.8, y, .3, zt - .3 - m["zumb_h"] - 3, zt - .3 - m["zumb_h"]) for s in (-1, 1)]))
    for i, s in ((1, 1), (2, -1)):
        E.term[f"BZ1.{i}"] = [("mod", np.array((x + s * 3.8, y, zt - .3 - m["zumb_h"] - 2.6)), np.array((0, 0, -1.)))]
    for n, x, y in (("S1", P.s1X, P.s1Y), ("S2", P.s2X, P.s2Y)):
        a, b = m["int_l"] / 2, m["int_a"] / 2
        E.add(n, "metal", caja(x - a, x + a, y - b, y + b, g.H + .3 - m["int_h"], g.H + .3) - caja(x - 2.2, x + 2.2, y - .9, y + .9, g.H - 1, g.H + 1))
        E.add(n, "plastico_negro", caja(x - 2, x, y - .8, y + .8, g.H - .9, g.H + 1.9) + caja(x - a + .3, x + a - .3, y - b + .3, y + b - .3, g.H - .3 - m["int_h"], g.H + .3 - m["int_h"]))
        E.add(n, "estano", une([caja(x + s * 3 - .4, x + s * 3 + .4, y - .15, y + .15, g.H - 3.1 - m["int_h"], g.H - .3 - m["int_h"]) for s in (-1, 0, 1)]))
        for i, s in ((1, -1), (2, 0)):
            E.term[f"{n}.{i}"] = [("mod", np.array((x + s * 3, y, g.H - 2.9 - m["int_h"])), np.array((0, 0, -1.)))]
    for j, (n, mat) in enumerate((("D2", "led_rojo"), ("D3", "led_ambar"), ("D10", "led_verde"))):
        x, y, r, zp = P.ledX0 + j * P.ledPaso, P.ledY, m["led_d"] / 2, m["led_z_punta"]
        E.add(n, mat, cilz(x, y, r, zp - m["led_l"], zp - r) + (m3.Manifold.sphere(r, 48).translate((x, y, zp - r)) ^ caja(x - 5, x + 5, y - 5, y + 5, zp - r - .1, zp + 1)) + cilz(x, y, r + .4, zp - 8.6, zp - 7.6))
        E.add(n, "estano", une([caja(x + s * 1.27 - .25, x + s * 1.27 + .25, y - .25, y + .25, zp - 8.6 - (4 if s < 0 else 3), zp - 8.5) for s in (-1, 1)]))
        E.term[f"{n}.2"] = [("mod", np.array((x - 1.27, y, zp - 12.4)), np.array((0, 0, -1.)))]
        E.term[f"{n}.1"] = [("mod", np.array((x + 1.27, y, zp - 11.4)), np.array((0, 0, -1.)))]
    a = P.j1Angulo
    c, s = pol(1, a)
    lat = -3.0
    fr = Marco((-s * lat, c * lat, P.j1Z), (-s, c, 0), (0, 0, 1), (c, s, 0))
    r1 = math.sqrt(g.Re ** 2 - 5.6 ** 2) - .15
    E.add("J1", "plastico_negro", caja(-2.54, 2.54, -1.27, 1.27, r1 - 8.6, r1 - 6.1), fr)
    E.add("J1", "oro", une([caja(x - .32, x + .32, -.32, .32, r1 - 11, r1 - .6) for x in (-1.27, 1.27)]), fr)
    E.add("J1", "jumper_rojo", caja(-2.5, 2.5, -1.25, 1.25, r1 - 6, r1), fr)
    for i, x in ((1, -1.27), (2, 1.27)):
        E.term[f"J1.{i}"] = [("mod", fr((x, 0, r1 - 10.8)), fr.dir((0, 0, -1)))]

    # ------------------------------------------------ generador, cinta de cobre y resistencias de alta tensión
    X, Y = P.cajaX, P.cajaY
    a, b = m["gen_a"] / 2, m["gen_h"] / 2
    z0 = g.zInt0 + P.holguraAlojamiento
    z1 = z0 + m["gen_l"]
    E.add("U10", "epoxi_negro", caja(X - a, X + a, Y - b, Y + b, z0, z1))
    # la cinta (0,07 mm) queda abierta por la cara +x para no cerrar la espira
    ci = caja(X - a - .07, X + a + .07, Y - b - .07, Y + b + .07, z0 + 9, z0 + 33) - caja(X - a, X + a, Y - b, Y + b, z0, z1) - caja(X + a - 1, X + a + 1, Y - 6, Y + 1, z0, z1)
    ci += caja(X + a, X + a + .07, Y + 1.2, Y + 2.8, z0 + 30, z1 - .3)
    E.add("U10", "cobre", ci, grupo="Cinta de cobre")
    for i, yy, mat in ((1, -2, "estano"), (2, 0, "estano")):
        E.add("U10", mat, cil((X + a - .5, Y + yy, z1 - 1.2), (X + a + .25, Y + yy, z1 - 1.2), .6, seg=16))
        E.term[f"U10.{i}"] = [("mod", np.array((X + a + .25, Y + yy, z1 - 1.2)), np.array((1., 0, 0)))]
    E.term["U10.malla"] = [("mod", np.array((X + a + .2, Y + 2, z1 - 1.2)), np.array((1., 0, 0)))]
    E.add("U10", "estano", cilz(X - a + 2, Y + b - 3, .8, z1 - .5, z1 + .25))
    E.term["U10.3"] = [("mod", np.array((X - a + 2, Y + b - 3, z1 + .2)), np.array((0, 0, 1.)))]
    E.texto("−HV  IONIZADOR 12 V", Marco((X, Y - b - .09, z0 + 4), (1, 0, 0), (0, 0, 1), (0, -1, 0)), (-9.5, 0, 0), 1.5, "serigrafia", "U10")
    # R33-R35 y R30-R31 NO CABEN junto al generador: se dibujan encima, donde ahora está la tapa de la caja
    zr = z1 + m["vr37_d"] / 2 + .3
    r, l = m["vr37_d"] / 2, m["vr37_l"]
    ys = [Y + b - r - .2 - 4.3 * i for i in range(3)]
    ex = []
    for i, n in enumerate(("R33", "R34", "R35")):
        s = -1 if i % 2 == 0 else 1
        c = lambda t: (X + t, ys[i], zr)
        E.add(n, "res_at", une([cil(c(-l / 2), c(l / 2), r * .9, seg=32), cil(c(-l / 2), c(-l / 2 + 1.6), r, seg=32), cil(c(l / 2 - 1.6), c(l / 2), r, seg=32)]))
        for j, cb in enumerate(("naranja", "naranja", "amarillo", "oro")):
            E.add(n, "banda_" + cb, cil(c(s * (l / 2 - 2.2 - j * 1.5)), c(s * (l / 2 - 2.8 - j * 1.5)), r * .9 + .05, seg=32))
        E.add(n, "estano", cil(c(-l / 2 - 2.6), c(l / 2 + 2.6), .35, seg=12))
        ex += [(X + s * (l / 2 + 2.6), ys[i], zr), (X - s * (l / 2 + 2.6), ys[i], zr)]
    for i, j in ((1, 2), (3, 4)):
        s = 1 if ex[i][0] > X else -1
        A, B = np.array(ex[i]), np.array(ex[j])
        E.add(f"R3{3 + i // 2}", "estano", barrido([A, A + (s * .8, -.6, 0), (A + B) / 2 + (s * 1.3, 0, 0), B + (s * .8, .6, 0), B], .35, 10), grupo="R33")
    E.term["R33.1"] = [("mod", np.array(ex[0]), np.array((-1., 0, 0)))]
    E.term["R35.2"] = [("mod", np.array(ex[5]), np.array((1., 0, 0)))]
    L, A = m["sm104_l"], m["sm104_a"]
    y0 = Y - b + .1
    for i, n in enumerate(("R30", "R31")):
        gr = m["sm104_g"]
        z = z1 + .3 + i * (gr + .3)
        E.add(n, "res_slim", caja(X - L / 2 + .3, X + L / 2 - .3, y0, y0 + A, z, z + gr))
        for s in (-1, 1):
            E.add(n, "estano", caja(X + s * (L / 2 - 1.2), X + s * (L / 2 - .3), y0 + 1, y0 + A - 1, z - .1, z + gr + .1))
        E.texto("1G 10kV", Marco((X, y0 + A / 2, z + gr + .02), (1, 0, 0), (0, 1, 0), (0, 0, 1)), (-4, -.9, 0), 2, "serigrafia", n)
    # unión HV_DIV1 (R30.2-R31.1) en el lado -x y HILO (R35.2-R30.1) en el lado +x
    xm = X - L / 2 + .75
    E.add("R31", "estano", caja(xm - .3, xm + .3, y0 + 3, y0 + 4.5, z1 + gr, z1 + gr + 1))
    E.add("R30", "estano", barrido([ex[5], (ex[5][0] + .9, ex[5][1] - 1, zr - .6), (X + L / 2 - .75, y0 + A + .4, z1 + 1.2), (X + L / 2 - .75, y0 + A - 1.4, z1 + 1.2)], .3, 8))
    E.term["R31.2"] = [("mod", np.array((X + L / 2 - .75, y0 + A / 2, z1 + .7 + 2 * gr)), np.array((0, 0, 1.)))]

    # ------------------------------------------------ propulsor
    E.add("Anillo", "aluminio", barrido([(g.rAnillo * math.cos(t), g.rAnillo * math.sin(t), g.zAnillo) for t in np.arange(180) * 2 * math.pi / 180], P.diamTuboAnillo / 2, 32, True))
    rh = P.diamClavijaHilo / 2 + m["hilo_d"] / 2
    pts = []
    for k in range(6):
        cx, cy = pol(P.ladoHexagono, 60 * k + 180)
        for d in np.linspace(-30, 30, 7):
            dx, dy = pol(rh, 60 * k + 180 + d)
            pts.append((cx + dx, cy + dy, g.zHilo))
    pts.append(pts[0])
    E.add("Hilo", "nicrom", barrido(pts, m["hilo_d"] / 2, 8))
    # engarce del hilo con el cable de alta tensión, junto al soporte de 180 grados
    cx, cy = pol(P.ladoHexagono + rh + .75, 180)
    E.add("Hilo", "laton", cilz(cx, cy, .75, g.zHilo - 1.2, g.zHilo + 2.4))
    E.term["X1.1"] = [("mod", np.array((cx, cy, g.zHilo + 2.3)), np.array((0, 0, 1.)))]
    ay = -g.rAnillo - 1.2
    E.add("Anillo", "estano", cil((0, -g.rAnillo - .2, g.zAnillo + 1.7), (0, ay, g.zAnillo + 2.4), 1.3, .5, 20))
    E.term["X1.2"] = [("mod", np.array((0, ay, g.zAnillo + 2.3)), np.array((0, 0, 1.)))]
    for k in range(3):
        x, y = pol(P.radioVarillas, P.angVarilla0 + 120 * k)
        # rosca M3 simplificada: anillos de paso 0,5 mm
        z0, z1 = P.grosorTapaInf, P.grosorTapaInf + P.largoVarilla
        n = int((z1 - z0) / .5)
        per = [(0, z0)] + [p for i in range(n) for p in ((1.5 * .82, z0 + i * .5), (1.5, z0 + i * .5 + .25))] + [(1.5 * .82, z1), (0, z1)]
        E.add("Varillas de nailon", "nailon", m3.Manifold.revolve(m3.CrossSection([per]), 32).translate((x, y, 0)))
        for z in (g.zF0 - 2.4, g.zF1):
            tu = cilz(0, 0, 0.1, 0, 1)
            tu = m3.Manifold.cylinder(2.4, 5.5 / math.sqrt(3), 5.5 / math.sqrt(3), 6).rotate((0, 0, 30 + P.angVarilla0 + 120 * k)) - m3.Manifold.cylinder(4, 1.5, 1.5, 32).translate((0, 0, -1))
            E.add("Varillas de nailon", "nailon", tu.translate((x, y, z)))

    # ------------------------------------------------ tornillos M3 del cuerpo (cabeza alomada)
    for a in g.angT:
        for z in (P.grosorTapaInf + P.altoBordeTapaInf / 2, g.zSep0 + P.grosorSeparador / 2, g.zTapa0 - P.altoBordeTapaSup / 2):
            fr = Marco((0, 0, z), (0, 0, 1), (-math.sin(math.radians(a)), math.cos(math.radians(a)), 0), (-math.cos(math.radians(a)), -math.sin(math.radians(a)), 0))
            s = cil((0, 0, -g.Re - .05), (0, 0, -g.Re + 5), 1.45, seg=24) + (m3.Manifold.sphere(3.3, 40).scale((1, 1, .55)).translate((0, 0, -g.Re - .05)) ^ caja(-3, 3, -3, 3, -g.Re - 1.7, -g.Re - .05))
            hexa = m3.Manifold.cylinder(1.2, 1.15, 1.15, 6).translate((0, 0, -g.Re - 2))
            E.add("Tornillos M3", "acero", s - hexa, fr)

    # ------------------------------------------------ enganche: mosquetón, giratorio y cuerda
    zo = g.H + P.ojalAlto * .55
    pot = lambda x: math.copysign(abs(x) ** .5, x)
    ov = [(5.6 * pot(math.sin(t)), 0, zo + 8.4 - 8.6 * pot(math.cos(t))) for t in np.arange(96) * 2 * math.pi / 96]
    fr = Marco((0, 0, 0), (0, 1, 0), (-1, 0, 0), (0, 0, 1))
    E.add("Mosquetón", "acero", barrido(ov, 1.1, 14, True), fr)
    E.add("Mosquetón", "acero", cil((5.6, 0, zo + 6), (5.6, 0, zo + 11), 1.6, seg=24), fr)
    zg = zo + 18
    E.add("Giratorio", "laton", barrido([(0, 2 * math.sin(t), zg + 1.2 - 2.4 * math.cos(t)) for t in np.arange(32) * 2 * math.pi / 32], .5, 10, True))
    E.add("Giratorio", "laton", cilz(0, 0, 1.7, zg + 3.2, zg + 7.2) + cilz(0, 0, .8, zg + 2.5, zg + 8.2))
    E.add("Giratorio", "laton", barrido([(2 * math.sin(t), 0, zg + 9.8 - 2.2 * math.cos(t)) for t in np.arange(32) * 2 * math.pi / 32], .5, 10, True))
    cu = curva([(0, 0, zg + 11.2), (.6, .3, zg + 25), (-1.5, 1, zg + 60), (1, 0, zg + 100), (0, 0, zg + 135)], 20)
    E.add("Cuerda del paracaídas", "cuerda", barrido(cu, 1.0, 14))
    E.add("Cuerda del paracaídas", "cuerda", m3.Manifold.sphere(1.9, 24).translate((0, 0, zg + 12.6)))
    E.cuerda = cu
    E.usados, E.marcos, E.pos = usados, F, pos
    return E
