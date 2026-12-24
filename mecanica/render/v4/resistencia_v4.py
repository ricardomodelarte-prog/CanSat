"""Cuentas a mano de la v4: enganche a 50 N y uniones a 20 g. Las piezas de forma complicada van en elementos_v4.py.

  python resistencia_v4.py      escribe informe/solucion-resistencia.csv y falla si algún factor de seguridad baja de 4
"""
import math
import sys

from comprobar_v4 import escribe
from elementos_v4 import CAPAS, CORTE, G20, MASA, PLANO, RHO
from piezas_v4 import Cotas, crear

P = Cotas()
V = {n: s.volume() * RHO for n, s in crear(P)}       # gramos de cada pieza impresa
F = 50.0                      # tirón del paracaídas, N (especificación, R7)
BRIDA = 150.0                 # largo de cada rama de la brida en V, mm: condición de diseño
INOX, NAILON = 210.0, 50.0    # límite elástico del inoxidable A2-50 y resistencia del nailon, MPa
AREA_M3, D_M3 = 5.03, 2.387   # área resistente y diámetro del núcleo de la rosca M3
SILICONA = .3                 # adherencia de la silicona neutra al PLA, MPa: SUPUESTA, se ensaya colgando 3 kg


def flexion(m, b, h):
    return m / (b * h * h / 6)


def filas():
    seno = P.rv / BRIDA
    lateral = F / 2 * math.tan(math.asin(seno))
    palanca = 9.2                                     # del apoyo al centro del ojo
    W = math.pi * D_M3**3 / 32
    corona = 26.2 - math.pi / 4 * P.dagv**2           # apoyo de una tuerca M3: hexágono de 5,5 menos el agujero
    ojo = math.pi / 4 * (7.5**2 - P.dagv**2)
    arriba = (2 * MASA["placa"] + sum(MASA[k] for k in ("celda", "gps", "sd", "tapa_piezas")) + V["Tapa superior"] + V["Tapita de la celda"] + V["Cuerpo (funda)"]) * G20
    nuc = (V["Núcleo"] + V["Tapa de la caja de alta tensión"] + sum(MASA[k] for k in ("generador", "cadena", "u1", "bme", "cables"))) * G20
    todo = 350 * G20
    cel = (MASA["celda"] + V["Tapita de la celda"]) * G20
    plc = MASA["placa"] * G20
    return [
        ("50 N", "Tuerca de ojo M3: todo el tirón en una sola (carga de rotura del vendedor: 392 N)", F, 392.0, "N"),
        ("50 N", "Varilla M3: todo el tirón en una sola", F / AREA_M3, INOX, "MPa"),
        ("50 N", f"Varilla M3: tirón oblicuo con una brida de {BRIDA:.0f} mm por rama", F / 2 / AREA_M3 + lateral * palanca / W, INOX, "MPa"),
        ("50 N", "Base: apoyo de una tuerca M3, con todo el tirón", F / corona, PLANO, "MPa"),
        ("50 N", "Base: cortante alrededor de la tuerca (funda de Ø9,5 y 34 mm de alto)", F / (math.pi * 5.5 * 34), CORTE, "MPa"),
        ("50 N", "Rosca de la tuerca M3 (carga de prueba, 2.515 N)", F, 2515.0, "N"),
        ("20 g de pie", "Las dos tuercas de abajo sostienen 350 g", todo / 2 / corona, PLANO, "MPa"),
        ("20 g de pie", "Puntal del separador: pandeo (carga crítica de Euler, articulado)", MASA_ARRIBA() * G20 / 6, math.pi**2 * 3000 * (P.aPuntal * P.gPuntal**3 / 12) / 33**2, "N"),
        ("20 g boca abajo", "Tuerca de ojo sobre la oreja de la funda: aplastamiento", arriba / 2 / ojo, PLANO, "MPa"),
        ("20 g boca abajo", "Oreja de la funda: cortante alrededor de la tuerca de ojo", arriba / 2 / (math.pi * 7.5 * 2), CORTE, "MPa"),
        ("20 g boca abajo", "Separador: cortante alrededor de la tuerca de en medio", nuc / 2 / (math.pi * 5.5 * 6), CORTE, "MPa"),
        ("20 g boca abajo", "Junta de silicona entre núcleo y separador (338 mm2)", nuc / 338, SILICONA, "MPa"),
        ("20 g boca abajo", "Tapita de la celda: flexión entre sus dos tornillos", flexion(cel * 2 * P.rTor / 4, 23.2 - 8.8, 2.0), PLANO, "MPa"),
        # de lado, el núcleo se ladea 0,4 mm y se apoya arriba en la funda: la junta y la funda se reparten la carga
        ("20 g de lado", "Junta de silicona: aguanta la mitad de lo que lleva el núcleo", (MASA_ARRIBA() - V["Separador"]) * G20 / 2 / 338, SILICONA, "MPa"),
        ("20 g de lado", "Funda: flexión como un tubo de 113 mm apoyado en los extremos, con los 350 g en el centro", todo * 113 / 4 / (math.pi * 32.4**2 * 1.2), CAPAS, "MPa"),
        ("20 g de lado", "Placa perforada: flexión entre carriles (FR4: 300 MPa)", flexion(plc * 47.0 / 8, 61.0, 1.5), 300.0, "MPa"),
        ("20 g de lado", "Varillas de nailon: marco, hilo y enchufe en voladizo de 13 mm", 8 * G20 / 4 * 13 / W, NAILON, "MPa"),
    ]


def MASA_ARRIBA():
    """Lo que descansa en el separador, en gramos."""
    return V["Separador"] + V["Núcleo"] + V["Tapa de la caja de alta tensión"] + 2 * MASA["placa"] + sum(MASA[k] for k in ("celda", "generador", "cadena", "sd", "u1", "bme", "cables"))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    R = []
    for caso, n, v, lim, u in filas():
        fs = lim / v
        R.append([caso, n, round(v, 3), lim if isinstance(lim, float) and lim < 1000 else round(lim), u, round(fs, 1), "sí" if fs >= 4 else "NO"])
        print(f"  {caso:16s} {n:86s} {v:8.3f} de {lim:7.1f} {u:4s} FS = {fs:6.1f}{'' if fs >= 4 else '   <<< NO LLEGA A 4'}")
    escribe("solucion-resistencia.csv", ["caso", "que_se_mira", "valor", "limite", "unidad", "factor_de_seguridad", "llega_a_4"], [[a, b, c, round(float(d), 2), e, f, g] for a, b, c, d, e, f, g in R])
    sys.exit(any(r[-1] == "NO" for r in R))
