"""Precios de las PCB en cuatro fabricantes, leídos el 24-12-2026, y coste de todo lo que vuela (de hardware/lista-de-materiales.csv).

    python precio_pcb.py       escribe ../informe/solucion-pcb-precio.csv
"""
import csv
import sys

import variante

DOLAR = 1 / 1.0678        # € por dólar: cambio de referencia del BCE del 23-12-2026
IVA, ARANCEL, TASA = .21, 3., 2.      # AEAT: 3 € por categoría de artículo desde el 1-7-2026 y 2 € de tramitación desde el 1-11-2026
JLC = "https://cart.jlcpcb.com/quote"
PCBWAY = "https://www.pcbway.com/orderonline.aspx"
AISLER = "https://aisler.net/en"
MULTI = "https://portal.multi-circuit-boards.eu/"


def fuera(placas, envio):
    """Total en € de un pedido de fuera de la UE. IVA sobre placas, envío y arancel (el caso caro)."""
    a, b = placas * DOLAR, envio * DOLAR
    return a, b, ARANCEL + TASA, IVA * (a + b + ARANCEL)


def dentro(placas, envio):
    """Lo mismo dentro de la UE, con precios sin IVA."""
    return placas, envio, 0., IVA * (placas + envio)


# fabricante, opción, placas por diseño, (placas, envío, aduana, IVA) en €, días de fabricación, días de envío, enlace, nota
T = [
    ("JLCPCB (China)", "envío económico", 5, fuera(2 * 3.20, 1.50), "2", "10-12 laborables", JLC, "3,20 $ cada diseño (oferta de 2 $ más 1,20 $ de estaño sin plomo). Si la oferta vale para un solo diseño y el envío no tiene descuento, 24,2 €"),
    ("JLCPCB (China)", "DHL Express con aduana gestionada (DDP)", 5, fuera(2 * 3.20, 22.23), "2", "2-4 laborables", JLC, "El mismo pedido, con envío rápido"),
    ("PCBWay (China)", "envío económico", 5, fuera(2 * 5.00, 4.98), "1", "6-10 laborables", PCBWAY, "5 $ cada diseño"),
    ("PCBWay (China)", "FedEx con IVA cobrado al pagar (IOSS)", 5, fuera(2 * 5.00, 21.54), "1", "4-6 laborables", PCBWAY, ""),
    ("Aisler (Alemania)", "Budget", 3, dentro(2 * 24.07 / 1.19, 0.), "10 laborables", "4-14 días", AISLER, "24,07 € cada diseño con el IVA alemán (19 %); envío gratis; cierran hasta el 4 de enero"),
    ("Aisler (Alemania)", "Blitz", 3, dentro(2 * 40.46 / 1.19, 0.), "2 laborables", "4-14 días", AISLER, "40,46 € cada diseño con el IVA alemán"),
    ("Multi-CB (Alemania)", "Saving", 3, dentro(2 * 15.72, 5.50), "8 laborables", "3-5 laborables", MULTI, "15,72 € cada diseño sin IVA; solo vende a empresas y centros públicos: pediría el instituto"),
]
PRECIO = 2 * 3.20 * DOLAR * (1 + IVA)              # pedido entero, 5 + 5 placas, con IVA y sin envío: el mismo criterio que el resto de la lista
TODO = sum(T[1][3])                                # con envío rápido, aduana e IVA


def lista():
    """Lo que cuesta lo que vuela, por grupos: se suma de la lista de materiales, que es la única que lleva precios."""
    G = {}
    for f in csv.DictReader((variante.AQUI.parents[2] / "hardware/lista-de-materiales.csv").open(encoding="utf-8-sig"), delimiter=";"):
        if f["vuela"] == "si":
            g = G.setdefault(f["grupo"], [f["grupo"], 0, 0., ""])
            g[1] += 1
            g[2] += float(f["subtotal_eur"].replace(",", "."))
    return [[a, b, round(c, 2), d] for a, b, c, d in G.values()], sum(g[2] for g in G.values())

if __name__ == "__main__":
    from comprobar_v4 import escribe
    sys.stdout.reconfigure(encoding="utf-8")
    F = [[a, b, n, *[round(x, 2) for x in e], round(sum(e), 2), round(sum(e) / n, 2), f, s, l, k] for a, b, n, e, f, s, l, k in T]
    for r in F:
        print("  ", *r[:10], sep=" | ")
    escribe("solucion-precio.csv", ["fabricante", "opcion", "placas_de_cada_diseno", "placas_eur", "envio_eur", "arancel_y_tasa_eur", "iva_eur", "total_eur", "las_dos_que_vuelan_eur", "fabricacion", "envio", "enlace", "nota"], F)
    print(f"  pedido entero sin envío {PRECIO:.2f} €; con envío rápido y aduana {TODO:.2f} €; peor caso económico {sum(fuera(3.20 + 6.80, 6.38)):.2f} €")
