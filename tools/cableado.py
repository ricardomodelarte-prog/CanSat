"""Dibujos de cableado del CanSat y de la estación de tierra.

Uso:  .venv/Scripts/python.exe tools/cableado.py

Genera en docs/img/:
    cableado-cansat.png / .svg              dibujo general del CanSat (A3 apaisado)
    cableado-cansat-alimentacion.png / .svg  y una hoja por subsistema (A4 apaisado):
    cableado-cansat-control.png / .svg       alimentación, control y sensores, radio
    cableado-cansat-radio.png / .svg         y alta tensión
    cableado-cansat-alta-tension.png / .svg
    cableado-tierra.png / .svg              estación de tierra
y la lista de cables dibujados en hardware/cableado.csv (la revisa tools/comprobar.py).

De dónde sale cada cosa:
  - Las conexiones salen de hardware/redes_previstas.json (el esquema). NADA se conecta a mano.
  - Cada módulo es un rectángulo con sus patillas en el orden del esquema. Las piezas pequeñas
    (resistencias, condensadores...) se juntan en "grupos" (un rectángulo por grupo) cuyas
    patillas son las redes que salen del grupo. Qué piezas van en cada grupo y dónde se dibuja
    cada rectángulo sí se decide aquí; el script comprueba que no falte ni sobre ninguna pieza
    ni ninguna red.
  - Cuando una red une varios rectángulos, primero se ponen los cables de la tabla de cables
    (hardware/tabla-de-cables.csv, así el dibujo y la tabla dicen lo mismo) y después se
    completan con los cables más cortos posibles, prefiriendo los que no salen de la placa.
  - Las líneas se trazan solas (búsqueda A*) en una cuadrícula de 2,5 mm, sin pisarse y con los
    menos cruces y codos posibles.
"""
import csv
import heapq
import json
import math
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
IMG = RAIZ / "docs" / "img"
CSV_CABLES = RAIZ / "hardware" / "cableado.csv"
TABLA = RAIZ / "hardware" / "tabla-de-cables.csv"
DATOS = json.loads((RAIZ / "hardware/redes_previstas.json").read_text(encoding="utf-8"))

# ----------------------------------------------------------------------------
# Colores de cada red (los mismos nombres de color que la tabla de cables, en lo posible)
# ----------------------------------------------------------------------------
NEGRO, ROJO, NARANJA, MAGENTA, MARRON, VIOLETA = "#111111", "#d62728", "#f08c00", "#d1007e", "#8c510a", "#7b2cbf"
ALTA = {"HV_OUT", "HV_S1", "HV_S2", "HILO", "HV_DIV1"}
DOCE = {"+12V_HV", "HV_MEDIO", "HV_IN", "HV_IN_F"}
SENALES = ["#1f6fd1", "#2e9e3e", "#0097a7", "#5b6abf", "#7a8c00", "#00796b", "#3f7fbf", "#6d8f3a", "#008fd5", "#4d7a8c"]


def color_red(red, todas):
    if red == "GND":
        return NEGRO
    if red in ("+5V", "5V_ELEV"):
        return ROJO
    if red == "+3V3":
        return NARANJA
    if red in DOCE:
        return MAGENTA
    if red in ALTA:
        return VIOLETA
    if red.startswith("BAT") or red == "VBAT":
        return MARRON
    senales = sorted(r for r in todas if r not in ("GND", "+5V", "5V_ELEV", "+3V3") and r not in DOCE and r not in ALTA
                     and not (r.startswith("BAT") or r == "VBAT"))
    return SENALES[senales.index(red) % len(SENALES)] if red in senales else SENALES[0]


def es_alimentacion(red):
    return red == "GND" or red in ("+5V", "+3V3", "VBAT") or red in DOCE or red.startswith("BAT")


# ----------------------------------------------------------------------------
# Bloques: módulos (una pieza) y grupos (varias piezas pequeñas de la misma placa)
# ----------------------------------------------------------------------------
LUGARES = {"A": "placa A", "B": "placa B", "F": "fuera de las placas", "AT": "caja de alta tensión", "T": "placa de tierra"}
HH = 3  # alto de la cabecera de cada rectángulo, en cuadros de 2,5 mm
C_PIN, C_CAB = 0.51, 0.60  # ancho de un carácter (en cuadros) en las patillas y en la cabecera


class Bloque:
    def __init__(self, id, titulo, linea2, lugar, izq, der, miembros, grupo, corto, ancho=0):
        self.id, self.titulo, self.linea2, self.lugar = id, titulo, linea2, lugar
        self.izq, self.der = list(izq), list(der)  # [(clave, etiqueta)]: clave = "REF.n" (módulo) o nombre de red (grupo)
        self.miembros, self.grupo, self.corto = miembros, grupo, corto
        n = max(len(self.izq), len(self.der), 1)
        self.h = HH + 2 * n
        wl = max([len(e) for _, e in self.izq] or [0]) * C_PIN
        wr = max([len(e) for _, e in self.der] or [0]) * C_PIN
        self.w = math.ceil(max(wl + wr + 2, len(titulo) * C_CAB + 1.5, len(linea2) * C_PIN + 1.5, ancho, 6))
        self.x = self.y = None
        self.internas = []
        self.npuentes = 0

    def pines(self):
        """(clave, lado, etiqueta, y, x del borde, x del ancla). El ancla es el punto donde empieza el cable."""
        for lado, lista in ((-1, self.izq), (1, self.der)):
            for i, (clave, et) in enumerate(lista):
                y = self.y + HH + 1 + 2 * i
                borde = self.x if lado < 0 else self.x + self.w
                yield clave, lado, et, y, borde, borde + 2 * lado


def M(ref, titulo, izq, der, lugar, linea2=None, ancho=0, internas=()):
    """Módulo o pieza suelta. izq/der = [(n.º de patilla, nombre)]; nombre "=texto" se escribe tal cual.
    internas = patillas que el propio módulo ya une por dentro (p. ej. las dos GND del ESP32)."""
    f = lambda lst: [(f"{ref}.{n}", (n, nom)) for n, nom in lst]
    return dict(ref=ref, titulo=titulo, izq=f(izq), der=f(der), lugar=lugar, linea2=linea2, grupo=False, ancho=ancho,
                internas=[tuple(f"{ref}.{n}" for n in par) for par in internas])


def G(id, titulo, miembros, izq, der, lugar, corto=None, ancho=0):
    """Grupo de piezas pequeñas. izq/der = nombres de las redes que salen del grupo."""
    return dict(ref=id, titulo=titulo, miembros=miembros.split(), izq=[(r, (None, r)) for r in izq], der=[(r, (None, r)) for r in der],
                lugar=lugar, grupo=True, corto=corto or titulo, ancho=ancho)


def rotulo(n, nom, lado):
    """Texto de la patilla: el número queda pegado al borde del rectángulo."""
    if nom.startswith("="):
        return nom[1:]
    if n is None and "@" in nom:
        red, ref = nom.split("@")
        return f"{red} ({ref})" if lado < 0 else f"({ref}) {red}"
    if n is None or nom == "":
        return nom or str(n)
    return f"{n} {nom}" if lado < 0 else f"{nom} {n}"


ESP_IZQ = ["EN", "GPIO36", "GPIO39", "GPIO34", "GPIO35", "GPIO32", "GPIO33", "GPIO25", "GPIO26", "GPIO27", "GPIO14", "GPIO12", "GPIO13", "GND", "VIN"]
ESP_DER = ["GPIO23", "GPIO22", "GPIO1", "GPIO3", "GPIO21", "GPIO19", "GPIO18", "GPIO5", "GPIO17", "GPIO16", "GPIO4", "GPIO2", "GPIO15", "GND", "3V3"]
ESP_I = list(enumerate(ESP_IZQ, 1))
ESP_D = list(enumerate(ESP_DER, 16))
RA02 = list(enumerate(["3V3", "GND", "SCK", "MISO", "MOSI", "NSS", "RST", "DIO0"], 1))
LED = [(2, "=A (+, pata larga)"), (1, "=K (−, pata corta)")]

