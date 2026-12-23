"""Hojas de montaje (una por sesión de 1-2 h) -> documentos/imprimir/hojas-de-montaje.pdf

Uso:  .venv/Scripts/python.exe tools/imprimir_hojas.py

Salen de docs/guia-de-montaje.md: cada hoja dice a qué apartado de la guía corresponde y NO la sustituye.
Los dibujos de las placas salen de tools/dibujos.py (vía imprimir_placas.py) y los de cableado, de docs/img/.
Las resistencias de la hoja 1 salen de docs/tabla-de-pines.md (valores) con las tolerancias de la guía (apartado 2.1).
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import matplotlib.image as mpimg  # noqa: E402
import imprimir_placas as P  # noqa: E402
import dibujos as D  # noqa: E402
from imprimir_comun import (GRIS, NEGRO, RAIZ, ROJO, SALIDA, alto_tabla, alto_texto, caja, casilla, guardar_pdf, nueva_pagina, rotulo, tabla, texto)  # noqa: E402

IMG = RAIZ / "docs" / "img"
COLOR = "#1565c0"
MARGEN_INF = 14.0
AVISO_HV = "ALTA TENSIÓN: nada se enciende sin el mentor presente. En vuelo, solo con permiso escrito de la organización [PENDIENTE: P1]. El generador se conecta el último y esta hoja NO lo enciende."


def coma(x, d=2):
    return f"{x:.{d}f}".replace(".", ",")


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
        texto(ax, 52, 5.0, self.titulo, 112, pt=13, color="white", negrita=True, interlineado=1.15, maxlineas=2)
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
        piezas = P.cargar_placas()[placa]
        sel = [p for p in piezas if p.ref in refs]
        assert sel, f"hoja {self.num}: ninguna pieza de {refs} en la placa {placa}"
        x0 = min(P.caja_mm(p)[0] for p in sel) - 5
        x1 = max(P.caja_mm(p)[0] + P.caja_mm(p)[2] for p in sel) + 5
        y0 = min(P.caja_mm(p)[1] for p in sel) - 5
        y1 = max(P.caja_mm(p)[1] + P.caja_mm(p)[3] for p in sel) + 5
        x0, y0 = max(x0, -6.0), max(y0, -5.0)
        x1, y1 = min(x1, P.ANCHO + 6.0), min(y1, P.ALTO + 6.0)
        w, hh = x1 - x0, y1 - y0
        zoom = min(ancho / w, 170.0 / hh)
        zoom = min(zoom, 2.2)
        wp, hp = w * zoom, hh * zoom
        self.espacio(hp + 12)
        rotulo(self.ax, 10, self.y + 3.5, titulo, pt=9, negrita=True)
        self.y += 6
        a2 = self.fig.add_axes([10 / 210, 1 - (self.y + hp) / 297, wp / 210, hp / 297])
        a2.set_xlim(x0, x1)
        a2.set_ylim(y1, y0)
        a2.axis("off")
        k = max(zoom, 1.0) ** 0.5
        P.dibujar_placa(a2, piezas, cara, placa, 0.0, 0.0, resaltar=set(refs), zona=True, corte=False, pt=5.0 * zoom, ref_pt=5.0 * zoom, lw_escala=k)
        for t in a2.texts:
            t.set_clip_on(True)
        self.ax.text(10 + wp + 4, self.y + 3, "Escala: ×" + coma(zoom, 1) + " (no es 1:1; las plantillas 1:1 están en\nplantillas-placas-1a1.pdf). Rayado rojo: zona frente a\nla caja de alta tensión (sin soldaduras).\nPiezas de esta sesión en color; el resto, atenuadas.", fontsize=7.5, color=GRIS, va="top")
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
        self.espacio(35)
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
        ("Transistores, mirando la pieza **de frente**: IRF9540N (Q1, Q2): G, D, S de izquierda a derecha, y comprueba que pone **IRF9540N y no IRF540N** (ese es de canal N y no sirve). BC547B (Q3, Q4, Q5): con la cara plana hacia ti, C, B, E.", "2.3"),
        "Anota en el cuaderno cualquier pieza que no sea la de la lista de materiales o que falte.",
    ], numerar=True)
    h.seccion("Comprobaciones")
    h.parrafo("Cada resistencia, en la tabla siguiente. Vale si la lectura cae dentro de la tolerancia. El polímetro tiene su propia resistencia (unos 10 MΩ): en valores muy altos lee algo menos.", pt=10)
    h.tabla(filas_resistencias(), [16, 36, 36, 62, 40], pt=9.5)
    h.parar(["una resistencia sale fuera de su tolerancia (5 %, o 0,5 % en R20, R23, R24, R32): no se suelda; apunta cuál y pide repuesto al mentor;",
             "un transistor pone IRF540N (sin 9), o no sabes qué patilla es cuál: no se suelda hasta aclararlo;",
             "una pieza huele raro, está quemada o rota: se aparta y se avisa."])
    h.cierre()
    return h


def hoja2():
    h = H(2, "Recibir las piezas (2): módulos, MT3608 a 12,0 V, cables y pesar", "2 h", "2.4, 2.5, 2.6, 14")
    h.seccion("Objetivo")
    h.parrafo("Que cada módulo sea el de la lista y esté anotado; dejar el **MT3608 ajustado a 12,0 V** (sin nada conectado a su salida); cortar y estañar los cables; pesar cada pieza (P9).")
    h.seccion("Material")
    h.casillas(["Todos los módulos y su lista de materiales", "Polímetro (tensión continua, 20 V), destornillador pequeño de plástico", "Batería cargada o fuente de 3,7 a 5 V, y cables de prueba (solo para el MT3608)", "Balanza de 0,001 g (aguanta 200 g) y hoja de hardware/masa.csv", "Cable de silicona 26 AWG (colores) y 22 AWG (rojo y negro), pelacables, estaño, barniz", "Bolsas con F1 y F2 y rotulador"])
    h.seccion("Pasos")
    h.casillas([
        ("Mira cada módulo con la tabla de abajo, haz una foto de su serigrafía y apunta el resultado en el cuaderno.", "2.4"),
        ("**U10 (generador): no se abre ni se modifica.** Se guarda aparte, con su cable de 12 V sin conectar y sin enchufar nada.", "2.4"),
        ("**MT3608 (U3), solo sobre la mesa:** con la **salida sin nada conectado**, alimenta IN+ e IN− (batería o 3,7 a 5 V). **Mira la polaridad dos veces.** Polímetro en tensión continua, 20 V, en OUT+ y OUT−.", "2.5"),
        ("Gira poco a poco el tornillo con el destornillador de plástico hasta que marque 12,0 V. Si sube, sigue en ese sentido; si baja, al revés. **No gires deprisa:** pasarse de tensión rompe C16, los transistores o el generador.", "2.5"),
        ("Quita la alimentación, espera unos segundos y vuelve a dar: tiene que volver a salir 12,0 V. Fija el tornillo con una gota de **barniz**.", "2.5"),
        ("Corta cada cable a la longitud de la tabla de cables **más 20 mm**, pela 3 mm y estaña la punta. Un cable estañado se suelda mucho mejor. Pega las etiquetas (etiquetas-cables.pdf).", "2.6"),
        ("F1 (1,85 A, MF-R185) y F2 (0,5 A, MF-R050) se parecen: **márcalos con rotulador** y comprueba la referencia en la bolsa. No tienen polaridad.", "2.6"),
        ("Pesa cada pieza al recibirla y escribe el valor en hardware/masa.csv: **el mismo número** en min, nominal y max cuando es medida real.", "14"),
    ], numerar=True)
    h.seccion("Qué mirar en cada módulo")
    h.tabla([["Módulo", "Comprobar", "OK"],
             ["ESP32 (U4)", "De 30 pines (no 38). Nombres impresos como los de la tabla de pines. Cuenta las patillas desde la antena. **Mide la separación entre sus dos filas de pines.**", "☐"],
             ["Ra-02 (U5)", "De 433 MHz (las de 868 y 915 MHz son iguales por fuera) y con adaptador de 2,54 mm", "☐"],
             ["BME280 (U6)", "BME280 y no BMP280 (este no mide humedad)", "☐"],
             ["ADS1115 (U7)", "ADS1115 y no ADS1015. Dirección 0x48 con ADDR a GND", "☐"],
             ["microSD (U8)", "De 3,3 V **sin** regulador de 5 V", "☐"],
             ["GPS BN-220 (U9)", "Trae su cable. No el BN-220T ni el «Dual»", "☐"],
             ["Pololu U3V16F5 (U2)", "El de 5 V fijo. El orden de sus tres patillas (VIN, GND, VOUT) **se comprueba con la serigrafía**", "☐"],
             ["Protección (U1)", "Cuatro pads B+, B−, P+, P−; solo protección (no un cargador TP4056)", "☐"]], [34, 144, 12], pt=9.5)
    h.seccion("Comprobaciones")
    h.tabla([["Qué se mide", "Entre", "Debe dar", "Vale entre", "Medido"],
             ["MT3608 sin carga", "OUT+ y OUT−", "12,0 V", "11,9 a 12,1 V", ""],
             ["MT3608 tras quitar y volver a dar la alimentación", "OUT+ y OUT−", "12,0 V", "11,9 a 12,1 V", ""]], [52, 34, 24, 40, 40], pt=9.5)
    h.parar(["el MT3608 da más de 12,1 V y no baja al girar, o el polímetro marca 0 V con la entrada puesta;",
             "algo se calienta, huele o la batería está caliente o hinchada: se desconecta y se avisa al mentor;",
             "el módulo no es el de la lista (ESP32 de 38 pines, Ra-02 de 868/915 MHz, microSD con regulador de 5 V...): se aparta y se avisa;",
             "alguien va a conectar el generador (U10) a algo: no. Solo con el mentor y al final."])
    h.cierre()
    return h


def hoja3(piezas):
    h = H(3, "Probar que todo cabe y medir el generador (sin soldar, sin cortar)", "1-1,5 h", "3, 4.1, Apéndice B")
    h.seccion("Objetivo")
    h.parrafo("Colocar las piezas **reales** sobre las plantillas 1:1 y medir lo que hoy es supuesto. **No se corta ni se suelda nada hoy.** Decisión ya tomada: placas a 15 mm del centro y recortadas a unos **54,8 mm**, pero **solo después de medir el generador real**. Hoy se queda todo **PROVISIONAL**.")
    h.seccion("Material")
    h.casillas(["plantillas-placas-1a1.pdf impreso al 100 % (comprueba la regla de 50 mm con una regla)", "Placas perforadas sin cortar y todas las piezas recibidas", "Calibre (pie de rey) y regla", "Generador (U10) **desconectado y sin enchufar a nada**: solo se mide, con el mentor presente"])
    h.seccion("Pasos")
    h.casillas([
        "Imprime las plantillas, mide la raya de 50 mm y 11 agujeros seguidos (deben medir 25,4 mm). Si no, no sigas.",
        ("Coloca cada pieza sin soldar encima de su rectángulo en la plantilla de la placa A y de la B. **Está bien si** no hay dos piezas que se toquen y los módulos no sobresalen de la placa.", "3"),
        ("Mide el ESP32 con el calibre: largo, ancho, **separación entre filas de pines** y altura con zócalo. Anota en la tabla de abajo.", "3"),
        ("Mide Ra-02 con adaptador, ADS1115, MT3608, Pololu y el resto de módulos grandes. Anota.", "3"),
        ("**Mide el generador real** (largo, ancho, fondo, por dónde salen sus cables). Con el mentor; sin conectarlo.", "11.1"),
        "Mira en la plantilla la **zona rayada frente a la caja de alta tensión**: ahí solo quedan 0,4 mm entre placa y caja y no puede haber soldaduras. Anota qué piezas caen dentro (la hoja de abajo las lista).",
        "Con todo anotado, **no cortes**: lleva las medidas a Ricardo para decidir (si el generador mide más de 25 × 21 mm, la caja crece y la placa choca).",
        ("Solo cuando el generador esté medido y la distribución decidida: cortar las dos placas a **54,8 mm** de ancho (sierra fina, lijar bordes, marcar letras y números). **[PENDIENTE: no cortar todavía.]**", "4.1"),
    ], numerar=True)
    h.seccion("Qué hay que medir")
    h.tabla([["Dato", "Valor hoy", "Origen", "Medido"],
             ["ESP32: separación entre filas de pines", "10 agujeros = 25,4 mm", "supuesto", ""],
             ["ESP32: largo × ancho × alto con zócalo", "51,5 × 28,3 mm dibujado; Joy-it: 48 × 26 × 11,5 mm", "hoja de datos / estimado", ""],
             ["Ra-02 con adaptador", "22 × 18 × 3 mm", "supuesto", ""],
             ["ADS1115", "28 × 17 × 4 mm", "ficha de tienda (alto supuesto)", ""],
             ["MT3608", "37 × 17 × 14 mm", "supuesto", ""],
             ["Pololu U3V16F5 y orden de patillas", "13,1 × 8,1 × 3 mm", "ficha del fabricante", ""],
             ["Generador: largo × ancho × fondo", "42 × 25 × 21 mm", "supuesto (anuncio)", ""],
             ["Aire entre placa y caja de alta tensión", "0,4 mm", "calculado", ""]], [58, 54, 44, 34], pt=9)
    zA = ", ".join(sorted(p.ref for p in P.piezas_en_zona(piezas["A"], "A")))
    zB = ", ".join(sorted(p.ref for p in P.piezas_en_zona(piezas["B"], "B")))
    h.parrafo(f"**Piezas con patillas dentro de la zona (orientación supuesta):** placa A: {zA}. Placa B: {zB}.", pt=9.5, color=ROJO)
    h.dibujo_placa("A", {p.ref for p in piezas["A"]}, "Placa A, cara de componentes (todas las piezas)", ancho=90.0)
    h.parar(["una pieza no cabe o dos se tocan;",
             "las filas de pines del ESP32 no están a 10 agujeros: la distribución hay que rehacerla (tools/dibujos.py);",
             "el generador mide más de 25 × 21 mm: la caja de alta tensión choca con las placas (mecanica/README.md);",
             "alguien quiere cortar las placas antes de medir el generador."])
    h.cierre()
    return h


def hoja4(piezas):
    h = H(4, "Placa B (1): alimentación de 5 V, sin batería", "1-1,5 h", "4.2, 4.3 y apartado 6 (1 y 2)")
    h.seccion("Objetivo")
    h.parrafo("Soldar la parte baja de la alimentación de 5 V y comprobar, **sin batería**, que no hay cortos. Se suelda **de lo bajo a lo alto**.")
    h.seccion("Material")
    h.casillas(["Placa B (marcadas letras y números), F1, D1, C1 a C4, tira de pines para U2", "Soldador, estaño de 0,8 mm, malla desoldadora, gafas de seguridad, alicates de corte, lupa", "Plantilla de la placa B y polímetro"])
    h.seccion("Pasos")
    h.casillas([
        ("Cómo se suelda **todas** las veces igual: mete la pieza por la cara de componentes y dobla un poco las patas; calienta **a la vez** la pata y la isla unos 2 s; acerca el estaño al contacto (no a la punta) hasta formar un cono; retira estaño y luego soldador; no muevas la pieza unos 3 s; corta la pata sobrante (sujeta el trozo: salta).", "4"),
        ("Suelda F1, D1 (banda donde indica el apartado 2.2: hacia +5V) y los cerámicos C2 y C4.", "4.2"),
        ("Después los electrolíticos C1 (+ a VBAT) y C3 (+ a +5V) y la tira de pines para U2. **Electrolítico al revés = calienta y puede reventar.**", "4.2"),
        "Mira la cara de soldadura (en espejo, plantilla) y revisa con la lupa: soldadura brillante en forma de volcán, sin bolas mates ni puentes entre islas contiguas.",
        ("Comprobaciones de abajo, sin batería y sin USB.", "4.3"),
    ], numerar=True)
    h.seccion("Comprobaciones (apartado 6: 1 y 2, solo lo que ya está soldado)")
    h.tabla([["Qué", "Entre", "Debe", "Vale", "Medido"],
             ["Continuidad (pitido)", "C1.2 y C3.2", "Pita (GND)", "pita", ""],
             ["Fusible F1", "F1.1 y F1.2", "Pita", "pita", ""],
             ["Sin corto (resistencia)", "+5V (C3.1) y GND", "Más de 100 kΩ y subiendo", "> 100 kΩ", ""]], [42, 40, 44, 28, 36], pt=9.5)
    h.parrafo("Las demás filas de las comprobaciones 1 y 2 (VBAT, BAT_HV, +12V_HV...) se hacen cuando estén soldadas sus piezas, en las hojas 6, 7 y 9. **No pases a la batería hasta que den bien.**", pt=9.5, color=GRIS)
    h.dibujo_placa("B", {"F1", "D1", "C1", "C2", "C3", "C4", "U2"}, "Placa B: piezas de esta sesión")
    h.parar(["pita entre +5V y GND, o marca menos de 100 kΩ: hay un corto; revisa puentes de estaño con la lupa y desuelda con la malla. **No pongas la batería**;",
             "D1 o un electrolítico están al revés;",
             "algo se calienta al soldar más de unos segundos: espera y repite."])
    h.cierre()
    return h


def hoja5():
    h = H(5, "Batería, protección, interruptor general y primer encendido de 5 V", "1,5-2 h", "7, 4.4 y apartado 6 (3)")
    h.seccion("Objetivo")
    h.parrafo("Montar el camino de la corriente «batería → protección U1 → F1 → S1 → VBAT» y medir los 5 V. **La batería es lo último que se conecta y lo primero que se desconecta.**")
    h.seccion("Reglas de la batería 18650 (R3)")
    h.viñetas(["**No se cortocircuita.** Los extremos se tapan con cinta al guardarla; se transporta en caja aislante.",
               "**No se suelda sobre la celda.** Se usan contactos de muelle o de lámina. La celda es **sin protección propia**: sin U1 no se conecta.",
               "Se **carga fuera del CanSat**, con cargador de Li-ion de 4,2 V y **vigilada**; nunca de noche ni sin nadie en la sala.",
               "Caliente, hinchada o con olor: se desconecta y se lleva a un recipiente no inflamable (arena), lejos de la gente."], pt=10)
    h.seccion("Material")
    h.casillas(["Batería 18650 cargada, contactos, placa de protección U1, S1, U2 (Pololu)", "Cables W01 a W06 (22 AWG rojo y negro; W01-W02 de 60 mm, W03-W04 de 70 mm, W05-W06 de 90 mm, estimados)", "Placa B de la hoja 4, soldador, polímetro", "Recipiente con arena a mano"])
    h.seccion("Pasos")
    h.casillas([
        ("Mide la celda sola: entre 3,3 y 4,2 V. Si es menos de 3,3 V, **cárgala antes**.", "6, comprobación 3"),
        ("Suelda los cables a los pads de U1 **rápido (menos de 3 s por pad) y sin tocar el chip**: B+ → W01, B− → W02 (a la celda), P+ → W03 (a F1.1) y P− → W04 (a C1.2).", "7"),
        ("S1 es deslizante de 3 patillas y el esquema usa solo dos: la **central y un extremo**. Con el polímetro en pitido, desliza y marca qué extremo pita en cada posición. Suelda W05 (F1.2 → S1.1) y W06 (S1.2 → C1.1).", "7"),
        ("Comprueba con la serigrafía el orden de las patillas de U2 (VIN, GND, VOUT) y pínchalo. **Con S1 en OFF y el tapón quitado**.", "2.4"),
        ("Conecta la batería (contactos provisionales hasta que estén las piezas impresas: **[PENDIENTE: soporte de la celda]**). Pon S1 en ON y mide.", "4.4"),
    ], numerar=True)
    h.seccion("Comprobaciones (apartado 6, n.º 3)")
    h.parrafo("Condiciones: **S1 en ON, tapón quitado y ESP32 sin pinchar.**")
    h.tabla([["Qué", "Entre", "Debe dar", "Vale entre", "Medido"],
             ["Batería sola", "BT1+ y BT−", "3,3 a 4,2 V", "≥ 3,3 V (carga si no)", ""],
             ["Salida protegida", "U1.3 (P+) y U1.4 (P−)", "= la batería", "± 0,05 V", ""],
             ["VBAT con S1 en ON", "S1.2 y GND", "= la batería", "± 0,05 V", ""],
             ["VBAT con S1 en OFF", "S1.2 y GND", "0 V", "0 V", ""],
             ["Salida del elevador", "U2.3 y GND", "5,0 V", "4,75 a 5,25 V (±5 %, est.)", ""],
             ["+5V tras D1", "C3.1 y GND", "unas décimas menos", "4,6 a 5,1 V", ""]], [34, 42, 32, 48, 34], pt=9.5)
    h.parar(["el polímetro marca **negativo** (batería al revés) o un fusible está en el sitio del otro;",
             "U1, la batería o un fusible se calientan, huelen o se hinchan: S1 en OFF, se desconecta y se avisa;",
             "no salen 5 V: apaga, quita la batería y vuelve a la comprobación 1 de la hoja 4 (error típico: S1 en OFF, o U2 con las patillas en otro orden);",
             "la celda marca menos de 3,3 V y no hay cargador vigilado."])
    h.cierre("Anota la tensión de la batería al empezar y al acabar.")
    return h


def hoja6(piezas):
    h = H(6, "Placa B (2): rama de 12 V y tapón de armado (sin generador)", "1,5 h", "4.5, 4.6, 7 y apartado 6 (4)")
    h.seccion("Objetivo")
    h.parrafo("Soldar la rama de 12 V y el tapón J1 y comprobar que **sin tapón no hay 12 V** y que con tapón salen exactamente 12,0 V. **No hay ningún cable ni generador conectado a la salida de 12 V.**")
    h.seccion("Material")
    h.casillas(["MT3608 (U3) ya ajustado a 12,0 V (hoja 2), D4, FB1, C17, F2, C15, C16 y tira de pines para U3", "J1 (cabecera de 2 pines con puente), R3 y el LED rojo D2 con sus cables W07, W08, W18, W19", "Soldador, polímetro, batería de la hoja 5"])
    h.seccion("Pasos")
    h.casillas([
        ("Suelda D4 (banda hacia +12V), FB1, C17, F2, y después C15 y C16 (electrolíticos, + a su red) y la tira de pines de U3.", "4.5"),
        ("Conecta J1 con sus cables W07 (C1.1 → J1.1) y W08 (J1.2 → F2.1) **con el tapón quitado**.", "4.5"),
        ("**Aviso:** para ver el LED rojo D2 hay que tener soldados R3 y los cables W18 y W19, que la guía pone en el paso 4.7. Suéldalos ahora.", "4.6 y 4.7"),
        ("Pincha U3. Mide con el tapón **quitado** y luego **puesto** (S1 en ON, sin generador).", "4.6"),
    ], numerar=True)
    h.seccion("Comprobaciones (apartado 6, comprobación 4)")
    h.tabla([["Qué", "Tapón", "Debe dar", "Vale entre", "Medido"],
             ["BAT_HV (F2.1) y GND", "quitado", "0 V; LED D2 apagado", "0 V", ""],
             ["BAT_HV (F2.1)", "puesto", "= VBAT; LED D2 encendido", "VBAT ± 0,05 V", ""],
             ["BAT_HV_L (C15.1)", "puesto", "VBAT menos unas centésimas", "VBAT − 0,1 V a VBAT", ""],
             ["+12V_HV (C16.1) y GND", "puesto", "12,0 V", "11,9 a 12,1 V", ""]], [46, 20, 48, 42, 34], pt=9.5)
    h.parrafo("El nodo HV_MEDIO (entre Q1 y Q2) **no se mide**: queda flotando. **HV_IN (FB2.1) se mide en la hoja 7**, cuando estén soldados los transistores.", pt=9.5, color=GRIS)
    h.dibujo_placa("B", {"U3", "D4", "FB1", "C15", "C16", "C17", "F2", "R3"}, "Placa B: piezas de esta sesión")
    h.parar(["con el tapón quitado hay tensión en BAT_HV o +12V_HV, o el LED rojo luce: **hay un cable mal**; quita la batería;",
             "los 12 V no están entre 11,9 y 12,1 V: vuelve a ajustar el MT3608 solo (hoja 2);",
             "F2, U3 o C16 se calientan;",
             "alguien va a «puentear» el tapón para probar: **está prohibido**."])
    h.cierre()
    return h


def hoja7(piezas):
    h = H(7, "Placa B (3): vigilancia y mando del generador (sin generador)", "1,5-2 h", "4.7, 4.8 y apartado 6 (5)")
    h.seccion("Objetivo")
    h.parrafo("Soldar el divisor de vigilancia y los transistores que cortan los 12 V, y comprobar que **con el ESP32 sin programar la salida del mando vale 0 V**.")
    h.seccion("Material")
    h.casillas(["R1, R2, R5, R6, R3, C5, C6 · R10 a R19, R21, R22, FB2, C18, C24 · Q3, Q4 (BC547B) y Q1, Q2 (IRF9540N)", "LED ámbar D3 con W20 y W21 · plantilla de la placa B", "Soldador, polímetro, batería, **sin generador**"])
    h.seccion("Pasos")
    h.casillas([
        ("Suelda R1, R2, C5, R5, R6, C6 (R3 ya está). Comprobación 5 (tabla).", "4.7"),
        ("Suelda las resistencias R10 a R19, R21 y R22, FB2, C18 y C24.", "4.8"),
        ("**Antes de cada transistor repasa el apartado 2.3.** BC547B (Q3, Q4): cara plana hacia ti, C-B-E. Por último los IRF9540N (Q1, Q2): G-D-S de frente.", "2.3, 4.8"),
        ("Con el tapón puesto y el ESP32 **sin programar**, mide la salida del mando (HV_IN, FB2.1).", "4.8"),
    ], numerar=True)
    h.seccion("Comprobaciones")
    h.tabla([["Qué", "Entre", "Debe dar", "Vale entre", "Medido"],
             ["BAT_MED con VBAT = 4,2 V", "R1.2 y GND", "2,10 V", "2,07 a 2,13 V", ""],
             ["BAT_MED con VBAT = 3,7 V", "R1.2 y GND", "1,85 V", "1,82 a 1,88 V", ""],
             ["BAT_MED con VBAT = 3,3 V", "R1.2 y GND", "1,65 V", "1,62 a 1,68 V", ""],
             ["TAPON_MED, tapón puesto", "R5.2 y GND", "VBAT / 2", "± 0,03 V", ""],
             ["TAPON_MED, sin tapón", "R5.2 y GND", "0 V", "0 V", ""],
             ["Salida del mando HV_IN", "FB2.1 y GND (tapón puesto, ESP32 sin programa)", "0 V", "menos de 2 V (HV_IN_APAGADO_MAX_V)", ""],
             ["LED ámbar D3", "—", "apagado", "apagado", ""]], [42, 48, 30, 44, 26], pt=9)
    h.dibujo_placa("B", {"R1", "R2", "C5", "R5", "R6", "C6", "R10", "R11", "R12", "R13", "R14", "R15", "R16", "R17", "R18", "R19", "R21", "R22", "FB2", "C18", "C24", "Q1", "Q2", "Q3", "Q4"}, "Placa B: piezas de esta sesión")
    h.parar(["HV_IN pasa de 2 V con todo apagado: **un transistor está mal** (error típico: girado). Quita el tapón, apaga y **no sigas sin el mentor**;",
             "el LED ámbar luce con el ESP32 sin programar;",
             "se conecta algo al generador «para ver»: **el generador no está conectado**."])
    h.cierre()
    return h


def hoja8(piezas):
    h = H(8, "Placa A (control y radio) y unión con la placa B", "2 h", "4.9, 4.10 y apartado 6 (6 y 7)")
    h.seccion("Objetivo")
    h.parrafo("Soldar la placa A **sin pinchar los módulos**, comprobar que no hay corto, unirla a la B con los cables W09 a W17 y medir 3,3 V con el ESP32 pinchado **y sin USB**.")
    h.seccion("Material")
    h.casillas(["R4, R7, R8, R9, R28, R29, Q5, C8, C10, C11, C14 · C7, C9, C13 (electrolíticos) · zócalos del ESP32 y de la Ra-02", "ESP32 (U4) y Ra-02 (U5) **sin pinchar todavía**", "Cables W09 a W17 (25 y 100 mm de largo estimado: se rehacen con las piezas reales)", "Plantilla de la placa A. **Mira antes el aviso de la hoja 3 sobre la zona de la caja.**"])
    h.seccion("Pasos")
    h.casillas([
        ("Suelda las piezas bajas (R4, R7, R8, R9, R28, R29, Q5, C8, C10, C11, C14), luego C7, C9 y C13 y por último los **zócalos**. **No pinches los módulos.**", "4.9"),
        ("**Comprobación 6** (tabla de abajo), sin batería y antes de pinchar nada.", "4.9"),
        ("Une A y B con los cables W09 a W17: W09/W10 (5 V y GND), W11 (3V3), W12/W13 (SDA y SCL), W14/W15 (órdenes del mando), W16/W17 (medida de batería y tapón). Aíslalos con termorretráctil si dos van a la misma patilla del ESP32.", "4.10"),
        ("Pincha el ESP32 (cuenta las patillas desde la antena) y mide la **comprobación 7**, con batería y S1 en ON y **sin USB**.", "4.10"),
    ], numerar=True)
    h.seccion("Comprobaciones")
    h.tabla([["Qué", "Entre", "Debe dar", "Vale entre", "Medido"],
             ["6. Sin corto (sin batería)", "+3V3 y GND (resistencia)", "1,7 kΩ o más", "≥ 1,7 kΩ", ""],
             ["6. Sin corto (sin batería)", "+5V y GND (resistencia)", "más de 100 kΩ", "> 100 kΩ", ""],
             ["6. Sin pitido", "entre +5V, +3V3 y GND", "no pita", "no pita", ""],
             ["7. 3,3 V del ESP32", "U4.30 y GND", "3,3 V", "3,2 a 3,4 V", ""],
             ["7. RADIO_ACTIVA con S2 abierto o sin conectar", "U4.10 y GND", "3,3 V", "3,2 a 3,4 V", ""]], [52, 42, 32, 32, 32], pt=9.5)
    h.parrafo("El valor con S2 cerrado (0 V) se mide en la hoja 10, cuando esté S2. **VBIAS = 1,65 V** de la comprobación 7 se mide en la hoja 9, cuando estén R23, R24 y C19 (la guía lo pone aquí, pero esas piezas se sueldan después).", pt=9.5, color=GRIS)
    h.dibujo_placa("A", {p.ref for p in piezas["A"]}, "Placa A: todas las piezas", ancho=100.0)
    h.parar(["+5V o +3V3 pitan contra GND, o +5V da menos de 100 kΩ: hay un corto. **No pongas la batería**;",
             "el ESP32 no es de 30 pines o sus nombres impresos no coinciden con la tabla de pines;",
             "el 3,3 V no está entre 3,2 y 3,4 V;",
             "hay USB conectado durante estas medidas: se quita."])
    h.cierre()
    return h


def hoja9(piezas):
    h = H(9, "Medida: ADS1115 y referencia de 1,65 V", "1,5 h", "4.11 y apartado 6 (2, 7 y 8)")
    h.seccion("Objetivo")
    h.parrafo("Soldar la referencia de 1,65 V y el ADS1115 **juntos, en la misma zona**, y comprobar que A0, A1 y A3 valen 1,65 V. **R20, R23, R24 y R32 son de 0,1 %: las has medido en la hoja 1.**")
    h.seccion("Material")
    h.casillas(["R20, R23, R24, R25, R26, R32 · C12, C19 a C23 · D5, D6, D7, D8, D9 · tira de pines para U7", "ADS1115 (U7), dirección 0x48", "Plantilla de la placa B, polímetro"])
    h.seccion("Pasos")
    h.casillas([
        ("Suelda las resistencias, los diodos y los condensadores. Diodos: **D5 banda hacia VBIAS**, **D6 banda hacia ANILLO**, **D8 banda hacia +3V3**, **D9 banda hacia VDIV**. **D7 no tiene sentido** (bidireccional).", "4.11, 2.2"),
        "Electrolítico C19 al final (franja a GND). Después, la tira de pines de U7.",
        ("Comprobaciones sin pilas de la tabla (resistencia, punta negra en GND salvo que se indique).", "6, comprobación 2"),
        ("Pincha U7. Con +3V3 puesto (batería, ESP32 pinchado, **sin USB**) y **sin generador**: mide VBIAS y las entradas.", "6, comprobaciones 7 y 8"),
    ], numerar=True)
    h.seccion("Comprobaciones sin pilas (comprobación 2)")
    h.tabla([["Punto", "Debe dar", "Vale entre", "Medido"],
             ["+3V3 de la placa B sola (C12.1)", "2,0 kΩ (R23 + R24)", "1,9 a 2,1 kΩ", ""],
             ["VBIAS (C19.1)", "≈ 1 kΩ", "0,9 a 1,0 kΩ", ""],
             ["VDIV (R32.1) respecto a VBIAS", "100 kΩ (±0,1 %)", "99,5 a 100,5 kΩ", ""],
             ["ANILLO (R20.1) respecto a VBIAS", "≈ 1 kΩ o algo menos", "≤ 1,0 kΩ", ""]], [64, 42, 46, 38], pt=9.5)
    h.seccion("Comprobaciones con batería (comprobaciones 7 y 8)")
    h.tabla([["Qué", "Entre", "Debe dar", "Vale entre", "Medido"],
             ["VBIAS", "C19.1 y GND", "la mitad de +3V3 = 1,65 V", "1,64 a 1,66 V", ""],
             ["AIN0", "U7.7 y GND", "1,65 V", "1,64 a 1,66 V", ""],
             ["AIN1", "U7.8 y GND", "1,65 V", "1,64 a 1,66 V", ""],
             ["A3", "U7.10 y GND", "1,65 V", "1,64 a 1,66 V", ""],
             ["A2 (HV_IN_MED)", "U7.9 y GND", "0 V", "0 V", ""]], [34, 36, 48, 40, 32], pt=9.5)
    h.parrafo("**Error típico:** olvidar que el ADS1115 mide respecto a GND y esperar 0 V en vez de 1,65 V. Lo que mide el ADS1115 se prueba con los programas 01 y 03 de montaje-y-pruebas.md. El polímetro lee un 0,5 % menos en divisores de 100 kΩ.", pt=9.5, color=GRIS)
    h.dibujo_placa("B", {"R20", "R23", "R24", "R25", "R26", "R32", "C12", "C19", "C20", "C21", "C22", "C23", "D5", "D6", "D7", "D8", "D9", "U7"}, "Placa B: piezas de esta sesión")
    h.parar(["una resistencia de 0,1 % no da entre 99,5 % y 100,5 % de su valor;",
             "alguna de estas medidas marca menos de 1 kΩ y no es R23, R24, R4 o R20: hay un corto (lupa y malla);",
             "VBIAS no es la mitad de +3V3 (±0,01 V);",
             "hay generador conectado: no debe haberlo."])
    h.cierre()
    return h


def hoja10():
    h = H(10, "Módulos sueltos, avisos y antena de 165 mm", "2 h", "4.12, 8.1 y apartado 5")
    h.seccion("Objetivo")
    h.parrafo("Cablear LED, zumbador, interruptor de radio, GPS, BME280 y microSD y hacer la antena. Cada cable se marca con su etiqueta y se comprueba **de punta a punta**.")
    h.seccion("Material")
    h.casillas(["Cables W18 a W41 y W48 (etiquetas-cables.pdf) · D2, D3, D10, BZ1, S2, GPS BN-220, BME280, microSD", "Hilo flexible de 165 mm para la antena (AE1) · termorretráctil, bridas pequeñas", "Polímetro. **Las piezas impresas aún no existen:** los módulos se fijan de forma provisional (apartado 11)"])
    h.seccion("Pasos")
    h.casillas([
        ("Suelda y etiqueta por grupos: LED W18-W23 · zumbador W24-W25 · S2 (W26-W27) · GPS W28-W31 (TX del GPS al RX del ESP32) · BME280 W32-W35 · microSD W36-W41.", "5"),
        ("BME280: puente corto en el módulo U6.1-U6.5 (CSB a 3,3 V) y U6.2-U6.6 (SDO a GND, dirección 0x76).", "5"),
        ("**Cada cable:** un extremo en cada patilla: tiene que **pitar**. Un extremo en el cable y el otro en GND: **no debe pitar** (salvo los de GND).", "5"),
        ("Antena: suelda el hilo a la patilla ANT de la Ra-02 (U5.9, W48). Corta **165 mm desde la soldadura hasta la punta**, sin cable de más enrollado.", "8.1"),
        ("Programas de prueba 01 a 08 con el CanSat **sin tapón y sin generador** (montaje-y-pruebas.md). Antes de enchufar el USB: **tapón quitado, generador desconectado y LED rojo D2 apagado**.", "15"),
    ], numerar=True)
    h.seccion("Comprobaciones")
    h.tabla([["Qué", "Debe dar", "Medido"],
             ["Cada cable W18 a W41 pita de extremo a extremo y no pita con GND (salvo los de GND)", "pita / no pita", ""],
             ["RADIO_ACTIVA (U4.10) con S2 cerrado (puede emitir)", "0 V (vale 0 a 0,1 V)", ""],
             ["RADIO_ACTIVA con S2 abierto (la radio no emite)", "3,3 V (3,2 a 3,4 V)", ""],
             ["Antena: del punto de soldadura a la punta", "165 mm (±1 mm)", ""],
             ["Programa 01: I2C", "OK con 0x76 y 0x48", ""]], [96, 52, 40], pt=9.5)
    h.parar(["la Ra-02 va a encenderse **sin antena** (se estropea): nunca;",
             "dos cables en la misma patilla del ESP32 se tocan: aísla con termorretráctil;",
             "un cable de GND no pita o uno de señal pita con GND;",
             "se carga un programa con el tapón puesto o el generador conectado."])
    h.cierre()
    return h


def hoja11():
    h = H(11, "Propulsor: anillo, hilo y separación de 12 mm (sin alta tensión)", "1,5-2 h", "9 (9.1 a 9.5)")
    h.seccion("Objetivo")
    h.parrafo("Hacer el anillo de aluminio, tender el hilo de nicrom y fijar la separación de **12 mm** (regulable de 8 a 14 mm). **El generador está desconectado y guardado aparte.**")
    h.seccion("Material")
    h.casillas(["Tubo de aluminio de 4 mm de diámetro, unos 141 mm; cilindro de 45 mm para doblarlo; lima", "Unos 130 mm de nicrom de 0,05 mm (desnudo)", "Galga de 12 mm (plástico o madera, comprobada con calibre)", "**Soporte del hilo y soporte del anillo impresos: [PENDIENTE: aún no existen]**; varillas M3 de nailon y tuercas"])
    h.seccion("Pasos")
    h.casillas([
        ("Anillo: dobla el tubo en círculo de 45 mm **sin aplastarlo**, une los extremos y lima las rebabas. **Está bien si** es redondo, sin aristas ni puntas y mide 45 mm al centro del tubo.", "9.1"),
        ("Hilo: pásalo alrededor de los seis soportes **sin tocarlo con los dedos**. Un extremo se sujeta mecánicamente (el nicrom no acepta estaño normal). **La unión con el cable de alta tensión y la tensión correcta: [PENDIENTE: decidir con el mentor].**", "9.3"),
        ("Con la galga de 12 mm entre hilo y anillo, aprieta las tuercas. Repite en tres puntos a 120°. **Está bien si** la galga entra justa en los tres y el hilo no la toca al moverla.", "9.4"),
        ("Comprobaciones con el polímetro (sin generador).", "9.5"),
    ], numerar=True)
    h.seccion("Comprobaciones")
    h.tabla([["Qué", "Entre", "Debe dar", "Vale", "Medido"],
             ["Sin corto", "HILO y ANILLO", "OL, sin pitido", "OL", ""],
             ["Anillo a masa", "ANILLO y GND", "1 a 2 kΩ", "1 a 2 kΩ (no 0 Ω ni OL)", ""],
             ["Anillo a la referencia", "ANILLO y VBIAS", "1 kΩ o algo menos", "≤ 1 kΩ", ""],
             ["Diámetro del anillo", "al centro del tubo", "45 mm", "45 mm (±1 mm)", ""],
             ["Separación hilo-anillo", "galga, tres puntos a 120°", "12 mm", "entra justa", ""]], [38, 42, 34, 44, 30], pt=9.5)
    h.parar(["hilo y anillo pitan (están en contacto): separa y repite;",
             "el anillo tiene una arista o punta (una arista es una chispa asegurada);",
             "el hilo está flojo, roto o con nudos que sobresalen;",
             "alguien quiere probar con el generador: **no, sin el mentor**."])
    h.cierre()
    return h


def hoja12():
    h = H(12, "Caja de alta tensión y generador: conectar SIN encender", "1-1,5 h", "4.13, 4.14, 10", hv=True, color="#b71c1c")
    h.seccion("Objetivo")
    h.parrafo("Montar las resistencias de la caja y conectar el generador **el último**, con todo apagado. Las pruebas con alta tensión están en montaje-y-pruebas.md (Seguridad y Ensayos del propulsor) y se hacen aparte, con el mentor.")
    h.seccion("Antes de empezar (todos)")
    h.casillas(["Está el **mentor** presente. Como mucho tres alumnos en la zona; nadie trabaja solo.", "Mesa aislante, seca, sin metales sueltos, sin líquidos ni disolventes (el alcohol se guarda). Gafas puestas.", "Tapón **quitado**, interruptor S1 **apagado**, batería **desconectada**. La **varilla de descarga** está en la mesa.", "Nadie con marcapasos u otro implante en la sala."])
    h.seccion("Pasos")
    h.casillas([
        ("Resistencias de la caja: R33, R34 y R35 (330 kΩ VR37, 990 kΩ en serie) y R30 y R31 (1 GΩ). Se cogen **por las patillas**, sin tocar el cuerpo con los dedos.", "10"),
        ("Distancias: entre el cable o las resistencias de alta tensión y **cualquier otra pieza o cable**, **20 mm de aire o 3 mm de PLA macizo**. Mídelo con regla. No aprietes el cable de alta tensión contra la placa B.", "10"),
        ("Cable de alta tensión (≥ 15 kV con doble aislamiento: W44 y W49). Sin curvas cerradas y sin piezas metálicas cerca.", "10"),
        ("Cinta de cobre alrededor del generador con **un solo cable de masa** (W47, a C18.2); **no cierres la cinta en una espira**. Kapton entre la cinta y todo lo demás.", "10"),
        ("Conecta **primero** la masa (W43) y la salida de alta tensión a R33 (W49) y **después** el cable de 12 V (W42). **No se enciende.**", "4.14"),
        ("Con todo desconectado de la batería, comprueba HILO ↔ ANILLO (tabla). Deja el generador **bien sujeto**.", "6, comprobación 2"),
    ], numerar=True)
    h.seccion("Comprobaciones")
    h.tabla([["Qué", "Debe dar", "Medido"],
             ["HILO y ANILLO (sin batería)", "OL: no pita (R30 + R31 = 2 GΩ)", ""],
             ["Cable de alta tensión a ≥ 20 mm de todo, o 3 mm de PLA", "se cumple", ""],
             ["W47 unido a GND en un solo punto y sin tocar el cable de −HV", "se cumple", ""],
             ["Con el tapón quitado: BAT_HV, +12V_HV y HV_IN", "0 V", ""]], [92, 62, 34], pt=9.5)
    h.parrafo("**Pendiente:** medidas reales del generador y de los pasos de cable por la placa separadora; unión del hilo con el cable de alta tensión.", pt=9.5, color=ROJO)
    h.parar(["**cualquier duda sobre qué se hace: para y pregunta al mentor**;",
             "el generador no es el módulo previsto o su polaridad de salida no es negativa (se comprueba en P4 con el mentor);",
             "hay cables de 12 V sueltos y sin aislar cerca de la alta tensión;",
             "alguien pone el tapón o enciende S1 con el generador conectado;",
             "el mentor no está presente."])
    h.cierre("Anota en el cuaderno qué se hizo y que **no** se encendió.")
    return h


def hoja13():
    h = H(13, "Piezas impresas: meter todo en el cuerpo y cerrar", "2 h", "11.2 y 16")
    h.seccion("Objetivo")
    h.parrafo("Estos pasos **no se pueden hacer todavía**: las piezas impresas no existen (el diseño está en Onshape, mecanica/README.md). Quedan como guion para cuando estén. Se repiten todas las comprobaciones del apartado 6 con el CanSat cerrado.")
    h.seccion("Pasos «cuando estén las piezas»")
    h.casillas([
        "Comprueba cada pieza impresa con el calibre contra la lista 11.1 y anota las diferencias (holguras de 0,2 mm deslizante y 0,3-0,4 mm en alojamientos: se prueban con una pieza corta).",
        "Monta la tapa inferior y la placa separadora: el conducto mide 40 mm por dentro y caben hilo, anillo y 20 mm libres.",
        "Fija el anillo y el soporte del hilo y ajusta los 12 mm (hoja 11). **Todavía sin cables de alta tensión.**",
        "Mete la batería con su soporte: debe sacarse y meterse con facilidad (R4).",
        "Desliza o atornilla las placas A y B. Comprueba que **no se tocan** con la batería ni con la pared. Con las placas de 57 mm no caben: mira mecanica/README.md y la hoja 3.",
        "Instala los módulos sueltos (GPS arriba, BME280 con aire, microSD con acceso, U1) y ata los cables con bridas **sin tirar de ellos**.",
        "Monta S1, S2, los tres LED, el zumbador y J1 en la tapa o ventana y suelda sus cables.",
        "Monta la caja de alta tensión con el generador **desconectado** y los cables de alta tensión (hoja 12).",
        "Cierra el cuerpo y comprueba altura total ≤ 115 mm (sin antena, enganche ni paracaídas) y Ø ≤ 66 mm. Repite **todas** las comprobaciones del apartado 6.",
        "**R9 (20 g):** todo sujeto, tornillos con una gota de barniz y cables con bridas. Agita el CanSat cerrado: **no debe sonar nada suelto**.",
    ], numerar=True)
    h.seccion("Comprobaciones")
    h.tabla([["Qué", "Debe dar", "Medido"],
             ["Altura del cuerpo cerrado", "≤ 115 mm (el diseño da 113 mm)", ""],
             ["Diámetro, en varios puntos", "≤ 66 mm (PLA: puede quedar algo más grande)", ""],
             ["Agitado: ruidos sueltos", "ninguno", ""]], [66, 90, 32], pt=9.5)
    h.parar(["una placa choca con la caja de alta tensión o la pared;", "no cierra o supera 115 mm;", "cualquier pieza suena suelta al agitar."])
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
        "Cuélgalo del enganche: debe colgar **recto**; si no, mueve el lastre.",
    ])
    h.tabla([["Dato", "Valor", "Medido"],
             ["Masa nominal estimada", "311,8 g (probable 300 a 326 g; 375,9 g si todo sale en su máximo)", ""],
             ["Exigido por R2", "300 a 350 g con paracaídas (mejor unos 310 g)", ""]], [46, 100, 42], pt=9.5)
    h.seccion("Lista final (apartado 16)")
    h.casillas([
        "**Físico:** altura ≤ 115 mm, Ø ≤ 66 mm, nada por los lados (R1) · antena, enganche y paracaídas plegado ≤ 45 mm por arriba · peso 300-350 g · ensayo de 5,1 kg (50 N) aguantado · todo sujeto, nada suelto (R9) · batería fácil de cambiar (R4).",
        "**Electrónica:** S1 (R5) y S2 (R11) accesibles y probados en las dos posiciones · tapón quitado: BAT_HV, +12V_HV y HV_IN = 0 V y LED rojo apagado · tapón puesto: LED rojo, 12,0 V, HV_IN 0 V · BAT_MED = VBAT/2; +5V de 4,6 a 5,1 V; +3V3 de 3,2 a 3,4 V; VBIAS = +3V3/2 · programas 01 a 08 OK con el CanSat cerrado · batería cargada (4,2 V) · microSD en FAT32 · frecuencia de radio asignada puesta en config.h (R10, P10) e igual en tierra.",
        "**Alta tensión (con el mentor):** permiso de la organización (P1) **o** plan B: volar sin tapón (D10) · hilo tenso, nada metálico cerca, 20 mm de aire o 3 mm de PLA · generador sujeto y conectado el último · varilla de descarga a mano. **[PENDIENTE: permiso escrito de la organización.]**",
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
    filas.append(["—", "Plantillas 1:1, etiquetas de cables (plantillas-placas-1a1.pdf, etiquetas-cables.pdf)", "—", "3, 5"])
    y = tabla(ax, 10, y, filas, [14, 120, 20, 36], pt=9) + 5
    rotulo(ax, 10, y + 4, "Reglas de la mesa (valen en todas las hojas)", pt=11, negrita=True)
    y += 7
    for s in ["Se suelda siempre **sin batería conectada** y sin el USB puesto.", "Una pieza nueva en la mesa, una pieza que se comprueba antes de soldar.", "Pelo largo recogido, manos limpias, nada de comida ni bebida. Gafas al soldar y al cortar patillas.", "Si algo huele raro, se desenchufa todo y se avisa al mentor.", "**Alta tensión:** nada se enciende sin el mentor presente; en vuelo, solo con permiso escrito de la organización."]:
        y = texto(ax, 14, y, "• " + s, 184, pt=9.5) + 1
    y += 3
    rotulo(ax, 10, y + 4, "Dos detalles de la guía que no cuadran (se avisan en la hoja, no se han cambiado)", pt=11, negrita=True, color=ROJO)
    y += 7
    for s in ["El LED rojo D2 se comprueba en el paso 4.6, pero R3 y sus cables W18-W19 se sueldan en el 4.7 (hoja 6 lo adelanta).", "La comprobación 7 pide VBIAS = 1,65 V antes de soldar R23, R24 y C19 (etapa 5): se mide en la hoja 9."]:
        y = texto(ax, 14, y, "• " + s, 184, pt=9.5) + 1
    ax.text(10, 297 - 7, "Newton_CanSat · tools/imprimir_hojas.py · docs/guia-de-montaje.md", fontsize=6.5, color=GRIS, va="baseline")
    return fig


def generar():
    piezas = P.cargar_placas()
    hojas = [hoja1(), hoja2(), hoja3(piezas), hoja4(piezas), hoja5(), hoja6(piezas), hoja7(piezas), hoja8(piezas), hoja9(piezas), hoja10(), hoja11(), hoja12(), hoja13(), hoja14(), hoja15()]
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
