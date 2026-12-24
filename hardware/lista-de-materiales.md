# Lista de materiales del CanSat con propulsor iónico

> **Cifras provisionales (24-12-2026).** El CanSat llevará dos PCB a medida ([D8](../docs/especificacion.md#decisions-log)), pero la v1.0 **no se puede pedir** y se prepara la v1.1. No hay nada comprado. Lo primero que hay que pedir está en la [primera compra](../docs/primera-compra.md).

Precios consultados entre el 17 y el 24 de diciembre de 2026: la fecha de cada uno está en el CSV. Datos de `hardware/lista-de-materiales.csv`, que es la fuente de todas las cifras de este documento. Las referencias salen de los esquemas (`hardware/redes_previstas.json`); las de la estación de tierra llevan el prefijo `T-`.

Para hacer los pedidos, usad la [lista de la compra](lista-de-compra.md): lo que hay que comprar, agrupado por tienda.

## Resumen

| Cuenta | Total | ¿Cuenta para los 500 €? |
|---|---:|---|
| **1. Lo que vuela** (R14) | **380,98 €** | **Sí. Quedan 119,02 €** |
| 2. Estación de tierra | 48,49 € | No |
| 3. Repuestos y ensayos | 42,01 € | No |
| 4. Herramientas y consumibles (con la balanza de 390 €) | 455,89 € | No |
| Suma de las piezas | 927,37 € | |
| 5. Envíos y aduanas | [Aparte](lista-de-compra.md#envíos-y-aduanas): no están en ningún precio | No (**supuesto**) |

- El ESP32 de vuelo ya lo tienen, pero está contado a su precio de mercado (7,42 €).
- Los paquetes cuentan enteros, aunque se use una parte: tornillería de 280 piezas, 14 telas, 50 giratorios, 10 PCB… Es lo más prudente.
- **Parte estimada:** 6 de 93 líneas llevan «precio estimado» en la nota. Dentro de lo que vuela son 16,00 € (4 %); fuera de vuelo, 23,00 €. Un precio estimado es un valor razonable puesto por no haber encontrado uno fiable, no una oferta de una tienda.
- **Sin enlace:** funda para el cable de alta tensión, enchufe del hilo, varilla de descarga. Tres enlaces son de ejemplo o no se pudieron abrir: la varilla M3 de nailon (eBay), la varilla de aluminio de la Yagi (Leroy Merlin) y la balanza de 0,001 g (RS).

### ¿Por qué no salen los 358,85 € del informe de la PCB?

El [informe](../mecanica/render/informe/solucion-pcb.md#7-coste-de-lo-que-vuela) da 358,85 €. Esta lista parte de esa cifra y cambia lo que hemos leído después en las tiendas:

| Qué cambia | € | Por qué |
|---|---:|---|
| Informe de la PCB | 358,85 | [`solucion-pcb-coste.csv`](../mecanica/render/informe/solucion-pcb-coste.csv) |
| U2 en Opencircuit | +7,40 | 14,25 € en vez de 6,85. Los 6,85 eran el precio de Pololu en EE. UU., sin IVA ni envío |
| U3 en Opencircuit | +5,95 | 14,25 € en vez de 8,30. Mismo motivo |
| Q1 y Q2 en DigiKey | +3,46 | 2,47 € cada uno en vez de 0,74 en RS: la página de RS no se puede abrir |
| Radio suelta en vez de con adaptador | −0,56 | 10,13 € en vez de 10,69 |
| Latiguillo de la radio | +4,94 | Pieza nueva: la radio suelta la necesita |
| Lector de microSD en DigiKey | +0,90 | 3,90 € en vez de 3,00: así no se paga un envío de Adafruit |
| Contacto Keystone 209 | +0,04 | El precio de hoy, 0,39 € en vez de 0,35 |
| **Esta lista** | **380,98** | |

El límite sigue lejos: sobran 119,02 €.

### Lo que ya no se usa

| Pieza | Qué la sustituye |
|---|---|
| Placas perforadas (8,03 €) | Las dos PCB |
| Hilo Kynar para los puentes (30,08 €) | Las pistas de las PCB. No llegó a estar en esta lista |
| MT3608 como U3 | Pololu U3V16F12. El MT3608 se compra igual, pero solo para el ensayo P2 en el taller |
| IRF9540N | IRFU9024N |
| Contactos de muelle | Contacto Keystone 209 y tira de níquel |
| Cable de 22 AWG para todo | 30 AWG, salvo la batería y la antena |
| Radio Ra-02 con adaptador, en el CanSat | Ra-02 suelta y latiguillo. La de tierra sigue con adaptador |

Si se pasa al **plan B** (placas perforadas), hay que comprar la placa y el Kynar: 38,11 € más, y sobran las PCB.

### Lo que todavía falta en la lista

Sale en el modelo o en los pasos de montaje de la v4, pero nadie le ha puesto precio:

- [PENDIENTE: fijador de roscas desmontable para las tuercas de las varillas]
- [PENDIENTE: dos terminales M3 para los cables de masa W50 y W51]
- [PENDIENTE: cinta Kapton que vuela con el generador; hoy está dentro de «Consumibles de taller»]

Son piezas baratas, pero hay que tenerlas antes de montar.

Los decimales llevan coma. Los precios son por unidad y con IVA cuando la tienda lo decía; los subtotales son cantidad por precio.

## Tablas por grupo

### Energía

| Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | Vuela | Tienda | Nota |
|---|---|---:|---:|---:|:--:|---|---|
| BT1 | Celda Li-ion 18650. Samsung INR18650-30Q 3000 mAh, plana, sin protección (paquete de 2 con caja) | 1 | 8,44 | 8,44 | si | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/celda_industrial_18650_3_6_v_3000_mah_sin_proteccion_-261045) | Paquete de 2 celdas a 16,88 EUR con IVA (8,44 por celda): una es BT1 y la otra el repuesto del taller. Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. En existencias. Incluye en la página la hoja de datos de Samsung SDI (48,0 g máx., 65,0 mm, 18,4 mm). Más barata: nkon a 2,79 EUR con IVA, pero su ficha daba envío previsto el 15-01-2027 (https://www.nkon.nl/en/rechargeable/li-ion/18650-size/samsung-inr-18650-30q-3000mah.html). |
| U1 | Placa de protección 1S. BMS 1S 3 A (DW01 + FS8205 según el vendedor), 4 pads B+ B- P+ P-, paquete de 5 (TECNOIOT) | 1 | 10,36 | 10,36 | si | [Amazon.es](https://www.amazon.es/dp/B07T61B7RY) | Paquete de 5 unidades a 10,36 EUR; se usa 1. Ficha de Amazon.es abierta el 23 de diciembre de 2026, en stock. No se pudo confirmar el chip y una reseña dice que no cortó a la tensión indicada: probar con fuente regulable antes de volar. |

Subtotal del grupo: **18,80 €**

### Módulos de vuelo

| Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | Vuela | Tienda | Nota |
|---|---|---:|---:|---:|:--:|---|---|
| U4 | Placa ESP32 de 30 pines. Joy-it NodeMCU ESP32 de 30 pines (SBC-NODEMCU-ESP32) | 1 | 7,42 | 7,42 | si | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/modulo_wifi_y_bluetooth_nodemcu_esp32-219897) | Ya la tienen: se pone su precio de mercado. PENDIENTE: mirar si la que hay es la Joy-it; si no coincide con la PCB, vuela la que se compra para tierra (T-U1). Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Plano con cotas de Joy-it: 28,17 x 51,31 mm, filas de pines a 25,25 mm (su hoja de datos dice 48 x 26 mm: se contradice, hay que medirla). No valen las de 38 pines. |
| U5 | Radio LoRa 433 MHz. Ai-Thinker RA-02 suelta (SX1278, 433 MHz, conector IPEX), sin placa adaptadora | 1 | 10,13 | 10,13 | si | [DigiKey España](https://www.digikey.es/es/products/detail/ai-thinker/RA-02/16688840) | Primera compra. Va soldada a la PCB: no vale la que trae adaptador. 8,37 EUR sin IVA, 10,13 con IVA; existencias 1.835, leído el 24 de diciembre de 2026. Más barata en Tinytronics (7,00 EUR), pero habría que pagar ya otro envío. Se compran 2: la otra es el repuesto. 17 x 16 mm y 2 g, según Tinytronics. |
| — | Latiguillo de la radio. Taoglas CAB.011: U.FL (IPEX MHF1) a SMA, cable de 1,13 mm, 95 mm | 1 | 4,94 | 4,94 | si | [DigiKey España](https://www.digikey.es/es/products/detail/taoglas-limited/CAB-011/2332725) | Primera compra. 4,08 EUR sin IVA, 4,94 con IVA; existencias 36.638, leído el 24 de diciembre de 2026. Une la radio con el hilo de antena AE1. Se corta el SMA y se dejan unos 50 mm. No valen MHF4 ni IPEX de 3.ª o 4.ª generación. |
| U6 | Sensor de presión, temperatura y humedad. Módulo BME280 de 3,3 V (referencia BME280MOD de Tinytronics) | 1 | 6,00 | 6,00 | si | [Tinytronics (Países Bajos)](https://www.tinytronics.nl/en/sensors/air/pressure/bme280-digital-barometer-pressure-and-humidity-sensor-module) | 6,00 EUR con IVA, 200 o más en stock según la ficha. La ficha no se pudo abrir con el navegador de pruebas: el precio y las existencias salen del resumen de un lector de páginas, no de una lectura directa. La ficha dice BME280 pero la foto muestra la serigrafía BMP280: comprobar al recibirlo que mide humedad. Envío a España: unos 13,15 EUR sin IVA (se comparte con el MT3608). Alternativa en Reichelt (módulo DEBO BME280, 5,95 EUR) figuraba no disponible. |
| U7 | Conversor analógico-digital de 16 bits. Módulo ADS1115 de 16 bits, dirección 0x48 (SATKIT) | 1 | 5,27 | 5,27 | si | [Amazon.es](https://www.amazon.es/dp/B07DSXDS4C) | Primera compra. Pedir el de 28 x 17 mm: otros vendedores tienen uno de 30 x 20. Ficha de Amazon.es abierta el 23 de diciembre de 2026, en stock. El envío suma unos 4 EUR si va solo. Módulo de 17 x 28 mm. Comprobar que el chip sea ADS1115 y no ADS1015. |
| U8 | Lector de tarjeta microSD de 3,3 V. Adafruit 4682 (3 V, sin regulador ni adaptador de nivel) | 1 | 3,90 | 3,90 | si | [DigiKey España](https://www.digikey.es/es/products/detail/adafruit-industries-llc/4682/12822319) | 3,22 EUR sin IVA, 3,90 con IVA; existencias 3.167, leído el 24 de diciembre de 2026. Se pide en DigiKey, con la primera compra, para no pagar otro envío desde Adafruit (3,00 USD). De 3 V, sin regulador ni adaptador de nivel. |
| — | Tarjeta microSD de 16 GB. Intenso microSDHC 16 GB clase 10 | 1 | 8,08 | 8,08 | si | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/tarjeta_de_memoria_microsdhc_de_16gb_intenso_clase_10-126587) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Unidades limitadas. Vale cualquier tarjeta de 4 a 32 GB formateada en FAT32. |
| U9 | Receptor GPS. Beitian BN-220 (22 x 20 x 6 mm, 5,3 g) | 1 | 31,99 | 31,99 | si | [UpgradeRC (Bélgica)](https://upgraderc.be/en/products/bn-220-gps-glonass-dual-mode-gps-module) | Es el BN-220 del diseño, sin cambios. Ficha de UpgradeRC abierta el 23 de diciembre de 2026: 31,99 EUR, «In stock at supplier» (el vendedor lo sirve desde su proveedor, no desde su almacén), España en la lista de países, envío sin ver. GPS+GLONASS, TTL, 9600, NMEA-0183. No dice la tensión de alimentación, el tamaño ni la masa (siguen las de otras fichas: 22 x 20 x 6 mm, 5,3 g). Evitar el BN-220T o Dual (con brújula) y el GY-NEO6MV2 (16-22 g). FALTA la hoja de datos de Beitian. SUSTITUTO si no llega: Adafruit Mini GPS PA1010D 4415, https://www.adafruit.com/product/4415, 29,95 USD (unos 25,8 EUR), en stock según su ficha, 25,5 x 25,4 x 8,2 mm y 5,0 g, antena en la placa, UART a 9600 baudios con lógica de 3,3 V y alimentación de 3 a 5 V (VIN), NMEA, 28-36 mA, hoja de datos del chip: altura máx. 18.000 m y 515 m/s, sin brújula. Encaja sin cambiar el circuito (U9.1 a +5V, GND, TX y RX) ni el programa (Serial2 a 9600, TinyGPSPlus), pero es unos 3,5 x 5,4 x 2,2 mm mayor: hay que ampliar el hueco del GPS en mecánica. Envío e IVA de importación de EE. UU. no incluidos. Otro sustituto más barato pero con tres dudas: ATGM336H de Tinytronics, 10,50 EUR, https://www.tinytronics.nl/en/communication-and-signals/wireless/gps/modules/atgm336h-gps-module, 16,2 x 13,8 x 5,3 mm (el chip, de 3,3 V, tiene 0,6 g; la masa de la placa y si la antena va en la placa o es externa no figuran, y la alimentación de 5 V sale solo del resumen de un lector de páginas). |
| U2 | Elevador de 5 V. Pololu U3V16F5 (artículo 4941), 5 V fijos | 1 | 14,25 | 14,25 | si | [Opencircuit (Países Bajos)](https://opencircuit.shop/product/5v-step-up-voltage-regulator-u3v16f5) | Primera compra. Precio con IVA leído en la ficha el 24 de diciembre de 2026: 432 en almacén externo, 5-7 días, envío a España 12,50 EUR. En Pololu (EE. UU.) cuesta 7,95 USD, unos 6,85 EUR sin IVA ni envío: es más barato, pero no se sabe si llega a tiempo. La ficha de Pololu da 0,4 g y 13,1 x 8,1 x 3 mm. Los tres pines van en fila por el lado corto (8,1 mm). |
| U3 | Elevador de 12 V. Pololu U3V16F12 (artículo 4945), 12 V fijos | 1 | 14,25 | 14,25 | si | [Opencircuit (Países Bajos)](https://opencircuit.shop/product/12v-step-up-voltage-regulator-u3v16f12) | Primera compra. Precio con IVA leído en la ficha el 24 de diciembre de 2026: 409 en almacén externo, 5-7 días, mismo envío que U2. Sustituye al MT3608, que no cabe. Es de 12 V fijos: no se ajusta. En Pololu (EE. UU.) cuesta 7,95 USD sin IVA ni envío. Mide lo mismo que U2: no confundirlos. |
| AE1 | Hilo de antena de 165 mm. Cable flexible de silicona de 0,5 mm2 aprox. | 1 | 0,00 | 0,00 | si | [Amazon.es](https://www.amazon.es/dp/B0BTBBV5FK) | Se corta de un cable del kit de silicona de 22 AWG de la línea «Cable de la batería» (sin coste aparte). La masa va en «Cables de baja tensión». |
| BZ1 | Zumbador activo de 5 V. HITPOINT PB12N23P05Q, zumbador activo de 5 V, 12 mm, 85 dB | 1 | 1,37 | 1,37 | si | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/dispositivo_de_senalizacion_de_cc_85_db_2300_hz_5_v-360869) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Unidades limitadas. La página dice «No se necesita un circuito de control»: es activo. La masa va dentro de la línea de interruptores. |

Subtotal del grupo: **107,60 €**

### Alta tensión y propulsor

| Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | Vuela | Tienda | Nota |
|---|---|---:|---:|---:|:--:|---|---|
| U10 | Generador ionizador de 12 V. Módulo generador negativo de 12 V, -6 a -8 kV continua, 42 x 25 x 21 mm, 39-44 g (B0869Q6N6N) | 1 | 12,89 | 12,89 | si | [Amazon.es](https://www.amazon.es/dp/B0869Q6N6N) | Ficha de Amazon.es abierta el 23 de diciembre de 2026: 12,89 EUR, en stock, entrega gratis. La ficha del vendedor da 12 V, -6 a -8 kV continua, 42 x 25 x 21 mm: NO hay hoja de datos del fabricante. Alguna reseña dice que no arranca con poca corriente de entrada: hay que probarlo (prueba P2) antes de fiarse. Alternativa con hoja de datos: Mornsun HO5-N502D-C (12 V, -4 a -6 kV, 37 x 23 x 15 mm, 25 g), que da menos tensión. NO sirve el de 3,7 V y 400 kV (da pulsos). |
| R30, R31 | Resistencia de 1 GOhm y 10 kV. Ohmite Slim-Mox SM104031007FE | 2 | 6,01 | 12,02 | si | [DigiKey España](https://www.digikey.es/en/products/detail/ohmite/SM104031007FE/824190) | 4,97 EUR sin IVA, 6,01 con IVA. Existencias 1.321-1.328, plazo de 12 semanas si se pide más, según un resumen de la ficha de DigiKey leído el 23 de diciembre de 2026. Cuerpo de 27,43 mm de largo y 2,54 mm de ancho, 8,64 mm de alto máx. Hoja de datos: https://www.ohmite.com/assets/images/res-slimmox.pdf. Los 10 kV por unidad salen de la hoja de datos de Ohmite, no de DigiKey. |
| R33, R34, R35 | Resistencia de 330 kOhm y 3,5 kV. Vishay VR37000003303JA100 (0,5 W, 5 %, Ø 4,0 x 9,0 mm) | 3 | 0,64 | 1,92 | si | [DigiKey España](https://www.digikey.es/en/products/result?keywords=VR37000003303JA100) | 0,53 EUR sin IVA, 0,64 con IVA. Existencias 1.015 según un resumen de la ficha de DigiKey leído el 23 de diciembre de 2026 (la dirección es una búsqueda que lleva directa a la pieza). Hoja de datos: https://www.vishay.com/docs/28907/vr25vr37vr68.pdf. Son de 3,5 kV: una de 0,25 W normal no vale. |
| X1 | Propulsor: hilo y anillo. Se monta en el taller con las tres líneas siguientes | 1 | 0,00 | 0,00 | si | Hecho en el taller | Sin coste propio: el coste está en el nicrom, el tubo y las varillas de nailon. La masa de 5 g (calculada) incluye el anillo, el hilo, su enchufe y las varillas de nailon. |
| — | Hilo de nicrom de 0,05 mm. Ni80Cr20 de 0,05 mm, bobina de 10 m (ficha de Amazon.es) | 1 | 8,00 | 8,00 | si | [Amazon.es](https://www.amazon.es/dp/B0922T9HVK) | Ficha de Amazon.es abierta el 23 de diciembre de 2026: 8,00 EUR, en stock. Solo se necesitan unos 130 mm. La ficha da 0,05 mm; no se pudo comprobar que sea DESNUDO (el barnizado cambia el diseño) ni la aleación: pedir confirmación al vendedor o medir al recibirlo. |
| — | Tubo de aluminio de 4 mm para el anillo. Tubo de aluminio de 4 mm exterior x 2 mm interior (pared 1 mm), 300 mm, paquete de 3 (sourcing map) | 1 | 11,99 | 11,99 | si | [Amazon.es](https://www.amazon.es/dp/B09HB8DVTV) | Precio visible el 23 de diciembre de 2026: 11,99 EUR los 3 tubos; no se comprobó el botón de compra. NO hay tubo de 4 x 0,5 mm: este tiene pared de 1 mm, el mismo diámetro exterior de 4 mm (el diseño no cambia) pero el anillo pesa unos 1,5 g más (3,6 g en vez de 2,1 g). |
| — | Varilla roscada M3 de nailon. Varilla M3 de nailon (poliamida), 1 m | 1 | 10,00 | 10,00 | si | [eBay.de (vendedor por decidir)](https://www.ebay.de/itm/253114999022) | precio estimado. Enlace de ejemplo SIN COMPROBAR: sale de un resultado de búsqueda («Gewindestange M3, 4, 5, 6, 8, 10, 12, 16, 20 x 1000 mm Kunststoff, DIN 975») y la ficha de eBay no se pudo abrir (error 403): no se vio ni el precio ni el material exacto ni el envío a España. Los resultados daban entre 9 y 30 EUR para varillas de plástico M3. Otros resultados, sin abrir: Würth DIN 976-1 PA 6.6 M3 x 1000 mm (eshop.wuerth.de) y RS Bossard BN 1072 M3 x 1000 mm (figuraba «No disponible actualmente»). |
| — | Cable de alta tensión. Cable de silicona de alta tensión, 20 kV, 20 AWG, 1 m (B0CF2MYFNY) | 1 | 13,77 | 13,77 | si | [Amazon.de (Alemania)](https://www.amazon.de/dp/B0CF2MYFNY) | Precio con IVA de 1 m (opción «1 Meter Price») leído el 23 de diciembre de 2026 en la ficha de Amazon.de, que envía desde Alemania. Los 20 kV son datos del vendedor, sin hoja de datos. En Amazon.es el rollo de 10 m cuesta 58 EUR. La masa de 3,5 g incluye las resistencias. |
| — | Funda para el cable de alta tensión. Funda de silicona o termorretráctil de pared gruesa, 1 m | 1 | 3,00 | 3,00 | si | Por decidir (sin tienda fiable) | precio estimado. Sin enlace, tras buscar otra vez el 23 de diciembre de 2026: las fundas de silicona de Amazon.es son de vacío o de automoción sin tensión de ruptura, las de fibra de vidrio y silicona dan 1,5 kV (una dice 1,2 kV) y la única de alta tensión (RENLXFI, 35 kV) es para trabajos en línea con diámetro interior de 12 a 150 mm: no sirve para un cable de 4 mm. Hace falta funda con tensión de ensayo indicada (doble aislamiento, hoja 4 del esquema); si no aparece, usar un segundo trozo del mismo cable de silicona de 20 kV como funda o pedir al proveedor del cable. |
| — | Cinta de cobre. Cinta de cobre adhesiva conductora de 10 mm x 20 m (Qrity) | 1 | 8,59 | 8,59 | si | [Amazon.es](https://www.amazon.es/dp/B0CQYK9ZMT) | Precio visible el 23 de diciembre de 2026: 8,59 EUR; no se comprobó el botón de compra. La masa de 4 g incluye el aislante. |

Subtotal del grupo: **82,18 €**

### Semiconductores y protección

| Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | Vuela | Tienda | Nota |
|---|---|---:|---:|---:|:--:|---|---|
| Q1, Q2 | Transistor MOSFET de canal P. Infineon IRFU9024NPBF (IPAK de patillas, -55 V, 11 A, canal P) | 2 | 2,47 | 4,94 | si | [DigiKey España](https://www.digikey.es/es/products/detail/infineon-technologies/IRFU9024NPBF/812405) | Primera compra. 2,04 EUR sin IVA, 2,47 con IVA; existencias 5.153, leído el 24 de diciembre de 2026. Sustituye al IRF9540N (TO-220), que no cabe. Pedir IRFU (patillas), no IRFR (SMD). En RS costaba 0,74 EUR, pero su página dio error 503 el 24 de diciembre: sin comprobar. |
| Q3, Q4, Q5 | Transistor NPN. BC547B (TO-92) | 3 | 0,04 | 0,12 | si | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/transistor_bipolar_npn_45v_0_1a_0_5w_to-92-219082) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Disponible. |
| D1 | Diodo Schottky. 1N5817 (DO-41) | 1 | 0,05 | 0,05 | si | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/diodo_schottkydiode_20_v_1_a_do-41-41848) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Disponible. |
| D5, D6, D8, D9 | Diodo de señal. 1N4148 (DO-35) | 4 | 0,02 | 0,08 | si | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/diodo_de_conmutacion_100_v_150_ma_do-35-1730) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Disponible. |
| D4 | Supresor de picos unidireccional. P6KE15A (Littelfuse, unidireccional) | 1 | 0,22 | 0,22 | si | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/diodo_de_tv_unidireccional_15_v_600_w_do-204ac_do-15-42011) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Disponible. Es la A (unidireccional). |
| D7 | Supresor de picos bidireccional. P6KE18CA-E3/54 (Vishay, bidireccional, DO-204AC) | 1 | 1,23 | 1,23 | si | [DigiKey España](https://www.digikey.es/en/products/result?keywords=P6KE18CA-E3%2F54) | 1,02 EUR sin IVA, 1,23 con IVA; existencias 12.409 según un resumen de la ficha de DigiKey leído el 23 de diciembre de 2026 (la dirección es una búsqueda que lleva directa a la pieza). Es la CA (bidireccional), no la A. En Reichelt (0,22 EUR) figuraba agotado hasta el 9-1-2027 y en DigiKey el Littelfuse P6KE18CA estaba a 0. Más barato: LCSC C151209, 2.760 en stock, mínimo 5 (no se comprobó el envío a España). |
| D2 | LED rojo de 3 o 5 mm. LED rojo 5 mm, 3500 mcd (5-3500 RT) | 1 | 0,14 | 0,14 | si | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/led_5_mm_con_cable_rojo_3500_mcd_20_-156319) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Disponible. Ø 5 mm, 8,6 mm de largo. |
| D3 | LED ámbar de 3 o 5 mm. LED ámbar 5 mm, 5000 mcd (5034Y1C-DSD-D) | 1 | 0,25 | 0,25 | si | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/led_5mm_cableado_amarillo_5000_mcd_40_-361610) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Disponible. Ámbar/amarillo. |
| D10 | LED verde de 3 o 5 mm. LED verde 5 mm, 1800 mcd (6834G3C-LHE-A) | 1 | 0,12 | 0,12 | si | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/led_5_mm_verde_1800_mcd_120_con_cable-361940) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Unidades limitadas. |
| F1 | Fusible rearmable de 1,85 A. Bourns MF-R185 (30 V, disco de 12 x 3 mm) | 1 | 0,62 | 0,62 | si | [DigiKey España](https://www.digikey.es/en/products/detail/bourns-inc/MF-R185/259973) | Primera compra. 0,51 EUR sin IVA, 0,62 con IVA; existencias 3.969 según un resumen de la ficha de DigiKey leído el 23 de diciembre de 2026. Hoja de datos: https://www.bourns.com/docs/product-datasheets/mf-r.pdf |
| F2 | Fusible rearmable de 0,5 A. Bourns MF-R050 (60 V, disco de 7,9 mm) | 1 | 0,52 | 0,52 | si | [DigiKey España](https://www.digikey.es/en/products/detail/bourns-inc/MF-R050/259965) | Primera compra. 0,43 EUR sin IVA, 0,52 con IVA; existencias 13.505 según un resumen de la ficha de DigiKey leído el 23 de diciembre de 2026. |
| FB1, FB2 | Perla de ferrita. Fastron BEAD 4-90 (90 ohmios a 100 MHz, axial, 7 mm x Ø 3,7 mm) | 2 | 0,24 | 0,48 | si | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/filtro_antiparasitario_emc_de_ferrita_axial_90_ohmios_a_100_mhz-105726) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Disponible. Son 90 ohmios (el diseño pide unos 100). |

Subtotal del grupo: **8,77 €**

### Resistencias y condensadores

| Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | Vuela | Tienda | Nota |
|---|---|---:|---:|---:|:--:|---|---|
| R1, R2, R5, R6, R16 | Resistencia de 100 kOhm. Yageo de capa metálica 0207, 0,6 W, 1 % (patillas) | 5 | 0,09 | 0,45 | si | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/resistencia_capa_metalica_100_kiloohmios_0207_0_6_w_-11458) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Disponible. De 0,6 W (cuerpo mayor que el de 0,25 W): cabe igual en la placa. |
| R3, R18, R19, R25, R26 | Resistencia de 1 kOhm. Yageo de capa metálica 0207, 0,6 W, 1 % (patillas) | 5 | 0,08 | 0,40 | si | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/resistencia_capa_metalica_1_00_kiloohmios_0207_0_6_w_-11403) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Disponible. De 0,6 W (cuerpo mayor que el de 0,25 W): cabe igual en la placa. |
| R4, R9, R10, R13, R22 | Resistencia de 10 kOhm. Yageo de capa metálica 0207, 0,6 W, 1 % (patillas) | 5 | 0,07 | 0,35 | si | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/resistencia_capa_metalica_10_0_kiloohmios_0207_0_6_w_-11449) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Disponible. De 0,6 W (cuerpo mayor que el de 0,25 W): cabe igual en la placa. |
| R7, R8, R11, R14, R21, R29 | Resistencia de 4,7 kOhm. Yageo de capa metálica 0207, 0,6 W, 1 % (patillas) | 6 | 0,10 | 0,60 | si | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/resistencia_capa_metalica_4_70_kiloohmios_0207_0_6_w_-11784) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Disponible. De 0,6 W (cuerpo mayor que el de 0,25 W): cabe igual en la placa. |
| R12, R15 | Resistencia de 47 kOhm. Yageo de capa metálica 0207, 0,6 W, 1 % (patillas) | 2 | 0,07 | 0,14 | si | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/resistencia_capa_metalica_47_0_kiloohmios_0207_0_6_w_-11823) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Disponible. De 0,6 W (cuerpo mayor que el de 0,25 W): cabe igual en la placa. |
| R17 | Resistencia de 22 kOhm. Yageo de capa metálica 0207, 0,6 W, 1 % (patillas) | 1 | 0,08 | 0,08 | si | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/resistencia_capa_metalica_22_0_kohm_0207_0_6_w_1_-11622) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Disponible. De 0,6 W (cuerpo mayor que el de 0,25 W): cabe igual en la placa. |
| R28 | Resistencia de 330 Ohm. Yageo de capa metálica 0207, 0,6 W, 1 % (patillas) | 1 | 0,07 | 0,07 | si | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/resistencia_capa_metalica_330_ohmios_0207_0_6_w_1_-11733) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Disponible. De 0,6 W (cuerpo mayor que el de 0,25 W): cabe igual en la placa. |
| R20, R23, R24 | Resistencia de 1 kOhm con tolerancia 0,1 %. Yageo MFP-25BRD52-1K (1 kOhm, 0,1 %, patillas) | 3 | 0,70 | 2,10 | si | [DigiKey España](https://www.digikey.es/es/products/detail/yageo/MFP-25BRD52-1K/2058804) | 0,58 EUR sin IVA, 0,70 con IVA; existencias 6.144 según un resumen de la ficha de DigiKey leído el 23 de diciembre de 2026 (Ø 2,4 x 6,3 mm). Son de medida: no sustituir por de 1 %. |
| R32 | Resistencia de 100 kOhm con tolerancia 0,1 %. Yageo MFP-25BRD52-100K (100 kOhm, 0,1 %, patillas) | 1 | 0,70 | 0,70 | si | [DigiKey España](https://www.digikey.es/en/products/detail/yageo/MFP-25BRD52-100K/2058795) | 0,58 EUR sin IVA, 0,70 con IVA; existencias 5.325 según un resumen de la ficha de DigiKey leído el 23 de diciembre de 2026. Es de medida: no sustituir por de 1 %. |
| C1, C3, C15 | Condensador electrolítico de 100 uF y 16 V. Electrolítico radial 100 uF, 16 V (RAD 100/16) | 3 | 0,05 | 0,15 | si | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/elko_radial_100_microf_16_v_rm_2_5_85_c_2000_h_20_-15101) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Disponible. |
| C16 | Condensador electrolítico de 100 uF y 25 V. Electrolítico radial 100 uF, 25 V (RAD 100/25) | 1 | 0,04 | 0,04 | si | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/elko_radial_100_microf_25_v_rm_2_5_85_c_2000_h_20_-15102) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Disponible. |
| C7, C9, C13 | Condensador electrolítico de 47 uF y 16 V. Electrolítico radial 47 uF, 16 V (RAD 47/16) | 3 | 0,05 | 0,15 | si | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/elko_radial_47_microf_16_v_rm_2_0_85_c_2000_h_20_-15142) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Disponible. |
| C19 | Condensador electrolítico de 10 uF y 16 V. Electrolítico radial 10 uF, 16 V (Panasonic M-A 10U 16) | 1 | 0,10 | 0,10 | si | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/elko_radial_10_microf_16_v_rm_2_0_85_c_2000_h_20_-199811) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Disponible. |
| C2, C4, C5, C6, C8, C10, C11, C12, C14, C20, C23, C24 | Condensador cerámico de 100 nF. Cerámico 100 nF, 50/100 V (Z5U-5 100N 50/100) | 12 | 0,05 | 0,60 | si | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/condensador_ceramico_multicapa_100_nf_50_100_v_z5u_20_-22986) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Disponible. |
| C17, C18 | Condensador cerámico de 100 nF y 50 V. Cerámico 100 nF, 50/100 V (Z5U-5 100N 50/100): el mismo de arriba | 2 | 0,05 | 0,10 | si | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/condensador_ceramico_multicapa_100_nf_50_100_v_z5u_20_-22986) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Disponible. |
| C21 | Condensador de 1 uF (cerámico X7R o de película). Kemet X7R 1 uF, 50 V (C3X7R 1,0UB50) | 1 | 0,51 | 0,51 | si | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/kerko_de_varias_capas_1uf_50v_125_c_-393661) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Disponible. |
| C22 | Condensador cerámico de 10 nF. X7R 10 nF, 100 V (X7R-5 10N) | 1 | 0,05 | 0,05 | si | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/mlcc_10n_100v_rm5_x7r_10_-22866) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Disponible. |

Subtotal del grupo: **6,59 €**

### Montaje y cables

| Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | Vuela | Tienda | Nota |
|---|---|---:|---:|---:|:--:|---|---|
| S1, S2 | Interruptor deslizante. Interruptor deslizante subminiatura SPDT NK 236 (10 mm de largo, 6 mm de alto) | 2 | 1,50 | 3,00 | si | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/interruptor_deslizante_subminiatura_1x_um_recto-27898) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Disponible. Mide 10 x 6 mm (el modelo 3D usa 9 x 4 mm): ver hardware/medidas-componentes.csv. La masa de 7 g incluye el tapón de armado, el zumbador y los LED. |
| J1 | Tapón de armado. Cabecera de 2 pines (de la tira de pines) con puente (jumper) de 2,54 mm | 1 | 0,02 | 0,02 | si | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/puente_de_cortocircuito_negro_rm_2_54-9017) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Disponible. Solo el puente (los 2 pines salen de la tira de pines). Debe ser fácil de quitar y de ver. |
| — | Dos PCB a medida. JLCPCB, dos diseños, 5 + 5 placas (pedido mínimo): 2 caras, 50,8 x 60,96 x 1,6 mm, estaño sin plomo | 1 | 7,25 | 7,25 | si | [JLCPCB (China)](https://cart.jlcpcb.com/quote) | NO PEDIR TODAVÍA: la v1.0 tiene mal las huellas de U2, U3, U4 y U5; se espera la v1.1 y las medidas de las piezas. Precio leído el 24 de diciembre de 2026: 6,40 USD, 7,25 EUR con IVA. Es el pedido entero; las dos placas que vuelan salen por 1,45 EUR. Con envío rápido y aduana, 38,07 EUR en total. Pedir como muy tarde el 14 de enero de 2027. Sustituye a las placas perforadas (plan B). |
| — | Cables de baja tensión. Cable de silicona de 30 AWG (Ø 0,8 mm), 6 colores x 2 m (Adafruit 2001 a 2006) | 1 | 5,45 | 5,45 | si | [Adafruit (EE. UU.)](https://www.adafruit.com/product/2051) | Para todos los cables menos el camino de la batería. Con uno más grueso no pasan todos. 0,75 USD cada color. El precio viene del informe de la v4: son 4,50 USD más el 21 % de IVA, sin pasar a euros (serían unos 4,7 EUR). La masa de 5,6 g (calculada) incluye las soldaduras y la antena. |
| — | Cable de la batería. Kit de cable de silicona de 22 AWG (0,32 mm2), 5 colores x 10 m (QWORK) | 1 | 15,45 | 15,45 | si | [Amazon.es](https://www.amazon.es/dp/B0BTBBV5FK) | Ficha de Amazon.es abierta el 23 de diciembre de 2026, en stock. Solo hacen falta unos centímetros de rojo y negro para el camino de la batería (hasta 1,85 A), y el hilo de antena. Es un kit grande: un trozo suelto de 22 AWG de silicona sale mucho más barato. |
| — | Contacto positivo de la 18650. Contacto de lámina Keystone 209 | 1 | 0,39 | 0,39 | si | [DigiKey España](https://www.digikey.es/es/products/detail/keystone-electronics/209/151583) | 0,32 EUR sin IVA, 0,39 con IVA; existencias 46.477, leído el 24 de diciembre de 2026. Los contactos de muelle no caben en altura. |
| — | Contacto negativo de la 18650. Tira de níquel puro de 0,15 x 8 mm | 1 | 12,10 | 12,10 | si | [eBay.de](https://www.ebay.de/itm/226892171404) | Precio del informe de la v4 (23 de diciembre de 2026). Es también el cable W02. Comprobar que sea níquel puro y no acero niquelado, y el envío a España. |
| — | Tiras de pines y conectores. 2 tiras macho SL 1X36G (0,30 EUR) y 2 hembra BL 1X20G (1,01 EUR) | 1 | 2,62 | 2,62 | si | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/regleta_de_clavijas_de_36_polos_recta_rm_2_54-19504) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Disponible. El enlace es de la tira macho; la hembra es https://www.reichelt.com/es/es/shop/producto/regleta_de_conectores_hembra_de_20_polos_recta_rm_2_54-6072. Su masa está en el grupo de 9 g de pasivos de masa.csv. |
| — | Enchufe del hilo. Tira de pines torneados macho y hembra de 2,54 mm | 1 | 3,00 | 3,00 | si | Por decidir (sin tienda fiable) | precio estimado. Sin enlace. Sirve para enchufar el cable W44 al hilo, porque ahí no llega el soldador. |
| — | Tornillería M3. Kit de 280 tornillos y tuercas M3 de acero inoxidable con caja | 1 | 24,99 | 24,99 | si | [Amazon.es](https://www.amazon.es/dp/B09DPJVZT9) | Ficha de Amazon.es abierta el 23 de diciembre de 2026, en stock. La v4 solo usa 2 tornillos M3 x 8 avellanados y 6 tuercas: comprobar que el kit los trae. En una ferretería salen mucho más baratos. |

Subtotal del grupo: **74,27 €**

### Estructura

| Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | Vuela | Tienda | Nota |
|---|---|---:|---:|---:|:--:|---|---|
| — | Filamento PLA de 1,75 mm. eSUN PLA Basic 1,75 mm, 1 kg, blanco frío | 1 | 13,99 | 13,99 | si | [Amazon.es](https://www.amazon.es/dp/B0CR1DBBFM) | Ficha de Amazon.es abierta el 23 de diciembre de 2026, en stock, vendido por eSUN. El enlace anterior (LDLC) decía que el producto ya no está a la venta. La masa de 121,1 g (calculada) es la de las 8 piezas impresas que vuelan, no la de la bobina. |
| — | Varilla roscada M3 de acero. Varilla M3 de acero zincado, 1 m (se cortan 2 trozos), con tuercas | 1 | 1,06 | 1,06 | si | [Schraubenking (Austria)](https://www.schraubenking.at/M3-x-1000mm-Gewindestange-DIN975-Stahl-verzinkt-FKL48-P003965) | Enlace de ejemplo (no hace falta esta tienda). Ficha abierta el 23 de diciembre de 2026: varilla M3 x 1000 mm DIN 975 de acero zincado FKL 4.8, 1,06 EUR, con «lagernd». No se comprobó el envío a España (el envío gratis es solo para AT y DE desde 99 EUR). Es acero zincado, no inoxidable. Se cortan 2 trozos de 118,8 mm. Sujetan el paracaídas. En ferretería cuesta lo mismo. La de Amazon.es figuraba «No disponible». |
| — | Tuercas de ojo M3. Tuerca de ojo M3 de acero inoxidable, tipo DIN 582 (2 unidades) | 1 | 5,55 | 5,55 | si | [GS Products (Reino Unido)](https://gsproducts.co.uk/stainless-steel-lifting-eye-nuts-din-582-a4-marine-grade) | Precio del informe de la v4 para las dos (23 de diciembre de 2026); la ficha da 1,19 GBP cada una, así que puede sobrar algo. De ellas tira el paracaídas: ensayar con 5,1 kg. PENDIENTE: envío y aduana desde el Reino Unido. |
| — | Pegamento, barniz y bridas. Cianoacrilato WIKO SG100LL (3,55 EUR), barniz TESLANOL 26027 (6,46 EUR), bridas IMT46401 (0,86 EUR) | 1 | 10,87 | 10,87 | si | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/lata_de_barniz_aislante_y_protector_con_200_ml-408936) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. El enlace es del barniz. Pegamento: https://www.reichelt.com/es/es/shop/producto/adhesivo_en_segundos_super_glue_100ll_endurecimiento_ra-390818 (disponible). Bridas de 100 x 2,5 mm (bolsa de 100): https://www.reichelt.com/es/es/shop/producto/bridas_de_cable_100_x_2_5_mm_transparentes_en_bolsas_de_100_pi-361851 |
| — | Silicona neutra. Soudal transparente, 290 ml | 1 | 5,39 | 5,39 | si | [Leroy Merlin (España)](https://www.leroymerlin.es/productos/silicona-multiuso-neutra-soudal-290-ml-transparente-82530172.html) | Para el separador y la tapa de la caja de alta tensión. Tiene que ser NEUTRA: la ácida (huele a vinagre) ataca el cobre. La masa de 3 g (estimada) incluye el pegamento, el barniz y el fijador. |

Subtotal del grupo: **36,86 €**

### Paracaídas

| Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | Vuela | Tienda | Nota |
|---|---|---:|---:|---:|:--:|---|---|
| — | Tela ripstop de nailon. Ripstop de nailon 40D, 48 g/m2, 14 piezas de 155 x 91 cm (emma kites) | 1 | 13,99 | 13,99 | si | [Amazon.es](https://www.amazon.es/dp/B00ZPR32XA) | Precio visible el 23 de diciembre de 2026: 13,99 EUR por 14 piezas de colores; no se comprobó el botón de compra. Con una pieza basta. 48 g/m2 es el valor que usa masa.csv. No se encontró 40 g/m2 en nailon. La masa de 15 g es del conjunto: tela, cuerdas, giratorio y mosquetón. |
| — | Cuerda del paracaidas. Paracord de 2 mm, 30 m (Brotree) | 1 | 7,99 | 7,99 | si | [Amazon.es](https://www.amazon.es/dp/B07K462LD4) | Precio visible el 23 de diciembre de 2026: 7,99 EUR; no se comprobó el botón de compra. La ficha da 90 kg de carga de rotura (dato del vendedor): sobra frente a los 50 N de R7. Se usan 5 m. |
| — | Giratorio. Giratorios de pesca con cierre, 50 piezas, tallas 7-12 (9Tong) | 1 | 11,99 | 11,99 | si | [Amazon.es](https://www.amazon.es/dp/B088BGHPBQ) | Ficha de Amazon.es abierta el 23 de diciembre de 2026, en stock, pero son 50 unidades. La talla 8 da 24 lb (unos 107 N, dato del vendedor), más que los 50 N pedidos; el precio mostrado es el de la variante por defecto, comprobar el de la talla elegida. |
| — | Mosquetón. Mosquetón de 5,5 x 3 cm, carga máxima de 25 kg (8 g) | 1 | 11,94 | 11,94 | si | [Amazon.es](https://www.amazon.es/dp/B0752XZGRR) | Ficha de Amazon.es abierta el 23 de diciembre de 2026, en stock. La carga de 25 kg es dato del vendedor (sobra frente a 50 N). |

Subtotal del grupo: **45,91 €**

### Estación de tierra

| Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | Vuela | Tienda | Nota |
|---|---|---:|---:|---:|:--:|---|---|
| T-U1 | Placa ESP32 de 30 pines. Joy-it NodeMCU ESP32 de 30 pines (SBC-NODEMCU-ESP32) | 1 | 7,42 | 7,42 | no | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/modulo_wifi_y_bluetooth_nodemcu_esp32-219897) | Primera compra. Con microUSB, no la variante USB-C. Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Disponible. Mismo modelo que U4. |
| T-U2 | Radio LoRa 433 MHz con adaptador. Ai-Thinker Ra-02 (SX1278, 433 MHz) con placa adaptadora (paquete de 2, TECNOIOT) | 1 | 21,38 | 21,38 | no | [Amazon.es](https://www.amazon.es/dp/B07RD2JV7Y) | Paquete de 2 a 21,38 EUR: una se usa y la otra queda de repuesto de tierra. Con adaptador, porque aquí no hay PCB. No corre prisa. Ficha de Amazon.es abierta el 23 de diciembre de 2026, en stock. |
| T-J1 | Conector SMA hembra. Conector SMA hembra acodado para placa, 50 ohmios (DELOCK 65845) | 1 | 3,51 | 3,51 | no | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/conector_hembra_sma_90_pcb-259389) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Disponible. |
| T-C1 | Condensador electrolítico de 47 uF y 16 V. Electrolítico radial 47 uF, 16 V (RAD 47/16) | 1 | 0,05 | 0,05 | no | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/elko_radial_47_microf_16_v_rm_2_0_85_c_2000_h_20_-15142) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Disponible. |
| T-C2 | Condensador cerámico de 100 nF. Cerámico 100 nF, 50/100 V (Z5U-5 100N 50/100) | 1 | 0,05 | 0,05 | no | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/condensador_ceramico_multicapa_100_nf_50_100_v_z5u_20_-22986) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Disponible. |
| — | Yagi: cable coaxial. RG-174 de 50 ohmios, anillo de 5 m (Ø 2,8 mm) | 1 | 3,05 | 3,05 | no | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/cable_coaxial_rg_174_50_ohmios_anillo_de_5_m_-25244) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Disponible. Sustituye al RG-316 de WiMo (no disponible); el RG-174 vale. Sobran unos 3 m. Es 1 anillo, no por metro. |
| — | Yagi: conector SMA macho. SMA macho para engarzar RG-174/RG-316 con tubo termorretráctil (DELOCK 91780) | 1 | 5,29 | 5,29 | no | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/sma_macho_para_engarzar_rg-174_rg-316_con_tubo_termorretractil-418690) | Precio con IVA leído en la ficha abierta el 23 de diciembre de 2026. Disponible. Es de ENGARZAR: hace falta una crimpadora (o un taller que la tenga). El BKL 0409076 de soldar estaba agotado. |
| — | Yagi: varilla o tubo de aluminio. Varilla redonda de aluminio de Ø 4 mm x 1 m (STANDERS), de la que salen los 3 elementos | 1 | 5,00 | 5,00 | no | [Leroy Merlin (España)](https://www.leroymerlin.es/productos/perfil-forma-de-redondo-de-aluminio-en-bruto-gris-standers-4-mm-x-l-1-m-87825796.html) | precio estimado. La ficha de Leroy Merlin dio error 403 y solo se vio un resultado de búsqueda que además se contradecía (material polipropileno o aluminio): el enlace es un ejemplo sin comprobar, sin precio. Vale cualquier varilla de aluminio de 4 mm de una ferretería. |
| — | Yagi: brazo (boom). Tubo cuadrado de aluminio de 15 x 15 x 1,5 mm, 1 m (PRIOstahl) | 1 | 2,74 | 2,74 | no | [Amazon.es](https://www.amazon.es/dp/B0CF23X23L) | Ficha de Amazon.es abierta el 23 de diciembre de 2026, en stock. Se cortan unos 400 mm. Una Yagi comercial para 432 MHz (EAntenna 432LFA en https://www.wimo.com/es/eantenna-432lfa-yagi) no tiene precio en el resultado. |

Subtotal del grupo: **48,49 €**

### Repuestos y ensayos

| Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | Vuela | Tienda | Nota |
|---|---|---:|---:|---:|:--:|---|---|
| — | Generador ionizador de repuesto. El mismo modelo que U10 | 1 | 12,89 | 12,89 | no | [Amazon.es](https://www.amazon.es/dp/B0869Q6N6N) | El mismo modelo que U10 (mismas dudas: sin hoja de datos del fabricante, probar en P2). Son 2 generadores en total. |
| — | Radio de repuesto. El mismo modelo que U5 | 1 | 10,13 | 10,13 | no | [DigiKey España](https://www.digikey.es/es/products/detail/ai-thinker/RA-02/16688840) | Primera compra. Desoldar una radio de la PCB es difícil: conviene tener otra. |
| — | Latiguillo de repuesto. El mismo modelo que el de U5 | 1 | 4,94 | 4,94 | no | [DigiKey España](https://www.digikey.es/es/products/detail/taoglas-limited/CAB-011/2332725) | Primera compra. El conector se gasta si se pone y se quita muchas veces. |
| — | Transistor y fusibles de repuesto. 1 IRFU9024NPBF, 1 MF-R185 y 1 MF-R050 | 1 | 3,61 | 3,61 | no | [DigiKey España](https://www.digikey.es/es/products/detail/infineon-technologies/IRFU9024NPBF/812405) | Primera compra. Opcional. El enlace es el del transistor; los fusibles, los de F1 y F2. |
| — | Celda 18650 de repuesto. Samsung INR18650-30Q (el segundo del paquete de 2) | 1 | 8,44 | 8,44 | no | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/celda_industrial_18650_3_6_v_3000_mah_sin_proteccion_-261045) | Es la segunda celda del mismo paquete de 2 que BT1 (16,88 EUR en total). |
| — | Elevador ajustable para el ensayo P2. Módulo MT3608 de 2 A, ajustable (SKU 000939) | 1 | 2,00 | 2,00 | no | [Tinytronics (Países Bajos)](https://www.tinytronics.nl/en/power/voltage-converters/boost-(step-up)-converters/dc-dc-adjustable-step-up-boost-converter-mt3608-2a) | NO VUELA. Hace falta para probar el ionizador a 9, 10, 11 y 12 V: el elevador del CanSat es de 12 V fijos. 2,00 EUR con IVA, en almacén según un resumen de la ficha (no se pudo abrir con el navegador de pruebas), unos 37 x 17 mm. En Amazon.es casi todos los MT3608 figuran «No disponible». Ajustar a 12,0 V con el tornillo ANTES de conectar el generador (la ficha avisa de girar el potenciómetro a tope antes de dar tensión). Envío a España: unos 13,15 EUR sin IVA, compartido con el BME280. |

Subtotal del grupo: **42,01 €**

### Herramientas y consumibles

| Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | Vuela | Tienda | Nota |
|---|---|---:|---:|---:|:--:|---|---|
| — | Cargador de 18650. XTAR VC2SL (USB-C, 2 ranuras, corte a 4,2 V) | 1 | 22,95 | 22,95 | no | [Amazon.es](https://www.amazon.es/dp/B0BPLZHRJJ) | Ficha de Amazon.es abierta el 23 de diciembre de 2026, en stock. El XTAR VC4 de Satkit del enlace anterior figuraba «no disponible en stock». |
| — | Balanza de 0,001 g. Kern PFB 200-3 (200 g, legibilidad 0,001 g) | 1 | 390,00 | 390,00 | no | [RS España](https://es.rs-online.com/web/p/balanzas/0920138) | Precio indicativo de un resultado de búsqueda: la ficha de RS dio error 403 el 23 de diciembre de 2026, no se pudo comprobar nada y no se sabe si incluye IVA. Es la partida más cara: ver si el instituto ya tiene una. |
| — | Balanza para el CanSat entero. Báscula de bolsillo de 500 g con 0,1 g (Em Home) | 1 | 8,65 | 8,65 | no | [Amazon.es](https://www.amazon.es/dp/B07BZKFXZV) | Ficha de Amazon.es abierta el 23 de diciembre de 2026, en stock. Preguntad antes si el instituto ya tiene una. |
| — | Varilla de descarga. Varilla metálica con mango aislante y cable a masa con pinza | 1 | 6,00 | 6,00 | no | Hecho en el taller | precio estimado. Sin enlace: se hace en el taller con una varilla metálica, un mango aislante y un cable con pinza; su coste es una estimación. |
| — | Estaño. Estaño sin plomo Sn99,3Cu0,7 con núcleo de colofonia, 0,8 mm, 100 g (GTSE) | 1 | 16,29 | 16,29 | no | [Amazon.es](https://www.amazon.es/dp/B08GGBT378) | Ficha de Amazon.es abierta el 23 de diciembre de 2026, en stock. Es caro para 100 g: vale cualquier estaño de 0,8 mm con fundente. |
| — | Consumibles de taller. Trenza desoldadora GB 45245 (1,78 EUR) y surtido de termorretráctil DELOCK 86271 (5,44 EUR) | 1 | 12,00 | 12,00 | no | [Reichelt (Alemania)](https://www.reichelt.com/es/es/shop/producto/surtido_de_tubos_termorretractiles_negro_100_piezas-152924) | precio estimado. Solo la trenza y el termorretráctil tienen enlace (trenza: https://www.reichelt.com/es/es/shop/producto/trenza_de_desoldar_cobre_1_mm_x_1_5_m-335299, disponible). Fundente, alcohol isopropílico y cinta Kapton no se enlazaron: el alcohol de Reichelt sale a 15,35 EUR el litro, mejor de farmacia o ferretería. |

Subtotal del grupo: **455,89 €**

## Qué mirar antes de comprar

Los errores típicos, de los más graves a los menos:

1. **Generador ionizador.** Tiene que ser de **12 V**, con salida **continua negativa de −6 a −8 kV** y unos 42 × 25 × 21 mm. No sirven los módulos de 3,7 V y «400 kV», que dan pulsos, ni los bipolares (dan iones positivos y negativos), ni los de 9,5 kV. Un módulo de 7,5 kV que salió en la búsqueda mide unos 28 × 56 × 30 mm, así que no es este. El módulo elegido (Amazon.es, 12,89 €) **no tiene hoja de datos del fabricante**: solo la ficha del vendedor (12 V, −6 a −8 kV continua, 42 × 25 × 21 mm). Alguna reseña dice que no arranca con poca corriente: hay que probarlo (prueba P2). Con hoja de datos hay el Mornsun HO5-N502D-C (12 V, −4 a −6 kV, 37 × 23 × 15 mm, 25 g), que da menos tensión.
2. **BME280, no BMP280.** El BMP280 mide presión y temperatura, pero no humedad. Mirad que el anuncio ponga BME280 y 3,3 V, y comprobad al recibirlo que da humedad. Una tienda avisaba de que una placa con la serigrafía BME/BMP280 podía llevar otro chip.
3. **Resistencias de 1 GΩ.** Cada una tiene que aguantar 10 kV: la Ohmite Slim-Mox SM104031007FE. Una resistencia normal de 1 GΩ solo aguanta unos cientos de voltios y saltaría.
4. **Resistencias VR37 de 330 kΩ.** Son de 3,5 kV; una de 0,25 W corriente no vale para la hoja de alta tensión.
5. **Cable de alta tensión.** Aislamiento de 15 kV o más y funda encima. Un cable de silicona «normal» es de unos 500 V.
6. **Placa de protección 1S.** Solo protección (cuatro contactos B+, B−, P+, P−), de 3 A. No la confundáis con un módulo cargador TP4056.
7. **Celda Samsung 30Q sin protección incorporada.** La versión protegida es más larga y no cabe de pie en la lata. Nada de LiPo (R3). La página de Reichelt trae la hoja de datos de Samsung SDI (máx. 48,0 g, 65,0 mm de alto, 18,4 mm de diámetro).
8. **Módulo microSD de 3,3 V sin regulador de 5 V.** Los módulos habituales llevan regulador y adaptador de nivel pensados para 5 V; alimentados a 3,3 V funcionan mal. La Adafruit 4682 sí es de 3 V.
9. **BN-220.** Solo se encontró en UpgradeRC (31,99 €, el vendedor lo sirve desde su proveedor; Maxterdrone estaba agotado y Amazon.es «No disponible»). Si no llega, el Adafruit PA1010D encaja sin cambiar circuito ni programa pero mide 25,5 × 25,4 × 8,2 mm (ver la nota de U9). Evitad el BN-220T, el «Dual» con brújula y el GY-NEO6MV2, que pesa 16-22 g. **Falta la hoja de datos del fabricante (Beitian):** solo hay fichas de vendedores; pedidla al comprar.
10. **Los dos Pololu.** U2 es el U3V16F5 (artículo 4941, 5 V) y U3 es el U3V16F12 (artículo 4945, 12 V). Por fuera son iguales: marcadlos al abrir la bolsa. Si se cambian, entran 12 V donde van 5.
11. **IRFU9024N.** Es de **canal P** y de patillas (IPAK, con U). El IRFR9024N es el mismo, pero para soldar en superficie: no vale.
12. **P6KE15A y P6KE18CA.** La A es unidireccional (D4) y la CA, bidireccional (D7). No las cambiéis.
13. **ESP32 de 30 pines.** Las de 38 pines tienen otra distribución y no encajan en la PCB. Tiene que ser la Joy-it con microUSB, con las filas de pines a 25,25 mm. Hay otras de 30 pines con las filas a 22,86 mm: esas tampoco entran.
14. **Ra-02 de 433 MHz.** Hay versiones de 868 y 915 MHz con el mismo aspecto. Para el CanSat, la Ra-02 **suelta** con conector IPEX, que va soldada a la PCB. Para la estación de tierra, la que trae placa adaptadora.
15. **Nicrom de 0,05 mm y desnudo.** El de 0,06 mm o el esmaltado cambian el diseño.
16. **Tubo de aluminio de 4 mm.** Comprobad que 4 mm sea el diámetro exterior y que sea tubo, no varilla maciza. El de la lista es de 4 × 2 mm (pared de 1 mm, no de 0,5 mm): el anillo pesa unos 1,5 g más.
17. **MT3608.** Ya no vuela: es para probar el ionizador de 9 a 12 V (P2). Se regula con el generador desconectado.
18. **Envíos.** Adafruit y DigiKey son de EE. UU., GS Products del Reino Unido y JLCPCB de China (aduana, IVA y plazos). Tinytronics (BME280 y MT3608) cobra unos 13,15 € sin IVA de envío a España por 8 € de piezas. Pedid de una vez todo lo de DigiKey: el envío son 25 € si no se llega a 75. Comparad el precio total con envío. Un tubo de 4 × 0,5 mm y una varilla de nailon M3 no aparecieron en ninguna tienda consultada.
19. **Balanza.** Tiene que leer 0,001 g. Con 0,01 g el error es tan grande como el empuje que se busca. Preguntad antes si el instituto ya tiene una.

## Qué datos quedan sin comprobar

- No se pudo abrir la ficha de TME, Farnell, Mouser, RS, eBay, Leroy Merlin y Maxterdrone (errores 403, 429 o 503); de DigiKey y Tinytronics solo se tiene el resumen de un lector de páginas.
- Del generador ionizador no hay hoja de datos del fabricante, solo la ficha del vendedor: hay que probarlo (prueba P2). Tampoco la hay del cable de alta tensión de 20 kV.
- En Amazon.es, la tela, el paracord, el tubo de aluminio y la cinta de cobre solo mostraban precio, sin comprobar el botón de compra.
- Si Adafruit, Tinytronics y Amazon.de envían a España no figuraba en todas sus fichas.
- La masa de los componentes pequeños (unos 9 g) no está repartida por líneas: está en [`solucion-pcb-masa.csv`](../mecanica/render/informe/solucion-pcb-masa.csv).
- `hardware/masa.csv` y `hardware/medidas-componentes.csv` siguen con las piezas anteriores (placas perforadas, MT3608, IRF9540N y ESP32 de 48 × 26 mm). Se cambiarán con la PCB v1.1.
