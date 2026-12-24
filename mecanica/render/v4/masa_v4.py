"""Masa y coste de la v4. Las piezas impresas, el acero, el cobre y los cables se pesan en el modelo; lo demás sale de hardware/masa.csv.

  python masa_v4.py      escribe informe/solucion-masa.csv y solucion-coste.csv
"""
import csv
import math
import sys

import numpy as np

import mundo_v4 as mu
from comprobar_v4 import escribe
from componentes_v4 import RAIZ
from elementos_v4 import RHO

ACERO, NIQUEL, COBRE, ESTANO, ALU, NYLON, FR4 = 7.93e-3, 8.9e-3, 8.96e-3, 8.4e-3, 2.70e-3, 1.14e-3, 1.9e-3      # g/mm3
CABLE = {.85: 6.0e-3, .40: 1.45e-3, .25: .62e-3, .8: 6.0e-3}      # g/mm: 22 AWG calculado; 30 AWG pesado por Adafruit (22,2 g cada 15,24 m); Kynar calculado
VIEJO = {"Placa de proteccion 1S, contactos y fusible", "Elevador 12 V MT3608", "2 transistores IRF9540N (TO-220)", "Dos placas perforadas", "Cables de baja tension", "Cinta de cobre y aislante",
         "Caja del generador", "Anillo, hilo y varillas de nailon", "Cuerpo de PLA", "Tapas, placa separadora", "Soportes interiores", "Dos varillas M3", "Pegamento, barniz", "Antena de hilo"}


def lineas(P, W, L, H, S):
    vol = lambda f: sum(s.m.volume() for s in S if f(s))
    out = []
    ad = lambda g, n, a, b, c, o: out.append([g, n, round(a, 1), round(b, 1), round(c, 1), o])
    # lo que no cambia: de masa.csv
    for f in csv.DictReader((RAIZ / "hardware/masa.csv").open(encoding="utf-8-sig"), delimiter=";"):
        if not any(f["pieza"].startswith(v) for v in VIEJO) and "solucion-pcb-masa.csv" not in f["origen"]:      # esas filas salieron de aquí
            ad(f["grupo"], f["pieza"], *(float(f[k]) for k in ("min_g", "nominal_g", "max_g")), "masa.csv")
    for s in S:
        if s.tipo == "impresa":
            g = s.m.volume() * RHO
            ad("Impreso en PLA", s.nombre, g * .94, g, g * 1.06, "Volumen del modelo x 1,24 g/cm3, macizo; ±6 % por la impresora")
    ac = vol(lambda s: s.ref.startswith(("Tuercas M3", "Tuercas de la tapita", "Tornillos"))) * ACERO
    va = 2 * (P.zVar1 - P.zVar0) * 5.62 * ACERO                 # la rosca quita metal: área media 5,62 mm2
    ojo = vol(lambda s: s.ref.startswith("Tuerca de ojo")) * ACERO
    ad("Estructura", "Dos varillas M3 de 118,8 mm", va * .95, va, va * 1.1, "Área media de la rosca x largo x 7,93 g/cm3")
    ad("Estructura", "Cuatro tuercas M3, dos terminales, dos tornillos con tuerca", ac * .9, ac + .4, ac * 1.2 + .6, "Modelo")
    ad("Estructura", "Dos tuercas de ojo M3", ojo * .8, ojo, ojo * 1.3, "Modelo con las cotas del vendedor; [PENDIENTE: pesarlas]")
    ad("Estructura", "Silicona neutra, barniz, fijador y pegamento", 1.5, 3.0, 5.0, "Estimado")
    ad("Energia", "U1, contactos de níquel y fusible", 2.0, 2.8, 4.0, "U1 estimado en 1,5 g; contactos, del modelo")
    ad("Electronica", "Elevador 12 V Pololu U3V16F12", .4, .4, 1.0, "Fabricante: 0,4 g")
    ad("Electronica", "2 transistores IRFU9024N (IPAK)", .6, .7, .9, "Típico de IPAK: 0,34 g")
    fr = vol(lambda s: s.mat == "fr4") * FR4 + vol(lambda s: s.ref in ("Placa A", "Placa B") and s.mat == "cobre") * COBRE
    ad("Electronica", "Dos placas perforadas de 50,8 x 61 mm", fr * .93, fr, fr * 1.1, "Modelo: FR4 de 1,5 mm con sus agujeros")
    so = vol(lambda s: s.tipo == "soldadura") * ESTANO
    pu = sum(np.linalg.norm(np.diff(h["pts"], axis=0), axis=1).sum() for h in H) * CABLE[.25]
    ca = sum(w["largo"] * CABLE[w["r"]] for w in L if w["id"] != "W48") + 165 * CABLE[.8]
    ad("Electronica", "Soldaduras, puentes, cables y antena", (so + pu + ca) * .9, so + pu + ca, (so + pu + ca) * 1.4 + 1, f"Modelo: soldadura {so:.1f} g, puentes {pu:.1f} g, cables y antena {ca:.1f} g")
    ci = vol(lambda s: s.ref == "Cinta de cobre") * COBRE
    ad("Alta tension", "Cinta de cobre y Kapton", ci, ci + .8, ci + 2, "Modelo: 0,07 mm de cobre")
    an, hi, ny = vol(lambda s: s.ref == "Anillo X1") * ALU, .4, vol(lambda s: "nailon" in s.ref) * NYLON
    ad("Propulsor", "Anillo hueco, hilo, enchufe y varillas de nailon", an * .75 * .95 + ny, an * .75 + hi + ny, an * .75 * 1.1 + 1 + ny, "Modelo: tubo de 4 x 2 mm")
    return out


