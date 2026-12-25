# -*- coding: utf-8 -*-
"""Pone fondo, rótulos y esquemas a los fotogramas de render_video.py y hace el MP4.

    python montar_video.py CARPETA --paso 3 --alto 480 --destino salida/borrador.mp4    borrador
    python montar_video.py CARPETA --destino ../../../documentos/video-cansat.mp4        definitivo
    python montar_video.py CARPETA --hoja hoja.png                                       hoja de contacto
    python montar_video.py CARPETA --comprobar                                           rótulos que se pisan, se salen o duran poco

Hacen falta numpy, pillow e imageio-ffmpeg. Letra y colores: los de la presentación (tools/difusion/estilo.py).
"""
import argparse
import math
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
sys.path[:0] = [str(AQUI), str(RAIZ / "tools/difusion")]
import estilo as S  # noqa: E402
import guion_video as g  # noqa: E402

W, H, MARGEN = g.W, g.H, 90
rgb = lambda c, a=1.: (*(int(c[i:i + 2], 16) for i in (0, 2, 4)), round(255 * g.lim(a)))
SS = 2                                     # las figuras se dibujan al doble y se reducen, para que no tengan dientes


@lru_cache(None)
def letra(tam, negrita=False):
    for n in (("calibrib.ttf", "Carlito-Bold.ttf") if negrita else ("calibri.ttf", "Carlito-Regular.ttf")):
        try:
            return ImageFont.truetype(n, tam)
        except OSError:
            pass
    sys.exit("Falta la letra Calibri (o Carlito, que mide lo mismo)")


def ve(t, a, b, entra=.35, sale=.25):
    """Opacidad de un rótulo que se ve de a hasta b."""
    return min(g.suave((t - a) / entra), g.suave((b - t) / sale)) if a <= t < b else 0.


class Lamina:
    """Una capa transparente encima de la imagen. Apunta los rectángulos de los textos para comprobar que no se pisan."""

    def __init__(self):
        self.im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)
        self.fig = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
        self.f = ImageDraw.Draw(self.fig)
        self.usada, self.cajas = False, []

    def texto(self, x, y, t, tam, color, a=1., negrita=False, lado="izq", inter=1.16, cuenta=True):
        """y es el borde de arriba. Devuelve la caja."""
        fu, ls, w, alto = letra(tam, negrita), t.split("\n"), 0, round(tam * inter)
        for i, l in enumerate(ls):
            m = fu.getlength(l)
            w = max(w, m)
            if a > 0:
                self.d.text((x - m if lado == "der" else x - m / 2 if lado == "cen" else x, y + i * alto), l, font=fu, fill=rgb(color, a))
        x0 = x - w if lado == "der" else x - w / 2 if lado == "cen" else x
        c = (x0, y, x0 + w, y + alto * len(ls))
        if cuenta and a > .02:
            self.cajas.append((t.replace("\n", " "), c))
        return c

    def linea(self, p, color, ancho, a=1.):
        self.usada = True
        q = [(x * SS, y * SS) for x, y in p]
        self.f.line(q, fill=rgb(color, a), width=max(1, round(ancho * SS)), joint="curve")

    def circulo(self, x, y, r, color, a=1., borde=None, ancho=0):
        self.usada = True
        self.f.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=rgb(color, a) if color else None, outline=rgb(borde, a) if borde else None, width=round(ancho * SS))

    def arco(self, x, y, r, a0, a1, color, ancho, a=1.):
        self.usada = True
        self.f.arc([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], a0, a1, fill=rgb(color, a), width=round(ancho * SS))

    def flecha(self, x0, y0, x1, y1, color, ancho, a=1., punta=2.6):
        self.usada = True
        v = np.array([x1 - x0, y1 - y0], float)
        n = np.linalg.norm(v)
        v /= n + 1e-9
        q, b = np.array([-v[1], v[0]]), np.array([x1, y1]) - v * ancho * punta
        p = [np.array([x0, y0]) + q * ancho / 2, b + q * ancho / 2, b + q * ancho * punta / 2, (x1, y1), b - q * ancho * punta / 2, b - q * ancho / 2, np.array([x0, y0]) - q * ancho / 2]
        self.f.polygon([(float(x) * SS, float(y) * SS) for x, y in p], fill=rgb(color, a))

    def caja(self, c, color, a=1., r=8):
        self.usada = True
        self.f.rounded_rectangle([v * SS for v in c], r * SS, fill=rgb(color, a))

    def sobre(self, im):
        b = self.fig.getbbox() if self.usada else None
        if b:                              # solo el trozo dibujado: así tarda mucho menos
            x0, y0, x1, y1 = b[0] // SS, b[1] // SS, -(-b[2] // SS), -(-b[3] // SS)
            im.alpha_composite(self.fig.crop((x0 * SS, y0 * SS, x1 * SS, y1 * SS)).resize((x1 - x0, y1 - y0), Image.BOX), (x0, y0))
        im.alpha_composite(self.im)
        return im


