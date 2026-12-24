"""Genera hardware/lista-de-compra.md a partir de hardware/lista-de-materiales.csv.

Uso (desde la carpeta del proyecto):
    python tools/lista_de_compra.py

Cantidades, precios, tiendas y enlaces salen solo del CSV. Aqui se decide que ya se tiene,
que hay que preguntar antes de comprar, que no se puede comprar todavia (TODAVIA_NO), lo que cuestan
los envios (ENVIOS) y la nota corta de cada pieza (NOTAS): si cambia una pieza del CSV, revisa tambien
su nota. tools/comprobar.py avisa si el .md no esta al dia.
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

# Lo urgente: se mide antes de pedir las PCB (docs/primera-compra.md)
PRIMERA = "Primera compra. "  # asi empieza la nota del CSV de esas piezas
PCB = "Dos PCB a medida"
TODAVIA_NO = {
    PCB: "Ni la v1.0 ni la v1.1. Se pide la **v1.2**, de 1,0 mm, después de medir las piezas: mejor el "
         "11 de enero, como muy tarde el **14**. Si sale mal, otra tanda como muy tarde el 28 de enero",
}
# Envio a Espana por pedido, con IVA, y de donde sale. Lo que no esta aqui queda pendiente.
ENVIOS = {
    "Opencircuit (Países Bajos)": ("12.50", "Leído el 24-12-2026"),
    "DigiKey": ("25.00", "Leído el 24-12-2026; gratis desde 75 €. No dice si lleva IVA"),
    "Reichelt (Alemania)": ("9.95", "Leído el 24-12-2026"),
    "Amazon.es": ("4.01", "Solo el del ADS1115 (SATKIT), leído el 24-12-2026. Los demás vendedores, sin mirar"),
    "Tinytronics (Países Bajos)": ("15.91", "13,15 € sin IVA, más el 21 %"),
    "JLCPCB (China)": ("30.82", "DHL rápido y aduana: 38,07 € del pedido menos 7,25 € de las placas"),
}

GENERICA = "Tienda de electrónica cualquiera o taller"
# Nombres de tienda del CSV que van en el mismo pedido
MISMA_TIENDA = {
    "DigiKey España": "DigiKey",
}
PREFIJO = "Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. "

# Nota corta por pieza: que comprobar al comprar. Las piezas que no estan usan la nota del CSV.
NOTAS = {
    "Celda Li-ion 18650": "Paquete de 2 celdas (16,88 €): una es BT1 y la otra el repuesto. Trae la hoja de datos de Samsung SDI. Sin protección; nada de LiPo. nkon es más barata (2,79 €) pero daba envío el 15-01-2027",
    "Placa de protección 1S": "Paquete de 5 (10,36 €). Solo protección (B+ B- P+ P-), no un cargador TP4056. Probar que corte antes de volar: una reseña dice que no cortó",
    "Placa ESP32 de 30 pines": "De 30 pines (las de 38 no valen) y con **microUSB**, no la variante USB-C. Es la segunda placa, la de tierra: se miden las dos y vuela la que coincida con la PCB",
    "Radio LoRa 433 MHz": "**Suelta, sin adaptador:** va soldada a la PCB. Tiene que llevar conector IPEX",
    "Latiguillo de la radio": "De la radio al hilo de antena. Se corta el SMA. No valen los MHF4",
    "Radio LoRa 433 MHz con adaptador": "Paquete de 2 con adaptador (21,38 €): solo para la estación de tierra. **No sirve para U5**",
    "Sensor de presión, temperatura y humedad": "BME280, no BMP280: al recibirlo, comprobar que mide humedad. Ficha leída por resumen. El envío se comparte con el MT3608",
    "Conversor analógico-digital de 16 bits": "El de **28 x 17 mm** (hay otro de 30 x 20). Comprobar que sea ADS1115 y no ADS1015. El envío suma unos 4 €",
    "Lector de tarjeta microSD de 3,3 V": "De 3 V, sin regulador de 5 V. Va en el pedido de DigiKey, para no pagar un envío a Adafruit",
    "Tarjeta microSD de 16 GB": "Vale cualquiera de 4 a 32 GB en FAT32",
    "Receptor GPS": "Es el BN-220 del diseño (UpgradeRC, el vendedor lo sirve desde su proveedor). Sustituto si no llega: Adafruit PA1010D (29,95 USD, 25,5 x 25,4 x 8,2 mm, 5,0 g): encaja sin cambiar circuito ni programa, pero pide más hueco en mecánica. Detalle en la nota del CSV",
    "Elevador de 5 V": "Artículo **4941** (5 V fijos). Es igual por fuera que el de 12 V: marcarlos al abrir la bolsa. En Pololu, 7,95 USD más envío e IVA",
    "Elevador ajustable para el ensayo P2": "**No vuela.** Es para probar el ionizador de 9 a 12 V (P2). Ajustarlo con el generador desconectado. El envío se comparte con el BME280",
    "Elevador de 12 V": "Artículo **4945** (12 V fijos: no se ajusta). Sustituye al MT3608, que no cabe",
    "Hilo de antena de 165 mm": "Sale del kit de cable de silicona (sin coste aparte)",
    "Zumbador activo de 5 V": "Es ACTIVO (no necesita circuito de control)",
    "Generador ionizador de 12 V": "**Sin hoja de datos del fabricante: probarlo en P2 antes de fiarse.** 12 V, continua negativa de -6 a -8 kV, 42 x 25 x 21 mm. No el de 3,7 V y 400 kV",
    "Conector del generador (J2)": "Hembra en una punta y macho en la otra: se corta por la mitad. No valen los de dos puntas iguales. Está en el mismo envío de DigiKey",
    "Generador ionizador de repuesto": "El mismo modelo que U10, con las mismas comprobaciones",
    "Resistencia de 1 GOhm y 10 kV": "Este modelo exacto (10 kV cada una). Plazo de 12 semanas si se agotan las existencias",
    "Resistencia de 330 kOhm y 3,5 kV": "Las VR37 de 3,5 kV; una de 0,25 W normal no vale",
    "Hilo de nicrom de 0,05 mm": "Bobina de 10 m (bastan unos 130 mm). Comprobar que sea DESNUDO: la ficha no lo dice",
    "Tubo de aluminio de 4 mm para el anillo": "Pared de 1 mm (no existe de 0,5 mm): mismo diámetro exterior, el anillo pesa 1,5 g más",
    "Varilla roscada M3 de nailon": "**Enlace sin comprobar** (eBay no abrió): sale de un resultado de búsqueda y el precio es una estimación",
    "Cable de alta tensión": "20 kV según el vendedor (sin hoja de datos). Envía desde Alemania. El de silicona normal (500 V) no vale",
    "Funda para el cable de alta tensión": "**Sin enlace:** ninguna funda con tensión de ensayo apta para un cable de 4 mm. De pared gruesa (doble aislamiento); alternativa: otro trozo del cable de 20 kV",
    "Cinta Kapton": "Va en el mismo pedido que la primera compra de DigiKey: 10 mm x 30 m",
    "Terminal de anillo M3": "Para W50 y W51. Se **suelda**: el cable de 30 AWG es demasiado fino para apretarlo",
    "Fijador de roscas desmontable": "El **azul** (243), no el rojo. En una ferretería se ahorra el envío (6,92 €)",
    "Cinta de cobre": "10 mm x 20 m, adhesiva y conductora. No se comprobó el botón de compra",
    "Transistor MOSFET de canal P": "**IRFU9024N**, de patillas; el IRFR9024N es para soldar en superficie y no vale. Canal P. Sustituye al IRF9540N, que no cabe",
    "Supresor de picos unidireccional": "La A (unidireccional)",
    "Supresor de picos bidireccional": "La CA (bidireccional). En Reichelt estaba agotado hasta el 9-1-2027",
    "Perla de ferrita": "90 ohmios a 100 MHz (el diseño pide unos 100)",
    "Resistencia de 1 kOhm con tolerancia 0,1 %": "0,1 %: no cambiar por 1 %",
    "Resistencia de 100 kOhm con tolerancia 0,1 %": "0,1 %: no cambiar por 1 %",
    "Interruptor deslizante": "SPDT. Mide 10 x 6 mm (el modelo 3D usa 9 x 4)",
    "Tapón de armado": "Solo el puente; los 2 pines salen de la tira de pines. Que se quite fácil y se vea",
    "Dos PCB a medida": "Es el pedido mínimo; las dos que vuelan cuestan 1,45 €",
    "Cables de baja tensión": "Un color de cada: Adafruit 2001 a 2006. Falta sumar el envío",
    "Cable de la batería": "Kit de 22 AWG: solo hacen falta unos centímetros de rojo y negro, y la antena. Un trozo suelto de silicona sale más barato",
    "Contacto positivo de la 18650": "Keystone **209**, de lámina",
    "Contacto negativo de la 18650": "Níquel **puro**, no acero niquelado. Envío a España sin comprobar",
    "Enchufe del hilo": "**Sin enlace.** Pines torneados, no los cuadrados normales",
    "Tiras de pines y conectores": "2 macho (SL 1X36G) y 2 hembra (BL 1X20G); el enlace es el macho",
    "Tornillería M3": "Solo se usan 2 tornillos M3 x 8 avellanados y 6 tuercas: comprobar que el kit los trae. En una ferretería, mucho más barato",
    "Filamento PLA de 1,75 mm": "Bobina de 1 kg. El enlace anterior (LDLC) ya no está a la venta",
    "Varilla roscada M3 de acero": "Enlace de ejemplo: acero zincado, 1 m; se cortan 2 trozos de 118,8 mm. Envío a España sin comprobar; en ferretería cuesta lo mismo",
    "Tuercas de ojo M3": "Dos. De ellas tira el paracaídas. Falta ver el envío y la aduana del Reino Unido",
    "Silicona neutra": "**Neutra**, no ácida (la ácida ataca el cobre)",
    "Pegamento, barniz y bridas": "El enlace es el barniz; pegamento y bridas, en la nota del CSV (también en Reichelt)",
    "Tela ripstop de nailon": "Nailon 40D de 48 g/m² (el valor de masa.csv), 14 piezas de 155 x 91 cm: basta una. No se comprobó el botón de compra",
    "Cuerda del paracaidas": "Paracord de 90 kg de rotura (dato del vendedor), 30 m. No se comprobó el botón de compra",
    "Giratorio": "Son 50 unidades; la talla 8 aguanta unos 107 N (dato del vendedor). Mirar el precio de la talla elegida",
    "Mosquetón": "25 kg de carga (dato del vendedor)",
    "Yagi: cable coaxial": "Un anillo de 5 m (sobran unos 3 m); sustituye al RG-316 de WiMo, no disponible",
    "Yagi: conector SMA macho": "De ENGARZAR: hace falta crimpadora",
    "Yagi: varilla o tubo de aluminio": "**Enlace sin comprobar** (Leroy Merlin dio 403) y sin precio visto: vale cualquier varilla de 4 mm de ferretería",
    "Yagi: brazo (boom)": "Se cortan unos 400 mm de un tubo de 1 m",
    "Celda 18650 de repuesto": "Es la segunda celda del paquete de 2 de BT1",
    "Cargador de 18650": "Otro modelo vale si corta a 4,2 V. El XTAR VC4 de antes no estaba disponible",
    "Balanza para el CanSat entero": "Al menos 500 g con 0,1 g",
    "Balanza de 0,001 g": "Solo si no la prestan. Sin comprobar: la ficha de RS no abrió y no se sabe si el precio incluye IVA",
    "Varilla de descarga": "Se hace en el taller; el precio es una estimación",
    "Estaño": "Caro para 100 g: vale cualquier estaño de 0,8 mm con fundente",
    "Consumibles de taller": "Solo la trenza y el termorretráctil tienen enlace (en la nota del CSV); fundente y alcohol, no",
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
        return ("**1.ª compra.** " if f["nota"].startswith(PRIMERA) else "") + NOTAS[f["pieza"]]
    t = f["nota"].replace("precio estimado.", "").replace("Sin enlace.", "").replace(PREFIJO, "").replace(PRIMERA, "**1.ª compra.** ").strip()
    return "" if t == "Disponible." else t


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
    esperar = [f for f in filas if f["pieza"] in TODAVIA_NO]
    primera = [f for f in filas if f["nota"].startswith(PRIMERA)]
    if {f["pieza"] for f in esperar} != set(TODAVIA_NO) or not primera:
        raise ValueError("En el CSV falta (o se repite) una pieza de TODAVIA_NO, o no hay primera compra")
    taller = [f for f in filas if f["tienda"] in NO_SE_COMPRA and num(f["subtotal_eur"]) == 0]
    apartadas = tenemos + preguntar + taller + esperar
    resto = [f for f in filas if f not in apartadas]

    grupos = {}
    for f in resto:
        grupos.setdefault(tienda(f), []).append(f)
    # Primero los pedidos mas grandes; la tienda cualquiera, al final
    orden = sorted(grupos, key=lambda t: (t == GENERICA, -total(grupos[t]), t))

    comprar = resto + preguntar + esperar
    balanza = preguntar[0]
    con = total(comprar)
    sin = con - total([balanza])
    vuela_todo = total([f for f in filas if f["vuela"] == "si"])
    estimados = total([f for f in comprar if estimado(f)])
    tiendas = [t for t in orden if t != GENERICA]
    sin_enlace = [f for f in filas if not f["enlace"] and f["subtotal_eur"] != "0,00"]
    sin_texto = ", ".join(f["referencias"] or f["pieza"] for f in sin_enlace)

    con_pedido = [t for t in orden if t != GENERICA] + [tienda(f) for f in esperar]
    sin_envio = sorted({t for t in con_pedido if t not in ENVIOS})
    if not set(ENVIOS) <= set(con_pedido):
        raise ValueError("Hay una tienda en ENVIOS a la que ya no se le pide nada")
    envio = sum(Decimal(e) for e, _ in ENVIOS.values())

    def por_grupo(g):
        return total([f for f in filas if f["grupo"] == g])

    def saldo(gasto):
        return f"sobran {eur(LIMITE - gasto)}" if gasto <= LIMITE else f"**faltan {eur(gasto - LIMITE)}**"

    s = ["# Lista de la compra del CanSat",
         "",
         "> Archivo generado por `tools/lista_de_compra.py` a partir de [`lista-de-materiales.csv`](lista-de-materiales.csv). "
         "No lo edites a mano: cambia el CSV y ejecuta `python tools/lista_de_compra.py`. "
         "Precios con IVA leídos el 23 y el 24 de diciembre de 2026 (salvo los marcados *est.* y la balanza de 0,001 g). Todo el detalle está en la "
         "[lista de materiales](lista-de-materiales.md).",
         "",
         "## Resumen",
         "",
         "Cinco cuentas que no hay que mezclar. Solo la primera tiene límite:",
         "",
         "| Cuenta | Total | ¿Cuenta para los 500 €? |",
         "|---|---:|---|",
         f"| **1. Lo que vuela** (con lo que ya tenemos) | **{eur(vuela_todo)}** | **Sí.** Quedan {eur(LIMITE - vuela_todo)} |",
         f"| 2. Estación de tierra | {eur(por_grupo('Estación de tierra'))} | No |",
         f"| 3. Repuestos y ensayos | {eur(por_grupo('Repuestos y ensayos'))} | No |",
         f"| 4. Herramientas y consumibles, con la balanza de {eur(total([balanza]))} | {eur(por_grupo('Herramientas y consumibles'))} | No |",
         f"| 5. Envíos y aduanas que hemos podido leer (faltan {len(sin_envio)} tiendas) | {eur(envio)} | No (**supuesto**) |",
         "",
         "| Dinero que hay que gastar | Total |",
         "|---|---:|",
         f"| Piezas, sin la balanza de {eur(total([balanza]))} | {eur(sin)} |",
         f"| Piezas y envíos leídos, sin esa balanza | **{eur(sin + envio)}** |",
         f"| Piezas y envíos leídos, con esa balanza | {eur(con + envio)} |",
         "",
         "- **Son cifras calculadas:** no hay nada comprado.",
         f"- Que los envíos no cuentan para los {eur(LIMITE)} lo suponemos nosotros. [PENDIENTE: preguntarlo a la organización]",
         f"- Si {eur(LIMITE)} fueran **todo el dinero del equipo**, contando los envíos leídos: sin la balanza, {saldo(sin + envio)}; "
         f"con ella, {saldo(con + envio)}.",
         "",
         "**Ojo antes de fiarse de las cifras:**",
         "",
         "- Los **precios de las piezas no llevan envío** (ni el IVA de importación de lo que viene de fuera de la UE).",
         f"- **{eur(estimados)} son precios estimados** (marcados con *est.*): un valor razonable, no la oferta de una tienda.",
         f"- **{len(sin_enlace)} de {len(filas)} líneas no tienen enlace de compra:** {sin_texto}. Los motivos están en la nota de cada línea del CSV.",
         "- El **GPS BN-220** solo se encontró en UpgradeRC (31,99 €, «In stock at supplier»): ya no hay que cambiar de modelo, pero es caro y su envío no se vio.",
         "- Varias líneas son de un paquete mayor que lo que se usa (BMS ×5, Ra-02 ×2, celdas ×2, PCB ×10, tornillería ×280, giratorios ×50, tela ×14): "
         "el precio es el del paquete.",
         "- Datos leídos por resumen de un lector de páginas (no directamente): buena parte de DigiKey y Tinytronics. Las fichas de Mouser, Farnell, RS, eBay y Leroy Merlin no se pudieron abrir.",
         "",
         "## Lo urgente: la primera compra",
         "",
         "Hay que tener estas piezas en la mano **antes** de pedir las PCB, para medirlas. "
         "**Fecha límite: domingo 27 de diciembre de 2026.** Los pasos y las medidas están en la "
         "[hoja de la primera compra](../docs/primera-compra.md).",
         "",
         "| Referencias | Pieza y modelo | Tienda | Total |",
         "|---|---|---|---:|",
         *[f"| {f['referencias'] or '—'} | {f['pieza']}. {f['modelo']} | {tienda(f)} | {eur(num(f['subtotal_eur']))} |" for f in primera],
         f"| | **Suma, sin envíos** | | **{eur(total(primera))}** |",
         "",
         "Los repuestos del transistor y los fusibles son opcionales. En las tablas de abajo, todas estas piezas van marcadas con **1.ª compra**: no las pidáis dos veces.",
         "",
         "## No comprar todavía",
         "",
         "| Referencias | Pieza y modelo | Precio previsto | Por qué |",
         "|---|---|---:|---|",
         *[f"| {f['referencias'] or '—'} | {f['pieza']}. {f['modelo']} | {eur(num(f['subtotal_eur']))} | {TODAVIA_NO[f['pieza']]} |"
           for f in esperar],
         "",
         f"Son **{eur(total(esperar))}** y ya están contados en el resumen.",
         "",
         "**No se compran placas perforadas para volar:** no caben con las medidas reales. Para probar en la mesa vale cualquiera que "
         "haya en el instituto.",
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
          f"{len(resto)} líneas en {len(tiendas)} tiendas, más las de «{GENERICA}». Suman **{eur(total(resto))}**, con la primera compra dentro. "
          "Cada tienda cobra su envío aparte.",
          ""]
    for t in orden:
        g = grupos[t]
        s += [f"### {t}", ""]
        s += tabla(g)
        s += ["", f"Subtotal: **{eur(total(g))}** ({len(g)} {'línea' if len(g) == 1 else 'líneas'})", ""]
    for f in taller:
        s += [f"{f['referencias']} ({f['pieza'].lower()}) no se compra: se monta en el taller con el nicrom, el tubo "
              "y las varillas de nailon.", ""]
    s += ["## Envíos y aduanas", "",
          "No son piezas: van aparte. Es un envío por tienda. Si a la misma tienda se le pide dos veces, se paga dos veces.", "",
          "| Tienda | Envío | De dónde sale |", "|---|---:|---|"]
    s += [f"| {t} | {eur(Decimal(e))} | {de} |" for t, (e, de) in ENVIOS.items()]
    s += [f"| **Suma** | **{eur(envio)}** | |", "",
          f"[PENDIENTE: ver el envío en el carrito de {', '.join(sin_envio)}]", "",
          "**Para ahorrar:** pedir de una vez todo lo de DigiKey y todo lo de Reichelt. La primera compra ya paga esos dos envíos. El pedido entero de DigiKey no llega a los 75 € del envío gratis: la cuenta está en la [hoja de la primera compra](../docs/primera-compra.md#lo-demás-de-digikey-en-el-mismo-pedido).", ""]
    s += ["## Ya lo tenemos (no comprar)",
          "",
          "No se paga, pero su precio de mercado **sí cuenta** en los 500 € de lo que vuela. [PENDIENTE: mirar si la placa que hay es la Joy-it]",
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
