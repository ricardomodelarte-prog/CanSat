# Lista de la compra del CanSat

> Archivo generado por `tools/lista_de_compra.py` a partir de [`lista-de-materiales.csv`](lista-de-materiales.csv). No lo edites a mano: cambia el CSV y ejecuta `python tools/lista_de_compra.py`. Precios consultados el 17 y el 18 de diciembre de 2026. Todo el detalle está en la [lista de materiales](lista-de-materiales.md).

## Resumen

| Concepto | Total |
|---|---:|
| **Hay que comprar, con la balanza de 390,00 €** | **689,80 €** |
| **Hay que comprar, sin esa balanza** | **299,80 €** |
| De lo que hay que comprar, vuela | 191,36 € |
| Lo que vuela en total (con lo que ya tenemos) | 199,86 € |
| Queda hasta los 500,00 € de lo que vuela (regla R14) | 300,14 € |

- La regla R14 **solo cuenta lo que vuela**: la balanza, la estación de tierra y el taller no entran.
- Si 500,00 € fueran **todo el dinero del equipo**: comprando la balanza de 390,00 €, **faltan 189,80 €**; sin comprarla, sobran 200,20 €.

**Ojo antes de fiarse de las cifras:**

- Los **envíos no están incluidos** (ni el IVA de importación de lo que viene de EE. UU.).
- **214,25 € son precios estimados** (marcados con *est.*): un valor razonable, no la oferta de una tienda.
- El **GPS BN-220 figuraba agotado** en su tienda.
- Las tablas piden las unidades justas. El CSV casi nunca dice de cuántas unidades es el paquete; si una tienda solo vende bolsas de resistencias o condensadores, el precio cambiará.

## Antes de comprar: preguntar en el instituto

**Balanza de 0,001 g.** Hace falta porque el empuje es de unos 0,12 g y la hipótesis predice un cambio del 9-10 %, unos 0,012 g.
Con una balanza de 0,01 g ese cambio sería un solo paso de la pantalla: no se podría medir.

1. **Primera opción:** pedirla prestada en el laboratorio de Química (0 €).
2. Si no hay, una balanza de joyería de 0,001 g (unos 30-60 €, **precio supuesto**). Hay que comprobarla con pesas de calibración y mirar que aguante el peso de la cabeza del propulsor con su soporte.
3. O la de la lista de materiales (390,00 €, precio indicativo).

