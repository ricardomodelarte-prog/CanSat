"""Plantillas a tamaño real (1:1) de las dos PCB, para la PRUEBA DE PAPEL -> documentos/imprimir/plantillas-placas-1a1.pdf

Uso:  .venv/Scripts/python.exe tools/imprimir_placas.py

Las posiciones se leen de hardware/pcb/cansat_A.kicad_pcb y cansat_B.kicad_pcb (tools/placas.py): son las mismas que las
de los gerbers. Si cambian las placas, se vuelve a ejecutar y listo.

Qué hay en el PDF
  - Léeme: cómo se hace la prueba de papel.
  - Por cada placa: cara de componentes y cara de soldadura (en espejo), a tamaño real y ampliadas, y tabla de piezas.
  - Piezas que no van en las placas.
En cada hoja de dibujo hay una regla de 50 mm.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import dibujos as D  # noqa: E402
import placas as K  # noqa: E402
from imprimir_comun import (GRIS, NEGRO, ROJO, SALIDA, alto_tabla, alto_texto, caja, guardar_pdf, nueva_pagina, rotulo, tabla, texto)  # noqa: E402

ANCHO, ALTO = 50.8, 60.96     # PCB, mm (se comprueba con el contorno del archivo de KiCad)
NOMBRE = {"A": "control y radio", "B": "alimentación y medida"}


def cargar_placas():
    """{'A': [Pieza], 'B': [Pieza]}, sin los agujeros de los cables."""
    for k in "AB":
        w, h, _ = K.leer(k)
        assert abs(w - ANCHO) < 0.01 and abs(h - ALTO) < 0.01, f"la placa {k} mide {w} x {h} mm"
    return K.cargar()


def regla(ax, x, y, largo=50.0, pt=7):
    """Regla de 50 mm con marcas cada milímetro (la raya de 0 a `largo` mide exactamente `largo` mm)."""
    ax.plot([x, x + largo], [y, y], color=NEGRO, lw=0.8, solid_capstyle="butt", zorder=10)
    for i in range(int(largo) + 1):
        h = 3.0 if i % 10 == 0 else (2.0 if i % 5 == 0 else 1.0)
        ax.plot([x + i, x + i], [y, y - h], color=NEGRO, lw=0.5 if i % 5 else 0.8, solid_capstyle="butt", zorder=10)
        if i % 10 == 0:
            rotulo(ax, x + i, y + 3.6, str(i), pt=pt, ha="center", va="top")
    rotulo(ax, x + largo + 2.0, y + 1.0, "mm", pt=pt, va="center")


def encabezado(ax, titulo, subtitulo, color="#1565c0"):
    caja(ax, 0, 0, ax.ancho, 22.0, fc=color, ec="none")
    rotulo(ax, 12.0, 11.5, titulo, pt=17, color="white", negrita=True)
    rotulo(ax, 12.0, 18.0, subtitulo, pt=9.5, color="white")
    rotulo(ax, ax.ancho - 12.0, 11.5, "Newton_CanSat", pt=10, color="white", ha="right", negrita=True)


def pie(ax, pag, total):
    rotulo(ax, 12.0, ax.alto - 8.0, "Generado por tools/imprimir_placas.py desde hardware/pcb/cansat_A.kicad_pcb y cansat_B.kicad_pcb.", pt=6.5, color=GRIS)
    rotulo(ax, ax.ancho - 12.0, ax.alto - 8.0, f"Página {pag} de {total}", pt=7, color=GRIS, ha="right")


def hoja_leeme(total):
    fig, ax = nueva_pagina()
    encabezado(ax, "La prueba de papel de las dos placas", "Tamaño real (1:1) · se hace ANTES de pedir las PCB")
    y = 30.0
    aviso = ("**Esta prueba es obligatoria antes de pedir.** Una huella mal dibujada no se arregla a mano: hay que repetir el pedido. "
             "La v1.0 de las placas tenía cuatro huellas mal. **No se piden ni la v1.0 ni la v1.1.** La buena es la v1.2.")
    h = alto_texto(aviso, 180, 10.5) + 5
    caja(ax, 12, y, 186, h, fc="#fff3f3", ec=ROJO, lw=1.3)
    texto(ax, 15, y + 2.5, aviso, 180, pt=10.5)
    y += h + 6
    rotulo(ax, 12, y + 4, "Cómo se hace", pt=13, negrita=True)
    y += 8
    for i, s in enumerate([
        "**Comprueba la versión.** Vuelve a generar este PDF si las placas han cambiado: `python tools/imprimir_placas.py`.",
        "**Imprime al 100 %**, sin «ajustar a la página». Mide con una regla la raya de 50 mm de cada hoja. Si no mide 50,0 mm, la hoja no vale.",
        "Mide también el borde de la placa: **50,8 × 61,0 mm**.",
        "Recorta las dos **caras de componentes** y pégalas en un cartón de 1 o 2 mm. Una funda de espuma debajo ayuda a pinchar.",
        "Pincha los módulos en su sitio: **U2, U3, U4 y U7**. Todas las patillas deben caer en el centro de su agujero, sin forzarlas.",
        "Pon la **radio U5** encima de su dibujo. Sus 16 contactos deben caer sobre los 16 rectángulos.",
        "Lee el nombre impreso en cada patilla del módulo y compáralo con la tabla. **Mira dos veces U2 y U3:** VIN y VOUT.",
        "Pincha una pieza de cada clase: resistencia, diodo, condensador cerámico, electrolítico, F1, F2, Q1 y Q3.",
        "Mira que ninguna pieza se sale del borde y que no hay dos que se pisen.",
        "Apunta todo en la hoja de medidas (hoja-de-medidas-pcb.pdf). **Si algo no coincide, no se pide** y se avisa a Ricardo.",
    ], 1):
        rotulo(ax, 14, y + 4.1, f"{i}.", pt=10.5, negrita=True)
        y = texto(ax, 21, y, s.replace("`", ""), 176, pt=10.5) + 1.6
    y += 4
    rotulo(ax, 12, y + 4, "Cómo se leen los dibujos", pt=13, negrita=True)
    y += 7
    y = tabla(ax, 12, y, [["Dibujo", "Qué significa"],
                          ["Rectángulo de color", "Cuerpo de la pieza, con su nombre."],
                          ["Punto con agujero blanco", "Agujero de una patilla. El color es su red: negro = GND, rojo = 5 V, naranja = 3,3 V, magenta = 12 V, marrón = batería, verde = 1,65 V, azul = señales."],
                          ["Círculo rojo", "Patilla 1 de la pieza."],
                          ["Número azul", "Agujero de ese cable: 09 es el W09 de la tabla de cables."],
                          ["Rectángulos pequeños en U5", "Los 16 contactos de la radio. No llevan agujero: se sueldan por los bordes."]], [52, 134], pt=9.5) + 6
    texto(ax, 12, y, "**Qué es medido y qué no.** No hay nada comprado ni medido. Las posiciones salen de los archivos de KiCad. Los tamaños de las piezas salen de sus hojas de datos o de lo que dice el vendedor (hardware/pcb/datos-reales.csv). Esta prueba sirve para comprobarlos con piezas de verdad.", 186, pt=10)
    pie(ax, 1, total)
    return fig


def hoja_dibujo(placa, cara, pag, total):
    fig, ax = nueva_pagina()
    sold = cara == "soldadura"
    encabezado(ax, f"Placa {placa} · {'cara de SOLDADURA (en espejo)' if sold else 'cara de COMPONENTES'}", f"{NOMBRE[placa]} · tamaño real 1:1 · imprimir al 100 %", "#6a1b9a" if sold else "#1565c0")
    ox, oy = 14.0, 36.0
    rotulo(ax, ox, 31.5, "Tamaño real: 50,8 × 61,0 mm", pt=9, negrita=True)
    K.dibujar(ax, placa, cara, ox, oy, pt=4.2, lw=0.6)
    x2, w2, y = 74.0, 124.0, 32.0
    if sold:
        notas = ["Es la cara por donde se suelda. Está en **espejo**: lo que en la otra cara queda a la izquierda, aquí queda a la derecha.",
                 "El contorno a rayas dice qué pieza hay por el otro lado.",
                 "Sirve para no perderse al soldar. **Para la prueba de papel se usa la cara de componentes.**"]
        if placa == "A":
            notas.append("La radio U5 no tiene agujeros: se suelda por la otra cara.")
    else:
        notas = ["**Es la que se pega en el cartón** para la prueba de papel.",
                 "Círculo rojo: patilla 1. En los electrolíticos es el **+**; en los diodos, la **banda**."]
        notas += (["**U4:** antena hacia abajo y USB hacia arriba, donde están los agujeros de los cables. Se suelda **después** que la radio.",
                   "**U5:** conector de antena hacia C8. Se suelda **antes** que el ESP32: sus contactos quedan a 0,4 mm de él. Aquí el círculo rojo marca el contacto de 3,3 V."] if placa == "A" else
                  ["**U2 es el de 5 V y U3 el de 12 V.** Son iguales por fuera. Patilla 1 = VIN, 2 = GND, 3 = VOUT.",
                   "**F1 y F2 van tumbados**, con las patas y su doblez a la vista. No se aprietan contra la placa."])
    for s in notas:
        y = texto(ax, x2, y, "• " + s, w2, pt=9) + 1.2
    regla(ax, 74.0, 90.0)
    texto(ax, 134.0, 83.5, "**Mide esta raya: 50 mm.** Si no, imprime otra vez al 100 %.", 64, pt=8.5)
    # ampliación para leer
    z = 2.85
    x0, y0 = (210 - ANCHO * z) / 2, 107.0
    rotulo(ax, x0, y0 - 2.5, "El mismo dibujo, ampliado casi 3 veces para leerlo (NO sirve para probar las piezas)", pt=8.5, color=GRIS)
    a2 = fig.add_axes([x0 / 210, 1 - (y0 + ALTO * z) / 297, ANCHO * z / 210, ALTO * z / 297])
    a2.set_xlim(-0.2, ANCHO + 0.2), a2.set_ylim(ALTO + 0.2, -0.2), a2.axis("off")
    K.dibujar(a2, placa, cara, pt=10.0, lw=1.2)
    pie(ax, pag, total)
    return fig


def redes_pieza(p):
    return " · ".join(f"{q[0]} {q[3]}" for q in p.patillas if q[0] and q[3])


def hojas_tabla(placa, piezas, pag0, total):
    """Tabla de piezas: referencia, valor, hacia dónde va y red de cada patilla."""
    cab = ["Pieza", "Valor", "Hacia dónde va", "Red de cada patilla", "Cabe"]
    anchos = [13, 38, 52, 77, 14]
    filas = [[p.ref, p.valor, K.polaridad(p), redes_pieza(p), "☐"] for p in piezas]
    paginas, i, pagina = [], 0, pag0
    while i < len(filas):
        fig, ax = nueva_pagina()
        encabezado(ax, f"Placa {placa} · tabla de piezas", "Valor, sentido y red de cada patilla. Marca «Cabe» al hacer la prueba de papel", "#2e7d32")
        y, lote = 28.0, [cab]
        h = alto_tabla([cab], anchos, 8)
        while i < len(filas):
            h2 = alto_tabla([filas[i]], anchos, 8)
            if y + h + h2 > ax.alto - 16.0:
                break
            h += h2
            lote.append(filas[i])
            i += 1
        tabla(ax, 8.0, y, lote, anchos, pt=8)
        pie(ax, pagina, total)
        paginas.append(fig)
        pagina += 1
    return paginas


def piezas_fuera_de_placas():
    """Referencias de la tabla de pines que no van en A ni en B, con dónde van."""
    return {
        "BT1": "Batería 18650, de pie en la cuna del núcleo. Polo negativo hacia abajo. No se suelda a la celda",
        "U1": "Protección de la celda, en el núcleo, entre sus pestañas",
        "S1": "Interruptor general, en la tapa superior",
        "S2": "Interruptor de radio, en la tapa superior",
        "J1": "Tapón de armado, en su pozo de la tapa superior",
        "D2": "LED rojo ARMADO, en la tapa superior",
        "D3": "LED ámbar GENERADOR, en la tapa superior",
        "D10": "LED verde de estado, en la tapa superior",
        "BZ1": "Zumbador activo de 5 V, en la tapa superior",
        "U6": "BME280, en el lado del núcleo, frente a los agujeros de aire de la funda",
        "U8": "Lector microSD, debajo de la tapa, en sus cuatro patas",
        "U9": "GPS BN-220, debajo de la tapa, con la antena hacia el cielo",
        "U10": "Generador de alta tensión, en la caja del núcleo. SU CABLE DE 12 V SE SUELDA EL ÚLTIMO",
        "R30": "1 GΩ, en su canal del núcleo, con pared de 3 mm",
        "R31": "1 GΩ, en su canal del núcleo, con pared de 3 mm",
        "R33": "330 kΩ VR37, debajo de la caja de alta tensión",
        "R34": "330 kΩ VR37, debajo de la caja de alta tensión",
        "R35": "330 kΩ VR37, debajo de la caja de alta tensión",
        "X1": "Hilo de nicrom y anillo de aluminio, en el conducto",
        "AE1": "Antena: hilo de 165 mm unido a la radio con el latiguillo",
    }


def hoja_fuera(pag, total):
    fig, ax = nueva_pagina()
    encabezado(ax, "Piezas que NO van en las placas", "Van en la tapa, en el núcleo o en el conducto (guía, apartados 0 y 11)", "#ef6c00")
    filas = [["Pieza", "Valor", "Dónde va"]] + [[r, D.VALORES.get(r, ""), d] for r, d in piezas_fuera_de_placas().items()]
    y = tabla(ax, 12, 30, filas, [16, 44, 126], pt=9.5) + 5
    texto(ax, 12, y, "Los cables que las unen a las placas están en las etiquetas (etiquetas-cables.pdf) y en la guía, apartado 5. Las piezas impresas están diseñadas, pero **no impresas**: antes hay que medir los componentes.", 186, pt=10)
    pie(ax, pag, total)
    return fig


def generar():
    pl = cargar_placas()
    n = {k: len(hojas_tabla(k, pl[k], 0, 0)) for k in "AB"}
    total = 1 + 2 + n["A"] + 2 + n["B"] + 1
    figuras = [hoja_leeme(total)]
    for k in "AB":
        for cara in ("componentes", "soldadura"):
            figuras.append(hoja_dibujo(k, cara, len(figuras) + 1, total))
        figuras += hojas_tabla(k, pl[k], len(figuras) + 1, total)
    figuras.append(hoja_fuera(total, total))
    assert len(figuras) == total
    return figuras


def main():
    figs = generar()
    ruta = guardar_pdf(SALIDA / "plantillas-placas-1a1.pdf", figs, "Plantillas 1:1 de las PCB A y B (CanSat Newton_CanSat)", "Prueba de papel")
    print("Escrito", ruta, f"({len(figs)} páginas)")


if __name__ == "__main__":
    main()
