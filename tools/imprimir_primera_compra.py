"""Hoja de medidas de las piezas que hay que tener en la mano antes de pedir las PCB.

Uso:  .venv/Scripts/python.exe tools/imprimir_primera_compra.py

Escribe documentos/imprimir/hoja-de-medidas-pcb.pdf (A4, dibujos a escala 1:1) y la tabla de docs/primera-compra.md.
Los datos están solo aquí (PIEZAS), para que la hoja impresa y el documento digan lo mismo.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from matplotlib.patches import Circle  # noqa: E402
from imprimir_comun import GRIS, NEGRO, RAIZ, ROJO, SALIDA, caja, casilla, guardar_pdf, nueva_pagina, rotulo, tabla, texto  # noqa: E402

DOC = RAIZ / "docs/primera-compra.md"
INICIO, FIN = "<!-- medidas: esta parte la escribe tools/imprimir_primera_compra.py -->", "<!-- fin medidas -->"
MAL = "Mal en la v1.0; lo corrige la v1.1"

# (qué medir, valor esperado y de dónde sale, dibujado en la PCB v1.0, se acepta)
POLOLU = [
    ("Orden de los pines, con los componentes hacia ti y los pines abajo, de izquierda a derecha", "VOUT, GND, VIN (plano de Pololu)", f"VIN, GND, VOUT. {MAL}", "Exacto"),
    ("Del primer pin al tercero", "5,08 mm (plano)", "5,08 mm", "±0,1 mm"),
    ("Lado corto, el de los pines", "8,1 mm (plano)", f"13,0 mm. {MAL}", "±0,3 mm"),
    ("Lado largo", "13,1 mm (plano)", f"8,0 mm. {MAL}", "±0,3 mm"),
    ("Del centro de los pines al borde más cercano", "1,27 mm (plano)", "1,0 mm", "±0,3 mm"),
    ("Grosor del pin (lado del cuadrado)", "0,64 mm (típico)", "Agujero de 1,0 mm", "0,67 mm o menos"),
]
PIEZAS = [
    ("U2", "Pololu U3V16F5, 5 V (n.º 4941)", "pololu", POLOLU),
    ("U3", "Pololu U3V16F12, 12 V (n.º 4945). Es igual por fuera que U2: mira la etiqueta de la bolsa y márcalo", "pololu", POLOLU),
    ("U4", "Joy-it SBC-NodeMCU-ESP32, 30 pines. Mide también la placa que ya tiene Ricardo", "esp32", [
        ("Orden de los pines, con el USB arriba y los componentes hacia ti", "El del dibujo (hoja de Joy-it)", "El mismo", "Exacto, los 30"),
        ("Separación entre las dos filas, de centro a centro", "25,25 mm (plano de Joy-it)", f"22,86 mm. {MAL}", "±0,3 mm. Si sale 22,86, no vale"),
        ("Del primer pin al 15, en una fila", "35,56 mm (14 pasos de 2,54)", "35,56 mm", "±0,2 mm"),
        ("Ancho y largo de la placa, sin contar el USB", "28,17 × 51,31 mm (plano)", f"26 × 48 mm. {MAL}", "±0,3 mm"),
        ("Del centro del pin más cercano al USB al borde de la placa, por el lado del USB", "9,55 mm (plano)", f"6,2 mm. {MAL}", "±0,3 mm"),
        ("Grosor del pin", "0,64 mm (típico)", "Agujero de 1,0 mm", "0,67 mm o menos"),
    ]),
    ("U5", "Ai-Thinker Ra-02 suelta, sin adaptador, y su latiguillo de antena", "ra02", [
        ("Que ponga Ra-02 y no Ra-01, y que lleve el conector dorado redondo", "Ra-02, 433 MHz (410-525)", f"Con adaptador. {MAL}", "Exacto"),
        ("Largo y ancho", "17 × 16 mm (ficha de Tinytronics)", "–", "±0,3 mm"),
        ("Los 16 contactos del borde, encima del plano 1:1 de la v1.1", "Todos coinciden", "–", "Exacto"),
        ("El latiguillo encaja a presión en el conector (sin soldar nada)", "Sí: IPEX MHF1, igual que U.FL (ficha de Tinytronics)", "–", "Exacto"),
    ]),
    ("U7", "Módulo ADS1115 de SATKIT", "ads", [
        ("Que ponga ADS1115, no ADS1015", "ADS1115", "–", "Exacto"),
        ("Orden de los pines, con los componentes hacia ti y los pines abajo", "VDD, GND, SCL, SDA, ADDR, ALRT, A0, A1, A2, A3 (foto del anuncio)", "El mismo", "Exacto"),
        ("Del primer pin al décimo", "22,86 mm (9 pasos de 2,54)", "22,86 mm", "±0,2 mm"),
        ("Largo y ancho", "28 × 17 mm, aproximado (anuncio)", "28,0 × 16,5 mm", "±1,0 mm"),
        ("Del centro de los pines al borde más cercano", "[PENDIENTE: no la dan]", "1,35 mm", "±0,5 mm"),
        ("Del pin VDD al borde de su lado", "[PENDIENTE: no la dan]", "2,6 mm", "±1,0 mm"),
        ("Grosor del pin", "0,64 mm (típico)", "Agujero de 1,0 mm", "0,67 mm o menos"),
    ]),
    ("Q1 y Q2", "Infineon IRFU9024NPBF (IPAK)", "ipak", [
        ("Orden de las patas, con las letras hacia ti y las patas abajo", "G, D, S (hoja de Infineon)", "G, D, S", "Exacto"),
        ("En qué cara está la aleta de metal", "En la de atrás, la contraria a las letras", f"En la cara contraria. {MAL}", "Exacto"),
        ("De la primera pata a la tercera", "4,57 mm (hoja)", "4,57 mm", "±0,2 mm"),
        ("Pata: ancho × grueso, cerca de la punta", "De 0,64 a 0,89 × de 0,46 a 0,61 mm (hoja)", "Agujero de 1,2 mm", "0,90 × 0,65 mm o menos"),
        ("Cuerpo: ancho × grueso", "6,73 × 2,39 mm como máximo (hoja)", "7,0 × 2,6 mm", "Lo dibujado o menos"),
    ]),
    ("F1", "Bourns MF-R185, 1,85 A", "f1", [
        ("Diámetro de la pata", "0,51 mm (hoja de Bourns)", "Agujero de 1,1 mm", "0,95 mm o menos"),
        ("Separación de las patas", "5,1 mm, ±0,7 (hoja)", "5,08 mm", "±0,7 mm: se abren a mano"),
        ("Disco: diámetro × grueso", "12,0 × 3,0 mm como máximo (hoja)", "12,2 mm, y 3,5 de alto sobre la placa", "Lo dibujado o menos"),
        ("Del doblez de las patas a lo alto del disco", "18,4 mm como máximo (hoja)", "14,4 mm, tumbado", "14,4 mm. Si es más, avisa"),
    ]),
    ("F2", "Bourns MF-R050, 0,5 A", "f2", [
        ("Diámetro de la pata", "0,51 mm (hoja de Bourns)", "Agujero de 0,8 mm", "0,70 mm o menos"),
        ("Separación de las patas", "5,1 mm, ±0,7 (hoja)", "5,08 mm", "±0,7 mm: se abren a mano"),
        ("Disco: diámetro × grueso", "7,9 × 3,1 mm como máximo (hoja)", "8,1 × 3,2 mm", "Lo dibujado o menos"),
        ("Del doblez de las patas a lo alto del disco", "13,7 mm como máximo (hoja)", "9,7 mm, de pie", "9,7 mm. Si es más, avisa"),
    ]),
]
ESP_IZQ = ["3V3", "GND", "D15", "D2", "D4", "RX2", "TX2", "D5", "D18", "D19", "D21", "RX0", "TX0", "D22", "D23"]   # USB arriba, de arriba abajo
ESP_DER = ["VIN", "GND", "D13", "D12", "D14", "D27", "D26", "D25", "D33", "D32", "D35", "D34", "VN", "VP", "EN"]
ADS = ["VDD", "GND", "SCL", "SDA", "ADDR", "ALRT", "A0", "A1", "A2", "A3"]
G = 2.54
ANCHOS = [45, 39, 34, 24, 14, 14, 14]
CAB = ["Qué medir", "Valor esperado", "Dibujado en la PCB v1.0", "Se acepta", "1.ª (mm)", "2.ª (mm)", "3.ª (mm)"]
X0 = 13.0


def pin(ax, x, y, d=1.0):
    ax.add_patch(Circle((x, y), d / 2, fc="white", ec=NEGRO, lw=0.7, zorder=3))


def dibujo(ax, tipo, x, y):
    """Dibuja la pieza a escala 1:1 con su esquina en (x, y). Devuelve (ancho, alto) ocupados, con los rótulos."""
    if tipo == "pololu":
        caja(ax, x + 5, y, 8.1, 13.1, fc="#eef4ee")
        for i, n in enumerate(("VOUT", "GND", "VIN")):
            pin(ax, x + 5 + 1.51 + i * G, y + 13.1 - 1.27)
            rotulo(ax, x + 5 + 1.51 + i * G + .7, y + 14.2, n, pt=6, rot=90, va="top")
        return 18, 21
    if tipo == "esp32":
        x += 9
        caja(ax, x, y, 28.17, 51.31, fc="#eef0f6")     # plano acotado de Joy-it, con el USB arriba
        caja(ax, x + 10.28, y - 1, 7.62, 5.6, fc="white")
        rotulo(ax, x + 14.1, y + 2.6, "USB", pt=6, ha="center")
        caja(ax, x + 5.1, y + 25.71, 18, 25.5, fc="white", ec=GRIS)
        rotulo(ax, x + 14.1, y + 37, "ESP32", pt=6, ha="center")
        rotulo(ax, x + 14.1, y + 48.3, "antena", pt=6, ha="center", color=GRIS)
        for i in range(15):
            for xx, n, ha, dx in ((x + 1.46, ESP_IZQ[i], "right", -2.2), (x + 1.46 + 25.25, ESP_DER[i], "left", 2.2)):
                pin(ax, xx, y + 9.55 + i * G)
                rotulo(ax, xx + dx, y + 9.55 + i * G + .75, n, pt=6, ha=ha)
        return 46, 52
    if tipo == "ads":
        caja(ax, x, y, 28, 17, fc="#eef4fb")
        for i, n in enumerate(ADS):
            pin(ax, x + 2.57 + i * G, y + 17 - 1.35)
            rotulo(ax, x + 2.57 + i * G + .7, y + 18.1, n, pt=6, rot=90, va="top")
        return 28, 25
    if tipo == "ipak":
        caja(ax, x, y, 6.7, 6.2, fc="#dddddd")
        for i, n in enumerate("GDS"):
            caja(ax, x + 3.35 + (i - 1) * 2.286 - .38, y + 6.2, .76, 9, fc="white", lw=.5)
            rotulo(ax, x + 3.35 + (i - 1) * 2.286, y + 18.2, n, pt=7, ha="center")
        # por detrás: la aleta, y las patas en orden contrario
        x += 14
        caja(ax, x, y, 6.7, 6.2, fc="#dddddd")
        caja(ax, x + .7, y - 1, 5.3, 5.6, fc="#b9c4d0")
        rotulo(ax, x + 3.35, y + 2.6, "aleta", pt=6, ha="center")
        for i, n in enumerate("SDG"):
            caja(ax, x + 3.35 + (i - 1) * 2.286 - .38, y + 6.2, .76, 9, fc="white", lw=.5)
            rotulo(ax, x + 3.35 + (i - 1) * 2.286, y + 18.2, n, pt=7, ha="center")
        return 23, 19
    if tipo == "ra02":
        caja(ax, x, y, 17, 16, fc="#e9e9e9")
        rotulo(ax, x + 8.5, y + 8.6, "Ra-02", pt=7, ha="center")
        return 17, 16
    d = 12.0 if tipo == "f1" else 7.9
    ax.add_patch(Circle((x + d / 2, y + d / 2), d / 2, fc="#f6e7b8", ec=NEGRO, lw=.7))
    for s in (-1, 1):
        ax.plot([x + d / 2 + s * 2.55] * 2, [y + d - (1.2 if tipo == "f1" else 1.0), y + d + 8], color=NEGRO, lw=1.4)
    return d + 2, d + 9


def cabecera(ax, hoja, de):
    rotulo(ax, X0, 13, "Hoja de medidas: antes de pedir las PCB", pt=14, negrita=True)
    rotulo(ax, 197, 13, f"Hoja {hoja} de {de}", pt=8, ha="right", color=GRIS)
    return 17


def bloque(ax, y, piezas):
    """Título, dibujo 1:1 y tabla de una pieza. `piezas` es una entrada de PIEZAS."""
    ref, modelo, tipo, filas = piezas
    y = texto(ax, X0, y, f"**{ref}.** {modelo}", 184, pt=10)
    filas_t = [CAB] + [[*f, *(["sí / no"] * 3 if f[3].startswith("Exacto") else [""] * 3)] for f in filas]
    return tabla(ax, X0, y + 1, filas_t, ANCHOS, pt=7.4, relleno=1.8) + 3


def escala(ax, x, y):
    ax.plot([x, x + 50], [y, y], color=NEGRO, lw=1)
    for i in range(6):
        ax.plot([x + i * 10] * 2, [y - (2 if i in (0, 5) else 1.2), y], color=NEGRO, lw=1)
    rotulo(ax, x + 52, y, "Esta línea debe medir 50 mm. Si no, imprime al 100 %.", pt=7.5)


def firma(ax, y):
    rotulo(ax, X0, y, "Mide: ______________________      Repite: ______________________      Fecha: ____ / ____ / 2027", pt=9)


def hojas():
    por = {p[0]: p for p in PIEZAS}
    figs = []
    # 1: instrucciones, U2 y U3
    fig, ax = nueva_pagina()
    y = cabecera(ax, 1, 5)
    y = texto(ax, X0, y, "**No hay nada medido todavía.** Con calibre, tres veces cada medida y entre dos personas. Apunta las tres: cuenta la que más se aleje del valor esperado. "
              "Entre dos patas, mide de borde izquierdo a borde izquierdo. Las piezas están dibujadas a tamaño real: pon encima la de verdad y mira si coincide.", 184, pt=9) + 1
    y = texto(ax, X0, y, "**La PCB v1.0 no se puede pedir.** Los valores que valen son los de «Valor esperado» y «Se acepta». U5 es la Ra-02 suelta, sin adaptador: no la sueldes hasta pasar toda la hoja.",
              184, pt=9, color=ROJO) + 5
    escala(ax, X0, y)
    y += 6
    rotulo(ax, X0 + 62, y + 5, "U2 y U3, a tamaño real, con los componentes hacia ti.", pt=9)
    texto(ax, X0 + 62, y + 7, "El orden está leído en el plano del fabricante (dibujo 0J1921). Por detrás se ven las letras, y ahí el orden sale al revés.", 118, pt=8, color=GRIS)
    dibujo(ax, "pololu", X0, y), dibujo(ax, "pololu", X0 + 28, y)
    rotulo(ax, X0, y + 6, "U2", pt=8, negrita=True), rotulo(ax, X0 + 28, y + 6, "U3", pt=8, negrita=True)
    y = bloque(ax, y + 24, por["U2"])
    y = bloque(ax, y + 2, por["U3"])
    fin1 = y
    firma(ax, 285)
    figs.append(fig)
    # 2: U4
    fig, ax = nueva_pagina()
    y = cabecera(ax, 2, 5) + 6
    escala(ax, X0, y)
    y += 9
    dibujo(ax, "esp32", X0 + 6, y)
    texto(ax, X0 + 72, y + 2, "**U4 a tamaño real, con el USB arriba.** Está copiada del plano con cotas de Joy-it. Vuela la placa que coincida. Hay placas de 30 pines más estrechas, con las filas a 22,86 mm: esas no entran en la PCB v1.1.", 110, pt=9)
    texto(ax, X0 + 72, y + 22, "Marca cada pin al comprobar su nombre. En la placa, VIN también puede poner 5V.", 110, pt=9)
    y = bloque(ax, y + 57, por["U4"])
    a = list(por["U4"])
    a[0], a[1] = "U4 bis", "La placa ESP32 que ya tiene Ricardo. Marca y modelo: ______________________________"
    y = bloque(ax, y + 3, a)
    fin2 = y
    firma(ax, 285)
    figs.append(fig)
    # 3: U7, Q1 y Q2
    fig, ax = nueva_pagina()
    y = cabecera(ax, 3, 5) + 6
    escala(ax, X0, y)
    y += 6
    dibujo(ax, "ads", X0, y)
    texto(ax, X0 + 42, y + 2, "**U7 a tamaño real,** con los componentes hacia ti y los pines abajo. Se vende otro modelo de unos 30 × 20 mm: si llega ese, avisa.", 140, pt=9)
    y = bloque(ax, y + 27, por["U7"])
    y += 3
    dibujo(ax, "ipak", X0, y)
    texto(ax, X0 + 42, y + 2, "**Q1 y Q2 a tamaño real.** A la izquierda, con las letras hacia ti. A la derecha, por detrás: se ve la aleta de metal, y las patas salen en orden contrario. La aleta está unida a la pata D (la del medio). La pata se ensancha cerca del cuerpo: mide el grosor cerca de la punta.", 140, pt=9)
    y = bloque(ax, y + 21, por["Q1 y Q2"])
    fin3 = y
    firma(ax, 285)
    figs.append(fig)
    # 4: F1 y F2; 5: U5 y prueba 1:1
    fig, ax = nueva_pagina()
    y = cabecera(ax, 4, 5) + 6
    escala(ax, X0, y)
    y += 6
    dibujo(ax, "f1", X0, y), dibujo(ax, "f2", X0 + 22, y)
    rotulo(ax, X0 + 6, y + 6.6, "F1", pt=7, ha="center", negrita=True), rotulo(ax, X0 + 25.95, y + 4.6, "F2", pt=7, ha="center", negrita=True)
    texto(ax, X0 + 42, y + 2, "**F1 y F2 a tamaño real.** Las patas traen un doblez que hace de tope. Mide desde el doblez hasta lo alto del disco.", 140, pt=9)
    y = bloque(ax, y + 22, por["F1"])
    y = bloque(ax, y, por["F2"])
    fin4 = y
    firma(ax, 285)
    figs.append(fig)
    fig, ax = nueva_pagina()
    y = cabecera(ax, 5, 5) + 6
    escala(ax, X0, y)
    y += 6
    dibujo(ax, "ra02", X0, y)
    texto(ax, X0 + 42, y + 2, "**U5 a tamaño real** (solo el contorno). El latiguillo se prueba una o dos veces: el conector es muy pequeño y se gasta.", 140, pt=9)
    y = bloque(ax, y + 21, por["U5"])
    rotulo(ax, X0, y + 5, "Prueba con la placa de papel (solo con la PCB v1.1)", pt=11, negrita=True)
    y += 9
    for t in ("Impresas las dos placas al 100 %. El borde mide lo que pone el plano (±0,3 mm).   A: ______ × ______   B: ______ × ______",
              "Pegadas en cartón, con los agujeros hechos con una aguja.",
              "U2, U3, U4 y U7 entran sin forzar. Q1, Q2, F1 y F2, también. Los 16 contactos de U5 caen sobre los suyos.",
              "La aleta de Q1 y Q2 mira hacia donde dice el plano.",
              "Ninguna pieza monta sobre otra ni se sale del borde.",
              "El nombre de cada pin del módulo es el mismo que el del plano (leído en voz alta entre dos).",
              "Foto de cada placa guardada."):
        casilla(ax, X0, y)
        y = max(y + 6, texto(ax, X0 + 6.5, y - .2, t, 176, pt=9) + 1.5)
    y = texto(ax, X0, y + 2, "**¿Se pueden pedir las PCB?**   SÍ  /  NO        Qué hay que corregir: ____________________________________________", 184, pt=9.5)
    fin5 = y
    firma(ax, 285)
    figs.append(fig)
    fines = (fin1, fin2, fin3, fin4, fin5)
    for i, f in enumerate(fines, 1):
        assert f < 279, f"la hoja {i} se sale: acaba en {f:.0f} mm"
    print("  las hojas acaban en", [round(f) for f in fines], "mm de 279")
    return figs


def en_md():
    s = []
    for ref, modelo, _, filas in PIEZAS:
        if ref == "U3":
            continue
        nombre = "U2 y U3" if ref == "U2" else ref
        s += [f"**{nombre}.** " + ("Pololu U3V16F5 (n.º 4941) y U3V16F12 (n.º 4945). Se miden los dos." if ref == "U2" else modelo + "."), "",
              "| Qué medir | Valor esperado | Dibujado en la PCB v1.0 | Se acepta | Medido |", "|---|---|---|---|---|"]
        s += ["| " + " | ".join(f) + " | |" for f in filas] + [""]
    return "\n".join(s)


def main():
    ruta = guardar_pdf(SALIDA / "hoja-de-medidas-pcb.pdf", hojas(), "Hoja de medidas antes de pedir las PCB (Newton_CanSat)", "Medidas de los módulos")
    t = DOC.read_text(encoding="utf-8")
    a, resto = t.split(INICIO)
    DOC.write_text(a + INICIO + "\n\n" + en_md() + "\n" + FIN + resto.split(FIN)[1], encoding="utf-8", newline="\n")
    print("Escrito", ruta, "y la tabla de", DOC.name)


if __name__ == "__main__":
    main()
