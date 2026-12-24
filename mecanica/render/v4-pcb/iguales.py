"""Compara las ocho piezas impresas de la v4 con las de la versión con PCB: volumen de la diferencia, pieza a pieza.

    python iguales.py       escribe ../informe/solucion-pcb-piezas-impresas.csv  (con CANSAT_GROSOR=1.0 se ve qué cambiaría)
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

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    F = []
    for (n, a), (n2, b) in zip(vieja.crear(vieja.Cotas()), nueva.crear(Cotas())):
        assert n == n2
        d = (a - b).volume() + (b - a).volume()
        F.append([n, round(a.volume(), 1), round(b.volume(), 1), round(d, 2), "igual" if d < .5 else "CAMBIA"])
        print("  ", *F[-1])
    print(f"  grosor {variante.GROSOR} mm: cambian {sum(f[-1] == 'CAMBIA' for f in F)} de {len(F)} piezas impresas")
    f = variante.V4.parent / "informe/solucion-pcb-piezas-impresas.csv" if variante.GROSOR == 1.6 else variante.SALIDA / "piezas-impresas.csv"
    with f.open("w", newline="", encoding="utf-8") as q:
        w = csv.writer(q, delimiter=";")
        w.writerow(["pieza", "volumen_v4_mm3", "volumen_con_pcb_mm3", "diferencia_mm3", "resultado"])
        w.writerows([[str(x).replace(".", ",") if isinstance(x, float) else x for x in r] for r in F])
