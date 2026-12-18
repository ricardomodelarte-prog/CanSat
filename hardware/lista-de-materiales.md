# Lista de materiales del CanSat con propulsor iónico

Consulta de precios: 17 y 18 de diciembre de 2026. Datos de `hardware/lista-de-materiales.csv`, que es la fuente de todas las cifras de este documento. Las referencias salen de los esquemas (`hardware/redes_previstas.json`); las de la estación de tierra llevan el prefijo `T-`.

Para hacer los pedidos, usad la [lista de la compra](lista-de-compra.md): lo que hay que comprar, agrupado por tienda.

## Resumen

| Concepto | Total |
|---|---:|
| **Lo que vuela** (cuenta para el límite oficial, R14) | **199,86 €** |
| Estación de tierra | 35,15 € |
| Taller y repuestos (balanza, cargador, estaño, generador de repuesto...) | 463,29 € |
| Total de todo | 698,30 € |
| **Queda hasta los 500 € de lo que vuela** | **300,14 €** |

- Lo que vuela cuesta unos 200 €, muy por debajo del límite de 500 €. El ESP32 de vuelo ya lo tienen, pero está contado a su precio de mercado (8,50 €).
- **Parte estimada:** 71 de 84 líneas llevan «precio estimado» en la nota. Dentro de lo que vuela son 123,10 € (62 %); fuera de vuelo, 99,65 €. (El 18-12-2026 se añadieron el cable de 22 AWG, los contactos de la 18650 y la balanza de 500 g, que pedía la guía de montaje.) Un precio estimado es un valor razonable puesto por no haber encontrado un precio fiable, no una oferta de una tienda.
- Hay 9,85 € convertidos de dólares (Pololu y Adafruit) con 1 USD = 0,86 € (supuesto). Los envíos no están incluidos en ningún precio.
- Peor caso del nicrom: si se compra la bobina de Advent RM (unos 117 €) en vez de una bobina pequeña (8 € estimados), lo que vuela subiría a 308,86 €, todavía por debajo de 500 €.
- 48 líneas no tienen enlace (casi todas son resistencias, condensadores, cables y material de taller). No se ha puesto ningún enlace que no saliera en los resultados de búsqueda o que no se abriera.

Los decimales llevan coma. Los precios son por unidad y con IVA cuando la tienda lo decía; los subtotales son cantidad por precio.

## Tablas por grupo

### Energía

| Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | Vuela | Tienda | Nota |
|---|---|---:|---:|---:|:--:|---|---|
| BT1 | Celda Li-ion 18650. Samsung INR18650-30Q 3000 mAh, plana, sin protección | 1 | 3,29 | 3,29 | si | [nkon (Países Bajos)](https://www.nkon.nl/en/rechargeable/li-ion/18650-size/samsung-inr-18650-30q-3000mah.html) | Precio con IVA leído en un resultado de búsqueda: la ficha dio error 403 y no se pudo abrir. El resultado dice sin circuito de protección y 46 g. Comprobar envío a España. |
| U1 | Placa de protección 1S. BMS 1S 3 A (DW01A + FS8205A), 4 pads B+ B- P+ P- | 1 | 1,50 | 1,50 | si | [eBay.de (vendedor por decidir)](https://www.ebay.de/itm/183476206742) | precio estimado. Los resultados daban entre 1,5 y 3,2 EUR. La masa de 4 g incluye contactos y fusible. Que sea solo protección, no un cargador TP4056. |

Subtotal del grupo: **4,79 €**

### Módulos de vuelo

| Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | Vuela | Tienda | Nota |
|---|---|---:|---:|---:|:--:|---|---|
| U4 | Placa ESP32 de 30 pines. ESP32 DevKit V1 de 30 pines (ESP-WROOM-32) | 1 | 8,50 | 8,50 | si | [eBay.es (tienda del resultado)](https://www.ebay.es/str/eiotde) | precio estimado. Ya la tienen, se pone su precio de mercado (unos 8,3 EUR en el resultado). No valen las de 38 pines. |
| U5 | Radio LoRa 433 MHz con adaptador. Ai-Thinker Ra-02 (SX1278) + placa adaptadora de 2,54 mm | 1 | 8,50 | 8,50 | si | [Tinytronics (Países Bajos)](https://www.tinytronics.nl/en/communication-and-signals/wireless/lora/modules/ai-thinker-ra-02-lora-module-433mhz-sx1278) | precio estimado. Módulo 7,00 EUR con IVA (ficha abierta, 433 MHz, SX1278) más 1,50 EUR de adaptador estimado: la ficha dice que el adaptador NO viene incluido. La ficha no dice si envían a España. |
| U6 | Sensor de presión, temperatura y humedad. GY-BME280 de 3,3 V (chip BME280, no BMP280) | 1 | 5,50 | 5,50 | si | [Tinytronics (Países Bajos)](https://www.tinytronics.nl/en/sensors/air/pressure/bme280-digital-barometer-pressure-and-humidity-sensor-module) | precio estimado. No se pudo abrir la ficha. Un resultado avisa de que su placa lleva la serigrafía BME/BMP280 y que el chip real podría ser otro: pedir foto o comprobar el chip al recibirlo (debe medir humedad). |
| U7 | Conversor analógico-digital de 16 bits. Módulo ADS1115 (dirección 0x48) | 1 | 5,67 | 5,67 | si | [eBay.de (vendedor por decidir)](https://www.ebay.de/itm/152112163459) | Precio con IVA de un resultado de búsqueda (sin envío). No se comprobó que el vendedor envíe a España. Comprobar que el chip sea ADS1115 y no ADS1015. |
| U8 | Lector de tarjeta microSD de 3,3 V. Adafruit 4682 (3 V, sin regulador ni adaptador de nivel) | 1 | 3,00 | 3,00 | si | [Adafruit (EE. UU.)](https://www.adafruit.com/products/4682) | Convertido de USD: 3,50 USD en la ficha abierta (1 USD = 0,86 EUR, supuesto). La ficha confirma que no tiene regulador ni adaptador de nivel. Envío e IVA de importación no incluidos. Alternativa en la UE: Electrokit, 59 SEK, https://www.electrokit.com/produkt/microsd-lasare-3v-spi-sdio. La masa de 3,5 g incluye la tarjeta. |
| — | Tarjeta microSD de 16 GB. SanDisk Ultra 16 GB clase 10 | 1 | 11,38 | 11,38 | si | [MediaMarkt España](https://www.mediamarkt.es/es/product/_tarjeta-microsd-sandisk-ultra-16-gb-clase-10-1393646.html) | Precio de un resultado de búsqueda. La entrega a domicilio no estaba disponible en la consulta. Vale cualquier tarjeta de 4 a 32 GB formateada en FAT32. |
| U9 | Receptor GPS. Beitian BN-220 (22 x 20 x 6 mm, 5,3 g) | 1 | 13,18 | 13,18 | si | [Maxterdrone (UE)](https://maxterdrone.com/en/gps-modules/1195-beitian-bn-220-gps.html) | Precio con IVA de un resultado de búsqueda. La ficha dio error 503 y en el resultado figuraba agotado. Evitar el BN-220T o Dual (con brújula) y el GY-NEO6MV2 (16-22 g). |
| U2 | Elevador de 5 V. Pololu U3V16F5 (artículo 4941) | 1 | 6,85 | 6,85 | si | [Pololu (EE. UU.)](https://www.pololu.com/product/4941) | Convertido de USD: 7,95 USD en la ficha abierta (1 USD = 0,86 EUR, supuesto). La ficha da 0,4 g y 13,1 x 8,1 x 3 mm, pero no dice si envían a España. Envío e IVA de importación no incluidos. Hay distribuidores europeos. |
| U3 | Elevador ajustable (para 12 V). Módulo MT3608 de 2 A | 1 | 3,50 | 3,50 | si | [eBay.de (vendedor por decidir)](https://www.ebay.de/itm/222616451243) | precio estimado. Un resultado indicaba unos 7 EUR por 2 unidades. Hay que ajustarlo a 12,0 V con el tornillo antes de conectar el generador. |
| AE1 | Hilo de antena de 165 mm. Cable flexible de silicona de 0,5 mm2 aprox. | 1 | 0,20 | 0,20 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Un trozo de cable de la caja de cables. La masa de 3 g incluye el latiguillo. |
| BZ1 | Zumbador activo de 5 V. Zumbador activo de 12 mm, 5 V | 1 | 0,90 | 0,90 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Que sea ACTIVO (suena solo con tensión continua). La masa va dentro de la línea de interruptores. |

Subtotal del grupo: **67,18 €**

### Alta tensión y propulsor

| Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | Vuela | Tienda | Nota |
|---|---|---:|---:|---:|:--:|---|---|
| U10 | Generador ionizador de 12 V. Módulo negativo de 12 V, salida continua de -6 a -8 kV, unos 42 x 25 x 21 mm | 1 | 10,00 | 10,00 | si | [eBay.com (vendedor por decidir)](https://www.ebay.com/itm/174295959825) | precio estimado. SIN COMPROBAR: la ficha dio error 403. El resultado dice 12 V, 7,5 kV, negativo, sin ozono, no dice tamaño ni si es continua. Otro módulo de 7,5 kV (Migro en Amazon) mide unos 28 x 56 x 30 mm y NO es el de 42 x 25 x 21 mm. Pedir al vendedor la ficha. NO sirve el de 3,7 V y 400 kV (da pulsos). |
| R30, R31 | Resistencia de 1 GOhm y 10 kV. Ohmite Slim-Mox SM104031007FE | 2 | 4,97 | 9,94 | si | [DigiKey España](https://www.digikey.es/en/products/detail/ohmite/SM104031007FE/824190) | Precio de la ficha abierta (1 unidad, 1.328 en stock). La ficha de DigiKey no pone los kV, los 10 kV por unidad y el 1 GOhm +-1 % salen de la ficha de element14 y de RS en los resultados. Otra tienda la daba como descatalogada: comprobar existencias. |
| R33, R34, R35 | Resistencia de 330 kOhm y 3,5 kV. Vishay VR37000003303JA100 (0,5 W, 5 %) | 3 | 0,60 | 1,80 | si | [Farnell (Italia)](https://it.farnell.com/en-IT/vishay/vr37000003303ja100/res-330kohm-0-5w-metal-film-axial/dp/3975759) | precio estimado. La ficha de Farnell no cargó, el resultado decía 434 en stock y los 3,5 kV salen del resultado de element14. Sin precio fiable: en RS (Reino Unido) cuesta unos 0,11 GBP por 1.000 unidades. |
| X1 | Propulsor: hilo y anillo. Se monta en el taller con las tres líneas siguientes | 1 | 0,00 | 0,00 | si | Hecho en el taller | Sin coste propio: el coste está en el nicrom, el tubo y las varillas de nailon. La masa de 6 g incluye el anillo, el hilo y las varillas de nailon. |
| — | Hilo de nicrom de 0,05 mm. Ni80Cr20 desnudo, 0,05 mm (AWG 43-44) | 1 | 8,00 | 8,00 | si | [Advent RM (solo como referencia)](https://www.advent-rm.com/en-GB/Products/Alloys/Nickel-Chromium/Form/Wire/Line/NI6530) | precio estimado. Advent RM lo vende en 0,05 mm, pero a 136 USD los 25 m (unos 117 EUR): solo es fiable como prueba de que existe. Se necesitan unos 130 mm, buscar una bobina pequeña. Que sea DESNUDO (el NI6535 lleva barniz). En eBay empezaba en 0,06 mm: no vale. |
| — | Tubo de aluminio de 4 mm para el anillo. Tubo de aluminio de 4 mm exterior y 0,5 mm de pared, 1 m | 1 | 3,00 | 3,00 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. No se encontro esa medida exacta. Lo más cercano era 5,3 x 0,75 mm (Advent AL7013) y 6 x 1 mm (Obramat): no sirven sin cambiar el diseño. Sin enlace. |
| — | Varilla roscada M3 de nailon. Varilla M3 de nailon (poliamida), 1 m | 1 | 3,00 | 3,00 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. No se encontro ninguna varilla M3 de nailon de 1 m (solo M8 y separadores cortos). Sin enlace. |
| — | Cable de alta tensión. Cable de 15 kV o más de aislamiento (silicona o similar), 1 m | 1 | 4,00 | 4,00 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. No se encontro cable de 15-20 kV de venta suelta, los de silicona normales son de 500 V. La masa de 3,5 g incluye las resistencias. Sin enlace. |
| — | Funda para el cable de alta tensión. Funda de silicona o termorretráctil de pared gruesa, 1 m | 1 | 3,00 | 3,00 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Doble aislamiento exigido en la hoja 4 del esquema. Sin enlace. |
| — | Cinta de cobre. Cinta de cobre adhesiva conductora de 5 a 10 mm | 1 | 6,00 | 6,00 | si | [RobotShop](https://www.robotshop.com/es/products/cinta-de-cobre-de-5-mm-50) | precio estimado. El enlace es de una cinta de 5 mm y unos 15 m cuyo precio no aparecía. La masa de 4 g incluye el aislante. |

Subtotal del grupo: **48,74 €**

### Semiconductores y protección

| Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | Vuela | Tienda | Nota |
|---|---|---:|---:|---:|:--:|---|---|
| Q1, Q2 | Transistor MOSFET de canal P. IRF9540N (TO-220, 100 V, 23 A) | 2 | 2,00 | 4,00 | si | [Farnell / DigiKey](https://www.digikey.com/en/products/detail/infineon-technologies/IRF9540NPBF/812088) | precio estimado. Los resultados daban entre 1,2 y 2,5 en distintas monedas. Canal P y patillas, no SMD. |
| Q3, Q4, Q5 | Transistor NPN. BC547B (TO-92) | 3 | 0,10 | 0,30 | si | [TME](https://www.tme.eu/en/details/bc547b-ons/npn-tht-transistors/onsemi/bc547b/) | precio estimado. La ficha de TME dio error 403. |
| D1 | Diodo Schottky. 1N5817 (DO-41) | 1 | 0,12 | 0,12 | si | [TME](https://www.tme.eu/en/details/1n5817-st/tht-schottky-diodes/stmicroelectronics/1n5817/) | precio estimado. La ficha de TME dio error 403. |
| D5, D6, D8, D9 | Diodo de señal. 1N4148 (DO-35) | 4 | 0,04 | 0,16 | si | [TME](https://www.tme.eu/en/details/1n4148-dio/tht-universal-diodes/diotec-semiconductor/1n4148/) | precio estimado. La ficha de TME dio error 403. |
| D4 | Supresor de picos unidireccional. P6KE15A (Littelfuse) | 1 | 0,50 | 0,50 | si | [Bürklin (Alemania)](https://www.buerklin.com/en/p/littelfuse/tvs-diodes/p6ke15a/24S4969) | precio estimado. Un resultado daba 0,47 USD en Mouser. Es la A (unidireccional). |
| D7 | Supresor de picos bidireccional. P6KE18CA (Littelfuse) | 1 | 0,45 | 0,45 | si | [LCSC](https://www.lcsc.com/product-detail/C151209.html) | precio estimado. Es la CA (bidireccional), no la A. |
| D2 | LED rojo de 3 o 5 mm. LED rojo ARMADO | 1 | 0,08 | 0,08 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |
| D3 | LED ámbar de 3 o 5 mm. LED ámbar GENERADOR | 1 | 0,08 | 0,08 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |
| D10 | LED verde de 3 o 5 mm. LED verde estado | 1 | 0,08 | 0,08 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |
| F1 | Fusible rearmable de 1,85 A. Bourns MF-R185 (30 V) | 1 | 0,45 | 0,45 | si | [DigiKey](https://www.digikey.com/en/products/detail/bourns-inc/MF-R185/259973) | precio estimado. Un resultado daba 0,52 USD por unidad. |
| F2 | Fusible rearmable de 0,5 A. Bourns MF-R050 (60 V) | 1 | 0,45 | 0,45 | si | [DigiKey](https://www.digikey.ca/en/products/detail/bourns-inc/MF-R050/259965) | precio estimado. Sin precio en el resultado. |
| FB1, FB2 | Perla de ferrita. Ferrita con patillas, unos 100 ohmios a 100 MHz | 2 | 0,20 | 0,40 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |

Subtotal del grupo: **7,07 €**

### Resistencias y condensadores

| Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | Vuela | Tienda | Nota |
|---|---|---:|---:|---:|:--:|---|---|
| R1, R2, R5, R6, R16 | Resistencia de 100 kOhm. Resistencia de patillas 0,25 W | 5 | 0,05 | 0,25 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |
| R3, R18, R19, R25, R26 | Resistencia de 1 kOhm. Resistencia de patillas 0,25 W | 5 | 0,05 | 0,25 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |
| R4, R9, R10, R13, R22 | Resistencia de 10 kOhm. Resistencia de patillas 0,25 W | 5 | 0,05 | 0,25 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |
| R7, R8, R11, R14, R21, R29 | Resistencia de 4,7 kOhm. Resistencia de patillas 0,25 W | 6 | 0,05 | 0,30 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |
| R12, R15 | Resistencia de 47 kOhm. Resistencia de patillas 0,25 W | 2 | 0,05 | 0,10 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |
| R17 | Resistencia de 22 kOhm. Resistencia de patillas 0,25 W | 1 | 0,05 | 0,05 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |
| R28 | Resistencia de 330 Ohm. Resistencia de patillas 0,25 W | 1 | 0,05 | 0,05 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |
| R20, R23, R24 | Resistencia de 1 kOhm con tolerancia 0,1 %. Resistencia de patillas 0,25 W | 3 | 0,60 | 1,80 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. Son de medida: no sustituir por de 1 %. |
| R32 | Resistencia de 100 kOhm con tolerancia 0,1 %. Resistencia de patillas 0,25 W | 1 | 0,60 | 0,60 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. Es de medida: no sustituir por de 1 %. |
| C1, C3, C15 | Condensador electrolítico de 100 uF y 16 V. De patillas, paso de 2,54 o 5 mm | 3 | 0,12 | 0,36 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |
| C16 | Condensador electrolítico de 100 uF y 25 V. De patillas, paso de 2,54 o 5 mm | 1 | 0,15 | 0,15 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |
| C7, C9, C13 | Condensador electrolítico de 47 uF y 16 V. De patillas, paso de 2,54 o 5 mm | 3 | 0,10 | 0,30 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |
| C19 | Condensador electrolítico de 10 uF y 16 V. De patillas, paso de 2,54 o 5 mm | 1 | 0,10 | 0,10 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |
| C2, C4, C5, C6, C8, C10, C11, C12, C14, C20, C23, C24 | Condensador cerámico de 100 nF. De patillas, paso de 2,54 o 5 mm | 12 | 0,05 | 0,60 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |
| C17, C18 | Condensador cerámico de 100 nF y 50 V. De patillas, paso de 2,54 o 5 mm | 2 | 0,06 | 0,12 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |
| C21 | Condensador de 1 uF (cerámico X7R o de película). De patillas, paso de 2,54 o 5 mm | 1 | 0,10 | 0,10 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |
| C22 | Condensador cerámico de 10 nF. De patillas, paso de 2,54 o 5 mm | 1 | 0,05 | 0,05 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |

Subtotal del grupo: **5,43 €**

### Montaje y cables

| Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | Vuela | Tienda | Nota |
|---|---|---:|---:|---:|:--:|---|---|
| S1, S2 | Interruptor deslizante. Interruptor deslizante SPDT de panel o placa | 2 | 0,60 | 1,20 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. La masa de 7 g incluye el tapón de armado, el zumbador y los LED. |
| J1 | Tapón de armado. Cabecera de 2 pines con puente (jumper) | 1 | 0,50 | 0,50 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. Debe ser fácil de quitar y de ver. |
| — | Placas perforadas. Placa perforada de 2,54 mm, FR4 (se usan dos, 48 cm2 en total) | 1 | 3,00 | 3,00 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |
| — | Cables de baja tensión. Cable de silicona de 26 AWG de varios colores | 1 | 6,00 | 6,00 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |
| — | Cable de la batería. Cable de silicona de 22 AWG, rojo y negro, 1 m de cada | 1 | 3,00 | 3,00 | si | Por decidir | precio estimado. Sin enlace. Camino de la batería hasta S1, U2 y J1 (hasta 1,85 A). |
| — | Contactos para la 18650. Par de contactos de muelle o de lámina, para el soporte impreso | 1 | 2,00 | 2,00 | si | Por decidir | precio estimado. Sin enlace. La celda no se suelda. |
| — | Tiras de pines y conectores. Tira de 40 pines macho y hembra | 1 | 3,00 | 3,00 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. Su masa está en el grupo de 9 g de pasivos de masa.csv. |
| — | Tornillería M3. Tornillos y tuercas M3 de varias medidas | 1 | 6,00 | 6,00 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |

Subtotal del grupo: **24,70 €**

### Estructura

| Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | Vuela | Tienda | Nota |
|---|---|---:|---:|---:|:--:|---|---|
| — | Filamento PLA de 1,75 mm. ECOFIL3D PLA Eco, 1 kg | 1 | 14,95 | 14,95 | si | [LDLC España](https://www.ldlc.com/es-es/ficha/PB00674832.html) | Precio de un resultado de búsqueda. La masa de 73 g es solo la parte impresa que vuela (cuerpo, tapas y soportes), no la bobina. |
| — | Varilla roscada M3 de acero. Varilla M3 de acero, 1 m (se cortan 2 trozos) con tuercas | 1 | 3,00 | 3,00 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |
| — | Pegamento, barniz y bridas. Cianoacrilato, barniz y bridas pequeñas | 1 | 8,00 | 8,00 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |

Subtotal del grupo: **25,95 €**

### Paracaídas

| Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | Vuela | Tienda | Nota |
|---|---|---:|---:|---:|:--:|---|---|
| — | Tela ripstop de nailon. Ripstop de poliamida de 40 g/m2, 1 m de largo por 135 cm de ancho | 1 | 8,50 | 8,50 | si | [Nona Source (Italia)](https://www.nona-source.com/products/t22b03193) | Precio de un resultado de búsqueda: 7 EUR por metro sin IVA, puesto con 21 % de IVA. La masa de 15 g es del conjunto: tela, cuerdas, giratorio y mosquetón. |
| — | Cuerda del paracaidas. Cuerda de 1,5 a 2 mm con carga de rotura de 100 N o más, 5 m | 1 | 3,00 | 3,00 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. La unión debe aguantar 50 N (R7): comprobar la carga de rotura. |
| — | Giratorio. Giratorio de pesca de 50 N o más | 1 | 2,00 | 2,00 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |
| — | Mosquetón. Mosquetón pequeño con carga de 50 N o más | 1 | 2,50 | 2,50 | si | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |

Subtotal del grupo: **16,00 €**

### Estación de tierra

| Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | Vuela | Tienda | Nota |
|---|---|---:|---:|---:|:--:|---|---|
| T-U1 | Placa ESP32 de 30 pines. ESP32 DevKit V1 de 30 pines | 1 | 8,50 | 8,50 | no | [eBay.es (tienda del resultado)](https://www.ebay.es/str/eiotde) | precio estimado.  |
| T-U2 | Radio LoRa 433 MHz con adaptador. Ai-Thinker Ra-02 (SX1278) + adaptador de 2,54 mm | 1 | 8,50 | 8,50 | no | [Tinytronics (Países Bajos)](https://www.tinytronics.nl/en/communication-and-signals/wireless/lora/modules/ai-thinker-ra-02-lora-module-433mhz-sx1278) | precio estimado. Módulo 7,00 EUR (ficha abierta) más 1,50 EUR de adaptador estimado. |
| T-J1 | Conector SMA hembra. SMA hembra de placa o panel, 50 ohmios | 1 | 1,50 | 1,50 | no | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |
| T-C1 | Condensador electrolítico de 47 uF y 16 V. De patillas | 1 | 0,10 | 0,10 | no | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |
| T-C2 | Condensador cerámico de 100 nF. De patillas | 1 | 0,05 | 0,05 | no | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |
| — | Yagi: cable coaxial. RG-316/U de 50 ohmios, 2 m | 2 | 2,75 | 5,50 | no | [WiMo (Alemania)](https://www.wimo.com/es/rg-316u-black) | Precio por metro con IVA de un resultado de búsqueda, figuraba como no disponible. Valdría RG-174 si no hay RG-316. |
| — | Yagi: conector SMA macho. SMA macho para el cable elegido | 1 | 3,00 | 3,00 | no | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. En RS solo aparecían latiguillos ya hechos desde 20,95 EUR. |
| — | Yagi: varilla o tubo de aluminio. Aluminio de 4 a 6 mm para los 3 elementos | 1 | 5,00 | 5,00 | no | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |
| — | Yagi: brazo (boom). Perfil de PVC, madera o aluminio de unos 400 mm | 1 | 3,00 | 3,00 | no | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. Una Yagi comercial para 432 MHz (EAntenna 432LFA en https://www.wimo.com/es/eantenna-432lfa-yagi) no tiene precio en el resultado. |

Subtotal del grupo: **35,15 €**

### Taller y repuestos

| Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | Vuela | Tienda | Nota |
|---|---|---:|---:|---:|:--:|---|---|
| — | Generador ionizador de repuesto. El mismo modelo que U10 | 1 | 10,00 | 10,00 | no | [eBay.com (vendedor por decidir)](https://www.ebay.com/itm/174295959825) | precio estimado. Mismas dudas que U10 (ficha no abierta). Son 2 generadores en total. |
| — | Celda 18650 de repuesto. Samsung INR18650-30Q | 1 | 3,29 | 3,29 | no | [nkon (Países Bajos)](https://www.nkon.nl/en/rechargeable/li-ion/18650-size/samsung-inr-18650-30q-3000mah.html) | Igual que BT1 (precio de resultado de búsqueda). |
| — | Cargador de 18650. Cargador de Li-ion de 4,2 V (por ejemplo XTAR VC4) | 1 | 18,00 | 18,00 | no | [Satkit (España)](https://satkit.com/baterias-y-cargadores/pilas-y-baterias-recargables/cargador-xtar-vc4-universal-para-bateria-li-ion) | precio estimado. El resultado no traía precio. Vale otro modelo con corte a 4,2 V. |
| — | Balanza de 0,001 g. Kern PFB 200-3 (200 g, legibilidad 0,001 g) | 1 | 390,00 | 390,00 | no | [RS España](https://es.rs-online.com/web/p/balanzas/0920138) | Precio indicativo de RS en el resultado de búsqueda, no se pudo abrir la ficha y no se sabe si incluye IVA. Es la partida más cara: ver si el instituto ya tiene una. |
| — | Balanza para el CanSat entero. Al menos 500 g con 0,1 g | 1 | 15,00 | 15,00 | no | Por decidir | precio estimado. Sin enlace. La de 0,001 g solo aguanta 200 g. |
| — | Varilla de descarga. Varilla metálica con mango aislante y cable a masa con pinza | 1 | 6,00 | 6,00 | no | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. Se hace en el taller. |
| — | Estaño. Estaño de 0,8 mm con fundente, 100 g | 1 | 9,00 | 9,00 | no | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |
| — | Consumibles de taller. Fundente, trenza desoldadora, alcohol isopropílico, cinta Kapton, termorretráctil | 1 | 12,00 | 12,00 | no | Por decidir (TME, RS, Farnell o Mouser) | precio estimado. Sin enlace. |

Subtotal del grupo: **463,29 €**

## Qué mirar antes de comprar

Los errores típicos, de los más graves a los menos:

1. **Generador ionizador.** Tiene que ser de **12 V**, con salida **continua negativa de −6 a −8 kV** y unos 42 × 25 × 21 mm. No sirven los módulos de 3,7 V y «400 kV», que dan pulsos, ni los bipolares (dan iones positivos y negativos), ni los de 9,5 kV. Un módulo de 7,5 kV que salió en la búsqueda mide unos 28 × 56 × 30 mm, así que no es este. **No se ha podido comprobar ninguna ficha**: pedid al vendedor la hoja de datos y el tamaño antes de pagar.
2. **BME280, no BMP280.** El BMP280 mide presión y temperatura, pero no humedad. Mirad que el anuncio ponga BME280 y 3,3 V, y comprobad al recibirlo que da humedad. Una tienda avisaba de que una placa con la serigrafía BME/BMP280 podía llevar otro chip.
3. **Resistencias de 1 GΩ.** Cada una tiene que aguantar 10 kV: la Ohmite Slim-Mox SM104031007FE. Una resistencia normal de 1 GΩ solo aguanta unos cientos de voltios y saltaría.
4. **Resistencias VR37 de 330 kΩ.** Son de 3,5 kV; una de 0,25 W corriente no vale para la hoja de alta tensión.
5. **Cable de alta tensión.** Aislamiento de 15 kV o más y funda encima. Un cable de silicona «normal» es de unos 500 V.
6. **Placa de protección 1S.** Solo protección (cuatro contactos B+, B−, P+, P−), de 3 A. No la confundáis con un módulo cargador TP4056.
7. **Celda Samsung 30Q sin protección incorporada.** La versión protegida es más larga y no cabe de pie en la lata. Nada de LiPo (R3). **Falta la hoja de datos del fabricante (Samsung SDI):** la que circula es de terceros; pedidla a la tienda.
8. **Módulo microSD de 3,3 V sin regulador de 5 V.** Los módulos habituales llevan regulador y adaptador de nivel pensados para 5 V; alimentados a 3,3 V funcionan mal. La Adafruit 4682 sí es de 3 V.
9. **BN-220.** Evitad el BN-220T, el «Dual» con brújula y el GY-NEO6MV2, que pesa 16-22 g. **Falta la hoja de datos del fabricante (Beitian):** solo hay fichas de vendedores; pedidla al comprar.
10. **Pololu U3V16F5 (artículo 4941).** Es el de 5 V fijo; hay otras versiones de otra tensión con nombre casi igual.
11. **IRF9540N.** Es de **canal P** y de patillas (TO-220). Un IRF540N es de canal N y no sirve.
12. **P6KE15A y P6KE18CA.** La A es unidireccional (D4) y la CA, bidireccional (D7). No las cambiéis.
13. **ESP32 de 30 pines.** Las de 38 pines tienen otra distribución y no encajan en la placa perforada.
14. **Ra-02 de 433 MHz.** Hay versiones de 868 y 915 MHz con el mismo aspecto. La Ra-02 sola no trae adaptador de 2,54 mm.
15. **Nicrom de 0,05 mm y desnudo.** El de 0,06 mm o el esmaltado cambian el diseño.
16. **Tubo de aluminio de 4 mm.** Comprobad que 4 mm sea el diámetro exterior y que sea tubo, no varilla maciza.
17. **MT3608.** Viene sin ajustar: se regula a 12,0 V con el generador desconectado.
18. **Envíos.** Pololu y Adafruit son de EE. UU. (aduana, IVA y plazos); varias ofertas son de eBay.de con vendedor por decidir. Comparad el precio total con envío. Un tubo de 4 × 0,5 mm y una varilla de nailon M3 no aparecieron en ninguna tienda consultada.
19. **Balanza.** Tiene que leer 0,001 g. Con 0,01 g el error es tan grande como el empuje que se busca. Preguntad antes si el instituto ya tiene una.

## Qué datos quedan sin comprobar

- No se pudo abrir la ficha de nkon, Maxterdrone, TME, Farnell, Mouser, eBay y Amazon (errores 403, 503 o de red). Esos precios salen de los resultados de búsqueda o son estimados.
- Del generador ionizador, de la presencia de BME280 real y de que el vendedor del ADS1115 envíe a España no hay ninguna comprobación.
- Si Pololu, Adafruit y Tinytronics envían a España no figuraba en sus fichas.
- La masa de los componentes pequeños (unos 9 g) no está repartida por líneas: está en `hardware/masa.csv`.
