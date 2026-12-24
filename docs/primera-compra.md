# Primera compra: módulos para medir antes de pedir las PCB

Hoja corta del 24 de diciembre de 2026. **No hay nada comprado ni medido.** Los precios, las existencias y los plazos están leídos hoy en cada tienda, salvo donde se dice otra cosa.

> **⛔ No se piden ni la PCB v1.0 ni la v1.1.** La v1.0 tenía mal las huellas de U2, U3, U4 y U5. La v1.1 las corrige, pero es de 1,6 mm, y Ricardo ha elegido placas más finas ([D8](especificacion.md#decisions-log)). La buena es la **v1.2**. Estas piezas se compran para medirlas **antes** de encargarla.

**Corregido el mismo día 24:** U4 (las medidas de antes estaban mal), U5 (ya está decidida: se compra), el latiguillo de antena (faltaba), **J2, el conector del generador (nuevo)**, y la lista de DigiKey, para pagar un solo envío.

**Fecha límite de esta compra: domingo 27 de diciembre de 2026.** Mejor, hoy. El porqué está en [Las fechas](#las-fechas).

## Qué hay que pedir

Hace falta la cuenta y la tarjeta de un adulto. Prepara el pedido Pablo y lo revisa Ricardo.

| ✔ | Pieza | Modelo exacto | Uds. | Tienda y enlace | Precio con IVA | Existencias | Plazo que da la tienda |
|:--:|---|---|---:|---|---:|---|---|
| ☐ | **U2**, elevador de 5 V | Pololu **U3V16F5** (n.º 4941) | 1 | [Opencircuit](https://opencircuit.shop/product/5v-step-up-voltage-regulator-u3v16f5) (Países Bajos) | 14,25 € | 432, en almacén externo | «5 to 7 days» |
| ☐ | **U3**, elevador de 12 V | Pololu **U3V16F12** (n.º 4945) | 1 | [Opencircuit](https://opencircuit.shop/product/12v-step-up-voltage-regulator-u3v16f12) | 14,25 € | 409, en almacén externo | «5 to 7 days» |
| ☐ | **U4**, placa ESP32 | Joy-it **SBC-NodeMCU-ESP32**, 30 pines, **microUSB** (no la variante USB-C) | 1 (ver la nota) | [Reichelt](https://www.reichelt.com/es/es/shop/producto/modulo_wifi_y_bluetooth_nodemcu_esp32-219897) (Alemania) | 7,42 € | Disponible | 4-5 días laborables |
| ☐ | **U5**, radio (vuela una; la otra, de repuesto) | Ai-Thinker **RA-02** suelta: SX1278, 433 MHz, conector IPEX, **sin placa adaptadora** | 2 | [DigiKey](https://www.digikey.es/es/products/detail/ai-thinker/RA-02/16688840) (EE. UU.) | 10,13 € cada una | 1.835 | 48 h de viaje, más la aduana |
| ☐ | **Latiguillo de U5** (uno, de repuesto) | Taoglas **CAB.011**: de U.FL (IPEX MHF1) a SMA, cable de 1,13 mm, 95 mm de largo | 2 | [DigiKey](https://www.digikey.es/es/products/detail/taoglas-limited/CAB-011/2332725) | 4,94 € cada uno | 36.638 | Igual |
| ☐ | **U7**, conversor | Módulo **ADS1115** de 28 × 17 mm (SATKIT) | 1 | [Amazon.es](https://www.amazon.es/dp/B07DSXDS4C) | 5,27 € | En stock | Pedido hoy, 31 de diciembre |
| ☐ | **Q1 y Q2**, transistores | Infineon **IRFU9024NPBF** (encapsulado IPAK, de patas) | 2 | [DigiKey](https://www.digikey.es/es/products/detail/infineon-technologies/IRFU9024NPBF/812405) (EE. UU.) | 2,47 € cada uno | 5.153 | 48 h de viaje, más la aduana |
| ☐ | **F1**, fusible de 1,85 A | Bourns **MF-R185** | 1 | [DigiKey](https://www.digikey.es/es/products/detail/bourns-inc/MF-R185/259973) | 0,62 € | 3.965 | Igual |
| ☐ | **F2**, fusible de 0,5 A | Bourns **MF-R050** | 1 | [DigiKey](https://www.digikey.es/es/products/detail/bourns-inc/MF-R050/259965) | 0,52 € | 13.496 | Igual |
| ☐ | **J2**, conector del generador (uno vuela; el otro, de repuesto) | Molex **2181130202**: cable PicoBlade de 2 polos, **hembra en una punta y macho en la otra**, ya engastado, 225 mm | 2 | [DigiKey](https://www.digikey.es/es/products/detail/molex/2181130202/14309339) | 3,45 € cada uno | 867 | Igual |

**Repuestos, si queréis:** un transistor, un F1 y un F2 más cuestan 3,61 € y van en el mismo envío. La Ra-02 y el latiguillo ya llevan uno de repuesto cada uno.

**La nota de U4.** Ricardo ya tiene una placa ESP32. No sabemos si es la Joy-it: hay que mirarlo. La que se compra aquí es la segunda, la de la estación de tierra. Se miden las dos y **vuela la que coincida con la PCB**; la otra se queda en tierra, donde vale cualquiera de 30 pines. Las medidas buenas son las del [plano con cotas de Joy-it](https://joy-it.net/files/files/Produkte/SBC-NodeMCU-ESP32/SBC-NodeMCU-ESP32_dimensions.png): 28,17 × 51,31 mm y filas de pines a 25,25 mm. La hoja de datos dice otra cosa, 26 × 48 mm: el fabricante se contradice, y por eso hay que medirla.

**La nota de U5.** Va soldada a la PCB, así que tiene que ser la Ra-02 **sola**. La estación de tierra sigue con el [paquete de 2 con adaptador](https://www.amazon.es/dp/B07RD2JV7Y) de la lista general: no corre prisa y no va en esta compra.

**La nota del latiguillo.** Es el cable que une la Ra-02 con el hilo de antena. No hemos encontrado en DigiKey uno acabado en cable suelto. Este acaba en un conector SMA, que **se corta**: quedan unos 50 mm. Al alma (el hilo del centro) se le suelda el hilo de antena de 165 mm. La malla se corta y se aísla: no toca nada. No sirven los MHF4 ni los IPEX de 3.ª o 4.ª generación: son más pequeños. El largo es una estimación sobre el modelo 3D.

<a id="nota-j2"></a>

**La nota de J2.** Es el conector que permite desenchufar el generador de alta tensión sin soldar. Se compra un cable corto que ya trae las dos mitades puestas y **se corta por la mitad**: la hembra va al lado de la placa y el macho, al del generador. Así no hace falta crimpadora. Está en esta compra para no pagar otro envío; **no afecta a las PCB** y no hay que medirlo antes de pedirlas. Los dos hilos son negros: al recibirlo se marcan con el polímetro (guía, [paso 4.13](guia-de-montaje.md#paso-4-13)). **También se mide el macho:** como mucho, 8,0 × 5,1 × 3,9 mm, para que pase por encima de la placa B. El distribuidor da 8,0 × 4,25 × 3,2. **No sirven** los que tienen la misma punta en los dos lados, como el Molex 0151340202 o el Adafruit 4922. El 2181130201 es igual, de 150 mm, pero hoy no quedan.

**¿Por qué la Ra-02 en DigiKey, si hay más baratas?** Porque su envío ya se paga por Q1 y Q2.

| Tienda (fichas leídas el 24-12-2026) | Precio con IVA | Existencias | Lo que falta por saber |
|---|---:|---|---|
| **DigiKey** | 10,13 € | 1.835 | La aduana |
| [Tinytronics](https://www.tinytronics.nl/en/communication-and-signals/wireless/lora/modules/ai-thinker-ra-02-lora-module-433mhz-sx1278) (Países Bajos) | 7,00 € | Más de 10 | [PENDIENTE: plazo a España; avisan de retrasos por Navidad]. Sería otro envío ahora |
| [LaskaKit](https://www.laskakit.cz/en/ai-thinker-ra-02-sx1278-433mhz-lora-modul/) (Chequia) | 6,87 € | 12 | [PENDIENTE: si envía a España, precio y plazo]. La entrega que anuncia, el 29 de diciembre, no dice para qué país |
| [Botnroll](https://www.botnroll.com/pt/rf-lora/3964-m-dulo-lora-433mhz-10km-sx1278-ra-02.html) (Portugal) | 7,90 € | [PENDIENTE: no las muestra] | Envío y plazo |
| [OpenELAB](https://openelab.io/es/products/ai-thinker-ra-lora-sx1278) (Alemania) | 6,79 € | Agotada | No la vende por internet |

Las dos cuestan 6,26 € más que en Tinytronics. Un envío más costaría unos 16 €.

### Cuánto cuesta

| Tienda | Piezas | Envío | Total |
|---|---:|---:|---:|
| Opencircuit | 28,50 € | [12,50 €](https://opencircuit.shop/orderinginformation) | 41,00 € |
| DigiKey (Q1, Q2, F1, F2, U5, latiguillos y J2) | 43,12 € | [25,00 €](https://www.digikey.es/es/help-support/delivery-information/delivery-time-and-cost), gratis desde 75 € | 68,12 € |
| Reichelt | 7,42 € | [9,95 €](https://www.reichelt.com/es/es/shop/servicio/-12_28) | 17,37 € |
| Amazon.es | 5,27 € | 4,01 € | 9,28 € |
| **Total** | **84,31 €** | **51,46 €** | **135,77 €** |

**Otra forma de ahorrar: que compre el instituto en [Botland](https://botland.store/converters-step-up/22475-step-up-voltage-regulator-u3v16f5-5v-2a-pololu-4941.html)** (Polonia). Cada Pololu cuesta allí 7,13 €, hay existencias, sale en 24 horas y tarda 2-5 días; el envío, desde unos 8 €. Pero la página de envíos dice que solo atiende a empresas registradas. [PENDIENTE: preguntar al mentor si el instituto puede]

### Lo demás de DigiKey, en el mismo pedido

Cada pedido a DigiKey de menos de 75 € paga 25 € de envío. Estas piezas hacen falta de todas formas y **no cambian con la v1.2**. Si se piden ahora, no se paga otro envío.

| ✔ | Referencia | Modelo y enlace | Uds. | Precio con IVA | Total | Existencias |
|:--:|---|---|---:|---:|---:|---:|
| ☐ | R30, R31 | [Ohmite SM104031007FE](https://www.digikey.es/es/products/detail/ohmite/SM104031007FE/824190), 1 GΩ | 2 | 6,01 € | 12,02 € | 1.319 |
| ☐ | R33, R34, R35 | [Vishay VR37000003303JA100](https://www.digikey.es/es/products/detail/vishay-beyschlag-draloric-bc-components/VR37000003303JA100/7350821), 330 kΩ | 3 | 0,64 € | 1,92 € | 1.015 |
| ☐ | R20, R23, R24 | [Yageo MFP-25BRD52-1K](https://www.digikey.es/es/products/detail/yageo/MFP-25BRD52-1K/2058804), 0,1 % | 3 | 0,70 € | 2,10 € | 6.044 |
| ☐ | R32 | [Yageo MFP-25BRD52-100K](https://www.digikey.es/es/products/detail/yageo/MFP-25BRD52-100K/2058795), 0,1 % | 1 | 0,70 € | 0,70 € | 5.315 |
| ☐ | D7 | [Vishay P6KE18CA-E3/54](https://www.digikey.es/es/products/detail/vishay-general-semiconductor-diodes-division/P6KE18CA-E3-54/2145187) | 1 | 1,23 € | 1,23 € | 12.409 |
| ☐ | Contacto + de la batería | [Keystone 209](https://www.digikey.es/es/products/detail/keystone-electronics/209/151583) | 1 | 0,39 € | 0,39 € | 46.477 |
| ☐ | U8 | [Adafruit 4682](https://www.digikey.es/es/products/detail/adafruit-industries-llc/4682/12822319), lector de microSD | 1 | 3,90 € | 3,90 € | 3.167 |
| ☐ | Kapton | [Olimex KAPTON-TAPE10MM](https://www.digikey.es/en/products/detail/olimex-ltd/KAPTON-TAPE10MM/19204468), 10 mm × 30 m | 1 | 3,16 € | 3,16 € | 3.118 |
| | **Suma** | | | | **25,42 €** | |

**¿Se llega a los 75 € del envío gratis? Casi.**

| | Con IVA |
|---|---:|
| Primera compra en DigiKey | 43,12 € |
| Lo demás, de la tabla de arriba | 25,42 € |
| Repuestos: un transistor, un F1 y un F2 | 3,61 € |
| **Pedido entero** | **72,15 €** |
| Falta hasta 75 € | 2,85 € |

DigiKey no aclara si los 75 € se cuentan con IVA o sin él. **Hay que mirarlo en el carrito, antes de pagar:** [PENDIENTE: ver cómo lo cuenta]

- **Si cuenta con IVA:** añadid **un tercer J2** (3,45 €). El pedido sube a 75,60 € y **se ahorran los 25 € del envío**. Además hace falta de verdad: es para el segundo generador, el de los ensayos en el taller.
- **Si cuenta sin IVA:** el pedido son 59,62 € y faltan 15,38 €. **No merece la pena rellenar** con cosas que no hacen falta. Si el equipo o el mentor necesitan algo más de allí, este es el momento.

El cable de 30 AWG **no** está en la tabla: de los seis colores de 2 m, hoy DigiKey solo tiene el blanco.

**Todo junto,** la primera compra más esta tabla y los repuestos: 113,34 € de piezas y 51,46 € de envíos, **164,80 €**.

### Lo que no se ha podido comprobar

- **Opencircuit:** no dice si sus 5-7 días valen para España. Contamos uno o dos más. [PENDIENTE: preguntarlo o verlo al pagar]
- **DigiKey:** no dice cuánto tarda la aduana, ni si los 25 € llevan IVA. [PENDIENTE: verlo en el carrito]. También anuncia los Pololu, pero no los vende en euros.
- **RS**, que era la tienda anterior de Q1 y Q2, no deja abrir su página (error 503): su precio de 0,74 € está sin comprobar hoy.
- **TME** tiene Q1/Q2 y F2, pero no F1, y del U3V16F5 tiene 0 unidades.
- **RobotShop** solo tenía hoy 1 unidad del U3V16F12 y ninguna del U3V16F5.

## Las fechas

Se cuentan solo días laborables. En Madrid son fiesta el **25 de diciembre, el 1 de enero y el 6 de enero**. Vamos hacia atrás desde el pedido de las PCB:

| Paso | Fecha buena | Como muy tarde |
|---|---|---|
| Pedir las PCB (primera tanda) | **Lunes 11 de enero** | **Jueves 14 de enero** |
| Corregir lo que no cuadre, repetir las comprobaciones y hacer la prueba 1:1 | 9 y 10 de enero | Miércoles 13 |
| Medir las piezas | Viernes 8 | Martes 12 |
| Tener **todas** las piezas en la mano | Jueves 7 o viernes 8 | Lunes 11 |
| **Pedirlas** | **Hoy, 24 de diciembre** | **Domingo 27 de diciembre** |

**De dónde sale el 27.** Lo que se pide en fin de semana sale el lunes 28. Desde ahí se cuenta así: 29 (1), 30 (2), 31 (3), 4 (4), 5 (5), 7 (6), 8 (7) y 11 de enero (8 días).

| Tienda | Días laborables que contamos | Llegaría |
|---|---|---|
| Opencircuit | 5-7, más 1 de margen para España (**supuesto**) | Del 5 al 11 de enero |
| Reichelt | [4-6 para España](https://www.reichelt.com/es/es/shop/servicio/-12_27) | Del 4 al 7 de enero |
| DigiKey | 2 de viaje, más 1-3 de aduana (**supuesto**) | Del 31 de diciembre al 5 de enero |
| Amazon.es (SATKIT) | 4: es lo que da hoy | Hacia el 4 de enero |

**Los que mandan son los Pololu.** Con el 28 ya no queda ni un día libre. Si no llegan a tiempo, son las únicas piezas de las que hay [plano con cotas del fabricante](https://www.pololu.com/file/0J1921/step-up-voltage-regulator-u3v16fx-dimensions.pdf): el equipo y el mentor deciden si basta con él o si se retrasa el pedido. Soldar más tarde es mejor que pedir a ciegas.

- **Plan B: una segunda tanda de PCB,** si la primera sale mal, como muy tarde el **28 de enero**. Si solo falla una pista, se corta y se puentea con un cable. Las placas perforadas no caben con las medidas reales: solo valen para probar en la mesa. Las cuentas están en el [informe de la PCB](../mecanica/render/informe/solucion-pcb.md#6-precio-y-plazo).
- Con envío económico, la primera tanda habría que pedirla el 4 de enero. Con estas fechas **no llega**: hay que contar con el envío rápido.

## Hoja de medidas

**Para imprimir:** [`hoja-de-medidas-pcb.pdf`](../documentos/imprimir/hoja-de-medidas-pcb.pdf), A4, al 100 %. Lleva cada pieza dibujada a tamaño real.

**Por qué se mide.** El programa que comprueba la PCB la compara con el circuito, no con la pieza de verdad. Si el dibujo de una pieza está mal, el programa no se entera. Así se coló el error de la v1.0.

**Cómo.** Con calibre. Cada medida, tres veces y entre dos personas. Se apuntan las tres y cuenta la que más se aleje del valor esperado. Para la distancia entre dos patas, mide de borde izquierdo a borde izquierdo: sale lo mismo que entre centros y es más fácil. La separación total se mide de la primera pata a la última, porque así el error se reparte.

<!-- medidas: esta parte la escribe tools/imprimir_primera_compra.py -->

**U2 y U3.** Pololu U3V16F5 (n.º 4941) y U3V16F12 (n.º 4945). Se miden los dos.

| Qué medir | Valor esperado | Dibujado en la PCB | Se acepta | Medido |
|---|---|---|---|---|
| Orden de los pines, con los componentes hacia ti y los pines abajo, de izquierda a derecha | VOUT, GND, VIN (plano de Pololu) | VOUT, GND, VIN | Exacto | |
| Del primer pin al tercero | 5,08 mm (plano) | 5,08 mm | ±0,1 mm | |
| Lado corto, el de los pines | 8,1 mm (plano) | 8,1 mm | ±0,3 mm | |
| Lado largo | 13,1 mm (plano) | 13,1 mm | ±0,3 mm | |
| Del centro de los pines al borde más cercano | 1,27 mm (plano) | 1,27 mm | ±0,3 mm | |
| Grosor del pin (lado del cuadrado) | 0,64 mm (típico) | Agujero de 1,0 mm | 0,65 mm o menos | |

**U4.** Joy-it SBC-NodeMCU-ESP32, 30 pines. Mide también la placa que ya tiene Ricardo.

| Qué medir | Valor esperado | Dibujado en la PCB | Se acepta | Medido |
|---|---|---|---|---|
| Orden de los pines, con el USB arriba y los componentes hacia ti | El del dibujo (hoja de Joy-it) | El mismo | Exacto, los 30 | |
| Separación entre las dos filas, de centro a centro | 25,25 mm (plano de Joy-it) | 25,25 mm | ±0,3 mm. Si sale 22,86, no vale | |
| Del primer pin al 15, en una fila | 35,56 mm (14 pasos de 2,54) | 35,56 mm | ±0,2 mm | |
| Ancho y largo de la placa, sin contar el USB | 28,17 × 51,31 mm (plano) | 28,17 × 51,31 mm | ±0,3 mm | |
| Del centro del pin más cercano al USB al borde de la placa, por el lado del USB | 9,55 mm (plano) | 9,55 mm | ±0,3 mm | |
| Grosor del pin | 0,64 mm (típico) | Agujero de 1,1 mm | 0,72 mm o menos | |

**U5.** Ai-Thinker Ra-02 suelta, sin adaptador, y su latiguillo de antena.

| Qué medir | Valor esperado | Dibujado en la PCB | Se acepta | Medido |
|---|---|---|---|---|
| Que ponga Ra-02 y no Ra-01, y que lleve el conector dorado redondo | Ra-02, 433 MHz (410-525) | Suelta, sin adaptador | Exacto | |
| Largo y ancho | 17 × 16 mm (hoja de Ai-Thinker) | 17 × 16 mm | ±0,3 mm | |
| Los 16 contactos del borde, encima de la placa de papel | Todos coinciden | Cada 2,0 mm | Exacto | |
| El latiguillo encaja a presión en el conector (sin soldar nada) | Sí: IPEX MHF1, igual que U.FL (ficha de Tinytronics) | – | Exacto | |

**U7.** Módulo ADS1115 de SATKIT.

| Qué medir | Valor esperado | Dibujado en la PCB | Se acepta | Medido |
|---|---|---|---|---|
| Que ponga ADS1115, no ADS1015 | ADS1115 | – | Exacto | |
| Orden de los pines, con los componentes hacia ti y los pines abajo | VDD, GND, SCL, SDA, ADDR, ALRT, A0, A1, A2, A3 (foto del anuncio) | El mismo | Exacto | |
| Del primer pin al décimo | 22,86 mm (9 pasos de 2,54) | 22,86 mm | ±0,2 mm | |
| Largo y ancho | 28 × 17 mm, aproximado (anuncio) | 28,0 × 17,0 mm | ±1,0 mm | |
| Del centro de los pines al borde más cercano | [PENDIENTE: no la dan] | 1,35 mm | ±0,5 mm | |
| Del pin VDD al borde de su lado | [PENDIENTE: no la dan] | 2,6 mm | ±1,0 mm | |
| Grosor del pin | 0,64 mm (típico) | Agujero de 1,0 mm | 0,65 mm o menos | |

**Q1 y Q2.** Infineon IRFU9024NPBF (IPAK).

| Qué medir | Valor esperado | Dibujado en la PCB | Se acepta | Medido |
|---|---|---|---|---|
| Orden de las patas, con las letras hacia ti y las patas abajo | G, D, S (hoja de Infineon) | G, D, S | Exacto | |
| En qué cara está la aleta de metal | En la de atrás, la contraria a las letras | En la de atrás | Exacto | |
| De la primera pata a la tercera | 4,57 mm (hoja) | 4,57 mm | ±0,2 mm | |
| Pata: ancho × grueso, cerca de la punta | De 0,64 a 0,89 × de 0,46 a 0,61 mm (hoja) | Agujero de 1,2 mm | 0,90 × 0,65 mm o menos | |
| Cuerpo: ancho × grueso | 6,73 × 2,39 mm como máximo (hoja) | 6,73 × 2,39 mm | Lo dibujado o menos | |

**F1.** Bourns MF-R185, 1,85 A.

| Qué medir | Valor esperado | Dibujado en la PCB | Se acepta | Medido |
|---|---|---|---|---|
| Diámetro de la pata | 0,51 mm (hoja de Bourns) | Agujero de 1,0 mm | 0,85 mm o menos | |
| Separación de las patas | 5,1 mm, ±0,7 (hoja) | 5,08 mm | ±0,7 mm: se abren a mano | |
| Disco: diámetro × grueso | 12,0 × 3,0 mm como máximo (hoja) | 12,0 × 3,0 mm | Lo dibujado o menos | |
| Del doblez de las patas a lo alto del disco | 18,4 mm como máximo (hoja) | 18,4 mm, tumbado | 18,4 mm. Si es más, avisa | |

**F2.** Bourns MF-R050, 0,5 A.

| Qué medir | Valor esperado | Dibujado en la PCB | Se acepta | Medido |
|---|---|---|---|---|
| Diámetro de la pata | 0,51 mm (hoja de Bourns) | Agujero de 0,8 mm | 0,70 mm o menos | |
| Separación de las patas | 5,1 mm, ±0,7 (hoja) | 5,08 mm | ±0,7 mm: se abren a mano | |
| Disco: diámetro × grueso | 7,9 × 3,1 mm como máximo (hoja) | 7,9 × 3,1 mm | Lo dibujado o menos | |
| Del doblez de las patas a lo alto del disco | 13,7 mm como máximo (hoja) | 13,7 mm, tumbado | 13,7 mm. Si es más, avisa | |

<!-- fin medidas -->

**Si algo no cuadra,** no se fuerza ni se lima. Se apunta, se avisa a Ricardo, se corrige la huella y se repite `hardware/pcb/programas/hacer_pcb.py`, que tiene que acabar en «BIEN».

## La prueba con la placa de papel, a escala 1:1

Se hace con la **v1.2**, cuando todas las piezas estén medidas.

1. Imprimir las placas A y B, cara de componentes, **al 100 %**, sin «ajustar a la página».
2. Medir el borde en el papel: tiene que dar 50,8 × 61,0 mm, con **±0,3 mm**. Si no sale, la impresora ha cambiado la escala y la prueba no vale.
3. Pegar el papel en un cartón y hacer los agujeros con una aguja.
4. Pinchar U2, U3, U4 y U7, y las patas de Q1, Q2, F1 y F2. Poner U5 encima: sus 16 contactos tienen que caer sobre los del papel. Mirar que la **aleta** de Q1 y Q2 quede en la cara que dice el plano.
5. Comprobar cuatro cosas: entran **sin forzar**; ninguna pieza monta sobre otra; ninguna se sale del borde; y **el nombre de cada pin del módulo es el mismo que el del plano**.
6. Hacer una foto de cada placa y firmar la hoja dos personas.

Solo si todo está bien se piden las PCB. **Los agujeros del papel no dicen si la pata cabe en el agujero de verdad:** de eso se ocupa el grosor de la hoja de medidas.
