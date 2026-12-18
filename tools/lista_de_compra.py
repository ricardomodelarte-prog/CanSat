"""Genera hardware/lista-de-compra.md a partir de hardware/lista-de-materiales.csv.

Uso (desde la carpeta del proyecto):
    python tools/lista_de_compra.py

Cantidades, precios, tiendas y enlaces salen solo del CSV. Aqui se decide que ya se tiene,
que hay que preguntar antes de comprar y la nota corta de cada pieza (NOTAS): si cambia una
pieza del CSV, revisa tambien su nota. tools/comprobar.py avisa si el .md no esta al dia.
"""
import csv
from decimal import Decimal
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ORIGEN = RAIZ / "hardware/lista-de-materiales.csv"
SALIDA = RAIZ / "hardware/lista-de-compra.md"

LIMITE = Decimal("500")
YA_TENEMOS = {"U4"}  # referencias que no hay que comprar
BALANZA = "Balanza de 0,001 g"
PREGUNTAR = (BALANZA, "Balanza para el CanSat entero", "Cargador de 18650")
NO_SE_COMPRA = {"Hecho en el taller"}  # lineas de 0 euros que se montan con otras

GENERICA = "Tienda de electrónica cualquiera o taller"
# Nombres de tienda del CSV que van en el mismo pedido
MISMA_TIENDA = {
    "DigiKey España": "DigiKey",
    "Farnell / DigiKey": "DigiKey",
    "Advent RM (solo como referencia)": GENERICA,  # no se le compra: solo demuestra que el hilo existe
}

# Nota corta por pieza: que comprobar al comprar. Las piezas que no estan usan la nota del CSV.
NOTAS = {
    "Celda Li-ion 18650": "Sin circuito de protección (la protegida no cabe). Nada de LiPo. Comprobar envío a España y pedir la hoja de datos de Samsung SDI",
    "Placa de protección 1S": "Solo protección (B+ B- P+ P-), no un cargador TP4056",
    "Placa ESP32 de 30 pines": "De 30 pines; las de 38 no valen",
    "Radio LoRa 433 MHz con adaptador": "Que sea de 433 MHz. El adaptador se compra aparte (incluido en el precio: 7,00 € + 1,50 €). Comprobar envío a España",
    "Sensor de presión, temperatura y humedad": "BME280, no BMP280: debe medir humedad. Pedir foto del chip",
    "Conversor analógico-digital de 16 bits": "Comprobar que sea ADS1115 y no ADS1015, y que envíen a España",
    "Lector de tarjeta microSD de 3,3 V": "De 3 V, sin regulador de 5 V. Sumar envío e IVA de importación (hay alternativa en Electrokit, en la UE)",
    "Tarjeta microSD de 16 GB": "Vale cualquiera de 4 a 32 GB en FAT32. No había entrega a domicilio",
    "Receptor GPS": "**Figuraba agotado.** No el BN-220T, ni el Dual (con brújula), ni el GY-NEO6MV2. Pedir la hoja de datos",
    "Elevador de 5 V": "Artículo 4941 (5 V fijos). Sumar envío e IVA de importación, o buscar distribuidor europeo",
    "Elevador ajustable (para 12 V)": "Un resultado daba unos 7 € el paquete de 2. Ajustar a 12,0 V antes de conectar el generador",
    "Hilo de antena de 165 mm": "Sirve un trozo de cable de la caja",
    "Zumbador activo de 5 V": "Que sea ACTIVO",
    "Generador ionizador de 12 V": "**Pedir ficha y medidas antes de pagar:** 12 V, continua negativa de -6 a -8 kV, unos 42 x 25 x 21 mm. No el de 3,7 V y 400 kV",
    "Generador ionizador de repuesto": "El mismo modelo que U10, con las mismas comprobaciones",
    "Resistencia de 1 GOhm y 10 kV": "Este modelo exacto (10 kV cada una). Comprobar existencias",
    "Resistencia de 330 kOhm y 3,5 kV": "Las VR37 de 3,5 kV; una de 0,25 W normal no vale",
    "Hilo de nicrom de 0,05 mm": "0,05 mm y DESNUDO, bastan unos 130 mm: buscar bobina pequeña. El enlace es solo de referencia (25 m por unos 117 €)",
    "Tubo de aluminio de 4 mm para el anillo": "4 mm de diámetro exterior y tubo, no varilla maciza. No se encontró esa medida",
    "Varilla roscada M3 de nailon": "No se encontró de 1 m",
    "Cable de alta tensión": "Aislamiento de 15 kV o más: el de silicona normal (500 V) no vale",
    "Funda para el cable de alta tensión": "De pared gruesa (doble aislamiento)",
    "Cinta de cobre": "Adhesiva y conductora, de 5 a 10 mm. El enlace es de un rollo de unos 15 m sin precio a la vista",
    "Transistor MOSFET de canal P": "Canal P y de patillas (el IRF540N no vale). También en Farnell",
    "Supresor de picos unidireccional": "La A (unidireccional)",
    "Supresor de picos bidireccional": "La CA (bidireccional)",
    "Resistencia de 1 kOhm con tolerancia 0,1 %": "0,1 %: no cambiar por 1 %",
    "Resistencia de 100 kOhm con tolerancia 0,1 %": "0,1 %: no cambiar por 1 %",
    "Tapón de armado": "Que se quite fácil y se vea",
    "Cable de la batería": "1 m rojo y 1 m negro, de 22 AWG",
    "Contactos para la 18650": "La celda no se suelda",
    "Filamento PLA de 1,75 mm": "Bobina de 1 kg",
    "Tela ripstop de nailon": "Unos 40 g/m²",
    "Cuerda del paracaidas": "Carga de rotura de 100 N o más",
    "Giratorio": "De 50 N o más",
    "Mosquetón": "De 50 N o más",
    "Yagi: cable coaxial": "El precio es por metro (2 m). Figuraba no disponible; vale RG-174",
    "Yagi: conector SMA macho": "Que sirva para el cable comprado",
    "Celda 18650 de repuesto": "Igual que BT1",
    "Cargador de 18650": "Otro modelo vale si corta a 4,2 V",
    "Balanza para el CanSat entero": "Al menos 500 g con 0,1 g",
    "Balanza de 0,001 g": "Solo si no la prestan. No se sabe si el precio incluye IVA",
    "Transistor NPN": "Comprobar el precio (la ficha no se pudo abrir)",
    "Diodo Schottky": "Comprobar el precio (la ficha no se pudo abrir)",
    "Diodo de señal": "Comprobar el precio (la ficha no se pudo abrir)",
    "Fusible rearmable de 1,85 A": "Comprobar el precio",
    "Fusible rearmable de 0,5 A": "Comprobar el precio",
    "Interruptor deslizante": "SPDT",
    "Tiras de pines y conectores": "",
    "Yagi: brazo (boom)": "Unos 400 mm",
    "Varilla de descarga": "Se hace en el taller",
}


