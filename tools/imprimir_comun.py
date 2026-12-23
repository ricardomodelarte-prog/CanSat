"""Herramientas comunes para los PDF de documentos/imprimir/ (hojas A4 dibujadas con matplotlib).

Cada página es un eje que ocupa TODA la hoja y trabaja en milímetros (x hacia la derecha,
y hacia ABAJO, origen en la esquina de arriba a la izquierda). Así, una línea de 50 mm
mide 50 mm en el PDF y se puede comprobar al imprimir. Solo se usa matplotlib, que ya está
en requirements.txt.

No se ejecuta solo: lo importan imprimir_hojas.py, imprimir_placas.py, imprimir_etiquetas.py
e imprimir_paracaidas.py.
"""
import re
from functools import lru_cache
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
from matplotlib.font_manager import FontProperties  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "documentos" / "imprimir"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "figure.max_open_warning": 0,
    "pdf.fonttype": 42,          # letra incrustada como TrueType: el texto se puede buscar y copiar
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
})

A4 = (210.0, 297.0)
PT = 25.4 / 72.0            # milímetros que mide un punto tipográfico
NEGRO, GRIS, GRIS_CLARO, ROJO, VERDE, AZUL = "#111111", "#555555", "#dddddd", "#b00020", "#1b5e20", "#0d47a1"


def nueva_pagina(apaisada=False):
    """Devuelve (fig, ax): una hoja A4 cuyo eje va de 0 a 210 (o 297) mm y de 0 a 297 (o 210) mm, con y hacia abajo."""
    w, h = (A4[1], A4[0]) if apaisada else A4
    fig = plt.figure(figsize=(w / 25.4, h / 25.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(h, 0)
    ax.axis("off")
    ax.ancho, ax.alto = w, h
    return fig, ax


def guardar_pdf(ruta, paginas, titulo, tema=""):
    """Guarda las figuras (una por hoja) en un PDF. Sin fecha de creación: el mismo script da el mismo archivo."""
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    meta = {"Title": titulo, "Author": "Newton_CanSat", "Subject": tema or titulo, "Creator": "tools/imprimir*.py", "Producer": "matplotlib", "CreationDate": None}
    with PdfPages(ruta, metadata=meta) as pdf:
        for fig in paginas:
            pdf.savefig(fig)
            plt.close(fig)
    return ruta


# ----------------------------------------------------------------------------
# Texto: medir, partir en líneas y dibujar (con **negrita** en línea)
# ----------------------------------------------------------------------------
_FUENTES = {}


def _fuente(negrita):
    if negrita not in _FUENTES:
        from matplotlib import ft2font
        from matplotlib.font_manager import findfont
        f = ft2font.FT2Font(findfont(FontProperties(family="DejaVu Sans", weight="bold" if negrita else "normal")))
        f.set_size(100, 72)      # 100 pt a 72 ppp: el avance en píxeles es 100 veces el ancho en puntos de un cuerpo de 1 pt
        _FUENTES[negrita] = f
    return _FUENTES[negrita]


@lru_cache(maxsize=None)
def _avance(c, negrita):
    """Ancho de avance de un carácter en un cuerpo de 1 pt (sin kerning: el error es de décimas de milímetro)."""
    from matplotlib import ft2font
    g = _fuente(negrita).load_char(ord(c), flags=ft2font.LOAD_NO_HINTING)
    return g.linearHoriAdvance / 65536.0 / 100.0


def _ancho_pt(s, pt, negrita):
    return sum(_avance(c, negrita) for c in s) * pt


def ancho_mm(s, pt, negrita=False):
    return _ancho_pt(s, pt, negrita) * PT


def _trozos(s):
    """'a **b** c' -> [('a ', False), ('b', True), (' c', False)]"""
    salida = []
    for i, t in enumerate(re.split(r"\*\*", s)):
        if t:
            salida.append((t, i % 2 == 1))
    return salida


def _palabras(s, negrita_base=False):
    pal = []
    for t, neg in _trozos(s):
        for p in re.findall(r"\S+|\s+", t):
            pal.append((p, neg or negrita_base))
    return pal


def partir(s, ancho, pt, negrita=False):
    """Parte el texto en líneas que caben en `ancho` mm. Cada línea es una lista de (palabra, negrita)."""
    if "\n" in s:
        salida = []
        for t in s.split("\n"):
            salida += partir(t, ancho, pt, negrita)
        return salida
    lineas, actual, w = [], [], 0.0
    for p, neg in _palabras(s, negrita):
        if p.isspace():
            if actual:
                aw = ancho_mm(" ", pt, neg)
                actual.append((" ", neg))
                w += aw
            continue
        pw = ancho_mm(p, pt, neg)
        if actual and w + pw > ancho + 1e-6:
            while actual and actual[-1][0] == " ":
                actual.pop()
            lineas.append(actual)
            actual, w = [], 0.0
        actual.append((p, neg))
        w += pw
    while actual and actual[-1][0] == " ":
        actual.pop()
    if actual or not lineas:
        lineas.append(actual)
    return lineas


def alto_linea(pt, interlineado=1.3):
    return pt * PT * interlineado


def alto_texto(s, ancho, pt, negrita=False, interlineado=1.3):
    return len(partir(s, ancho, pt, negrita)) * alto_linea(pt, interlineado)


def texto(ax, x, y, s, ancho, pt=11, color=NEGRO, negrita=False, interlineado=1.3, align="left", maxlineas=None):
    """Dibuja `s` con su esquina de arriba a la izquierda en (x, y). Devuelve la y de debajo del texto."""
    lineas = partir(s, ancho, pt, negrita)
    if maxlineas:
        lineas = lineas[:maxlineas]
    hl = alto_linea(pt, interlineado)
    for i, lin in enumerate(lineas):
        base = y + i * hl + pt * PT * 0.98 + (hl - pt * PT * 1.0) / 2
        total = sum(ancho_mm(p, pt, neg) for p, neg in lin)
        cx = x if align == "left" else (x + (ancho - total) / 2 if align == "center" else x + ancho - total)
        for p, neg in lin:
            if p != " ":
                ax.text(cx, base, p, fontsize=pt, color=color, fontweight="bold" if neg else "normal", ha="left", va="baseline")
            cx += ancho_mm(p, pt, neg)
    return y + len(lineas) * hl


def rotulo(ax, x, y, s, pt=10, color=NEGRO, negrita=False, ha="left", va="baseline", rot=0, **kw):
    """Texto de una sola línea, sin partir."""
    return ax.text(x, y, s, fontsize=pt, color=color, fontweight="bold" if negrita else "normal", ha=ha, va=va, rotation=rot, **kw)


def caja(ax, x, y, w, h, fc="none", ec=NEGRO, lw=0.8, ls="-", z=1, **kw):
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, lw=lw, ls=ls, zorder=z, **kw))


