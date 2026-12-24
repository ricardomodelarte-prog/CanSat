"""Genera los dibujos de la guia de montaje (docs/guia-de-montaje.md) en docs/img/.

Uso:  .venv/Scripts/python.exe tools/dibujos.py
      .venv/Scripts/python.exe tools/dibujos.py --cables     (solo hardware/tabla-de-cables.csv y la tabla de la guía)

Los nombres de las piezas (R1, Q1, U4...) y las redes salen de docs/tabla-de-pines.md,
que a su vez sale del esquema. Las placas las dibuja tools/placas.py. El corte y la planta usan las
cotas de la v4 (mecanica/render/informe/solucion.md, apartado 4). Los largos de los cables y cuándo se
suelda cada punta se leen de mecanica/render/informe/solucion-pcb-cables.csv y solucion-pcb-soldador.csv.
"""
import csv
import math
import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, Polygon, Rectangle  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
IMG = RAIZ / "docs" / "img"

plt.rcParams.update({"font.family": "DejaVu Sans", "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white"})

# ----------------------------------------------------------------------------
# Redes: se leen de la tabla de pines (fuente de verdad)
# ----------------------------------------------------------------------------


def leer_redes():
    txt = (RAIZ / "docs/tabla-de-pines.md").read_text(encoding="utf-8")
    seccion = txt.split("## Todas las conexiones del CanSat, red a red")[1].split("## Componentes")[0]
    redes = {}
    for m in re.finditer(r"^\| `([^`]+)` \| (.+) \|$", seccion, re.M):
        redes[m.group(1)] = [p.strip() for p in m.group(2).split(",")]
    valores = {}
    comp = txt.split("## Componentes")[1]
    for m in re.finditer(r"^\| ([A-Z]+\d+) \| (.+) \|$", comp, re.M):
        valores[m.group(1)] = m.group(2)
    return redes, valores


REDES, VALORES = leer_redes()
PIN_RED = {p: r for r, ps in REDES.items() for p in ps}


def color_red(r):
    if r is None:
        return "#999999"
    if r == "GND":
        return "#111111"
    if r == "+3V3":
        return "#e69500"
    if r == "+5V" or r == "5V_ELEV":
        return "#d62728"
    if r in ("+12V_HV", "HV_IN_F", "HV_IN", "HV_MEDIO"):
        return "#c2185b"
    if r.startswith("BAT") or r == "VBAT":
        return "#8c564b"
    if r == "VBIAS":
        return "#2ca02c"
    if r in ("HILO", "HV_OUT", "HV_S1", "HV_S2", "HV_DIV1", "ANILLO"):
        return "#7b2cbf"
    return "#1f77b4"


# ----------------------------------------------------------------------------
# Dibujos varios (las placas las dibuja tools/placas.py a partir de los archivos de KiCad)
# ----------------------------------------------------------------------------
def flecha(ax, p1, p2, txt, off=(0, 0), fs=9, color="#222222", ha="center", va="center", rot=0):
    ax.annotate("", xy=p2, xytext=p1, arrowprops=dict(arrowstyle="<->", color=color, lw=1.2, shrinkA=0, shrinkB=0))
    ax.text((p1[0] + p2[0]) / 2 + off[0], (p1[1] + p2[1]) / 2 + off[1], txt, ha=ha, va=va, fontsize=fs, color=color, rotation=rot,
            bbox=dict(fc="white", ec="none", pad=0.8))


# Cotas de la v4 (mm): solucion.md, apartado 4. Calculadas en el modelo; ninguna está medida.
R_EXT, R_INT = 33.0, 31.8      # cuerpo de 66 mm por fuera y 63,6 mm por dentro (especificación)
D_PLACA = 16.1                 # del eje a la cara interior de cada placa
Y_VARILLA = 28.7               # varillas M3 de acero, en x = 0
BAT_X, BAT_R, BAT_RH = 16.7, 9.2, 10.7   # celda y su cuna
CAJA = (-24.4, 7.0, -13.8, 13.8)         # caja de alta tensión: x0, x1, y0, y1 = generador de 25 x 21 mm + holgura + 3 mm de pared por lado
ALTO_CAJA = 53.2                         # del separador (z = 43) a la tapa de la caja (z = 96,2)


