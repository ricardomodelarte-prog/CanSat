"""Plantillas a tamaño real (1:1) de las placas perforadas A y B -> documentos/imprimir/plantillas-placas-1a1.pdf

Uso:  .venv/Scripts/python.exe tools/imprimir_placas.py

Las posiciones salen de tools/dibujos.py (la misma propuesta que el Apéndice A de la guía de montaje) y
las redes, de docs/tabla-de-pines.md. Si cambia la distribución, se vuelve a ejecutar y listo.

Qué hay en el PDF
  - Léeme: cómo imprimir y comprobar la escala, qué es medido, calculado y supuesto.
  - Por cada placa: cara de componentes, cara de soldadura (en espejo) y tabla de piezas con polaridad.
  - Piezas que no van en las placas.
En cada hoja de dibujo hay una regla de 50 mm.

Geometría de la placa (SUPUESTO, ver guía de montaje, apartado 3): 22 x 26 agujeros a 2,54 mm en una placa
de 57 x 67 mm. Los agujeros extremos quedan a 1,83 mm (en x) y 1,75 mm (en y) del borde.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import dibujos as D  # noqa: E402
from imprimir_comun import (alto_texto, AZUL, GRIS, GRIS_CLARO, NEGRO, ROJO, SALIDA, caja, guardar_pdf, nueva_pagina, rotulo, tabla, alto_tabla,  # noqa: E402
                            texto)
from matplotlib.patches import Circle, Polygon, Rectangle  # noqa: E402

PASO = 2.54
MX, MY = 1.83, 1.75          # del borde al primer agujero (x, y), mm
ANCHO, ALTO = 57.0, 67.0     # placa antes de cortar, mm
CORTE_ANCHO = 54.8           # decisión del equipo: recorte a unos 54,8 mm, solo DESPUÉS de medir el generador real
LETRAS = D.LETRAS

# ---- Caja de alta tensión (valores por defecto de mecanica/cansat_piezas.fs; el generador es SUPUESTO: falta medirlo) ----
GEN_LARGO, GEN_ANCHO, GEN_FONDO = 42.0, 25.0, 21.0   # generador de pie: largo (vertical), ancho (eje x), fondo (eje y)
PARED_AT, HOLGURA, ENCHUFE, TAPA_CAJA, SUELO_CAJA = 3.0, 0.3, 1.5, 3.0, 3.0
CAJA_X = -12.5               # centro de la caja en x (eje del CanSat en 0)
Y_PLACA, GROSOR_PLACA = 15.0, 1.6   # placa A en y = +15, placa B en y = -15 (centro de la placa)
CAJA_ANCHO = GEN_ANCHO + 2 * HOLGURA + 2 * PARED_AT              # 31,6 mm
CAJA_FONDO = GEN_FONDO + 2 * HOLGURA + 2 * PARED_AT              # 27,6 mm
CAJA_ALTO = SUELO_CAJA + GEN_LARGO + 2 * HOLGURA + ENCHUFE + TAPA_CAJA   # 50,1 mm desde la placa separadora
HUECO_CAJA = Y_PLACA - GROSOR_PLACA / 2 - CAJA_FONDO / 2         # 0,4 mm de aire entre la placa y la caja
R_GOTA = 1.0                 # la gota de soldadura ocupa unos 2 mm de diámetro (est.)


def zona_caja(placa):
    """Rectángulo (X0, X1, Y0, Y1) en mm de la CARA DE COMPONENTES, visto desde fuera con la tapa arriba.
    Orientación supuesta: fila 26 abajo, sobre la placa separadora; placa A en y > 0 y placa B en y < 0."""
    x0, x1 = CAJA_X - CAJA_ANCHO / 2, CAJA_X + CAJA_ANCHO / 2
    if placa == "A":     # vista desde fuera (+y): x crece hacia la izquierda
        X0, X1 = ANCHO / 2 - x1, ANCHO / 2 - x0
    else:                # vista desde fuera (-y): x crece hacia la derecha
        X0, X1 = ANCHO / 2 + x0, ANCHO / 2 + x1
    return (max(X0, 0.0), min(X1, ANCHO), ALTO - CAJA_ALTO, ALTO)


def cargar_placas():
    """{'A': [piezas], 'B': [piezas]} como las coloca tools/dibujos.py."""
    D.H = D.ALTO["A"]
    A = D.placa_a()
    D.H = D.ALTO["B"]
    B = D.placa_b()
    D.H = D.ALTO["A"]
    D.comprobar_placas({"A": A, "B": B})
    return {"A": A, "B": B}


def mm(x, y, cara):
    """Agujero (columna x, fila y; empezando en 0) -> (X, Y) en mm sobre la placa, en la vista de la cara pedida."""
    X = MX + PASO * x
    return (ANCHO - X if cara == "soldadura" else X), MY + PASO * y


def vista(X, cara):
    return ANCHO - X if cara == "soldadura" else X


def pines_mm(p):
    """[(X, Y)] de cada patilla en la vista de COMPONENTES."""
    return [mm(x, y, "componentes") for x, y in p.pines()]


def caja_mm(p):
    bx, by, bw, bh = p.caja()
    return (MX + PASO * bx, MY + PASO * by, PASO * bw, PASO * bh)


def pines_en_zona(p, placa):
    X0, X1, Y0, Y1 = zona_caja(placa)
    return [i for i, (X, Y) in enumerate(pines_mm(p)) if X0 - R_GOTA <= X <= X1 + R_GOTA and Y0 - R_GOTA <= Y <= Y1 + R_GOTA]


def pines_en_borde(p):
    """Patillas en las columnas A o V: el corte a 54,8 mm deja su isla de cobre a la mitad."""
    return [i for i, (x, y) in enumerate(p.pines()) if x in (0, D.W - 1)]


def piezas_en_zona(piezas, placa):
    return [p for p in piezas if pines_en_zona(p, placa)]


def nombre_agujero(x, y):
    return D.nombre_agujero(x, y)


def polaridad(p):
    t, r = p.tipo, p.ref
    if t == "CE":
        return "Electrolítico: patilla 1 = + (la larga); patilla 2 = − (franja blanca), a GND"
    if t == "R" and r.startswith("D"):
        if r == "D7":
            return "Sin polaridad (bidireccional P6KE18CA)"
        return "Banda = cátodo K = patilla 1 (extremo de arriba en el dibujo)"
    if t == "R" and r.startswith("FB"):
        return "Sin polaridad (perla de ferrita)"
    if t == "R":
        return "Sin polaridad"
    if t == "C":
        return "Sin polaridad (cerámico)"
    if t == "PF":
        return "Sin polaridad (fusible rearmable)"
    if t == "TO220":
        return "IRF9540N de frente: G, D, S de izquierda a derecha (chapa = D). No confundir con IRF540N"
    if t == "TO92":
        return "BC547B con la cara plana hacia ti: C, B, E de izquierda a derecha"
    if t == "POL3":
        return "Patillas 1, 2, 3 = VIN, GND, VOUT (red del esquema). [PENDIENTE: comprobar con la serigrafía de vuestro módulo]"
    if t == "MT3608":
        return "IN+, IN−, OUT+, OUT− (patillas 1 a 4). Ajustado antes a 12,0 V"
    if t == "ESP32":
        return "Contar desde la antena: fila de abajo 1 a 15, fila de arriba 16 a 30. [PENDIENTE: separación de filas]"
    if t == "RA02":
        return "Ra-02 con adaptador: 8 patillas en fila (patilla 1 a la izquierda en el dibujo). La patilla ANT (9) va al hilo de la antena (W48), no a la placa"
    if t == "ADS":
        return "ADS1115 (0x48). Patillas 1 a 10 en fila, ver redes"
    return ""


def redes_pieza(p):
    s = []
    for i in range(len(p.pines())):
        r = D.PIN_RED.get(f"{p.ref}.{i + 1}")
        s.append(f"{i + 1}:{D.abrev(r) if r else 'NC'}")
    return " ".join(s)


# ----------------------------------------------------------------------------
# Dibujo
# ----------------------------------------------------------------------------
def dibujar_placa(ax, piezas, cara, placa, ox=0.0, oy=0.0, resaltar=None, zona=True, corte=True, redes=True, pt=5.5, ref_pt=None, lw_escala=1.0):
    """Dibuja la placa en mm con la esquina de arriba a la izquierda en (ox, oy).
    resaltar: conjunto de referencias que se dibujan 'normales'; las demás, atenuadas (hoja de montaje)."""
    sold = cara == "soldadura"
    ref_pt = ref_pt or pt
    X = lambda v: ox + vista(v, cara)
    Y = lambda v: oy + v
    # placa
    ax.add_patch(Rectangle((ox, oy), ANCHO, ALTO, fc="#f7f1dc" if not sold else "#efe3b8", ec=NEGRO, lw=0.9 * lw_escala, zorder=1))
    if zona:
        z = zona_caja(placa)
        xa, xb = sorted((X(z[0]), X(z[1])))
        ax.add_patch(Rectangle((xa, Y(z[2])), xb - xa, z[3] - z[2], fc="#ffd9d9", ec="#c62828", lw=1.0 * lw_escala, ls=(0, (4, 2)), hatch="////", zorder=1.5, alpha=0.9))
    # agujeros
    for x in range(D.W):
        for y in range(D.H):
            hx, hy = mm(x, y, cara)
            ax.add_patch(Circle((ox + hx, oy + hy), 0.5, fc="white", ec="#4a3d10", lw=0.35 * lw_escala, zorder=2))
    # letras y números
    for x in range(D.W):
        hx, _ = mm(x, 0, cara)
        rotulo(ax, ox + hx, oy - 1.0, LETRAS[x], pt=6, ha="center", color=GRIS)
        rotulo(ax, ox + hx, oy + ALTO + 3.6, LETRAS[x], pt=6, ha="center", color=GRIS)
    for y in range(D.H):
        _, hy = mm(0, y, cara)
        rotulo(ax, ox - 1.2, oy + hy + 0.9, str(y + 1), pt=6, ha="right", color=GRIS)
        rotulo(ax, ox + ANCHO + 1.2, oy + hy + 0.9, str(y + 1), pt=6, ha="left", color=GRIS)
    # piezas
    modulos = ("ESP32", "RA02", "ADS", "MT3608", "POL3")
    for p in piezas:
        activa = resaltar is None or p.ref in resaltar
        al = 1.0 if activa else 0.28
        bx, by, bw, bh = caja_mm(p)
        xa = X(bx + bw) if sold else X(bx)
        en_zona = bool(pines_en_zona(p, placa)) if zona else False
        col = D.COLOR_GRUPO[p.grupo]
        if sold:
            ax.add_patch(Rectangle((xa, oy + by), bw, bh, fc="none", ec="#777777", lw=0.5 * lw_escala, ls=(0, (3, 2)), zorder=3, alpha=al))
        else:
            ax.add_patch(Rectangle((xa, oy + by), bw, bh, fc=col, ec=NEGRO if activa else "#999999", lw=0.7 * lw_escala, zorder=3, alpha=0.95 if activa else 0.5))
        cx, cy = xa + bw / 2, oy + by + bh / 2
        colt = "#7a1010" if not sold else "#444444"
        if not activa:
            colt = "#aaaaaa"
        if p.tipo in modulos:
            txt = p.ref if sold else f"{p.ref} {NOMBRE_CORTO.get(p.ref, '')}".strip()
            rotulo(ax, cx, cy + 0.7, txt, pt=ref_pt + 2, negrita=True, ha="center", color=colt, zorder=6)
        elif p.tipo == "R":
            rotulo(ax, cx + 0.7, cy, p.ref, pt=ref_pt, negrita=True, ha="center", va="center", rot=90, color=colt, zorder=6)
        elif p.tipo == "CE":
            rotulo(ax, cx, cy + 1.9, p.ref, pt=ref_pt, negrita=True, ha="center", va="center", color=colt, zorder=6)
        elif p.tipo in ("TO220", "TO92"):
            rotulo(ax, cx, oy + by + 0.9, p.ref, pt=ref_pt, negrita=True, ha="center", va="center", color=colt, zorder=6)
        else:
            rotulo(ax, cx, cy, p.ref, pt=ref_pt, negrita=True, ha="center", va="center", color=colt, zorder=6)
        if not sold and activa:
            if p.tipo == "CE":
                ax.add_patch(Circle((cx, oy + by + bh / 2), min(bw, bh) / 2 - 0.1, fc="none", ec="#7a1010", lw=0.5, zorder=3.5))
            if p.tipo == "R" and p.ref.startswith("D") and p.ref != "D7":
                ax.add_patch(Rectangle((xa, oy + by), bw, 0.9, fc=NEGRO, ec="none", zorder=4))
        # patillas
        for i, (px, py) in enumerate(p.pines()):
            hx, hy = mm(px, py, cara)
            red = D.PIN_RED.get(f"{p.ref}.{i + 1}")
            color_pin = D.color_red(red) if sold else "white"
            malo = zona and i in pines_en_zona(p, placa)
            borde = "#c62828" if malo else "#222222"
            ax.add_patch(Circle((ox + hx, oy + hy), 0.62 if sold else 0.55, fc=color_pin, ec=borde, lw=(1.1 if malo else 0.6) * lw_escala, zorder=7, alpha=al))
            eti = _etiqueta_pin(p, i)
            if eti and not sold and activa:
                rotulo(ax, ox + hx, oy + hy + (-1.0 if p.tipo == "CE" else 1.9), eti, pt=pt + 1, negrita=True, ha="center", va="center", color=NEGRO, zorder=8)
            elif eti and sold and activa and p.tipo in ("TO220", "TO92", "CE"):
                rotulo(ax, ox + hx, oy + hy + 1.9, eti, pt=pt, ha="center", va="center", color=NEGRO, zorder=8)
        # nombres de patillas de los módulos y redes
        if activa:
            _etiquetas_modulo(ax, p, cara, ox, oy, redes, pt)
    # corte provisional
    if corte:
        c0 = (ANCHO - CORTE_ANCHO) / 2
        for xx in (c0, ANCHO - c0):
            ax.plot([ox + xx, ox + xx], [oy - 3.0, oy + ALTO + 5.5], color="#c62828", lw=1.0 * lw_escala, ls=(0, (6, 2, 1, 2)), zorder=9)


def _etiqueta_pin(p, i):
    if p.tipo == "TO220":
        return "GDS"[i]
    if p.tipo == "TO92":
        return "CBE"[i]
    if p.tipo == "CE":
        return "+" if i == 0 else "−"
    return None


def _etiquetas_modulo(ax, p, cara, ox, oy, redes, pt):
    sold = cara == "soldadura"
    pin = p.pines()
    mmp = [mm(x, y, cara) for x, y in pin]
    if p.tipo == "ESP32":
        for i in (0, 14, 15, 29):
            hx, hy = mmp[i]
            arriba = i >= 15
            rotulo(ax, ox + hx, oy + hy + (-1.0 if arriba else 1.0) + (0 if not sold else (-2.4 if arriba else 2.4)), str(i + 1), pt=pt + 1.5, negrita=True, ha="center", va="bottom" if arriba else "top", zorder=8)
        bx, by, bw, bh = caja_mm(p)
        xa = ox + (vista(bx + bw, cara) if sold else bx)
        izq, der = (xa + 2.0, xa + bw - 2.0)
        if sold:
            izq, der = der, izq
        rotulo(ax, izq, oy + by + bh / 2, "ANTENA", pt=pt + 1, ha="center", va="center", rot=90, color=GRIS, zorder=5)
        rotulo(ax, der, oy + by + bh / 2, "USB", pt=pt + 1, ha="center", va="center", rot=90, color=GRIS, zorder=5)
        if sold and redes:
            for i in range(30):
                hx, hy = mmp[i]
                red = D.PIN_RED.get(f"U4.{i + 1}")
                arriba = i >= 15
                rotulo(ax, ox + hx, oy + hy + (-1.1 if arriba else 1.1), D.abrev(red), pt=4.2, ha="center", va="bottom" if arriba else "top", rot=90, color=D.color_red(red), zorder=8)
    elif p.tipo in ("RA02", "ADS"):
        for i, (hx, hy) in enumerate(mmp):
            red = D.PIN_RED.get(f"{p.ref}.{i + 1}")
            if sold and redes:
                rotulo(ax, ox + hx, oy + hy - 1.1, D.abrev(red), pt=4.2, ha="center", va="bottom", rot=90, color=D.color_red(red), zorder=8)
            elif i in (0, len(pin) - 1):
                rotulo(ax, ox + hx, oy + hy - 1.1, str(i + 1), pt=pt + 1.5, negrita=True, ha="center", va="bottom", zorder=8)
    elif p.tipo == "MT3608":
        nom = ["IN+", "IN−", "OUT+", "OUT−"]
        for i, (hx, hy) in enumerate(mmp):
            red = D.PIN_RED.get(f"{p.ref}.{i + 1}")
            t = nom[i] if not sold else D.abrev(red)
            arriba = pin[i][1] == min(q[1] for q in pin)
            rotulo(ax, ox + hx, oy + hy + (-1.0 if arriba else 1.0), t, pt=pt + 0.5, ha="center", va="bottom" if arriba else "top", color=NEGRO if not sold else D.color_red(red), zorder=8)
    elif p.tipo == "POL3":
        for i, (hx, hy) in enumerate(mmp):
            red = D.PIN_RED.get(f"{p.ref}.{i + 1}")
            t = str(i + 1) if not sold else D.abrev(red)
            rotulo(ax, ox + hx, oy + hy + 1.0, t, pt=pt + 0.5, ha="center", va="top", color=NEGRO if not sold else D.color_red(red), zorder=8)


def regla(ax, x, y, largo=50.0, pt=7):
    """Regla de 50 mm con marcas cada milímetro (la raya de 0 a `largo` mide exactamente `largo` mm)."""
    ax.plot([x, x + largo], [y, y], color=NEGRO, lw=0.8, solid_capstyle="butt", zorder=10)
    for i in range(int(largo) + 1):
        h = 3.0 if i % 10 == 0 else (2.0 if i % 5 == 0 else 1.0)
        ax.plot([x + i, x + i], [y, y - h], color=NEGRO, lw=0.5 if i % 5 else 0.8, solid_capstyle="butt", zorder=10)
        if i % 10 == 0:
            rotulo(ax, x + i, y + 3.6, str(i), pt=pt, ha="center", va="top")
    rotulo(ax, x + largo + 2.0, y + 1.0, "mm", pt=pt, va="center")


def barra_regla(ax, y, ancho_pagina=210.0):
    """Regla de 50 mm + aviso de escala."""
    regla(ax, 20.0, y)
    texto(ax, 86.0, y - 5.0, "**Regla de 50 mm.** Mídela con una regla al imprimir. Si no mide 50,0 mm, el PDF se ha escalado: imprime al **100 % (tamaño real)**, nunca «ajustar a la página».", 104.0, pt=8.5)


# ----------------------------------------------------------------------------
# Hojas del PDF
# ----------------------------------------------------------------------------
NOMBRE_CORTO = {"U4": "ESP32", "U5": "Ra-02", "U3": "MT3608", "U7": "ADS1115", "U2": "5 V"}


def encabezado(ax, titulo, subtitulo, color="#1565c0"):
    caja(ax, 0, 0, ax.ancho, 22.0, fc=color, ec="none")
    rotulo(ax, 12.0, 11.5, titulo, pt=17, color="white", negrita=True)
    rotulo(ax, 12.0, 18.0, subtitulo, pt=9.5, color="white")
    rotulo(ax, ax.ancho - 12.0, 11.5, "Newton_CanSat", pt=10, color="white", ha="right", negrita=True)


def pie(ax, pag, total, extra=""):
    rotulo(ax, 12.0, ax.alto - 8.0, f"Generado por tools/imprimir_placas.py desde tools/dibujos.py y docs/tabla-de-pines.md. {extra}".strip(), pt=6.5, color=GRIS)
    rotulo(ax, ax.ancho - 12.0, ax.alto - 8.0, f"Página {pag} de {total}", pt=7, color=GRIS, ha="right")


def hoja_leeme(piezas_por_placa, total):
    fig, ax = nueva_pagina()
    encabezado(ax, "Plantillas de las placas perforadas A y B", "Tamaño real (1:1) · caras de componentes y de soldadura · polaridad y avisos")
    y = 30.0
    y = texto(ax, 12, y, "**Para qué sirven.** Se imprimen al 100 %, se ponen encima de la placa perforada real y se comprueba que cada pieza cabe en su sitio **antes de soldar o de cortar**. Cada placa tiene 22 × 26 agujeros a 2,54 mm (letras A a V, números 1 a 26) en una hoja de 57 × 67 mm.", 186, pt=10.5)
    y += 3
    y = texto(ax, 12, y, "**Cómo imprimir.** Tamaño real, 100 %, sin «ajustar a la página» ni márgenes automáticos. Comprueba con una regla que la raya de 50 mm de cada hoja de dibujo mide 50,0 mm y que 10 agujeros seguidos miden 25,4 mm. Si no, la escala está mal y la plantilla no vale.", 186, pt=10.5)
    y += 4
    rotulo(ax, 12, y + 4, "Qué es cada cosa", pt=12, negrita=True)
    y += 7
    filas = [["Dibujo", "Qué significa"],
             ["Rectángulo de color", "Cuerpo de la pieza, con su referencia (R12, C7, U4...). Los colores agrupan por función, como en la guía."],
             ["Círculo blanco / punto de color", "Cara de componentes: agujero donde entra la patilla. Cara de soldadura: el color es la red a la que va esa patilla (negro = GND, rojo = 5 V, naranja = 3,3 V...)."],
             ["+ − · banda negra K · G D S · C B E", "Polaridad y orden de las patillas. Se comprueban con el apartado 2 de la guía **antes** de soldar."],
             ["Línea roja de rayas y puntos", "**PROVISIONAL: no cortar todavía.** Recorte a unos 54,8 mm de ancho (decidido), solo después de medir el generador real."],
             ["Zona roja rayada", "Frente a la caja de alta tensión: entre la placa y la caja quedan **0,4 mm** (calculado). No puede haber soldaduras ni patillas. Un círculo rojo grueso es una patilla dentro de la zona."]]
    y = tabla(ax, 12, y, filas, [48, 138], pt=9) + 5
    rotulo(ax, 12, y + 4, "Lo que es medido, calculado y supuesto", pt=12, negrita=True)
    y += 7
    sup = [
        "**Medido:** nada. No hay nada comprado ni medido todavía.",
        "**Calculado:** 22 × 26 agujeros a 2,54 mm (guía, apartado 3); 0,4 mm de aire = 15 − 1,6/2 − 27,6/2 con la caja de alta tensión de 31,6 × 27,6 mm (25 × 21 mm del generador + 2 × 0,3 mm de holgura + 2 × 3 mm de pared; mecanica/cansat_piezas.fs, valores por defecto) y el alto de la caja, 50,1 mm sobre la placa separadora.",
        "**Supuesto:** el generador mide 42 × 25 × 21 mm (anuncio del vendedor, **sin medir**); la placa mide 57 × 67 mm con los agujeros centrados; la gota de soldadura ocupa 2 mm; las medidas de ESP32, Ra-02, ADS1115, MT3608 y Pololu son estimaciones (guía, apartado 3).",
        "**Orientación supuesta:** el dibujo de componentes se ve desde fuera del CanSat, con la tapa arriba y la fila 26 abajo, sobre la placa separadora. La placa A está en y = +15 mm y la B en y = −15 mm (mecanica/README.md); por eso la zona de la caja cae a la derecha en A y a la izquierda en B. **[PENDIENTE: confirmar cómo se meten en las ranuras. Si se giran, la zona cambia de sitio.]**",
        "**Decidido:** placas a 15 mm del centro y recortadas a unos 54,8 mm. **[PENDIENTE: medir el generador real antes de cortar.]** A 54,8 mm el borde queda a 0,73 mm del centro de los agujeros de las columnas A y V: la isla de cobre se queda a la mitad (se avisa en cada tabla).",
    ]
    for s in sup:
        y = texto(ax, 14, y, "• " + s, 184, pt=9.5) + 1.2
    y += 3
    na = len(piezas_por_placa["A"])
    nb = len(piezas_por_placa["B"])
    za = piezas_en_zona(piezas_por_placa["A"], "A")
    zb = piezas_en_zona(piezas_por_placa["B"], "B")
    aviso_txt = (f"**AVISO. Hay piezas con patillas en la zona de la caja de alta tensión** (con la orientación supuesta): {len(za)} de {na} en la placa A ({', '.join(sorted(p.ref for p in za))}) y {len(zb)} de {nb} en la placa B ({', '.join(sorted(p.ref for p in zb))}). Solo caben 0,4 mm de aire y una soldadura abulta más. La propuesta de distribución de la guía no sirve así: hay que **moverlas o decidir otra cosa** (el equipo, con el mentor). Esta hoja no lo resuelve.")
    hh = alto_texto(aviso_txt, 180, 9.5) + 4
    caja(ax, 12, y, 186, hh, fc="#fff3f3", ec=ROJO, lw=1.2)
    texto(ax, 15, y + 2, aviso_txt, 180, pt=9.5, color=ROJO)
    pie(ax, 1, total)
    return fig


def hoja_dibujo(placa, cara, piezas, pag, total):
    fig, ax = nueva_pagina()
    sold = cara == "soldadura"
    nombre = {"A": "control y radio", "B": "alimentación y medida"}[placa]
    encabezado(ax, f"Placa {placa} · {'cara de SOLDADURA (en espejo)' if sold else 'cara de COMPONENTES'}", f"{nombre} · tamaño real 1:1 · imprimir al 100 %", "#6a1b9a" if sold else "#1565c0")
    ox, oy = 14.0, 40.0
    dibujar_placa(ax, piezas, cara, placa, ox, oy)
    rotulo(ax, ox, oy - 8.5, "Vista desde fuera del CanSat, tapa arriba." if not sold else "Letras y números al revés que en la otra cara. Los puntos de color dicen a qué red va cada patilla.", pt=8, color=GRIS)
    # columna derecha: notas
    x2, w2 = 88.0, 112.0
    y = 33.0
    rotulo(ax, x2, y + 3, "Cómo se lee", pt=11, negrita=True)
    y += 6
    if not sold:
        notas = ["Cada rectángulo es una pieza con su referencia. La pieza va por este lado; las patillas salen por el otro.",
                 "**+ / −**: electrolítico (+ = patilla larga). **Banda negra**: cátodo K del diodo.",
                 "**G D S**: IRF9540N de frente. **C B E**: BC547B con la cara plana hacia ti.",
                 "El número de patilla del ESP32 se cuenta desde la antena."]
    else:
        notas = ["Es la cara por donde se suelda (la que mira al centro del CanSat). Está en **espejo**: la columna A queda a la derecha.",
                 "El color de cada punto es su red: negro GND, rojo 5 V, naranja 3,3 V, magenta 12 V, marrón batería, verde 1,65 V, violeta alta tensión, azul señales.",
                 "Los módulos llevan el nombre de la red sobre cada patilla."]
    for s in notas:
        y = texto(ax, x2, y, "• " + s, w2, pt=8.5) + 1.0
    y += 3
    rotulo(ax, x2, y + 3, "Avisos de esta placa", pt=11, negrita=True, color=ROJO)
    y += 6
    X0, X1, Y0, Y1 = zona_caja(placa)
    zon = sorted(p.ref for p in piezas_en_zona(piezas, placa))
    bor = sorted(p.ref for p in piezas if pines_en_borde(p))
    corte = f"{CORTE_ANCHO:.1f}".replace(".", ",")
    hueco = f"{HUECO_CAJA:.1f}".replace(".", ",")
    avisos = [
        f"**Línea roja de rayas y puntos: PROVISIONAL, no cortar todavía.** Recorte a {corte} mm solo después de medir el generador real.",
        f"**Zona rayada frente a la caja de alta tensión** (columnas {_cols(placa, X0, X1)}, filas {_filas(Y0)} a 26): quedan **{hueco} mm** de aire (calculado). Ahí no puede haber soldaduras.",
        ("**Caen en la zona:** " + ", ".join(zon) + ".") if zon else "**Ninguna pieza cae en la zona.**",
        "Con el corte, las columnas A y V quedan con el borde a 0,73 mm del centro del agujero (isla recortada): " + (", ".join(bor) if bor else "ninguna pieza las usa") + ".",
    ]
    for s in avisos:
        y = texto(ax, x2, y, "• " + s, w2, pt=8.5, color=ROJO if s.startswith("**Caen") else NEGRO) + 1.0
    barra_regla(ax, oy + ALTO + 22.0)
    # leyenda de grupos o de redes
    yl = oy + ALTO + 36.0
    rotulo(ax, 14, yl, "Grupos de piezas (color del rectángulo)" if not sold else "Colores de las patillas (por red)", pt=9.5, negrita=True)
    yl += 3.0
    if not sold:
        cx = 14.0
        for g in D.COLOR_GRUPO:
            if any(p.grupo == g for p in piezas):
                caja(ax, cx, yl, 6.0, 4.0, fc=D.COLOR_GRUPO[g], ec=NEGRO, lw=0.5)
                rotulo(ax, cx + 7.5, yl + 3.2, D.NOMBRE_GRUPO[g], pt=8)
                yl += 6.0
    else:
        cols = [("GND", "#111111"), ("+3V3", "#e69500"), ("+5V", "#d62728"), ("+12V / generador", "#c2185b"), ("batería (VBAT, BAT_*)", "#8c564b"), ("VBIAS 1,65 V", "#2ca02c"), ("zona de alta tensión", "#7b2cbf"), ("otras señales", "#1f77b4")]
        for i, (n, c) in enumerate(cols):
            xx = 14.0 + (i % 2) * 70.0
            yy = yl + (i // 2) * 6.0
            ax.add_patch(Circle((xx + 2.0, yy + 2.0), 1.6, fc=c, ec=NEGRO, lw=0.5))
            rotulo(ax, xx + 6.0, yy + 3.2, n, pt=8)
    pie(ax, pag, total, "Posiciones: Apéndice A de la guía de montaje.")
    return fig


def _cols(placa, X0, X1):
    a = max(0, int((X0 - MX) / PASO + 0.5))
    b = min(D.W - 1, int((X1 - MX) / PASO))
    return f"{LETRAS[a]} a {LETRAS[b]}"


def _filas(Y0):
    return int((Y0 - MY) / PASO) + 2


def hojas_tabla(placa, piezas, pag0, total):
    """Tabla de piezas: referencia, valor, agujeros, polaridad, redes y avisos."""
    orden = lambda p: [int(t) if t.isdigit() else t for t in __import__("re").split(r"(\d+)", p.ref)]
    filas_pieza = []
    for p in sorted(piezas, key=orden):
        agujeros = ", ".join(nombre_agujero(*q) for q in p.pines())
        if p.tipo == "ESP32":
            pin = p.pines()
            agujeros = f"abajo (1 a 15): {nombre_agujero(*pin[0])} a {nombre_agujero(*pin[14])}; arriba (16 a 30): {nombre_agujero(*pin[15])} a {nombre_agujero(*pin[29])}"
        av = []
        if pines_en_zona(p, placa):
            av.append("⚠ patilla en la zona de la caja")
        if pines_en_borde(p):
            av.append("borde A/V")
        redes = redes_pieza(p)
        filas_pieza.append([p.ref, D.VALORES.get(p.ref, ""), agujeros, polaridad(p), redes, "; ".join(av)])
    cab = ["Ref.", "Valor", "Agujeros (patilla 1, 2, 3...)", "Polaridad / patillas", "Red de cada patilla", "Avisos"]
    anchos = [11, 21, 33, 52, 41, 28]
    paginas = []
    i = 0
    pagina = pag0
    while i < len(filas_pieza):
        fig, ax = nueva_pagina()
        encabezado(ax, f"Placa {placa} · tabla de piezas", "Referencia, valor, agujero de cada patilla, polaridad, red y avisos", "#2e7d32")
        y = 28.0
        grupo = [cab]
        colores = {}
        h = alto_tabla([cab], anchos, 7.2)
        while i < len(filas_pieza):
            h2 = alto_tabla([filas_pieza[i]], anchos, 7.2)
            if y + h + h2 > ax.alto - 16.0:
                break
            h += h2
            if "⚠" in filas_pieza[i][5]:
                colores[len(grupo)] = "#ffe3e3"
            grupo.append(filas_pieza[i])
            i += 1
        tabla(ax, 8.0, y, grupo, anchos, pt=7.2, colores=colores)
        pie(ax, pagina, total)
        paginas.append(fig)
        pagina += 1
    return paginas


def piezas_fuera_de_placas():
    """Referencias de la tabla de pines que no van en A ni en B, con dónde van."""
    return {
        "BT1": "Batería 18650, de pie en su alojamiento (contactos de muelle y lámina; no se suelda a la celda)",
        "U1": "Placa de protección 1S, en su soporte",
        "S1": "Interruptor general, en la tapa superior",
        "S2": "Interruptor de radio, en la tapa superior",
        "J1": "Tapón de armado: cabecera de 2 pines con puente, accesible desde fuera",
        "D2": "LED rojo ARMADO, en la tapa superior",
        "D3": "LED ámbar GENERADOR, en la tapa superior",
        "D10": "LED verde de estado, en la tapa superior",
        "BZ1": "Zumbador activo de 5 V, colgado de la tapa",
        "U6": "BME280 en su soporte, con entrada de aire y lejos del elevador",
        "U8": "Lector microSD en su soporte, con acceso a la tarjeta",
        "U9": "GPS BN-220 bajo la tapa, con vista al cielo",
        "U10": "Generador de alta tensión, de pie en la caja de alta tensión. SE CONECTA EL ÚLTIMO",
        "R30": "Resistencia de 1 GΩ, dentro de la caja de alta tensión",
        "R31": "Resistencia de 1 GΩ, dentro de la caja de alta tensión",
        "R33": "Resistencia de 330 kΩ VR37, dentro de la caja de alta tensión",
        "R34": "Resistencia de 330 kΩ VR37, dentro de la caja de alta tensión",
        "R35": "Resistencia de 330 kΩ VR37, dentro de la caja de alta tensión",
        "X1": "Hilo de nicrom y anillo de aluminio del propulsor, en el conducto",
        "AE1": "Antena: hilo flexible de 165 mm sujeto a una cuerda del paracaídas",
    }


def hoja_fuera(piezas_por_placa, pag, total):
    fig, ax = nueva_pagina()
    encabezado(ax, "Piezas que NO van en las placas", "Van sueltas en el cuerpo, la tapa o la caja de alta tensión (guía, apartado 0 y 11)", "#ef6c00")
    fuera = piezas_fuera_de_placas()
    filas = [["Ref.", "Valor", "Dónde va"]]
    for ref, donde in fuera.items():
        filas.append([ref, D.VALORES.get(ref, ""), donde])
    y = tabla(ax, 12, 30, filas, [16, 44, 126], pt=9) + 5
    texto(ax, 12, y, "Los cables que las unen a las placas están en las etiquetas (etiquetas-cables.pdf) y en la guía, apartado 5. Las piezas impresas **todavía no existen**: las medidas de sus soportes son provisionales (mecanica/README.md).", 186, pt=9.5)
    pie(ax, pag, total)
    return fig


def referencias_en_plantillas():
    """Todas las referencias que aparecen en el PDF: las de las placas y las de 'fuera'."""
    pl = cargar_placas()
    return {"A": {p.ref for p in pl["A"]}, "B": {p.ref for p in pl["B"]}, "fuera": set(piezas_fuera_de_placas())}


def generar():
    pl = cargar_placas()
    ta = len(hojas_tabla("A", pl["A"], 0, 0))
    tb = len(hojas_tabla("B", pl["B"], 0, 0))
    total = 1 + 2 + ta + 2 + tb + 1
    figuras = [hoja_leeme(pl, total),
               hoja_dibujo("A", "componentes", pl["A"], 2, total),
               hoja_dibujo("A", "soldadura", pl["A"], 3, total)]
    figuras += hojas_tabla("A", pl["A"], 4, total)
    pag = 4 + ta
    figuras.append(hoja_dibujo("B", "componentes", pl["B"], pag, total))
    figuras.append(hoja_dibujo("B", "soldadura", pl["B"], pag + 1, total))
    figuras += hojas_tabla("B", pl["B"], pag + 2, total)
    figuras.append(hoja_fuera(pl, total, total))
    assert len(figuras) == total
    return figuras


def main():
    figs = generar()
    ruta = guardar_pdf(SALIDA / "plantillas-placas-1a1.pdf", figs, "Plantillas 1:1 de las placas perforadas A y B (CanSat Newton_CanSat)", "Plantillas de montaje")
    print("Escrito", ruta, f"({len(figs)} páginas)")


if __name__ == "__main__":
    main()