def num(texto):
    return Decimal(texto.replace(",", "."))


def eur(x):
    return f"{x:,.2f}".replace(",", " ").replace(".", ",").replace(" ", ".") + " €"


def estimado(f):
    return "precio estimado" in f["nota"].lower()


def total(filas):
    return sum((num(f["subtotal_eur"]) for f in filas), Decimal("0"))


def tienda(f):
    t = f["tienda"]
    if t.startswith("Por decidir") or t in NO_SE_COMPRA:
        return GENERICA
    return MISMA_TIENDA.get(t, t)


def nota(f):
    if f["pieza"] in NOTAS:
        return NOTAS[f["pieza"]]
    return f["nota"].replace("precio estimado.", "").replace("Sin enlace.", "").strip()


def tabla(filas):
    sal = ["| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |",
           "|:--:|---|---|---:|---:|---:|:--:|---|---|"]
    for f in filas:
        unidad = eur(num(f["precio_unitario_eur"])) + (" *est.*" if estimado(f) else "")
        enlace = f"[ver]({f['enlace']})" if f["enlace"] else "—"
        sal.append(f"| [ ] | {f['referencias'] or '—'} | {f['pieza']}. {f['modelo']} | {f['cantidad']} | {unidad} | "
                   f"{eur(num(f['subtotal_eur']))} | {'sí' if f['vuela'] == 'si' else 'no'} | {enlace} | {nota(f) or '—'} |")
    return sal


