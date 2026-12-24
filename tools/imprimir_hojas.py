"""Hojas de montaje (una por sesión de 1-2 h) -> documentos/imprimir/hojas-de-montaje.pdf

Uso:  .venv/Scripts/python.exe tools/imprimir_hojas.py

Salen de docs/guia-de-montaje.md: cada hoja dice a qué apartado de la guía corresponde y NO la sustituye.
Los dibujos de las placas salen de los archivos de KiCad (tools/placas.py) y los de cableado, de docs/img/.
Las resistencias de la hoja 1 salen de docs/tabla-de-pines.md (valores) con las tolerancias de la guía (apartado 2.1).
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import matplotlib.image as mpimg  # noqa: E402
import placas as K  # noqa: E402
import dibujos as D  # noqa: E402
import masa  # noqa: E402
from imprimir_comun import (GRIS, NEGRO, RAIZ, ROJO, SALIDA, alto_tabla, alto_texto, caja, casilla, guardar_pdf, nueva_pagina, rotulo, tabla, texto)  # noqa: E402

def coma(x, d=2):
    return f"{x:.{d}f}".replace(".", ",")


IMG = RAIZ / "docs" / "img"
COLOR = "#1565c0"
MARGEN_INF = 14.0
_M = masa.resumen(masa.leer(masa.CSV))
MASA = f"{coma(_M['nominal'], 1)} g (provisional). Máximo: {coma(_M['maximo'], 1)} g, pasa de 350"
AVISO_HV = "ALTA TENSIÓN: nada se enciende sin el mentor presente. En vuelo, solo con permiso escrito de la organización [PENDIENTE: P1]. El generador se enchufa el último (J2) y esta hoja NO lo enciende."


class Hoja:
    """Una hoja de montaje: puede ocupar varias páginas A4; las páginas de continuación repiten la cabecera."""

    def __init__(self, num, titulo, tiempo, guia, hv=False, color=COLOR):
        self.num, self.titulo, self.tiempo, self.guia, self.hv, self.color = num, titulo, tiempo, guia, hv, color
        self.figs = []
        self.pag = 0
        self.nueva()

    def nueva(self):
        self.fig, self.ax = nueva_pagina()
        self.figs.append(self.fig)
        self.pag += 1
        ax = self.ax
        caja(ax, 0, 0, 210, 24, fc=self.color, ec="none")
        rotulo(ax, 10, 15.5, f"HOJA {self.num}", pt=21, color="white", negrita=True)
        texto(ax, 52, 5.0, self.titulo, 95, pt=13, color="white", negrita=True, interlineado=1.15, maxlineas=2)
        rotulo(ax, 200, 9, f"Tiempo: {self.tiempo}", pt=9.5, color="white", ha="right", negrita=True)
        rotulo(ax, 200, 15.5, f"Guía: {self.guia}", pt=8, color="white", ha="right")
        rotulo(ax, 200, 20.5, "docs/guia-de-montaje.md", pt=7, color="#dddddd", ha="right")
        self.y = 29.0
        if self.hv:
            h = alto_texto("⚠ " + AVISO_HV, 184, 9, negrita=True) + 3
            caja(ax, 10, self.y, 190, h, fc="#ffebee", ec=ROJO, lw=1.3)
            texto(ax, 13, self.y + 1.5, "⚠ " + AVISO_HV, 184, pt=9, color=ROJO, negrita=True)
            self.y += h + 3
        if self.pag > 1:
            rotulo(ax, 10, self.y + 3, f"(continuación de la hoja {self.num}, página {self.pag})", pt=8, color=GRIS)
            self.y += 6

    def espacio(self, h):
        if self.y + h > 297 - MARGEN_INF:
            self.nueva()

    def seccion(self, titulo, color=None):
        self.espacio(14)
        self.y += 2
        rotulo(self.ax, 10, self.y + 4.5, titulo.upper(), pt=11, negrita=True, color=color or self.color)
        self.ax.plot([10, 200], [self.y + 6.2, self.y + 6.2], color=color or self.color, lw=0.8)
        self.y += 8.5

    def parrafo(self, s, pt=10.5, color=NEGRO, x=10, ancho=190):
        self.espacio(alto_texto(s, ancho, pt))
        self.y = texto(self.ax, x, self.y, s, ancho, pt=pt, color=color) + 1.5

    def casillas(self, items, pt=10.5, numerar=False):
        for i, s in enumerate(items, 1):
            if isinstance(s, tuple):
                s = f"{s[0]} **(guía {s[1]})**" if s[1] else s[0]
            if numerar:
                s = f"**{i}.** {s}"
            h = alto_texto(s, 178, pt)
            self.espacio(h)
            casilla(self.ax, 11, self.y + 0.5, 4.2, lw=1.2)
            self.y = texto(self.ax, 18, self.y, s, 182, pt=pt) + 2.0

    def viñetas(self, items, pt=10.5, color=NEGRO):
        for s in items:
            self.espacio(alto_texto(s, 180, pt))
            self.ax.add_patch(__import__("matplotlib.patches", fromlist=["Circle"]).Circle((12.5, self.y + 2.1), 0.8, fc=color, ec="none"))
            self.y = texto(self.ax, 16, self.y, s, 184, pt=pt, color=color) + 1.6

    def tabla(self, filas, anchos, pt=9.5, colores=None):
        # se parte por filas si no cabe
        cab, cuerpo = filas[0], filas[1:]
        i = 0
        while i < len(cuerpo):
            self.espacio(alto_tabla([cab, cuerpo[i]], anchos, pt) + 2)
            lote = [cab]
            h = alto_tabla([cab], anchos, pt)
            while i < len(cuerpo):
                h2 = alto_tabla([cuerpo[i]], anchos, pt)
                if self.y + h + h2 > 297 - MARGEN_INF and len(lote) > 1:
                    break
                lote.append(cuerpo[i])
                h += h2
                i += 1
            self.y = tabla(self.ax, 10, self.y, lote, anchos, pt=pt, colores=colores) + 3

    def parar(self, items):
        self.espacio(14)
        h = sum(alto_texto("• " + s, 182, 10) + 1.0 for s in items) + 9
        self.espacio(h)
        caja(self.ax, 10, self.y, 190, h, fc="#fff3e0", ec="#e65100", lw=1.6)
        rotulo(self.ax, 13, self.y + 5.6, "PARA AQUÍ SI…", pt=11.5, negrita=True, color="#bf360c")
        yy = self.y + 8.5
        for s in items:
            yy = texto(self.ax, 14, yy, "• " + s, 182, pt=10) + 1.0
        self.y += h + 4

    def dibujo_placa(self, placa, refs, titulo, cara="componentes", ancho=120.0):
        sel = [p for p in K.cargar()[placa] if p.ref in refs]
        assert len(sel) == len(refs), f"hoja {self.num}: faltan en la placa {placa} {set(refs) - {p.ref for p in sel}}"
        cajas = [p.caja for p in sel]
        x0, y0 = max(min(q[0] for q in cajas) - 4, -0.5), max(min(q[1] for q in cajas) - 4, -0.5)
        x1, y1 = min(max(q[2] for q in cajas) + 4, 51.3), min(max(q[3] for q in cajas) + 4, 61.5)
        w, hh = x1 - x0, y1 - y0
        zoom = min(ancho / w, 150.0 / hh, 2.6)
        wp, hp = w * zoom, hh * zoom
        self.espacio(hp + 12)
        rotulo(self.ax, 10, self.y + 3.5, titulo, pt=9, negrita=True)
        self.y += 6
        a2 = self.fig.add_axes([10 / 210, 1 - (self.y + hp) / 297, wp / 210, hp / 297])
        a2.set_xlim(x0, x1)
        a2.set_ylim(y1, y0)
        a2.axis("off")
        K.dibujar(a2, placa, cara, pt=max(3.4 * zoom, 7.5), resaltar=set(refs), lw=max(zoom, 1.0) ** 0.5)
        for q in a2.texts:
            q.set_clip_on(True)
        self.ax.text(10 + wp + 4, self.y + 3, "Ampliado ×" + coma(zoom, 1) + ". El de tamaño real\nestá en plantillas-placas-1a1.pdf.\nEn color, las piezas de esta sesión.\nCírculo rojo: patilla 1.\nNúmero azul: agujero de ese cable.", fontsize=7.5, color=GRIS, va="top")
        self.y += hp + 3

    def imagen(self, nombre, titulo, ancho=190.0):
        im = mpimg.imread(IMG / nombre)
        h = ancho * im.shape[0] / im.shape[1]
        self.espacio(h + 8)
        rotulo(self.ax, 10, self.y + 3.5, titulo, pt=9, negrita=True)
        self.y += 6
        a2 = self.fig.add_axes([10 / 210, 1 - (self.y + h) / 297, ancho / 210, h / 297])
        a2.imshow(im)
        a2.axis("off")
        self.y += h + 3

    def cierre(self, cuaderno="Anota en el cuaderno: qué se hizo, qué se midió y qué falló."):
        self.espacio(32)
        self.y += 2
        caja(self.ax, 10, self.y, 190, 30, ec=GRIS, lw=0.8)
        rotulo(self.ax, 13, self.y + 4.8, "Cierre de la sesión", pt=10, negrita=True)
        rotulo(self.ax, 13, self.y + 10.5, "Fecha: ____________   Quién: ______________________   Mentor presente: sí / no / no hacía falta", pt=9)
        rotulo(self.ax, 13, self.y + 16.5, "Resultado:  ☐ todo bien   ☐ queda pendiente   ☐ hay que repetir", pt=9)
        rotulo(self.ax, 13, self.y + 22.5, "Observaciones: ______________________________________________________________________________", pt=9)
        texto(self.ax, 13, self.y + 25.2, cuaderno, 180, pt=7, color=GRIS)
        self.y += 33

    def pies(self, total_hojas):
        for i, fig in enumerate(self.figs):
            ax = fig.axes[0]
            ax.text(10, 297 - 7, f"Newton_CanSat · Hoja {self.num} de {total_hojas} · página {i + 1} de {len(self.figs)} · No sustituye a la guía: indica el apartado · tools/imprimir_hojas.py", fontsize=6.5, color=GRIS, va="baseline")


# ----------------------------------------------------------------------------
# Resistencias
# ----------------------------------------------------------------------------
def valor_ohm(txt):
    m = re.match(r"([\d,]+)\s*([kMG]?)", txt.strip())
    n = float(m.group(1).replace(",", "."))
    return n * {"": 1, "k": 1e3, "M": 1e6, "G": 1e9}[m.group(2)]


def fmt_ohm(x):
    if x >= 1e9:
        return coma(x / 1e9, 3).rstrip("0").rstrip(",") + " GΩ"
    if x >= 1e3:
        return coma(x / 1e3, 3).rstrip("0").rstrip(",") + " kΩ"
    return coma(x, 1).rstrip("0").rstrip(",") + " Ω"


def filas_resistencias():
    filas = [["Ref.", "Valor", "Tolerancia", "Debe dar entre", "Medido"]]
    for ref in sorted((r for r in D.VALORES if re.fullmatch(r"R\d+", r)), key=lambda r: int(r[1:])):
        v = D.VALORES[ref]
        if "G" in v:
            filas.append([ref, v, "—", "OL (no se mide)", "OL ☐"])
            continue
        tol = 0.5 if "0,1 %" in v else 5.0
        r0 = valor_ohm(v)
        filas.append([ref, v, f"±{coma(tol, 1).rstrip('0').rstrip(',') if tol != 5 else '5'} %" + (" (0,1 %)" if tol == 0.5 else ""),
                      f"{fmt_ohm(r0 * (1 - tol / 100))} a {fmt_ohm(r0 * (1 + tol / 100))}", ""])
    return filas


# ----------------------------------------------------------------------------
# Contenido de las hojas
# ----------------------------------------------------------------------------
def H(num, *a, **k):
    return Hoja(num, *a, **k)


def hoja1():
    h = H(1, "Recibir las piezas (1): resistencias, polaridad y transistores", "1,5 h", "1, 2.1, 2.2, 2.3")
    h.seccion("Objetivo")
    h.parrafo("Comprobar cada resistencia con el polímetro **antes de soldarla** y saber, para cada pieza con polaridad, hacia dónde va. Así no hay que desoldar nada luego. Se mide **sin batería y sin USB**.")
    h.seccion("Material")
    h.casillas(["Polímetro (ohmios) y cuaderno", "Bolsas de resistencias, diodos, LED, condensadores y transistores", "Dibujo de colores de las resistencias (docs/img/resistencias-colores.png) y rotulador", "Gafas de seguridad no hacen falta hoy; sí las reglas de la mesa: pelo recogido, manos limpias, nada de comida ni bebida"])
    h.seccion("Pasos")
    h.casillas([
        ("Una pieza nueva en la mesa, una pieza que se comprueba. Mide cada resistencia (tabla de la página siguiente): polímetro en Ω, una punta en cada patilla, **sin tocar las puntas metálicas con los dedos** (si no, mides tu cuerpo).", "2.1"),
        ("Las de 0,1 % (R20, R23, R24 y R32) tienen que dar casi exacto: si dan más de ±0,5 %, **no se usan** ni se cambian por otras de 1 %.", "2.1"),
        ("R30 y R31 (1 GΩ, 10 kV) llevan el valor impreso y marcan «OL»: **no se miden**. Se cogen por las patillas, sin tocar el cuerpo con los dedos (la grasa facilita fugas). R33-R35 (330 kΩ) sí se miden.", "2.1"),
        "Rotula la referencia (R1, R2...) en la bolsita o en cinta junto a cada resistencia medida.",
        ("Polaridad. Diodos 1N4148, 1N5817 y supresor P6KE15A (D1, D4, D5, D6, D8, D9): la **banda es el cátodo K**. **D7 (P6KE18CA) no tiene sentido**: es bidireccional, no lo confundas con D4.", "2.2"),
        ("LED (D2 rojo, D3 ámbar, D10 verde): pata larga = ánodo (+), a la resistencia; pata corta = cátodo, a GND. Electrolíticos (C1, C3, C7, C9, C13, C15, C16, C19): **franja blanca = negativo = GND**.", "2.2"),
        ("Transistores, mirando la pieza **de frente**: IRFU9024N (Q1, Q2): G, D, S de izquierda a derecha, con la chapa detrás. Comprueba que pone **FU9024N y no FU024N** (ese es de canal N y no sirve). BC547B (Q3, Q4, Q5): con la cara plana hacia ti, C, B, E.", "2.3"),
        "Anota en el cuaderno cualquier pieza que no sea la de la lista de materiales o que falte.",
    ], numerar=True)
    h.seccion("Comprobaciones")
    h.parrafo("Cada resistencia, en la tabla siguiente. Vale si la lectura cae dentro de la tolerancia. El polímetro tiene su propia resistencia (unos 10 MΩ): en valores muy altos lee algo menos.", pt=10)
    h.tabla(filas_resistencias(), [16, 36, 36, 62, 40], pt=9.5)
    h.parar(["una resistencia sale fuera de su tolerancia (5 %, o 0,5 % en R20, R23, R24, R32): no se suelda; apunta cuál y pide repuesto al mentor;",
             "un transistor pone FU024N (sin el 9), o no sabes qué patilla es cuál: no se suelda hasta aclararlo;",
             "una pieza huele raro, está quemada o rota: se aparta y se avisa."])
    h.cierre()
    return h


def hoja2():
    h = H(2, "Recibir las piezas (2): módulos, elevadores, cables y pesar", "2 h", "2.4, 2.5, 2.6, 14")
    h.seccion("Objetivo")
    h.parrafo("Que cada módulo sea el de la lista y esté anotado; comprobar que **U2 da 5 V y U3 da 12 V**; cortar los cables; pesar cada pieza (P9).")
    h.seccion("Material")
    h.casillas(["Todos los módulos y su lista de materiales", "Polímetro (tensión continua, 20 V), cables de prueba y fuente de 3,7 a 5 V", "Balanza de 0,001 g (aguanta 200 g) y hoja de hardware/masa.csv", "Cable de silicona de 30 AWG (seis colores) y de 22 AWG (rojo y negro), pelacables, estaño", "Etiquetas de cables, bolsas con F1 y F2 y rotulador"])
    h.seccion("Pasos")
    h.casillas([
        ("Mira cada módulo con la tabla de abajo, haz una foto de su rótulo y apunta el resultado en el cuaderno.", "2.4"),
        ("**U10 (generador): no se abre ni se modifica.** Se guarda aparte, sin conectar a nada.", "2.4"),
        ("**U2 y U3 son iguales por fuera.** Márcalos con rotulador: «5 V» y «12 V».", "2.4"),
        ("Prueba cada uno **solo, sobre la mesa**, sin nada en la salida. Alimenta VIN y GND con 3,7 a 5 V. **Mira la polaridad dos veces.** Mide entre VOUT y GND. U3 no se ajusta: da 12 V fijos.", "2.5"),
        ("Corta cada cable a la medida **«Cortar a»** de su etiqueta. Ya incluye 5 mm para las dos puntas: **no dejes más sobra, no cabe.** Pela 2 mm, retuerce y estaña. Pégalo con cinta a su etiqueta.", "2.6"),
        ("F1 (1,85 A, MF-R185) y F2 (0,5 A, MF-R050) se parecen: **márcalos con rotulador** y comprueba la referencia en la bolsa. No tienen polaridad.", "2.6"),
        ("Pesa cada pieza al recibirla y escribe el valor en hardware/masa.csv: **el mismo número** en min, nominal y max cuando es medida real.", "14"),
    ], numerar=True)
    h.seccion("Qué mirar en cada módulo")
    h.tabla([["Módulo", "Comprobar", "OK"],
             ["ESP32 (U4)", "Joy-it de 30 pines (no 38). Nombres impresos como los de la tabla de pines. **Mide la distancia entre sus dos filas de pines: 25,25 mm en el plano.**", "☐"],
             ["Ra-02 (U5)", "Suelta, **sin adaptador**, con 16 contactos en los bordes y conector de antena. De 433 MHz (las de 868 y 915 MHz son iguales por fuera)", "☐"],
             ["BME280 (U6)", "BME280 y no BMP280 (este no mide humedad)", "☐"],
             ["ADS1115 (U7)", "ADS1115 y no ADS1015. Placa de 28 × 17 mm y orden de sus 10 pines", "☐"],
             ["microSD (U8)", "De 3,3 V **sin** regulador de 5 V", "☐"],
             ["GPS BN-220 (U9)", "Trae su cable. No el BN-220T ni el «Dual»", "☐"],
             ["Pololu (U2 y U3)", "U3V16F5 (5 V) y U3V16F12 (12 V). Con las piezas hacia ti y las patillas abajo, de izquierda a derecha: **VOUT, GND, VIN**", "☐"],
             ["Protección (U1)", "Cuatro pads B+, B−, P+, P−; solo protección (no un cargador TP4056)", "☐"]], [34, 144, 12], pt=9.5)
    h.seccion("Comprobaciones")
    h.tabla([["Qué se mide", "Entre", "Debe dar", "Vale entre", "Medido"],
             ["U2 (Pololu de 5 V) sin carga", "VOUT y GND", "5 V", "4,8 a 5,2 V (est.)", ""],
             ["U3 (Pololu de 12 V) sin carga", "VOUT y GND", "12 V", "11,5 a 12,5 V (est.)", ""]], [54, 30, 24, 44, 38], pt=9.5)
    h.parar(["U2 o U3 da otra tensión, o se calienta sin nada conectado;",
             "algo huele, o la batería está caliente o hinchada: se desconecta y se avisa al mentor;",
             "el módulo no es el de la lista: se aparta y se avisa;",
             "alguien va a conectar el generador (U10) a algo: no. Solo con el mentor y al final."])
    h.cierre()
    return h


def hoja3():
    h = H(3, "Medir los módulos y hacer la prueba de papel (antes de pedir las placas)", "1-1,5 h", "2.4, 3.4")
    h.seccion("Objetivo")
    h.parrafo("Ver que las piezas **reales** encajan en el dibujo de las dos placas. **Hasta que esta hoja no salga bien, no se piden las PCB.** No se piden ni la v1.0 ni la v1.1: la buena es la v1.2 (decisión D8).")
    h.seccion("Material")
    h.casillas(["plantillas-placas-1a1.pdf y hoja-de-medidas-pcb.pdf, impresos al 100 %", "Módulos U2, U3, U4, U5 y U7, y una pieza de cada clase", "Calibre, regla, cartón de 1 o 2 mm, pegamento de barra y tijeras", "Generador (U10) **sin enchufar a nada**: solo se mide, con el mentor presente"])
    h.seccion("Pasos")
    h.casillas([
        "Mide la raya de 50 mm y el borde de la placa: 50,8 × 61,0 mm. Si no, imprime otra vez.",
        ("Mide cada módulo con el calibre, **tres veces**, y rellena la hoja de medidas.", "2.4"),
        ("Pega en el cartón la cara de componentes de cada placa. Pincha U2, U3, U4 y U7. **Está bien si** todas las patillas caen en el centro de su agujero, sin forzarlas.", "3.4"),
        ("Pon la radio U5 encima de su dibujo: los 16 contactos deben caer sobre los 16 rectángulos.", "3.4"),
        ("Compara el nombre impreso en cada patilla con la tabla de la plantilla. **Mira dos veces VIN y VOUT de U2 y U3.**", "3.4"),
        ("Pincha una pieza de cada clase y mira que ninguna se sale ni pisa a otra. F1 y F2, tumbados.", "3.4"),
        ("Mide U1, U6, U8, U9, U10 y la celda. No van en las placas, pero sí en las **piezas impresas**.", "11"),
        "Lleva la hoja de medidas a Ricardo. **Quien pide las placas es una persona del equipo, con permiso del mentor.**",
    ], numerar=True)
    h.seccion("Lo más importante que hay que medir")
    h.tabla([["Dato", "En el diseño", "Origen", "Medido"],
             ["ESP32: distancia entre las dos filas de pines", "25,25 mm", "plano de Joy-it (su hoja de datos no coincide)", ""],
             ["ESP32: largo × ancho", "51,31 × 28,17 mm", "plano de Joy-it", ""],
             ["Ra-02: ancho × largo; contactos cada 2 mm", "17 × 16 mm", "hoja de datos", ""],
             ["ADS1115: largo × ancho", "28 × 17 mm", "vendedor", ""],
             ["U2 y U3: orden de patillas", "VOUT, GND, VIN", "plano de Pololu", ""],
             ["U1: los tres lados", "22 × 8 × 3 mm", "supuesto", ""],
             ["Generador: los tres lados", "42 × 25 × 21 mm", "vendedor", ""],
             ["Celda: diámetro y largo", "18 × 65 mm", "tamaño 18650", ""]], [62, 40, 56, 32], pt=9)
    h.parar(["la distancia entre filas del ESP32 no es de 25,25 mm (si sale 22,86, la placa no vale);",
             "una patilla no entra en el centro de su agujero, o su nombre no coincide;",
             "un módulo se sale del borde o pisa a otra pieza;",
             "alguien quiere pedir las placas sin haber acabado esta hoja."])
    h.cierre()
    return h


def hoja4():
    h = H(4, "Recibir las placas y soldar los 5 V de la placa B, sin batería", "1,5 h", "3.4, 4.1, 4.2 y 6")
    h.seccion("Objetivo")
    h.parrafo("Comprobar que las PCB están bien **antes de soldar nada**. Después, soldar la alimentación de 5 V y ver, **sin batería**, que no hay cortos.")
    h.seccion("Material")
    h.casillas(["Las dos placas · D1, C1 a C4, F1 y U2 (el marcado «5 V»)", "Soldador, estaño de 0,8 mm, malla, gafas de seguridad, alicates de corte, lupa", "Polímetro, calibre, balanza y el trozo de prueba del carril"])
    h.seccion("Pasos")
    h.casillas([
        ("Lee la placa: **v1.2 1.0 mm** (no valen la v1.0 ni la v1.1). Grosor, **de 0,9 a 1,1 mm**. Pésala. Tiene que entrar sin forzar en la prueba de carril.", "3.4"),
        ("**Antes de soldar:** en pitido, GND no debe pitar con VBAT, 5 V, 3,3 V ni 12 V, en ninguna de las dos placas.", "3.4"),
        ("Cómo se suelda **siempre**: mete la pieza por la cara de componentes; calienta **a la vez** la pata y el anillo de cobre unos 2 s; acerca el estaño al contacto (no a la punta) hasta formar un cono; retira el estaño y luego el soldador; no la muevas unos 3 s; corta la pata: que asome **1 mm como mucho** (sujeta el trozo: salta).", "4"),
        ("Suelda D1 (banda en la patilla 1), C2 y C4; después C1 y C3 (pata larga en la patilla 1). **Electrolítico al revés = se calienta y puede reventar.**", "4.1"),
        ("Suelda F1 **tumbado**, con el doblez de las patas a la vista: no lo aprietes contra la placa. Al final, U2, de pie. **Mira que es el de 5 V.**", "4.1"),
        "Revisa con la lupa: conos brillantes, sin bolas mates ni puentes entre anillos.",
        ("Comprobaciones de abajo, sin batería y sin USB.", "4.2"),
    ], numerar=True)
    h.seccion("Comprobaciones")
    h.tabla([["Qué", "Entre", "Debe", "Vale", "Medido"],
             ["Placas nuevas, sin soldar", "GND y VBAT, 5 V, 3,3 V, 12 V", "No pita", "no pita", ""],
             ["Continuidad", "C1.2, C3.2 y U2.2", "Pita (GND)", "pita", ""],
             ["Fusible F1", "F1.1 y F1.2", "Pita", "pita", ""],
             ["Sin corto (resistencia)", "+5V (C3.1) y GND", "Más de 100 kΩ y subiendo", "> 100 kΩ", ""],
             ["Sin corto (resistencia)", "VBAT (C1.1) y GND", "Más de 100 kΩ y subiendo", "> 100 kΩ (U2 puede bajarlo)", ""]], [40, 44, 42, 36, 28], pt=9.5)
    h.dibujo_placa("B", {"F1", "D1", "C1", "C2", "C3", "C4", "U2"}, "Placa B: piezas de esta sesión")
    h.parar(["una placa nueva pita entre GND y una alimentación: se aparta y se usa otra (vienen cinco);",
             "+5V o VBAT pitan contra GND después de soldar: busca el puente de estaño. **No pongas la batería**;",
             "D1 o un electrolítico están al revés, o en el sitio de U2 está el de 12 V."])
    h.cierre()
    return h


def hoja5():
    h = H(5, "Batería, protección y primer encendido", "1,5-2 h", "7, 4.3 y apartado 6 (3)")
    h.seccion("Objetivo")
    h.parrafo("Montar con **hilos provisionales** el camino «batería → protección U1 → F1 → S1 → VBAT» y medir los 5 V. **La batería es lo último que se conecta y lo primero que se desconecta.**")
    h.seccion("Reglas de la batería 18650 (R3)")
    h.viñetas(["**No se cortocircuita.** Los extremos se tapan con cinta al guardarla; se transporta en caja aislante.",
               "**No se suelda sobre la celda.** La celda es **sin protección propia**: sin U1 no se conecta.",
               "Se **carga fuera del CanSat**, con cargador de Li-ion de 4,2 V y **vigilada**; nunca de noche ni sin nadie en la sala.",
               "Caliente, hinchada o con olor: se desconecta y se lleva a un recipiente no inflamable (arena), lejos de la gente."], pt=10)
    h.seccion("Material")
    h.casillas(["Batería 18650 cargada, placa de protección U1, placa B de la hoja 4", "**Soporte de pruebas para la celda: [PENDIENTE: no está en la lista de materiales].** También sirve una fuente del instituto a 3,8 V, limitada a 0,5 A", "Hilos provisionales de 22 AWG, rojo y negro, de unos 100 mm", "Soldador, polímetro y recipiente con arena a mano"])
    h.seccion("Pasos")
    h.casillas([
        ("Mide la celda sola: entre 3,3 y 4,2 V. Si es menos de 3,3 V, **cárgala antes**.", "6, comprobación 3"),
        ("Suelda hilos provisionales a los pads de U1, **rápido (menos de 3 s por pad) y sin tocar el chip**. B+ y B− van a la celda; P+, al agujero **03** de la placa B; P−, al **04**.", "4.3, 7"),
        ("Pon un hilo provisional entre los agujeros **05 y 06**: hace de interruptor S1. Los definitivos (W05 y W06) se ponen con la tapa, en la hoja 13.", "4.3"),
        ("Conecta la batería y mide. Al acabar, desconéctala.", "4.3"),
    ], numerar=True)
    h.seccion("Comprobaciones (apartado 6, n.º 3)")
    h.parrafo("Condiciones: puente 05-06 puesto, **07 y 08 sin unir** (sin tapón) y la placa B sola, sin el ESP32.")
    h.tabla([["Qué", "Entre", "Debe dar", "Vale entre", "Medido"],
             ["Batería sola", "BT1+ y BT−", "3,3 a 4,2 V", "≥ 3,3 V (carga si no)", ""],
             ["Salida protegida", "U1.3 (P+) y U1.4 (P−)", "= la batería", "± 0,05 V", ""],
             ["VBAT con el puente 05-06", "C1.1 y GND", "= la batería", "± 0,05 V", ""],
             ["VBAT sin el puente", "C1.1 y GND", "0 V", "0 V", ""],
             ["Salida del elevador", "U2.3 y GND", "5,0 V", "4,75 a 5,25 V (±5 %, est.)", ""],
             ["+5V tras D1", "C3.1 y GND", "unas décimas menos", "4,6 a 5,1 V", ""]], [40, 40, 32, 48, 30], pt=9.5)
    h.parar(["el polímetro marca **negativo**: la batería está al revés;",
             "U1, la batería o un fusible se calientan, huelen o se hinchan: se desconecta y se avisa;",
             "no salen 5 V: quita la batería y vuelve a la hoja 4;",
             "la celda marca menos de 3,3 V y no hay cargador vigilado."])
    h.cierre("Anota la tensión de la batería al empezar y al acabar.")
    return h


def hoja6():
    h = H(6, "Placa B (2): rama de 12 V (sin generador)", "1,5 h", "4.4, 4.5, 7 y apartado 6 (4)")
    h.seccion("Objetivo")
    h.parrafo("Soldar la rama de 12 V y comprobar que **sin tapón no hay 12 V** y que con tapón sí. **No hay ningún cable ni generador conectado a la salida de 12 V.**")
    h.seccion("Material")
    h.casillas(["R3, D4, FB1, C17, C15, C16, F2 y U3 (el marcado «12 V»)", "Dos hilos provisionales para los agujeros 07 y 08", "Soldador, polímetro, batería con U1 de la hoja 5"])
    h.seccion("Pasos")
    h.casillas([
        ("Sin batería: suelda R3, D4 (banda en la patilla 1, hacia +12V), FB1 y C17; después C15 y C16 (pata larga en la patilla 1).", "4.4"),
        ("Suelda F2 **tumbado** y U3 de pie. **Mira que es el de 12 V.**", "4.4"),
        ("Suelda un hilo provisional en el agujero **07** y otro en el **08**. **Unirlos es «poner el tapón»**: usa una pinza, no los sueldes entre sí.", "4.4"),
        ("Conecta la batería y mide con el tapón provisional **quitado** y luego **puesto**.", "4.5"),
    ], numerar=True)
    h.seccion("Comprobaciones (apartado 6, comprobación 4)")
    h.tabla([["Qué", "Tapón", "Debe dar", "Vale entre", "Medido"],
             ["BAT_HV (F2.1) y GND", "quitado", "0 V", "0 V", ""],
             ["BAT_HV (F2.1)", "puesto", "= VBAT", "VBAT ± 0,05 V", ""],
             ["BAT_HV_L (C15.1)", "puesto", "VBAT menos unas centésimas", "VBAT − 0,1 V a VBAT", ""],
             ["+12V_HV (C16.1) y GND", "quitado", "0 V", "0 V", ""],
             ["+12V_HV (C16.1) y GND", "puesto", "12 V", "11,5 a 12,5 V (est.)", ""]], [46, 20, 48, 42, 34], pt=9.5)
    h.parrafo("El LED rojo D2 está en la tapa: se comprueba en la hoja 13. El nodo HV_MEDIO (entre Q1 y Q2) **no se mide**: queda flotando. HV_IN se mide en la hoja 7.", pt=9.5, color=GRIS)
    h.dibujo_placa("B", {"U3", "D4", "FB1", "C15", "C16", "C17", "F2", "R3"}, "Placa B: piezas de esta sesión")
    h.parar(["con el tapón quitado hay tensión en BAT_HV o +12V_HV: **quita la batería** y busca el fallo;",
             "los 12 V no están entre 11,5 y 12,5 V: U3 no se ajusta; puede ser otro modelo o estar mal soldado;",
             "F2, U3 o C16 se calientan;",
             "alguien va a dejar el tapón puenteado «para probar»: **está prohibido**."])
    h.cierre()
    return h


def hoja7():
    h = H(7, "Placa B (3): vigilancia y mando del generador (sin generador)", "1,5-2 h", "4.6 y apartado 6 (5)")
    h.seccion("Objetivo")
    h.parrafo("Soldar el divisor de vigilancia y los transistores que cortan los 12 V, y comprobar que **sin el ESP32 la salida del mando vale 0 V**.")
    h.seccion("Material")
    h.casillas(["R1, R2, R5, R6 · R10 a R19, R21, R22, FB2, C18, C24 · Q3, Q4 (BC547B) y Q1, Q2 (IRFU9024N)", "Tabla de piezas de la placa B (plantillas-placas-1a1.pdf)", "Soldador, polímetro, batería con U1, **sin generador**"])
    h.seccion("Pasos")
    h.casillas([
        ("Suelda las resistencias, FB2, C18 y C24. Mide cada resistencia antes. Algunas llevan el nombre **solo por detrás**: usa el dibujo.", "4.6"),
        ("**Antes de cada transistor repasa el apartado 2.3.** BC547B (Q3, Q4): C-B-E con la cara plana hacia ti.", "2.3, 4.6"),
        ("Por último los IRFU9024N (Q1, Q2): G-D-S con las letras hacia ti. La chapa de detrás no puede tocar nada.", "2.3, 4.6"),
        ("Conecta la batería, pon el tapón provisional (07-08) y mide.", "4.6"),
    ], numerar=True)
    h.seccion("Comprobaciones")
    h.tabla([["Qué", "Entre", "Debe dar", "Vale entre", "Medido"],
             ["BAT_MED con VBAT = 4,2 V", "R1.2 y GND", "2,10 V", "2,07 a 2,13 V", ""],
             ["BAT_MED con VBAT = 3,7 V", "R1.2 y GND", "1,85 V", "1,82 a 1,88 V", ""],
             ["BAT_MED con VBAT = 3,3 V", "R1.2 y GND", "1,65 V", "1,62 a 1,68 V", ""],
             ["TAPON_MED, tapón puesto", "R5.2 y GND", "VBAT / 2", "± 0,03 V", ""],
             ["TAPON_MED, sin tapón", "R5.2 y GND", "0 V", "0 V", ""],
             ["Salida del mando HV_IN", "FB2.1 y GND (tapón puesto, sin ESP32)", "0 V", "menos de 2 V (HV_IN_APAGADO_MAX_V)", ""]], [42, 48, 30, 44, 26], pt=9)
    h.dibujo_placa("B", {"R1", "R2", "R5", "R6", "R10", "R11", "R12", "R13", "R14", "R15", "R16", "R17", "R18", "R19", "R21", "R22", "FB2", "C18", "C24", "Q1", "Q2", "Q3", "Q4"}, "Placa B: piezas de esta sesión")
    h.parar(["HV_IN pasa de 2 V con todo apagado: **un transistor está mal** (error típico: girado). Quita el tapón, desconecta la batería y **no sigas sin el mentor**;",
             "un transistor se calienta;",
             "alguien quiere conectar el generador «para ver»: **no**."])
    h.cierre()
    return h


def hoja8():
    h = H(8, "Placa A: la radio primero, y después el ESP32", "2-2,5 h", "4.8 a 4.11, 8.1 y apartado 6 (6)")
    h.seccion("Objetivo")
    h.parrafo("Soldar la placa A en su orden: **radio, piezas pequeñas, ESP32**. Al revés no se puede: los contactos de la radio quedan a 0,4 mm del ESP32 y el soldador ya no entra.")
    h.seccion("Material")
    h.casillas(["Ra-02 (U5) y ESP32 (U4), **ya probados sueltos** · latiguillo e hilo de antena", "R4, R7, R8, R9, R28, R29 · C5, C6, C8, C10, C11, C14 · Q5 · C7, C9, C13", "Punta fina, fundente, lupa, malla · una tira de **0,8 mm** de grueso comprobada con el calibre"])
    h.seccion("Pasos")
    h.casillas([
        ("**Radio (U5).** Pon estaño en **una sola** almohadilla de una esquina. Coloca la radio con el conector de antena **hacia C8**, funde ese estaño y centra los 16 contactos.", "4.8"),
        ("Suelda la esquina contraria. Mira con la lupa. Suelda los demás, de uno en uno.", "4.8"),
        ("Con el polímetro: ningún contacto pita con su vecino, salvo los GND. Cada señal llega a su agujero del ESP32. **Es la última ocasión de corregirlo.**", "4.8"),
        ("Suelda las piezas pequeñas, de lo bajo a lo alto. Los electrolíticos, al final. **Comprobación 6.**", "4.9"),
        ("**ESP32 (U4).** Quita el plástico negro de sus dos tiras de pines, sin doblarlos. Mételo con la **antena hacia el borde de abajo**.", "4.10"),
        ("Apóyalo en la tira de **0,8 mm**. Suelda dos esquinas opuestas, mira que está plano, suelda el resto y saca la tira.", "4.10"),
        ("**Pon la antena** (hoja 10, primeros pasos) antes de dar corriente a esta placa. Se queda puesta.", "4.11, 8.1"),
    ], numerar=True)
    h.seccion("Comprobaciones")
    h.tabla([["Qué", "Entre", "Debe dar", "Vale entre", "Medido"],
             ["Radio: contactos vecinos", "los 16, de dos en dos", "no pita (salvo GND con GND)", "no pita", ""],
             ["6. Sin corto, antes del ESP32", "+3V3 (C7.1) y GND", "más de 100 kΩ", "> 100 kΩ (la radio puede bajarlo)", ""],
             ["6. Sin corto, antes del ESP32", "+5V (C13.1) y GND", "más de 100 kΩ", "> 100 kΩ", ""],
             ["Altura del ESP32 sobre la placa", "calibre, en las cuatro esquinas", "0,8 mm", "0,7 a 0,9 mm", ""]], [46, 44, 38, 38, 24], pt=9.5)
    h.dibujo_placa("A", {p.ref for p in K.cargar()["A"]}, "Placa A: todas las piezas", ancho=112.0)
    h.parar(["alguien va a soldar el ESP32 y la radio aún no está comprobada: **no hay vuelta atrás**;",
             "+5V o +3V3 pitan contra GND;",
             "el ESP32 no pasa sus pruebas suelto, o sus nombres no coinciden con la tabla de pines;",
             "se va a dar corriente a la placa A **sin antena**."])
    h.cierre()
    return h


def hoja9():
    h = H(9, "Placa B (4): ADS1115 y referencia de 1,65 V", "1,5 h", "4.7 y apartado 6 (2)")
    h.seccion("Objetivo")
    h.parrafo("Soldar la referencia de 1,65 V, las resistencias de medida y el ADS1115. **R20, R23, R24 y R32 son de 0,1 %: las has medido en la hoja 1.**")
    h.seccion("Material")
    h.casillas(["R20, R23, R24, R25, R26, R32 · C12, C19 a C23 · D5, D6, D7, D8, D9", "ADS1115 (U7), ya probado suelto (0x48)", "Tabla de piezas de la placa B, polímetro"])
    h.seccion("Pasos")
    h.casillas([
        ("Suelda las resistencias, los diodos y los condensadores. Diodos: banda en la patilla 1. **D5 hacia VBIAS, D6 hacia ANILLO, D8 hacia +3V3, D9 hacia VDIV.** D7 no tiene sentido (es bidireccional).", "4.7, 2.2"),
        "El electrolítico C19, al final (pata larga en la patilla 1, franja a GND).",
        ("Mide los puntos de la tabla **antes de soldar U7**. Sin batería.", "6, comprobación 2"),
        ("Suelda U7. Lee antes el nombre de sus pines: VDD va en la patilla 1.", "4.7"),
        ("Quita los hilos provisionales y limpia sus agujeros con la malla.", "4.12"),
    ], numerar=True)
    h.seccion("Comprobaciones sin pilas (comprobación 2)")
    h.tabla([["Punto", "Debe dar", "Vale entre", "Medido"],
             ["+3V3 de la placa B sola (C12.1) y GND", "2,0 kΩ (R23 + R24)", "1,9 a 2,1 kΩ", ""],
             ["VBIAS (C19.1) y GND", "≈ 1 kΩ", "0,9 a 1,01 kΩ", ""],
             ["VDIV (R32.1) respecto a VBIAS", "100 kΩ (±0,1 %)", "99,5 a 100,5 kΩ", ""],
             ["ANILLO (R20.1) respecto a VBIAS", "≈ 1 kΩ", "0,9 a 1,01 kΩ", ""],
             ["HV_IN (FB2.1) y GND", "9,2 kΩ", "8,7 a 9,7 kΩ", ""],
             ["HV_IN_MED (C24.1) y GND", "18,3 kΩ", "17,4 a 19,3 kΩ", ""]], [68, 42, 42, 38], pt=9.5)
    h.parrafo("Las medidas con corriente (VBIAS y las entradas del ADS1115 a 1,65 V) se hacen en la hoja 13, con las dos placas unidas.", pt=9.5, color=GRIS)
    h.dibujo_placa("B", {"R20", "R23", "R24", "R25", "R26", "R32", "C12", "C19", "C20", "C21", "C22", "C23", "D5", "D6", "D7", "D8", "D9", "U7"}, "Placa B: piezas de esta sesión")
    h.parar(["una resistencia de 0,1 % no da entre 99,5 % y 100,5 % de su valor;",
             "alguna medida sale muy por debajo de la tabla: hay un corto (lupa y malla);",
             "hay generador conectado: no debe haberlo."])
    h.cierre()
    return h


def hoja10():
    h = H(10, "Antena de 165 mm y módulos de fuera de las placas", "1,5-2 h", "8.1, 4.12 y apartado 5")
    h.seccion("Objetivo")
    h.parrafo("Hacer la antena y preparar las puntas de cable del **momento 1** (con la pieza suelta). Después, probar los módulos en la mesa con los programas. **La antena se hace antes de dar corriente a la placa A.**")
    h.seccion("Material")
    h.casillas(["Latiguillo (y el de repuesto) · hilo flexible de silicona · termorretráctil", "BME280, microSD, GPS · cables de esta sesión, con sus etiquetas", "Polímetro, regla y soldador de punta fina"])
    h.seccion("Pasos: la antena (W48)")
    h.casillas([
        ("Corta el latiguillo a unos **50 mm desde el conector pequeño**. Quita 8 mm de funda, corta la malla y deja 4 mm de alma al aire. **La malla no puede tocar el alma.**", "8.1"),
        ("Suelda el hilo **al alma** y tapa la unión con termorretráctil. Córtalo a **165 mm, medidos desde donde acaba la malla**.", "8.1"),
        ("Encaja el conector en la radio, recto, hasta que haga «clic». Se queda puesto.", "8.1"),
    ], numerar=True)
    h.seccion("Pasos: los módulos")
    h.casillas([
        ("BME280: puentes **M01** (U6.5 con U6.1) y **M02** (U6.6 con U6.2: dirección 0x76). Los cables W32 a W35 se sueldan al final (momento 5).", "5"),
        ("Pasa los programas 01 a 08 **en la mesa**, con cables de prueba. Sin tapón y sin generador. Antes de enchufar el USB: **tapón quitado y generador desenchufado (J2)**.", "15"),
        ("**Cada cable:** pita de punta a punta y no pita con GND (salvo los de GND).", "5"),
    ], numerar=True)
    h.seccion("Comprobaciones")
    h.tabla([["Qué", "Debe dar", "Medido"],
             ["Antena: alma y malla del latiguillo", "no pita", ""],
             ["Antena: de donde acaba la malla a la punta", "165 mm (±1 mm)", ""],
             ["M01 y M02 en el BME280", "pitan; CSB con SDO no pita", ""],
             ["Programas 01 (I2C: 0x76 y 0x48) a 08", "OK", ""]], [96, 58, 36], pt=9.5)
    h.parar(["la Ra-02 va a encenderse **sin antena** (se estropea): nunca;",
             "la malla del latiguillo toca el alma: corta y repite;",
             "un cable de GND no pita o uno de señal pita con GND;",
             "se carga un programa con el tapón puesto o el generador conectado."])
    h.cierre()
    return h


def hoja11():
    h = H(11, "El conducto: anillo, hilo y separación (montaje, pasos 1 a 5)", "2 h", "9 (9.1 a 9.5) y 11.2 (pasos 1-5)")
    h.seccion("Objetivo")
    h.parrafo("Hacer el anillo de aluminio, tensar el hilo de nicrom y dejar el conducto montado con **12 mm** de separación. Se regula de **8 a 12 mm**: con más no quedan 20 mm libres encima del hilo. **El generador está desconectado y guardado aparte.**")
    h.seccion("Material")
    h.casillas(["Tubo de aluminio de 4 mm, unos 141 mm; cilindro de 45 mm para doblarlo; lima", "Unos 150 mm de nicrom de 0,05 mm (desnudo) y el enchufe torneado", "Galga de 12 mm, comprobada con el calibre", "Base del conducto y soporte del hilo impresos **[PENDIENTE: aún no existen]**", "Cuatro varillas de nailon con tuercas · dos varillas de acero de 118,8 mm con tuerca · fijador de roscas **azul**"])
    h.seccion("Pasos")
    h.casillas([
        ("**Anillo:** dobla el tubo en círculo de 45 mm **sin aplastarlo** y lima las rebabas. Une ya el primer trozo de W46: dentro no llega el soldador. **[PENDIENTE: decidir cómo se une al aluminio.]**", "9.1"),
        ("**Hilo:** pásalo por las seis clavijas del soporte, fuera del conducto. Los dos extremos, apretados en el enchufe. **[PENDIENTE: probar esta unión con el mentor.]**", "9.2, 9.3"),
        ("**Paso 1.** Base boca arriba. **Paso 2.** Mete el anillo **inclinado unos 15°**, primero el lado contrario al canal, y túmbalo. Enhebra W46 por su canal.", "11.2"),
        ("**Paso 3.** Varillas de nailon desde arriba, con una gota de pegamento. Espera a que seque.", "11.2"),
        ("**Paso 4.** Soporte del hilo con sus tuercas. Gíralas hasta que la galga de 12 mm entre justa en tres puntos.", "9.4, 11.2"),
        ("**Paso 5.** Varillas de acero desde abajo. La tuerca de abajo lleva **fijador** y queda hundida en la base.", "11.2, 11.3"),
    ], numerar=True)
    h.seccion("Comprobaciones")
    h.tabla([["Qué", "Entre", "Debe dar", "Vale", "Medido"],
             ["Sin corto", "HILO y ANILLO", "OL, sin pitido", "OL", ""],
             ["Hilo entero", "enchufe y el extremo del hilo", "continuidad", "no OL", ""],
             ["Anillo unido a W46", "anillo y punta de W46", "menos de 1 Ω", "< 1 Ω", ""],
             ["Diámetro del anillo", "al centro del tubo", "45 mm", "± 1 mm", ""],
             ["Separación hilo-anillo", "galga, tres puntos a 120°", "12 mm", "entra justa", ""],
             ["Base sobre la mesa", "—", "no cojea", "plana", ""]], [38, 48, 34, 38, 32], pt=9.5)
    h.parar(["hilo y anillo pitan (están en contacto): separa y repite;",
             "el anillo tiene una arista o punta: ahí saltará la chispa;",
             "el hilo está flojo, roto o con nudos que sobresalen;",
             "alguien quiere probar con el generador: **no, sin el mentor**."])
    h.cierre()
    return h


def hoja12():
    h = H(12, "El núcleo y la caja de alta tensión, SIN encender (pasos 6 a 16)", "2 h + secado", "4.13, 10 y 11.2 (6-16)", hv=True, color="#b71c1c")
    h.seccion("Objetivo")
    h.parrafo("Meter el generador y sus resistencias en el núcleo, cerrar la caja y unir las dos mitades. **El generador se queda desenchufado: su conector, J2, separado.** Las pruebas con alta tensión se hacen aparte, con el mentor.")
    h.seccion("Antes de empezar (todos)")
    h.casillas(["Está el **mentor** presente. Como mucho tres alumnos en la zona; nadie trabaja solo.", "Mesa aislante, seca, sin metales sueltos, sin líquidos ni disolventes. Gafas puestas.", "No hay batería en la mesa. La **varilla de descarga** sí está.", "Nadie con marcapasos u otro implante en la sala."])
    h.seccion("Pasos")
    h.casillas([
        ("**J2:** mide el macho (máx. 8,0 × 5,1 × 3,9 mm). Anillo **violeta** en los dos extremos de W42. Corta 22 mm con la hembra y 45 mm con el macho. La hembra, para la placa B.", "4.13"),
        ("Generador: cinta de cobre con **un solo cable de masa** (W47), sin cerrarla en espira, y Kapton encima. Suelda la mitad de J2 con el **macho** (W42 y W43) y ponle un capuchón de termorretráctil.", "4.13, 10"),
        ("**Paso 6.** Generador en su caja, desde arriba. **Paso 7.** R30 y R31, ya soldadas entre sí y con W45, por su canal. Se cogen **por las patillas**.", "11.2"),
        ("**Pasos 8 y 9.** Núcleo boca abajo: R33, R34, R35, W49 y W44. **Mide los 990 kΩ. El mentor mira las soldaduras.**", "11.2"),
        ("**Pasos 10 y 11.** U1 entre sus pestañas y la tira de níquel en el fondo del hueco de la batería, soldada a B−.", "11.2"),
        ("**Pasos 12 y 13.** Separador y tapa de la caja, con un cordón de **silicona neutra**. Déjala secar lo que diga el bote.", "11.2"),
        ("**Ensayo de la silicona:** sujeta el núcleo y cuelga **3 kg** del separador durante un minuto.", "11.2"),
        ("**Paso 14.** BME280, con M01 y M02 ya hechos.", "11.2"),
        ("**Paso 15.** Baja el núcleo sobre la base, guiado por las varillas. El pin de W44 entra solo en el enchufe del hilo.", "11.2"),
        ("**Paso 16.** Tuercas de en medio, con los terminales de W50 y W51 debajo. **Sin fijador:** metal contra metal. Después, termorretráctil en las varillas.", "11.2, 11.3"),
    ], numerar=True)
    h.seccion("Comprobaciones, sin batería (comprobación 9)")
    h.tabla([["Qué", "Debe dar", "Medido"],
             ["HV_OUT (W49) y HILO (W44), antes de cerrar", "990 kΩ (940 a 1.040 kΩ)", ""],
             ["HILO y ANILLO", "OL: no pita", ""],
             ["Cinta de cobre: solo W47 la une a GND, y no toca el cable de −HV", "se cumple", ""],
             ["Paredes de alta tensión: 3 mm macizos, o 20 mm de aire", "se cumple", ""],
             ["Silicona: 3 kg durante un minuto", "no se mueve", ""],
             ["Cada varilla de acero con su cable, W50 o W51", "menos de 1 Ω", ""]], [100, 54, 36], pt=9.5)
    h.parar(["**cualquier duda sobre qué se hace: para y pregunta al mentor**;",
             "la suma de R33, R34 y R35 no da unos 990 kΩ;",
             "la silicona se despega: se limpia, se pega con epoxi y se repite el ensayo;",
             "J2 está enchufado o el macho no lleva su capuchón;",
             "el mentor no está presente."])
    h.cierre("Anota en el cuaderno qué se hizo y que **no** se encendió.")
    return h


def hoja13():
    h = H(13, "Tapa, placas, cables y cierre (pasos 17 a 32)", "2 × 2 h", "4.12, 4.14, 5, 6, 11.2 y 11.3", hv=True, color="#b71c1c")
    h.seccion("Objetivo")
    h.parrafo("Unir la tapa y las dos placas con los cables, comprobarlo **todo** abierto, y cerrar. **Primera sesión:** pasos 17 a 24. **Segunda:** pasos 25 a 32. Las piezas impresas aún no existen: antes hay que hacer un ensayo en seco, sin soldar.")
    h.seccion("Primera sesión, en la mesa")
    h.casillas([
        ("**Pasos 17 y 18.** Tapa boca abajo. Tuercas de la tapita en sus huecos, con una gota de pegamento.", "11.2"),
        ("**Pasos 19 a 21.** GPS de lado (antena al cielo), interruptores, LED y zumbador por debajo, y J1 por arriba.", "11.2"),
        ("**Pasos 22 y 23.** Placas A y B en los topes de la tapa. Suelda los cables del **momento 2**: W05 a W08, W18 a W25 y las puntas de W26 a W31, W46, W50 y W51. En la B, también la mitad de J2 con la **hembra** (W42 en FB2.2 y W43 en C18.2).", "4.13, 5, 11.2"),
        ("Abre las placas **como un libro**. Suelda el **momento 4**: W09 a W17, rectos y en orden, y las puntas que faltan en las placas.", "5"),
        ("**Paso 24.** microSD con su tarjeta, de lado. Suelda W36 a W41 (**momento 3**).", "11.2"),
        ("Tacha cada cable en su etiqueta: pita de punta a punta y no pita con GND.", "5"),
        ("Batería con U1 (hilos provisionales), **antena puesta** y sin USB. Comprobaciones de la tabla. Después, programas 01 a 08.", "6, 15"),
    ], numerar=True)
    h.seccion("Comprobaciones con las placas abiertas (4, 7 y 8)")
    h.tabla([["Qué", "Entre", "Debe dar", "Vale entre", "Medido"],
             ["LED rojo D2: tapón quitado / puesto", "—", "apagado / encendido", "—", ""],
             ["12 V, tapón puesto", "C16.1 y GND", "12 V", "11,5 a 12,5 V", ""],
             ["HV_IN y LED ámbar D3", "FB2.1 y GND", "0 V; apagado", "menos de 2 V", ""],
             ["3,3 V", "U4.30 y GND", "3,3 V", "3,2 a 3,4 V", ""],
             ["RADIO_ACTIVA, S2 cerrado / abierto", "U4.10 y GND", "0 V / 3,3 V", "—", ""],
             ["VBIAS, AIN0, AIN1 y A3", "C19.1, U7.7, U7.8 y U7.10", "+3V3 / 2", "1,64 a 1,66 V", ""],
             ["A2 (HV_IN_MED)", "U7.9 y GND", "0 V", "0 V", ""]], [56, 46, 34, 30, 24], pt=9)
    h.seccion("Segunda sesión: cerrar (con el mentor)", color=ROJO)
    h.casillas([
        ("**Paso 25.** Pega el macho de J2 sobre la tapa de la caja con Kapton. Baja las dos placas **a la vez** y saca el macho **por encima de la placa B**. Suelda desde fuera el **momento 5**: W01, W03, W04, W32 a W35, W45, W47, W50, W51 y el empalme de W46.", "5, 11.2"),
        ("Mete la celda un momento y repite las comprobaciones 3 a 8. Carga el **programa definitivo**. Saca la celda y quita el USB.", "4.14, 15"),
        ("Empuja las placas **hacia fuera** y pon en cada una **cuatro puntos de silicona neutra**, a 1 cm de las esquinas. Deja secar.", "11.2"),
        ("**Lo último, con el mentor, sin batería, sin USB y con el tapón quitado: enchufa J2** (violeta con violeta) y dale una vuelta de Kapton. **Lo miran dos personas.** No se enciende.", "4.14"),
        ("**Pasos 26 a 29.** Funda desde arriba, sin pellizcar cables. Celda con el **negativo hacia abajo**, con S1 en OFF. Tapita y sus dos tornillos.", "11.2"),
        ("**Paso 30.** Tuercas de ojo con **una gota de fijador azul dentro de la tuerca** y una **marca de rotulador** de la tuerca a la varilla. Las de W50 y W51, sin fijador.", "11.3"),
        ("**Paso 31.** Mira que entra el conector USB (su otro extremo, sin enchufar a nada), quítalo y tapa la ventana con «GENERADOR CONECTADO». **Paso 32.** El tapón, solo justo antes del vuelo y con permiso.", "11.2"),
    ], numerar=True)
    h.seccion("Comprobaciones con el CanSat cerrado")
    h.tabla([["Qué", "Debe dar", "Medido"],
             ["Cada tuerca de ojo y GND, con el fijador seco", "menos de 1 Ω", ""],
             ["Altura del cuerpo, sin tuercas de ojo ni antena", "≤ 115 mm", ""],
             ["Diámetro, en varios puntos", "≤ 66 mm", ""],
             ["Agitado (R9): ruidos sueltos", "ninguno", ""]], [92, 62, 36], pt=9.5)
    h.parar(["algo falla con las placas abiertas: **no se cierra**;",
             "alguien va a enchufar J2 sin el mentor, con batería, con USB o sin haber cargado el programa;",
             "una placa no baja por el carril o la funda pellizca un cable;",
             "supera 115 mm de alto o 66 mm de diámetro;",
             "algo suena suelto al agitar."])
    h.cierre()
    return h


def hoja14():
    h = H(14, "Estación de tierra y antena Yagi", "2 h", "13, 8.2 y tierra.pdf")
    h.seccion("Objetivo")
    h.parrafo("Montar el receptor (ESP32 + Ra-02 + SMA) y la Yagi de tres elementos. Usa **los mismos seis pines de radio** que el CanSat. Se alimenta del USB del portátil.")
    h.seccion("Material")
    h.casillas(["ESP32 y Ra-02, placa pequeña, zócalos, conector SMA hembra (J1), C1 (47 µF 16 V) y C2 (100 nF)", "Hilos de señal, 3V3 y GND (tabla de la guía, apartado 13) · coaxial de 50 Ω (RG-316; vale RG-174) con SMA macho", "Tubos o varillas de 4 a 6 mm para los elementos, brazo de unos 400 mm, calibre y sierra pequeña"])
    h.seccion("Pasos")
    h.casillas([
        ("Placa: zócalos de ESP32 y Ra-02 y SMA hembra (centro a ANT, carcasa a GND). C1 (+ a 3V3) y C2 entre 3V3 y GND, **junto a la Ra-02**.", "13"),
        ("Cablea: GPIO18-SCK(3), GPIO19-MISO(4), GPIO23-MOSI(5), GPIO5-NSS(6), GPIO4-RST(7), GPIO34-DIO0(8), 3V3-1, GND-2. **Error típico: cruzar MISO y MOSI.**", "13"),
        ("Yagi: corta los elementos unos milímetros largos y recorta midiendo **desde el centro**: reflector 333 mm, dipolo 327 mm, director 293 mm (est.), separación 138 mm entre elementos.", "8.2"),
        ("**Antes de conectar el USB:** 3V3 y GND no deben pitar entre sí (con C1 y C2 la lectura sube). Conecta el USB **solo con la antena puesta**.", "13"),
    ], numerar=True)
    h.seccion("Comprobaciones")
    h.tabla([["Qué", "Debe dar", "Vale", "Medido"],
             ["3V3 y GND de la Ra-02 sin USB", "no pita; la resistencia sube", "no pita", ""],
             ["3V3 y GND de la Ra-02 con USB y antena", "3,3 V", "3,2 a 3,4 V", ""],
             ["Reflector, dipolo, director (desde el centro)", "333, 327 y 293 mm (est.)", "± 1 mm", ""],
             ["Separación reflector-dipolo y dipolo-director", "138 mm", "± 1 mm", ""]], [78, 46, 32, 32], pt=9.5)
    h.parrafo("**Pendiente:** adaptación a 50 Ω y método de ajuste (se decide con el mentor); la ganancia real (el firmware supone 5-6 dB, est.).", pt=9.5, color=ROJO)
    h.parar(["se va a encender la Ra-02 **sin antena**;", "con el USB conectado hay algo que se calienta;", "3V3 y GND pitan entre sí."])
    h.cierre()
    return h


def hoja15():
    h = H(15, "Pesar, lastre y comprobación final antes del lanzamiento", "1,5-2 h", "14 y 16")
    h.seccion("Objetivo")
    h.parrafo("Pesar el CanSat **completo y con paracaídas** (R2: 300 a 350 g) y repasar la lista final. **Si algo falla, no se lanza.**")
    h.seccion("Pesado")
    h.casillas([
        "Pesa cada pieza al recibirla (balanza de 0,001 g, máx. 200 g) y actualiza hardware/masa.csv; ejecuta tools/masa.py.",
        "CanSat entero con paracaídas en la balanza de 500 g y 0,1 g. **Error típico:** pesarlo sin el paracaídas o con la batería a medias montada.",
        "Si pesa menos de 300 g, añade lastre hasta unos 310 g (sujeto, cerca del eje, lejos de la alta tensión). Si pasa de 340 g, recortad antes de seguir (apartado 14).",
        "Cuélgalo de la brida: debe colgar **recto**; si no, mueve el lastre.",
    ])
    h.tabla([["Dato", "Valor", "Medido"],
             ["Masa calculada", "" + MASA + "", ""],
             ["Exigido por R2", "300 a 350 g con paracaídas (mejor unos 310 g)", ""]], [46, 100, 42], pt=9.5)
    h.seccion("Lista final (apartado 16)")
    h.casillas([
        "**Físico:** altura ≤ 115 mm, Ø ≤ 66 mm, nada por los lados (R1) · antena, enganche y paracaídas plegado ≤ 45 mm por arriba · peso 300-350 g · ensayo de 5,1 kg (50 N) aguantado · todo sujeto, nada suelto (R9) · **marcas de las tuercas de ojo sin mover** · batería fácil de cambiar (R4).",
        "**Electrónica:** S1 (R5) y S2 (R11) accesibles y probados en las dos posiciones · tapón quitado: BAT_HV, +12V_HV y HV_IN = 0 V y LED rojo apagado · tapón puesto: LED rojo, 12 V, HV_IN 0 V · BAT_MED = VBAT/2; +5V de 4,6 a 5,1 V; +3V3 de 3,2 a 3,4 V; VBIAS = +3V3/2 · programas 01 a 08 OK, cerrado y sin J2 · batería cargada (4,2 V) · microSD en FAT32 · frecuencia de radio asignada puesta en config.h (R10, P10) e igual en tierra.",
        "**Alta tensión (con el mentor):** permiso de la organización (P1) **o** plan B: volar sin tapón (D10) · hilo tenso, nada metálico cerca, 20 mm de aire o 3 mm de PLA · programa cargado con J2 desenchufado · **J2 lo último**, sin batería, USB ni tapón, visto por dos · varillas a GND (< 1 Ω) · generador sujeto · varilla de descarga a mano. **[PENDIENTE: permiso escrito.]**",
        "**Estación de tierra:** Yagi montada y con la antena **antes** de encender · recibe tramas y el botón de apagar el propulsor funciona.",
        "**Antes de despegar:** hoja «El día del lanzamiento» de montaje-y-pruebas.md repasada.",
    ])
    h.parar(["pesa menos de 300 g o más de 350 g sin resolverlo;", "falla una sola casilla de la lista final;", "no hay permiso por escrito para volar con alta tensión y el tapón está puesto."])
    h.cierre()
    return h


def pagina_indice(hojas, total_paginas):
    fig, ax = nueva_pagina()
    caja(ax, 0, 0, 210, 24, fc="#263238", ec="none")
    rotulo(ax, 10, 12, "Hojas de montaje del CanSat", pt=19, color="white", negrita=True)
    rotulo(ax, 10, 19, "Una hoja por sesión de 1 a 2 horas · Newton_CanSat · no sustituyen a la guía: indican el apartado", pt=9, color="white")
    y = 30.0
    y = texto(ax, 10, y, "**Orden recomendado.** Las hojas dependen unas de otras (cada una usa lo soldado y comprobado en la anterior). **Hoy no hay nada comprado, montado ni ensayado**: todo está por hacer. Lo marcado [PENDIENTE] falta por medir o decidir.", 190, pt=10) + 2
    filas = [["Hoja", "Sesión", "Tiempo", "Guía"]]
    for h in hojas:
        filas.append([str(h.num), h.titulo + (" (alta tensión)" if h.hv else ""), h.tiempo, h.guia])
    filas.append(["—", "Paracaídas: cálculo, patrón y hoja de costura (paracaidas.pdf)", "1-2 h", "12"])
    filas.append(["—", "Prueba de papel y etiquetas de cables (plantillas-placas-1a1.pdf, etiquetas-cables.pdf)", "—", "3, 5"])
    y = tabla(ax, 10, y, filas, [14, 120, 20, 36], pt=9) + 5
    rotulo(ax, 10, y + 4, "Reglas de la mesa (valen en todas las hojas)", pt=11, negrita=True)
    y += 7
    for s in ["Se suelda siempre **sin batería conectada** y sin el USB puesto.", "Una pieza nueva en la mesa, una pieza que se comprueba antes de soldar.", "Pelo largo recogido, manos limpias, nada de comida ni bebida. Gafas al soldar y al cortar patillas.", "Si algo huele raro, se desenchufa todo y se avisa al mentor.", "**Alta tensión:** nada se enciende sin el mentor presente; en vuelo, solo con permiso escrito de la organización."]:
        y = texto(ax, 14, y, "• " + s, 184, pt=9.5) + 1
    ax.text(10, 297 - 7, "Newton_CanSat · tools/imprimir_hojas.py · docs/guia-de-montaje.md", fontsize=6.5, color=GRIS, va="baseline")
    return fig


def generar():
    hojas = [hoja1(), hoja2(), hoja3(), hoja4(), hoja5(), hoja6(), hoja7(), hoja8(), hoja9(), hoja10(), hoja11(), hoja12(), hoja13(), hoja14(), hoja15()]
    for h in hojas:
        h.pies(len(hojas))
    figs = [pagina_indice(hojas, 0)]
    for h in hojas:
        figs += h.figs
    return hojas, figs


def main():
    hojas, figs = generar()
    ruta = guardar_pdf(SALIDA / "hojas-de-montaje.pdf", figs, "Hojas de montaje del CanSat (Newton_CanSat)", "Hojas de montaje por sesión")
    print("Escrito", ruta, f"({len(figs)} páginas, {len(hojas)} hojas)")


if __name__ == "__main__":
    main()