# ---------------------------------------------------------------- fondo
@lru_cache(None)
def fondo(cielo=False):
    im = Image.new("RGB", (W, H), "#" + S.CLARO)
    if cielo:                              # la bajada: el claro de siempre, con un poco del azul arriba
        a, b = np.array(rgb("C9DAE8")[:3], float), np.array(rgb(S.CLARO)[:3], float)
        k = np.linspace(0, 1, H)[:, None]
        im = Image.fromarray(np.repeat((a * (1 - k) + b * k).round().astype(np.uint8)[:, None], W, 1))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 29, H], fill="#" + S.MARINO)       # la banda de las diapositivas
    d.rectangle([30, 0, 37, H], fill="#" + S.NARANJA)
    return im.convert("RGBA")


def azar(n):
    x = math.sin(n * 127.1 + 11.7) * 43758.5453
    return x - math.floor(x)


def sombra(im, t):
    a = .26 * (1 - g.paso(t, *(17.3, 18.6)))
    if a <= 0 or t >= g.CORTE:
        return
    p = np.array([g.proyecta((36 * math.cos(k), 36 * math.sin(k), 0), t) for k in np.linspace(0, 2 * math.pi, 40)])
    x0, y0, x1, y1 = *p.min(0), *p.max(0)
    cap = Image.new("L", (W // 4, H // 4), 0)
    ImageDraw.Draw(cap).ellipse([(x0 - 6) / 4, (y0 + 10) / 4, (x1 + 6) / 4, (y1 + 22) / 4], fill=round(255 * a))
    im.paste(Image.new("RGBA", (W, H), rgb(S.MARINO)), (0, 0), cap.filter(ImageFilter.GaussianBlur(7)).resize((W, H), Image.BICUBIC))


# ---------------------------------------------------------------- esquemas dibujados encima
def iones(L, t):
    a = ve(t, 40.7, 45.2, .6)
    if a <= 0:
        return
    # aire: baja por dentro del anillo y sale por la rejilla
    for i in range(14):
        k = (t / 1.6 + azar(i + 40)) % 1
        x, z = -17 + 34 * i / 13, 28 - 40 * k
        q = a * min(1, 5 * k, 5 * (1 - k))
        (x0, y0), (x1, y1) = g.proyecta((x, 6, z + 5), t), g.proyecta((x, 6, z - 5), t)
        L.flecha(x0, y0 - 4, x1, y1 + 7, S.BLANCO, 18, q, 2.0)
        L.flecha(x0, y0, x1, y1, S.AZUL, 9, q, 2.5)
    # iones: salen del hilo (un hexágono) y llegan al anillo. Solo la mitad que se ve en el corte
    for i in range(70):
        c = t / .9 + azar(i)
        k, n = c % 1, math.floor(c)
        th = math.pi * (.03 + .94 * azar(i * 7 + n * 13))
        s = math.pi / 3
        rh = 24 * math.cos(s / 2) / math.cos(th % s - s / 2) * .93
        r = rh + (22.5 - rh) * k
        x, y = g.proyecta((r * math.cos(th), r * math.sin(th), 22 - 12 * (k * .45 + k * k * .55)), t)
        q = a * min(1, 6 * k, 8 * (1 - k))
        L.circulo(x, y, 9, S.BLANCO, q)
        L.circulo(x, y, 6.5, S.VERDE, q)
    b = ve(t, 42.4, 45.2, .5)
    if b > 0:                              # el empuje, hacia arriba
        L.flecha(690, 905, 690, 905 - 235 * g.paso(t, 42.4, 43.1), S.NARANJA, 26, b, 2.3)


def viento(im, t):
    """Rayas de aire que suben: el CanSat baja."""
    L = Lamina()
    for i in range(26):
        k = (t / 1.1 + azar(i)) % 1
        n = math.floor(t / 1.1 + azar(i))
        x, y, l = 830 + 1050 * azar(i * 3 + n * 17), H + 150 - (H + 300) * k, 60 + 70 * azar(i * 5)
        L.linea([(x, y), (x, y + l)], "9DB6CB", 4, .45)
    L.sobre(im)


def bajada(L, t):
    if t >= 49.4:                          # una onda por segundo desde la antena
        x, y = g.proyecta(g.colgado((21, 20.2, 143), t), t)
        for s in range(3):
            k = (t - 49.4) - math.floor(t - 49.4) - s * .13
            if k > 0:
                r, a = 26 + 210 * k, .95 * (1 - k) ** 1.2 * g.lim((54 - t) / .3)
                L.arco(x, y, r, -42, 42, S.VERDE, 7, a)
                L.arco(x, y, r, 138, 222, S.VERDE, 7, a)
    if g.encendido(t):
        for i in range(12):                # el aire que empuja el propulsor, por debajo de la rejilla
            k = (t / .7 + azar(i + 9)) % 1
            p = lambda z: g.proyecta(g.colgado((-20 + 40 * i / 11, 0, z), t), t)
            (x0, y0), (x1, y1) = p(-3 - 20 * k), p(-12 - 20 * k)
            L.flecha(x0, y0, x1, y1, S.NARANJA, 6, math.sin(math.pi * k), 2.6)


def cotas(L, t):
    a = ve(t, 1.2, 5.9, .5)
    if a <= 0:
        return
    o, B, _ = g.camara(t)
    r = B[0]
    k = g.paso(t, 1.2, 2.0)
    M = S.MARINO
    # ancho, debajo de la lata
    p, q = g.proyecta(-33 * r, t), g.proyecta(33 * r, t)
    y, xm = p[1] + 78, (p[0] + q[0]) / 2
    x0, x1 = xm + (p[0] - xm) * k, xm + (q[0] - xm) * k
    L.linea([(x0, y), (x1, y)], M, 4, a)
    for x in (x0, x1):
        L.linea([(x, y - 14), (x, y + 14)], M, 4, a)
    L.texto(xm, y + 12, "66 mm", 38, M, a, True, "cen")
    # alto, a la derecha
    p, q = g.proyecta(33 * r, t), g.proyecta(33 * r + np.array([0, 0, 115]), t)
    x, ym = max(p[0], q[0]) + 60, (p[1] + q[1]) / 2
    y0, y1 = ym + (p[1] - ym) * k, ym + (q[1] - ym) * k
    L.linea([(x, y0), (x, y1)], M, 4, a)
    for y in (y0, y1):
        L.linea([(x - 14, y), (x + 14, y)], M, 4, a)
    L.texto(x + 26, ym - 24, "115 mm", 38, M, a, True)


# ---------------------------------------------------------------- rótulos
def rotulos(L, t):
    if t < 6:
        a = ve(t, .3, 5.9)
        L.texto(MARGEN, 150, "CanSat con\npropulsor iónico", 92, S.MARINO, a, True, inter=1.05)
        L.texto(MARGEN, 372, "Newton_CanSat · IES Isaac Newton", 36, S.GRIS, a)
        cotas(L, t)
    for a0, a1, s in g.TITULOS:
        a = ve(t, a0, a1)
        if a > 0:
            L.texto(MARGEN, 62, s, 64, S.MARINO, a, True)
    for a0, a1, s, p, x, y, c in g.FRASES:
        a = ve(t, a0, a1)
        if a > 0:
            b = L.texto(x, y, s, 68, getattr(S, c), a, True, inter=1.0)
            L.texto(x, b[3] + 8, p, 38, S.TEXTO, a)
    if ve(t, 49.8, 54) > 0:
        si, a = g.encendido(t), ve(t, 49.8, 54)
        L.caja((MARGEN, 640, MARGEN + 250, 702), S.NARANJA if si else S.LINEA, a)
        L.texto(MARGEN + 125, 652, "encendido" if si else "apagado", 40, S.MARINO, a, True, "cen")
    a = ve(t, *g.PERMISO[:2])
    if a > 0:
        L.texto(MARGEN, 790, g.PERMISO[2].replace(": ", ":\n"), 40, S.ROJO, a, True)
    for a0, a1, s, p, gr, pt, x, y, lado in g.ROTULOS:
        a = ve(t, a0, a1)
        if a <= 0:
            continue
        b = L.texto(x, y, s, 44, S.MARINO, a, True, lado, inter=1.05)
        e = L.texto(x, b[3] + 2, p, 36, S.TEXTO, a, False, lado, inter=1.1)
        # la raya sale del nombre, recta, y va hasta la pieza
        q = g.proyecta(g.donde(pt, gr, t), t)
        ym = (b[1] + b[3]) / 2 + 3
        x0 = b[2] + 16 if lado == "izq" else b[0] - 16
        x1 = max(x0 + 20, e[2] + 14) if lado == "izq" else min(x0 - 20, e[0] - 14)      # el codo, donde ya no hay texto debajo
        k = g.paso(t, a0, a0 + .45)
        fin = (x1 + (q[0] - x1) * k, ym + (q[1] - ym) * k)
        L.linea([(x0, ym), (x1, ym), fin], S.BLANCO, 9, a * .9)
        L.linea([(x0, ym), (x1, ym), fin], S.MARINO, 4, a)
        L.circulo(*fin, 12, S.BLANCO, a)
        L.circulo(*fin, 9, S.NARANJA, a)
    m = letra(34, True).getlength(g.AVISO)
    L.caja((MARGEN - 18, 998, MARGEN + m + 18, 1056), S.BLANCO, 1)
    L.texto(MARGEN, 1010, g.AVISO, 34, S.TEXTO, 1, True)
    for a0, a1, s in g.ESQUEMAS:
        a = ve(t, a0, a1, .35, .01)
        if a > 0:
            m = letra(34, True).getlength(s)
            L.caja((W - 60 - m - 36, 998, W - 60, 1056), S.NARANJA, a)
            L.texto(W - 60 - 18, 1010, s, 34, S.MARINO, a, True, "der")


# ---------------------------------------------------------------- cierre: sin 3D
def cierre(t):
    im = Image.new("RGBA", (W, H), rgb(S.MARINO))
    L, C = Lamina(), g.CIERRE
    e = lambda k, d=.5: g.suave((t - C[k]) / d)
    L.texto(110, 120, "¿Baja T/I igual que\nla densidad del aire?", 84, S.BLANCO, e("titulo"), True, inter=1.08)
    L.texto(110, 372, "Es lo que queremos comprobar.\nT/I = empuje por cada unidad de corriente", 40, S.LINEA, e("formula"))
    a = e("nota")
    L.texto(110, 600, "Cálculo, no resultado", 60, S.NARANJA, a, True)
    L.texto(110, 684, "Se medirá en tierra, con una balanza\ny una campana de vacío", 40, S.LINEA, a)
    # los dos ejes van de 80 a 100 % con la misma escala: si bajan igual, sale una recta a 45 grados
    X0, Y0, LADO = 1190, 830, 560
    P = lambda d, v: (X0 + (d - 80) / 20 * LADO, Y0 - (v - 80) / 20 * LADO)
    a = e("grafica")
    L.linea([(X0, Y0 - LADO - 24), (X0, Y0), (X0 + LADO + 24, Y0)], S.LINEA, 4, a)
    for v in (80, 90, 100):
        L.texto(X0 - 18, P(80, v)[1] - 26, f"{v} %", 34, S.LINEA, a, lado="der")
        L.texto(P(v, 80)[0], Y0 + 24, f"{v} %", 34, S.LINEA, a, lado="cen")
    L.texto(X0, Y0 - LADO - 88, "T/I", 42, S.BLANCO, a, True)
    L.texto(X0 + LADO + 24, Y0 + 72, "Densidad del aire", 42, S.BLANCO, a, True, "der")
    k = g.paso(t, C["recta"], C["recta"] + 1.1)
    for i in range(18):                    # de 100 % hacia abajo, a trazos: es una predicción
        d0, d1 = 100 - 17 * i / 18, 100 - 17 * (i + .6) / 18
        if (100 - d1) / 17 <= k:
            L.linea([P(d0, d0), P(d1, d1)], S.NARANJA, 7)
    for v, s, u in ((91, "desde 1.000 m:\n9 % menos", 9 / 17), (85, "en la campana:\n15 % menos", 15 / 17)):
        b = g.suave((k - u) / .1)
        if b > 0:
            x, y = P(v, v)
            L.circulo(x, y, 13, S.MARINO, b, S.NARANJA, 6)
            L.texto(x + 34, y + 2, s, 36, S.BLANCO, b, inter=1.08)
    L.texto(110, 1006, g.AVISO, 34, S.LINEA, 1, True)
    return L.sobre(im), L.cajas


# ---------------------------------------------------------------- un fotograma
CARPETA, PASO = None, 1


def capa3d(n):
    im = Image.open(CARPETA / f"{n - n % PASO:05d}.png").convert("RGBA")
    return im if im.size == (W, H) else im.resize((W, H), Image.BICUBIC)


def compone(n):
    """Fotograma n sin fundidos entre escenas: (imagen, cajas de los textos, capa 3D)."""
    n -= n % PASO if n < g.N3D else 0
    t = n / g.FPS
    if t >= g.ESC["cierre"][0] - 1e-6:
        return (*cierre(t), None)
    baja = t >= g.ESC["bajada"][0] - 1e-6
    im = fondo(baja).copy()
    if baja:
        viento(im, t)
    else:
        sombra(im, t)
    q = capa3d(n)
    if g.CORTE - 1e-6 <= t < g.CORTE + g.MEZCLA:            # de la pieza entera a la pieza cortada
        k = g.suave((t - g.CORTE) / g.MEZCLA)
        a = np.asarray(capa3d(round(g.CORTE * g.FPS) - 1), np.float32)
        b = np.asarray(q, np.float32)
        al = a[..., 3:] * (1 - k) + b[..., 3:] * k          # con el color multiplicado por la opacidad, para que no salgan bordes
        c = (a[..., :3] * a[..., 3:] * (1 - k) + b[..., :3] * b[..., 3:] * k) / np.maximum(al, 1)
        q = Image.fromarray(np.concatenate([c, al], 2).round().clip(0, 255).astype(np.uint8))
    im.alpha_composite(q)
    d = ImageDraw.Draw(im)                                 # la banda, siempre entera
    d.rectangle([0, 0, 29, H], fill="#" + S.MARINO)
    d.rectangle([30, 0, 37, H], fill="#" + S.NARANJA)
    L = Lamina()
    iones(L, t) if not baja else bajada(L, t)
    rotulos(L, t)
    return L.sobre(im), L.cajas, q


def final(n):
    im = compone(n)[0]
    for k in ("bajada", "cierre"):
        c = round(g.ESC[k][0] * g.FPS)
        if c <= n < c + g.MEZCLA * g.FPS:
            im = Image.blend(compone(c - 1)[0], im, g.suave((n - c + 1) / (g.MEZCLA * g.FPS + 1)))
    return im.convert("RGB")


def _empieza(c, p):
    global CARPETA, PASO
    CARPETA, PASO = c, p


def _bytes(a):
    n, alto = a
    im = final(n)
    return (im if alto == H else im.resize((round(alto * 16 / 9 / 2) * 2, alto), Image.LANCZOS)).tobytes()


def comprobar():
    """Avisa de textos que duran menos de 2 s, que se pisan, que se salen o que tapan el dibujo."""
    mal = []
    L = [(a, b, s) for a, b, s in g.TITULOS] + [(x[0], x[1], x[2]) for x in g.ROTULOS + g.FRASES] + [g.PERMISO] + g.ESQUEMAS
    mal += [f"dura {b - a:.1f} s: {s}" for a, b, s in L if b - a < 2]
    vistos = set()
    for n in range(0, round(g.TOTAL * g.FPS), 6):
        if n < g.N3D and not (CARPETA / f"{n - n % PASO:05d}.png").exists():
            continue
        im, cj, q = compone(n)
        al = np.asarray(q)[..., 3] > 128 if q else None
        for i, (s, c) in enumerate(cj):
            if c[0] < 60 or c[1] < 40 or c[2] > W - 40 or c[3] > H - 20:
                vistos.add(f"se sale: {s}")
            if al is not None and s != g.AVISO:             # el aviso lleva su caja: puede ir encima
                f = al[max(0, int(c[1]) + 6):int(c[3]) - 6, max(0, int(c[0])):int(c[2])].mean()
                if f > .005:
                    vistos.add(f"encima del dibujo ({'mucho' if f > .1 else 'poco'}): {s} ({n / g.FPS:.0f} s)")
            for r, e in cj[i + 1:]:
                if min(c[2], e[2]) - max(c[0], e[0]) > 0 and min(c[3], e[3]) - max(c[1], e[1]) > 0:
                    vistos.add(f"se pisan: {s} / {r}")
    return mal + sorted(vistos)


def main():
    global CARPETA, PASO
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("carpeta", type=Path)
    ap.add_argument("--paso", type=int, default=1)
    ap.add_argument("--alto", type=int, default=H)
    ap.add_argument("--destino", type=Path)
    ap.add_argument("--hoja", type=Path)
    ap.add_argument("--tiempos", help="para la hoja: segundos separados por comas")
    ap.add_argument("--columnas", type=int, default=5)
    ap.add_argument("--comprobar", action="store_true")
    ap.add_argument("--procesos", type=int, default=6)
    ap.add_argument("--crf", type=int, default=18)
    a = ap.parse_args()
    _empieza(a.carpeta.resolve(), a.paso)
    if a.comprobar:
        m = comprobar()
        print("\n".join(m) or "Rótulos: bien")
        sys.exit(bool(m))
    if a.hoja:
        ts = [float(x) for x in a.tiempos.split(",")] if a.tiempos else [1.5 + 3 * i for i in range(20)]
        c, w = a.columnas, 1920 // a.columnas * 2 // 2
        h = w * 9 // 16
        P = Image.new("RGB", ((w + 8) * c + 8, (h + 8) * -(-len(ts) // c) + 8), "#7b858f")
        for i, t in enumerate(ts):
            P.paste(final(round(t * g.FPS)).resize((w, h), Image.LANCZOS), (8 + i % c * (w + 8), 8 + i // c * (h + 8)))
        P.save(a.hoja)
        print(a.hoja)
    if a.destino:
        import imageio_ffmpeg
        N, ancho = round(g.TOTAL * g.FPS), round(a.alto * 16 / 9 / 2) * 2
        ff = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ancho}x{a.alto}", "-r", str(g.FPS), "-i", "-", "-an",
                               "-vf", "scale=out_range=tv:out_color_matrix=bt709,format=yuv420p", "-c:v", "libx264", "-profile:v", "high", "-level", "4.1", "-preset", "slow", "-crf", str(a.crf), "-threads", "6",
                               "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-map_metadata", "-1", "-movflags", "+faststart", str(a.destino)], stdin=subprocess.PIPE)
        with ProcessPoolExecutor(a.procesos, initializer=_empieza, initargs=(CARPETA, PASO)) as ex:
            for i in range(0, N, 120):     # de 4 en 4 segundos, para no llenar la memoria
                for b in ex.map(_bytes, [(n, a.alto) for n in range(i, min(N, i + 120))], chunksize=4):
                    ff.stdin.write(b)
        ff.stdin.close()
        if ff.wait():
            sys.exit("ffmpeg ha fallado")
        print(a.destino, f"{N / g.FPS:.0f} s, {a.destino.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
