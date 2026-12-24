"""Comprueba el reparto de masa del CanSat a partir de hardware/masa.csv.

Uso:  python tools/masa.py                 suma las masas
      python tools/masa.py --desde-modelo  antes, copia a masa.csv las masas del modelo 3D con PCB
Cuando peseis una pieza de verdad, poned el mismo valor en min, nominal y max.
"""
import csv
import math
import sys
from pathlib import Path

LIMITE_MIN, LIMITE_MAX = 300.0, 350.0
RAIZ = Path(__file__).resolve().parent.parent
CSV = RAIZ / "hardware" / "masa.csv"
MODELO = RAIZ / "mecanica" / "render" / "informe" / "solucion-pcb-masa.csv"
MARCA = "De solucion-pcb-masa.csv: "
ORDEN = ["Energia", "Electronica", "Alta tension", "Propulsor", "Impreso en PLA", "Estructura", "Recuperacion"]


def desde_modelo():
    """Pone en masa.csv las masas que salen del modelo 3D de la version con PCB (solucion-pcb-masa.csv).

    Las filas de ese archivo con origen «masa.csv» ya vienen de aqui: se quedan como estan, con su fuente.
    Si pesais una de las que vienen del modelo, cambiad su origen a «Pesada (antes, solucion-pcb-masa.csv)»: ya no se toca.
    """
    with open(CSV, encoding="utf-8", newline="") as f:
        antes = {}
        for d in csv.DictReader(f, delimiter=";"):
            d["origen"] = ";".join([d["origen"], *(d.pop(None, None) or [])])  # un «;» sin comillas en el origen
            antes[d["pieza"]] = d
    with open(MODELO, encoding="utf-8-sig", newline="") as f:
        modelo = [d for d in csv.DictReader(f, delimiter=";") if d["grupo"] != "TOTAL"]
    filas = []
    for d in modelo:
        vieja = antes.get(d["pieza"])
        if d["origen"] == "masa.csv" or (vieja and vieja["origen"].startswith("Pesada")):
            filas.append(vieja)
        else:
            filas.append({**d, **{k: d[k].replace(",", ".") for k in ("min_g", "nominal_g", "max_g")},
                          "origen": MARCA + d["origen"].replace(";", ",")})
    filas.sort(key=lambda d: ORDEN.index(d["grupo"]))
    assert None not in filas, "una fila de masa.csv ha desaparecido"
    with open(CSV, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, ["grupo", "pieza", "min_g", "nominal_g", "max_g", "origen"], delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(filas)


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
    if "--desde-modelo" in sys.argv:
        desde_modelo()
    filas = leer(CSV)
    grupos = {}
    for g, _, _, n, _ in filas:
        grupos[g] = grupos.get(g, 0) + n
    for g, m in grupos.items():
        print(f"{g:14s} {m:6.1f} g")
    for k, v in resumen(filas).items():
        print(f"{k:14s} {v:6.1f} g")
    r = resumen(filas)
    print("Margen hasta 350 g (nominal):", round(LIMITE_MAX - r["nominal"], 1), "g")
    print("Si todo sale en su maximo, pasa de 350 g en:", round(max(0, r["maximo"] - LIMITE_MAX), 1), "g")
    print("Lastre necesario si sale nominal:", round(max(0, LIMITE_MIN - r["nominal"]), 1), "g")


if __name__ == "__main__":
    main()