COSTE = [      # pieza, euros que se suman, euros que dejan de volar, nota, enlace
    ("Elevador fijo de 12 V Pololu U3V16F12 (sustituye al MT3608, que se queda en el taller)", 8.3, -2.00, "7,95 USD sin impuestos; se cuenta con el cambio y el IVA que usa la lista para el U3V16F5", "https://www.pololu.com/product/4945"),
    ("2 transistores IRFU9024N en IPAK (sustituyen a los 2 IRF9540N)", 2 * .74, -1.58, "0,74 € con IVA cada uno (RS, Irlanda); 1,24 € en DigiKey", "https://es.rs-online.com/web/p/mosfet/5411657"),
    ("Contacto de lámina Keystone 209 (polo positivo)", .35, 0, "0,29 € sin IVA (DigiKey)", "https://www.digikey.fr/en/products/detail/keystone-electronics/209/151583"),
    ("Tira de níquel puro de 0,15 x 8 mm (polo negativo)", 12.10, -10.89, "Vendedor de eBay.de; sustituye al paquete de contactos de muelle, que no caben", "https://www.ebay.de/itm/226892171404"),
    ("2 tuercas de ojo M3 de acero inoxidable", 5.55, 0, "Tipo DIN 582; 1,19 GBP cada una en GS Products", "https://gsproducts.co.uk/stainless-steel-lifting-eye-nuts-din-582-a4-marine-grade"),
    ("Cable de silicona de 30 AWG (Ø0,8 mm), 6 colores x 2 m", 6 * .75 * 1.21, 0, "0,75 USD cada color (Adafruit 2001 a 2006); el de 22 AWG sigue para la batería", "https://www.adafruit.com/product/2051"),
    ("Hilo Kynar de 30 AWG (Ø0,5 mm) para los puentes, 30 m", 24.86 * 1.21, 0, "24,86 USD el carrete (DigiKey); se usan 2,6 m", "https://www.digikey.com/en/products/detail/R30W-0100/K397-ND/221682"),
    ("Silicona neutra transparente, 290 ml", 5.39, 0, "Leroy Merlin", "https://www.leroymerlin.es/productos/silicona-multiuso-neutra-soudal-290-ml-transparente-82530172.html"),
    ("Tira de pines torneados macho y hembra de 2,54 mm (enchufe del hilo)", 3.0, 0, "Precio ESTIMADO [PENDIENTE: elegir tienda]", ""),
]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    P, W, L, H, pines, S = mu.carga()
    R = lineas(P, W, L, H, S)
    for r in R:
        print(f"  {r[0]:16s} {r[1][:62]:62s} {r[2]:6.1f} {r[3]:6.1f} {r[4]:6.1f}  {r[5][:70]}")
    mi, no, ma = (sum(r[i] for r in R) for i in (2, 3, 4))
    rms = math.sqrt(sum((r[4] - r[3]) ** 2 for r in R))
    print(f"  TOTAL mínimo {mi:.0f} g, nominal {no:.0f} g, todo en su máximo {ma:.0f} g; nominal + dispersión razonable {no + rms:.0f} g")
    pla = sum(r[3] for r in R if r[0].startswith("Impreso"))
    print(f"  PLA {pla:.0f} g")
    escribe("solucion-masa.csv", ["grupo", "pieza", "min_g", "nominal_g", "max_g", "origen"], R + [["TOTAL", "Suma", round(mi, 1), round(no, 1), round(ma, 1), ""], ["TOTAL", "Nominal más la raíz de la suma de cuadrados de los márgenes", "", round(no + rms, 1), "", "lo peor razonable: no todas las piezas salen a la vez en su máximo"]])
    antes = 332.48
    c = antes + sum(a + b for _, a, b, *_ in COSTE)
    print(f"  coste de lo que vuela: {antes:.2f} -> {c:.2f} €")
    escribe("solucion-coste.csv", ["pieza", "se_suma_eur", "se_quita_eur", "nota", "enlace"], [["Lo que vuela hoy (lista de materiales)", antes, 0., "", ""], *[[a, round(b, 2), round(float(d), 2), n, e] for a, b, d, n, e in COSTE], ["TOTAL", round(c, 2), "", "límite: 500 €; sin envíos ni aduanas", ""]])
    sys.exit(not (300 <= no <= 350 and c <= 500))