def corte_lateral():
    """Corte lateral por el plano que pasa por el eje. z en mm desde la cara inferior."""
    fig, ax = plt.subplots(figsize=(13, 11.6), dpi=100)
    z_cond, z_placa, z_top = 40.0, 3.0, 115.0
    z_tapa = 111.0                 # cara de abajo de la tapa superior (2 mm); encima, el labio hasta 115
    ax.set_xlim(-100, 112)
    ax.set_ylim(-16, 172)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Rectangle((-R_EXT, 0), 2 * R_EXT, z_top, fc="#f4f4f4", ec="#222222", lw=2.0, zorder=1))
    ax.add_patch(Rectangle((-R_INT, 0), 2 * R_INT, z_top, fc="white", ec="#888888", lw=0.8, zorder=1))
    ax.add_patch(Rectangle((-R_INT, 0), 2 * R_INT, 2, fc="#bbbbbb", ec="#333333", lw=1, hatch="||", zorder=2))
    ax.add_patch(Rectangle((-R_INT, 2), 2 * R_INT, z_cond - 2, fc="#eef6ff", ec="none", zorder=1))
    ax.add_patch(Rectangle((-R_INT, z_cond), 2 * R_INT, z_placa, fc="#9ecae1", ec="#333333", lw=1.2, zorder=3))
    z_hilo = z_cond - 20.0
    z_anillo = z_hilo - 12.0
    ring_r = 22.5
    for sgn in (-1, 1):
        ax.add_patch(Circle((sgn * ring_r, z_anillo), 2.0, fc="#c0c0c0", ec="#222222", lw=1.2, zorder=4))
        ax.plot([sgn * (ring_r + 6)] * 2, [z_anillo - 1.5, z_hilo + 3], color="#e8a33d", lw=3.5, zorder=3)
    ax.plot([-21, 21], [z_hilo, z_hilo], color="#7b2cbf", lw=2.6, zorder=4)
    z0 = z_cond + z_placa
    # caja de alta tensión (de pie sobre la placa separadora)
    ax.add_patch(Rectangle((CAJA[0], z0), CAJA[1] - CAJA[0], ALTO_CAJA, fc="#f3e0ff", ec="#7b2cbf", lw=2, ls="--", zorder=3))
    ax.text((CAJA[0] + CAJA[1]) / 2, z0 + ALTO_CAJA / 2, "caja de\nalta tensión\n(parte del núcleo)\ngenerador de pie\n42 x 25 x 21 mm\n+ 3 mm de pared", ha="center", va="center", fontsize=8.5, color="#5b1c9f", zorder=6)
    # batería
    ax.add_patch(Rectangle((BAT_X - BAT_R, z0 + 0.5), 2 * BAT_R, 65, fc="#fff1a8", ec="#222222", lw=1.5, zorder=3))
    ax.text(BAT_X, z0 + 0.5 + 32.5, "18650\n18 x 65 mm\nde pie", ha="center", va="center", fontsize=9, zorder=6)
    # placa A al fondo (detras del corte) y placa B retirada
    ax.add_patch(Rectangle((-25.4, z0 + 0.1), 50.8, 61, fc="#cfe8d2", ec="#1b3d20", lw=1.2, ls=":", zorder=2))
    ax.text(-13, z0 + 57, "placa A (al fondo)\n50,8 x 61 mm", ha="center", va="center", fontsize=8.5, color="#1b3d20", zorder=6)
    # tapa superior
    ax.add_patch(Rectangle((-R_EXT, z_tapa), 2 * R_EXT, 2, fc="#bbbbbb", ec="#333333", lw=1, zorder=5))
    # zona por encima (R1)
    ax.add_patch(Rectangle((-R_EXT, 115), 2 * R_EXT, 45, fc="none", ec="#c0392b", lw=1.4, ls="--"))
    ax.text(0, 135, "hasta 45 mm más (R1), solo por arriba:\nantena, dos tuercas de ojo M3 (una por\nvarilla de acero) y paracaídas plegado", ha="center", va="center", fontsize=9, color="#a02a1f")
    ax.plot([0, 0], [z_top, 152], color="#555555", lw=1.2)
    ax.plot([8, 8], [z_top, 160], color="#2c7fb8", lw=1.2)
    ax.text(11, 156, "antena\n165 mm", ha="left", va="center", fontsize=8, color="#2c7fb8")
    # --- cotas a la izquierda
    xl = -R_EXT - 6
    flecha(ax, (xl, 0), (xl, z_cond), "", fs=8)
    ax.text(xl - 2, z_cond / 2, "CONDUCTO 40 mm", rotation=90, ha="right", va="center", fontsize=10.5, fontweight="bold", color="#1f5fa0")
    xl2 = -R_EXT - 22
    flecha(ax, (xl2, 0), (xl2, z_top), "", fs=8)
    ax.text(xl2 - 2, z_top / 2, "115 mm en total", rotation=90, ha="right", va="center", fontsize=10.5, fontweight="bold")
    ax.plot([xl2, -R_EXT], [z_top, z_top], color="#888888", lw=0.6, ls=":")
    ax.plot([xl2, -R_EXT], [0, 0], color="#888888", lw=0.6, ls=":")
    ax.plot([xl2 - 4, -R_EXT], [115, 115], color="#c0392b", lw=1.4, ls="--")
    ax.text(xl2 - 6, 115.5, "limite 115 mm (R1)", ha="right", va="bottom", fontsize=9, color="#a02a1f")
    flecha(ax, (-R_EXT, -9), (R_EXT, -9), "66 mm por fuera, 63,6 mm por dentro", fs=9.5, off=(0, -3.5))
    # --- cotas y notas a la derecha
    xr = R_EXT + 8
    flecha(ax, (xr, z_hilo), (xr, z_cond), "", fs=8)
    ax.text(xr + 2, (z_hilo + z_cond) / 2, "20 mm libres sobre el hilo (mínimo)", ha="left", va="center", fontsize=9)
    flecha(ax, (xr, z_anillo), (xr, z_hilo), "", fs=8, color="#5b1c9f")
    ax.text(xr + 2, (z_anillo + z_hilo) / 2, "separación 12 mm (regulable de 8 a 12)", ha="left", va="center", fontsize=9, color="#5b1c9f")
    ax.plot([ring_r + 3, xr + 1], [z_anillo, z_anillo], color="#888888", lw=0.6, ls=":")
    ax.plot([21, xr + 1], [z_hilo, z_hilo], color="#888888", lw=0.6, ls=":")
    ax.text(0, z_hilo + 6, "hilo de nicrom 0,05 mm\n(hexágono de 126 mm)", ha="center", va="center", fontsize=8.5, color="#5b1c9f", zorder=6)
    ax.text(0, (z_anillo + z_hilo) / 2, "anillo de aluminio, 45 mm\n(a masa)", ha="center", va="center", fontsize=8.5, zorder=6)
    ax.text(-30, 33, "varillas de nailon M3", ha="left", va="center", fontsize=8.5, color="#a06a10", zorder=6)
    ax.annotate("", xy=(-ring_r - 6, z_hilo + 3), xytext=(-29, 31.5), arrowprops=dict(arrowstyle="-", color="#a06a10", lw=0.8))
    ax.text(xr + 2, 5, "base del conducto: rejilla (2 mm),\nsoporte del anillo y salidas\nlaterales en laberinto", ha="left", va="center", fontsize=9, color="#333333")
    ax.add_patch(Rectangle((R_EXT - 0.3, 3), 0.6, 8, fc="white", ec="#c0392b", lw=1.5, ls="--", zorder=5))
    ax.text(xr + 2, z_cond + 4.5, "separador: PLA macizo, 3 mm", ha="left", va="center", fontsize=9, color="#1f5fa0")
    xe = R_EXT + 8
    flecha(ax, (xe, z0), (xe, z_tapa), "", fs=8)
    ax.text(xe + 2, z0 + 50, "ELECTRÓNICA\n68 mm, del separador\na la tapa superior\n(z = 43 a 111 mm)", ha="left", va="center", fontsize=10, fontweight="bold", color="#1b3d20")
    ax.text(xe + 2, z0 + 33, "ojo: la batería (65 mm) y sus\ncontactos solo dejan 0,6 mm\nlibres (calculado)", ha="left", va="center", fontsize=8.8, color="#a02a1f")
    ax.text(xe + 2, z0 + 20, "placa B: en la mitad delantera,\nquitada en este corte", ha="left", va="center", fontsize=8.8, color="#1b3d20")
    ax.text(xe + 2, z_top + 3, "tapa superior (2 mm): S1, S2, J1,\nLED, zumbador, GPS y microSD", ha="left", va="center", fontsize=9)
    ax.annotate("", xy=(R_EXT, z_tapa + 1), xytext=(xe + 1, z_top + 3), arrowprops=dict(arrowstyle="-", lw=0.8))
    ax.text(0, 170, "CORTE LATERAL DEL CANSAT (medidas del diseño; no hay nada fabricado)", ha="center", va="top", fontsize=13, fontweight="bold")
    fig.savefig(IMG / "corte-lateral.png", dpi=100, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


def planta():
    """Vista desde arriba de la zona de electrónica (propuesta)."""
    fig, ax = plt.subplots(figsize=(9.2, 9.2), dpi=100)
    ax.set_xlim(-66, 50)
    ax.set_ylim(-54, 56)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Circle((0, 0), R_EXT, fc="#f4f4f4", ec="#222222", lw=2))
    ax.add_patch(Circle((0, 0), R_INT, fc="white", ec="#888888", lw=0.8))
    ax.add_patch(Circle((BAT_X, 0), BAT_RH, fc="#fff8d0", ec="#999999", lw=1, ls="--"))
    ax.add_patch(Circle((BAT_X, 0), BAT_R, fc="#fff1a8", ec="#222222", lw=1.5))
    ax.text(BAT_X, 0, "18650\n18 mm", ha="center", va="center", fontsize=9)
    ax.add_patch(Rectangle((CAJA[0], CAJA[2]), CAJA[1] - CAJA[0], CAJA[3] - CAJA[2], fc="#f3e0ff", ec="#7b2cbf", lw=1.8, ls="--"))
    ax.add_patch(Rectangle((CAJA[0] + 3, CAJA[2] + 3), CAJA[1] - CAJA[0] - 6, CAJA[3] - CAJA[2] - 6, fc="#e2c4f5", ec="#7b2cbf", lw=1))
    ax.text((CAJA[0] + CAJA[1]) / 2, 0, "generador\n25 x 21 mm\n(de pie)", ha="center", va="center", fontsize=8.5, color="#5b1c9f")
    ax.text(-65, 3, "caja de alta tensión:\n31 x 28 mm, paredes de\n3 mm de PLA macizo", ha="left", va="center", fontsize=8.5, color="#5b1c9f")
    ax.annotate("", xy=(CAJA[0], 0), xytext=(-40, 0.5), arrowprops=dict(arrowstyle="-", color="#5b1c9f", lw=0.8))
    for sgn, nm, ref in ((1, "A", "ESP32 y radio Ra-02"), (-1, "B", "elevadores y ADS1115")):
        half = 25.4
        ax.add_patch(Circle((0, sgn * Y_VARILLA), 1.5, fc="#9e9e9e", ec="black", zorder=6))
        ax.text(0, sgn * 24.6, "varilla M3 de acero", ha="center", va="center", fontsize=7.5, color="#444444", zorder=6)
        ax.add_patch(Rectangle((-half, min(sgn * D_PLACA, sgn * (D_PLACA + 1.0))), 2 * half, 1.0, fc="#3a7d44", ec="#1b3d20"))
        ax.annotate("", xy=(-12, sgn * (D_PLACA + 8)), xytext=(-12, sgn * (D_PLACA + 1.5)), arrowprops=dict(arrowstyle="->", color="#1b3d20", lw=1.2))
        ax.text(0, sgn * 35.0, f"placa {nm}: {ref}\n(componentes hacia la pared)", ha="center", va="bottom" if sgn > 0 else "top", fontsize=9, color="#1b3d20")
    # cotas
    flecha(ax, (40, -D_PLACA), (40, D_PLACA), "32,2 mm entre placas", fs=9, off=(2.5, 0), ha="left", rot=90)
    ax.text(0, 53.0, "PLANTA (vista desde arriba, medidas del diseño)", ha="center", va="center", fontsize=13, fontweight="bold")
    ax.text(0, 49.0, "Radio (placa A) y elevador de 12 V (placa B) a lados opuestos, con la batería y la caja entre las dos.", ha="center", va="center", fontsize=8.8)
    ax.text(0, -50.0, "Cuerpo: 66 mm por fuera, 63,6 mm por dentro. Placas de 50,8 mm de ancho en los carriles del núcleo.", ha="center", va="center", fontsize=8.8)
    fig.savefig(IMG / "planta.png", dpi=100, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


def propulsor():
    fig = plt.figure(figsize=(13, 7.2), dpi=100)
    ax1 = fig.add_axes([0.02, 0.05, 0.45, 0.82])
    ax2 = fig.add_axes([0.52, 0.05, 0.46, 0.82])
    # ---- vista desde arriba
    ax = ax1
    ax.set_xlim(-34, 34)
    ax.set_ylim(-34, 34)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Circle((0, 0), 31.8, fc="white", ec="#888888", lw=1.2))
    ax.text(0, 27.5, "pared del cuerpo (63,6 mm por dentro)", ha="center", va="center", fontsize=8, color="#666666", bbox=dict(fc="white", ec="none", pad=1))
    ax.add_patch(Circle((0, 0), 22.5, fc="none", ec="#8a8a8a", lw=9, alpha=0.8))
    ax.add_patch(Circle((0, 0), 22.5, fc="none", ec="#444444", lw=0.8))
    R = 21.0
    ang = [math.radians(30 + 60 * i) for i in range(6)]
    pts = [(R * math.cos(a), R * math.sin(a)) for a in ang]
    ax.add_patch(Polygon(pts, closed=True, fc="none", ec="#7b2cbf", lw=2.4))
    for (x, y) in pts:
        ax.add_patch(Circle((x, y), 1.1, fc="#e8a33d", ec="#7a5010", lw=1))
    ax.annotate("", xy=pts[0], xytext=pts[1], arrowprops=dict(arrowstyle="<->", lw=1.1))
    ax.text((pts[0][0] + pts[1][0]) / 2 + 3.5, (pts[0][1] + pts[1][1]) / 2 + 2.5, "lado 21 mm", fontsize=9, ha="left")
    ax.text(0, 0, "hilo: hexágono de\n126 mm (6 x 21 mm)\nradio 21 mm", ha="center", va="center", fontsize=9.5, color="#5b1c9f")
    ax.plot([0, 22.5 * math.cos(math.radians(-60))], [0, 22.5 * math.sin(math.radians(-60))], color="#222", lw=0.8)
    ax.text(15.5, -23.5, "anillo\n45 mm (tubo de\naluminio de 4 mm)", ha="left", va="center", fontsize=9)
    ax.text(0, -31.5, "VISTA DESDE ARRIBA (los puntos naranjas son las seis clavijas del soporte del hilo)", ha="center", fontsize=8.5, va="top")
    ax.set_title("Hilo y anillo desde arriba", fontsize=12, fontweight="bold")
    # ---- vista de lado
    ax = ax2
    ax.set_xlim(-34, 40)
    ax.set_ylim(-8, 64)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Corte lateral del conducto", fontsize=12, fontweight="bold")
    zp = 40.0
    ax.add_patch(Rectangle((-31.8, 0), 63.6, zp, fc="#eef6ff", ec="#888888", lw=1))
    ax.add_patch(Rectangle((-31.8, zp), 63.6, 3.0, fc="#9ecae1", ec="#333333", lw=1.2))
    ax.add_patch(Rectangle((-31.8, 0), 63.6, 2, fc="#bbbbbb", ec="#333333", hatch="||"))
    zh = zp - 20
    za = zh - 12
    ax.plot([-21, 21], [zh, zh], color="#7b2cbf", lw=3)
    ax.plot([-21, -21], [zh - 1.2, zh + 1.2], color="#7b2cbf", lw=3)
    for s in (-1, 1):
        ax.add_patch(Circle((s * 22.5, za), 2, fc="#c0c0c0", ec="#222", lw=1.3))
    ax.plot([-22.5, 22.5], [za, za], color="#999999", lw=0.8, ls=":")
    xr = 29
    ax.annotate("", xy=(xr, zh), xytext=(xr, zp), arrowprops=dict(arrowstyle="<->", lw=1.1))
    ax.text(xr + 1.5, (zh + zp) / 2, "20 mm libres\nhasta la placa", fontsize=8.5, va="center")
    ax.annotate("", xy=(xr, za), xytext=(xr, zh), arrowprops=dict(arrowstyle="<->", lw=1.1, color="#5b1c9f"))
    ax.text(xr + 1.5, (za + zh) / 2, "separación 12 mm\n(8 a 12 mm)", fontsize=8.5, va="center", color="#5b1c9f")
    for s in (-1, 1):
        ax.plot([s * 27.5] * 2, [za - 3, zh + 4], color="#e8a33d", lw=4)
    ax.text(-27.5, zh + 6, "varilla de nailon\n(se regula con tuercas)", fontsize=8, ha="left", va="bottom", color="#a06a10")
    ax.text(0, zh + 2.2, "hilo (en el plano del hexágono)", fontsize=8.5, ha="center", color="#5b1c9f")
    ax.text(0, za - 3.8, "anillo, a masa", fontsize=8.5, ha="center", va="top")
    ax.text(0, zp + 1.5, "separador, 3 mm", fontsize=8.5, ha="center", va="center", color="#1f5fa0")
    ax.text(0, -4.5, "rejilla de la base; el aire baja del hilo al anillo y sale", fontsize=8.5, ha="center")
    ax.text(0, 59, "Centro del anillo a 8 mm de la cara de abajo. 40 - 8 - separación = hueco sobre el hilo:\ncon 12 mm quedan 20 mm libres. Con 14 solo quedarían 18: no vale.", fontsize=8.5, ha="center", va="center", color="#a02a1f")
    fig.savefig(IMG / "propulsor-detalle.png", dpi=100, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


def patillas():
    fig, axs = plt.subplots(2, 3, figsize=(13.5, 9.4), dpi=100)
    for a in axs.flat:
        a.set_aspect("equal")
        a.axis("off")
        a.set_xlim(0, 10)
        a.set_ylim(-8, 15)
    # IRFU9024N
    ax = axs[0, 0]
    ax.set_title("IRFU9024N (canal P, IPAK)", fontsize=11, fontweight="bold", pad=14)
    ax.text(5, 14.3, "de frente: letras hacia ti, patillas abajo", ha="center", fontsize=8.8)
    ax.add_patch(Rectangle((2, 5), 6, 4.8, fc="#555555", ec="black"))
    ax.add_patch(Rectangle((2.3, 9.8), 5.4, 1.4, fc="#bbbbbb", ec="black"))
    ax.text(5, 7.2, "IRFU9024N", color="white", ha="center", fontsize=9, fontweight="bold")
    ax.text(8.2, 10.5, "chapa,\ndetrás\n= D", ha="left", va="center", fontsize=8.5)
    for x, n, num, d in ((2.4, "G", "1", "puerta"), (5, "D", "2", "drenador"), (7.6, "S", "3", "fuente")):
        ax.plot([x, x], [5, 0], color="#888888", lw=3)
        ax.text(x, -0.4, n, ha="center", va="top", fontsize=12, fontweight="bold")
        ax.text(x, -1.9, f"patilla {num}", ha="center", va="top", fontsize=7.5)
        ax.text(x, -3.2, d, ha="center", va="top", fontsize=7.5)
    ax.text(5, -6.3, "En Q1 y Q2, S es el lado que viene de +12 V", ha="center", va="center", fontsize=8.3, color="#a02a1f")
    # BC547
    ax = axs[0, 1]
    ax.set_title("BC547B (NPN, TO-92)", fontsize=11, fontweight="bold", pad=14)
    ax.text(5, 14.3, "de frente: cara PLANA hacia ti, patillas abajo", ha="center", fontsize=8.8)
    th = [i / 40 * math.pi for i in range(41)]
    pts = [(5 + 3 * math.cos(t), 8 + 3.6 * math.sin(t)) for t in th]
    ax.add_patch(Polygon(pts + [(2, 6), (8, 6)], closed=True, fc="#555555", ec="black"))
    ax.add_patch(Rectangle((2, 5), 6, 3, fc="#555555", ec="black"))
    ax.text(5, 7.4, "BC547B", color="white", ha="center", va="center", fontsize=9, fontweight="bold")
    for x, n, num, d in ((2.4, "C", "1", "colector"), (5, "B", "2", "base"), (7.6, "E", "3", "emisor")):
        ax.plot([x, x], [5, 0], color="#888888", lw=3)
        ax.text(x, -0.4, n, ha="center", va="top", fontsize=12, fontweight="bold")
        ax.text(x, -1.9, f"patilla {num}", ha="center", va="top", fontsize=7.5)
        ax.text(x, -3.2, d, ha="center", va="top", fontsize=7.5)
    ax.text(5, -6.3, "izquierda a derecha: C - B - E", ha="center", va="center", fontsize=8.8)
    # LED
    ax = axs[0, 2]
    ax.set_title("LED (D2 rojo, D3 ámbar, D10 verde)", fontsize=11, fontweight="bold", pad=14)
    ax.text(5, 14.3, "la pata larga es el ánodo (+)", ha="center", fontsize=8.8)
    ax.add_patch(Polygon([(5 + 2.6 * math.cos(t), 9 + 3 * math.sin(t)) for t in th], closed=True, fc="#e86a6a", ec="black"))
    ax.add_patch(Rectangle((2.4, 7), 5.2, 2, fc="#e86a6a", ec="black"))
    ax.plot([7.6, 7.6], [7, 9], color="black", lw=2.6)
    ax.plot([3.6, 3.6], [7, -1.0], color="#888888", lw=3)
    ax.plot([6.4, 6.4], [7, 2.0], color="#888888", lw=3)
    ax.text(3.6, -1.4, "+ ÁNODO\npata larga\n(a la resistencia)", ha="center", va="top", fontsize=8.3)
    ax.text(6.4, 1.6, "- CÁTODO\npata corta\nlado plano\n(a GND)", ha="center", va="top", fontsize=8.3)
    ax.text(5, -6.3, "Si no luce: está al revés", ha="center", va="center", fontsize=8.8)
    # electrolítico
    ax = axs[1, 0]
    ax.set_title("Condensador electrolítico", fontsize=11, fontweight="bold", pad=14)
    ax.text(5, 14.3, "C1, C3, C7, C9, C13, C15, C16, C19", ha="center", fontsize=8.8)
    ax.add_patch(Rectangle((3, 4), 4, 7, fc="#2a4d8f", ec="black"))
    ax.add_patch(Rectangle((3, 4), 1.1, 7, fc="#dddddd", ec="black"))
    for yy in (5.4, 7.5, 9.6):
        ax.text(3.55, yy, "-", ha="center", va="center", fontsize=13, fontweight="bold")
    ax.text(5.6, 7.5, "100 uF\n16 V", ha="center", va="center", color="white", fontsize=8.5)
    ax.plot([3.6, 3.6], [4, -0.5], color="#888888", lw=3)
    ax.plot([6.4, 6.4], [4, 0.5], color="#888888", lw=3)
    ax.text(3.2, -1.0, "- (franja)\npata corta\na GND", ha="center", va="top", fontsize=8.3)
    ax.text(6.9, 0.0, "+ pata larga\nal positivo", ha="left", va="top", fontsize=8.3)
    ax.text(5, -6.3, "Al revés puede reventar", ha="center", va="center", fontsize=8.8, color="#a02a1f")
    # diodos
    ax = axs[1, 1]
    ax.set_title("Diodos y supresores", fontsize=11, fontweight="bold", pad=14)
    ax.text(5, 14.3, "D1, D4, D5-D9 llevan banda; D7 no", ha="center", fontsize=8.8)
    y = 10.0
    ax.plot([0.5, 9.5], [y, y], color="#888888", lw=2.5)
    ax.add_patch(Rectangle((2.6, y - 1.0), 4.8, 2.0, fc="#444444", ec="black", zorder=3))
    ax.add_patch(Rectangle((2.6, y - 1.0), 0.9, 2.0, fc="#eeeeee", ec="black", zorder=4))
    ax.text(3.05, y + 1.6, "BANDA = K", ha="center", va="bottom", fontsize=8.5, color="#a02a1f")
    ax.text(5.4, y, "1N4148", ha="center", va="center", color="white", fontsize=8, zorder=5)
    y = 5.0
    ax.plot([0.5, 9.5], [y, y], color="#888888", lw=2.5)
    ax.add_patch(Rectangle((2.6, y - 1.0), 4.8, 2.0, fc="#7a4a1a", ec="black", zorder=3))
    ax.text(5, y, "P6KE18CA (D7)", ha="center", va="center", color="white", fontsize=8, zorder=5)
    ax.text(5, y - 1.8, "sin banda: da igual el sentido", ha="center", va="top", fontsize=8.3)
    ax.text(5, -1.2, "Banda (cátodo K) hacia:\nD1 +5V   D4 +12V   D5 VBIAS\nD6 ANILLO   D8 +3V3   D9 VDIV", ha="center", va="top", fontsize=8.3)
    # modulos
    ax = axs[1, 2]
    ax.set_title("Módulos", fontsize=11, fontweight="bold", pad=14)
    ax.text(5, 14.3, "mandan los nombres impresos en vuestro módulo", ha="center", fontsize=8.8, color="#a02a1f")
    ax.add_patch(Rectangle((0.3, 9.5), 4.4, 3.2, fc="#2a6fb0", ec="black"))
    ax.text(2.5, 11.1, "U2: 5 V\nU3: 12 V", ha="center", va="center", color="white", fontsize=8.5)
    for i, n in enumerate(("3", "2", "1")):
        ax.add_patch(Circle((1.3 + i * 1.2, 9.0), 0.25, fc="#d4af37", ec="black"))
        ax.text(1.3 + i * 1.2, 8.4, n, ha="center", va="top", fontsize=8)
    ax.text(2.5, 7.1, "con las piezas hacia ti:\nVOUT - GND - VIN", ha="center", va="top", fontsize=7.8)
    ax.add_patch(Rectangle((5.3, 9.5), 4.4, 3.2, fc="#c0392b", ec="black"))
    ax.text(7.5, 11.1, "U1\nB+ B- P+ P-", ha="center", va="center", color="white", fontsize=7.3)
    ax.text(7.5, 8.8, "4 pads: B = batería,\nP = salida protegida", ha="center", va="top", fontsize=7.8)
    ax.add_patch(Rectangle((0.3, -4.5), 9.4, 8.2, fc="#2f8f4a", ec="black"))
    ax.text(5, -0.4, "U5: Ra-02 suelta\n16 contactos\npor los bordes.\nConector de antena\nhacia C8", ha="center", va="center", color="white", fontsize=8.3)
    fig.tight_layout()
    fig.savefig(IMG / "patillas.png", dpi=100, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


def resistencias():
    colores = {"negro": "#111111", "marron": "#7b4a1c", "rojo": "#d62728", "naranja": "#ff8c1a", "amarillo": "#f2d023", "verde": "#2a9d3f", "azul": "#2a5db0", "violeta": "#8a3fb0", "gris": "#888888", "blanco": "#f5f5f5", "oro": "#c9a227"}
    filas = [
        ("R28", "330 ohm", ["naranja", "naranja", "marron", "oro"], "33 x 10"),
        ("R3, R18, R19, R25, R26", "1 kohm", ["marron", "negro", "rojo", "oro"], "10 x 100"),
        ("R7, R8, R11, R14, R21, R29", "4,7 kohm", ["amarillo", "violeta", "rojo", "oro"], "47 x 100"),
        ("R4, R9, R10, R13, R22", "10 kohm", ["marron", "negro", "naranja", "oro"], "10 x 1000"),
        ("R17", "22 kohm", ["rojo", "rojo", "naranja", "oro"], "22 x 1000"),
        ("R12, R15", "47 kohm", ["amarillo", "violeta", "naranja", "oro"], "47 x 1000"),
        ("R1, R2, R5, R6, R16", "100 kohm", ["marron", "negro", "amarillo", "oro"], "10 x 10000"),
        ("R33, R34, R35 (VR37)", "330 kohm", ["naranja", "naranja", "amarillo", "oro"], "33 x 10000"),
        ("R20, R23, R24 (0,1 %)", "1 kohm", ["marron", "negro", "negro", "marron", "violeta"], "100 x 10; violeta = 0,1 %"),
        ("R32 (0,1 %)", "100 kohm", ["marron", "negro", "negro", "naranja", "violeta"], "100 x 1000; violeta = 0,1 %"),
    ]
    fig, ax = plt.subplots(figsize=(12.5, 6.6), dpi=100)
    ax.set_xlim(0, 12.5)
    ax.set_ylim(-0.7, len(filas) + 1.2)
    ax.invert_yaxis()
    ax.axis("off")
    ax.text(0.1, -0.3, "Referencias", fontsize=10, fontweight="bold")
    ax.text(4.0, -0.3, "Valor", fontsize=10, fontweight="bold")
    ax.text(5.6, -0.3, "Bandas (de izquierda a derecha)", fontsize=10, fontweight="bold")
    ax.text(10.0, -0.3, "Cuenta", fontsize=10, fontweight="bold")
    for i, (refs, val, bandas, cuenta) in enumerate(filas):
        y = i + 0.55
        ax.text(0.1, y, refs, fontsize=9, va="center")
        ax.text(4.0, y, val, fontsize=9.5, va="center", fontweight="bold")
        ax.add_patch(FancyBboxPatch((5.5, y - 0.22), 4.3, 0.44, boxstyle="round,pad=0,rounding_size=0.2", fc="#e3c79b", ec="#6b5320", zorder=1))
        n = len(bandas)
        xs = [5.9 + k * 0.5 for k in range(n - 1)] + [9.3]
        for k, (b, xx) in enumerate(zip(bandas, xs)):
            ax.add_patch(Rectangle((xx - 0.11, y - 0.22), 0.22, 0.44, fc=colores[b], ec="#333333", lw=0.5, zorder=2))
        ax.text(10.0, y, cuenta, fontsize=8, va="center")
    ax.text(0.1, len(filas) + 0.5, "R30 y R31 (1 Gohm, 10 kV) llevan el valor impreso: no se miden con el polímetro (marca OL). Banda de oro = 5 % de tolerancia.", fontsize=8.2)
    ax.text(0.1, len(filas) + 0.95, "Con 4 bandas: las dos primeras son cifras, la tercera es el multiplicador y la cuarta la tolerancia. Con 5 bandas: tres cifras, multiplicador y tolerancia.", fontsize=8.2)
    ax.set_title("Resistencias del CanSat por colores", fontsize=12, fontweight="bold", loc="left")
    fig.savefig(IMG / "resistencias-colores.png", dpi=100, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


def soldadura():
    fig, axs = plt.subplots(1, 4, figsize=(13, 3.9), dpi=100)
    titulos = ["BUENA", "FRIA (mate, bola)", "DEMASIADO ESTAÑO", "PUENTE"]
    notas = ["brillante, forma de volcán\ncubre la isla y moja la pata", "gris y rugosa; el estaño no ha\nmojado: recalentar y añadir poco", "bola que tapa la pata;\nquitad con malla", "une dos islas: quitad con malla\ny comprobad con el polímetro"]
    for k, a in enumerate(axs):
        a.set_xlim(0, 10)
        a.set_ylim(-1, 9)
        a.set_aspect("equal")
        a.axis("off")
        a.set_title(titulos[k], fontsize=10.5, fontweight="bold", color="#1b6e2e" if k == 0 else "#a02a1f")
        a.add_patch(Rectangle((0, 3), 10, 1.0, fc="#2f7d3a", ec="black"))
        a.add_patch(Rectangle((1.6, 3.7), 2.8, 0.3, fc="#c97c3a"))
        a.add_patch(Rectangle((5.6, 3.7), 2.8, 0.3, fc="#c97c3a"))
        a.plot([3, 3], [3, 8.5], color="#888", lw=3)
        a.plot([7, 7], [3, 8.5], color="#888", lw=3)
        if k == 0:
            for x in (3, 7):
                a.add_patch(Polygon([(x - 1.3, 4.0), (x + 1.3, 4.0), (x + 0.15, 5.6), (x - 0.15, 5.6)], fc="#d9d9e0", ec="#555"))
        elif k == 1:
            for x in (3, 7):
                a.add_patch(Ellipse((x, 4.45), 1.6, 0.9, fc="#8c8c8c", ec="#555"))
        elif k == 2:
            for x in (3, 7):
                a.add_patch(Ellipse((x, 4.8), 2.4, 1.8, fc="#d9d9e0", ec="#555"))
        else:
            a.add_patch(Polygon([(1.7, 4.0), (8.3, 4.0), (8.3, 4.6), (7.0, 5.0), (3.0, 5.0), (1.7, 4.6)], fc="#d9d9e0", ec="#555"))
        a.text(5, 2.4, notas[k], ha="center", va="top", fontsize=8.2)
    fig.savefig(IMG / "soldaduras.png", dpi=100, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


# ----------------------------------------------------------------------------
# Antenas
# ----------------------------------------------------------------------------
C_LUZ = 299_792_458.0
F_MHZ = 433.5
LAMBDA = C_LUZ / (F_MHZ * 1e6) * 1000  # mm
# Tabla 1 de NBS Technical Note 688 (Viezbicke, 1976), Yagi de 0,4 lambda (3 elementos):
# reflector 0,482 L; 1.er director 0,424 L; reflector a 0,2 L del dipolo; director a 0,2 L; ganancia 7,1 dB sobre un dipolo
YAGI = dict(reflector=0.482, director=0.424, dipolo=0.473, sep_ref=0.20, sep_dir=0.20)


def medidas_yagi():
    return {k: v * LAMBDA for k, v in YAGI.items()}


def yagi():
    m = medidas_yagi()
    fig, ax = plt.subplots(figsize=(13, 9.0), dpi=100)
    ax.set_xlim(-70, 470)
    ax.set_ylim(-290, 330)
    ax.set_aspect("equal")
    ax.axis("off")
    x_ref, x_dip, x_dir = 0.0, m["sep_ref"], m["sep_ref"] + m["sep_dir"]
    ax.add_patch(Rectangle((-15, -5), x_dir + 30, 10, fc="#d9d9d9", ec="#333333", zorder=1))
    for x, L, nom, col in ((x_ref, m["reflector"], "REFLECTOR", "#444444"), (x_dip, m["dipolo"], "DIPOLO (activo)", "#c2185b"), (x_dir, m["director"], "DIRECTOR", "#444444")):
        ax.plot([x, x], [-L / 2, L / 2], color=col, lw=6, solid_capstyle="butt", zorder=2)
        ax.text(x, L / 2 + 10, f"{nom}\n{L:.0f} mm (est.)", ha="center", va="bottom", fontsize=10, fontweight="bold", color=col)
        flecha(ax, (x + 16, -L / 2), (x + 16, L / 2), "", fs=8)
    ax.plot([x_dip, x_dip], [-5, 5], color="white", lw=7, zorder=3)
    ax.text((x_ref + x_dip) / 2 + 6, 60, "punto de\nalimentación:\ncentro del\ndipolo", fontsize=8.5, ha="center", va="center", color="#c2185b")
    y_cot = -m["reflector"] / 2 - 30
    flecha(ax, (x_ref, y_cot), (x_dip, y_cot), f"{m['sep_ref']:.0f} mm (0,2 L)", off=(0, -16), fs=9)
    flecha(ax, (x_dip, y_cot), (x_dir, y_cot), f"{m['sep_dir']:.0f} mm (0,2 L)", off=(0, -16), fs=9)
    ax.text(x_dir / 2, y_cot - 50, "brazo (boom) de unos 400 mm; sobra a los extremos", ha="center", va="center", fontsize=8.8)
    ax.annotate("", xy=(x_dir + 130, 0), xytext=(x_dir + 50, 0), arrowprops=dict(arrowstyle="-|>", lw=2.5, color="#1f77b4"))
    ax.text(x_dir + 138, 0, "hacia el\nCanSat", ha="left", va="center", fontsize=10, color="#1f77b4", fontweight="bold")
    ax.text(200, 310, f"YAGI DE 3 ELEMENTOS PARA {F_MHZ} MHz (est.)", ha="center", va="center", fontsize=13.5, fontweight="bold")
    ax.text(200, 285, f"L = 299.792.458 / 433,5 MHz = {LAMBDA:.1f} mm. Elementos de aluminio de 4 a 6 mm.", ha="center", va="center", fontsize=9.5)
    ax.text(200, 262, "Medidas = fracción de L de la Tabla 1 de NBS Technical Note 688 (Viezbicke, 1976), Yagi de 0,4 L:\nreflector 0,482 L, director 0,424 L, separaciones 0,2 L. El dipolo (0,473 L) no sale de esa tabla.", ha="center", va="center", fontsize=8.8)
    ax.text(300, -110, "Cable coaxial de 50 Ω (RG-316 o RG-174)\ncon SMA macho en el otro extremo.\nAdaptación del dipolo a 50 Ω: PENDIENTE.", ha="left", va="center", fontsize=9.5, color="#a02a1f")
    fig.savefig(IMG / "yagi.png", dpi=100, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


def cableado_tierra():
    from_pins = [("GPIO18", "SCK", "LORA_SCK", 3), ("GPIO19", "MISO", "LORA_MISO", 4), ("GPIO23", "MOSI", "LORA_MOSI", 5), ("GPIO5", "NSS", "LORA_NSS", 6), ("GPIO4", "RST", "LORA_RST", 7), ("GPIO34", "DIO0", "LORA_DIO0", 8), ("3V3", "3V3", "+3V3", 1), ("GND", "GND", "GND", 2)]
    fig, ax = plt.subplots(figsize=(11, 6.8), dpi=100)
    ax.set_xlim(0, 22.3)
    ax.set_ylim(-0.8, 14)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Rectangle((1, 1.0), 5, 11.0, fc="#dbe9f6", ec="black", lw=1.5))
    ax.text(3.5, 11.2, "U1 ESP32 DevKit\n(tierra)", ha="center", va="center", fontsize=10.5, fontweight="bold")
    ax.add_patch(Rectangle((15, 1.0), 5, 11.0, fc="#fff0c8", ec="black", lw=1.5))
    ax.text(17.5, 11.2, "U2 Ra-02\ncon adaptador", ha="center", va="center", fontsize=10.5, fontweight="bold")
    cols = {"GND": "#111111", "+3V3": "#e69500"}
    for i, (g, rn, red, pin_ra) in enumerate(from_pins):
        y = 9.5 - i * 1.0
        c = cols.get(red, "#1f77b4")
        ax.plot([6, 15], [y, y], color=c, lw=2.4)
        ax.add_patch(Circle((6, y), 0.17, fc=c))
        ax.add_patch(Circle((15, y), 0.17, fc=c))
        ax.text(5.8, y, g, ha="right", va="center", fontsize=9.5)
        ax.text(15.3, y, f"{pin_ra}  {rn}", ha="left", va="center", fontsize=9.5)
        ax.text(10.5, y + 0.22, red.replace("LORA_", ""), ha="center", va="bottom", fontsize=7.5, color=c)
    ax.plot([20, 20.5], [1.7, 1.7], color="#7b2cbf", lw=2.4)
    ax.add_patch(Circle((15, 1.7), 0.17, fc="#7b2cbf"))
    ax.text(15.3, 1.7, "9  ANT", ha="left", va="center", fontsize=9.5)
    ax.add_patch(Rectangle((20.5, 1.2), 1.5, 1.0, fc="#dddddd", ec="black"))
    ax.text(21.25, 1.7, "J1\nSMA", ha="center", va="center", fontsize=7.5)
    ax.text(11, 12.9, "ESTACIÓN DE TIERRA: solo seis señales, la alimentación y la antena", ha="center", fontsize=12, fontweight="bold")
    ax.text(11, 0.1, "C1 (47 uF 16 V, + a 3V3) y C2 (100 nF) entre 3V3 y GND, pegados al Ra-02. El ESP32 se alimenta por USB.\nVerificad los nombres impresos en vuestra placa. Sin antena, NO encender.", ha="center", va="center", fontsize=8.5)
    fig.savefig(IMG / "tierra-cableado.png", dpi=100, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


def antena_cansat():
    lam = LAMBDA
    cuarto = lam / 4
    fig, ax = plt.subplots(figsize=(11, 3.6), dpi=100)
    ax.set_xlim(-10, 215)
    ax.set_ylim(-30, 40)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Rectangle((-10, -6), 22, 12, fc="#fff0c8", ec="black"))
    ax.text(1, 0, "alma del\nlatiguillo", ha="center", va="center", fontsize=8.5)
    ax.plot([12, 12 + 165], [0, 0], color="#c2185b", lw=3)
    flecha(ax, (12, 12), (177, 12), "165 mm de hilo flexible (AE1)", fs=9.5, off=(0, 6))
    ax.plot([177, 177], [-6, 6], color="#c2185b", lw=1)
    ax.plot([12 + cuarto, 12 + cuarto], [-9, 9], color="#555555", lw=1, ls="--")
    ax.text(12 + cuarto + 2, -12, f"cuarto de onda teorico = L/4 = {cuarto:.1f} mm", fontsize=8.5, ha="center", va="top", color="#555555")
    ax.text(100, 30, f"Antena del CanSat a {F_MHZ} MHz", ha="center", va="center", fontsize=11.5, fontweight="bold")
    ax.text(100, -24, "Irá en vertical, colgada de una cuerda del paracaídas. El hilo se suelda al alma del latiguillo de la Ra-02. Los 165 mm se miden desde donde acaba la malla.", ha="center", va="top", fontsize=8.5)
    fig.savefig(IMG / "antena-cansat.png", dpi=100, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


# ----------------------------------------------------------------------------
# Tabla de cables
# ----------------------------------------------------------------------------
S30 = "30 AWG (0,05 mm2)"  # de silicona, 0,8 mm por fuera: con uno mas grueso no pasan todos
S28 = "28 AWG (0,08 mm2), del propio J2"  # el cable ya engastado del conector del generador (Molex 2181130202)
S22 = "22 AWG (0,33 mm2)"  # camino de la batería, hasta 1,85 A (F1); 1,7 mm por fuera
HVC = "cable de al menos 15 kV + funda (ver lista de materiales)"
# (id, de, a, red, color, seccion, nota). 'de' y 'a' son "REF.pin (lugar)". Se comprueba que las patillas citadas esten en la red.
CABLES = [
    # batería, protección, fusible e interruptor general
    ("W01", "BT1.1 (contacto + de la tapita)", "U1.1 (protección B+)", "BAT+", "rojo", S22, "Del contacto de la tapita a la placa de protección; la celda NO se suelda."),
    ("W02", "BT1.2 (contacto - de la celda)", "U1.2 (protección B-)", "BAT-", "(tira de níquel)", "tira de níquel de 0,15 x 8 mm",
     "No es un cable: es la cola de la propia tira de níquel, que se suelda a U1."),
    ("W03", "U1.3 (protección P+)", "F1.1 (placa B)", "BAT_PROT", "rojo", S22, "F1 es el fusible rearmable de 1,85 A."),
    ("W04", "U1.4 (protección P-)", "C1.2 (placa B, GND)", "GND", "negro", S22, "Aquí nace el GND de todo el CanSat."),
    ("W05", "F1.2 (placa B)", "S1.1 (interruptor general)", "BAT_FUS", "rojo", S22, "S1 va en la tapa superior."),
    ("W06", "S1.2 (interruptor general)", "C1.1 (placa B)", "VBAT", "rojo", S22, ""),
    ("W07", "C1.1 (placa B, VBAT)", "J1.1 (tapón de armado)", "VBAT", "rojo", S22, "J1 va en la tapa superior."),
    ("W08", "J1.2 (tapón de armado)", "F2.1 (placa B)", "BAT_HV", "rojo", S30, "Rama del propulsor: sin tapón no hay corriente."),
    # alimentación entre placas
    ("W09", "C3.1 (placa B, +5V)", "U4.15 (placa A, VIN)", "+5V", "naranja", S30, ""),
    ("W10", "C3.2 (placa B, GND)", "U4.14 (placa A, GND)", "GND", "negro", S30, ""),
    ("W11", "U4.30 (placa A, 3V3)", "C12.1 (placa B)", "+3V3", "marrón", S30, "Alimenta ADS1115 y la referencia de 1,65 V."),
    ("W12", "U4.20 (placa A, GPIO21)", "U7.4 (placa B, SDA)", "SDA", "amarillo", S30, "I2C: no mas largo de lo necesario."),
    ("W13", "U4.17 (placa A, GPIO22)", "U7.3 (placa B, SCL)", "SCL", "verde", S30, ""),
    ("W14", "U4.8 (placa A, GPIO25)", "R11.1 (placa B)", "HV_ARMAR", "azul", S30, "Primera orden al transistor Q3/Q1."),
    ("W15", "U4.9 (placa A, GPIO26)", "R14.1 (placa B)", "HV_DISPARO", "blanco", S30, "Segunda orden al transistor Q4/Q2."),
    ("W16", "R1.2 (placa B)", "U4.2 (placa A, GPIO36)", "BAT_MED", "azul", S30, "Batería dividida entre 2. C5 está en la placa A."),
    ("W17", "R5.2 (placa B)", "U4.3 (placa A, GPIO39)", "TAPON_MED", "azul", S30, "Detecta el tapón puesto. C6 está en la placa A."),
    # LED y avisos
    ("W18", "R3.2 (placa B)", "D2.2 (LED rojo ARMADO, ánodo)", "LED_ARM", "rojo", S30, "LED visible desde fuera."),
    ("W19", "D2.1 (LED rojo, cátodo)", "C1.2 (placa B, GND)", "GND", "negro", S30, ""),
    ("W20", "R21.2 (placa B)", "D3.2 (LED ambar GENERADOR, ánodo)", "LED_HV", "naranja", S30, ""),
    ("W21", "D3.1 (LED ambar, cátodo)", "C2.2 (placa B, GND)", "GND", "negro", S30, ""),
    ("W22", "R28.2 (placa A)", "D10.2 (LED verde estado, ánodo)", "LED_A", "verde", S30, ""),
    ("W23", "D10.1 (LED verde, cátodo)", "U4.14 (placa A, GND)", "GND", "negro", S30, ""),
    ("W24", "C13.1 (placa A, +5V)", "BZ1.1 (zumbador +)", "+5V", "naranja", S30, "Zumbador ACTIVO de 5 V."),
    ("W25", "Q5.1 (placa A, colector)", "BZ1.2 (zumbador -)", "BZ_C", "blanco", S30, ""),
    ("W26", "U4.10 (placa A, GPIO27)", "S2.1 (interruptor de radio)", "RADIO_ACTIVA", "azul", S30, "S2 va en la tapa superior."),
    ("W27", "S2.2 (interruptor de radio)", "U4.14 (placa A, GND)", "GND", "negro", S30, ""),
    # GPS, sensor de presion y microSD
    ("W28", "C13.1 (placa A, +5V)", "U9.1 (GPS VCC)", "+5V", "naranja", S30, "El BN-220 trae su propio cable: se corta a este largo."),
    ("W29", "C13.2 (placa A, GND)", "U9.2 (GPS GND)", "GND", "negro", S30, ""),
    ("W30", "U4.25 (placa A, GPIO16)", "U9.3 (GPS TX)", "GPS_TX", "verde", S30, "TX del GPS al RX del ESP32."),
    ("W31", "U4.24 (placa A, GPIO17)", "U9.4 (GPS RX)", "GPS_RX", "azul", S30, ""),
    ("W32", "C11.1 (placa A, +3V3)", "U6.1 (BME280 VCC)", "+3V3", "marrón", S30, "El puente M01 lleva los 3,3 V a CSB."),
    ("W33", "C11.2 (placa A, GND)", "U6.2 (BME280 GND)", "GND", "negro", S30, "El puente M02 lleva GND a SDO (dirección 0x76)."),
    ("W34", "R8.2 (placa A, SCL)", "U6.3 (BME280 SCL)", "SCL", "verde", S30, ""),
    ("W35", "R7.2 (placa A, SDA)", "U6.4 (BME280 SDA)", "SDA", "amarillo", S30, ""),
    ("W36", "C9.1 (placa A, +3V3)", "U8.1 (microSD 3V)", "+3V3", "marrón", S30, ""),
    ("W37", "C9.2 (placa A, GND)", "U8.2 (microSD GND)", "GND", "negro", S30, ""),
    ("W38", "U4.11 (placa A, GPIO14)", "U8.3 (microSD SCK)", "SD_SCK", "verde", S30, ""),
    ("W39", "U4.5 (placa A, GPIO35)", "U8.4 (microSD MISO)", "SD_MISO", "amarillo", S30, "R9 (10 k a 3V3) está en la placa A."),
    ("W40", "U4.13 (placa A, GPIO13)", "U8.5 (microSD MOSI)", "SD_MOSI", "azul", S30, ""),
    ("W41", "U4.28 (placa A, GPIO15)", "U8.6 (microSD CS)", "SD_CS", "blanco", S30, ""),
    # alta tensión y medida
    ("W42", "FB2.2 (placa B)", "U10.1 (generador, +12V)", "HV_IN_F", "violeta", S28, "El hilo es negro: se marca con termorretráctil violeta. Lleva en medio el conector J2: la mitad con la hembra se suelda a la placa y la mitad con el macho, al generador. Se ENCHUFA lo último, con el mentor (paso 4.14)."),
    ("W43", "C18.2 (placa B, GND)", "U10.2 (generador, GND)", "GND", "negro", S28, "Va con W42 en el mismo conector J2, con las mismas dos mitades."),
    ("W44", "R35.2 (caja de alta tensión)", "X1.1 (hilo)", "HILO", "(cable de alta tensión)", HVC, "A medida. Baja recto por el separador y se ENCHUFA al hilo con un pin torneado. Doble aislamiento."),
    ("W45", "R31.2 (caja de alta tensión)", "R32.1 (placa B)", "VDIV", "gris", S30, "Aquí la tensión ya es de ~1,65 V (divisor de 20.001). La única R de alta tensión del tramo es R31."),
    ("W46", "X1.2 (anillo)", "R20.1 (placa B)", "ANILLO", "marrón", S30, "Son dos trozos: uno sube del anillo por su canal y el otro sale de la placa B. Se empalman junto a la varilla de -y. El largo es el del trozo de la placa."),
    # antena y salida del generador (W47, W50 y W51 están en EXTRA_CABLES)
    ("W48", "AE1.1 (antena, hilo flexible)", "U5.9 (placa A, conector IPEX de la Ra-02)", "ANT", "(latiguillo de la antena)", "coaxial de 1,13 mm (Taoglas CAB.011)",
     "Se corta a unos 50 mm. El hilo de 165 mm se suelda al alma, donde acaba la malla (apartado 8.1). NUNCA encender la radio sin ella."),
    ("W49", "U10.3 (generador, salida −HV)", "R33.1 (caja de alta tensión)", "HV_OUT", "(cable de alta tensión)", HVC,
     "A medida. Dentro de la caja de alta tensión: es el propio cable de salida del generador, recortado."),
]
EXTRA_CABLES = [
    # un extremo no es una patilla del esquema, y los dos puentes del BME280
    ("W47", "malla de cobre de U10 (apantallado)", "C18.2 (placa B, GND)", "GND", "negro", S30, "El apantallado se une a GND en UN SOLO punto, sin tocar el cable de -HV."),
    ("W50", "varilla de acero del lado de la placa B (MASA-y)", "C2.2 (placa B, GND)", "GND", "negro", S30, "Terminal de anillo M3 soldado. Va en la tuerca de en medio, SIN fijador de roscas."),
    ("W51", "varilla de acero del lado de la placa A (MASA+y)", "C7.2 (placa A, GND)", "GND", "negro", S30, "Terminal de anillo M3 soldado. Va en la tuerca de en medio, SIN fijador de roscas."),
    ("M01", "U6.5 (BME280 CSB)", "U6.1 (BME280 VCC)", "+3V3", "marrón", S30, "Puente en el propio módulo."),
    ("M02", "U6.6 (BME280 SDO)", "U6.2 (BME280 GND)", "GND", "negro", S30, "Puente en el propio módulo: dirección 0x76."),
]
A_MEDIDA = ("W02", "W44", "W49")      # no están en la lista de cables: níquel y alta tensión
MITADES = {"W42": "W42-gen", "W43": "W43-gen"}      # la mitad del generador, en los datos del modelo
PUNTAS = 5                            # mm de más para las dos puntas peladas (solucion.md, apartado 8)
CORTAR = {"W48": 50, "W42": "22 + 45", "W43": "22 + 45"}      # J2: la mitad de la placa y la del generador (v4-pcb/conector.py, CORTE)
INF = RAIZ / "mecanica" / "render" / "informe"
CUANDO = {"antes de montar": "1", "mesa": "2", "mesa con microSD": "3", "placas abiertas como un libro": "4", "todo montado, sin funda": "5"}


def largos():
    """{cable: mm} del modelo 3D de la versión con PCB."""
    with open(INF / "solucion-pcb-cables.csv", encoding="utf-8-sig", newline="") as f:
        L = {d["cable"]: float(d["largo_mm"].replace(",", ".")) for d in csv.DictReader(f, delimiter=";")}
    for a, b in MITADES.items():          # la tabla da el cable entero; la guía dice cuánto mide cada mitad
        placa, gen = (int(x) for x in CORTAR[a].split(" + "))
        assert L[a] + 3 <= placa and L[b] + 3 <= gen, f"{a}: una de sus mitades se queda corta"
        L[a] += L.pop(b)
    return L


def momentos():
    """{(cable, extremo): número de momento}: cuándo se suelda cada punta."""
    with open(INF / "solucion-pcb-soldador.csv", encoding="utf-8-sig", newline="") as f:
        return {({v: k for k, v in MITADES.items()}.get(d["cable"], d["cable"]), d["extremo"]): CUANDO[d["cuando"]] for d in csv.DictReader(f, delimiter=";")}


def comprobar_cables():
    """Cada extremo del cable con patilla tiene que estar en la red indicada (tabla de pines)."""
    vistos = set()
    for fila in CABLES + EXTRA_CABLES:
        i, de, a, red = fila[0], fila[1], fila[2], fila[3]
        assert i not in vistos
        vistos.add(i)
        nombre = {"BAT+": "BAT+", "BAT-": "BAT-"}.get(red, red)
        for extremo in (de, a):
            m = re.match(r"([A-Z]+\d+\.\d+)", extremo)
            if not m:
                continue
            pin = m.group(1)
            assert nombre in REDES, f"{i}: red {nombre} no existe"
            ok = pin in REDES[nombre]
            # los extremos de modulos sin red propia (BME CSB, etc.) no se usan aquí
            assert ok, f"{i}: {pin} no esta en la red {nombre}: {REDES[nombre]}"


CABECERA = ["id", "de", "a", "red", "color", "seccion", "longitud_mm_est", "nota", "cortar_mm", "se_suelda_de", "se_suelda_a"]
NO_PATILLA = {("W47", 0): "U10.4", ("W50", 0): "MASA-y", ("W51", 0): "MASA+y"}


def todos_los_cables():
    """Filas de hardware/tabla-de-cables.csv, por orden (W01, W02..., M01, M02). El largo es el del modelo 3D."""
    L, C = largos(), momentos()
    filas = []
    for i, de, a, red, col, sec, nota in sorted(CABLES + EXTRA_CABLES, key=lambda f: (f[0][0] == "M", int(f[0][1:]))):
        assert (i in L) != (i in A_MEDIDA), f"{i}: el largo no está en solucion-pcb-cables.csv"
        c = []
        for k, e in enumerate((de, a)):
            x = NO_PATILLA.get((i, k), e.split(" ")[0])
            c.append(C.get((i, x), "5" if (i, x) == ("W01", "BT1.1") else "1"))      # las que no salen se sueldan antes de montar
        filas.append([i, de, a, red, col, sec, f"{L[i]:.1f}" if i in L else "", nota, CORTAR.get(i, math.ceil(L[i]) + PUNTAS) if i in L else "", *c])
    sobran = set(L) - {f[0] for f in filas}
    assert not sobran, f"cables del modelo que no están en la tabla: {sobran}"
    return filas


def escribir_csv():
    ruta = RAIZ / "hardware" / "tabla-de-cables.csv"
    with open(ruta, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(CABECERA)
        for fila in todos_los_cables():
            w.writerow(fila)
    return ruta


def md_cables():
    filas = ["| N.º | De | A | Red | Color | Sección | Largo (mm) | Cortar a (mm) | Se suelda | Nota |", "|---|---|---|---|---|---|---:|---:|---|---|"]
    for i, de, a, red, col, sec, lon, nota, cor, c1, c2 in todos_los_cables():
        sec = sec.split(" (")[0]
        filas.append(f"| {i} | {de} | {a} | `{red}` | {col} | {sec} | {lon.replace('.', ',') or 'a medida'} | {cor or '—'} | {c1} · {c2} | {nota} |")
    return "\n".join(filas)


def tabla_en_la_guia(escribir=False):
    """La tabla del apartado 5 de la guía, entre <!-- cables --> y <!-- fin cables -->. Devuelve si estaba al día."""
    ruta = RAIZ / "docs" / "guia-de-montaje.md"
    t = ruta.read_text(encoding="utf-8")
    a, b = "<!-- cables -->", "<!-- fin cables -->"
    assert a in t and b in t, "faltan las marcas de la tabla de cables en la guía"
    n = t.split(a)[0] + a + "\n" + md_cables() + "\n" + b + t.split(b)[1]
    if escribir and n != t:
        ruta.write_text(n, encoding="utf-8", newline="\n")
    return n == t


def vistas_3d():
    """Copias pequeñas de las imágenes del modelo 3D con PCB, para la guía y las hojas de imprimir."""
    from PIL import Image
    for origen, destino in (("11-despiece", "despiece"), ("05-corte-por-las-varillas", "corte-varillas"), ("02-interior-transparente", "interior")):
        im = Image.open(RAIZ / f"mecanica/render/imagenes-v4-pcb/{origen}.png").convert("RGB")
        im.thumbnail((1700, 1700), Image.LANCZOS)
        im.save(IMG / f"{destino}.jpg", quality=86)


def main():
    IMG.mkdir(parents=True, exist_ok=True)
    comprobar_cables()
    escribir_csv()
    if "--cables" not in sys.argv:
        corte_lateral()
        planta()
        propulsor()
        patillas()
        resistencias()
        soldadura()
        yagi()
        antena_cansat()
        cableado_tierra()
        vistas_3d()
    tabla_en_la_guia(escribir=True)
    print("Tabla de cables:", len(todos_los_cables()), "filas. Dibujos en", IMG)


if __name__ == "__main__":
    main()
