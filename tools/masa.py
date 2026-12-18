"""Comprueba el reparto de masa del CanSat a partir de hardware/masa.csv.

Uso:  python tools/masa.py
Cuando peseis una pieza de verdad, poned el mismo valor en min, nominal y max.
"""
import csv
import math
from pathlib import Path

LIMITE_MIN, LIMITE_MAX = 300.0, 350.0
PLA = 1.24e-3  # g/mm3


def volumen_pla():
    """Masa calculada de las piezas impresas principales, macizas, en gramos."""
    r_ext, pared, alto = 33.0, 1.2, 111.0
    r_int = r_ext - pared
    disco = math.pi * r_int**2
    return {
        "cuerpo": math.pi * (r_ext**2 - r_int**2) * alto * PLA,
        "tapa superior 2 mm": disco * 2.0 * PLA,
        "tapa inferior 2 mm, 50 % rejilla": disco * 2.0 * 0.5 * PLA,
        "placa separadora 2,4 mm": disco * 2.4 * PLA,
        "laberinto": 4.0,
    }


def leer(ruta):
    with open(ruta, encoding="utf-8", newline="") as f:
        return [
            (d["grupo"], d["pieza"], float(d["min_g"]), float(d["nominal_g"]), float(d["max_g"]))
            for d in csv.DictReader(f, delimiter=";")
        ]


def resumen(filas):
    nominal = sum(f[3] for f in filas)
    # Las desviaciones son independientes: se combinan como raiz de la suma de cuadrados.
    arriba = math.sqrt(sum((f[4] - f[3]) ** 2 for f in filas))
    abajo = math.sqrt(sum((f[3] - f[2]) ** 2 for f in filas))
    return {
        "minimo": sum(f[2] for f in filas),
        "probable_min": nominal - abajo,
        "nominal": nominal,
        "probable_max": nominal + arriba,
        "maximo": sum(f[4] for f in filas),
    }


def main():
    filas = leer(Path(__file__).resolve().parent.parent / "hardware" / "masa.csv")
    grupos = {}
    for g, _, _, n, _ in filas:
        grupos[g] = grupos.get(g, 0) + n
    for g, m in grupos.items():
        print(f"{g:14s} {m:6.1f} g")
    for k, v in resumen(filas).items():
        print(f"{k:14s} {v:6.1f} g")
    print("Piezas de PLA calculadas:", {k: round(v, 1) for k, v in volumen_pla().items()})
    r = resumen(filas)
    print("Margen hasta 350 g (nominal):", round(LIMITE_MAX - r["nominal"], 1), "g")
    print("Lastre necesario si sale nominal:", round(max(0, LIMITE_MIN - r["nominal"]), 1), "g")


if __name__ == "__main__":
    main()