def generar():
    with ORIGEN.open(encoding="utf-8-sig", newline="") as fich:
        filas = list(csv.DictReader(fich, delimiter=";"))

    tenemos = [f for f in filas if f["referencias"] in YA_TENEMOS]
    preguntar = [f for p in PREGUNTAR for f in filas if f["pieza"] == p]
    if len(preguntar) != len(PREGUNTAR) or len(tenemos) != len(YA_TENEMOS):
        raise ValueError("En el CSV falta (o se repite) una pieza de YA_TENEMOS o PREGUNTAR")
    taller = [f for f in filas if f["tienda"] in NO_SE_COMPRA and num(f["subtotal_eur"]) == 0]
    apartadas = tenemos + preguntar + taller
    resto = [f for f in filas if f not in apartadas]

    grupos = {}
    for f in resto:
        grupos.setdefault(tienda(f), []).append(f)
    # Primero los pedidos mas grandes; la tienda cualquiera, al final
    orden = sorted(grupos, key=lambda t: (t == GENERICA, -total(grupos[t]), t))

    comprar = resto + preguntar
    balanza = preguntar[0]
    con = total(comprar)
    sin = con - total([balanza])
    vuela = total([f for f in comprar if f["vuela"] == "si"])
    vuela_todo = total([f for f in filas if f["vuela"] == "si"])
    estimados = total([f for f in comprar if estimado(f)])
    tiendas = [t for t in orden if t != GENERICA]

    def saldo(gasto):
        return f"sobran {eur(LIMITE - gasto)}" if gasto <= LIMITE else f"**faltan {eur(gasto - LIMITE)}**"

    s = ["# Lista de la compra del CanSat",
         "",
         "> Archivo generado por `tools/lista_de_compra.py` a partir de [`lista-de-materiales.csv`](lista-de-materiales.csv). "
         "No lo edites a mano: cambia el CSV y ejecuta `python tools/lista_de_compra.py`. "
         "Precios consultados el 17 y el 18 de diciembre de 2026. Todo el detalle está en la "
         "[lista de materiales](lista-de-materiales.md).",
         "",
         "## Resumen",
         "",
         "| Concepto | Total |",
         "|---|---:|",
         f"| **Hay que comprar, con la balanza de {eur(total([balanza]))}** | **{eur(con)}** |",
         f"| **Hay que comprar, sin esa balanza** | **{eur(sin)}** |",
         f"| De lo que hay que comprar, vuela | {eur(vuela)} |",
         f"| Lo que vuela en total (con lo que ya tenemos) | {eur(vuela_todo)} |",
         f"| Queda hasta los {eur(LIMITE)} de lo que vuela (regla R14) | {eur(LIMITE - vuela_todo)} |",
         "",
         f"- La regla R14 **solo cuenta lo que vuela**: la balanza, la estación de tierra y el taller no entran.",
         f"- Si {eur(LIMITE)} fueran **todo el dinero del equipo**: comprando la balanza de {eur(total([balanza]))}, "
         f"{saldo(con)}; sin comprarla, {saldo(sin)}.",
         "",
         "**Ojo antes de fiarse de las cifras:**",
         "",
         "- Los **envíos no están incluidos** (ni el IVA de importación de lo que viene de EE. UU.).",
         f"- **{eur(estimados)} son precios estimados** (marcados con *est.*): un valor razonable, no la oferta de una tienda.",
         "- El **GPS BN-220 figuraba agotado** en su tienda.",
         "- Las tablas piden las unidades justas. El CSV casi nunca dice de cuántas unidades es el paquete; si una tienda "
         "solo vende bolsas de resistencias o condensadores, el precio cambiará.",
         "",
         "## Antes de comprar: preguntar en el instituto",
         "",
         "**Balanza de 0,001 g.** Hace falta porque el empuje es de unos 0,12 g y la hipótesis predice un cambio del 9-10 %, "
         "unos 0,012 g.",
         "Con una balanza de 0,01 g ese cambio sería un solo paso de la pantalla: no se podría medir.",
         "",
         "1. **Primera opción:** pedirla prestada en el laboratorio de Química (0 €).",
         "2. Si no hay, una balanza de joyería de 0,001 g (unos 30-60 €, **precio supuesto**). Hay que comprobarla con pesas "
         "de calibración y mirar que aguante el peso de la cabeza del propulsor con su soporte.",
         f"3. O la de la lista de materiales ({eur(total([balanza]))}, precio indicativo).",
         "",
         "La balanza para el CanSat entero y el cargador de 18650 puede que también los tengan ya.",
         ""]
    s += tabla(preguntar)
    s += ["", f"Subtotal: **{eur(total(preguntar))}** (sin la balanza de 0,001 g: {eur(total(preguntar) - total([balanza]))})",
          "",
          "## Pedidos por tienda",
          "",
          f"{len(resto)} líneas en {len(tiendas)} tiendas, más las de «{GENERICA}». Suman **{eur(total(resto))}**. "
          "En eBay cada artículo puede ser de un vendedor distinto, con su propio envío.",
          ""]
    for t in orden:
        g = grupos[t]
        s += [f"### {t}", ""]
        s += tabla(g)
        s += ["", f"Subtotal: **{eur(total(g))}** ({len(g)} {'línea' if len(g) == 1 else 'líneas'})", ""]
    for f in taller:
        s += [f"{f['referencias']} ({f['pieza'].lower()}) no se compra: se monta en el taller con el nicrom, el tubo "
              "y las varillas de nailon.", ""]
    s += ["## Ya lo tenemos (no comprar)",
          "",
          "No se paga, pero su precio de mercado **sí cuenta** en los 500 € de lo que vuela.",
          "",
          "| Referencias | Pieza y modelo | Cant. | Precio de mercado | ¿Vuela? |",
          "|---|---|---:|---:|:--:|"]
    for f in tenemos:
        s.append(f"| {f['referencias']} | {f['pieza']}. {f['modelo']} | {f['cantidad']} | "
                 f"{eur(num(f['subtotal_eur']))}{' *est.*' if estimado(f) else ''} | {'sí' if f['vuela'] == 'si' else 'no'} |")
    return "\n".join(s) + "\n"


if __name__ == "__main__":
    SALIDA.write_text(generar(), encoding="utf-8", newline="\n")
    print(f"Escrito {SALIDA.relative_to(RAIZ).as_posix()}")