La balanza para el CanSat entero y el cargador de 18650 puede que también los tengan ya.

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | — | Balanza de 0,001 g. Kern PFB 200-3 (200 g, legibilidad 0,001 g) | 1 | 390,00 € | 390,00 € | no | [ver](https://es.rs-online.com/web/p/balanzas/0920138) | Solo si no la prestan. No se sabe si el precio incluye IVA |
| [ ] | — | Balanza para el CanSat entero. Balanza de al menos 500 g con 0,1 g de legibilidad | 1 | 15,00 € *est.* | 15,00 € | no | — | Al menos 500 g con 0,1 g |
| [ ] | — | Cargador de 18650. Cargador de Li-ion de 4,2 V (por ejemplo XTAR VC4) | 1 | 18,00 € *est.* | 18,00 € | no | [ver](https://satkit.com/baterias-y-cargadores/pilas-y-baterias-recargables/cargador-xtar-vc4-universal-para-bateria-li-ion) | Otro modelo vale si corta a 4,2 V |

Subtotal: **423,00 €** (sin la balanza de 0,001 g: 33,00 €)

## Pedidos por tienda

79 líneas en 18 tiendas, más las de «Tienda de electrónica cualquiera o taller». Suman **266,80 €**. En eBay cada artículo puede ser de un vendedor distinto, con su propio envío.

### Tinytronics (Países Bajos)

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | U5 | Radio LoRa 433 MHz con adaptador. Ai-Thinker Ra-02 (SX1278) + placa adaptadora de 2,54 mm | 1 | 8,50 € *est.* | 8,50 € | sí | [ver](https://www.tinytronics.nl/en/communication-and-signals/wireless/lora/modules/ai-thinker-ra-02-lora-module-433mhz-sx1278) | Que sea de 433 MHz. El adaptador se compra aparte (incluido en el precio: 7,00 € + 1,50 €). Comprobar envío a España |
| [ ] | U6 | Sensor de presión, temperatura y humedad. GY-BME280 de 3,3 V (chip BME280, no BMP280) | 1 | 5,50 € *est.* | 5,50 € | sí | [ver](https://www.tinytronics.nl/en/sensors/air/pressure/bme280-digital-barometer-pressure-and-humidity-sensor-module) | BME280, no BMP280: debe medir humedad. Pedir foto del chip |
| [ ] | T-U2 | Radio LoRa 433 MHz con adaptador. Ai-Thinker Ra-02 (SX1278) + adaptador de 2,54 mm | 1 | 8,50 € *est.* | 8,50 € | no | [ver](https://www.tinytronics.nl/en/communication-and-signals/wireless/lora/modules/ai-thinker-ra-02-lora-module-433mhz-sx1278) | Que sea de 433 MHz. El adaptador se compra aparte (incluido en el precio: 7,00 € + 1,50 €). Comprobar envío a España |

Subtotal: **22,50 €** (3 líneas)

### eBay.com (vendedor por decidir)

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | U10 | Generador ionizador de 12 V. Módulo negativo de 12 V, salida continua de -6 a -8 kV, unos 42 x 25 x 21 mm | 1 | 10,00 € *est.* | 10,00 € | sí | [ver](https://www.ebay.com/itm/174295959825) | **Pedir ficha y medidas antes de pagar:** 12 V, continua negativa de -6 a -8 kV, unos 42 x 25 x 21 mm. No el de 3,7 V y 400 kV |
| [ ] | — | Generador ionizador de repuesto. El mismo modelo que U10 | 1 | 10,00 € *est.* | 10,00 € | no | [ver](https://www.ebay.com/itm/174295959825) | El mismo modelo que U10, con las mismas comprobaciones |

Subtotal: **20,00 €** (2 líneas)

### LDLC España

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | — | Filamento PLA de 1,75 mm. ECOFIL3D PLA Eco, 1 kg | 1 | 14,95 € | 14,95 € | sí | [ver](https://www.ldlc.com/es-es/ficha/PB00674832.html) | Bobina de 1 kg |

Subtotal: **14,95 €** (1 línea)

### DigiKey

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | R30, R31 | Resistencia de 1 GOhm y 10 kV. Ohmite Slim-Mox SM104031007FE | 2 | 4,97 € | 9,94 € | sí | [ver](https://www.digikey.es/en/products/detail/ohmite/SM104031007FE/824190) | Este modelo exacto (10 kV cada una). Comprobar existencias |
| [ ] | Q1, Q2 | Transistor MOSFET de canal P. IRF9540N (TO-220, 100 V, 23 A) | 2 | 2,00 € *est.* | 4,00 € | sí | [ver](https://www.digikey.com/en/products/detail/infineon-technologies/IRF9540NPBF/812088) | Canal P y de patillas (el IRF540N no vale). También en Farnell |
| [ ] | F1 | Fusible rearmable de 1,85 A. Bourns MF-R185 (30 V) | 1 | 0,45 € *est.* | 0,45 € | sí | [ver](https://www.digikey.com/en/products/detail/bourns-inc/MF-R185/259973) | Comprobar el precio |
| [ ] | F2 | Fusible rearmable de 0,5 A. Bourns MF-R050 (60 V) | 1 | 0,45 € *est.* | 0,45 € | sí | [ver](https://www.digikey.ca/en/products/detail/bourns-inc/MF-R050/259965) | Comprobar el precio |

Subtotal: **14,84 €** (4 líneas)

### Maxterdrone (UE)

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | U9 | Receptor GPS. Beitian BN-220 (22 x 20 x 6 mm, 5,3 g) | 1 | 13,18 € | 13,18 € | sí | [ver](https://maxterdrone.com/en/gps-modules/1195-beitian-bn-220-gps.html) | **Figuraba agotado.** No el BN-220T, ni el Dual (con brújula), ni el GY-NEO6MV2. Pedir la hoja de datos |

Subtotal: **13,18 €** (1 línea)

### MediaMarkt España

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | — | Tarjeta microSD de 16 GB. SanDisk Ultra 16 GB clase 10 | 1 | 11,38 € | 11,38 € | sí | [ver](https://www.mediamarkt.es/es/product/_tarjeta-microsd-sandisk-ultra-16-gb-clase-10-1393646.html) | Vale cualquiera de 4 a 32 GB en FAT32. No había entrega a domicilio |

Subtotal: **11,38 €** (1 línea)

### eBay.de (vendedor por decidir)

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | U1 | Placa de protección 1S. BMS 1S 3 A (DW01A + FS8205A), 4 pads B+ B- P+ P- | 1 | 1,50 € *est.* | 1,50 € | sí | [ver](https://www.ebay.de/itm/183476206742) | Solo protección (B+ B- P+ P-), no un cargador TP4056 |
| [ ] | U7 | Conversor analógico-digital de 16 bits. Módulo ADS1115 (dirección 0x48) | 1 | 5,67 € | 5,67 € | sí | [ver](https://www.ebay.de/itm/152112163459) | Comprobar que sea ADS1115 y no ADS1015, y que envíen a España |
| [ ] | U3 | Elevador ajustable (para 12 V). Módulo MT3608 de 2 A | 1 | 3,50 € *est.* | 3,50 € | sí | [ver](https://www.ebay.de/itm/222616451243) | Un resultado daba unos 7 € el paquete de 2. Ajustar a 12,0 V antes de conectar el generador |

Subtotal: **10,67 €** (3 líneas)

### Nona Source (Italia)

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | — | Tela ripstop de nailon. Ripstop de poliamida de 40 g/m2, 1 m de largo por 135 cm de ancho | 1 | 8,50 € | 8,50 € | sí | [ver](https://www.nona-source.com/products/t22b03193) | Unos 40 g/m² |

Subtotal: **8,50 €** (1 línea)

### eBay.es (tienda del resultado)

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | T-U1 | Placa ESP32 de 30 pines. ESP32 DevKit V1 de 30 pines | 1 | 8,50 € *est.* | 8,50 € | no | [ver](https://www.ebay.es/str/eiotde) | De 30 pines; las de 38 no valen |

Subtotal: **8,50 €** (1 línea)

### Pololu (EE. UU.)

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | U2 | Elevador de 5 V. Pololu U3V16F5 (artículo 4941) | 1 | 6,85 € | 6,85 € | sí | [ver](https://www.pololu.com/product/4941) | Artículo 4941 (5 V fijos). Sumar envío e IVA de importación, o buscar distribuidor europeo |

Subtotal: **6,85 €** (1 línea)

### nkon (Países Bajos)

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | BT1 | Celda Li-ion 18650. Samsung INR18650-30Q 3000 mAh, plana, sin protección | 1 | 3,29 € | 3,29 € | sí | [ver](https://www.nkon.nl/en/rechargeable/li-ion/18650-size/samsung-inr-18650-30q-3000mah.html) | Sin circuito de protección (la protegida no cabe). Nada de LiPo. Comprobar envío a España y pedir la hoja de datos de Samsung SDI |
| [ ] | — | Celda 18650 de repuesto. Samsung INR18650-30Q | 1 | 3,29 € | 3,29 € | no | [ver](https://www.nkon.nl/en/rechargeable/li-ion/18650-size/samsung-inr-18650-30q-3000mah.html) | Igual que BT1 |

Subtotal: **6,58 €** (2 líneas)

### RobotShop

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | — | Cinta de cobre. Cinta de cobre adhesiva conductora de 5 a 10 mm | 1 | 6,00 € *est.* | 6,00 € | sí | [ver](https://www.robotshop.com/es/products/cinta-de-cobre-de-5-mm-50) | Adhesiva y conductora, de 5 a 10 mm. El enlace es de un rollo de unos 15 m sin precio a la vista |

Subtotal: **6,00 €** (1 línea)

### WiMo (Alemania)

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | — | Yagi: cable coaxial. RG-316/U de 50 ohmios, 2 m | 2 | 2,75 € | 5,50 € | no | [ver](https://www.wimo.com/es/rg-316u-black) | El precio es por metro (2 m). Figuraba no disponible; vale RG-174 |

Subtotal: **5,50 €** (1 línea)

### Adafruit (EE. UU.)

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | U8 | Lector de tarjeta microSD de 3,3 V. Adafruit 4682 (3 V, sin regulador ni adaptador de nivel) | 1 | 3,00 € | 3,00 € | sí | [ver](https://www.adafruit.com/products/4682) | De 3 V, sin regulador de 5 V. Sumar envío e IVA de importación (hay alternativa en Electrokit, en la UE) |

Subtotal: **3,00 €** (1 línea)

### Farnell (Italia)

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | R33, R34, R35 | Resistencia de 330 kOhm y 3,5 kV. Vishay VR37000003303JA100 (0,5 W, 5 %) | 3 | 0,60 € *est.* | 1,80 € | sí | [ver](https://it.farnell.com/en-IT/vishay/vr37000003303ja100/res-330kohm-0-5w-metal-film-axial/dp/3975759) | Las VR37 de 3,5 kV; una de 0,25 W normal no vale |

Subtotal: **1,80 €** (1 línea)

### TME

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | Q3, Q4, Q5 | Transistor NPN. BC547B (TO-92) | 3 | 0,10 € *est.* | 0,30 € | sí | [ver](https://www.tme.eu/en/details/bc547b-ons/npn-tht-transistors/onsemi/bc547b/) | Comprobar el precio (la ficha no se pudo abrir) |
| [ ] | D1 | Diodo Schottky. 1N5817 (DO-41) | 1 | 0,12 € *est.* | 0,12 € | sí | [ver](https://www.tme.eu/en/details/1n5817-st/tht-schottky-diodes/stmicroelectronics/1n5817/) | Comprobar el precio (la ficha no se pudo abrir) |
| [ ] | D5, D6, D8, D9 | Diodo de señal. 1N4148 (DO-35) | 4 | 0,04 € *est.* | 0,16 € | sí | [ver](https://www.tme.eu/en/details/1n4148-dio/tht-universal-diodes/diotec-semiconductor/1n4148/) | Comprobar el precio (la ficha no se pudo abrir) |

Subtotal: **0,58 €** (3 líneas)

### Bürklin (Alemania)

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | D4 | Supresor de picos unidireccional. P6KE15A (Littelfuse) | 1 | 0,50 € *est.* | 0,50 € | sí | [ver](https://www.buerklin.com/en/p/littelfuse/tvs-diodes/p6ke15a/24S4969) | La A (unidireccional) |

Subtotal: **0,50 €** (1 línea)

### LCSC

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | D7 | Supresor de picos bidireccional. P6KE18CA (Littelfuse) | 1 | 0,45 € *est.* | 0,45 € | sí | [ver](https://www.lcsc.com/product-detail/C151209.html) | La CA (bidireccional) |

Subtotal: **0,45 €** (1 línea)

### Tienda de electrónica cualquiera o taller

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | AE1 | Hilo de antena de 165 mm. Cable flexible de silicona de 0,5 mm2 aprox. | 1 | 0,20 € *est.* | 0,20 € | sí | — | Sirve un trozo de cable de la caja |
| [ ] | BZ1 | Zumbador activo de 5 V. Zumbador activo de 12 mm, 5 V | 1 | 0,90 € *est.* | 0,90 € | sí | — | Que sea ACTIVO |
| [ ] | — | Hilo de nicrom de 0,05 mm. Ni80Cr20 desnudo, 0,05 mm (AWG 43-44) | 1 | 8,00 € *est.* | 8,00 € | sí | [ver](https://www.advent-rm.com/en-GB/Products/Alloys/Nickel-Chromium/Form/Wire/Line/NI6530) | 0,05 mm y DESNUDO, bastan unos 130 mm: buscar bobina pequeña. El enlace es solo de referencia (25 m por unos 117 €) |
| [ ] | — | Tubo de aluminio de 4 mm para el anillo. Tubo de aluminio de 4 mm exterior y 0,5 mm de pared, 1 m | 1 | 3,00 € *est.* | 3,00 € | sí | — | 4 mm de diámetro exterior y tubo, no varilla maciza. No se encontró esa medida |
| [ ] | — | Varilla roscada M3 de nailon. Varilla M3 de nailon (poliamida), 1 m | 1 | 3,00 € *est.* | 3,00 € | sí | — | No se encontró de 1 m |
| [ ] | — | Cable de alta tensión. Cable de 15 kV o más de aislamiento (silicona o similar), 1 m | 1 | 4,00 € *est.* | 4,00 € | sí | — | Aislamiento de 15 kV o más: el de silicona normal (500 V) no vale |
| [ ] | — | Funda para el cable de alta tensión. Funda de silicona o termorretráctil de pared gruesa, 1 m | 1 | 3,00 € *est.* | 3,00 € | sí | — | De pared gruesa (doble aislamiento) |
| [ ] | D2 | LED rojo de 3 o 5 mm. LED rojo ARMADO | 1 | 0,08 € *est.* | 0,08 € | sí | — | — |
| [ ] | D3 | LED ámbar de 3 o 5 mm. LED ámbar GENERADOR | 1 | 0,08 € *est.* | 0,08 € | sí | — | — |
| [ ] | D10 | LED verde de 3 o 5 mm. LED verde estado | 1 | 0,08 € *est.* | 0,08 € | sí | — | — |
| [ ] | FB1, FB2 | Perla de ferrita. Ferrita con patillas, unos 100 ohmios a 100 MHz | 2 | 0,20 € *est.* | 0,40 € | sí | — | — |
| [ ] | R1, R2, R5, R6, R16 | Resistencia de 100 kOhm. Resistencia de patillas 0,25 W | 5 | 0,05 € *est.* | 0,25 € | sí | — | — |
| [ ] | R3, R18, R19, R25, R26 | Resistencia de 1 kOhm. Resistencia de patillas 0,25 W | 5 | 0,05 € *est.* | 0,25 € | sí | — | — |
| [ ] | R4, R9, R10, R13, R22 | Resistencia de 10 kOhm. Resistencia de patillas 0,25 W | 5 | 0,05 € *est.* | 0,25 € | sí | — | — |
| [ ] | R7, R8, R11, R14, R21, R29 | Resistencia de 4,7 kOhm. Resistencia de patillas 0,25 W | 6 | 0,05 € *est.* | 0,30 € | sí | — | — |
| [ ] | R12, R15 | Resistencia de 47 kOhm. Resistencia de patillas 0,25 W | 2 | 0,05 € *est.* | 0,10 € | sí | — | — |
| [ ] | R17 | Resistencia de 22 kOhm. Resistencia de patillas 0,25 W | 1 | 0,05 € *est.* | 0,05 € | sí | — | — |
| [ ] | R28 | Resistencia de 330 Ohm. Resistencia de patillas 0,25 W | 1 | 0,05 € *est.* | 0,05 € | sí | — | — |
| [ ] | R20, R23, R24 | Resistencia de 1 kOhm con tolerancia 0,1 %. Resistencia de patillas 0,25 W | 3 | 0,60 € *est.* | 1,80 € | sí | — | 0,1 %: no cambiar por 1 % |
| [ ] | R32 | Resistencia de 100 kOhm con tolerancia 0,1 %. Resistencia de patillas 0,25 W | 1 | 0,60 € *est.* | 0,60 € | sí | — | 0,1 %: no cambiar por 1 % |
| [ ] | C1, C3, C15 | Condensador electrolítico de 100 uF y 16 V. De patillas, paso de 2,54 o 5 mm | 3 | 0,12 € *est.* | 0,36 € | sí | — | — |
| [ ] | C16 | Condensador electrolítico de 100 uF y 25 V. De patillas, paso de 2,54 o 5 mm | 1 | 0,15 € *est.* | 0,15 € | sí | — | — |
| [ ] | C7, C9, C13 | Condensador electrolítico de 47 uF y 16 V. De patillas, paso de 2,54 o 5 mm | 3 | 0,10 € *est.* | 0,30 € | sí | — | — |
| [ ] | C19 | Condensador electrolítico de 10 uF y 16 V. De patillas, paso de 2,54 o 5 mm | 1 | 0,10 € *est.* | 0,10 € | sí | — | — |
| [ ] | C2, C4, C5, C6, C8, C10, C11, C12, C14, C20, C23, C24 | Condensador cerámico de 100 nF. De patillas, paso de 2,54 o 5 mm | 12 | 0,05 € *est.* | 0,60 € | sí | — | — |
| [ ] | C17, C18 | Condensador cerámico de 100 nF y 50 V. De patillas, paso de 2,54 o 5 mm | 2 | 0,06 € *est.* | 0,12 € | sí | — | — |
| [ ] | C21 | Condensador de 1 uF (cerámico X7R o de película). De patillas, paso de 2,54 o 5 mm | 1 | 0,10 € *est.* | 0,10 € | sí | — | — |
| [ ] | C22 | Condensador cerámico de 10 nF. De patillas, paso de 2,54 o 5 mm | 1 | 0,05 € *est.* | 0,05 € | sí | — | — |
| [ ] | S1, S2 | Interruptor deslizante. Interruptor deslizante SPDT de panel o placa | 2 | 0,60 € *est.* | 1,20 € | sí | — | SPDT |
| [ ] | J1 | Tapón de armado. Cabecera de 2 pines con puente (jumper) | 1 | 0,50 € *est.* | 0,50 € | sí | — | Que se quite fácil y se vea |
| [ ] | — | Placas perforadas. Placa perforada de 2,54 mm, FR4 (se usan dos, 48 cm2 en total) | 1 | 3,00 € *est.* | 3,00 € | sí | — | — |
| [ ] | — | Cables de baja tensión. Cable de silicona de 26 AWG de varios colores | 1 | 6,00 € *est.* | 6,00 € | sí | — | — |
| [ ] | — | Cable de la batería. Cable de silicona de 22 AWG, rojo y negro, 1 m de cada | 1 | 3,00 € *est.* | 3,00 € | sí | — | 1 m rojo y 1 m negro, de 22 AWG |
| [ ] | — | Contactos para la 18650. Par de contactos de muelle o de lámina para celda 18650, para el soporte impreso | 1 | 2,00 € *est.* | 2,00 € | sí | — | La celda no se suelda |
| [ ] | — | Tiras de pines y conectores. Tira de 40 pines macho y hembra | 1 | 3,00 € *est.* | 3,00 € | sí | — | — |
| [ ] | — | Tornillería M3. Tornillos y tuercas M3 de varias medidas | 1 | 6,00 € *est.* | 6,00 € | sí | — | — |
| [ ] | — | Varilla roscada M3 de acero. Varilla M3 de acero, 1 m (se cortan 2 trozos) con tuercas | 1 | 3,00 € *est.* | 3,00 € | sí | — | — |
| [ ] | — | Pegamento, barniz y bridas. Cianoacrilato, barniz y bridas pequeñas | 1 | 8,00 € *est.* | 8,00 € | sí | — | — |
| [ ] | — | Cuerda del paracaidas. Cuerda de 1,5 a 2 mm con carga de rotura de 100 N o más, 5 m | 1 | 3,00 € *est.* | 3,00 € | sí | — | Carga de rotura de 100 N o más |
| [ ] | — | Giratorio. Giratorio de pesca de 50 N o más | 1 | 2,00 € *est.* | 2,00 € | sí | — | De 50 N o más |
| [ ] | — | Mosquetón. Mosquetón pequeño con carga de 50 N o más | 1 | 2,50 € *est.* | 2,50 € | sí | — | De 50 N o más |
| [ ] | T-J1 | Conector SMA hembra. SMA hembra de placa o panel, 50 ohmios | 1 | 1,50 € *est.* | 1,50 € | no | — | — |
| [ ] | T-C1 | Condensador electrolítico de 47 uF y 16 V. De patillas | 1 | 0,10 € *est.* | 0,10 € | no | — | — |
| [ ] | T-C2 | Condensador cerámico de 100 nF. De patillas | 1 | 0,05 € *est.* | 0,05 € | no | — | — |
| [ ] | — | Yagi: conector SMA macho. SMA macho para el cable elegido | 1 | 3,00 € *est.* | 3,00 € | no | — | Que sirva para el cable comprado |
| [ ] | — | Yagi: varilla o tubo de aluminio. Aluminio de 4 a 6 mm para los 3 elementos | 1 | 5,00 € *est.* | 5,00 € | no | — | — |
| [ ] | — | Yagi: brazo (boom). Perfil de PVC, madera o aluminio de unos 400 mm | 1 | 3,00 € *est.* | 3,00 € | no | — | Unos 400 mm |
| [ ] | — | Varilla de descarga. Varilla metálica con mango aislante y cable a masa con pinza | 1 | 6,00 € *est.* | 6,00 € | no | — | Se hace en el taller |
| [ ] | — | Estaño. Estaño de 0,8 mm con fundente, 100 g | 1 | 9,00 € *est.* | 9,00 € | no | — | — |
| [ ] | — | Consumibles de taller. Fundente, trenza desoldadora, alcohol isopropílico, cinta Kapton, termorretráctil | 1 | 12,00 € *est.* | 12,00 € | no | — | — |

Subtotal: **111,02 €** (50 líneas)

X1 (propulsor: hilo y anillo) no se compra: se monta en el taller con el nicrom, el tubo y las varillas de nailon.

## Ya lo tenemos (no comprar)

No se paga, pero su precio de mercado **sí cuenta** en los 500 € de lo que vuela.

| Referencias | Pieza y modelo | Cant. | Precio de mercado | ¿Vuela? |
|---|---|---:|---:|:--:|
| U4 | Placa ESP32 de 30 pines. ESP32 DevKit V1 de 30 pines (ESP-WROOM-32) | 1 | 8,50 € *est.* | sí |
