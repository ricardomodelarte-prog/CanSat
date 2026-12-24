# -*- coding: utf-8 -*-
"""Genera documentos/presentacion-cansat.pptx y documentos/guion-presentacion.md. Mismo estilo que charla-eso.pptx.

Uso: python tools/difusion/presentacion_jurado.py
OJO: escribe el .pptx desde cero. Si ya lo habeis cambiado a mano, usad solo colocar_imagenes.py.
"""
import math
import sys
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_TICK_LABEL_POSITION, XL_TICK_MARK
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import colocar_imagenes  # noqa: E402
import estilo as S  # noqa: E402
import presentacion_guion as G  # noqa: E402

C, DER = PP_ALIGN.CENTER, PP_ALIGN.RIGHT
rgb = RGBColor.from_string
prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
SOLO_TITULO = prs.slide_layouts[5]


def forma(sl, x, y, w, h, fill, line=None, shape=MSO_SHAPE.RECTANGLE, grosor=1.25, raya=False):
    s = sl.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill:
        s.fill.solid()
        s.fill.fore_color.rgb = rgb(fill)
    else:
        s.fill.background()
    if line:
        s.line.color.rgb = rgb(line)
        s.line.width = Pt(grosor)
        if raya:
            s.line.dash_style = MSO_LINE.DASH
    else:
        s.line.fill.background()
    s.shadow.inherit = False
    return s