CANSAT = [
    # --- fuera de las placas: batería, interruptores, tapón, avisos y módulos con cable
    M("BT1", "BT1 Batería 18650", [], [(1, "+"), (2, "−")], "F", "3 Ah, en su cuna"),
    M("U1", "U1 Protección 1S", [(1, "B+"), (2, "B−")], [(3, "P+"), (4, "P−")], "F", "placa de la batería"),
    M("S1", "S1 Interruptor general", [(1, "")], [(2, "")], "F", "en la tapa"),
    M("J1", "J1 Tapón de armado", [(1, "BAT")], [(2, "GEN")], "F", "enchufe, se ve desde fuera"),
    M("S2", "S2 Interruptor de radio", [(1, ""), (2, "")], [], "F", "en la tapa"),
    M("D2", "D2 LED rojo ARMADO", LED, [], "F"),
    M("D3", "D3 LED ámbar GENERADOR", LED, [], "F"),
    M("D10", "D10 LED verde ESTADO", LED, [], "F"),
    M("BZ1", "BZ1 Zumbador activo", [(1, "+"), (2, "−")], [], "F", "5 V"),
    M("U6", "U6 BME280 (presión)", list(enumerate(["VCC", "GND", "SCL", "SDA", "CSB", "SDO"], 1)), [], "F", "módulo GY-BME280"),
    M("U8", "U8 Lector microSD", list(enumerate(["3V3", "GND", "SCK", "MISO", "MOSI", "CS"], 1)), [], "F", "módulo de 3,3 V"),
    M("U9", "U9 GPS BN-220", list(enumerate(["VCC", "GND", "TX", "RX"], 1)), [], "F", "con su cable"),
    M("AE1", "AE1 Antena", [(1, "ANT")], [], "F", "hilo de 165 mm"),
    M("U10", "U10 Generador AT", [(1, "+12V"), (2, "GND")], [(3, "−HV")], "F", "12 V → −6 a −8 kV"),
    M("X1", "X1 Propulsor", [(1, "HILO"), (2, "ANILLO")], [], "F", "hilo y anillo"),
    # --- caja de alta tensión
    G("gAT", "Caja de alta tensión", "R33 R34 R35 R30 R31", ["HV_OUT"], ["HILO", "VDIV"], "AT", "caja AT"),
    # --- placa A
    M("U4", "U4 ESP32 DevKit 30 pines", ESP_I, ESP_D, "A", "ANTENA arriba, USB abajo", internas=[(14, 29)]),
    M("U5", "U5 Radio Ra-02", RA02, [(9, "ANT")], "A", "suelta, 433 MHz"),
    G("gArad", "Filtro de la radio", "C7 C8", ["+3V3", "GND"], [], "A", "C7 C8"),
    G("gAfilSD", "Filtro de la microSD", "C9 C10", [], ["+3V3@C9", "GND@C9"], "A", "C9 C10"),
    G("gAfil", "Filtros de 5 V y del BME280", "C11 C13 C14", ["+5V@C14", "GND@C14"], ["+5V@C13", "GND@C13", "+3V3@C11", "GND@C11"], "A", "C11 C13 C14"),
    G("gApull", "Resistencias de subida", "R4 R7 R8 R9", [], ["+3V3", "RADIO_ACTIVA", "SDA", "SCL", "SD_MISO"], "A", "R4 R7 R8 R9"),
    G("gAmed", "Filtros de medida", "C5 C6", [], ["BAT_MED", "TAPON_MED", "GND"], "A", "C5 C6"),
    G("gAavi", "LED y zumbador", "R28 R29 Q5", ["LED_A", "BZ_C"], ["LED_ESTADO", "ZUMBADOR", "GND"], "A", "R28 R29 Q5"),
    # --- placa B: batería, 5 V y 12 V
    M("F1", "F1 Fusible 1,85 A", [(1, "")], [(2, "")], "B", "rearmable"),
    G("gBvbat", "Filtro de VBAT", "C1 C2", ["VBAT"], ["GND@C1", "GND@C2"], "B", "C1 C2"),
    M("U2", "U2 Elevador 5 V", [], [(1, "VIN"), (2, "GND"), (3, "VOUT")], "B", "U3V16F5"),
    G("gB5v", "Salida de 5 V", "D1 C3 C4", ["5V_ELEV"], ["+5V", "GND"], "B", "D1 C3 C4"),
    G("gBmed", "Medida batería y tapón", "R1 R2 R5 R6 R3", ["VBAT", "BAT_HV", "GND"], ["BAT_MED", "TAPON_MED", "LED_ARM"], "B", "medida bat."),
    M("F2", "F2 Fusible 0,5 A", [(1, "")], [(2, "")], "B", "rearmable"),
    G("gB12e", "Filtro entrada 12 V", "FB1 C15", ["BAT_HV_F"], ["BAT_HV_L", "GND"], "B", "FB1 C15"),
    M("U3", "U3 Elevador 12 V", [(1, "VIN"), (2, "GND")], [(3, "VOUT")], "B", "U3V16F12, fijo"),
    G("gB12s", "Salida de 12 V", "C16 C17 D4", ["+12V_HV", "GND"], [], "B", "C16 C17 D4"),
    # --- placa B: corte del generador (MOSFET y su mando)
    G("gBq1", "Mando de Q1", "R10 R11 R12 R18 Q3", ["HV_ARMAR", "GND"], ["+12V_HV", "Q1_G"], "B", "mando Q1"),
    M("Q1", "Q1 MOSFET armar", [], [(1, "G"), (2, "D"), (3, "S")], "B", "IRFU9024N"),
    G("gBq2", "Mando de Q2", "R13 R14 R15 R19 Q4", ["HV_DISPARO", "GND"], ["HV_MEDIO", "Q2_G"], "B", "mando Q2"),
    M("Q2", "Q2 MOSFET disparo", [], [(1, "G"), (2, "D"), (3, "S")], "B", "IRFU9024N"),
    G("gBgen", "Salida al generador", "FB2 C18 R16 R17 C24 R21 R22", ["HV_IN", "GND"], ["HV_IN_F", "HV_IN_MED", "LED_HV"], "B", "salida gen."),
    # --- placa B: medida
    M("U7", "U7 ADS1115", list(enumerate(["VDD", "GND", "SCL", "SDA", "ADDR", "ALRT", "A0", "A1", "A2", "A3"], 1)), [], "B", "medida, 0x48"),
    G("gBref", "Referencia 1,65 V", "R23 R24 C19 C20 C12", ["+3V3", "VBIAS", "GND"], [], "B", "referencia"),
    G("gBshunt", "Shunt del anillo", "R20 R25 C21 D5 D6 D7", ["VBIAS", "AIN0", "GND"], ["ANILLO"], "B", "shunt"),
    G("gBdiv", "Divisor (parte baja)", "R32 R26 C22 C23 D8 D9", ["VBIAS", "AIN1", "+3V3", "GND"], ["VDIV"], "B", "divisor"),
]

TIERRA = [
    M("U1", "U1 ESP32 DevKit 30 pines", ESP_I, ESP_D, "T", "ANTENA arriba, USB abajo", internas=[(14, 29)]),
    M("U2", "U2 Radio Ra-02", RA02, [(9, "ANT")], "T", "con adaptador, 433 MHz"),
    G("gTcap", "Filtro de la radio", "C1 C2", ["+3V3", "GND"], [], "T", "C1 C2"),
    M("J1", "J1 Conector SMA", [(1, "CENTRO"), (2, "MASA")], [], "T", "a la Yagi por coaxial"),
]

