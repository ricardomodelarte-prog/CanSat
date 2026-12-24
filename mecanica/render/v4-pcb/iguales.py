"""Compara las ocho piezas impresas de la v4 con las de la versión con PCB: volumen de la diferencia, pieza a pieza.
También dice cuáles han cambiado desde la v1.0 y la v1.1 de las PCB (commits c150fa6 y c379272), por su volumen.

    python iguales.py       escribe ../informe/solucion-pcb-piezas-impresas.csv  (con CANSAT_GROSOR=1.6 se ve la v1.1)
"""
import csv
import importlib.util
import sys

import variante
import piezas_v4 as nueva
from piezas_v4 import Cotas

e = importlib.util.spec_from_file_location("piezas_de_la_v4", variante.V4 / "piezas_v4.py")
vieja = importlib.util.module_from_spec(e)
e.loader.exec_module(vieja)

V10 = {"Cuerpo (funda)": 27259.1, "Tapa superior": 6219.8, "Tapita de la celda": 1251.7, "Base del conducto": 17437.6, "Soporte del hilo": 2775.4, "Separador": 9794.2,
       "Núcleo": 31212.0, "Tapa de la caja de alta tensión": 1752.4}       # solucion-pcb-piezas-impresas.csv del commit c150fa6, mm3
V11 = V10 | {"Tapa superior": 6437.1}                                                # el mismo archivo en el commit c379272

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    F = []
    for (n, a), (n2, b) in zip(vieja.crear(vieja.Cotas()), nueva.crear(Cotas())):
        assert n == n2
        d = (a - b).volume() + (b - a).volume()
        F.append([n, round(a.volume(), 1), round(b.volume(), 1), round(d, 2), "igual" if d < .5 else "CAMBIA", *[x for V in (V10, V11) for x in (V[n], "igual" if abs(b.volume() - V[n]) < .5 else "CAMBIA")]])
        print("  ", *F[-1])
    print(f"  grosor {variante.GROSOR} mm: cambian {sum(f[4] == 'CAMBIA' for f in F)} de {len(F)} piezas impresas")
    for v, i in (("v1.0", 6), ("v1.1", 8)):
        print(f"  cambian desde la {v}:", ", ".join(f[0] for f in F if f[i] == "CAMBIA") or "ninguna")
    f = variante.V4.parent / "informe/solucion-pcb-piezas-impresas.csv" if variante.GROSOR == variante.ELEGIDO else variante.SALIDA / "piezas-impresas.csv"
    with f.open("w", newline="", encoding="utf-8") as q:
        w = csv.writer(q, delimiter=";")
        w.writerow(["pieza", "volumen_v4_mm3", "volumen_con_pcb_mm3", "diferencia_mm3", "resultado", "volumen_en_la_v1.0_mm3", "desde_la_v1.0", "volumen_en_la_v1.1_mm3", "desde_la_v1.1"])
        w.writerows([[str(x).replace(".", ",") if isinstance(x, float) else x for x in r] for r in F])
