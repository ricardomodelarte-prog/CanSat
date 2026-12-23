# -*- coding: utf-8 -*-
"""Genera documentos/difusion/charla-eso.pptx (20 min, 10 diapositivas, con notas del ponente).

Uso: python -I tools/difusion/charla_eso.py
Imagenes: solo dibujos del repositorio (docs/img) y formas propias. Sin fotos de personas.
"""
import sys
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt, Emu

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent
sys.path.insert(0, str(AQUI))
import estilo as S  # noqa: E402

IMG = RAIZ / "docs" / "img"


def rgb(h):
    return RGBColor.from_string(h)


prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
TOTAL = 10


def rect(sl, x, y, w, h, fill, line=None, shape=MSO_SHAPE.RECTANGLE):
    s = sl.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = rgb(fill)
    if line:
        s.line.color.rgb = rgb(line)
        s.line.width = Pt(1.25)
    else:
        s.line.fill.background()
    s.shadow.inherit = False
    return s


def text(sl, x, y, w, h, paras, size=24, color=S.TEXTO, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, space=6):
    """paras: str o lista de str / (str, dict(size,bold,color))."""
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    if isinstance(paras, str):
        paras = [paras]
    for i, p in enumerate(paras):
        o = {}
        if isinstance(p, tuple):
            p, o = p
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = o.get("align", align)
        para.space_after = Pt(o.get("space", space))
        r = para.add_run()
        r.text = p
        f = r.font
        f.name = S.FUENTE
        f.size = Pt(o.get("size", size))
        f.bold = o.get("bold", bold)
        f.color.rgb = rgb(o.get("color", color))
    return tb


def base(n, titulo, notas):
    sl = prs.slides.add_slide(BLANK)
    rect(sl, 0, 0, 13.333, 7.5, S.CLARO)
    rect(sl, 0, 0, 0.28, 7.5, S.MARINO)
    rect(sl, 0.28, 0, 0.07, 7.5, S.NARANJA)
    text(sl, 0.75, 0.38, 11.9, 1.0, titulo, size=38, color=S.MARINO, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    rect(sl, 0.8, 1.38, 1.4, 0.06, S.NARANJA)
    text(sl, 0.75, 7.0, 9, 0.35, S.PIE, size=12, color=S.GRIS)
    text(sl, 11.6, 7.0, 1.2, 0.35, f"{n} / {TOTAL}", size=12, color=S.GRIS, align=PP_ALIGN.RIGHT)
    sl.notes_slide.notes_text_frame.text = notas
    return sl


def foto(sl, nombre, x, y, w=None, h=None, descr=""):
    pic = sl.shapes.add_picture(str(IMG / nombre), Inches(x), Inches(y), Inches(w) if w else None, Inches(h) if h else None)
    pic._element.nvPicPr.cNvPr.set("descr", descr)
    return pic


def tarjeta(sl, x, y, w, h, titulo, cuerpo, color=S.AZUL, tsize=44, bsize=22):
    rect(sl, x, y, w, h, S.BLANCO, S.LINEA)
    rect(sl, x, y, 0.1, h, color)
    text(sl, x + 0.3, y + 0.15, w - 0.45, 1.0, titulo, size=tsize, color=color, bold=True)
    text(sl, x + 0.3, y + 1.25, w - 0.45, h - 1.3, cuerpo, size=bsize)


# ------------------------------------------------------------------ 1
sl = prs.slides.add_slide(BLANK)
rect(sl, 0, 0, 13.333, 7.5, S.MARINO)
rect(sl, 0.8, 3.15, 1.6, 0.08, S.NARANJA)
text(sl, 0.8, 1.2, 7.6, 1.9, "¿Puede una lata caer del cielo y medir el aire?", size=48, color=S.BLANCO, bold=True)
text(sl, 0.8, 3.45, 7.2, 1.2, "CanSat: el proyecto de seis alumnos de 1.º de Bachillerato", size=26, color="C9D6E6")
text(sl, 0.8, 5.6, 7.2, 1.0, ["Equipo Newton_CanSat", ("IES Isaac Newton · Madrid · CanSat Spain 2026-2027", dict(size=18, color="C9D6E6", bold=False))],
     size=24, color=S.BLANCO, bold=True)
# dibujo: paracaidas (domo) y lata
dome = rect(sl, 9.0, 0.9, 3.4, 3.4, S.NARANJA, shape=MSO_SHAPE.FLOWCHART_DELAY)
dome.rotation = 270
for x0 in (9.35, 10.15, 10.7, 11.25, 11.95):
    c = sl.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x0), Inches(2.6), Inches(10.7), Inches(4.7))
    c.line.color.rgb = rgb("C9D6E6")
    c.line.width = Pt(1.5)
