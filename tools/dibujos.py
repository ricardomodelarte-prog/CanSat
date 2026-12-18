"""Genera los dibujos de la guia de montaje (docs/guia-de-montaje.md) en docs/img/.

Uso:  .venv/Scripts/python.exe tools/dibujos.py
      .venv/Scripts/python.exe tools/dibujos.py --md CARPETA   (además escribe los trozos de tabla en Markdown)

Los nombres de las piezas (R1, Q1, U4...) y las redes salen de docs/tabla-de-pines.md,
que a su vez sale del esquema. Las posiciones en las placas perforadas son una
PROPUESTA calculada aquí (ver COLOCACIÓN): hay que comprobarla con las piezas reales.
Los tamanos de los modulos que no vienen en la especificación ni en la lista de
materiales son estimados (est.) y se marcan asi en los dibujos.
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
PASO = 2.54  # mm entre agujeros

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


ABREV = {"+3V3": "3V3", "+5V": "5V", "+12V_HV": "12V", "5V_ELEV": "5Ve", "BAT_PROT": "BPRO", "BAT_FUS": "BFUS", "BAT_HV": "BHV", "BAT_HV_F": "BHVf", "BAT_HV_L": "BHVl",
         "BAT_MED": "BMED", "TAPON_MED": "TMED", "HV_ARMAR": "ARM", "HV_DISPARO": "DISP", "HV_IN": "HVin", "HV_IN_F": "HVinF", "HV_IN_MED": "HVmed", "HV_MEDIO": "HVmid",
         "RADIO_ACTIVA": "RADIO", "LED_ESTADO": "LEDe", "LED_ARM": "LEDa", "LED_HV": "LEDg", "LED_A": "LEDA", "ZUMBADOR": "ZUMB", "LORA_SCK": "SCK", "LORA_MISO": "MISO",
         "LORA_MOSI": "MOSI", "LORA_NSS": "NSS", "LORA_RST": "RST", "LORA_DIO0": "DIO0", "SD_SCK": "sSCK", "SD_MISO": "sMISO", "SD_MOSI": "sMOSI", "SD_CS": "sCS",
         "GPS_RX": "gRX", "GPS_TX": "gTX", "Q1_G": "Q1g", "Q2_G": "Q2g", "Q3_B": "Q3b", "Q3_C": "Q3c", "Q4_B": "Q4b", "Q4_C": "Q4c", "BZ_B": "BZb", "BZ_C": "BZc"}


def abrev(r):
    if r is None:
        return "NC"
    return ABREV.get(r, r.replace("_", "")[:5])


# ----------------------------------------------------------------------------
# Tipos de huella: patillas (columna, fila) relativas a la patilla 1 y caja (x, y, ancho, alto)
# ----------------------------------------------------------------------------
HUELLAS = {
    # resistencia, diodo, ferrita o supresor "de pie": 1 x 2 agujeros
    "R": dict(pins=[(0, 0), (0, 1)], box=(-0.45, -0.45, 0.9, 1.9)),
    # condensador ceramico, patillas a 5,08 mm
    "C": dict(pins=[(0, 0), (2, 0)], box=(-0.45, -0.45, 2.9, 0.9)),
    # electrolítico radial de unos 6,3 mm (est.); patilla 1 = +
    "CE": dict(pins=[(0, 0), (1, 0)], box=(-1.0, -1.5, 3.0, 3.0)),
    # fusible rearmable (radial)
    "PF": dict(pins=[(0, 0), (2, 0)], box=(-0.6, -0.6, 3.2, 1.2)),
    # TO-220 de pie (patillas G D S vistas de frente)
    "TO220": dict(pins=[(0, 0), (1, 0), (2, 0)], box=(-0.9, -1.0, 4.0, 2.0)),
    # TO-92 (patillas C B E con la cara plana de frente)
    "TO92": dict(pins=[(0, 0), (1, 0), (2, 0)], box=(-0.6, -1.1, 3.2, 1.7)),
    # modulo Pololu de 3 patillas (13,1 x 8,1 mm segun la lista de materiales)
    "POL3": dict(pins=[(0, 0), (1, 0), (2, 0)], box=(-1.6, -3.2, 5.2, 3.6)),
    # regleta de 2 y 4 agujeros
    "H2": dict(pins=[(0, 0), (1, 0)], box=(-0.5, -0.5, 2.0, 1.0)),
    "H4": dict(pins=[(i, 0) for i in range(4)], box=(-0.5, -0.5, 4.0, 1.0)),
    # Ra-02 con adaptador: 8 patillas en fila (tamano est.)
    "RA02": dict(pins=[(i, 0) for i in range(8)], box=(-1.2, -6.8, 10.4, 7.4)),
    # ADS1115 en zocalo de 10 patillas (tamano est.)
    "ADS": dict(pins=[(i, 0) for i in range(10)], box=(-0.8, -5.9, 11.6, 6.6)),
    # MT3608 de pie: IN+ e IN- arriba, OUT+ y OUT- abajo (37 x 17 mm est.)
    "MT3608": dict(pins=[(0, 0), (6, 0), (0, 14), (6, 14)], box=(-0.5, -0.5, 7.0, 15.0)),
}
# ESP32 DevKit de 30 pines (antena a la izquierda, USB a la derecha)
ESP_SEP = 10  # agujeros entre las dos filas: PENDIENTE DE MEDIR con la placa real
HUELLAS["ESP32"] = dict(pins=[(i, ESP_SEP) for i in range(15)] + [(i, 0) for i in range(15)], box=(-4.5, -0.55, 20.3, ESP_SEP + 1.1))

ALTO = {"A": 26, "B": int(__import__("os").environ.get("ALTO_B", 26))}
W, H = 22, 26  # agujeros de cada placa: 22 x 26 (53,3 x 63,5 mm entre agujeros extremos; unos 57 x 67 mm con el borde)


class Pieza:
    def __init__(self, ref, tipo, grupo, alta=False, nota=""):
        self.ref, self.tipo, self.grupo, self.alta, self.nota = ref, tipo, grupo, alta, nota
        self.x = self.y = None

    def pines(self):
        h = HUELLAS[self.tipo]
        return [(self.x + dx, self.y + dy) for dx, dy in h["pins"]]

    def caja(self):
        bx, by, bw, bh = HUELLAS[self.tipo]["box"]
        return (self.x + bx, self.y + by, bw, bh)

    def red_pin(self, i):
        return PIN_RED.get(f"{self.ref}.{i + 1}")


COLOR_GRUPO = {"pot": "#fde0dc", "ctl": "#e1f0da", "rad": "#fff0c8", "med": "#dcecfb", "man": "#eadcf6", "mod": "#e6e6e6"}
NOMBRE_GRUPO = {"pot": "Alimentación (5 V y 12 V)", "ctl": "Control y avisos", "rad": "Radio", "med": "Medida (ADS1115 y referencia)", "man": "Mando del generador (transistores)", "mod": "Modulos"}


def solapa(a, b, m=0.05):
    return not (a[0] + a[2] + m <= b[0] or b[0] + b[2] + m <= a[0] or a[1] + a[3] + m <= b[1] or b[1] + b[3] + m <= a[1])


# Zona donde pueden ir las piezas altas (modulos con zocalo, electroliticos): ver guia, apartado 3.
# Con el cuerpo de 63,6 mm por dentro y la placa a 15 mm del eje (SUPUESTO, ver planta()),
# queda sitio para unos 10 mm de altura hasta a 19 mm del centro de la placa (cálculo en planta()).
X_ALTA = (3, 18)


def empaquetar(piezas, fijas, regiones):
    """Coloca las piezas sin solaparse. fijas = {ref: (x, y)}.
    regiones = lista de ((x0, x1, y0, y1), [refs]): la caja de la pieza tiene que quedar dentro de esa zona (en agujeros)."""
    por_ref = {p.ref: p for p in piezas}
    for ref, (x, y) in fijas.items():
        por_ref[ref].x, por_ref[ref].y = x, y
    ocupado = [p.caja() for p in piezas if p.x is not None]
    regiones = [(r, [q for q in refs if por_ref[q].alta]) for r, refs in regiones] + [(r, [q for q in refs if not por_ref[q].alta]) for r, refs in regiones]
    for (rx0, rx1, ry0, ry1), refs in regiones:
        refs = sorted(refs, key=lambda r: -(HUELLAS[por_ref[r].tipo]["box"][2] * HUELLAS[por_ref[r].tipo]["box"][3]))
        for ref in refs:
            p = por_ref[ref]
            if p.x is not None:
                continue
            bx, by, bw, bh = HUELLAS[p.tipo]["box"]
            sitio = None
            for y in range(ry0, ry1 + 1):
                for x in range(rx0, rx1 + 1):
                    c = (x + bx, y + by, bw, bh)
                    if c[0] < rx0 - 0.71 or c[0] + c[2] > rx1 + 0.71 or c[1] < ry0 - 0.71 or c[1] + c[3] > ry1 + 0.71:
                        continue
                    if c[0] < -0.71 or c[1] < -0.71 or c[0] + c[2] > W - 1 + 0.71 or c[1] + c[3] > H - 1 + 0.71:
                        continue
                    if p.alta and (c[0] < X_ALTA[0] - 0.55 or c[0] + c[2] > X_ALTA[1] + 0.55):
                        continue
                    if any(solapa(c, o) for o in ocupado):
                        continue
                    sitio = (x, y)
                    break
                if sitio:
                    break
            if sitio is None:
                raise SystemExit(f"No cabe {ref} en su zona {(rx0, rx1, ry0, ry1)}; ampliad la zona, W o H")
            p.x, p.y = sitio
            ocupado.append(p.caja())
    sin = [p.ref for p in piezas if p.x is None]
    assert not sin, f"Sin colocar: {sin}"
    return piezas


def placa_a():
    P = []
    add = lambda *a, **k: P.append(Pieza(*a, **k))
    add("U4", "ESP32", "ctl", True, "ESP32 DevKit 30 pines")
    add("U5", "RA02", "rad", True, "Ra-02 con adaptador")
    add("C7", "CE", "rad", True)
    add("C8", "C", "rad")
    add("R4", "R", "ctl")
    add("R28", "R", "ctl")
    add("R29", "R", "ctl")
    add("Q5", "TO92", "ctl")
    add("C14", "C", "ctl")
    for r, t, g, a in (("C9", "CE", "ctl", True), ("C10", "C", "ctl", False), ("R9", "R", "ctl", False), ("C11", "C", "ctl", False), ("R7", "R", "ctl", False), ("R8", "R", "ctl", False), ("C13", "CE", "ctl", True)):
        add(r, t, g, a)
    fijas = {"U5": (4, 7), "U4": (4, 11)}
    reg = [((12, 21, 0, 8), ["C7", "C8", "R4", "R28", "R29", "Q5", "C14"]), ((0, 21, 22, 25), ["C9", "C10", "R9", "C11", "R7", "R8", "C13"])]
    return empaquetar(P, fijas, reg)


def placa_b():
    P = []
    add = lambda *a, **k: P.append(Pieza(*a, **k))
    # 5 V y batería
    add("F1", "PF", "pot"); add("U2", "POL3", "pot"); add("D1", "R", "pot")
    add("C1", "CE", "pot", True); add("C2", "C", "pot"); add("C3", "CE", "pot", True); add("C4", "C", "pot")
    # 12 V
    add("U3", "MT3608", "pot", True, "MT3608 (37 x 17 mm est.)")
    add("F2", "PF", "pot"); add("FB1", "R", "pot"); add("C15", "CE", "pot", True); add("C16", "CE", "pot", True); add("C17", "C", "pot"); add("D4", "R", "pot")
    add("R3", "R", "pot")
    # vigilancia
    for r in ("R1", "R2", "R5", "R6"):
        add(r, "R", "pot")
    add("C5", "C", "pot"); add("C6", "C", "pot")
    # mando
    add("Q1", "TO220", "man", True); add("Q2", "TO220", "man", True)
    for r in ("Q3", "Q4"):
        add(r, "TO92", "man")
    for r in ("R10", "R11", "R12", "R13", "R14", "R15", "R18", "R19", "R21", "R22", "R16", "R17"):
        add(r, "R", "man")
    add("FB2", "R", "man"); add("C18", "C", "man"); add("C24", "C", "man")
    # medida
    add("U7", "ADS", "med", True, "ADS1115 (est.)")
    for r in ("R23", "R24", "R20", "R25", "R26", "R32"):
        add(r, "R", "med")
    add("C19", "CE", "med", True); add("C20", "C", "med"); add("C12", "C", "med"); add("C21", "C", "med"); add("C22", "C", "med"); add("C23", "C", "med")
    for r in ("D5", "D6", "D7", "D8", "D9"):
        add(r, "R", "med")
    fijas = {"U3": (3, 4), "U7": (7, 25)}
    reg = [
        ((0, 21, 0, 3), ["F1", "U2", "D1", "C1", "C3", "C2", "C4", "R3"]),
        ((9, 21, 4, 16), ["F2", "FB1", "C15", "C16", "C17", "D4", "Q1", "Q2", "Q3", "Q4", "R10", "R11", "R12", "R13", "R14", "R15", "R18", "R19", "R21", "R22", "R16", "R17", "FB2", "C18", "C24"]),
        ((9, 21, 4, 16), ["R1", "R2", "C5", "R5", "R6", "C6"]),
        ((0, 6, 19, 25), ["C19", "R23", "R24", "C20", "C12", "R20", "R25", "R26", "R32", "C21", "C22", "C23"]),
        ((19, 21, 17, 25), ["D5", "D6", "D7", "D8", "D9"]),
    ]
    return empaquetar(P, fijas, reg)


def comprobar_placas(placas):
    for nombre, piezas in placas.items():
        cajas = [(p.ref, p.caja()) for p in piezas]
        for i, (r1, c1) in enumerate(cajas):
            for r2, c2 in cajas[i + 1:]:
                assert not solapa(c1, c2, 0.0), f"{nombre}: {r1} solapa con {r2}"
            assert c1[0] >= -0.71 and c1[1] >= -0.71 and c1[0] + c1[2] <= W - 1 + 0.71 and c1[1] + c1[3] <= H - 1 + 0.71, f"{nombre}: {r1} fuera de la placa"
        pines = {}
        for p in piezas:
            for q in p.pines():
                assert q not in pines, f"{nombre}: {p.ref} y {pines[q]} en el mismo agujero {q}"
                pines[q] = p.ref


# ----------------------------------------------------------------------------
# Dibujo de las placas perforadas
# ----------------------------------------------------------------------------
LETRAS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def nombre_agujero(x, y):
    return f"{LETRAS[x]}{y + 1}"


def nombre_pin(p, i):
    if p.tipo == "ESP32":
        return f"{i + 1}" if i < 15 else f"{i + 1}"
    return str(i + 1)


def pin_numero_esp(i):
    # en HUELLAS['ESP32'] las 15 primeras patillas son la fila de abajo (izquierda, 1..15) y las otras la de arriba (derecha, 16..30)
    return i + 1


def etiqueta_pin(p, i):
    if p.tipo == "TO220":
        return "GDS"[i]
    if p.tipo == "TO92":
        return "CBE"[i]
    if p.tipo == "CE":
        return "+" if i == 0 else "-"
    return None


def dibujar_placa(nombre, titulo, piezas, cara, archivo):
    esp = cara == "soldadura"
    fig, ax = plt.subplots(figsize=(W * 0.43 + 1.6, H * 0.43 + 2.3), dpi=100)
    ax.set_xlim(-1.6, W + 0.6)
    ax.set_ylim(H + 0.6, -2.0)
    ax.set_aspect("equal")
    ax.axis("off")
    mx = (lambda x: W - 1 - x) if esp else (lambda x: x)
    ax.add_patch(Rectangle((-0.75, -0.75), W - 1 + 1.5, H - 1 + 1.5, fc="#d9c27a" if not esp else "#c9a652", ec="#7a6a2a", lw=1.5, zorder=0))
    if not esp:
        xa0, xa1 = X_ALTA[0] - 0.5, X_ALTA[1] + 0.5
        ax.add_patch(Rectangle((xa0, -0.75), xa1 - xa0, H - 1 + 1.5, fc="none", ec="#555555", lw=0.8, ls=(0, (6, 4)), zorder=1))
        ax.text((xa0 + xa1) / 2, H - 0.1, "dentro de las rayas: piezas altas (hasta ~10 mm, est.)", ha="center", va="top", fontsize=7, color="#444444", style="italic")
    xs, ys = zip(*[(x, y) for x in range(W) for y in range(H)])
    ax.scatter(xs, ys, s=7, c="#4a3d10", zorder=1)
    for x in range(W):
        ax.text(mx(x), -1.15, LETRAS[x], ha="center", va="center", fontsize=8, color="#333333")
    for y in range(H):
        ax.text(-1.25, y, str(y + 1), ha="center", va="center", fontsize=8, color="#333333")
    modulos = ("ESP32", "RA02", "ADS", "MT3608", "POL3")
    halo = dict(fc="white", ec="none", pad=0.6, alpha=0.85)
    for p in piezas:
        bx, by, bw, bh = p.caja()
        x0 = mx(bx + bw) if esp else bx
        if not esp:
            ax.add_patch(FancyBboxPatch((x0, by), bw, bh, boxstyle="round,pad=0,rounding_size=0.15", fc=COLOR_GRUPO[p.grupo], ec="#333333", lw=1.0, zorder=2, alpha=0.95))
        else:
            ax.add_patch(Rectangle((x0, by), bw, bh, fc="none", ec="#777777", lw=0.6, ls=(0, (3, 3)), zorder=2))
        cx, cy = x0 + bw / 2, by + bh / 2
        if p.tipo in modulos:
            txt = p.ref if esp else f"{p.ref}\n{p.nota}"
            ax.text(cx, cy if p.tipo not in ("POL3",) else cy - 0.3, txt, ha="center", va="center", fontsize=9 if not esp else 10, fontweight="bold", zorder=5, color="#222222" if not esp else "#555555")
        elif p.tipo == "CE":
            ax.text(cx, cy - 0.85, p.ref, ha="center", va="center", fontsize=7, fontweight="bold", zorder=5, color="#7a1010" if not esp else "#555555", bbox=halo)
        else:
            ax.text(cx, by - 0.08, p.ref, ha="center", va="bottom", fontsize=7, fontweight="bold", zorder=8, color="#7a1010" if not esp else "#555555", bbox=halo)
        if not esp and p.ref.startswith("D") and p.tipo == "R":
            ax.add_patch(Rectangle((x0, by), bw, 0.28, fc="#111111", zorder=4))
            ax.text(cx + 0.55, by + 0.2, "K", fontsize=6.5, ha="left", va="center", zorder=7)
        for i, (px, py) in enumerate(p.pines()):
            red = PIN_RED.get(f"{p.ref}.{i + 1}")
            c = color_red(red)
            if esp:
                ax.add_patch(Circle((mx(px), py), 0.30, fc=c, ec="#222222", lw=0.6, zorder=6))
            else:
                ax.add_patch(Circle((mx(px), py), 0.27, fc="white", ec="#333333", lw=1.3, zorder=6))
                et = etiqueta_pin(p, i)
                if et:
                    ax.text(mx(px), py + 0.55, et, ha="center", va="top", fontsize=6.5, color="#222222", zorder=7)
    # etiquetas de patillas de los modulos
    for p in piezas:
        pin = p.pines()
        if p.tipo == "ESP32":
            for i in (0, 14, 15, 29):
                px, py = pin[i]
                arriba = i >= 15
                ax.text(mx(px), py + (-0.55 if arriba else 0.55) + (0 if not esp else (-1.0 if arriba else 1.0)), str(i + 1), ha="center", va="bottom" if arriba else "top", fontsize=7.5, fontweight="bold", color="#222222", zorder=7)
            bx, by, bw, bh = p.caja()
            xl, xr = (bx + 0.8, bx + bw - 0.8)
            if esp:
                xl, xr = mx(bx + 0.8), mx(bx + bw - 0.8)
            ax.text(xl, by + bh / 2 - 1.2, "ANTENA", fontsize=8, ha="center", va="center", rotation=90, color="#555555", zorder=3)
            ax.text(xr, by + bh / 2 - 1.2, "USB", fontsize=8, ha="center", va="center", rotation=90, color="#555555", zorder=3)
            if esp:
                for i in range(30):
                    px, py = pin[i]
                    red = PIN_RED.get(f"U4.{i + 1}")
                    arriba = i >= 15
                    ax.text(mx(px), py + (-0.5 if arriba else 0.5), abrev(red), ha="center", va="bottom" if arriba else "top", fontsize=5.6, rotation=90, color=color_red(red), zorder=7)
        elif p.tipo in ("RA02", "ADS"):
            for i, (px, py) in enumerate(pin):
                red = PIN_RED.get(f"{p.ref}.{i + 1}")
                if esp:
                    ax.text(mx(px), py - 0.5, abrev(red), ha="center", va="bottom", fontsize=5.6, rotation=90, color=color_red(red), zorder=7)
                elif i in (0, len(pin) - 1):
                    ax.text(mx(px), py - 0.5, str(i + 1), ha="center", va="bottom", fontsize=7, fontweight="bold", zorder=7)
        elif p.tipo in ("MT3608", "POL3"):
            nom = {"MT3608": ["IN+", "IN-", "OUT+", "OUT-"], "POL3": ["1", "2", "3"]}[p.tipo]
            for i, (px, py) in enumerate(pin):
                red = PIN_RED.get(f"{p.ref}.{i + 1}")
                t = nom[i] if not esp else abrev(red)
                arr = p.tipo == "MT3608"
                ax.text(mx(px), py + (-0.5 if (arr and py < p.y + 1) else 0.5 if not arr else -0.5), t, ha="center", va="bottom" if (arr or False) else "top", fontsize=7 if not esp else 5.8, color="#222222" if not esp else color_red(red), zorder=7)
        elif esp and p.tipo in ("TO220", "TO92", "CE"):
            for i, (px, py) in enumerate(pin):
                red = PIN_RED.get(f"{p.ref}.{i + 1}")
                ax.text(mx(px), py + 0.5, abrev(red), ha="center", va="top", fontsize=5.6, color=color_red(red), zorder=7)
    ax.text(W / 2 - 0.5, -1.95, titulo + (" - CARA DE SOLDADURA (en espejo)" if esp else " - CARA DE COMPONENTES"), ha="center", va="top", fontsize=11, fontweight="bold")
    if esp:
        ax.text(W / 2 - 0.5, H + 0.25, "Letras y números al reves que en la otra cara. Los puntos de color dicen a que red va cada patilla.", ha="center", va="bottom", fontsize=7.5)
    return fig, ax


def leyenda_grupos(ax_fig, fig, esp):
    pass


def guardar_placa(nombre, titulo, piezas):
    for cara, suf in (("componentes", "componentes"), ("soldadura", "soldadura")):
        fig, ax = dibujar_placa(nombre, titulo, piezas, cara, None)
        if cara == "componentes":
            hs = [Rectangle((0, 0), 1, 1, fc=COLOR_GRUPO[g], ec="#333333") for g in COLOR_GRUPO if any(p.grupo == g for p in piezas)]
            ax.legend(hs, [NOMBRE_GRUPO[g] for g in COLOR_GRUPO if any(p.grupo == g for p in piezas)], loc="upper center", bbox_to_anchor=(0.5, 0.012), ncol=3, fontsize=7.5, frameon=False)
        else:
            import matplotlib.lines as ml
            cols = [("GND", "#111111"), ("+3V3", "#e69500"), ("+5V", "#d62728"), ("+12V / generador", "#c2185b"), ("batería (VBAT, BAT_*)", "#8c564b"), ("VBIAS 1,65 V", "#2ca02c"), ("zona de alta tensión", "#7b2cbf"), ("otras señales", "#1f77b4")]
            hs = [ml.Line2D([], [], marker="o", color=c, ls="", markersize=6) for _, c in cols]
            ax.legend(hs, [n for n, _ in cols], loc="upper center", bbox_to_anchor=(0.5, 0.012), ncol=4, fontsize=7.5, frameon=False)
        fig.savefig(IMG / f"placa-{nombre}-{suf}.png", dpi=100, bbox_inches="tight", pad_inches=0.15)
        plt.close(fig)


def tabla_posiciones(piezas):
    filas = ["| Pieza | Valor | Patilla 1 en el agujero | Todas las patillas |", "|---|---|---|---|"]
    orden = lambda p: [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", p.ref)]
    for p in sorted(piezas, key=orden):
        pines = p.pines()
        if p.tipo == "ESP32":
            fila_a = [i for i in range(15, 30)]
            todo = "fila de arriba (patillas 16 a 30): " + nombre_agujero(*pines[15]) + " a " + nombre_agujero(*pines[29]) + "; fila de abajo (patillas 1 a 15): " + nombre_agujero(*pines[0]) + " a " + nombre_agujero(*pines[14])
            filas.append(f"| {p.ref} | {VALORES.get(p.ref, '')} | {nombre_agujero(*pines[0])} | {todo} |")
            continue
        todo = ", ".join(nombre_agujero(*q) for q in pines)
        filas.append(f"| {p.ref} | {VALORES.get(p.ref, '')} | {nombre_agujero(*pines[0])} | {todo} |")
    return "\n".join(filas)


# ----------------------------------------------------------------------------
# Dibujos varios
# ----------------------------------------------------------------------------


def flecha(ax, p1, p2, txt, off=(0, 0), fs=9, color="#222222", ha="center", va="center", rot=0):
    ax.annotate("", xy=p2, xytext=p1, arrowprops=dict(arrowstyle="<->", color=color, lw=1.2, shrinkA=0, shrinkB=0))
    ax.text((p1[0] + p2[0]) / 2 + off[0], (p1[1] + p2[1]) / 2 + off[1], txt, ha=ha, va=va, fontsize=fs, color=color, rotation=rot,
            bbox=dict(fc="white", ec="none", pad=0.8))


# Geometria de la PROPUESTA de colocación (mm). Todo esto es un supuesto a comprobar en Onshape (P8).
R_EXT, R_INT = 33.0, 31.8      # cuerpo de 66 mm por fuera y 63,6 mm por dentro (especificación)
D_PLACA = 15.0                 # distancia de cada placa al eje (supuesto)
BAT_X, BAT_R, BAT_RH = 14.0, 9.0, 10.5   # celda de 18 mm; con el soporte, unos 10,5 mm de radio (supuesto)
CAJA = (-28.5, 2.5, -13.5, 13.5)         # caja de alta tensión: x0, x1, y0, y1 = generador 25 x 21 mm + 3 mm de pared por lado
ALTO_CAJA = 48.0                         # generador de pie (42 mm) + 3 mm arriba y abajo


def corte_lateral():
    """Corte lateral por el plano que pasa por el eje. z en mm desde la cara inferior."""
    fig, ax = plt.subplots(figsize=(13, 11.6), dpi=100)
    z_cond, z_placa, z_top = 40.0, 2.4, 113.0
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
    ax.text((CAJA[0] + CAJA[1]) / 2, z0 + ALTO_CAJA / 2, "caja de\nalta tensión\n(propuesta)\ngenerador de pie\n42 x 25 x 21 mm\n+ 3 mm de pared", ha="center", va="center", fontsize=8.5, color="#5b1c9f", zorder=6)
    # batería
    ax.add_patch(Rectangle((BAT_X - BAT_R, z0 + 1.5), 2 * BAT_R, 65, fc="#fff1a8", ec="#222222", lw=1.5, zorder=3))
    ax.text(BAT_X, z0 + 1.5 + 32.5, "18650\n18 x 65 mm\nde pie", ha="center", va="center", fontsize=9, zorder=6)
    # placa A al fondo (detras del corte) y placa B retirada
    ax.add_patch(Rectangle((-27, z0 + 1), 54, 67.5, fc="#cfe8d2", ec="#1b3d20", lw=1.2, ls=":", zorder=2))
    ax.text(-20, z0 + 62, "placa A (al fondo,\ndetras del corte)\n57 x 67,5 mm", ha="center", va="center", fontsize=8.5, color="#1b3d20", zorder=6)
    # tapa superior
    ax.add_patch(Rectangle((-R_EXT, z_top - 2), 2 * R_EXT, 2, fc="#bbbbbb", ec="#333333", lw=1, zorder=5))
    # zona por encima (R1)
    ax.add_patch(Rectangle((-R_EXT, 115), 2 * R_EXT, 45, fc="none", ec="#c0392b", lw=1.4, ls="--"))
    ax.text(0, 135, "hasta 45 mm más (R1), solo por arriba:\nantena, enganche y paracaídas plegado.\nDónde va el enganche: PENDIENTE", ha="center", va="center", fontsize=9, color="#a02a1f")
    ax.plot([0, 0], [z_top, 152], color="#555555", lw=1.2)
    ax.plot([8, 8], [z_top, 160], color="#2c7fb8", lw=1.2)
    ax.text(11, 156, "antena\n165 mm", ha="left", va="center", fontsize=8, color="#2c7fb8")
    # --- cotas a la izquierda
    xl = -R_EXT - 6
    flecha(ax, (xl, 0), (xl, z_cond), "", fs=8)
    ax.text(xl - 2, z_cond / 2, "CONDUCTO 40 mm", rotation=90, ha="right", va="center", fontsize=10.5, fontweight="bold", color="#1f5fa0")
    xl2 = -R_EXT - 22
    flecha(ax, (xl2, 0), (xl2, z_top), "", fs=8)
    ax.text(xl2 - 2, z_top / 2, "113 mm  (40 + 73)", rotation=90, ha="right", va="center", fontsize=10.5, fontweight="bold")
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
    ax.text(xr + 2, (z_anillo + z_hilo) / 2, "separación 12 mm (regulable de 8 a 14)", ha="left", va="center", fontsize=9, color="#5b1c9f")
    ax.plot([ring_r + 3, xr + 1], [z_anillo, z_anillo], color="#888888", lw=0.6, ls=":")
    ax.plot([21, xr + 1], [z_hilo, z_hilo], color="#888888", lw=0.6, ls=":")
    ax.text(0, z_hilo + 6, "hilo de nicrom 0,05 mm\n(hexágono de 126 mm)", ha="center", va="center", fontsize=8.5, color="#5b1c9f", zorder=6)
    ax.text(0, (z_anillo + z_hilo) / 2, "anillo de aluminio, 45 mm\n(a masa)", ha="center", va="center", fontsize=8.5, zorder=6)
    ax.text(-30, 33, "varillas de nailon M3 (propuesta)", ha="left", va="center", fontsize=8.5, color="#a06a10", zorder=6)
    ax.annotate("", xy=(-ring_r - 6, z_hilo + 3), xytext=(-29, 31.5), arrowprops=dict(arrowstyle="-", color="#a06a10", lw=0.8))
    ax.text(xr + 2, 5, "tapa inferior con rejilla (2 mm, est.)\nsalidas laterales en laberinto:\naltura PENDIENTE", ha="left", va="center", fontsize=9, color="#333333")
    ax.add_patch(Rectangle((R_EXT - 0.3, 3), 0.6, 8, fc="white", ec="#c0392b", lw=1.5, ls="--", zorder=5))
    ax.text(xr + 2, z_cond + 4.5, "placa separadora: PLA macizo,\n2,4 mm (est. de masa.py)", ha="left", va="center", fontsize=9, color="#1f5fa0")
    xe = R_EXT + 8
    flecha(ax, (xe, z0), (xe, z_top - 2), "", fs=8)
    ax.text(xe + 2, z0 + 50, "ELECTRÓNICA\n73 mm en total;\ntras la placa separadora\nquedan 70,6 mm (est.)", ha="left", va="center", fontsize=10, fontweight="bold", color="#1b3d20")
    ax.text(xe + 2, z0 + 33, "ojo: la batería (65 mm) y sus\ncontactos tienen muy poco\nmargen: PENDIENTE", ha="left", va="center", fontsize=8.8, color="#a02a1f")
    ax.text(xe + 2, z0 + 20, "placa B: en la mitad delantera,\nquitada en este corte", ha="left", va="center", fontsize=8.8, color="#1b3d20")
    ax.text(xe + 2, z_top + 3, "tapa superior (2 mm): S1, S2,\nLED y enganche (propuesta)", ha="left", va="center", fontsize=9)
    ax.annotate("", xy=(R_EXT, z_top - 1), xytext=(xe + 1, z_top + 3), arrowprops=dict(arrowstyle="-", lw=0.8))
    ax.text(0, 170, "CORTE LATERAL DEL CANSAT (propuesta; lo discontinuo está sin decidir)", ha="center", va="top", fontsize=13, fontweight="bold")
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
    ax.text(-65, 3, "caja de alta tensión:\n31 x 27 mm, paredes de\n3 mm de PLA macizo.\nA 1,5 mm de cada placa.", ha="left", va="center", fontsize=8.5, color="#5b1c9f")
    ax.annotate("", xy=(CAJA[0], 0), xytext=(-40, 0.5), arrowprops=dict(arrowstyle="-", color="#5b1c9f", lw=0.8))
    for sgn, nm, ref in ((1, "A", "ESP32 y radio Ra-02"), (-1, "B", "elevador MT3608 y ADS1115")):
        half = math.sqrt(R_INT ** 2 - D_PLACA ** 2) - 1.5
        ax.plot([-half, half], [sgn * D_PLACA, sgn * D_PLACA], color="#3a7d44", lw=5, solid_capstyle="butt")
        ax.annotate("", xy=(0, sgn * (D_PLACA + 12)), xytext=(0, sgn * (D_PLACA + 1.5)), arrowprops=dict(arrowstyle="->", color="#1b3d20", lw=1.2))
        ax.text(0, sgn * 35.0, f"placa {nm}: {ref}\n(componentes hacia la pared)", ha="center", va="bottom" if sgn > 0 else "top", fontsize=9, color="#1b3d20")
    # cotas
    flecha(ax, (40, -D_PLACA), (40, D_PLACA), "30 mm entre placas", fs=9, off=(2.5, 0), ha="left", rot=90)
    ax.text(0, 53.0, "PLANTA (vista desde arriba, propuesta)", ha="center", va="center", fontsize=13, fontweight="bold")
    ax.text(0, 49.0, "Radio (placa A) y elevador de 12 V (placa B) a lados opuestos, con la batería y la caja entre las dos.", ha="center", va="center", fontsize=8.8)
    ax.text(0, -50.0, "Cuerpo: 66 mm por fuera, 63,6 mm por dentro. Placas a 15 mm del eje (SUPUESTO): comprobar en Onshape (P8).", ha="center", va="center", fontsize=8.8)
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
    ax.text(0, -31.5, "VISTA DESDE ARRIBA (los puntos naranjas son los soportes del hilo: forma por decidir)", ha="center", fontsize=8.5, va="top")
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
    ax.add_patch(Rectangle((-31.8, zp), 63.6, 2.4, fc="#9ecae1", ec="#333333", lw=1.2))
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
    ax.text(xr + 1.5, (za + zh) / 2, "separación 12 mm\n(8 a 14 mm)", fontsize=8.5, va="center", color="#5b1c9f")
    for s in (-1, 1):
        ax.plot([s * 27.5] * 2, [za - 3, zh + 4], color="#e8a33d", lw=4)
    ax.text(-27.5, zh + 6, "varilla de nailon\n(se regula con tuercas)", fontsize=8, ha="left", va="bottom", color="#a06a10")
    ax.text(0, zh + 2.2, "hilo (en el plano del hexágono)", fontsize=8.5, ha="center", color="#5b1c9f")
    ax.text(0, za - 3.8, "anillo, a masa", fontsize=8.5, ha="center", va="top")
    ax.text(0, zp + 1.2, "placa separadora", fontsize=8.5, ha="center", va="center", color="#1f5fa0")
    ax.text(0, -4.5, "rejilla de la tapa inferior; el aire baja del hilo al anillo y sale", fontsize=8.5, ha="center")
    ax.text(0, 59, "Medidas de la especificación. La posición exacta del anillo sobre la rejilla\n(unos 8 mm restantes, 40 - 20 - 12) y la sujeción del hilo están PENDIENTES.", fontsize=8.5, ha="center", va="center", color="#a02a1f")
    fig.savefig(IMG / "propulsor-detalle.png", dpi=100, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


def patillas():
    fig, axs = plt.subplots(2, 3, figsize=(13.5, 9.4), dpi=100)
    for a in axs.flat:
        a.set_aspect("equal")
        a.axis("off")
        a.set_xlim(0, 10)
        a.set_ylim(-8, 15)
    # IRF9540N
    ax = axs[0, 0]
    ax.set_title("IRF9540N (canal P, TO-220)", fontsize=11, fontweight="bold", pad=14)
    ax.text(5, 14.3, "de frente: letras hacia ti, patillas abajo", ha="center", fontsize=8.8)
    ax.add_patch(Rectangle((2, 5), 6, 4.8, fc="#555555", ec="black"))
    ax.add_patch(Rectangle((2, 9.8), 6, 3.0, fc="#bbbbbb", ec="black"))
    ax.add_patch(Circle((5, 11.4), 0.7, fc="white", ec="black"))
    ax.text(5, 7.2, "IRF9540N", color="white", ha="center", fontsize=9, fontweight="bold")
    ax.text(8.4, 11.4, "chapa\n= D", ha="left", va="center", fontsize=8.5)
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
    ax.set_title("LED (D2 rojo, D3 ambar, D10 verde)", fontsize=11, fontweight="bold", pad=14)
    ax.text(5, 14.3, "la pata larga es el ánodo (+)", ha="center", fontsize=8.8)
    ax.add_patch(Polygon([(5 + 2.6 * math.cos(t), 9 + 3 * math.sin(t)) for t in th], closed=True, fc="#e86a6a", ec="black"))
    ax.add_patch(Rectangle((2.4, 7), 5.2, 2, fc="#e86a6a", ec="black"))
    ax.plot([7.6, 7.6], [7, 9], color="black", lw=2.6)
    ax.plot([3.6, 3.6], [7, -1.0], color="#888888", lw=3)
    ax.plot([6.4, 6.4], [7, 2.0], color="#888888", lw=3)
    ax.text(3.6, -1.4, "+ ÁNODO\npata larga\n(a la resistencia)", ha="center", va="top", fontsize=8.3)
    ax.text(6.4, 1.6, "- CÁTODO\npata corta\nlado plano\n(a GND)", ha="center", va="top", fontsize=8.3)
    ax.text(5, -6.3, "Si no luce: esta al reves", ha="center", va="center", fontsize=8.8)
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
    ax.text(5, -6.3, "Al reves puede reventar", ha="center", va="center", fontsize=8.8, color="#a02a1f")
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
    ax.set_title("Modulos con pocas patillas", fontsize=11, fontweight="bold", pad=14)
    ax.text(5, 14.3, "mandan los nombres impresos en vuestro modulo", ha="center", fontsize=8.8, color="#a02a1f")
    ax.add_patch(Rectangle((0.3, 9.5), 4.4, 3.2, fc="#2a6fb0", ec="black"))
    ax.text(2.5, 11.1, "U2 Pololu\nU3V16F5", ha="center", va="center", color="white", fontsize=8.5)
    for i, n in enumerate(("1", "2", "3")):
        ax.add_patch(Circle((1.3 + i * 1.2, 9.0), 0.25, fc="#d4af37", ec="black"))
        ax.text(1.3 + i * 1.2, 8.4, n, ha="center", va="top", fontsize=8)
    ax.text(2.5, 7.1, "VIN - GND - VOUT\n(comprobar el orden)", ha="center", va="top", fontsize=7.8)
    ax.add_patch(Rectangle((5.3, 9.5), 4.4, 3.2, fc="#c0392b", ec="black"))
    ax.text(7.5, 11.1, "U1 protección\n1S: B+ B- P+ P-", ha="center", va="center", color="white", fontsize=7.3)
    ax.text(7.5, 8.8, "4 pads: B = batería,\nP = salida protegida", ha="center", va="top", fontsize=7.8)
    ax.add_patch(Rectangle((0.3, 0.5), 9.4, 3.6, fc="#2f8f4a", ec="black"))
    ax.text(5, 2.3, "U3 MT3608\nIN+ IN-  |  OUT+ OUT-", ha="center", va="center", color="white", fontsize=8.3)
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
    ax.text(1, 0, "U5\nRa-02", ha="center", va="center", fontsize=8.5)
    ax.plot([12, 12 + 165], [0, 0], color="#c2185b", lw=3)
    flecha(ax, (12, 12), (177, 12), "165 mm de hilo flexible (AE1)", fs=9.5, off=(0, 6))
    ax.plot([177, 177], [-6, 6], color="#c2185b", lw=1)
    ax.plot([12 + cuarto, 12 + cuarto], [-9, 9], color="#555555", lw=1, ls="--")
    ax.text(12 + cuarto + 2, -12, f"cuarto de onda teorico = L/4 = {cuarto:.1f} mm", fontsize=8.5, ha="center", va="top", color="#555555")
    ax.text(100, 30, f"Antena del CanSat a {F_MHZ} MHz", ha="center", va="center", fontsize=11.5, fontweight="bold")
    ax.text(100, -24, "Irá en vertical, colgada de una cuerda del paracaídas. El hilo va soldado directamente a la patilla ANT de la Ra-02 (patilla 9).", ha="center", va="top", fontsize=8.5)
    fig.savefig(IMG / "antena-cansat.png", dpi=100, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


# ----------------------------------------------------------------------------
# Tabla de cables
# ----------------------------------------------------------------------------
S26 = "26 AWG (0,13 mm2)"
S22 = "22 AWG (0,33 mm2)"  # camino de la batería, hasta 1,85 A (F1)
HVC = "cable de al menos 15 kV + funda (ver lista de materiales)"
# (id, de, a, red, color, seccion, longitud mm est., nota). 'de' y 'a' son "REF.pin (lugar)". Se comprueba que las patillas citadas esten en la red.
CABLES = [
    # batería, protección, fusible e interruptor general
    ("W01", "BT1.1 (portapilas +)", "U1.1 (protección B+)", "BAT+", "rojo", S22, 60, "Del portapilas a la placa de protección; la celda NO se suelda."),
    ("W02", "BT1.2 (portapilas -)", "U1.2 (protección B-)", "BAT-", "negro", S22, 60, ""),
    ("W03", "U1.3 (protección P+)", "F1.1 (placa B)", "BAT_PROT", "rojo", S22, 70, "F1 es el fusible rearmable de 1,85 A."),
    ("W04", "U1.4 (protección P-)", "C1.2 (placa B, GND)", "GND", "negro", S22, 70, "Aquí nace el GND de todo el CanSat."),
    ("W05", "F1.2 (placa B)", "S1.1 (interruptor general)", "BAT_FUS", "rojo", S22, 90, "S1 va en la tapa superior."),
    ("W06", "S1.2 (interruptor general)", "C1.1 (placa B)", "VBAT", "rojo", S22, 90, ""),
    ("W07", "C1.1 (placa B, VBAT)", "J1.1 (tapón de armado)", "VBAT", "rojo", S22, 90, "J1 accesible desde fuera."),
    ("W08", "J1.2 (tapón de armado)", "F2.1 (placa B)", "BAT_HV", "rojo", S26, 90, "Rama del propulsor: sin tapón no hay corriente."),
    # alimentación entre placas
    ("W09", "C3.1 (placa B, +5V)", "U4.15 (placa A, VIN)", "+5V", "naranja", S26, 100, ""),
    ("W10", "C3.2 (placa B, GND)", "U4.14 (placa A, GND)", "GND", "negro", S26, 100, ""),
    ("W11", "U4.30 (placa A, 3V3)", "C12.1 (placa B)", "+3V3", "marrón", S26, 100, "Alimenta ADS1115 y la referencia de 1,65 V."),
    ("W12", "U4.20 (placa A, GPIO21)", "U7.4 (placa B, SDA)", "SDA", "amarillo", S26, 100, "I2C: no mas largo de lo necesario."),
    ("W13", "U4.17 (placa A, GPIO22)", "U7.3 (placa B, SCL)", "SCL", "verde", S26, 100, ""),
    ("W14", "U4.8 (placa A, GPIO25)", "R11.1 (placa B)", "HV_ARMAR", "azul", S26, 100, "Primera orden al transistor Q3/Q1."),
    ("W15", "U4.9 (placa A, GPIO26)", "R14.1 (placa B)", "HV_DISPARO", "blanco", S26, 100, "Segunda orden al transistor Q4/Q2."),
    ("W16", "R1.2 (placa B)", "U4.2 (placa A, GPIO36)", "BAT_MED", "azul", S26, 100, "Batería dividida entre 2."),
    ("W17", "R5.2 (placa B)", "U4.3 (placa A, GPIO39)", "TAPON_MED", "azul", S26, 100, "Detecta el tapón puesto."),
    # LED y avisos
    ("W18", "R3.2 (placa B)", "D2.2 (LED rojo ARMADO, ánodo)", "LED_ARM", "rojo", S26, 120, "LED visible desde fuera."),
    ("W19", "D2.1 (LED rojo, cátodo)", "C1.2 (placa B, GND)", "GND", "negro", S26, 120, ""),
    ("W20", "R21.2 (placa B)", "D3.2 (LED ambar GENERADOR, ánodo)", "LED_HV", "naranja", S26, 120, ""),
    ("W21", "D3.1 (LED ambar, cátodo)", "C2.2 (placa B, GND)", "GND", "negro", S26, 120, ""),
    ("W22", "R28.2 (placa A)", "D10.2 (LED verde estado, ánodo)", "LED_A", "verde", S26, 120, ""),
    ("W23", "D10.1 (LED verde, cátodo)", "U4.14 (placa A, GND)", "GND", "negro", S26, 120, ""),
    ("W24", "C13.1 (placa A, +5V)", "BZ1.1 (zumbador +)", "+5V", "naranja", S26, 100, "Zumbador ACTIVO de 5 V."),
    ("W25", "Q5.1 (placa A, colector)", "BZ1.2 (zumbador -)", "BZ_C", "blanco", S26, 100, ""),
    ("W26", "U4.10 (placa A, GPIO27)", "S2.1 (interruptor de radio)", "RADIO_ACTIVA", "azul", S26, 100, "S2 va en la tapa superior."),
    ("W27", "S2.2 (interruptor de radio)", "U4.14 (placa A, GND)", "GND", "negro", S26, 100, ""),
    # GPS, sensor de presion y microSD
    ("W28", "C13.1 (placa A, +5V)", "U9.1 (GPS VCC)", "+5V", "naranja", S26, 100, "El BN-220 trae su propio cable; si es corto, se alarga."),
    ("W29", "C13.2 (placa A, GND)", "U9.2 (GPS GND)", "GND", "negro", S26, 100, ""),
    ("W30", "U4.25 (placa A, GPIO16)", "U9.3 (GPS TX)", "GPS_TX", "verde", S26, 100, "TX del GPS al RX del ESP32."),
    ("W31", "U4.24 (placa A, GPIO17)", "U9.4 (GPS RX)", "GPS_RX", "azul", S26, 100, ""),
    ("W32", "C11.1 (placa A, +3V3)", "U6.1 (BME280 VCC)", "+3V3", "marrón", S26, 80, "También sirve para CSB: puente corto en el módulo U6.1-U6.5."),
    ("W33", "C11.2 (placa A, GND)", "U6.2 (BME280 GND)", "GND", "negro", S26, 80, "También para SDO: puente corto en el módulo U6.2-U6.6 (dirección 0x76)."),
    ("W34", "R8.2 (placa A, SCL)", "U6.3 (BME280 SCL)", "SCL", "verde", S26, 80, ""),
    ("W35", "R7.2 (placa A, SDA)", "U6.4 (BME280 SDA)", "SDA", "amarillo", S26, 80, ""),
    ("W36", "C9.1 (placa A, +3V3)", "U8.1 (microSD 3V)", "+3V3", "marrón", S26, 80, ""),
    ("W37", "C9.2 (placa A, GND)", "U8.2 (microSD GND)", "GND", "negro", S26, 80, ""),
    ("W38", "U4.11 (placa A, GPIO14)", "U8.3 (microSD SCK)", "SD_SCK", "verde", S26, 80, ""),
    ("W39", "U4.5 (placa A, GPIO35)", "U8.4 (microSD MISO)", "SD_MISO", "amarillo", S26, 80, "R9 (10 k a 3V3) ya esta en la placa A."),
    ("W40", "U4.13 (placa A, GPIO13)", "U8.5 (microSD MOSI)", "SD_MOSI", "azul", S26, 80, ""),
    ("W41", "U4.28 (placa A, GPIO15)", "U8.6 (microSD CS)", "SD_CS", "blanco", S26, 80, ""),
    # alta tensión y medida
    ("W42", "FB2.2 (placa B)", "U10.1 (generador, +12V)", "HV_IN_F", "violeta", S26, 130, "El generador se conecta el ULTIMO. Hasta entonces, la punta aislada con termorretractil."),
    ("W43", "C18.2 (placa B, GND)", "U10.2 (generador, GND)", "GND", "negro", S26, 130, "También se conecta el ultimo."),
    ("W44", "R35.2 (caja de alta tensión)", "X1.1 (hilo)", "HILO", "(cable de alta tensión)", HVC, 90, "Atraviesa la placa separadora. Doble aislamiento."),
    ("W45", "R31.2 (caja de alta tensión)", "R32.1 (placa B)", "VDIV", "gris", S26, 100, "Aquí la tensión ya es de ~1,65 V (divisor de 20.001). La única R de alta tensión del tramo es R31."),
    ("W46", "X1.2 (anillo)", "R20.1 (placa B)", "ANILLO", "marrón", S26, 140, "El anillo está a masa a través de R20 y VBIAS; D7 protege."),
    # dos conexiones del esquema que faltaban (W47, la malla, está en EXTRA_CABLES)
    ("W48", "AE1.1 (antena, hilo flexible)", "U5.9 (placa A, Ra-02 ANT)", "ANT", "(el propio hilo de la antena)", "hilo flexible de la antena (AE1, lista de materiales)", 165,
     "Es la antena misma: 165 mm exactos (especificación) desde la soldadura hasta la punta, sin cable añadido (apartado 8.1). NUNCA encender la radio sin ella."),
    ("W49", "U10.3 (generador, salida −HV)", "R33.1 (caja de alta tensión)", "HV_OUT", "(cable de alta tensión)", HVC, 50,
     "Dentro de la caja de alta tensión. Si el generador trae su cable de salida, se usa ese, recortado. Lejos del cable de 12 V. Se conecta con el generador, antes que W42 (paso 4.14)."),
]
EXTRA_CABLES = [("W47", "malla de cobre de U10 (apantallado)", "C18.2 (placa B, GND)", "GND", "negro", S26, 130, "De la nota del esquema (hoja 4): el apantallado se une a GND en UN SOLO punto, sin tocar el cable de -HV. No sale en la tabla de pines.")]


def comprobar_cables():
    """Cada extremo del cable con patilla tiene que estar en la red indicada (tabla de pines)."""
    vistos = set()
    for fila in CABLES:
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


def todos_los_cables():
    """Los de la tabla de pines y los extra, por orden de número (W01, W02...)."""
    return sorted(CABLES + EXTRA_CABLES, key=lambda f: int(f[0][1:]))


def escribir_csv():
    ruta = RAIZ / "hardware" / "tabla-de-cables.csv"
    with open(ruta, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["id", "de", "a", "red", "color", "seccion", "longitud_mm_est", "nota"])
        for fila in todos_los_cables():
            w.writerow(fila)
    return ruta


def md_cables():
    filas = ["| N.º | De | A | Red | Color | Sección | Long. (mm, est.) | Nota |", "|---|---|---|---|---|---|---:|---|"]
    for i, de, a, red, col, sec, lon, nota in todos_los_cables():
        filas.append(f"| {i} | {de} | {a} | `{red}` | {col} | {sec} | {lon} | {nota} |")
    return "\n".join(filas)


def main():
    IMG.mkdir(parents=True, exist_ok=True)
    global H
    H = ALTO["A"]
    A = placa_a()
    comprobar_placas({"A": A})
    guardar_placa("A", "PLACA A (control y radio)", A)
    H = ALTO["B"]
    B = placa_b()
    comprobar_placas({"B": B})
    guardar_placa("B", "PLACA B (alimentación y medida)", B)
    H = ALTO["A"]
    comprobar_cables()
    corte_lateral()
    planta()
    propulsor()
    patillas()
    resistencias()
    soldadura()
    yagi()
    antena_cansat()
    cableado_tierra()
    escribir_csv()
    if "--md" in sys.argv:
        d = Path(sys.argv[sys.argv.index("--md") + 1])
        d.mkdir(parents=True, exist_ok=True)
        (d / "pos_A.md").write_text(tabla_posiciones(A), encoding="utf-8")
        (d / "pos_B.md").write_text(tabla_posiciones(B), encoding="utf-8")
        (d / "cables.md").write_text(md_cables(), encoding="utf-8")
        m = medidas_yagi()
        (d / "yagi.txt").write_text("\n".join(f"{k}: {v:.1f}" for k, v in m.items()) + f"\nlambda: {LAMBDA:.2f}\nL/4: {LAMBDA / 4:.2f}\n", encoding="utf-8")
    print("Dibujos en", IMG)


if __name__ == "__main__":
    main()