def escribir(tf, lineas, size, color, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tf.word_wrap, tf.vertical_anchor = True, anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    for i, l in enumerate([lineas] if isinstance(lineas, (str, tuple)) else lineas):
        t, o = l if isinstance(l, tuple) else (l, {})
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment, p.space_after = align, Pt(6)
        r = p.add_run()
        r.text = t
        r.font.name, r.font.size, r.font.bold = S.FUENTE, Pt(o.get("size", size)), o.get("bold", bold)
        r.font.color.rgb = rgb(o.get("color", color))


def texto(sl, x, y, w, h, lineas, size=24, color=S.TEXTO, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    escribir(tb.text_frame, lineas, size, color, bold, align, anchor)
    return tb


def linea(sl, x1, y1, x2, y2, color, grosor=2):
    c = sl.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(grosor)


def nueva(oscura=False):
    """Diapositiva con el titulo, el pie y las notas del guion."""
    n = len(prs.slides) + 1
    d = G.D[n - 1]
    sl = prs.slides.add_slide(SOLO_TITULO)
    sl.background.fill.solid()
    sl.background.fill.fore_color.rgb = rgb(S.MARINO if oscura else S.CLARO)
    t = sl.shapes.title
    if not oscura:
        forma(sl, 0, 0, 0.28, 7.5, S.MARINO)
        forma(sl, 0.28, 0, 0.07, 7.5, S.NARANJA)
        t.left, t.top, t.width, t.height = (Inches(v) for v in (0.75, 0.38, 11.9, 1.0))
        escribir(t.text_frame, d["t"], 38, S.MARINO, True, anchor=MSO_ANCHOR.MIDDLE)
        texto(sl, 0.75, 7.0, 9, 0.35, S.PIE, 12, S.GRIS)
        texto(sl, 11.6, 7.0, 1.2, 0.35, f"{n} / {len(G.D)}", 12, S.GRIS, align=DER)
    notas = [f"{d['q'].upper()} · {G.seg(d)} s (versión de 5 min: {G.seg(d, True)} s)", f"SEÑALA: {d['s']}", ""]
    notas += list(G.parrafos(d))
    if d["f"]:
        notas += ["", f"PASO: «{d['f']}»"]
    sl.notes_slide.notes_text_frame.text = "\n".join(notas)
    return sl


def hueco(sl, x, y, w, h, nombre, alt):
    s = forma(sl, x, y, w, h, S.BLANCO, S.NARANJA, raya=True, grosor=2)
    escribir(s.text_frame, f"[PENDIENTE: imagen mecanica/render/imagenes/{nombre}]", 20, S.NARANJA, True, C, MSO_ANCHOR.MIDDLE)
    s.name = "IMAGEN " + nombre
    s._element._nvXxPr.cNvPr.set("descr", alt)


def pendiente(sl, x, y, w, h, ejey, ejex, que):
    """Ejes vacios: el hueco de una grafica que todavia no existe."""
    forma(sl, x, y, w, h, S.BLANCO, S.NARANJA, raya=True, grosor=2)
    linea(sl, x + 0.75, y + 0.6, x + 0.75, y + h - 0.75, S.GRIS)
    linea(sl, x + 0.75, y + h - 0.75, x + w - 0.3, y + h - 0.75, S.GRIS)
    texto(sl, x + 0.2, y + 0.08, w - 0.4, 0.45, ejey, 18, S.GRIS)
    texto(sl, x + 0.3, y + h - 0.65, w - 0.6, 0.45, ejex, 18, S.GRIS, align=DER)
    texto(sl, x + 0.95, y + 0.9, w - 1.35, h - 1.95, f"[PENDIENTE: {que}]", 22, S.NARANJA, True, C, MSO_ANCHOR.MIDDLE)


def barras(sl, x, y, w, h, cats, vals, colores, formato, maximo, tam=20):
    cd = CategoryChartData()
    cd.categories = cats
    cd.add_series("Valor", vals)
    ch = sl.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(x), Inches(y), Inches(w), Inches(h), cd).chart
    ch.has_legend = ch.has_title = False
    ch.font.name, ch.font.size = S.FUENTE, Pt(tam)
    ch.font.color.rgb = rgb(S.TEXTO)
    ch.value_axis.tick_label_position = XL_TICK_LABEL_POSITION.NONE
    ch.value_axis.major_tick_mark = XL_TICK_MARK.NONE
    ch.value_axis.format.line.fill.background()
    ch.value_axis.visible = ch.value_axis.has_major_gridlines = False
    ch.value_axis.minimum_scale, ch.value_axis.maximum_scale = 0, maximo
    ch.category_axis.format.line.color.rgb = rgb(S.GRIS)
    pl = ch.plots[0]
    pl.gap_width, pl.has_data_labels = 55, True
    dl = pl.data_labels
    dl.number_format, dl.number_format_is_linked, dl.position = formato, False, XL_LABEL_POSITION.OUTSIDE_END
    dl.font.size, dl.font.bold, dl.font.name = Pt(28), True, S.FUENTE
    for i, c in enumerate(colores):
        f = pl.series[0].points[i].format.fill
        f.solid()
        f.fore_color.rgb = rgb(c)
    if formato == "0.0":
        # Etiquetas escritas a mano para que los decimales salgan con coma en cualquier ordenador
        for i, v in enumerate(vals):
            e = pl.series[0].points[i].data_label
            e.position = XL_LABEL_POSITION.OUTSIDE_END
            p = e.text_frame.paragraphs[0]
            r = p.add_run()
            r.text = ("%.1f" % v).replace(".", ",")
            r.font.size, r.font.bold, r.font.name = Pt(28), True, S.FUENTE
            r.font.color.rgb = rgb(S.TEXTO)


def paracaidas(sl, x, y, k=1.0):
    """Dibujo del CanSat con paracaidas; x, y es la esquina y k la escala (3,4 x 5,7 a escala 1)."""
    base, r = y + 1.7 * k, 1.7 * k
    pts = [(x + r - r * math.cos(math.pi * i / 40), base - r * math.sin(math.pi * i / 40)) for i in range(41)]
    fb = sl.shapes.build_freeform(Inches(pts[0][0]), Inches(pts[0][1]), 1.0)
    fb.add_line_segments([(Inches(a), Inches(b)) for a, b in pts[1:]], close=True)
    s = fb.convert_to_shape()
    s.fill.solid()
    s.fill.fore_color.rgb = rgb(S.NARANJA)
    s.line.fill.background()
    s.shadow.inherit = False
    for i in range(5):
        linea(sl, x + 0.85 * i * k, base, x + 1.7 * k, y + 3.8 * k, S.GRIS)
    forma(sl, x + 1.2 * k, y + 3.8 * k, 1.0 * k, 1.9 * k, "DCE3EB", S.GRIS)
    forma(sl, x + 1.2 * k, y + 4.15 * k, 1.0 * k, 0.25 * k, S.NARANJA)


# 1. Portada
sl = nueva(True)
t = sl.shapes.title
t.left, t.top, t.width, t.height = (Inches(v) for v in (0.8, 1.2, 7.7, 2.5))
escribir(t.text_frame, G.D[0]["t"], 46, S.BLANCO, True, anchor=MSO_ANCHOR.MIDDLE)
texto(sl, 0.8, 4.0, 7.2, 0.7, "Un CanSat con un propulsor iónico", 28, "C9D6E6")
texto(sl, 0.8, 5.6, 7.4, 1.0, ["Equipo Newton_CanSat", ("IES Isaac Newton · Madrid · CanSat Spain 2026-2027", dict(size=20, bold=False, color="C9D6E6"))], 26, S.BLANCO, True)
paracaidas(sl, 9.0, 0.9)

# 2. Dos misiones
sl = nueva()
paracaidas(sl, 1.0, 1.75, 0.85)
for y, col, a, b in ((1.8, S.VERDE, "1. Medir el aire", "Temperatura y presión, por radio cada segundo"),
                     (4.35, S.NARANJA, "2. Probar un propulsor iónico", "Se enciende y se apaga mientras cae")):
    forma(sl, 5.0, y, 7.7, 2.25, S.BLANCO, S.LINEA)
    texto(sl, 5.3, y + 0.25, 7.2, 0.8, a, 34, col, True)
    texto(sl, 5.3, y + 1.15, 7.2, 0.8, b, 24)

# 3. Propulsor
sl = nueva()
hueco(sl, 0.8, 1.6, 9.0, 5.06, "05-propulsor.png", "Propulsor en 3D: el hilo va en el soporte verde, encima del anillo de aluminio")
for y, a, b, col in ((1.75, "Hilo", "carga el aire", S.NARANJA), (3.45, "Iones", "bajan y empujan el aire", S.VERDE), (5.15, "Anillo", "los atrae", S.AZUL)):
    texto(sl, 10.05, y, 2.8, 1.3, [(a, dict(size=32, bold=True, color=col)), b], 22)

# 4. Hipotesis
sl = nueva()
barras(sl, 0.8, 1.6, 7.6, 5.2, ["100 m", "500 m", "1.000 m", "Campana"], (0.01, 0.05, 0.09, 0.15), [S.AZUL] * 3 + [S.NARANJA], '0" "%', 0.18)
texto(sl, 8.8, 1.8, 4.0, 1.7, [("T / I = d / μ", dict(size=40, bold=True, color=S.AZUL)), ("empuje / corriente = separación / movilidad", dict(size=18, color=S.GRIS))])
texto(sl, 8.8, 3.75, 4.0, 1.3, "Cuánto debería bajar T / I", 26, S.MARINO, True)
texto(sl, 8.8, 5.2, 4.0, 1.2, "Cálculo, no resultado", 26, S.NARANJA, True)

# 5. Dentro
sl = nueva()
hueco(sl, 0.8, 1.6, 9.0, 5.06, "02b-corte.png", "Corte del CanSat en 3D: propulsor abajo, batería y placas arriba. Diseño elegido, sin fabricar ni medir")
for y, a, b in ((1.7, "66 × 115 mm", "tamaño máximo"), (3.2, "322 g", "masa calculada, sin pesar"), (4.7, "350 g", "masa máxima")):
    texto(sl, 10.0, y, 2.95, 1.2, [(a, dict(size=30, bold=True, color=S.AZUL)), b], 20)
texto(sl, 10.0, 5.95, 2.95, 0.8, [("PCB v1.2 de 1,0 mm", dict(size=20, bold=True, color=S.NARANJA)), ("sin fabricar ni medir", dict(size=18, color=S.NARANJA))])

# 6. Problema
sl = nueva()
hueco(sl, 0.8, 1.6, 6.4, 5.15, "01-exterior.png", "El CanSat por fuera, en 3D: un fusible y dos transistores atraviesan la pared porque no caben")
for x, a, b, col in ((7.6, "57 mm", "medía la placa", S.NARANJA), (10.3, "55 mm", "había de hueco", S.AZUL)):
    forma(sl, x, 1.75, 2.45, 2.0, S.BLANCO, S.LINEA)
    texto(sl, x + 0.05, 1.95, 2.35, 1.6, [(a, dict(size=40, bold=True, color=col)), b], 20, align=C)
texto(sl, 7.6, 4.1, 5.2, 1.6, [("Solución: dos PCB", dict(size=30, bold=True, color=S.MARINO)), "Placas a medida de 50,8 mm. En el modelo ya no choca nada"], 24)
texto(sl, 7.6, 5.85, 5.2, 0.9, "[PENDIENTE: medir las piezas y foto del montaje]", 20, S.NARANJA, True)

# 7. Paracaidas
sl = nueva()
paracaidas(sl, 2.3, 1.7, 0.86)
f = forma(sl, 6.0, 1.8, 0.7, 2.1, S.VERDE, shape=MSO_SHAPE.UP_ARROW)
f = forma(sl, 6.0, 4.3, 0.7, 2.1, S.AZUL, shape=MSO_SHAPE.DOWN_ARROW)
texto(sl, 6.8, 2.3, 1.9, 1.0, "Freno del aire", 24, S.VERDE, True)
texto(sl, 6.8, 5.1, 1.9, 0.6, "Peso", 24, S.AZUL, True)
for y, a, b in ((1.8, "9 m/s", "velocidad buscada"), (4.35, "32,6 cm", "paracaídas acabado (34,6 al cortar)")):
    forma(sl, 9.0, y, 3.7, 2.2, S.BLANCO, S.LINEA)
    texto(sl, 9.1, y + 0.25, 3.5, 1.8, [(a, dict(size=48, bold=True, color=S.NARANJA)), b], 22, align=C)

# 8. Enganche
sl = nueva()
barras(sl, 0.8, 1.6, 7.6, 5.2, ["Solo la tapa", "Con varillas", "Objetivo"], (1.5, 5.4, 4.0), [S.NARANJA, S.VERDE, "A9B4BF"], "0.0", 6.2)
texto(sl, 8.8, 1.8, 4.0, 1.5, [("50 N", dict(size=48, bold=True, color=S.AZUL)), "como colgarle 5 kg"], 24)
texto(sl, 8.8, 3.8, 4.0, 1.3, "Cuántas veces aguanta lo que le pedimos", 24, S.MARINO, True)
texto(sl, 8.8, 5.4, 4.0, 1.2, ["Es un cálculo", ("[PENDIENTE: ensayo con 5,1 kg]", dict(size=20))], 26, S.NARANJA, True)

# 9. Programa
sl = nueva()
for i, (a, b) in enumerate((("Espera", "en el suelo"), ("Ascenso", "la presión baja"), ("Descenso", "la presión sube"), ("Aterrizado", "zumbador"))):
    x, on = 0.8 + 3.08 * i, i == 2
    s = forma(sl, x, 2.0, 2.5, 1.9, S.NARANJA if on else S.BLANCO, None if on else S.LINEA, MSO_SHAPE.ROUNDED_RECTANGLE)
    texto(sl, x, 2.35, 2.5, 1.3, [(a, dict(size=28, bold=True, color=S.MARINO)), (b, dict(color=S.MARINO))], 20, align=C)
    if i < 3:
        forma(sl, x + 2.58, 2.75, 0.42, 0.4, S.GRIS, shape=MSO_SHAPE.RIGHT_ARROW)
texto(sl, 5.81, 4.0, 4.8, 0.5, "Solo aquí funciona el propulsor", 20, S.GRIS, True, C)
for x, a, b, col in ((0.8, "1 vez por segundo", "por radio", S.VERDE), (6.95, "50 veces por segundo", "en la tarjeta", S.AZUL)):
    forma(sl, x, 4.85, 5.75, 1.75, S.BLANCO, S.LINEA)
    texto(sl, x + 0.1, 5.0, 5.55, 1.4, [(a, dict(size=34, bold=True, color=col)), b], 24, align=C)

# 10 y 11. Resultados
sl = nueva()
pendiente(sl, 0.8, 1.7, 5.8, 5.0, "Altura (m)", "Tiempo (s)", "gráfica de altura y tiempo; Mikel; tras el vuelo")
pendiente(sl, 6.9, 1.7, 5.8, 5.0, "Altura (m)", "Temperatura (°C)", "gráfica de temperatura y altura; Mikel; tras el vuelo")
sl = nueva()
pendiente(sl, 0.8, 1.7, 7.4, 5.0, "T / I, dividido entre su valor inicial", "Densidad, dividida entre su valor inicial", "puntos medidos en la campana, con barras de error; Agustín; ensayo P6")
for y, a, b, col in ((1.7, "Se cumple", "si los puntos siguen la recta, dentro del error", S.VERDE), (4.3, "No se cumple", "si se separan más que el error", S.NARANJA)):
    forma(sl, 8.5, y, 4.2, 2.4, S.BLANCO, S.LINEA)
    texto(sl, 8.7, y + 0.25, 3.85, 1.9, [(a, dict(size=32, bold=True, color=col)), b], 22)

# 12. Dinero
sl = nueva()
ANCHO = 11.9
forma(sl, 0.8, 2.2, ANCHO, 1.3, S.BLANCO, S.GRIS)
s = forma(sl, 0.8, 2.2, ANCHO * 395.84 / 500, 1.3, S.NARANJA)
escribir(s.text_frame, "395,84 €", 36, S.MARINO, True, C, MSO_ANCHOR.MIDDLE)
texto(sl, 0.8 + ANCHO * 0.792, 2.2, ANCHO * 0.208, 1.3, "quedan 104,16 €", 24, S.GRIS, True, C, MSO_ANCHOR.MIDDLE)
texto(sl, 8.7, 3.6, 4.0, 0.5, "Límite: 500 €", 22, S.MARINO, True, DER)
for x, a, b in ((0.8, "Balanza: 390 €", "No vuela. Primero, pedirla prestada"), (6.95, "Plan B", "Sin permiso, volar con el propulsor desconectado")):
    forma(sl, x, 4.5, 5.75, 2.1, S.BLANCO, S.LINEA)
    texto(sl, x + 0.25, 4.75, 5.3, 1.7, [(a, dict(size=30, bold=True, color=S.AZUL)), b], 24)

# 13. Cierre
sl = nueva(True)
t = sl.shapes.title
t.left, t.top, t.width, t.height = (Inches(v) for v in (0.8, 0.9, 7.9, 2.6))
escribir(t.text_frame, G.D[12]["t"], 44, S.BLANCO, True, anchor=MSO_ANCHOR.MIDDLE)
texto(sl, 0.8, 3.9, 7.9, 1.0, "¿Preguntas?", 48, S.NARANJA, True)
texto(sl, 0.8, 5.5, 7.9, 1.2, ["Ricardo · Jorge · Mikel · Agustín · Pablo · Jaime", ("Mentor: Andrés Cidoncha", dict(size=20, bold=False, color="C9D6E6"))], 26, S.BLANCO, True)
paracaidas(sl, 9.2, 0.9)

if __name__ == "__main__":
    assert len(prs.slides) == len(G.D)
    prs.core_properties.title = "CanSat: presentación ante el jurado (borrador)"
    prs.core_properties.author = "Equipo Newton_CanSat"
    print("\n".join(colocar_imagenes.colocar(prs)))
    prs.save(G.RAIZ / "documentos" / "presentacion-cansat.pptx")
    (G.RAIZ / "documentos" / "guion-presentacion.md").write_text(G.md(), encoding="utf-8", newline="\n")
    print(len(prs.slides), "diapositivas;", G.mmss(G.total()), "y", G.mmss(G.total(True)), dict(G.por_persona()), dict(G.por_persona(True)))
