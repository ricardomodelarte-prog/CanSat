# Lista de la compra del CanSat

> Archivo generado por `tools/lista_de_compra.py` a partir de [`lista-de-materiales.csv`](lista-de-materiales.csv). No lo edites a mano: cambia el CSV y ejecuta `python tools/lista_de_compra.py`. Precios con IVA leídos el 23 y el 24 de diciembre de 2026 (salvo los marcados *est.* y la balanza de 0,001 g). Todo el detalle está en la [lista de materiales](lista-de-materiales.md).

## Resumen

Cinco cuentas que no hay que mezclar. Solo la primera tiene límite:

| Cuenta | Total | ¿Cuenta para los 500 €? |
|---|---:|---|
| **1. Lo que vuela** (con lo que ya tenemos) | **395,84 €** | **Sí.** Quedan 104,16 € |
| 2. Estación de tierra | 48,49 € | No |
| 3. Repuestos y ensayos | 45,46 € | No |
| 4. Herramientas y consumibles, con la balanza de 390,00 € | 455,89 € | No |
| 5. Envíos y aduanas que hemos podido leer (faltan 9 tiendas) | 98,19 € | No (**supuesto**) |

| Dinero que hay que gastar | Total |
|---|---:|
| Piezas, sin la balanza de 390,00 € | 548,26 € |
| Piezas y envíos leídos, sin esa balanza | **646,45 €** |
| Piezas y envíos leídos, con esa balanza | 1.036,45 € |

- **Son cifras calculadas:** no hay nada comprado.
- Que los envíos no cuentan para los 500,00 € lo suponemos nosotros. [PENDIENTE: preguntarlo a la organización]
- Si 500,00 € fueran **todo el dinero del equipo**, contando los envíos leídos: sin la balanza, **faltan 146,45 €**; con ella, **faltan 536,45 €**.

**Ojo antes de fiarse de las cifras:**

- Los **precios de las piezas no llevan envío** (ni el IVA de importación de lo que viene de fuera de la UE).
- **39,00 € son precios estimados** (marcados con *est.*): un valor razonable, no la oferta de una tienda.
- **3 de 98 líneas no tienen enlace de compra:** Funda para el cable de alta tensión, Enchufe del hilo, Varilla de descarga. Los motivos están en la nota de cada línea del CSV.
- El **GPS BN-220** solo se encontró en UpgradeRC (31,99 €, «In stock at supplier»): ya no hay que cambiar de modelo, pero es caro y su envío no se vio.
- Varias líneas son de un paquete mayor que lo que se usa (BMS ×5, Ra-02 ×2, celdas ×2, PCB ×10, tornillería ×280, giratorios ×50, tela ×14): el precio es el del paquete.
- Datos leídos por resumen de un lector de páginas (no directamente): buena parte de DigiKey y Tinytronics. Las fichas de Mouser, Farnell, RS, eBay y Leroy Merlin no se pudieron abrir.

## Lo urgente: la primera compra

Hay que tener estas piezas en la mano **antes** de pedir las PCB, para medirlas. **Fecha límite: domingo 27 de diciembre de 2026.** Los pasos y las medidas están en la [hoja de la primera compra](../docs/primera-compra.md).

| Referencias | Pieza y modelo | Tienda | Total |
|---|---|---|---:|
| U5 | Radio LoRa 433 MHz. Ai-Thinker RA-02 suelta (SX1278, 433 MHz, conector IPEX), sin placa adaptadora | DigiKey | 10,13 € |
| — | Latiguillo de la radio. Taoglas CAB.011: U.FL (IPEX MHF1) a SMA, cable de 1,13 mm, 95 mm | DigiKey | 4,94 € |
| U7 | Conversor analógico-digital de 16 bits. Módulo ADS1115 de 16 bits, dirección 0x48 (SATKIT) | Amazon.es | 5,27 € |
| U2 | Elevador de 5 V. Pololu U3V16F5 (artículo 4941), 5 V fijos | Opencircuit (Países Bajos) | 14,25 € |
| U3 | Elevador de 12 V. Pololu U3V16F12 (artículo 4945), 12 V fijos | Opencircuit (Países Bajos) | 14,25 € |
| — | Conector del generador (J2). Molex 2181130202: cable PicoBlade de 2 polos, hembra a macho, ya engastado, 225 mm, 28 AWG | DigiKey | 3,45 € |
| Q1, Q2 | Transistor MOSFET de canal P. Infineon IRFU9024NPBF (IPAK de patillas, -55 V, 11 A, canal P) | DigiKey | 4,94 € |
| F1 | Fusible rearmable de 1,85 A. Bourns MF-R185 (30 V, disco de 12 x 3 mm) | DigiKey | 0,62 € |
| F2 | Fusible rearmable de 0,5 A. Bourns MF-R050 (60 V, disco de 7,9 mm) | DigiKey | 0,52 € |
| T-U1 | Placa ESP32 de 30 pines. Joy-it NodeMCU ESP32 de 30 pines (SBC-NODEMCU-ESP32) | Reichelt (Alemania) | 7,42 € |
| — | Radio de repuesto. El mismo modelo que U5 | DigiKey | 10,13 € |
| — | Latiguillo de repuesto. El mismo modelo que el de U5 | DigiKey | 4,94 € |
| — | Conector del generador de repuesto. El mismo modelo que J2 | DigiKey | 3,45 € |
| — | Transistor y fusibles de repuesto. 1 IRFU9024NPBF, 1 MF-R185 y 1 MF-R050 | DigiKey | 3,61 € |
| | **Suma, sin envíos** | | **87,92 €** |

Los repuestos del transistor y los fusibles son opcionales. En las tablas de abajo, todas estas piezas van marcadas con **1.ª compra**: no las pidáis dos veces.

## No comprar todavía

| Referencias | Pieza y modelo | Precio previsto | Por qué |
|---|---|---:|---|
| — | Dos PCB a medida. JLCPCB, dos diseños, 5 + 5 placas (pedido mínimo): 2 caras, 50,8 x 60,96 x 1,0 mm, estaño sin plomo | 7,25 € | Ni la v1.0 ni la v1.1. Se pide la **v1.2**, de 1,0 mm, después de medir las piezas: mejor el 11 de enero, como muy tarde el **14**. Si sale mal, otra tanda como muy tarde el 28 de enero |

