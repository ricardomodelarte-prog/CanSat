"""Genera los esquemas de KiCad del CanSat y de la estacion de tierra.

Uso:  python tools/esquemas.py
Crea hardware/cansat.kicad_sch (con sus hojas), hardware/tierra.kicad_sch y los
simbolos propios. Si cambiais algo a mano en KiCad, no volvais a ejecutar esto:
borraria el cambio. Los numeros de GPIO salen de config.h.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from kicad_gen import Hoja, Proyecto, escribir_sexpr, modulo, renombrar, simbolo_kicad  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
HW = RAIZ / "hardware"
CONFIG = (RAIZ / "firmware/libraries/CansatComun/src/config.h").read_text(encoding="utf-8")
PIN = {n: int(v) for n, v in re.findall(r"constexpr int (PIN_\w+) = (\d+);", CONFIG)}

# ----------------------------------------------------------------------------
# Simbolos propios: los modulos comerciales, dibujados como cajas con sus pines
# ----------------------------------------------------------------------------
P, PI, PO, I, O, B, T = "passive", "power_in", "power_out", "input", "output", "bidirectional", "tri_state"

# Orden fisico del DevKit de 30 pines, con la antena arriba y el USB abajo.
ESP_IZQ = [("EN", I), (36, I), (39, I), (34, I), (35, I), (32, B), (33, B), (25, B), (26, B), (27, B), (14, B), (12, B), (13, B), ("GND", PI), ("VIN", PI)]
ESP_DER = [(23, B), (22, B), (1, B), (3, B), (21, B), (19, B), (18, B), (5, B), (17, B), (16, B), (4, B), (2, B), (15, B), ("GND", PI), ("3V3", PO)]


def pin_esp(i, p):
    n, tipo = p
    return (str(i), f"GPIO{n}" if isinstance(n, int) else n, tipo)


ESP_PINES = [pin_esp(i + 1, p) for i, p in enumerate(ESP_IZQ)], [pin_esp(i + 16, p) for i, p in enumerate(ESP_DER)]
GPIO_A_PATILLA = {n[4:]: num for lado in ESP_PINES for num, n, _ in lado if n.startswith("GPIO")}


def esp(usos):
    """usos = {PIN_xxx: red}. Devuelve {patilla del DevKit: red}; lo que sobra, sin conectar."""
    redes = {num: "NC" for lado in ESP_PINES for num, _, _ in lado}
    redes.update({"14": "GND", "29": "GND", "15": "+5V", "30": "+3V3"})
    for nombre, red in usos.items():
        patilla = GPIO_A_PATILLA[str(PIN[nombre])]
        assert redes[patilla] == "NC", f"GPIO{PIN[nombre]} usado dos veces"
        redes[patilla] = red
    return redes


PROPIOS = [
    modulo("ESP32_DevKit_30", *ESP_PINES, ancho=26),
    modulo("Ra-02_Adaptador", [("1", "3V3", PI), ("2", "GND", PI), ("3", "SCK", I), ("4", "MISO", T), ("5", "MOSI", I), ("6", "NSS", I), ("7", "RST", I), ("8", "DIO0", O)], [("9", "ANT", P)]),
    modulo("BME280_Modulo", [("1", "VCC", PI), ("2", "GND", PI), ("3", "SCL", I), ("4", "SDA", B)], [("5", "CSB", I), ("6", "SDO", I)]),
    modulo("ADS1115_Modulo", [("1", "VDD", PI), ("2", "GND", PI), ("3", "SCL", I), ("4", "SDA", B), ("5", "ADDR", I), ("6", "ALRT", "open_collector")], [("7", "A0", I), ("8", "A1", I), ("9", "A2", I), ("10", "A3", I)]),
    modulo("MicroSD_3V3", [("1", "3V3", PI), ("2", "GND", PI), ("3", "SCK", I), ("4", "MISO", T), ("5", "MOSI", I), ("6", "CS", I)], []),
    modulo("GPS_BN-220", [("1", "VCC", PI), ("2", "GND", PI), ("3", "TX", O), ("4", "RX", I)], []),
    modulo("Proteccion_1S", [("1", "B+", P), None, None, ("2", "B-", P)], [("3", "P+", P), None, None, ("4", "P-", P)], ancho=14),
    modulo("Elevador_5V_U3V16F5", [("1", "VIN", PI), None, ("2", "GND", PI)], [("3", "VOUT", PO)], ancho=14),
    modulo("Elevador_12V_MT3608", [("1", "VIN+", PI), None, ("2", "VIN-", PI)], [("3", "VOUT+", PO), None, ("4", "VOUT-", P)], ancho=14),
    modulo("Ionizador_12V", [("1", "+12V", PI), None, ("2", "GND", PI)], [("3", "-HV", P)], ancho=16),
    modulo("Propulsor_EHD", [("1", "HILO", P)], [("2", "ANILLO", P)], ancho=16, ref="X"),
    modulo("Tapon_de_armado", [("1", "BAT", P)], [("2", "GEN", P)], ancho=12, ref="J"),
    modulo("Conector_SMA", [("1", "CENTRO", P), ("2", "MASA", P)], [], ancho=12, ref="J"),
    renombrar(simbolo_kicad("Transistor_BJT", "Q_NPN_CBE"), "Q_NPN_CBE", "BC547_CBE"),
]
NPN = "cansat:BC547_CBE"  # patillas 1 = C, 2 = B, 3 = E
R, C, CP, D, SCH, LED, TVS, ZEN = "Device:R", "Device:C", "Device:C_Polarized", "Device:D", "Device:D_Schottky", "Device:LED", "Device:D_TVS", "Device:D_Zener"
ROJO, GRIS = "190 30 30", "90 90 90"


def par(h, ref, lib, valor, x, y, arriba, abajo, rot=0, largo=2, **k):
    """Pieza vertical de dos patillas: 'arriba' y 'abajo' son las redes de cada extremo."""
    pines = {"1": arriba, "2": abajo} if rot == 0 else ({"1": abajo, "2": arriba} if rot == 90 else {"1": arriba, "2": abajo})
    h.c(ref, lib, valor, x, y, rot, redes=pines, largo=largo, **k)


def sup(h, ref):
    """Extremo superior de una pieza vertical."""
    return min((h.pin[f"{ref}.1"][:2], h.pin[f"{ref}.2"][:2]), key=lambda p: p[1])


def inf(h, ref):
    return max((h.pin[f"{ref}.1"][:2], h.pin[f"{ref}.2"][:2]), key=lambda p: p[1])


# ----------------------------------------------------------------------------
def hoja_alimentacion(pr):
    h = Hoja(pr, "cansat_alimentacion", "1. Alimentacion y armado")
    h.t("BATERIA, PROTECCION Y 5 V", 12, 22, 2.5, True)
    y = 44
    h.c("BT1", "Device:Battery_Cell", "18650 3 Ah", 28, y + 4, redes={"1": "BAT+*", "2": "BAT-*"}, pos_ref=(-7, -1), pos_val=(-7, 2))
    h.c("U1", "cansat:Proteccion_1S", "Proteccion 1S 3 A", 44, y + 3, redes={"1": "BAT+*", "2": "BAT-*", "3": "BAT_PROT*", "4": "GND"}, largo=2)
    h.w("BT1.1", "U1.1")
    h.w("BT1.2", "U1.2")
    h.c("F1", "Device:Polyfuse", "Rearmable 1,85 A", 64, y, 90, redes={"1": "BAT_PROT*", "2": "BAT_FUS*"})
    h.w("U1.3", "F1.1")
    h.c("S1", "Switch:SW_SPST", "General", 78, y, redes={"1": "BAT_FUS*", "2": "VBAT*"}, pos_ref=(0, -4), pos_val=(0, 3))
    h.w("F1.2", "S1.1")
    nodo = (90, y)
    h.w("S1.2", nodo)
    h.e("VBAT", (90, y - 6), 0, -1)
    h.w(nodo, (90, y - 6))
    par(h, "C1", CP, "100 uF 16 V", 90, y + 7, "VBAT*", "GND")
    par(h, "C2", C, "100 nF", 106, y + 7, "VBAT*", "GND")
    h.w(nodo, sup(h, "C1"))
    h.w(nodo, (106, y), sup(h, "C2"))
    h.c("U2", "cansat:Elevador_5V_U3V16F5", "U3V16F5", 130, y + 2, redes={"1": "VBAT*", "2": "GND", "3": "5V_ELEV*"}, largo=2)
    h.w((106, y), "U2.1")
    h.flag((114, y))
    h.c("D1", SCH, "1N5817", 150, y, 180, redes={"2": "5V_ELEV*", "1": "+5V*"})
    h.w("U2.3", "D1.2")
    h.w("D1.1", (162, y))
    par(h, "C3", CP, "100 uF 16 V", 162, y + 7, "+5V*", "GND")
    par(h, "C4", C, "100 nF", 178, y + 7, "+5V*", "GND")
    h.w((162, y), sup(h, "C3"))
    h.w((162, y), (178, y), sup(h, "C4"))
    h.w((178, y), (190, y))
    h.e("+5V", (190, y))
    h.flag((184, y))
    h.t("D1 impide que el USB alimente el elevador al reves.", 140, y - 12, 1.3, color=GRIS)

    h.zona(10, 68, 192, 119)
    h.t("ARMADO DEL PROPULSOR. Sin el tapon J1, toda esta rama queda sin corriente.", 12, 70, 2.0, True, ROJO)
    y = 86
    h.c("J1", "cansat:Tapon_de_armado", "Tapon de armado", 32, y + 1, redes={"1": "VBAT", "2": "BAT_HV*"}, largo=2)
    nodo = (52, y)
    h.w("J1.2", nodo)
    h.e("BAT_HV", (52, y - 4), 0, -1)
    h.w(nodo, (52, y - 4))
    par(h, "R3", R, "1 k", 52, y + 8, "BAT_HV*", "LED_ARM*")
    par(h, "D2", LED, "Rojo ARMADO", 52, y + 18, "LED_ARM*", "GND", 90)
    h.w(nodo, sup(h, "R3"))
    h.w(inf(h, "R3"), sup(h, "D2"))
    h.c("F2", "Device:Polyfuse", "Rearmable 0,5 A", 70, y, 90, redes={"1": "BAT_HV*", "2": "BAT_HV_F*"})
    h.w(nodo, "F2.1")
    h.c("FB1", "Device:FerriteBead", "Ferrita", 84, y, 90, redes={"1": "BAT_HV_F*", "2": "BAT_HV_L*"})
    h.w("F2.2", "FB1.1")
    h.w("FB1.2", (94, y))
    par(h, "C15", CP, "100 uF 16 V", 94, y + 8, "BAT_HV_L*", "GND")
    h.w((94, y), sup(h, "C15"))
    h.c("U3", "cansat:Elevador_12V_MT3608", "MT3608 a 12,0 V", 120, y + 2, redes={"1": "BAT_HV_L*", "2": "GND", "3": "+12V_HV*", "4": "GND"}, largo=2)
    h.w((94, y), "U3.1")
    h.flag((104, y))
    h.w("U3.3", (138, y))
    par(h, "C16", CP, "100 uF 25 V", 138, y + 8, "+12V_HV*", "GND")
    par(h, "C17", C, "100 nF 50 V", 154, y + 8, "+12V_HV*", "GND")
    par(h, "D4", ZEN, "P6KE15A", 170, y + 8, "+12V_HV*", "GND", 270)
    h.w((138, y), sup(h, "C16"))
    h.w((138, y), (154, y), sup(h, "C17"))
    h.w((154, y), (170, y), sup(h, "D4"))
    h.w((170, y), (178, y))
    h.e("+12V_HV", (178, y), 1, 0)
    h.t("D2 luce siempre que el tapon esta puesto, aunque el programa falle.", 58, y + 24, 1.3, color=GRIS)
    h.t("Ajustar U3 a 12,0 V con el generador desconectado y fijar el tornillo con barniz.", 100, y + 30, 1.3, color=GRIS)

    h.t("VIGILANCIA", 32, 122, 2.0, True)
    for x, r1, r2, c, entrada, sal, v in ((22, "R1", "R2", "C5", "VBAT", "BAT_MED", "Bateria / 2"), (80, "R5", "R6", "C6", "BAT_HV", "TAPON_MED", "Tapon puesto / 2")):
        par(h, r1, R, "100 k", x, 133, entrada, sal + "*")
        par(h, r2, R, "100 k", x, 145, sal + "*", "GND")
        par(h, c, C, "100 nF", x + 14, 145, sal + "*", "GND")
        h.w(inf(h, r1), (x, 139), sup(h, r2))
        h.w((x, 139), (x + 14, 139), sup(h, c))
        h.w((x + 14, 139), (x + 22, 139))
        h.e(sal, (x + 22, 139), 1, 0)
        h.t(v, x + 12, 132, 1.3, color=GRIS)
    h.e("GND", (124, 145))
    h.w((124, 145), (124, 141))
    h.flag((124, 141))
    return h


def hoja_control(pr):
    h = Hoja(pr, "cansat_control", "2. Control, sensores y radio", "A3")
    h.t("PLACA ESP32 DevKit de 30 pines (antena arriba, USB abajo)", 118, 22, 2.5, True)
    h.c("U4", "cansat:ESP32_DevKit_30", "ESP32 DevKit 30 pines", 160, 70, redes=esp({
        "PIN_I2C_SDA": "SDA", "PIN_I2C_SCL": "SCL", "PIN_LORA_SCK": "LORA_SCK", "PIN_LORA_MISO": "LORA_MISO", "PIN_LORA_MOSI": "LORA_MOSI",
        "PIN_LORA_NSS": "LORA_NSS", "PIN_LORA_RST": "LORA_RST", "PIN_LORA_DIO0": "LORA_DIO0", "PIN_SD_SCK": "SD_SCK", "PIN_SD_MISO": "SD_MISO",
        "PIN_SD_MOSI": "SD_MOSI", "PIN_SD_CS": "SD_CS", "PIN_GPS_RX": "GPS_TX", "PIN_GPS_TX": "GPS_RX", "PIN_HV_ARMAR": "HV_ARMAR",
        "PIN_HV_DISPARO": "HV_DISPARO", "PIN_BATERIA": "BAT_MED", "PIN_TAPON": "TAPON_MED", "PIN_RADIO_ACTIVA": "RADIO_ACTIVA",
        "PIN_ZUMBADOR": "ZUMBADOR", "PIN_LED": "LED_ESTADO"}), largo=8)
    h.t("GPIO34, 35, 36 y 39 solo sirven de entrada.\nGPIO12 se deja libre: si recibe tension al arrancar, la placa no arranca.", 128, 108, 1.4, color=GRIS)

    h.t("RADIO LoRa 433 MHz", 222, 22, 2.0, True)
    h.c("U5", "cansat:Ra-02_Adaptador", "Ra-02 (SX1278)", 256, 42, redes={"1": "+3V3", "2": "GND", "3": "LORA_SCK", "4": "LORA_MISO", "5": "LORA_MOSI", "6": "LORA_NSS", "7": "LORA_RST", "8": "LORA_DIO0", "9": "ANT*"}, largo=6)
    h.c("AE1", "Device:Antenna", "Hilo 165 mm", 280, 28, redes={"1": "ANT*"}, pos_ref=(8, -2), pos_val=(8, 0))
    h.w("U5.9", "AE1.1")
    par(h, "C7", CP, "47 uF 16 V", 282, 46, "+3V3", "GND")
    par(h, "C8", C, "100 nF", 298, 46, "+3V3", "GND")
    h.t("No encender nunca la radio sin antena.", 240, 56, 1.4, color=ROJO)

    h.t("TARJETA microSD", 222, 64, 2.0, True)
    h.c("U8", "cansat:MicroSD_3V3", "Lector microSD 3,3 V", 256, 82, redes={"1": "+3V3", "2": "GND", "3": "SD_SCK", "4": "SD_MISO", "5": "SD_MOSI", "6": "SD_CS"}, largo=6)
    par(h, "C9", CP, "47 uF 16 V", 282, 80, "+3V3", "GND")
    par(h, "C10", C, "100 nF", 298, 80, "+3V3", "GND")
    par(h, "R9", R, "10 k", 311, 80, "+3V3", "SD_MISO")

    h.t("SENSOR DE PRESION, TEMPERATURA Y HUMEDAD", 12, 22, 2.0, True)
    h.c("U6", "cansat:BME280_Modulo", "GY-BME280 3,3 V", 44, 40, redes={"1": "+3V3", "2": "GND", "3": "SCL", "4": "SDA", "5": "+3V3", "6": "GND"}, largo=6)
    par(h, "C11", C, "100 nF", 76, 40, "+3V3", "GND")
    par(h, "R7", R, "4,7 k", 92, 40, "+3V3", "SDA")
    par(h, "R8", R, "4,7 k", 106, 40, "+3V3", "SCL")
    h.t("SDO a masa: direccion 0x76", 34, 52, 1.3, color=GRIS)

    h.t("GPS", 12, 64, 2.0, True)
    h.c("U9", "cansat:GPS_BN-220", "BN-220", 44, 80, redes={"1": "+5V", "2": "GND", "3": "GPS_TX", "4": "GPS_RX"}, largo=6)
    par(h, "C13", CP, "47 uF 16 V", 76, 80, "+5V", "GND")
    par(h, "C14", C, "100 nF", 92, 80, "+5V", "GND")

    h.t("INTERRUPTOR DE LA RADIO (requisito R11)", 12, 108, 2.0, True)
    par(h, "R4", R, "10 k", 30, 122, "+3V3", "RADIO_ACTIVA*")
    h.c("S2", "Switch:SW_SPST", "Radio ON/OFF", 44, 130, redes={"1": "RADIO_ACTIVA*", "2": "GND"}, pos_ref=(0, -4), pos_val=(0, 3), largo=2)
    h.w(inf(h, "R4"), (30, 130), "S2.1")
    h.w((30, 130), (26, 130))
    h.e("RADIO_ACTIVA", (26, 130), -1, 0)
    h.t("Cerrado = puede emitir. Si se suelta un cable, no emite.", 14, 138, 1.3, color=GRIS)

    h.t("ZUMBADOR Y LED DE ESTADO", 222, 100, 2.0, True)
    h.c("BZ1", "Device:Buzzer", "Activo 5 V", 262, 112, redes={"1": "+5V*", "2": "BZ_C*"}, pos_ref=(8, -1), pos_val=(8, 1))
    h.w("BZ1.1", (254, 110), (254, 108))
    h.e("+5V", (254, 108))
    h.c("Q5", NPN, "BC547B", 252, 122, redes={"1": "BZ_C*", "2": "BZ_B*", "3": "GND"}, largo=2, pos_ref=(7, -1), pos_val=(7, 1))
    h.w("BZ1.2", (254, 114), "Q5.1")
    h.c("R29", R, "4,7 k", 238, 122, 90, redes={"1": "ZUMBADOR", "2": "BZ_B*"}, largo=2)
    h.w("R29.2", "Q5.2")
    h.c("R28", R, "330", 290, 112, 90, redes={"1": "LED_ESTADO", "2": "LED_A*"}, largo=2)
    h.c("D10", LED, "Verde estado", 304, 112, 180, redes={"2": "LED_A*", "1": "GND"}, largo=2)
    h.w("R28.2", "D10.2")
    return h


def hoja_mando(pr):
    h = Hoja(pr, "cansat_mando", "3. Mando del generador")
    h.t("DOBLE CORTE EN EL POSITIVO DE 12 V", 12, 22, 2.5, True)
    h.t("Hacen falta las dos ordenes a la vez. R12 y R15 mantienen apagados los\ntransistores mientras la placa arranca, se reinicia o no esta.\nLa masa del generador es siempre la del CanSat: un contacto con masa no lo enciende.", 12, 27, 1.5, color=GRIS)
    x = 50
    h.e("+12V_HV", (x - 2, 44), 0, -1)
    piezas = [(58, "Q1", "R10", "R18", "Q3", "R11", "R12", "HV_ARMAR", "+12V_HV", "HV_MEDIO"),
              (86, "Q2", "R13", "R19", "Q4", "R14", "R15", "HV_DISPARO", "HV_MEDIO", "HV_IN")]
    for y, q, rgs, rg, qn, rb, rpd, orden, entra, sale in piezas:
        g, col, base = f"{q}_G", f"{qn}_C", f"{qn}_B"
        h.c(q, "Transistor_FET:IRF9540N", "IRF9540N", x, y, 180, redes={"1": g + "*", "2": sale + "*", "3": entra + "*"}, pos_ref=(-12, -1), pos_val=(-12, 1))
        h.c(rgs, R, "10 k", x + 14, y - 5, redes={"1": entra + "*", "2": g + "*"})
        s = h.pin[f"{q}.3"]
        h.w((x - 2, y - 14) if q == "Q1" else (x - 2, y - 8), s[:2])
        h.w((x - 2, y - 8), sup(h, rgs))
        h.w(f"{q}.1", (x + 14, y), inf(h, rgs))
        h.c(rg, R, "1 k", x + 24, y, 90, redes={"1": g + "*", "2": col + "*"})
        h.w((x + 14, y), f"{rg}.1")
        h.c(qn, NPN, "BC547B", x + 36, y + 8, 0, "y", redes={"1": col + "*", "2": base + "*", "3": "GND"}, largo=2, pos_ref=(-6, -1), pos_val=(-6, 1))
        h.w(f"{rg}.2", f"{qn}.1")
        h.c(rb, R, "4,7 k", x + 50, y + 8, 270, redes={"2": base + "*", "1": orden + "*"})
        h.w(f"{qn}.2", f"{rb}.2")
        h.w(f"{rb}.1", (x + 62, y + 8), (x + 72, y + 8))
        par(h, rpd, R, "47 k", x + 62, y + 14, orden + "*", "GND")
        h.w((x + 62, y + 8), sup(h, rpd))
        h.e(orden, (x + 72, y + 8), 1, 0)
        h.t("1a orden: armar" if q == "Q1" else "2a orden: disparo, en ciclos de 2 s", x + 58, y + 2, 1.4, color=GRIS)
    h.w("Q1.2", "Q2.3")
    y = 113
    h.w("Q2.2", (x - 2, y))
    h.w((18, y), (134, y))
    par(h, "R22", R, "10 k", 18, y + 9, "HV_IN*", "GND")
    par(h, "C18", C, "100 nF 50 V", 34, y + 9, "HV_IN*", "GND")
    par(h, "R21", R, "4,7 k", 64, y + 9, "HV_IN*", "LED_HV*")
    par(h, "D3", LED, "Ambar GENERADOR", 64, y + 20, "LED_HV*", "GND", 90)
    par(h, "R16", R, "100 k", 92, y + 9, "HV_IN*", "HV_IN_MED*")
    par(h, "R17", R, "22 k", 92, y + 22, "HV_IN_MED*", "GND")
    par(h, "C24", C, "100 nF", 106, y + 22, "HV_IN_MED*", "GND")
    for r in ("R22", "C18", "R21", "R16"):
        h.w((h.pin[f"{r}.1"][0], y), sup(h, r))
    h.w(inf(h, "R21"), sup(h, "D3"))
    h.w(inf(h, "R16"), (92, y + 15), sup(h, "R17"))
    h.w((92, y + 15), (106, y + 15), sup(h, "C24"))
    h.w((106, y + 15), (116, y + 15))
    h.e("HV_IN_MED", (116, y + 15), 1, 0)
    h.c("FB2", "Device:FerriteBead", "Ferrita", 137, y, 90, redes={"1": "HV_IN*", "2": "HV_IN_F*"})
    h.w("FB2.2", (148, y))
    h.flag((144, y))
    h.e("HV_IN_F", (148, y), 1, 0)
    h.t("D3 luce cuando el generador recibe tension.", 50, y + 31, 1.3, color=GRIS)
    h.t("HV_IN_MED permite detectar un transistor averiado.", 50, y + 34, 1.3, color=GRIS)
    return h


def hoja_at(pr):
    h = Hoja(pr, "cansat_alta_tension", "4. Alta tension y medida", "A3")
    h.zona(10, 18, 150, 104, ROJO, "dash", 0.5)
    h.t("ZONA DE ALTA TENSION: hasta -8 kV", 13, 20, 3.0, True, ROJO)
    h.t("20 mm de aire o 3 mm de PLA macizo hasta cualquier otra pieza. Cable con doble aislamiento.\nAntes de tocar: quitar J1, esperar 30 s y descargar el hilo con la varilla unida a masa.", 13, 27, 1.5, color=ROJO)
    y = 46
    h.c("U10", "cansat:Ionizador_12V", "Ionizador 12 V / -6 a -8 kV", 36, y + 2, redes={"1": "HV_IN_F", "2": "GND", "3": "HV_OUT*"}, largo=3)
    ant, red = "U10.3", "HV_OUT"
    for i, r in enumerate(("R33", "R34", "R35")):
        sig = "HILO" if i == 2 else f"HV_S{i + 1}"
        h.c(r, R, "330 k VR37", 60 + 16 * i, y, 90, redes={"1": red + "*", "2": sig + "*"})
        h.w(ant, f"{r}.1")
        ant, red = f"{r}.2", sig
    h.c("X1", "cansat:Propulsor_EHD", "Hilo 0,05 mm / anillo 45 mm", 126, y + 1, redes={"1": "HILO*", "2": "ANILLO*"})
    h.w(ant, "X1.1")
    par(h, "R30", R, "1 G 10 kV", 106, y + 10, "HILO*", "HV_DIV1*")
    par(h, "R31", R, "1 G 10 kV", 106, y + 24, "HV_DIV1*", "VDIV*")
    h.w((106, y), sup(h, "R30"))
    h.w(inf(h, "R30"), sup(h, "R31"))
    h.t("R33-R35 limitan la corriente de una chispa a unos 8 mA.", 48, y - 8, 1.4, color=GRIS)
    h.t("R30 y R31 miden la tension y descargan\nel hilo al apagar.", 64, y + 14, 1.4, color=GRIS)
    h.t("El apantallado de cobre de U10 se une a GND\nen un solo punto, aislado del cable de -HV.", 16, y + 24, 1.4, color=GRIS)

    h.t("MEDIDA DE LA CORRIENTE", 160, 20, 2.0, True)
    h.w("X1.2", (200, y))
    par(h, "D7", TVS, "P6KE18CA", 162, y + 8, "ANILLO*", "GND", 270)
    h.w((162, y), sup(h, "D7"))
    yb = y + 18
    par(h, "R20", R, "1 k 0,1 %", 178, y + 9, "ANILLO*", "VBIAS*")
    par(h, "D5", D, "1N4148", 194, y + 9, "ANILLO*", "VBIAS*", 90)
    par(h, "D6", D, "1N4148", 208, y + 9, "ANILLO*", "VBIAS*", 270)
    for r in ("R20", "D5", "D6"):
        cx = h.pin[f"{r}.1"][0]
        h.w((200, y), (cx, y)) if cx > 200 else None
        h.w((cx, y), sup(h, r))
        h.w(inf(h, r), (cx, yb))
    h.w((178, yb), (232, yb))
    h.c("R25", R, "1 k", 220, y, 90, redes={"1": "ANILLO*", "2": "AIN0*"})
    h.w((208, y), "R25.1")
    par(h, "C21", C, "1 uF", 232, y + 9, "AIN0*", "VBIAS*")
    h.w("R25.2", (232, y), sup(h, "C21"))
    h.w(inf(h, "C21"), (232, yb))
    h.w((232, y), (242, y))
    h.e("AIN0", (242, y), 1, 0)
    h.w((232, yb), (242, yb))
    h.e("VBIAS", (242, yb), 1, 0)
    h.t("I = (VBIAS - AIN0) / 1 kohm. 50 uA dan 50 mV.", 250, y + 6, 1.4, color=GRIS)

    h.t("MEDIDA DE LA TENSION", 160, 72, 2.0, True)
    y = 92
    h.w(inf(h, "R31"), (106, y), (228, y))
    yb = y + 20
    par(h, "R32", R, "100 k 0,1 %", 162, y + 10, "VDIV*", "VBIAS*")
    h.w((162, y), sup(h, "R32"))
    h.w(inf(h, "R32"), (162, yb), (256, yb))
    par(h, "D8", D, "1N4148", 182, y - 6, "+3V3", "VDIV*", 270, largo=1)
    h.w(inf(h, "D8"), (182, y))
    par(h, "D9", D, "1N4148", 182, y + 8, "VDIV*", "GND", 270)
    h.w((182, y), sup(h, "D9"))
    par(h, "C22", C, "10 nF", 200, y + 10, "VDIV*", "VBIAS*")
    h.w((200, y), sup(h, "C22"))
    h.w(inf(h, "C22"), (200, yb))
    h.c("R26", R, "1 k", 231, y, 90, redes={"1": "VDIV*", "2": "AIN1*"})
    par(h, "C23", C, "100 nF", 244, y + 10, "AIN1*", "VBIAS*")
    h.w("R26.2", (244, y), sup(h, "C23"))
    h.w(inf(h, "C23"), (244, yb))
    h.w((244, y), (256, y))
    h.e("AIN1", (256, y), 1, 0)
    h.e("VBIAS", (256, yb), 1, 0)
    h.t("V = (AIN1 - VBIAS) x 20.001. -8 kV dan -0,4 V.", 264, y + 8, 1.4, color=GRIS)

    h.t("REFERENCIA DE 1,65 V", 20, 112, 2.0, True)
    h.t("El generador es negativo y el ADS1115 no admite\ntensiones por debajo de 0 V: se mide respecto a 1,65 V.", 20, 117, 1.4, color=GRIS)
    par(h, "R23", R, "1 k 0,1 %", 34, 134, "+3V3", "VBIAS*")
    par(h, "R24", R, "1 k 0,1 %", 34, 148, "VBIAS*", "GND")
    par(h, "C19", CP, "10 uF 16 V", 50, 148, "VBIAS*", "GND")
    par(h, "C20", C, "100 nF", 68, 148, "VBIAS*", "GND")
    h.w(inf(h, "R23"), (34, 141), sup(h, "R24"))
    h.w((34, 141), (50, 141), sup(h, "C19"))
    h.w((50, 141), (68, 141), sup(h, "C20"))
    h.w((68, 141), (80, 141))
    h.e("VBIAS", (80, 141), 1, 0)

    h.t("CONVERSOR", 160, 124, 2.0, True)
    h.c("U7", "cansat:ADS1115_Modulo", "ADS1115 (0x48)", 190, 140, redes={"1": "+3V3", "2": "GND", "3": "SCL", "4": "SDA", "5": "GND", "6": "NC", "7": "AIN0", "8": "AIN1", "9": "HV_IN_MED", "10": "VBIAS"}, largo=6)
    par(h, "C12", C, "100 nF", 240, 140, "+3V3", "GND")
    return h


def cansat():
    pr = Proyecto("cansat", "CanSat con propulsor ionico", PROPIOS)
    r = Hoja(pr, "cansat", "CanSat con propulsor ionico: indice")
    r.t("CANSAT CON PROPULSOR IONICO (EHD)", 14, 16, 3.5, True)
    hojas = [hoja_alimentacion(pr), hoja_control(pr), hoja_mando(pr), hoja_at(pr)]
    notas = ["Bateria, interruptor general, 5 V,\ntapon de armado y 12 V",
             "ESP32, presion, GPS, microSD,\nradio, zumbador e interruptor de radio",
             "Dos transistores en serie en el positivo,\ncada uno con su propia orden",
             "Generador cerrado, propulsor y medida\nde corriente y tension"]
    for i, (s, n) in enumerate(zip(hojas, notas)):
        x, y = 16 + 84 * (i % 2), 36 + 40 * (i // 2)
        r.subhoja(s, x, y, 72, 24, i + 2)
        r.t(n, x + 3, y + 5, 1.6)
    r.t("Las hojas se conectan por el nombre de las etiquetas: dos etiquetas iguales son el mismo cable.", 16, 112, 1.6)
    r.t("Referencias: R resistencia, C condensador, D diodo, Q transistor, U modulo, F fusible,\nFB ferrita, J conector, S interruptor, BT bateria, BZ zumbador, AE antena, X propulsor.", 16, 118, 1.6)
    return pr


def tierra():
    pr = Proyecto("tierra", "Estacion de tierra del CanSat", PROPIOS)
    h = Hoja(pr, "tierra", "Estacion de tierra")
    h.t("RECEPTOR: se alimenta del USB del portatil", 14, 16, 3.0, True)
    h.c("U1", "cansat:ESP32_DevKit_30", "ESP32 DevKit 30 pines", 60, 60, redes={**esp({
        "PIN_LORA_SCK": "LORA_SCK", "PIN_LORA_MISO": "LORA_MISO", "PIN_LORA_MOSI": "LORA_MOSI", "PIN_LORA_NSS": "LORA_NSS",
        "PIN_LORA_RST": "LORA_RST", "PIN_LORA_DIO0": "LORA_DIO0"}), "15": "NC"}, largo=8)
    h.c("U2", "cansat:Ra-02_Adaptador", "Ra-02 (SX1278)", 142, 50, redes={"1": "+3V3", "2": "GND", "3": "LORA_SCK", "4": "LORA_MISO", "5": "LORA_MOSI", "6": "LORA_NSS", "7": "LORA_RST", "8": "LORA_DIO0", "9": "ANT"}, largo=6)
    h.c("J1", "cansat:Conector_SMA", "SMA hembra", 146, 78, redes={"1": "ANT", "2": "GND"}, largo=6)
    par(h, "C1", CP, "47 uF 16 V", 176, 80, "+3V3", "GND")
    par(h, "C2", C, "100 nF", 192, 80, "+3V3", "GND")
    h.e("GND", (190, 108))
    h.w((190, 108), (190, 104))
    h.flag((190, 104))
    h.t("Antena: Yagi de 3 elementos para 433 MHz, 50 ohmios, con cable coaxial RG-316 o RG-174 y conector SMA macho.\nNo encender nunca la radio sin antena.\nUsa los mismos pines que el CanSat, asi que sirve como placa de repuesto.", 14, 112, 1.6)
    return pr


def main():
    HW.mkdir(exist_ok=True)
    proyectos = [cansat(), tierra()]
    simbolos = {**proyectos[0].propios, **proyectos[1].propios}
    lib = "(kicad_symbol_lib\n\t(version 20251024)\n\t(generator \"cansat_gen\")\n\t(generator_version \"10.0\")\n"
    lib += "".join("\t" + escribir_sexpr(s, 1) + "\n" for s in simbolos.values()) + ")\n"
    (HW / "cansat.kicad_sym").write_text(lib, encoding="utf-8", newline="\n")
    (HW / "sym-lib-table").write_text('(sym_lib_table\n  (version 7)\n  (lib (name "cansat")(type "KiCad")(uri "${KIPRJMOD}/cansat.kicad_sym")(options "")(descr "Modulos del CanSat"))\n)\n', encoding="utf-8", newline="\n")
    esperado = {}
    for pr in proyectos:
        for i, h in enumerate(pr.hojas):
            h.guardar(HW, i + 1)
        pro = HW / f"{pr.nombre}.kicad_pro"
        pro.write_text(json.dumps({"meta": {"filename": pro.name, "version": 3}, "sheets": [[h.uuid if h.es_raiz else h.sub, h.titulo] for h in pr.hojas]}, indent=2) + "\n", encoding="utf-8", newline="\n")
        esperado[pr.nombre] = {"redes": pr.redes, "valores": pr.valores}
    (HW / "redes_previstas.json").write_text(json.dumps(esperado, indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print("Esquemas generados:", ", ".join(f"{k}: {len(v['valores'])} componentes" for k, v in esperado.items()))


if __name__ == "__main__":
    main()
