"""Reglas de las dos PCB: fabricante, corrientes, anchos de pista y separaciones. Lo usan todos los programas de esta carpeta.

    python reglas.py     escribe ../anchos-de-pista.csv con la cuenta de cada red
"""
import csv
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PCB = AQUI.parent
VERSION, FECHA = "v1.2", "2026-12-24"
GROSOR = 1.0             # grosor de las dos placas, mm. Se elige a mano en el pedido: por eso va escrito en la serigrafía
COBRE = 35e-3            # grosor del cobre terminado, mm (1 oz)
SUBE = 10.0              # calentamiento que aceptamos en la pista, grados
# Lo mínimo que hacemos nosotros. Cumple a la vez JLCPCB (0,10/0,10), Aisler HASL (0,20/0,15) y Eurocircuits (0,15/0,15)
PISTA_MIN, SEPARA_MIN, BORDE_MIN, CORONA_MIN, TALADRO_MIN = .25, .20, .30, .25, .30
VIA, VIA_TALADRO = .70, .35
SEPARA_MASA = .25        # del plano de masa a lo demás
LETRA, TRAZO = 1.0, .15  # serigrafía: JLCPCB pide 1,0 mm de alto y 0,15 mm de trazo
# Redes que vienen de la zona de alta tensión. IPC-2221: 0,25 mm valen hasta 30 V y 0,60 mm, hasta 100 V, con el cobre sin barnizar.
#   ANILLO: D7 no la deja pasar de unos 25 V, pero es la que recibiría una chispa (8 mA como mucho por las tres resistencias): 0,60 mm.
#   VDIV:   por los 2 Gohm solo pasan 4 uA y D8 y D9 la sujetan entre -0,4 y 3,7 V: 0,25 mm.
SEPARA_RED = {"ANILLO": .60, "VDIV": .25}

# red: (corriente de diseño en A, de dónde sale, ancho elegido en mm)
_BAT = (1.85, "F1 sostiene 1,85 A", 1.20)
_HV = (.50, "F2 sostiene 0,5 A", .60)
_12 = (.13, "consumo.md: 3,7 V x 0,5 A x 0,85 / 12 V", .50)
REDES = {
    "BAT_PROT": _BAT, "BAT_FUS": _BAT, "VBAT": _BAT,
    "BAT_HV": _HV, "BAT_HV_F": _HV, "BAT_HV_L": _HV,
    "5V_ELEV": (.50, "supuesto: 4 veces los 0,113 A medios, por los picos del ESP32 y la microSD", .60), "+5V": (.50, "igual que 5V_ELEV", .60),
    "+3V3": (.30, "supuesto: 0,113 A de media y picos de la microSD y la radio", .40),
    "+12V_HV": _12, "HV_MEDIO": _12, "HV_IN": _12, "HV_IN_F": _12,
    "VBIAS": (.002, "3,3 V / 2 kohm", .30),
    "ANILLO": (.008, "chispa: 8 kV / 990 kohm", .30), "VDIV": (.001, "8 kV / 2 Gohm = 4 uA; se pone 1 mA", .30),
}
SENAL = (.02, "señal: 20 mA como mucho en un pin del ESP32", .25)
GND = (1.85, "vuelve toda la corriente de la batería", "plano")


def ipc2221(i, sube=SUBE, t=COBRE):
    """Ancho mínimo (mm) de una pista exterior: I = 0,048 · dT^0,44 · A^0,725, con A en milésimas de pulgada al cuadrado."""
    a = (i / (.048 * sube ** .44)) ** (1 / .725)
    return a * .0254 ** 2 / t


PISTA_GND = .40          # tramos cortos hasta las patillas de masa que el plano no alcanza


def ancho(red):
    return PISTA_GND if red == "GND" else REDES.get(red, SENAL)[2]


def cuello(red):
    """Ancho entre dos patillas, donde no cabe la pista entera: nunca menos que el mínimo de IPC-2221."""
    return max(PISTA_MIN, min(ancho(red), .80 if ancho(red) > 1 else .30))


def separa(red):
    return SEPARA_RED.get(red, SEPARA_MIN)


if __name__ == "__main__":
    F = []
    for n, (i, de, w) in [*REDES.items(), ("las demás", SENAL), ("GND", GND)]:
        m = ipc2221(i)
        if n == "GND":
            F.append([n, i, de, f"{m:.2f}", "plano en las dos caras", "", ""])
            continue
        assert w >= m and (n not in REDES or cuello(n) >= m), n
        r = 1.72e-5 * 50 / (w * COBRE) * 1000        # miliohmios en 50 mm
        F.append([n, i, de, f"{m:.3f}", w, f"{r:.1f}", f"{r * i:.2f}"])
    with (PCB / "anchos-de-pista.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["red", "corriente_A", "de_donde_sale", "ancho_minimo_IPC2221_mm", "ancho_elegido_mm", "resistencia_de_50_mm_mohm", "caida_en_50_mm_mV"])
        w.writerows([[str(x).replace(".", ",") if k != 2 else x for k, x in enumerate(r)] for r in F])
    for r in F:
        print("  ", *r)