# Posición (esquina de arriba a la izquierda, en cuadros) de cada rectángulo en el dibujo general.
# Con "e" se dibuja en espejo (las patillas de la izquierda pasan a la derecha).
POS_CANSAT = {
    # fuera, arriba a la izquierda: avisos, interruptor de radio y microSD
    "D10": (6, 8, "e"), "BZ1": (6, 18, "e"), "S2": (6, 28, "e"), "U8": (6, 39, "e"),
    # placa A
    "gAavi": (36, 12), "gAfilSD": (36, 40), "gAmed": (36, 24), "U4": (64, 10), "U5": (106, 10), "gArad": (106, 33), "gApull": (106, 44, "e"),
    "gAfil": (129, 44),
    # fuera, arriba a la derecha
    "AE1": (158, 6), "U6": (158, 14), "U9": (158, 38),
    # fuera, abajo a la izquierda: batería, interruptor general, tapón y LED
    "BT1": (8, 64, "e"), "U1": (8, 74), "S1": (7, 85), "J1": (7, 95), "D2": (7, 105, "e"), "D3": (7, 115, "e"),
    # placa B
    "F1": (32, 66), "gBvbat": (32, 75), "U2": (56, 66), "gB5v": (82, 66), "gBmed": (33, 89),
    "F2": (33, 114), "gB12e": (56, 112), "U3": (80, 112),
    "gBq1": (60, 88), "Q1": (84, 86, "e"), "gBq2": (60, 101), "Q2": (84, 100, "e"), "gB12s": (106, 116), "gBgen": (105, 100),
    "U7": (108, 64, "e"), "gBref": (132, 64), "gBshunt": (132, 77), "gBdiv": (132, 90),
    # alta tensión
    "X1": (176, 70), "gAT": (160, 95), "U10": (156, 113),
}
POS_TIERRA = {"U1": (14, 11), "U2": (56, 11), "gTcap": (56, 36), "J1": (86, 11)}

# Rectángulos de fondo (placas y zona de alta tensión): (x0, y0, x1, y1) en cuadros
ZONAS_CANSAT = [
    ("A", "PLACA A (control y radio)", (28, 5, 151, 61)),
    ("B", "PLACA B (alimentación y medida)", (26, 62, 150, 125)),
]
ZONA_AT = (152, 62, 189, 125)

# Hojas por subsistema: qué rectángulos salen en cada una
# Hojas por subsistema (A4 apaisado): cada una con su propia colocación, más apretada que en el dibujo general.
# Los cables son LOS MISMOS que en el dibujo general; los que salen de la hoja acaban en una flecha que dice a dónde van.
# "visita" = rectángulos que salen solo para ver de dónde vienen los cables (sus otras patillas no se rotulan).
HOJAS = {
    "alimentacion": dict(
        titulo="Alimentación: batería, 5 V, 12 V y tapón de armado",
        pos={"BT1": (2, 6), "U1": (26, 6), "F1": (49, 7), "S1": (72, 7),
             "gBvbat": (2, 22), "U2": (24, 21), "gB5v": (46, 22), "J1": (72, 22),
             "gBmed": (24, 38), "D2": (52, 39),
             "F2": (2, 57), "gB12e": (25, 56), "U3": (49, 56), "gB12s": (73, 56)},
        visita=set()),
    "control": dict(
        titulo="Control y sensores: ESP32, sensores, microSD, GPS y avisos",
        pos={"D10": (2, 4, "e"), "BZ1": (2, 17, "e"), "S2": (2, 30, "e"), "U8": (2, 46, "e"),
             "gAavi": (30, 6), "gAfilSD": (30, 48), "gAmed": (30, 30), "U4": (56, 4), "gApull": (91, 4, "e"), "gAfil": (91, 27),
             "U6": (91, 50), "U9": (113, 50)},
        visita=set()),
    "radio": dict(
        titulo="Radio: ESP32, Ra-02 y antena",
        pos={"U4": (2, 4), "U5": (32, 4), "gArad": (32, 28), "AE1": (56, 6)},
        visita={"U4"}),
    "alta-tension": dict(
        titulo="Alta tensión: corte del generador, generador, propulsor y su medida",
        pos={"gBq1": (2, 4), "Q1": (25, 3, "e"), "gBq2": (2, 17), "Q2": (25, 16, "e"), "gBgen": (46, 16),
             "U7": (2, 33, "e"), "gBref": (22, 32), "gBshunt": (22, 44), "gBdiv": (22, 56),
             "U10": (74, 16), "gAT": (76, 34), "X1": (101, 48), "D3": (70, 66)},
        visita=set(), zona_at=("U10", "gAT", "X1")),
}


def construir(defs, pos, clave):
    """Rectángulos de los que están en pos. Si están todos, se comprueba que no falte ni sobre nada."""
    redes = DATOS[clave]["redes"]
    valores = DATOS[clave]["valores"]
    bloques = []
    for d in defs:
        if d["ref"] not in pos:
            continue
        p = pos[d["ref"]]
        izq, der = (d["der"], d["izq"]) if len(p) > 2 and p[2] == "e" else (d["izq"], d["der"])
        izq = [(c, rotulo(n, nom, -1)) for c, (n, nom) in izq]
        der = [(c, rotulo(n, nom, 1)) for c, (n, nom) in der]
        if d["grupo"]:
            miembros = d["miembros"]
            b = Bloque(d["ref"], d["titulo"], " ".join(miembros), d["lugar"], izq, der, miembros, True, d["corto"], d["ancho"])
        else:
            ref = d["ref"]
            linea2 = d["linea2"] or valores.get(ref, "")
            b = Bloque(ref, d["titulo"], linea2, d["lugar"], izq, der, [ref], False, ref, d["ancho"])
            b.internas = d["internas"]
        b.x, b.y = p[0], p[1]
        if not b.grupo:
            # puentes que hay que soldar en el propio módulo: se dibujan dentro del rectángulo
            unidas = {q for par in b.internas for q in par[1:]}
            por_red = {}
            for c, _ in b.izq + b.der:
                if redes.get(c) and c not in unidas:
                    por_red.setdefault(redes[c], []).append(c)
            b.npuentes = sum(len(v) - 1 for v in por_red.values())
            b.w += math.ceil(0.4 * b.npuentes)
        bloques.append(b)
    if len(bloques) == len(defs):
        validar(bloques, redes, valores, clave)
    return bloques


def validar(bloques, redes, valores, clave):
    """Que no falte ni sobre ninguna pieza, patilla ni red."""
    errores = []
    de = {}
    for b in bloques:
        for m in b.miembros:
            if m in de:
                errores.append(f"{m} está en {de[m]} y en {b.id}")
            de[m] = b.id
    for ref in valores:
        if ref not in de:
            errores.append(f"{ref} no está en ningún rectángulo")
    for ref in de:
        if ref not in valores:
            errores.append(f"{ref} no existe en el esquema")
    for b in bloques:
        claves = [c for c, _ in b.izq + b.der]
        if len(set(claves)) != len(claves):
            errores.append(f"{b.id}: patilla repetida")
        if not b.grupo:
            ref = b.miembros[0]
            pines = {p for p in redes if p.split(".")[0] == ref}
            if pines != set(claves):
                errores.append(f"{b.id}: patillas dibujadas {sorted(set(claves))} y en el esquema {sorted(pines)}")
        else:
            tocadas = {redes[p] for p in redes if p.split(".")[0] in b.miembros and redes[p]}
            fuera = {redes[p] for p in redes if p.split(".")[0] not in b.miembros and redes[p]}
            salen = tocadas & fuera
            if salen != {c.split("@")[0] for c in claves}:
                errores.append(f"{b.id}: redes dibujadas {sorted(set(claves))}, redes que salen del grupo {sorted(salen)}")
    if errores:
        raise SystemExit(f"cableado.py ({clave}): " + "; ".join(errores))


def red_de(b, clave_pin, redes):
    return clave_pin.split("@")[0] if b.grupo else redes.get(clave_pin)


def pin_representante(b, clave, redes):
    """Patilla real de una pieza del grupo que está en esa red (para la lista de cables).
    Con "RED@REF" es la patilla de REF en esa red: así se sabe dónde soldar el cable."""
    red, _, ref = clave.partition("@")
    piezas = [ref] if ref else b.miembros
    return sorted((p for p in redes if p.split(".")[0] in piezas and redes[p] == red), key=orden_natural)[0]


def orden_natural(p):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", p)]


