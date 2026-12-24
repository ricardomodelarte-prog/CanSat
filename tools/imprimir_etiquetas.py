"""Etiquetas para los cables -> documentos/imprimir/etiquetas-cables.pdf

Uso:  .venv/Scripts/python.exe tools/imprimir_etiquetas.py

Lee hardware/tabla-de-cables.csv (separador ';') y saca DOS etiquetas por cable, una por extremo. Cada etiqueta lleva
el número (W01...), el color del cable, la sección, a cuánto se corta, el momento en que se suelda, el extremo en el que va («AQUÍ») y el otro («VA A»).
Tamaño de cada etiqueta: 45,7 x 25,4 mm, 4 columnas x 10 filas por hoja A4 (un tamaño típico de hoja adhesiva A4;
también sirve para recortar a mano: cada etiqueta lleva su marco fino).

Cómo se usa: casi todos los cables miden menos de 50 mm, así que la etiqueta no se queda puesta. Se corta el cable y se
pega con cinta a su primera etiqueta. La segunda sirve para tacharla al soldar el otro extremo. La etiqueta no vuela.
El color de la banda de la izquierda es el del cable que se debe usar.
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from matplotlib.patches import Rectangle  # noqa: E402
from imprimir_comun import GRIS, NEGRO, RAIZ, ROJO, SALIDA, caja, guardar_pdf, nueva_pagina, rotulo, texto  # noqa: E402

CSV = RAIZ / "hardware" / "tabla-de-cables.csv"
ETQ_W, ETQ_H = 45.7, 25.4
COLUMNAS, FILAS = 4, 10
HGAP = 2.5
POR_HOJA = COLUMNAS * FILAS
COLORES = {"rojo": "#d32f2f", "negro": "#212121", "naranja": "#ef6c00", "marrón": "#6d4c41", "marron": "#6d4c41", "amarillo": "#fdd835",
           "verde": "#2e7d32", "azul": "#1565c0", "blanco": "#ffffff", "violeta": "#7b1fa2", "gris": "#9e9e9e"}
BANDA = 5.0


def leer_cables():
    with open(CSV, encoding="utf-8", newline="") as f:
        filas = list(csv.DictReader(f, delimiter=";"))
    assert filas, f"{CSV} está vacío"
    return filas


def etiquetas(cables):
    """[(cable, extremo)] con extremo 1 y 2 de cada cable, en orden."""
    salida = []
    for c in cables:
        salida.append((c, 1))
        salida.append((c, 2))
    return salida


def _color(c):
    nom = c["color"].strip().lower()
    if nom in COLORES:
        return COLORES[nom], nom, False
    if "alta tensi" in nom:
        return "#f3e0ff", "cable de alta tensión", True
    if "níquel" in nom:
        return "#cfd8dc", "tira de níquel", False
    if "antena" in nom:
        return "#e0e0e0", "latiguillo", False
    return "#ffffff", nom.strip("()"), False


def dibujar_etiqueta(ax, x, y, c, extremo):
    col, nom, hv = _color(c)
    caja(ax, x, y, ETQ_W, ETQ_H, fc="white", ec="#777777", lw=0.4)
    ax.add_patch(Rectangle((x, y), BANDA, ETQ_H, fc=col, ec="#777777", lw=0.4, zorder=2, hatch="////" if hv else None))
    aqui, va_a = (c["de"], c["a"]) if extremo == 1 else (c["a"], c["de"])
    xt = x + BANDA + 1.4
    w = ETQ_W - BANDA - 2.6
    rotulo(ax, xt, y + 5.4, c["id"], pt=14, negrita=True)
    rotulo(ax, x + ETQ_W - 1.2, y + 2.9, f"extremo {extremo} de 2", pt=6.2, ha="right", color=GRIS)
    red = c["red"].strip()
    sec = c["seccion"].split("(")[0].strip()
    if len(sec) > 12:
        sec = "alta tensión" if "kV" in sec else "0,15 x 8 mm" if "níquel" in sec else "coaxial"
    corta = f"cortar a {c['cortar_mm']} mm" if c["cortar_mm"] else "a medida"
    info = f"{nom} · {sec}" if not hv else "⚠ ALTA TENSIÓN"
    momento = c["se_suelda_de"] if extremo == 1 else c["se_suelda_a"]
    y0 = y + 7.2
    if "+" in corta:  # dos trozos (W42 y W43, a cada lado del conector J2): a la derecha taparia el numero, va en su linea
        y0 = texto(ax, xt, y0, f"**{corta}**", w, pt=7.0, interlineado=1.15)
    else:
        rotulo(ax, x + ETQ_W - 1.2, y + 6.3, corta, pt=7.4, ha="right", negrita=True)
    y1 = texto(ax, xt, y0, info, w, pt=6.8, color=ROJO if hv else NEGRO, negrita=hv, interlineado=1.15)
    y1 = texto(ax, xt, y1 + 0.3, "**AQUÍ:** " + aqui, w, pt=7.0, interlineado=1.1, maxlineas=2)
    y1 = texto(ax, xt, y1 + 0.2, "**VA A:** " + va_a, w, pt=7.0, interlineado=1.1, maxlineas=2)
    rotulo(ax, xt, y + ETQ_H - 1.3, f"red {red}", pt=6.2, color=GRIS)
    rotulo(ax, x + ETQ_W - 1.2, y + ETQ_H - 1.3, f"momento {momento}", pt=6.2, ha="right", color=GRIS)


def hojas():
    cables = leer_cables()
    todas = etiquetas(cables)
    figs = []
    total = (len(todas) + POR_HOJA - 1) // POR_HOJA
    x0 = (210.0 - COLUMNAS * ETQ_W - (COLUMNAS - 1) * HGAP) / 2
    y0 = (297.0 - FILAS * ETQ_H) / 2
    for h in range(total):
        fig, ax = nueva_pagina()
        rotulo(ax, x0, 9.0, f"Etiquetas de cables · hoja {h + 1} de {total} · {len(cables)} cables, 2 etiquetas por cable", pt=10, negrita=True)
        rotulo(ax, x0, 14.0, "Imprimir al 100 %. Corta el cable y pégalo con cinta a su primera etiqueta. Tacha cada etiqueta al soldar ese extremo. Las etiquetas no vuelan.", pt=7.2)
        rotulo(ax, x0, 18.0, "Negro = GND, siempre. «Cortar a» ya incluye 5 mm de sobra. Momento: 1 antes de montar, 2 mesa, 3 con la microSD, 4 como un libro, 5 sin la funda.", pt=7.2, color=GRIS)
        for i, (c, e) in enumerate(todas[h * POR_HOJA:(h + 1) * POR_HOJA]):
            col, fila = i % COLUMNAS, i // COLUMNAS
            dibujar_etiqueta(ax, x0 + col * (ETQ_W + HGAP), y0 + fila * ETQ_H, c, e)
        rotulo(ax, x0, 290.0, "Generado por tools/imprimir_etiquetas.py desde hardware/tabla-de-cables.csv (guía de montaje, apartado 5).", pt=6.5, color=GRIS)
        figs.append(fig)
    return figs


def main():
    ruta = guardar_pdf(SALIDA / "etiquetas-cables.pdf", hojas(), "Etiquetas de los cables del CanSat (Newton_CanSat)", "Etiquetas de cables")
    print("Escrito", ruta)


if __name__ == "__main__":
    main()
