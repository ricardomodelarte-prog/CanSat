"""Compara lo que acaba de salir al ejecutar la v4 perforada SIN cambios (salida/control-v4/) con los CSV publicados en ../informe/.

    python control.py       falla si alguno no es igual
"""
import csv
import sys

import variante

INF = variante.V4.parent / "informe"


def filas(f):
    return list(csv.reader(f.open(encoding="utf-8"), delimiter=";"))


def distinta(a, b):
    """Dos celdas son iguales si lo es el texto o si los números se diferencian menos de 0,02 (redondeo)."""
    if a == b:
        return False
    try:
        return abs(float(a.replace(",", ".")) - float(b.replace(",", "."))) > .02
    except ValueError:
        return True


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    mal = 0
    for f in sorted((variante.AQUI / "salida/control-v4").glob("solucion-*.csv")):
        a, b = filas(f), filas(INF / f.name)
        n = abs(len(a) - len(b)) + sum(distinta(x, y) for r, s in zip(a, b) for x, y in zip(r, s))
        mal += n > 0
        print(f"  {'igual   ' if not n else 'DISTINTO'} {f.name}: {len(a)} filas" + (f", {n} celdas distintas" if n else ""))
    print(f"  {'MAL' if mal else 'BIEN'}: control de la v4")
    sys.exit(bool(mal))
