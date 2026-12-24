"""Compara la PCB de 0,8, 1,0 y 1,6 mm: masa, rigidez a 20 g sujeta por los carriles y piezas impresas que cambian.

    python grosores.py      escribe ../informe/solucion-pcb-grosor.csv
"""
import math
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import variante
import placas_pcb as pp
from comprobar_v4 import escribe
from elementos_v4 import MASA
from masa_v4 import FR4
from piezas_v4 import Cotas

LUZ, ALTO = 47.0, 60.96        # entre carriles y a lo alto de la placa, mm
E, ROTURA = 22000., 300.       # FR4: módulo y resistencia a flexión, MPa. Valores típicos de las hojas de datos del laminado: SUPUESTOS para la nuestra
G20 = 20 * 9.81e-3             # N por gramo


def fila(g):
    P = Cotas()
    P.gPl = g
    A = P.wPl * (P.zPl1 - P.zPl0)
    fr = 0.
    for k in "AB":
        d = pp.cobre(k)
        fr += (A - sum(math.pi * x["t"] ** 2 / 4 for x in d["pads"] + d["vias"])) * g * FR4
    cu, bz = pp.pesa(P)
    m = fr + cu + bz
    I, F = ALTO * g ** 3 / 12, (MASA["placa"]) * G20
    s20 = F * LUZ / 8 / (I / (g / 2))
    d20 = 5 * F * LUZ ** 3 / (384 * E * I)
    f = math.pi / 2 * math.sqrt(E * 1e6 * I * 1e-12 / (MASA["placa"] / 1e3 / (LUZ / 1e3))) / (LUZ / 1e3) ** 2      # viga apoyada en los carriles
    r = subprocess.run([sys.executable, "iguales.py"], cwd=variante.AQUI, env=dict(os.environ, CANSAT_GROSOR=str(g)), capture_output=True, text=True, encoding="utf-8")
    n = [l for l in r.stdout.splitlines() if "cambian" in l][0].split("cambian ")[1].split(" ")[0]
    return [g, round(m, 1), round(s20, 2), round(ROTURA / s20), round(d20, 3), round(f), int(n), {.8: "±0,1 mm", 1.: "±0,1 mm", 1.6: "±0,16 mm"}[g]]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    with ThreadPoolExecutor(3) as ex:
        R = list(ex.map(fila, (.8, 1.0, 1.6)))
    cab = ["grosor_mm", "masa_de_las_dos_placas_g", "tension_a_20_g_MPa", "factor_de_seguridad", "flecha_a_20_g_mm", "frecuencia_propia_Hz", "piezas_impresas_que_cambian", "tolerancia_del_fabricante"]
    print("  " + " | ".join(cab))
    for r in R:
        print("  ", *r)
    escribe("solucion-grosor.csv", cab, R)