Son **7,25 €** y ya están contados en el resumen.

**No se compran placas perforadas para volar:** no caben con las medidas reales. Para probar en la mesa vale cualquiera que haya en el instituto.

## Antes de comprar: preguntar en el instituto

**Balanza de 0,001 g.** Hace falta porque el empuje es de unos 0,12 g y la hipótesis predice un cambio del 9-10 %, unos 0,012 g.
Con una balanza de 0,01 g ese cambio sería un solo paso de la pantalla: no se podría medir.

1. **Primera opción:** pedirla prestada en el laboratorio de Química (0 €).
2. Si no hay, una balanza de joyería de 0,001 g (unos 30-60 €, **precio supuesto**). Hay que comprobarla con pesas de calibración y mirar que aguante el peso de la cabeza del propulsor con su soporte.
3. O la de la lista de materiales (390,00 €, precio indicativo).

La balanza para el CanSat entero y el cargador de 18650 puede que también los tengan ya.

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | — | Balanza de 0,001 g. Kern PFB 200-3 (200 g, legibilidad 0,001 g) | 1 | 390,00 € | 390,00 € | no | [ver](https://es.rs-online.com/web/p/balanzas/0920138) | Solo si no la prestan. Sin comprobar: la ficha de RS no abrió y no se sabe si el precio incluye IVA |
| [ ] | — | Balanza para el CanSat entero. Báscula de bolsillo de 500 g con 0,1 g (Em Home) | 1 | 8,65 € | 8,65 € | no | [ver](https://www.amazon.es/dp/B07BZKFXZV) | Al menos 500 g con 0,1 g |
| [ ] | — | Cargador de 18650. XTAR VC2SL (USB-C, 2 ranuras, corte a 4,2 V) | 1 | 22,95 € | 22,95 € | no | [ver](https://www.amazon.es/dp/B0BPLZHRJJ) | Otro modelo vale si corta a 4,2 V. El XTAR VC4 de antes no estaba disponible |

Subtotal: **421,60 €** (sin la balanza de 0,001 g: 31,60 €)

## Pedidos por tienda

92 líneas en 14 tiendas, más las de «Tienda de electrónica cualquiera o taller». Suman **509,41 €**, con la primera compra dentro. Cada tienda cobra su envío aparte.

### Amazon.es

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | U1 | Placa de protección 1S. BMS 1S 3 A (DW01 + FS8205 según el vendedor), 4 pads B+ B- P+ P-, paquete de 5 (TECNOIOT) | 1 | 10,36 € | 10,36 € | sí | [ver](https://www.amazon.es/dp/B07T61B7RY) | Paquete de 5 (10,36 €). Solo protección (B+ B- P+ P-), no un cargador TP4056. Probar que corte antes de volar: una reseña dice que no cortó |
| [ ] | U7 | Conversor analógico-digital de 16 bits. Módulo ADS1115 de 16 bits, dirección 0x48 (SATKIT) | 1 | 5,27 € | 5,27 € | sí | [ver](https://www.amazon.es/dp/B07DSXDS4C) | **1.ª compra.** El de **28 x 17 mm** (hay otro de 30 x 20). Comprobar que sea ADS1115 y no ADS1015. El envío suma unos 4 € |
| [ ] | AE1 | Hilo de antena de 165 mm. Cable flexible de silicona de 0,5 mm2 aprox. | 1 | 0,00 € | 0,00 € | sí | [ver](https://www.amazon.es/dp/B0BTBBV5FK) | Sale del kit de cable de silicona (sin coste aparte) |
| [ ] | U10 | Generador ionizador de 12 V. Módulo generador negativo de 12 V, -6 a -8 kV continua, 42 x 25 x 21 mm, 39-44 g (B0869Q6N6N) | 1 | 12,89 € | 12,89 € | sí | [ver](https://www.amazon.es/dp/B0869Q6N6N) | **Sin hoja de datos del fabricante: probarlo en P2 antes de fiarse.** 12 V, continua negativa de -6 a -8 kV, 42 x 25 x 21 mm. No el de 3,7 V y 400 kV |
| [ ] | — | Hilo de nicrom de 0,05 mm. Ni80Cr20 de 0,05 mm, bobina de 10 m (ficha de Amazon.es) | 1 | 8,00 € | 8,00 € | sí | [ver](https://www.amazon.es/dp/B0922T9HVK) | Bobina de 10 m (bastan unos 130 mm). Comprobar que sea DESNUDO: la ficha no lo dice |
| [ ] | — | Tubo de aluminio de 4 mm para el anillo. Tubo de aluminio de 4 mm exterior x 2 mm interior (pared 1 mm), 300 mm, paquete de 3 (sourcing map) | 1 | 11,99 € | 11,99 € | sí | [ver](https://www.amazon.es/dp/B09HB8DVTV) | Pared de 1 mm (no existe de 0,5 mm): mismo diámetro exterior, el anillo pesa 1,5 g más |
| [ ] | — | Cinta de cobre. Cinta de cobre adhesiva conductora de 10 mm x 20 m (Qrity) | 1 | 8,59 € | 8,59 € | sí | [ver](https://www.amazon.es/dp/B0CQYK9ZMT) | 10 mm x 20 m, adhesiva y conductora. No se comprobó el botón de compra |
| [ ] | — | Cable de la batería. Kit de cable de silicona de 22 AWG (0,32 mm2), 5 colores x 10 m (QWORK) | 1 | 15,45 € | 15,45 € | sí | [ver](https://www.amazon.es/dp/B0BTBBV5FK) | Kit de 22 AWG: solo hacen falta unos centímetros de rojo y negro, y la antena. Un trozo suelto de silicona sale más barato |
| [ ] | — | Tornillería M3. Kit de 280 tornillos y tuercas M3 de acero inoxidable con caja | 1 | 24,99 € | 24,99 € | sí | [ver](https://www.amazon.es/dp/B09DPJVZT9) | Solo se usan 2 tornillos M3 x 8 avellanados y 6 tuercas: comprobar que el kit los trae. En una ferretería, mucho más barato |
| [ ] | — | Filamento PLA de 1,75 mm. eSUN PLA Basic 1,75 mm, 1 kg, blanco frío | 1 | 13,99 € | 13,99 € | sí | [ver](https://www.amazon.es/dp/B0CR1DBBFM) | Bobina de 1 kg. El enlace anterior (LDLC) ya no está a la venta |
| [ ] | — | Tela ripstop de nailon. Ripstop de nailon 40D, 48 g/m2, 14 piezas de 155 x 91 cm (emma kites) | 1 | 13,99 € | 13,99 € | sí | [ver](https://www.amazon.es/dp/B00ZPR32XA) | Nailon 40D de 48 g/m² (el valor de masa.csv), 14 piezas de 155 x 91 cm: basta una. No se comprobó el botón de compra |
| [ ] | — | Cuerda del paracaidas. Paracord de 2 mm, 30 m (Brotree) | 1 | 7,99 € | 7,99 € | sí | [ver](https://www.amazon.es/dp/B07K462LD4) | Paracord de 90 kg de rotura (dato del vendedor), 30 m. No se comprobó el botón de compra |
| [ ] | — | Giratorio. Giratorios de pesca con cierre, 50 piezas, tallas 7-12 (9Tong) | 1 | 11,99 € | 11,99 € | sí | [ver](https://www.amazon.es/dp/B088BGHPBQ) | Son 50 unidades; la talla 8 aguanta unos 107 N (dato del vendedor). Mirar el precio de la talla elegida |
| [ ] | — | Mosquetón. Mosquetón de 5,5 x 3 cm, carga máxima de 25 kg (8 g) | 1 | 11,94 € | 11,94 € | sí | [ver](https://www.amazon.es/dp/B0752XZGRR) | 25 kg de carga (dato del vendedor) |
| [ ] | T-U2 | Radio LoRa 433 MHz con adaptador. Ai-Thinker Ra-02 (SX1278, 433 MHz) con placa adaptadora (paquete de 2, TECNOIOT) | 1 | 21,38 € | 21,38 € | no | [ver](https://www.amazon.es/dp/B07RD2JV7Y) | Paquete de 2 con adaptador (21,38 €): solo para la estación de tierra. **No sirve para U5** |
| [ ] | — | Yagi: brazo (boom). Tubo cuadrado de aluminio de 15 x 15 x 1,5 mm, 1 m (PRIOstahl) | 1 | 2,74 € | 2,74 € | no | [ver](https://www.amazon.es/dp/B0CF23X23L) | Se cortan unos 400 mm de un tubo de 1 m |
| [ ] | — | Generador ionizador de repuesto. El mismo modelo que U10 | 1 | 12,89 € | 12,89 € | no | [ver](https://www.amazon.es/dp/B0869Q6N6N) | El mismo modelo que U10, con las mismas comprobaciones |
| [ ] | — | Estaño. Estaño sin plomo Sn99,3Cu0,7 con núcleo de colofonia, 0,8 mm, 100 g (GTSE) | 1 | 16,29 € | 16,29 € | no | [ver](https://www.amazon.es/dp/B08GGBT378) | Caro para 100 g: vale cualquier estaño de 0,8 mm con fundente |

Subtotal: **210,74 €** (18 líneas)

### Reichelt (Alemania)

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | BT1 | Celda Li-ion 18650. Samsung INR18650-30Q 3000 mAh, plana, sin protección (paquete de 2 con caja) | 1 | 8,44 € | 8,44 € | sí | [ver](https://www.reichelt.com/es/es/shop/producto/celda_industrial_18650_3_6_v_3000_mah_sin_proteccion_-261045) | Paquete de 2 celdas (16,88 €): una es BT1 y la otra el repuesto. Trae la hoja de datos de Samsung SDI. Sin protección; nada de LiPo. nkon es más barata (2,79 €) pero daba envío el 15-01-2027 |
| [ ] | — | Tarjeta microSD de 16 GB. Intenso microSDHC 16 GB clase 10 | 1 | 8,08 € | 8,08 € | sí | [ver](https://www.reichelt.com/es/es/shop/producto/tarjeta_de_memoria_microsdhc_de_16gb_intenso_clase_10-126587) | Vale cualquiera de 4 a 32 GB en FAT32 |
| [ ] | BZ1 | Zumbador activo de 5 V. HITPOINT PB12N23P05Q, zumbador activo de 5 V, 12 mm, 85 dB | 1 | 1,37 € | 1,37 € | sí | [ver](https://www.reichelt.com/es/es/shop/producto/dispositivo_de_senalizacion_de_cc_85_db_2300_hz_5_v-360869) | Es ACTIVO (no necesita circuito de control) |
| [ ] | Q3, Q4, Q5 | Transistor NPN. BC547B (TO-92) | 3 | 0,04 € | 0,12 € | sí | [ver](https://www.reichelt.com/es/es/shop/producto/transistor_bipolar_npn_45v_0_1a_0_5w_to-92-219082) | — |
| [ ] | D1 | Diodo Schottky. 1N5817 (DO-41) | 1 | 0,05 € | 0,05 € | sí | [ver](https://www.reichelt.com/es/es/shop/producto/diodo_schottkydiode_20_v_1_a_do-41-41848) | — |
| [ ] | D5, D6, D8, D9 | Diodo de señal. 1N4148 (DO-35) | 4 | 0,02 € | 0,08 € | sí | [ver](https://www.reichelt.com/es/es/shop/producto/diodo_de_conmutacion_100_v_150_ma_do-35-1730) | — |
| [ ] | D4 | Supresor de picos unidireccional. P6KE15A (Littelfuse, unidireccional) | 1 | 0,22 € | 0,22 € | sí | [ver](https://www.reichelt.com/es/es/shop/producto/diodo_de_tv_unidireccional_15_v_600_w_do-204ac_do-15-42011) | La A (unidireccional) |
| [ ] | D2 | LED rojo de 3 o 5 mm. LED rojo 5 mm, 3500 mcd (5-3500 RT) | 1 | 0,14 € | 0,14 € | sí | [ver](https://www.reichelt.com/es/es/shop/producto/led_5_mm_con_cable_rojo_3500_mcd_20_-156319) | Disponible. Ø 5 mm, 8,6 mm de largo. |
| [ ] | D3 | LED ámbar de 3 o 5 mm. LED ámbar 5 mm, 5000 mcd (5034Y1C-DSD-D) | 1 | 0,25 € | 0,25 € | sí | [ver](https://www.reichelt.com/es/es/shop/producto/led_5mm_cableado_amarillo_5000_mcd_40_-361610) | Disponible. Ámbar/amarillo. |
| [ ] | D10 | LED verde de 3 o 5 mm. LED verde 5 mm, 1800 mcd (6834G3C-LHE-A) | 1 | 0,12 € | 0,12 € | sí | [ver](https://www.reichelt.com/es/es/shop/producto/led_5_mm_verde_1800_mcd_120_con_cable-361940) | Unidades limitadas. |
| [ ] | FB1, FB2 | Perla de ferrita. Fastron BEAD 4-90 (90 ohmios a 100 MHz, axial, 7 mm x Ø 3,7 mm) | 2 | 0,24 € | 0,48 € | sí | [ver](https://www.reichelt.com/es/es/shop/producto/filtro_antiparasitario_emc_de_ferrita_axial_90_ohmios_a_100_mhz-105726) | 90 ohmios a 100 MHz (el diseño pide unos 100) |
| [ ] | R1, R2, R5, R6, R16 | Resistencia de 100 kOhm. Yageo de capa metálica 0207, 0,6 W, 1 % (patillas) | 5 | 0,09 € | 0,45 € | sí | [ver](https://www.reichelt.com/es/es/shop/producto/resistencia_capa_metalica_100_kiloohmios_0207_0_6_w_-11458) | Disponible. De 0,6 W (cuerpo mayor que el de 0,25 W): cabe igual en la placa. |
| [ ] | R3, R18, R19, R25, R26 | Resistencia de 1 kOhm. Yageo de capa metálica 0207, 0,6 W, 1 % (patillas) | 5 | 0,08 € | 0,40 € | sí | [ver](https://www.reichelt.com/es/es/shop/producto/resistencia_capa_metalica_1_00_kiloohmios_0207_0_6_w_-11403) | Disponible. De 0,6 W (cuerpo mayor que el de 0,25 W): cabe igual en la placa. |
| [ ] | R4, R9, R10, R13, R22 | Resistencia de 10 kOhm. Yageo de capa metálica 0207, 0,6 W, 1 % (patillas) | 5 | 0,07 € | 0,35 € | sí | [ver](https://www.reichelt.com/es/es/shop/producto/resistencia_capa_metalica_10_0_kiloohmios_0207_0_6_w_-11449) | Disponible. De 0,6 W (cuerpo mayor que el de 0,25 W): cabe igual en la placa. |
| [ ] | R7, R8, R11, R14, R21, R29 | Resistencia de 4,7 kOhm. Yageo de capa metálica 0207, 0,6 W, 1 % (patillas) | 6 | 0,10 € | 0,60 € | sí | [ver](https://www.reichelt.com/es/es/shop/producto/resistencia_capa_metalica_4_70_kiloohmios_0207_0_6_w_-11784) | Disponible. De 0,6 W (cuerpo mayor que el de 0,25 W): cabe igual en la placa. |
| [ ] | R12, R15 | Resistencia de 47 kOhm. Yageo de capa metálica 0207, 0,6 W, 1 % (patillas) | 2 | 0,07 € | 0,14 € | sí | [ver](https://www.reichelt.com/es/es/shop/producto/resistencia_capa_metalica_47_0_kiloohmios_0207_0_6_w_-11823) | Disponible. De 0,6 W (cuerpo mayor que el de 0,25 W): cabe igual en la placa. |
| [ ] | R17 | Resistencia de 22 kOhm. Yageo de capa metálica 0207, 0,6 W, 1 % (patillas) | 1 | 0,08 € | 0,08 € | sí | [ver](https://www.reichelt.com/es/es/shop/producto/resistencia_capa_metalica_22_0_kohm_0207_0_6_w_1_-11622) | Disponible. De 0,6 W (cuerpo mayor que el de 0,25 W): cabe igual en la placa. |
| [ ] | R28 | Resistencia de 330 Ohm. Yageo de capa metálica 0207, 0,6 W, 1 % (patillas) | 1 | 0,07 € | 0,07 € | sí | [ver](https://www.reichelt.com/es/es/shop/producto/resistencia_capa_metalica_330_ohmios_0207_0_6_w_1_-11733) | Disponible. De 0,6 W (cuerpo mayor que el de 0,25 W): cabe igual en la placa. |
| [ ] | C1, C3, C15 | Condensador electrolítico de 100 uF y 16 V. Electrolítico radial 100 uF, 16 V (RAD 100/16) | 3 | 0,05 € | 0,15 € | sí | [ver](https://www.reichelt.com/es/es/shop/producto/elko_radial_100_microf_16_v_rm_2_5_85_c_2000_h_20_-15101) | — |
| [ ] | C16 | Condensador electrolítico de 100 uF y 25 V. Electrolítico radial 100 uF, 25 V (RAD 100/25) | 1 | 0,04 € | 0,04 € | sí | [ver](https://www.reichelt.com/es/es/shop/producto/elko_radial_100_microf_25_v_rm_2_5_85_c_2000_h_20_-15102) | — |
| [ ] | C7, C9, C13 | Condensador electrolítico de 47 uF y 16 V. Electrolítico radial 47 uF, 16 V (RAD 47/16) | 3 | 0,05 € | 0,15 € | sí | [ver](https://www.reichelt.com/es/es/shop/producto/elko_radial_47_microf_16_v_rm_2_0_85_c_2000_h_20_-15142) | — |
| [ ] | C19 | Condensador electrolítico de 10 uF y 16 V. Electrolítico radial 10 uF, 16 V (Panasonic M-A 10U 16) | 1 | 0,10 € | 0,10 € | sí | [ver](https://www.reichelt.com/es/es/shop/producto/elko_radial_10_microf_16_v_rm_2_0_85_c_2000_h_20_-199811) | — |
| [ ] | C2, C4, C5, C6, C8, C10, C11, C12, C14, C20, C23, C24 | Condensador cerámico de 100 nF. Cerámico 100 nF, 50/100 V (Z5U-5 100N 50/100) | 12 | 0,05 € | 0,60 € | sí | [ver](https://www.reichelt.com/es/es/shop/producto/condensador_ceramico_multicapa_100_nf_50_100_v_z5u_20_-22986) | — |
| [ ] | C17, C18 | Condensador cerámico de 100 nF y 50 V. Cerámico 100 nF, 50/100 V (Z5U-5 100N 50/100): el mismo de arriba | 2 | 0,05 € | 0,10 € | sí | [ver](https://www.reichelt.com/es/es/shop/producto/condensador_ceramico_multicapa_100_nf_50_100_v_z5u_20_-22986) | — |
| [ ] | C21 | Condensador de 1 uF (cerámico X7R o de película). Kemet X7R 1 uF, 50 V (C3X7R 1,0UB50) | 1 | 0,51 € | 0,51 € | sí | [ver](https://www.reichelt.com/es/es/shop/producto/kerko_de_varias_capas_1uf_50v_125_c_-393661) | — |
| [ ] | C22 | Condensador cerámico de 10 nF. X7R 10 nF, 100 V (X7R-5 10N) | 1 | 0,05 € | 0,05 € | sí | [ver](https://www.reichelt.com/es/es/shop/producto/mlcc_10n_100v_rm5_x7r_10_-22866) | — |
| [ ] | S1, S2 | Interruptor deslizante. Interruptor deslizante subminiatura SPDT NK 236 (10 mm de largo, 6 mm de alto) | 2 | 1,50 € | 3,00 € | sí | [ver](https://www.reichelt.com/es/es/shop/producto/interruptor_deslizante_subminiatura_1x_um_recto-27898) | SPDT. Mide 10 x 6 mm (el modelo 3D usa 9 x 4) |
| [ ] | J1 | Tapón de armado. Cabecera de 2 pines (de la tira de pines) con puente (jumper) de 2,54 mm | 1 | 0,02 € | 0,02 € | sí | [ver](https://www.reichelt.com/es/es/shop/producto/puente_de_cortocircuito_negro_rm_2_54-9017) | Solo el puente; los 2 pines salen de la tira de pines. Que se quite fácil y se vea |
| [ ] | — | Tiras de pines y conectores. 2 tiras macho SL 1X36G (0,30 EUR) y 2 hembra BL 1X20G (1,01 EUR) | 1 | 2,62 € | 2,62 € | sí | [ver](https://www.reichelt.com/es/es/shop/producto/regleta_de_clavijas_de_36_polos_recta_rm_2_54-19504) | 2 macho (SL 1X36G) y 2 hembra (BL 1X20G); el enlace es el macho |
| [ ] | — | Terminal de anillo M3. VT QS 1,5-3, cobre estañado sin funda, agujero de 3,2 mm | 2 | 0,15 € | 0,30 € | sí | [ver](https://www.reichelt.com/es/es/shop/producto/terminal_de_cable_de_presion_forma_anular_medida_del_or-231413) | Para W50 y W51. Se **suelda**: el cable de 30 AWG es demasiado fino para apretarlo |
| [ ] | — | Pegamento, barniz y bridas. Cianoacrilato WIKO SG100LL (3,55 EUR), barniz TESLANOL 26027 (6,46 EUR), bridas IMT46401 (0,86 EUR) | 1 | 10,87 € | 10,87 € | sí | [ver](https://www.reichelt.com/es/es/shop/producto/lata_de_barniz_aislante_y_protector_con_200_ml-408936) | El enlace es el barniz; pegamento y bridas, en la nota del CSV (también en Reichelt) |
| [ ] | T-U1 | Placa ESP32 de 30 pines. Joy-it NodeMCU ESP32 de 30 pines (SBC-NODEMCU-ESP32) | 1 | 7,42 € | 7,42 € | no | [ver](https://www.reichelt.com/es/es/shop/producto/modulo_wifi_y_bluetooth_nodemcu_esp32-219897) | **1.ª compra.** De 30 pines (las de 38 no valen) y con **microUSB**, no la variante USB-C. Es la segunda placa, la de tierra: se miden las dos y vuela la que coincida con la PCB |
| [ ] | T-J1 | Conector SMA hembra. Conector SMA hembra acodado para placa, 50 ohmios (DELOCK 65845) | 1 | 3,51 € | 3,51 € | no | [ver](https://www.reichelt.com/es/es/shop/producto/conector_hembra_sma_90_pcb-259389) | — |
| [ ] | T-C1 | Condensador electrolítico de 47 uF y 16 V. Electrolítico radial 47 uF, 16 V (RAD 47/16) | 1 | 0,05 € | 0,05 € | no | [ver](https://www.reichelt.com/es/es/shop/producto/elko_radial_47_microf_16_v_rm_2_0_85_c_2000_h_20_-15142) | — |
| [ ] | T-C2 | Condensador cerámico de 100 nF. Cerámico 100 nF, 50/100 V (Z5U-5 100N 50/100) | 1 | 0,05 € | 0,05 € | no | [ver](https://www.reichelt.com/es/es/shop/producto/condensador_ceramico_multicapa_100_nf_50_100_v_z5u_20_-22986) | — |
| [ ] | — | Yagi: cable coaxial. RG-174 de 50 ohmios, anillo de 5 m (Ø 2,8 mm) | 1 | 3,05 € | 3,05 € | no | [ver](https://www.reichelt.com/es/es/shop/producto/cable_coaxial_rg_174_50_ohmios_anillo_de_5_m_-25244) | Un anillo de 5 m (sobran unos 3 m); sustituye al RG-316 de WiMo, no disponible |
| [ ] | — | Yagi: conector SMA macho. SMA macho para engarzar RG-174/RG-316 con tubo termorretráctil (DELOCK 91780) | 1 | 5,29 € | 5,29 € | no | [ver](https://www.reichelt.com/es/es/shop/producto/sma_macho_para_engarzar_rg-174_rg-316_con_tubo_termorretractil-418690) | De ENGARZAR: hace falta crimpadora |
| [ ] | — | Celda 18650 de repuesto. Samsung INR18650-30Q (el segundo del paquete de 2) | 1 | 8,44 € | 8,44 € | no | [ver](https://www.reichelt.com/es/es/shop/producto/celda_industrial_18650_3_6_v_3000_mah_sin_proteccion_-261045) | Es la segunda celda del paquete de 2 de BT1 |
| [ ] | — | Consumibles de taller. Trenza desoldadora GB 45245 (1,78 EUR) y surtido de termorretráctil DELOCK 86271 (5,44 EUR) | 1 | 12,00 € *est.* | 12,00 € | no | [ver](https://www.reichelt.com/es/es/shop/producto/surtido_de_tubos_termorretractiles_negro_100_piezas-152924) | Solo la trenza y el termorretráctil tienen enlace (en la nota del CSV); fundente y alcohol, no |

Subtotal: **79,76 €** (39 líneas)

### DigiKey

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | U5 | Radio LoRa 433 MHz. Ai-Thinker RA-02 suelta (SX1278, 433 MHz, conector IPEX), sin placa adaptadora | 1 | 10,13 € | 10,13 € | sí | [ver](https://www.digikey.es/es/products/detail/ai-thinker/RA-02/16688840) | **1.ª compra.** **Suelta, sin adaptador:** va soldada a la PCB. Tiene que llevar conector IPEX |
| [ ] | — | Latiguillo de la radio. Taoglas CAB.011: U.FL (IPEX MHF1) a SMA, cable de 1,13 mm, 95 mm | 1 | 4,94 € | 4,94 € | sí | [ver](https://www.digikey.es/es/products/detail/taoglas-limited/CAB-011/2332725) | **1.ª compra.** De la radio al hilo de antena. Se corta el SMA. No valen los MHF4 |
| [ ] | U8 | Lector de tarjeta microSD de 3,3 V. Adafruit 4682 (3 V, sin regulador ni adaptador de nivel) | 1 | 3,90 € | 3,90 € | sí | [ver](https://www.digikey.es/es/products/detail/adafruit-industries-llc/4682/12822319) | De 3 V, sin regulador de 5 V. Va en el pedido de DigiKey, para no pagar un envío a Adafruit |
| [ ] | — | Conector del generador (J2). Molex 2181130202: cable PicoBlade de 2 polos, hembra a macho, ya engastado, 225 mm, 28 AWG | 1 | 3,45 € | 3,45 € | sí | [ver](https://www.digikey.es/es/products/detail/molex/2181130202/14309339) | **1.ª compra.** Hembra en una punta y macho en la otra: se corta por la mitad. No valen los de dos puntas iguales. Está en el mismo envío de DigiKey |
| [ ] | R30, R31 | Resistencia de 1 GOhm y 10 kV. Ohmite Slim-Mox SM104031007FE | 2 | 6,01 € | 12,02 € | sí | [ver](https://www.digikey.es/en/products/detail/ohmite/SM104031007FE/824190) | Este modelo exacto (10 kV cada una). Plazo de 12 semanas si se agotan las existencias |
| [ ] | R33, R34, R35 | Resistencia de 330 kOhm y 3,5 kV. Vishay VR37000003303JA100 (0,5 W, 5 %, Ø 4,0 x 9,0 mm) | 3 | 0,64 € | 1,92 € | sí | [ver](https://www.digikey.es/en/products/result?keywords=VR37000003303JA100) | Las VR37 de 3,5 kV; una de 0,25 W normal no vale |
| [ ] | — | Cinta Kapton. Olimex KAPTON-TAPE10MM: poliimida de 10 mm x 30 m, 0,02 mm de grueso | 1 | 3,16 € | 3,16 € | sí | [ver](https://www.digikey.es/en/products/detail/olimex-ltd/KAPTON-TAPE10MM/19204468) | Va en el mismo pedido que la primera compra de DigiKey: 10 mm x 30 m |
| [ ] | Q1, Q2 | Transistor MOSFET de canal P. Infineon IRFU9024NPBF (IPAK de patillas, -55 V, 11 A, canal P) | 2 | 2,47 € | 4,94 € | sí | [ver](https://www.digikey.es/es/products/detail/infineon-technologies/IRFU9024NPBF/812405) | **1.ª compra.** **IRFU9024N**, de patillas; el IRFR9024N es para soldar en superficie y no vale. Canal P. Sustituye al IRF9540N, que no cabe |
| [ ] | D7 | Supresor de picos bidireccional. P6KE18CA-E3/54 (Vishay, bidireccional, DO-204AC) | 1 | 1,23 € | 1,23 € | sí | [ver](https://www.digikey.es/en/products/result?keywords=P6KE18CA-E3%2F54) | La CA (bidireccional). En Reichelt estaba agotado hasta el 9-1-2027 |
| [ ] | F1 | Fusible rearmable de 1,85 A. Bourns MF-R185 (30 V, disco de 12 x 3 mm) | 1 | 0,62 € | 0,62 € | sí | [ver](https://www.digikey.es/en/products/detail/bourns-inc/MF-R185/259973) | **1.ª compra.** 0,51 EUR sin IVA, 0,62 con IVA; existencias 3.969 según un resumen de la ficha de DigiKey leído el 23 de diciembre de 2026. Hoja de datos: https://www.bourns.com/docs/product-datasheets/mf-r.pdf |
| [ ] | F2 | Fusible rearmable de 0,5 A. Bourns MF-R050 (60 V, disco de 7,9 mm) | 1 | 0,52 € | 0,52 € | sí | [ver](https://www.digikey.es/en/products/detail/bourns-inc/MF-R050/259965) | **1.ª compra.** 0,43 EUR sin IVA, 0,52 con IVA; existencias 13.505 según un resumen de la ficha de DigiKey leído el 23 de diciembre de 2026. |
| [ ] | R20, R23, R24 | Resistencia de 1 kOhm con tolerancia 0,1 %. Yageo MFP-25BRD52-1K (1 kOhm, 0,1 %, patillas) | 3 | 0,70 € | 2,10 € | sí | [ver](https://www.digikey.es/es/products/detail/yageo/MFP-25BRD52-1K/2058804) | 0,1 %: no cambiar por 1 % |
| [ ] | R32 | Resistencia de 100 kOhm con tolerancia 0,1 %. Yageo MFP-25BRD52-100K (100 kOhm, 0,1 %, patillas) | 1 | 0,70 € | 0,70 € | sí | [ver](https://www.digikey.es/en/products/detail/yageo/MFP-25BRD52-100K/2058795) | 0,1 %: no cambiar por 1 % |
| [ ] | — | Contacto positivo de la 18650. Contacto de lámina Keystone 209 | 1 | 0,39 € | 0,39 € | sí | [ver](https://www.digikey.es/es/products/detail/keystone-electronics/209/151583) | Keystone **209**, de lámina |
| [ ] | — | Radio de repuesto. El mismo modelo que U5 | 1 | 10,13 € | 10,13 € | no | [ver](https://www.digikey.es/es/products/detail/ai-thinker/RA-02/16688840) | **1.ª compra.** Desoldar una radio de la PCB es difícil: conviene tener otra. |
| [ ] | — | Latiguillo de repuesto. El mismo modelo que el de U5 | 1 | 4,94 € | 4,94 € | no | [ver](https://www.digikey.es/es/products/detail/taoglas-limited/CAB-011/2332725) | **1.ª compra.** El conector se gasta si se pone y se quita muchas veces. |
| [ ] | — | Conector del generador de repuesto. El mismo modelo que J2 | 1 | 3,45 € | 3,45 € | no | [ver](https://www.digikey.es/es/products/detail/molex/2181130202/14309339) | **1.ª compra.** Aguanta 30 usos: si se afloja, se cambia. Sirve también para el generador de los ensayos. |
| [ ] | — | Transistor y fusibles de repuesto. 1 IRFU9024NPBF, 1 MF-R185 y 1 MF-R050 | 1 | 3,61 € | 3,61 € | no | [ver](https://www.digikey.es/es/products/detail/infineon-technologies/IRFU9024NPBF/812405) | **1.ª compra.** Opcional. El enlace es el del transistor; los fusibles, los de F1 y F2. |

Subtotal: **72,15 €** (18 líneas)

### UpgradeRC (Bélgica)

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | U9 | Receptor GPS. Beitian BN-220 (22 x 20 x 6 mm, 5,3 g) | 1 | 31,99 € | 31,99 € | sí | [ver](https://upgraderc.be/en/products/bn-220-gps-glonass-dual-mode-gps-module) | Es el BN-220 del diseño (UpgradeRC, el vendedor lo sirve desde su proveedor). Sustituto si no llega: Adafruit PA1010D (29,95 USD, 25,5 x 25,4 x 8,2 mm, 5,0 g): encaja sin cambiar circuito ni programa, pero pide más hueco en mecánica. Detalle en la nota del CSV |

Subtotal: **31,99 €** (1 línea)

### Opencircuit (Países Bajos)

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | U2 | Elevador de 5 V. Pololu U3V16F5 (artículo 4941), 5 V fijos | 1 | 14,25 € | 14,25 € | sí | [ver](https://opencircuit.shop/product/5v-step-up-voltage-regulator-u3v16f5) | **1.ª compra.** Artículo **4941** (5 V fijos). Es igual por fuera que el de 12 V: marcarlos al abrir la bolsa. En Pololu, 7,95 USD más envío e IVA |
| [ ] | U3 | Elevador de 12 V. Pololu U3V16F12 (artículo 4945), 12 V fijos | 1 | 14,25 € | 14,25 € | sí | [ver](https://opencircuit.shop/product/12v-step-up-voltage-regulator-u3v16f12) | **1.ª compra.** Artículo **4945** (12 V fijos: no se ajusta). Sustituye al MT3608, que no cabe |

Subtotal: **28,50 €** (2 líneas)

### Amazon.de (Alemania)

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | — | Cable de alta tensión. Cable de silicona de alta tensión, 20 kV, 20 AWG, 1 m (B0CF2MYFNY) | 1 | 13,77 € | 13,77 € | sí | [ver](https://www.amazon.de/dp/B0CF2MYFNY) | 20 kV según el vendedor (sin hoja de datos). Envía desde Alemania. El de silicona normal (500 V) no vale |

Subtotal: **13,77 €** (1 línea)

### eBay.de

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | — | Contacto negativo de la 18650. Tira de níquel puro de 0,15 x 8 mm | 1 | 12,10 € | 12,10 € | sí | [ver](https://www.ebay.de/itm/226892171404) | Níquel **puro**, no acero niquelado. Envío a España sin comprobar |

Subtotal: **12,10 €** (1 línea)

### Mecatechnic (Francia)

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | — | Fijador de roscas desmontable. Loctite 243 azul, resistencia media, frasco de 5 ml | 1 | 10,99 € | 10,99 € | sí | [ver](https://www.mecatechnic.com/es-ES/p/fijador-de-roscas-loctite-243-normal-frasco-5ml_VD71202) | El **azul** (243), no el rojo. En una ferretería se ahorra el envío (6,92 €) |

Subtotal: **10,99 €** (1 línea)

### Leroy Merlin (España)

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | — | Silicona neutra. Soudal transparente, 290 ml | 1 | 5,39 € | 5,39 € | sí | [ver](https://www.leroymerlin.es/productos/silicona-multiuso-neutra-soudal-290-ml-transparente-82530172.html) | **Neutra**, no ácida (la ácida ataca el cobre) |
| [ ] | — | Yagi: varilla o tubo de aluminio. Varilla redonda de aluminio de Ø 4 mm x 1 m (STANDERS), de la que salen los 3 elementos | 1 | 5,00 € *est.* | 5,00 € | no | [ver](https://www.leroymerlin.es/productos/perfil-forma-de-redondo-de-aluminio-en-bruto-gris-standers-4-mm-x-l-1-m-87825796.html) | **Enlace sin comprobar** (Leroy Merlin dio 403) y sin precio visto: vale cualquier varilla de 4 mm de ferretería |

Subtotal: **10,39 €** (2 líneas)

### eBay.de (vendedor por decidir)

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | — | Varilla roscada M3 de nailon. Varilla M3 de nailon (poliamida), 1 m | 1 | 10,00 € *est.* | 10,00 € | sí | [ver](https://www.ebay.de/itm/253114999022) | **Enlace sin comprobar** (eBay no abrió): sale de un resultado de búsqueda y el precio es una estimación |

Subtotal: **10,00 €** (1 línea)

### Tinytronics (Países Bajos)

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | U6 | Sensor de presión, temperatura y humedad. Módulo BME280 de 3,3 V (referencia BME280MOD de Tinytronics) | 1 | 6,00 € | 6,00 € | sí | [ver](https://www.tinytronics.nl/en/sensors/air/pressure/bme280-digital-barometer-pressure-and-humidity-sensor-module) | BME280, no BMP280: al recibirlo, comprobar que mide humedad. Ficha leída por resumen. El envío se comparte con el MT3608 |
| [ ] | — | Elevador ajustable para el ensayo P2. Módulo MT3608 de 2 A, ajustable (SKU 000939) | 1 | 2,00 € | 2,00 € | no | [ver](https://www.tinytronics.nl/en/power/voltage-converters/boost-(step-up)-converters/dc-dc-adjustable-step-up-boost-converter-mt3608-2a) | **No vuela.** Es para probar el ionizador de 9 a 12 V (P2). Ajustarlo con el generador desconectado. El envío se comparte con el BME280 |

Subtotal: **8,00 €** (2 líneas)

### Adafruit (EE. UU.)

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | — | Cables de baja tensión. Cable de silicona de 30 AWG (Ø 0,8 mm), 6 colores x 2 m (Adafruit 2001 a 2006) | 1 | 5,10 € | 5,10 € | sí | [ver](https://www.adafruit.com/product/2051) | Un color de cada: Adafruit 2001 a 2006. Falta sumar el envío |

Subtotal: **5,10 €** (1 línea)

### GS Products (Reino Unido)

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | — | Tuercas de ojo M3. Tuerca de ojo M3 de acero inoxidable AISI 316, tipo DIN 582 | 2 | 1,43 € | 2,86 € | sí | [ver](https://gsproducts.co.uk/stainless-steel-lifting-eye-nuts-din-582-a4-marine-grade) | Dos. De ellas tira el paracaídas. Falta ver el envío y la aduana del Reino Unido |

Subtotal: **2,86 €** (1 línea)

### Schraubenking (Austria)

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | — | Varilla roscada M3 de acero. Varilla M3 de acero zincado, 1 m (se cortan 2 trozos), con tuercas | 1 | 1,06 € | 1,06 € | sí | [ver](https://www.schraubenking.at/M3-x-1000mm-Gewindestange-DIN975-Stahl-verzinkt-FKL48-P003965) | Enlace de ejemplo: acero zincado, 1 m; se cortan 2 trozos de 118,8 mm. Envío a España sin comprobar; en ferretería cuesta lo mismo |

Subtotal: **1,06 €** (1 línea)

### Tienda de electrónica cualquiera o taller

| ✔ | Referencias | Pieza y modelo | Cant. | €/ud | Subtotal | ¿Vuela? | Enlace | Nota |
|:--:|---|---|---:|---:|---:|:--:|---|---|
| [ ] | — | Funda para el cable de alta tensión. Funda de silicona o termorretráctil de pared gruesa, 1 m | 1 | 3,00 € *est.* | 3,00 € | sí | — | **Sin enlace:** ninguna funda con tensión de ensayo apta para un cable de 4 mm. De pared gruesa (doble aislamiento); alternativa: otro trozo del cable de 20 kV |
| [ ] | — | Enchufe del hilo. Tira de pines torneados macho y hembra de 2,54 mm | 1 | 3,00 € *est.* | 3,00 € | sí | — | **Sin enlace.** Pines torneados, no los cuadrados normales |
| [ ] | — | Varilla de descarga. Varilla metálica con mango aislante y cable a masa con pinza | 1 | 6,00 € *est.* | 6,00 € | no | — | Se hace en el taller; el precio es una estimación |

Subtotal: **12,00 €** (3 líneas)

X1 (propulsor: hilo y anillo) no se compra: se monta en el taller con el nicrom, el tubo y las varillas de nailon.

## Envíos y aduanas

No son piezas: van aparte. Es un envío por tienda. Si a la misma tienda se le pide dos veces, se paga dos veces.

| Tienda | Envío | De dónde sale |
|---|---:|---|
| Opencircuit (Países Bajos) | 12,50 € | Leído el 24-12-2026 |
| DigiKey | 25,00 € | Leído el 24-12-2026; gratis desde 75 €. No dice si lleva IVA |
| Reichelt (Alemania) | 9,95 € | Leído el 24-12-2026 |
| Amazon.es | 4,01 € | Solo el del ADS1115 (SATKIT), leído el 24-12-2026. Los demás vendedores, sin mirar |
| Tinytronics (Países Bajos) | 15,91 € | 13,15 € sin IVA, más el 21 % |
| JLCPCB (China) | 30,82 € | DHL rápido y aduana: 38,07 € del pedido menos 7,25 € de las placas |
| **Suma** | **98,19 €** | |

[PENDIENTE: ver el envío en el carrito de Adafruit (EE. UU.), Amazon.de (Alemania), GS Products (Reino Unido), Leroy Merlin (España), Mecatechnic (Francia), Schraubenking (Austria), UpgradeRC (Bélgica), eBay.de, eBay.de (vendedor por decidir)]

**Para ahorrar:** pedir de una vez todo lo de DigiKey y todo lo de Reichelt. La primera compra ya paga esos dos envíos. El pedido entero de DigiKey no llega a los 75 € del envío gratis: la cuenta está en la [hoja de la primera compra](../docs/primera-compra.md#lo-demás-de-digikey-en-el-mismo-pedido).

## Ya lo tenemos (no comprar)

No se paga, pero su precio de mercado **sí cuenta** en los 500 € de lo que vuela. [PENDIENTE: mirar si la placa que hay es la Joy-it]

| Referencias | Pieza y modelo | Cant. | Precio de mercado | ¿Vuela? |
|---|---|---:|---:|:--:|
| U4 | Placa ESP32 de 30 pines. Joy-it NodeMCU ESP32 de 30 pines (SBC-NODEMCU-ESP32) | 1 | 7,42 € | sí |