def leer_tabla():
    filas = []
    with TABLA.open(encoding="utf-8") as f:
        for fila in csv.DictReader(f, delimiter=";"):
            a = re.match(r"([A-Z]+\d+\.\d+)", fila["de"])
            b = re.match(r"([A-Z]+\d+\.\d+)", fila["a"])
            filas.append((fila["id"], a.group(1) if a else None, b.group(1) if b else None, fila["red"]))
    return filas


def sitio(b):
    """Dónde está físicamente: cada pieza de fuera de las placas es un sitio distinto."""
    return b.lugar if b.lugar in ("A", "B", "AT", "T") else b.id


def cables(bloques, clave):
    """Lista de cables: une todas las patillas de cada red, empezando por los de la tabla de cables."""
    redes = DATOS[clave]["redes"]
    por_id = {b.id: b for b in bloques}
    de_ref = {m: b for b in bloques for m in b.miembros}
    nodos = {}  # nodo (id del rectángulo, clave de patilla) -> (red, x, y)
    for b in bloques:
        for c, lado, et, y, borde, ax in b.pines():
            r = red_de(b, c, redes)
            if r:
                nodos[(b.id, c)] = (r, ax, y)
    padre = {n: n for n in nodos}

    def raiz(n):
        while padre[n] != n:
            padre[n] = padre[padre[n]]
            n = padre[n]
        return n

    lista = []

    def nodo_de_pin(p):
        ref = p.split(".")[0]
        b = de_ref.get(ref)
        if b is None:
            return None
        if not b.grupo:
            return (b.id, p)
        claves = [c for c, _ in b.izq + b.der]
        red = redes[p]
        for k in (f"{red}@{ref}", red):
            if k in claves:
                return (b.id, k)
        return (b.id, next(c for c in claves if c.split("@")[0] == red))

    # las patillas de un mismo grupo y una misma red ya están unidas dentro de la placa
    for n1 in nodos:
        for n2 in nodos:
            if n1 < n2 and n1[0] == n2[0] and por_id[n1[0]].grupo and nodos[n1][0] == nodos[n2][0]:
                padre[raiz(n1)] = raiz(n2)
    for b in bloques:
        for p1, p2 in b.internas:
            padre[raiz((b.id, p1))] = raiz((b.id, p2))
    grado = {}

    if clave == "cansat":
        for wid, pa, pb, red in leer_tabla():
            if not pa or not pb:
                continue  # p. ej. W47, la malla del generador: no es una patilla del esquema
            na, nb = nodo_de_pin(pa), nodo_de_pin(pb)
            if na is None or nb is None or na == nb or raiz(na) == raiz(nb):
                continue
            padre[raiz(na)] = raiz(nb)
            grado[na] = grado.get(na, 0) + 1
            grado[nb] = grado.get(nb, 0) + 1
            lista.append(dict(id=wid, red=nodos[na][0], a=na, b=nb, pa=pa, pb=pb))
    por_red = {}
    for n, (r, x, y) in nodos.items():
        por_red.setdefault(r, []).append(n)
    for r, ns in sorted(por_red.items()):
        pares = []
        for i, n1 in enumerate(ns):
            for n2 in ns[i + 1:]:
                l1, l2 = sitio(por_id[n1[0]]), sitio(por_id[n2[0]])
                d = abs(nodos[n1][1] - nodos[n2][1]) + abs(nodos[n1][2] - nodos[n2][2]) + (1000 if l1 != l2 else 0)
                pares.append((d, n1, n2))
        # como mucho 3 cables por patilla (no caben más en el dibujo), salvo que no haya otro remedio
        for limite in (3, 99):
            for d, n1, n2 in sorted(pares):
                if raiz(n1) != raiz(n2) and grado.get(n1, 0) < limite and grado.get(n2, 0) < limite:
                    padre[raiz(n1)] = raiz(n2)
                    grado[n1] = grado.get(n1, 0) + 1
                    grado[n2] = grado.get(n2, 0) + 1
                    lista.append(dict(id="", red=r, a=n1, b=n2, pa=None, pb=None))
    # patilla real de cada extremo, tipo (cable suelto o puente en la misma placa) y número
    cuenta = {}
    for c in lista:
        for k, kp in (("a", "pa"), ("b", "pb")):
            b = por_id[c[k][0]]
            if not c[kp]:
                c[kp] = pin_representante(b, c[k][1], redes) if b.grupo else c[k][1]
        la, lb = sitio(por_id[c["a"][0]]), sitio(por_id[c["b"][0]])
        mismo = c["a"][0] == c["b"][0]
        c["interno"] = mismo
        c["tipo"] = "puente" if la == lb and (la in ("A", "B") or mismo) else "cable"
        if not c["id"]:
            pref = "T" if clave == "tierra" else ("M" if mismo and la not in ("A", "B") else (la if c["tipo"] == "puente" else "N"))
            cuenta[pref] = cuenta.get(pref, 0) + 1
            c["id"] = f"{pref}{cuenta[pref]:02d}"
    lista.sort(key=lambda c: orden_natural(c["id"]))
    return lista, nodos


# ----------------------------------------------------------------------------
# Trazado de las líneas: A* en una cuadrícula, sin pisar otras líneas, con pocos codos y cruces
# ----------------------------------------------------------------------------
CODO, CRUCE = 3, 5