rect(sl, 10.2, 4.7, 1.0, 1.9, "DCE3EB", S.BLANCO, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
rect(sl, 10.2, 5.05, 1.0, 0.25, S.NARANJA)
sl.notes_slide.notes_text_frame.text = (
    "[1 min] PRESENTACIÓN\n"
    "Saluda y di vuestros nombres. Empieza con la pregunta del título y deja un par de segundos de silencio.\n"
    "Pregunta a la clase: «¿Quién ha visto caer algo con un paracaídas?» (manos arriba, sin más).\n"
    "Frase para decir: «Hoy os cuento qué hacemos, hacemos un experimento juntos y os enseño un motor que no tiene piezas que se muevan.»\n"
    "Imagen: dibujo propio (formas de PowerPoint), no hay fotos de personas.\n"
    "Preparación previa (ver diapositiva 6): material del experimento en la mesa, tapado."
)

# ------------------------------------------------------------------ 2
sl = base(2, "¿Qué es un CanSat?", (
    "[2 min] QUÉ ES UN CANSAT\n"
    "Idea clave: un CanSat es un satélite de juguete del tamaño de una lata de refresco.\n"
    "Saca una lata de refresco real si podéis y ponedla junto a la diapositiva: «Esto mide 66 mm de ancho y 115 mm de alto. Nosotros metemos aquí dentro un sensor, una radio, una batería y un ordenador pequeño.»\n"
    "Dato: pesa entre 300 y 350 g (más o menos tres tabletas de chocolate de 100 g).\n"
    "Quién lo organiza: la ESA (Agencia Espacial Europea) y en España ESERO Spain. Es un desafío para estudiantes de toda España.\n"
    "Pregunta para la clase: «¿Qué creéis que mide un satélite?» (temperatura, posición, fotos...). Apunta tres respuestas.\n"
    "Si preguntan «¿llega al espacio?»: no, se suelta desde un dron o un cohete a una altura de unos cientos de metros; la altura exacta de Madrid todavía no la sabemos."))
tarjeta(sl, 0.8, 1.9, 3.8, 3.3, "66 mm", ["de ancho (diámetro)", "como una lata de refresco"], S.AZUL)
tarjeta(sl, 4.85, 1.9, 3.8, 3.3, "115 mm", ["de alto", "con paracaídas aparte"], S.VERDE)
tarjeta(sl, 8.9, 1.9, 3.8, 3.3, "300-350 g", ["de masa, con el paracaídas", "como tres tabletas de chocolate"], S.NARANJA, tsize=40)
text(sl, 0.8, 5.55, 11.8, 0.9, "Lo organizan la Agencia Espacial Europea (ESA) y ESERO Spain, para estudiantes de toda España.", size=24, color=S.GRIS)

# ------------------------------------------------------------------ 3
sl = base(3, "Nuestra misión: dos trabajos en una caída", (
    "[2 min] NUESTRA MISIÓN\n"
    "Explica el recorrido con el dedo sobre el dibujo: el CanSat cae, manda datos por radio, la estación de tierra los recibe y el portátil dibuja las gráficas.\n"
    "Misión 1 (obligatoria para todos los equipos): medir temperatura y presión y enviarlas por radio una vez por segundo.\n"
    "Misión 2 (la nuestra): lleva un propulsor iónico. Lo enciende y apaga durante la caída para ver si se comporta distinto según el aire que haya. Lo explico en la diapositiva 8.\n"
    "Pregunta para la clase: «¿Por qué creéis que mandamos los datos por radio y no los guardamos solo dentro?» (por si se pierde o se rompe; también los guardamos en una tarjeta).\n"
    "Aviso: solo hay una caída. Por eso lo ensayamos todo antes en el taller."))
tarjeta(sl, 0.8, 1.8, 5.5, 2.35, "1. Medir el aire", "Temperatura y presión, enviadas por radio cada segundo.", S.AZUL, tsize=32, bsize=22)
tarjeta(sl, 0.8, 4.4, 5.5, 2.35, "2. Probar un motor", "Un propulsor iónico que se enciende y apaga mientras cae.", S.NARANJA, tsize=32, bsize=22)
# flujo
def caja(x, y, w, h, t, fill, col=S.BLANCO, size=20):
    b = rect(sl, x, y, w, h, fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    text(sl, x, y, w, h, t, size=size, color=col, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
caja(6.9, 2.0, 2.4, 1.1, "CanSat\ncayendo", S.AZUL)
caja(10.2, 2.0, 2.4, 1.1, "Radio\n1 vez por s", S.VERDE)
caja(10.2, 4.1, 2.4, 1.1, "Estación\nde tierra", S.MARINO)
caja(6.9, 4.1, 2.4, 1.1, "Portátil:\ngráficas", S.GRIS)
for (x1, y1, x2, y2) in ((9.3, 2.55, 10.2, 2.55), (11.4, 3.1, 11.4, 4.1), (10.2, 4.65, 9.3, 4.65)):
    c = sl.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(S.NARANJA)
    c.line.width = Pt(3)
    ln = c.line._get_or_add_ln()
    from lxml import etree
    ln.append(etree.SubElement(ln, "{http://schemas.openxmlformats.org/drawingml/2006/main}tailEnd", type="triangle"))
text(sl, 6.9, 5.7, 5.8, 1.0, "Todo se guarda también en una tarjeta de memoria dentro del CanSat.", size=20, color=S.GRIS)

# ------------------------------------------------------------------ 4
sl = base(4, "El aire cambia con la altura", (
    "[2 min] EL AIRE CAMBIA CON LA ALTURA\n"
    "Idea clave: cuanto más alto, menos aire hay encima y el aire es menos denso (tiene menos moléculas en cada litro).\n"
    "Lee la gráfica: a 100 m el aire es un 1 % menos denso que en el suelo, a 500 m un 5 % y a 1.000 m un 9 %. Son cálculos con la atmósfera estándar (datos de nuestra especificación), no medidas nuestras.\n"
    "Comparación: «Es como si en una habitación de cien botellas de aire quitáramos nueve.»\n"
    "Por qué importa: si el aire cambia solo un 9 %, el efecto que queremos medir es pequeño. Por eso necesitamos medir muchas veces y con cuidado.\n"
    "Pregunta para la clase: «¿Qué pasa con el aire en lo alto de una montaña?» (cuesta respirar, el aire es más fino).\n"
    "Aviso: no digáis que es un resultado nuestro. Es un cálculo."))
cd = CategoryChartData()
cd.categories = ["100 m", "500 m", "1.000 m"]
cd.add_series("Aire menos denso (%)", (1, 5, 9))
gf = sl.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.8), Inches(1.8), Inches(7.4), Inches(4.9), cd)
ch = gf.chart
ch.has_legend = False
ch.has_title = True
ch.chart_title.text_frame.text = "Cuánto menos denso es el aire que en el suelo (%)"
ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(18)
ch.chart_title.text_frame.paragraphs[0].runs[0].font.name = S.FUENTE
ch.chart_title.text_frame.paragraphs[0].runs[0].font.color.rgb = rgb(S.TEXTO)
pl = ch.plots[0]
pl.gap_width = 70
pl.has_data_labels = True
dl = pl.data_labels
dl.font.size = Pt(24)
dl.font.bold = True
dl.font.name = S.FUENTE
dl.number_format = '0" %"'
dl.number_format_is_linked = False
dl.position = XL_LABEL_POSITION.OUTSIDE_END
pl.series[0].format.fill.solid()
pl.series[0].format.fill.fore_color.rgb = rgb(S.AZUL)
ch.category_axis.tick_labels.font.size = Pt(22)
ch.category_axis.tick_labels.font.name = S.FUENTE
ch.value_axis.visible = False
ch.value_axis.has_major_gridlines = False
ch.value_axis.maximum_scale = 11
ch.value_axis.minimum_scale = 0
text(sl, 8.6, 1.9, 4.2, 4.6, [("Menos aire,", dict(size=30, bold=True, color=S.MARINO)),
                              ("más fino.", dict(size=30, bold=True, color=S.MARINO)),
                              ("Es un cálculo con la atmósfera estándar, no una medida nuestra.", dict(size=20, color=S.GRIS)),
                              ("Un cambio pequeño: hay que medir con mucho cuidado.", dict(size=22))], space=14)

# ------------------------------------------------------------------ 5
sl = base(5, "El paracaídas: más superficie, más freno", (
    "[2 min] EL PARACAÍDAS\n"
    "Idea clave: el paracaídas frena porque tiene que empujar mucho aire para bajar. Cuanto más ancho, más aire empuja y más despacio cae.\n"
    "Explicación sencilla de la velocidad constante: al principio cae cada vez más rápido; pero el aire frena más cuanto más rápido vas. Cuando el freno del aire iguala el peso, deja de acelerar y cae a velocidad constante.\n"
    "Nuestro paracaídas: unos 34 cm de diámetro, calculado para bajar a unos 9 m/s, que son unos 32 km/h (9 × 3,6). Es un cálculo; lo comprobaremos con una prueba de caída.\n"
    "Las bases piden entre 8 y 12 m/s: si bajara más rápido haría falta un paracaídas mayor.\n"
    "Enlace con el experimento: «Ahora vais a comprobar vosotros que a más superficie, más freno.»"))
for i, (d, t) in enumerate(((1.2, "pequeño"), (2.2, "mediano"), (3.3, "grande"))):
    cx = 1.0 + [0.0, 1.7, 4.0][i]
    cy = 4.9 - d / 2 - 0.2
    o = rect(sl, cx, 4.9 - d, d, d, S.NARANJA if i == 2 else S.VERDE, shape=MSO_SHAPE.OVAL)
    text(sl, cx - 0.4, 5.05, d + 0.8, 0.5, t, size=20, color=S.GRIS, align=PP_ALIGN.CENTER)
text(sl, 0.8, 5.8, 7.5, 1.0, "Cuanto más grande, más aire frena y más despacio cae.", size=26, color=S.MARINO, bold=True)
tarjeta(sl, 8.7, 1.9, 4.0, 2.2, "34 cm", "diámetro de nuestro paracaídas (cálculo)", S.NARANJA, tsize=42, bsize=20)
tarjeta(sl, 8.7, 4.35, 4.0, 2.2, "≈ 32 km/h", "9 m/s: la velocidad prevista de bajada", S.AZUL, tsize=36, bsize=20)

# ------------------------------------------------------------------ 6
sl = base(6, "Experimento: ¿cuál cae más despacio?", (
    "[4 min] EXPERIMENTO (PARTE 1: HACERLO). Sin alta tensión, sin nada peligroso.\n"
    "MATERIAL (por grupo; cuesta unos céntimos): 3 cuadrados de bolsa de basura de 15, 30 y 45 cm de lado; hilo o cuerda fina (12 trozos de 30 cm); cinta adhesiva; 3 arandelas o tuercas iguales (o 3 monedas pegadas con cinta); tijeras; cronómetro (el móvil del profesor) y cinta métrica.\n"
    "PREPARACIÓN (antes de entrar): corta los cuadrados y marca con cinta en la pared una altura de unos 2 m. Nadie se sube a sillas, mesas ni escaleras: se suelta con el brazo estirado hacia arriba.\n"
    "CÓMO SE HACE: 1) Ata cuatro hilos, uno a cada esquina, y únelos a una arandela. 2) Sujeta el paracaídas por el centro con el brazo en alto, a la altura de la marca. 3) Suelta y mide el tiempo hasta el suelo. 4) Repite tres veces con cada tamaño.\n"
    "QUÉ SE CAMBIA: solo el tamaño. Todo lo demás igual (misma carga, misma altura). Pregunta: «¿Por qué es importante cambiar solo una cosa?»\n"
    "HIPÓTESIS: pide que cada grupo escriba o diga qué creen que pasará, antes de soltar.\n"
    "SEGURIDAD: suelo despejado, el material se recoge entre ronda y ronda, tijeras solo para el profesor.\n"
    "Si no hay tiempo de hacerlo por grupos, hazlo tú delante de la clase con los tres tamaños y que un alumno cronometre."))
text(sl, 0.8, 1.7, 5.9, 0.6, "Pregunta: si cambias solo el tamaño, ¿qué pasa con el tiempo de caída?", size=24, color=S.MARINO, bold=True)
pasos = [("1", "Ata 4 hilos a un cuadrado de bolsa y únelos a una arandela."),
         ("2", "Suelta desde la marca de 2 m, con el brazo estirado."),
         ("3", "Mide el tiempo hasta el suelo. Repite 3 veces."),
         ("4", "Haz lo mismo con los tamaños 15, 30 y 45 cm.")]
for i, (n, t) in enumerate(pasos):
    y = 2.9 + i * 0.98
    o = rect(sl, 0.8, y, 0.7, 0.7, S.NARANJA, shape=MSO_SHAPE.OVAL)
    text(sl, 0.8, y, 0.7, 0.7, n, size=26, color=S.BLANCO, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(sl, 1.7, y - 0.05, 5.3, 0.9, t, size=22, anchor=MSO_ANCHOR.MIDDLE)
rect(sl, 7.5, 1.8, 5.2, 4.95, S.BLANCO, S.LINEA)
text(sl, 7.75, 1.95, 4.8, 0.6, "Material (por grupo)", size=24, color=S.AZUL, bold=True)
text(sl, 7.75, 2.6, 4.8, 4.1, ["• 3 cuadrados de bolsa de basura: 15, 30 y 45 cm",
                               "• Hilo y cinta adhesiva",
                               "• 3 arandelas o tuercas iguales",
                               "• Cronómetro (móvil) y cinta métrica",
                               ("Seguridad: nadie se sube a nada. Se suelta con el brazo en alto.", dict(size=19, color=S.ROJO, bold=True))], size=22)

# ------------------------------------------------------------------ 7
sl = base(7, "Experimento: apuntamos y sacamos conclusiones", (
    "[2 min] EXPERIMENTO (PARTE 2: RESULTADOS)\n"
    "Rellenad la tabla en la pizarra con los tiempos de la clase. No hay resultados prefijados: son los que salgan hoy.\n"
    "Cómo calcular la media: suma los tres tiempos y divide entre tres. Pregunta: «¿Por qué repetimos tres veces?» (porque al medir con el móvil nos equivocamos unas décimas; la media reduce ese error).\n"
    "Lo que se suele ver (no lo digas antes): el paracaídas grande tarda más que el pequeño. Si no sale así, es un buen momento para preguntar por qué: ¿se enredó?, ¿soltamos igual?, ¿se midió bien? Los científicos también reciben resultados raros.\n"
    "Conclusión que queremos escuchar: más superficie, más aire que frenar, más despacio cae.\n"
    "Enlace con el CanSat: «Por eso nuestro paracaídas mide 34 cm: para bajar a unos 9 m/s, ni más rápido ni mucho más lento.»"))
tb = sl.shapes.add_table(5, 4, Inches(0.8), Inches(1.8), Inches(7.6), Inches(3.9)).table
cab = ["Tamaño", "Tiempo 1 (s)", "Tiempo 2 (s)", "Tiempo 3 (s)"]
for j, c in enumerate(cab):
    tb.cell(0, j).text = c
for i, t in enumerate(["15 cm", "30 cm", "45 cm", "Sin paracaídas (opcional)"], start=1):
    tb.cell(i, 0).text = t
for i in range(5):
    for j in range(4):
        cell = tb.cell(i, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = rgb(S.MARINO if i == 0 else (S.BLANCO if i % 2 else S.CLARO))
        for p in cell.text_frame.paragraphs:
            for r in p.runs:
                r.font.size = Pt(20)
                r.font.name = S.FUENTE
                r.font.bold = (i == 0 or j == 0)
                r.font.color.rgb = rgb(S.BLANCO if i == 0 else S.TEXTO)
tb.columns[0].width = Inches(2.5)
for j in (1, 2, 3):
    tb.columns[j].width = Inches(1.7)
text(sl, 0.8, 5.85, 7.6, 0.9, "[Se rellena en clase: aquí no hay resultados inventados.]", size=20, color=S.GRIS)
tarjeta(sl, 8.9, 1.8, 3.8, 2.3, "Media", "suma los tres tiempos y divide entre 3", S.VERDE, tsize=34, bsize=22)
tarjeta(sl, 8.9, 4.4, 3.8, 2.35, "Conclusión", "¿Qué tamaño cae más despacio? ¿Por qué?", S.NARANJA, tsize=34, bsize=22)

# ------------------------------------------------------------------ 8
sl = base(8, "Nuestro motor sin piezas que se mueven", (
    "[3 min] EL PROPULSOR IÓNICO\n"
    "Idea clave: es un motor que mueve el aire con electricidad. No tiene hélice ni combustible.\n"
    "Explícalo en cuatro pasos señalando el dibujo (corte del conducto del propulsor, con el hilo arriba y el anillo abajo): 1) Un hilo finísimo está a muchos voltios. 2) Cerca del hilo el campo eléctrico es tan fuerte que carga las moléculas del aire: se convierten en iones. 3) Los iones corren hacia el anillo y por el camino chocan con otras moléculas y las empujan. 4) Sale un viento hacia abajo y, por reacción, el motor recibe un empujón hacia arriba (tercera ley de Newton: acción y reacción, como cuando sueltas un globo).\n"
    "Dato: la fuerza que prevemos es de 0,12 g (estimado, no medido): el peso de menos de una gominola. El CanSat pesa unos 300 g. No frena la caída; es un experimento de medida.\n"
    "SEGURIDAD: usa miles de voltios, así que nadie lo toca. Solo se enciende con el profesor presente, en el taller. Hoy NO lo encendemos y no hace falta.\n"
    "Imagen: dibujo propio hecho con formas de PowerPoint, sin fotos. El dibujo técnico completo está en docs/img/propulsor-detalle.png, por si alguien pregunta por los detalles."))
# dibujo propio con formas: conducto, hilo, anillo y flechas
rect(sl, 1.6, 1.9, 4.6, 4.5, "EAF2F8", S.AZUL)
rect(sl, 1.6, 1.9, 4.6, 0.28, "9DC3E0")
text(sl, 1.6, 1.9, 4.6, 0.28, "placa que separa la electrónica", size=12, color=S.MARINO, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
rect(sl, 2.2, 3.25, 3.4, 0.07, S.NARANJA)
text(sl, 0.8, 2.65, 5.8, 0.5, "Hilo finísimo con muchos voltios", size=20, color=S.NARANJA, bold=True, align=PP_ALIGN.CENTER)
for xa in (2.7, 3.7, 4.7):
    rect(sl, xa, 3.55, 0.45, 1.0, S.VERDE, shape=MSO_SHAPE.DOWN_ARROW)
text(sl, 1.7, 4.55, 4.4, 0.45, "partículas con carga empujan el aire", size=18, color=S.VERDE, bold=True, align=PP_ALIGN.CENTER)
rect(sl, 2.0, 5.2, 0.5, 0.5, "A9B4BF", S.GRIS, shape=MSO_SHAPE.OVAL)
rect(sl, 5.3, 5.2, 0.5, 0.5, "A9B4BF", S.GRIS, shape=MSO_SHAPE.OVAL)
rect(sl, 2.3, 5.4, 3.2, 0.06, "A9B4BF")
text(sl, 1.7, 5.75, 4.4, 0.4, "Anillo de aluminio (a masa)", size=18, color=S.GRIS, bold=True, align=PP_ALIGN.CENTER)
rect(sl, 1.6, 6.4, 4.6, 0.2, "C9D1DA")
text(sl, 1.6, 6.6, 4.6, 0.35, "rejilla por donde sale el aire", size=14, color=S.GRIS, align=PP_ALIGN.CENTER)
rect(sl, 6.75, 2.6, 0.9, 2.6, S.AZUL, shape=MSO_SHAPE.UP_ARROW)
text(sl, 6.45, 5.25, 1.9, 0.9, "Empuje del motor", size=18, color=S.AZUL, bold=True, align=PP_ALIGN.CENTER)
text(sl, 8.7, 1.8, 4.1, 5.0, [("1. Un hilo finísimo con muchos voltios carga el aire.", dict(size=22)),
                              ("2. Esas partículas con carga empujan el aire hacia abajo.", dict(size=22)),
                              ("3. El motor recibe el empujón contrario, hacia arriba.", dict(size=22)),
                              ("Empuja tan poco (0,12 g, estimado) que no frena la caída.", dict(size=22, bold=True, color=S.MARINO)),
                              ("Solo se enciende con el profesor presente.", dict(size=20, bold=True, color=S.ROJO))], space=12)

# ------------------------------------------------------------------ 9
sl = base(9, "Lo que queremos descubrir", (
    "[1 min] LA PREGUNTA CIENTÍFICA\n"
    "Idea clave: la ciencia empieza con una pregunta y una predicción. La nuestra: con menos aire, ¿el motor funciona peor?\n"
    "Nuestra hipótesis (predicción): si el aire es menos denso, el empuje por cada unidad de corriente baja en la misma proporción. Entre el suelo y 1.000 m, un 9-10 %.\n"
    "Cómo lo comprobaremos: en el taller con una balanza muy precisa (0,001 g), en una campana de vacío que quita aire, y durante la caída midiendo corriente y tensión. Repetimos cada medida muchas veces.\n"
    "RESULTADOS: todavía no tenemos ninguno. Esta diapositiva es un hueco. Cuando haya datos medidos, el equipo los pondrá aquí [PENDIENTE: resultados y fecha]. No inventes ninguno.\n"
    "Frase final de la diapositiva: «Si sale al revés de lo que pensamos, también es un resultado.»"))
tarjeta(sl, 0.8, 1.8, 5.9, 2.3, "Pregunta", "Con menos aire, ¿empuja menos el motor?", S.AZUL, tsize=32, bsize=24)
tarjeta(sl, 0.8, 4.35, 5.9, 2.4, "Predicción", "Entre el suelo y 1.000 m, un 9-10 % menos (cálculo).", S.VERDE, tsize=32, bsize=24)
rect(sl, 7.1, 1.8, 5.6, 4.95, S.BLANCO, S.NARANJA)
text(sl, 7.3, 1.95, 5.2, 0.6, "Resultados", size=30, color=S.NARANJA, bold=True)
text(sl, 7.3, 2.7, 5.2, 3.9, ["[PENDIENTE: se añadirán cuando estén medidos]",
                              ("Todavía no hemos medido nada: no hay ningún dato inventado.", dict(size=20, color=S.GRIS)),
                              ("Si sale al revés de lo que pensamos, también es un resultado.", dict(size=22, bold=True, color=S.MARINO))], size=24, space=14)

# ------------------------------------------------------------------ 10
sl = base(10, "¿Y tú qué puedes hacer? Preguntar", (
    "[1 min + preguntas del público] CIERRE\n"
    "Mensaje final: los ingenieros y científicos son personas que preguntan y comprueban. Vosotros ya habéis hecho hoy un experimento con hipótesis, medidas repetidas y conclusiones.\n"
    "Invita a preguntar. Si no sabes una respuesta, dilo: «No lo sabemos todavía; lo vamos a medir.» No inventes.\n"
    "Posibles preguntas: «¿Llega al espacio?» (no; se suelta de un dron o un cohete). «¿Duele la alta tensión?» (por eso solo con el profesor). «¿Cuánto cuesta?» (lo que vuela ronda los 330 €, precio estimado; el límite son 500 €). «¿Podemos participar?» (el año que viene, desde 1.º de Bachillerato; preguntad a vuestro profesor).\n"
    "Redes: [PENDIENTE: nombre de la cuenta de Instagram del equipo; solo cuando esté creada y revisada por el centro].\n"
    "Si habéis recogido encuesta: reparte las preguntas anónimas antes de irte (guardad el recuento para el CDR). Fotos: solo con autorización de las familias y sin caras de alumnos de ESO."))
rect(sl, 0.8, 1.8, 6.0, 4.95, S.BLANCO, S.LINEA)
text(sl, 1.05, 1.95, 5.5, 0.6, "El equipo Newton_CanSat", size=26, color=S.AZUL, bold=True)
text(sl, 1.05, 2.65, 5.6, 4.0, ["Ricardo: diseño 3D e integración", "Jorge: paracaídas", "Mikel: software y datos", "Agustín: física del propulsor",
                                "Pablo: misión primaria y presupuesto", "Jaime: difusión y vídeo",
                                ("Mentor: Andrés Cidoncha", dict(color=S.GRIS))], size=22, space=8)
tarjeta(sl, 7.2, 1.8, 5.5, 2.3, "¿Preguntas?", "Preguntad lo que queráis. Si no lo sabemos, lo medimos.", S.NARANJA, tsize=36, bsize=22)
tarjeta(sl, 7.2, 4.35, 5.5, 2.4, "Seguidnos", "[PENDIENTE: cuenta de Instagram del equipo]", S.AZUL, tsize=34, bsize=22)

if __name__ == "__main__":
    destino = RAIZ / "documentos" / "difusion" / "charla-eso.pptx"
    destino.parent.mkdir(parents=True, exist_ok=True)
    prs.core_properties.title = "CanSat: charla para 1.º y 2.º de ESO"
    prs.core_properties.author = "Equipo Newton_CanSat"
    prs.save(destino)
    print(destino, "escrito;", len(prs.slides), "diapositivas")
