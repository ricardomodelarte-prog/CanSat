"""¿Caben los módulos en las dos placas perforadas? Con sus medidas reales, no. Sale con error mientras siga siendo así.

    python no_cabe.py       unos 20 segundos

posiciones-v4.csv se hizo con medidas equivocadas de U2, U3, U4 y U5: ya no sirve, y por eso hacer_v4.py se para aquí. La versión que se usa es la
de las PCB (../v4-pcb). Se explica en ../informe/solucion.md.
"""
import csv
import math
import sys

import colocar_v4 as co
import componentes_v4 as cp

T = {f["pieza"]: f for f in csv.DictReader((cp.RAIZ / "hardware/pcb/datos-reales.csv").open(encoding="utf-8"), delimiter=";")}
mm = lambda p, c: float(T[p][c + "_max_mm"].replace(",", "."))


def cuenta():
    """Las tres maneras de poner el ESP32 y la radio en la placa A."""
    P = co.P
    ancho, alto = 2 * min(23.9, math.sqrt((P.Resq - .1) ** 2 - (P.yOut + co.CANTO["U4"]) ** 2)), P.zPl1 - P.zPl0
    e, a, r = [(mm(p, "ancho"), mm(p, "largo")) for p in ("ESP32", "Ra-02 con adaptador", "Ra-02")]
    a = a[::-1] if a[0] > a[1] else a         # (lado corto, lado largo)
    return [("ESP32 y radio con adaptador, uno al lado del otro", e[0] + a[0], ancho), ("ESP32 y radio con adaptador, uno encima del otro", e[1] + a[0], alto),
            ("ESP32 y radio sin adaptador, uno al lado del otro (sus contactos, cada 2 mm, no coinciden con los agujeros)", e[0] + min(r), ancho)]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    mal = False
    for q, hace, hay in cuenta():
        print(f"  {q}: hacen falta {hace:.1f} mm y hay {hay:.1f} mm: {'cabe' if hace <= hay else 'NO CABE'}")
    co.coloca("A", 1, 1000)
    pos, m, _ = co.coloca("A", 8, 4_000_000)
    d = [x for x in co.detalle(pos) if x[1] not in co.fijos()]
    for x in d:
        print("   ", *x)
    print(f"  {'CABE' if not d else 'NO CABE'}: la mejor de 8 búsquedas deja {len(d)} piezas de la placa A pisándose o fuera de sitio")
    sys.exit(bool(d))