class Rejilla:
    def __init__(self, W, H):
        self.W, self.H = W, H
        self.bloq = bytearray(W * H)
        self.dueno = [None] * (W * H)
        self.occ = ([-1] * (W * H), [-1] * (W * H))  # 0 = horizontal, 1 = vertical

    def bloquear(self, x0, y0, x1, y1):
        x0, y0, x1, y1 = math.floor(x0), math.floor(y0), math.ceil(x1), math.ceil(y1)
        for y in range(max(0, y0), min(self.H, y1 + 1)):
            for x in range(max(0, x0), min(self.W, x1 + 1)):
                self.bloq[y * self.W + x] = 1

    def buscar(self, s, t, ns, nt, pisar=False):
        W, H = self.W, self.H
        bloq, dueno, oc = self.bloq, self.dueno, self.occ
        tx, ty = t % W, t // W
        mejor = {s * 2: 0}
        previo = {}
        pq = [(abs(s % W - tx) + abs(s // W - ty), 0, s * 2)]
        while pq:
            f, g, st = heapq.heappop(pq)
            if g > mejor.get(st, 1e18):
                continue
            c, o = st >> 1, st & 1
            if c == t:
                camino = [c]
                while st in previo:
                    st = previo[st]
                    camino.append(st >> 1)
                return camino[::-1], g
            x, y = c % W, c // W
            libre_c = (oc[0][c] == -1 and oc[1][c] == -1) or dueno[c] is not None
            for dx, dy, no in ((1, 0, 0), (-1, 0, 0), (0, 1, 1), (0, -1, 1)):
                nx, ny = x + dx, y + dy
                if nx < 0 or ny < 0 or nx >= W or ny >= H:
                    continue
                n = ny * W + nx
                if bloq[n]:
                    continue
                d = dueno[n]
                if d is not None and d != ns and d != nt:
                    continue
                coste = 1
                propia = d is not None  # casillas de salida de la propia patilla: se pueden compartir
                if n != t and not propia and oc[no][n] != -1:
                    if not pisar:
                        continue
                    coste += 200
                if no != o:
                    if c != s and not libre_c:
                        if not pisar:
                            continue
                        coste += 200
                    if c != s:
                        coste += CODO
                if n != t and not propia and oc[1 - no][n] != -1:
                    coste += CRUCE
                ng = g + coste
                k = n * 2 + no
                if ng < mejor.get(k, 1e18):
                    mejor[k] = ng
                    previo[k] = st
                    heapq.heappush(pq, (ng + abs(nx - tx) + abs(ny - ty), ng, k))
        if getattr(self, "max_debug", False):
            return None, len(mejor)
        return None, None

    def marcar(self, camino, i):
        W = self.W
        for a, b in zip(camino, camino[1:]):
            o = 0 if abs(a - b) == 1 else 1
            for c in (a, b):
                if self.occ[o][c] == -1:
                    self.occ[o][c] = i

    def quitar(self, i):
        for o in (0, 1):
            arr = self.occ[o]
            for k, v in enumerate(arr):
                if v == i:
                    arr[k] = -1


def huecos(bloques):
    """Avisa si dos rectángulos están tan cerca que sus patillas pueden quedar encerradas."""
    avisos = []
    for a in bloques:
        for b in bloques:
            if a is b or not (a.y - 2 < b.y + b.h and b.y - 2 < a.y + a.h):
                continue
            if 0 <= b.x - (a.x + a.w):
                gap = b.x - (a.x + a.w)
                minimo = 3 + 4 * bool(a.der) + 4 * bool(b.izq)
                if gap < minimo:
                    avisos.append(f"{a.id} y {b.id} están a {gap} cuadros (mínimo {minimo})")
    return avisos


def trazar(W, H, bloques, lista_cables, anclas, obstaculos, pasadas=2, salida=None):
    """Devuelve {índice del cable: lista de puntos (x, y)}."""
    for aviso in huecos(bloques):
        print("  AVISO de colocación:", aviso)
    rej = Rejilla(W, H)
    salida = salida or {}
    rej.bloquear(0, 0, W - 1, 0)
    rej.bloquear(0, H - 1, W - 1, H - 1)
    rej.bloquear(0, 0, 0, H - 1)
    rej.bloquear(W - 1, 0, W - 1, H - 1)
    for b in bloques:
        rej.bloquear(b.x - 1, b.y - 1, b.x + b.w + 1, b.y + b.h + 1)
    for (x0, y0, x1, y1) in obstaculos:
        rej.bloquear(x0, y0, x1, y1)
    for n, (x, y) in anclas.items():
        i = y * W + x
        rej.bloq[i] = 0
        rej.dueno[i] = n
    # la casilla siguiente hacia fuera también es de la patilla: así ningún cable puede quedar encerrado
    for n, (x, y) in anclas.items():
        lado = salida.get(n, 0)
        for k in (1,):
            if lado and 0 < x + k * lado < W - 1:
                i = y * W + x + k * lado
                if not rej.bloq[i] and rej.dueno[i] is None:
                    rej.dueno[i] = n
    caminos = {}
    # los puentes dentro de un mismo módulo (p. ej. CSB-VCC del BME280) van los últimos: si no, encierran a las patillas
    ultimo = lambda i: lista_cables[i]["a"][0] == lista_cables[i]["b"][0]
    orden = sorted(range(len(lista_cables)), key=lambda i: (ultimo(i), dist(anclas, lista_cables[i])))
    malos = set()
    pasada = 0
    while True:
        if pasada:
            orden = sorted(caminos, key=lambda i: (i not in malos, ultimo(i), -caminos[i][1]))
        if malos:
            # un cable encerrado: se quitan antes los cables que pasan cerca de sus extremos
            cerca = set()
            for i in malos:
                for n in (lista_cables[i]["a"], lista_cables[i]["b"]):
                    ax_, ay_ = anclas[n]
                    for j, (cam, _) in caminos.items():
                        if j not in malos and any(abs(k % W - ax_) <= 8 + 4 * pasada and abs(k // W - ay_) <= 8 + 4 * pasada for k in cam):
                            cerca.add(j)
            for j in malos | cerca:
                if j in caminos:
                    rej.quitar(j)
                    del caminos[j]
            orden = [i for i in orden if i in malos] + sorted(cerca, key=lambda j: dist(anclas, lista_cables[j])) + \
                [i for i in orden if i not in malos and i not in cerca]
        malos = set()
        for i in orden:
            c = lista_cables[i]
            if c.get("interno"):
                continue
            if i in caminos:
                rej.quitar(i)
            (xa, ya), (xb, yb) = anclas[c["a"]], anclas[c["b"]]
            cam, coste = rej.buscar(ya * W + xa, yb * W + xb, c["a"], c["b"])
            if cam is None:
                cam, coste = rej.buscar(ya * W + xa, yb * W + xb, c["a"], c["b"], pisar=True)
                malos.add(i)
            if cam is None:
                volcar(rej, xa, ya)
                volcar(rej, xb, yb)
                raise SystemExit(f"No encuentro camino para el cable {c['id']} ({c['pa']} - {c['pb']}); cambiad las posiciones")
            caminos[i] = (cam, coste)
            rej.marcar(cam, i)
        pasada += 1
        if pasada > pasadas and not malos:
            break
        if pasada > pasadas + 6:
            for i in malos:
                c = lista_cables[i]
                rej.quitar(i)
                (xa, ya), (xb, yb) = anclas[c["a"]], anclas[c["b"]]
                for (p, q, na, nb) in ((ya * W + xa, yb * W + xb, c["a"], c["b"]), (yb * W + xb, ya * W + xa, c["b"], c["a"])):
                    rej.max_debug = True
                    print(c["id"], "alcanzables desde", na, rej.buscar(p, -1, na, nb)[1])
                for n in (c["a"], c["b"]):
                    volcar(rej, *anclas[n])
            raise SystemExit("Hay cables que pisan otros: " + ", ".join(lista_cables[i]["id"] for i in malos) + "; cambiad las posiciones")
    # cruce = una casilla con una línea horizontal y otra vertical que no es la salida de una patilla ni un codo
    cruces = 0
    for k in range(W * H):
        h, v = rej.occ[0][k], rej.occ[1][k]
        if h != -1 and v != -1 and h != v and rej.dueno[k] is None:
            ch, cv = caminos[h][0], caminos[v][0]
            ih, iv = ch.index(k), cv.index(k)
            recta = lambda cam, i: 0 < i < len(cam) - 1 and (cam[i - 1] - cam[i]) == (cam[i] - cam[i + 1])
            if recta(ch, ih) and recta(cv, iv):
                cruces += 1
    return {i: [(k % W, k // W) for k in cam] for i, (cam, _) in caminos.items()}, cruces


def volcar(rej, cx, cy, r=12):
    """Para depurar: dibuja en texto la cuadrícula alrededor de un punto."""
    W = rej.W
    for y in range(max(0, cy - r), min(rej.H, cy + r)):
        fila = ""
        for x in range(max(0, cx - r * 2), min(W, cx + r * 2)):
            i = y * W + x
            h, v = rej.occ[0][i] != -1, rej.occ[1][i] != -1
            fila += ("@" if (x, y) == (cx, cy) else "#" if rej.bloq[i] else ("a" if rej.dueno[i] is not None else
                     "+" if h and v else "-" if h else "|" if v else "."))
        print(f"{y:4d} {fila}")
    print()


def dist(anclas, c):
    (xa, ya), (xb, yb) = anclas[c["a"]], anclas[c["b"]]
    return abs(xa - xb) + abs(ya - yb)


def simplificar(pts):
    """Deja solo los puntos donde la línea cambia de dirección."""
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = out[-1], pts[i], pts[i + 1]
        if (b[0] - a[0]) * (c[1] - b[1]) != (b[1] - a[1]) * (c[0] - b[0]):
            out.append(b)
    out.append(pts[-1])
    return out


# ----------------------------------------------------------------------------
# Dibujo
# ----------------------------------------------------------------------------
def figura(W, H, s):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "DejaVu Sans", "svg.fonttype": "none"})
    fig = plt.figure(figsize=(W * s / 25.4, H * s / 25.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.axis("off")
    return fig, ax


def pt(u, s):
    """Tamaño en puntos de algo que mide u cuadros."""
    return u * s / 0.3528


SITIO_TXT = {"A": "en la placa A", "B": "en la placa B", "F": "fuera de las placas", "AT": "caja de alta tensión", "T": ""}
COLOR_LUGAR = {"A": "#eaf4e4", "B": "#fdeee9", "F": "#ffffff", "AT": "#f3e9fb", "T": "#e8f0fb"}


def dibujar_bloque(ax, b, s, redes, todas, otra=(), conectadas=()):
    from matplotlib.patches import FancyBboxPatch
    fc = "#ffffff" if b.lugar == "F" else ("#fffdf5" if b.grupo else "#ffffff")
    ec = "#333333"
    ax.add_patch(FancyBboxPatch((b.x, b.y), b.w, b.h, boxstyle="round,pad=0,rounding_size=0.5", fc=fc, ec=ec,
                                lw=pt(0.08, s) if not b.grupo else pt(0.06, s), ls="-" if not b.grupo else (0, (4, 2)), zorder=3))
    ax.plot([b.x, b.x + b.w], [b.y + HH - 0.3, b.y + HH - 0.3], color="#bbbbbb", lw=pt(0.03, s), zorder=3)
    ax.text(b.x + b.w / 2, b.y + 0.95, b.titulo, ha="center", va="center", fontsize=pt(0.95, s), fontweight="bold", zorder=4)
    ax.text(b.x + b.w / 2, b.y + 2.05, b.linea2, ha="center", va="center", fontsize=pt(0.78, s), color="#555555",
            style="italic", zorder=4)
    for c, lado, et, y, borde, anc in b.pines():
        r = red_de(b, c, redes)
        col = color_red(r, todas) if r else "#aaaaaa"
        xt = borde - lado * (0.45 + 0.4 * b.npuentes)
        if (b.id, c) in otra:
            ax.text(xt, y, et, ha="left" if lado < 0 else "right", va="center", fontsize=pt(0.82, s), color="#999999", zorder=4)
            ax.text(borde + lado * 0.4, y, "otra hoja", ha="right" if lado < 0 else "left", va="center", fontsize=pt(0.62, s),
                    color="#999999", style="italic", zorder=4)
            continue
        ax.text(xt, y, et, ha="left" if lado < 0 else "right", va="center", fontsize=pt(0.82, s),
                color="#222222" if r else "#999999", zorder=4)
        unida = next((q for par in b.internas for q in par if c in par and q != c), None)
        if r and unida and (b.id, c) not in conectadas:
            ax.text(borde + lado * 0.4, y, f"= {unida.split('.')[1]}, por dentro", ha="right" if lado < 0 else "left",
                    va="center", fontsize=pt(0.62, s), color="#777777", style="italic", zorder=4)
        elif r:
            ax.plot([borde, borde + lado * 1.0], [y, y], color=col, lw=pt(0.16, s), solid_capstyle="butt", zorder=5)
            ax.plot([borde], [y], marker="o", ms=pt(0.42, s), color=col, mec="#222222", mew=pt(0.03, s), zorder=6)
        else:
            ax.text(borde + lado * 0.4, y, "libre", ha="right" if lado < 0 else "left", va="center", fontsize=pt(0.62, s),
                    color="#999999", zorder=4)


def etiquetas_cable(c):
    r = c["red"]
    nombre = "ALTA TENSIÓN" if r in ALTA else ("" if r in ("GND",) else r)
    if c["id"] in ("W42", "W43"):      # llevan en medio el conector J2
        return f"{c['id']} por J2"
    if c["id"].startswith("W"):
        return f"{c['id']} {nombre}".strip()
    if es_alimentacion(r) and r not in DOCE:
        return ""
    return nombre


def colocar_etiquetas(ax, s, lista, caminos, todas, ocupado):
    """Escribe el nombre de cada cable sobre su tramo recto más largo sin cruces."""
    import matplotlib.patheffects as pe  # noqa: F401
    puestos = list(ocupado)
    cruces = {}
    for i, pts in caminos.items():
        for p in pts:
            cruces[p] = cruces.get(p, 0) + 1
    for i, pts in sorted(caminos.items(), key=lambda kv: len(kv[1])):
        c = lista[i]
        txt = "" if c.get("ext") else etiquetas_cable(c)
        if not txt:
            continue
        largo = len(txt) * 0.47 + 0.6
        mejor = None
        tramos = simplificar(pts)
        for a, b in zip(tramos, tramos[1:]):
            horiz = a[1] == b[1]
            L = abs(b[0] - a[0]) + abs(b[1] - a[1])
            if L < largo + 1:
                continue
            paso = 0.5
            n = int((L - largo) / paso)
            for k in range(n + 1):
                t = 0.5 + k * paso + largo / 2
                cx = a[0] + (t if b[0] > a[0] else -t) if horiz else a[0]
                cy = a[1] + (t if b[1] > a[1] else -t) if not horiz else a[1]
                caja = (cx - largo / 2, cy - 0.45, cx + largo / 2, cy + 0.45) if horiz else (cx - 0.45, cy - largo / 2, cx + 0.45, cy + largo / 2)
                malo = sum(1 for (x0, y0, x1, y1) in puestos if not (caja[2] <= x0 or x1 <= caja[0] or caja[3] <= y0 or y1 <= caja[1]))
                cruza = sum(cruces.get((x, y), 0) - 1 for x in range(math.floor(caja[0]), math.ceil(caja[2]) + 1)
                            for y in range(math.floor(caja[1]), math.ceil(caja[3]) + 1) if (x, y) in cruces and ((x, y) not in set(pts)))
                punt = malo * 100 + cruza * 10 + (0 if horiz else 3) + abs(t - L / 2) * 0.05
                if mejor is None or punt < mejor[0]:
                    mejor = (punt, cx, cy, horiz, caja)
        if mejor is None:
            continue
        _, cx, cy, horiz, caja = mejor
        puestos.append(caja)
        col = color_red(c["red"], todas)
        ax.text(cx, cy, txt, ha="center", va="center", rotation=0 if horiz else 90, fontsize=pt(0.72, s), color=col,
                fontweight="bold", zorder=9, bbox=dict(fc="white", ec=col, lw=pt(0.03, s), pad=pt(0.08, s), boxstyle="round,pad=0.15"))


def dibujar_cables(ax, s, lista, caminos, bloques, todas, extremo):
    import matplotlib.patheffects as pe
    por_id = {b.id: b for b in bloques}
    for i, pts in caminos.items():
        c = lista[i]
        col = color_red(c["red"], todas)
        cam = [extremo[c["a"]]] + simplificar(pts) + [extremo[c["b"]]]
        xs, ys = zip(*cam)
        grueso = 0.20 if c["tipo"] == "cable" else 0.12
        if c["red"] in ALTA:
            grueso = 0.30
        ax.plot(xs, ys, color=col, lw=pt(grueso, s), solid_joinstyle="miter", solid_capstyle="butt", zorder=7,
                path_effects=[pe.Stroke(linewidth=pt(grueso + 0.22, s), foreground="white"), pe.Normal()])
    # punto donde se separan dos cables que salen de la misma patilla
    desde = {}
    for i, pts in caminos.items():
        desde.setdefault(lista[i]["a"], []).append(pts)
        desde.setdefault(lista[i]["b"], []).append(pts[::-1])
    for n, cams in desde.items():
        if len(cams) < 2:
            continue
        k = 0
        while all(len(c) > k + 1 for c in cams) and len({c[k + 1] for c in cams}) == 1:
            k += 1
        x, y = cams[0][k]
        col = color_red(lista[next(i for i in caminos if n in (lista[i]["a"], lista[i]["b"]))]["red"], todas)
        ax.plot([x], [y], marker="o", ms=pt(0.55, s), color=col, mec="white", mew=pt(0.05, s), zorder=8)


def leyenda(ax, s, x, y, ancho, general=True):
    from matplotlib.patches import FancyBboxPatch
    items = [("GND (masa)", NEGRO), ("+5 V", ROJO), ("+3,3 V", NARANJA), ("12 V del generador", MAGENTA),
             ("batería (VBAT, BAT_…)", MARRON), ("ALTA TENSIÓN", VIOLETA), ("señales (nombre escrito en el cable)", SENALES[0])]
    xx = x
    for t, col in items:
        ax.plot([xx, xx + 3], [y, y], color=col, lw=pt(0.25, s), solid_capstyle="butt")
        ax.text(xx + 3.6, y, t, va="center", fontsize=pt(0.85, s))
        xx += 4.4 + len(t) * 0.5
    y2 = y + 2.0
    ax.plot([x, x + 3], [y2, y2], color="#444444", lw=pt(0.20, s))
    ax.text(x + 3.6, y2, "línea gruesa: cable suelto (Wnn = número en la tabla de cables)", va="center", fontsize=pt(0.85, s))
    x3 = x + 36
    ax.plot([x3, x3 + 3], [y2, y2], color="#444444", lw=pt(0.12, s))
    ax.text(x3 + 3.6, y2, "línea fina: pista de la placa (ya hecha)", va="center", fontsize=pt(0.85, s))
    x4 = x3 + 28
    ax.add_patch(FancyBboxPatch((x4, y2 - 0.7), 3, 1.4, boxstyle="round,pad=0,rounding_size=0.3", fc="#fffdf5", ec="#333333",
                                ls=(0, (4, 2)), lw=pt(0.05, s)))
    ax.text(x4 + 3.6, y2, "rectángulo de rayas: grupo de piezas pequeñas (ver el dibujo de la placa)", va="center", fontsize=pt(0.85, s))
    ax.text(x, y + 4.0, "Cada cable va de una patilla a otra: no hay empalmes a mitad de camino. Donde dos líneas se cruzan NO están unidas. "
            "Un punto gordo: ahí se separan dos cables soldados a la misma patilla.",
            va="center", fontsize=pt(0.85, s), color="#333333")
    ax.text(x, y + 5.8, "Patillas en el orden del esquema: mirad el nombre impreso en el módulo. Una línea dentro de un módulo es un "
            "puente soldado en él. El color de la línea es el de la red, no el del cable: ese está en la tabla de cables.",
            va="center", fontsize=pt(0.85, s), color="#333333")


def dibujar_hoja(nombre, titulo, bloques, lista, clave, W, H, s, zonas, zona_at, salida, sub=None, etiquetas_ext=None,
                 desplaz=(0, 0), nota_extra="", margenes=(0, 0), y_leyenda=None, rotular_sitio=False, otra=()):
    """Traza y dibuja una hoja. Devuelve (número de cables dibujados, cruces)."""
    redes = DATOS[clave]["redes"]
    todas = set(r for r in redes.values() if r)
    dx, dy = desplaz
    for b in bloques:
        b.x, b.y = b.x + dx, b.y + dy
    anclas, extremo = {}, {}
    for b in bloques:
        for c, lado, et, y, borde, anc in b.pines():
            anclas[(b.id, c)] = (anc, y)
            extremo[(b.id, c)] = (borde + lado * 1.0, y)
    for b in bloques:
        for c, lado, et, y, borde, anc in b.pines():
            if (b.id, c) in otra:
                del anclas[(b.id, c)]
    yl = y_leyenda or H - 9.5
    obst = [(1, 1, W - 2, 6), (1, math.floor(yl) - 1, W - 2, H - 1)]  # título y leyenda
    for b in bloques:
        for c, lado, et, y, borde, anc in b.pines():
            unida = any(c in par for par in b.internas) and not any((b.id, c) in (w["a"], w["b"]) for w in lista)
            if (b.id, c) in otra or unida:
                obst.append((min(borde, borde + 5 * lado), y, max(borde, borde + 5 * lado), y))
                anclas.pop((b.id, c), None)
    zonas = [(l, t, (x0 + dx, y0 + dy, x1 + dx, y1 + dy)) for l, t, (x0, y0, x1, y1) in zonas]
    for l, t, (x0, y0, x1, y1) in zonas:
        obst.append((x0 + 1, y0 + 1, x0 + 2 + math.ceil(len(t) * 0.8), y0 + 2))
    if zona_at:
        zx0, zy0, zx1, zy1 = (zona_at[0] + dx, zona_at[1] + dy, zona_at[2] + dx, zona_at[3] + dy)
        obst.append((zx0 + 1, zy0 + 1, zx1 - 1, zy0 + 4))
    # cables que siguen en otra hoja: van a un "terminal" en el margen, donde se escribe a dónde siguen
    ext = etiquetas_ext or {}
    ml, mr = margenes
    if ext:
        obst += [(0, 7, ml - 2, H - 10), (W - mr + 1, 7, W - 1, H - 10)]
    usados = {-1: set(), 1: set()}
    terminales = {}
    lista = list(lista)
    por_id = {b.id: b for b in bloques}
    for n, (txt, wid) in sorted(ext.items(), key=lambda kv: anclas[kv[0]][1]):
        x, y = anclas[n]
        lado = -1 if extremo[n][0] > x else 1
        for k in range(0, 200):
            yy = y + (k // 2 + 1) * (1 if k % 2 else -1) if k else y
            if 8 <= yy <= yl - 3 and not ({yy - 1, yy, yy + 1} & usados[lado]):
                break
        usados[lado].add(yy)
        xt = ml - 1 if lado < 0 else W - mr
        terminales[n] = (xt, yy, lado, txt)
        anclas[("→", n)] = (xt, yy)
        extremo[("→", n)] = (xt + lado * 0.6, yy)
        lista.append(dict(id=wid, red=red_de(por_id[n[0]], n[1], redes), a=n, b=("→", n), tipo="cable", ext=True, pa=n[1], pb="otra hoja"))
    sale = {n: (1 if anclas[n][0] > extremo[n][0] else -1) for n in anclas}
    caminos, cruces = trazar(W, H, bloques, lista, anclas, obst, salida=sale)

    fig, ax = figura(W, H, s)
    from matplotlib.patches import FancyBboxPatch, Rectangle
    for l, t, (x0, y0, x1, y1) in zonas:
        ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=1.2", fc=COLOR_LUGAR[l],
                                    ec="#8a8a8a", lw=pt(0.06, s), zorder=0))
        ax.text(x0 + 1, y0 + 1.6, t, fontsize=pt(1.25, s), fontweight="bold", color="#555555", va="center", zorder=1)
    if zona_at:
        ax.add_patch(Rectangle((zx0, zy0), zx1 - zx0, zy1 - zy0, fc="#f6edff", ec=VIOLETA, lw=pt(0.25, s), ls=(0, (5, 3)), zorder=1,
                               hatch=None))
        ax.add_patch(Rectangle((zx0 + 0.5, zy0 + 0.6), zx1 - zx0 - 1, 3.2, fc=VIOLETA, ec="none", zorder=8))
        ax.text((zx0 + zx1) / 2, zy0 + 1.55, "⚠ ZONA DE ALTA TENSIÓN (−6 a −8 kV)", ha="center", va="center", fontsize=pt(1.35, s),
                fontweight="bold", color="white", zorder=9)
        ax.text((zx0 + zx1) / 2, zy0 + 3.05, "Conectar lo último y con S1 apagado y sin tapón. No tocar con el generador encendido.",
                ha="center", va="center", fontsize=pt(0.78, s), color="white", zorder=9)
    for b in bloques:
        conectadas = {c[k] for c in lista for k in ("a", "b")}
        dibujar_bloque(ax, b, s, redes, todas, otra, conectadas)
    # puentes dentro de un mismo módulo
    k_bloque = {}
    for c in lista:
        if not c.get("interno"):
            continue
        b = por_id[c["a"][0]]
        k = k_bloque.get(b.id, 0)
        k_bloque[b.id] = k + 1
        (_, y1), (_, y2) = anclas[c["a"]], anclas[c["b"]]
        lado = -1 if anclas[c["a"]][0] < b.x else 1
        borde = b.x if lado < 0 else b.x + b.w
        xk = borde - lado * (0.3 + 0.4 * k)
        ax.plot([borde, xk, xk, borde], [y1, y1, y2, y2], color=color_red(c["red"], todas), lw=pt(0.14, s), zorder=6,
                solid_joinstyle="miter")
    dibujar_cables(ax, s, lista, caminos, bloques, todas, extremo)
    ocupado = [(b.x - 0.5, b.y - 0.5, b.x + b.w + 0.5, b.y + b.h + 0.5) for b in bloques]
    colocar_etiquetas(ax, s, lista, caminos, todas, ocupado)
    for n, (xt, yy, lado, txt) in terminales.items():
        col = color_red(red_de(por_id[n[0]], n[1], redes), todas)
        ax.text(xt + lado * 0.9, yy, txt, ha="left" if lado > 0 else "right", va="center", fontsize=pt(0.78, s), color=col, zorder=9,
                bbox=dict(fc="white", ec=col, lw=pt(0.04, s), boxstyle="larrow,pad=0.2" if lado < 0 else "rarrow,pad=0.2"))
    ax.text(W / 2, 2.4, titulo, ha="center", va="center", fontsize=pt(1.9, s), fontweight="bold")
    sub_txt = sub or ""
    ax.text(W / 2, 4.6, sub_txt, ha="center", va="center", fontsize=pt(0.95, s), color="#333333")
    leyenda(ax, s, 2, yl, W - 4)
    if rotular_sitio:
        for b in bloques:
            ax.text(b.x + b.w, b.y - 0.55, SITIO_TXT[b.lugar], ha="right", va="center", fontsize=pt(0.7, s), color="#666666",
                    style="italic", zorder=4)
    if nota_extra:
        ax.text(2, yl + 7.6, nota_extra, ha="left", va="center", fontsize=pt(0.85, s), color=VIOLETA)
    for ext_ in ("png", "svg"):
        fig.savefig(IMG / f"{salida}.{ext_}", dpi=200)
    import matplotlib.pyplot as plt
    plt.close(fig)
    for b in bloques:
        b.x, b.y = b.x - dx, b.y - dy
    return sum(1 for i in caminos if not lista[i].get("ext")) + sum(1 for c in lista if c.get("interno")), cruces


def nombre_pin(b, clave):
    for c, lado, et, *_ in b.pines():
        if c == clave:
            return et
    return clave


def generar_lista():
    """Lista de cables de los dos dibujos (sin dibujar). La usa tools/comprobar.py."""
    out = {}
    for clave, defs, pos in (("cansat", CANSAT, POS_CANSAT), ("tierra", TIERRA, POS_TIERRA)):
        bloques = construir(defs, pos, clave)
        lista, _ = cables(bloques, clave)
        out[clave] = (bloques, lista)
    return out


def filas_csv(datos):
    filas = []
    for clave, (bloques, lista) in datos.items():
        por_id = {b.id: b for b in bloques}
        for c in lista:
            filas.append([clave, c["id"], c["pa"], c["pb"], c["red"], c["tipo"], por_id[c["a"][0]].titulo, por_id[c["b"][0]].titulo])
    return [["dibujo", "cable", "de", "a", "red", "tipo", "rectangulo_de", "rectangulo_a"]] + filas


def texto_csv(datos):
    import io
    f = io.StringIO()
    w = csv.writer(f, delimiter=";", lineterminator="\n")
    w.writerows(filas_csv(datos))
    return f.getvalue()


def main():
    IMG.mkdir(parents=True, exist_ok=True)
    datos = generar_lista()
    CSV_CABLES.write_text(texto_csv(datos), encoding="utf-8")
    resumen = []
    # --- CanSat, dibujo general (A3 apaisado: 168 x 119 cuadros de 2,5 mm)
    bloques, lista = datos["cansat"]
    n, cr = dibujar_hoja("general", "CABLEADO DEL CANSAT: todo conectado", bloques, lista, "cansat", 191, 135, 420 / 191,
                         ZONAS_CANSAT, ZONA_AT, "cableado-cansat",
                         sub="Dibujo general. Las conexiones salen del esquema (hardware/redes_previstas.json) con tools/cableado.py. "
                             "Hay una hoja más grande por subsistema.", nota_extra=NOTA_W47)
    resumen.append(("cableado-cansat", n, cr))
    # --- hojas por subsistema
    por_id = {b.id: b for b in bloques}
    for hoja, h in HOJAS.items():
        sel = construir(CANSAT, h["pos"], "cansat")
        dentro = set(h["pos"])
        sub_lista = [c for c in lista if c["a"][0] in dentro and c["b"][0] in dentro]
        ext, otra = {}, set()
        for c in lista:
            for k, o in (("a", "b"), ("b", "a")):
                if c[k][0] in dentro and c[o][0] not in dentro:
                    if c[k][0] in h["visita"]:
                        otra.add(c[k])
                        continue
                    bo = por_id[c[o][0]]
                    dest = f"{bo.id} {nombre_pin(bo, c[o][1]).strip()}" if not bo.grupo else f"{bo.corto} {c[o][1].split('@')[0]}"
                    ext.setdefault(c[k], []).append((f"{c['id']} {dest}" if c["id"].startswith("W") else dest, c["id"]))
        ext = {k: (" · ".join(dict.fromkeys(t for t, _ in v)), v[0][1]) for k, v in ext.items()}
        lados = {}
        pid = {b.id: b for b in sel}
        for (bid, cl), (t, _) in ext.items():
            lado = next(l for c, l, *_ in pid[bid].pines() if c == cl)
            lados[lado] = max(lados.get(lado, 0), len(t) * 0.5 + 3)
        ml, mr = math.ceil(lados.get(-1, 0)) + 4, math.ceil(lados.get(1, 0)) + 4
        xs0 = min(b.x for b in sel) - 6
        xs1 = max(b.x + b.w for b in sel) + 6
        ys0 = min(b.y for b in sel) - 2
        ys1 = max(b.y + b.h for b in sel) + 2
        ancho = math.ceil(xs1 - xs0) + ml + mr
        alto = math.ceil(ys1 - ys0) + 9 + 10
        s = min(297 / ancho, 210 / alto, 2.8)  # A4 apaisado: 297 x 210 mm
        W, H = math.ceil(297 / s), math.ceil(210 / s)
        sobra_x = (W - ancho) // 2
        dx = -math.floor(xs0) + ml + sobra_x
        dy = -math.floor(ys0) + 9
        zonas = []  # en las hojas parciales, cada rectángulo dice encima dónde va
        zat = None
        if h.get("zona_at"):
            bl = [b for b in sel if b.id in h["zona_at"]]
            zat = (min(b.x for b in bl) - 5, min(b.y for b in bl) - 7, max(b.x + b.w for b in bl) + 4, max(b.y + b.h for b in bl) + 3)
        n, cr = dibujar_hoja(hoja, "CABLEADO DEL CANSAT · " + h["titulo"], sel, sub_lista, "cansat", W, H, s, zonas, zat,
                             f"cableado-cansat-{hoja}", ext_sub(hoja), etiquetas_ext=ext, desplaz=(dx, dy),
                             margenes=(ml + sobra_x, W - ancho - sobra_x + mr),
                             y_leyenda=min(H - 9.5, math.ceil(ys1 - ys0) + 9 + 12), rotular_sitio=True,
                             otra={n for n in otra if n not in ext and not any(n in (c["a"], c["b"]) for c in sub_lista)}, nota_extra=NOTA_W47 if hoja == "alta-tension" else "")
        resumen.append((f"cableado-cansat-{hoja}", n, cr))
    # --- estación de tierra (A4 apaisado)
    bloques, lista = datos["tierra"]
    n, cr = dibujar_hoja("tierra", "CABLEADO DE LA ESTACIÓN DE TIERRA", bloques, lista, "tierra", 110, 78, 297 / 110,
                         [("T", "PLACA DE TIERRA", (4, 6, 106, 50))], None, "cableado-tierra", y_leyenda=55,
                         sub="El ESP32 se alimenta por el USB del portátil. J1 va al cable coaxial de la Yagi. Sin antena, NO encender.")
    resumen.append(("cableado-tierra", n, cr))
    for nombre, n, cr in resumen:
        print(f"{nombre}: {n} cables, {cr} cruces")
    print("Lista de cables en", CSV_CABLES.relative_to(RAIZ).as_posix())


NOTA_W47 = ("No dibujados (un extremo no es una patilla del esquema): W47, la malla de cobre del generador U10 a GND en un solo "
            "punto, y W50 y W51, las dos varillas de acero a GND. Ver tabla de cables.\n"
            "W42 y W43 llevan en medio el conector J2: la hembra, del lado de la placa B; el macho, del lado del generador. Se enchufa lo último, con el mentor.")


def ext_sub(hoja):
    return ("Hoja parcial. Las flechas con texto dicen a dónde sigue el cable (está completo en el dibujo general "
            "cableado-cansat). Mismos colores y números que el dibujo general.")


if __name__ == "__main__":
    main()