def casilla(ax, x, y, lado=4.0, lw=1.0):
    """Cuadrado vacío para marcar con bolígrafo; (x, y) es su esquina de arriba a la izquierda."""
    caja(ax, x, y, lado, lado, ec=NEGRO, lw=lw)


# ----------------------------------------------------------------------------
# Tablas con celdas que se parten en varias líneas
# ----------------------------------------------------------------------------
def alto_tabla(filas, anchos, pt, relleno=1.2, cabecera=True, interlineado=1.25):
    h = 0.0
    for i, f in enumerate(filas):
        n = max(len(partir(str(c), a - 2 * relleno, pt, negrita=(cabecera and i == 0))) for c, a in zip(f, anchos))
        h += n * alto_linea(pt, interlineado) + 2 * relleno * 0.8
    return h


def tabla(ax, x, y, filas, anchos, pt=9.5, relleno=1.2, cabecera=True, colores=None, interlineado=1.25, ec="#888888"):
    """Dibuja una tabla. `colores` (opcional) es un dict {fila: color de fondo}. Devuelve la y de debajo."""
    for i, f in enumerate(filas):
        neg = cabecera and i == 0
        lineas = [partir(str(c), a - 2 * relleno, pt, negrita=neg) for c, a in zip(f, anchos)]
        n = max(len(l) for l in lineas)
        h = n * alto_linea(pt, interlineado) + 2 * relleno * 0.8
        fondo = "#e8e8e8" if neg else (colores or {}).get(i)
        if fondo:
            caja(ax, x, y, sum(anchos), h, fc=fondo, ec="none", z=0)
        cx = x
        for c, a in zip(f, anchos):
            texto(ax, cx + relleno, y + relleno * 0.8, str(c), a - 2 * relleno, pt=pt, negrita=neg, interlineado=interlineado)
            caja(ax, cx, y, a, h, ec=ec, lw=0.4)
            cx += a
        y += h
    return y
