# Versión con PCB: la v4 con dos placas a medida (v1.1)

> **✅ Los archivos buenos son los de la v1.1. ⛔ NO PIDAS la v1.0:** tenía mal las huellas de U2, U3, U4 y U5. Sus dos zip siguen guardados con el nombre `NO-PEDIR_…`, solo para demostrar que el programa nuevo descubre los errores.
>
> **La v1.1 tampoco se pide todavía.** Primero hay que medir las piezas y hacer la prueba de papel (apartado 9).

**Estado: es la versión elegida.** Ricardo decidió usar PCB a medida el 24-12-2026 (decisión [D8](../../../docs/especificacion.md#decisions-log)). No hay nada pedido, impreso, montado ni ensayado.

Etiquetas: **calculado** (sale de un programa o de una cuenta), **leído** (visto en un plano, una hoja de datos o una web), **medido sobre foto**, **supuesto** (lo hemos puesto nosotros) y **[PENDIENTE: …]**. No hay ningún dato medido con calibre.

![Las dos placas dentro del CanSat](../imagenes-v4-pcb/02-interior-transparente.png)

## 1. El resultado en pocas líneas

- **Con las medidas reales, todo cabe.** 0 choques, 0 errores del DRC (el revisor de placas de KiCad) y 0 redes sin unir.
- **Mismo circuito y mismo programa.** 0 diferencias en 250 patillas del esquema. Los pines del ESP32 no cambian.
- **La radio va sin adaptador:** una Ai-Thinker Ra-02 suelta, soldada a la placa por sus bordes. Con adaptador no cabe.
- **Cambia 1 de las 8 piezas impresas: la tapa superior.** Las otras 7 son idénticas. Aún no se había impreso ninguna.
- **La v4 de placas perforadas no cabe con las medidas reales.** Ha dejado de ser el plan B (apartado 8).
- **Masa: 329 g** (antes, 332). Si todo saliera en su máximo, **376 g** (antes, 381). **Sigue sin cumplir los 348 g del peor caso** que pidió Ricardo (apartado 7).
- **Coste de lo que vuela: 380,98 €** (antes, 358,85 €). Suben los precios leídos y se añade el latiguillo de la radio (apartado 7).
- **Pedido: 38,07 € con envío rápido.** Fecha buena, el **lunes 11 de enero**; como muy tarde, el **jueves 14**.
- **Separación máxima del hilo: 12 mm.** Con 14 no quedan los 20 mm libres por encima (apartado 11).

## 2. Qué estaba mal en la v1.0 y qué ha cambiado

**La causa.** El dibujo de cada pieza y el programa que lo revisaba salían del mismo sitio. Si una medida estaba mal, los dos se equivocaban igual y todo daba «bien». Nadie comparaba el dibujo con la **pieza real**.

Hemos contrastado todas las piezas con el plano del fabricante o, si no existe, con lo que dice el vendedor. Las medidas, la fuente de cada una y si es leída, medida sobre foto o supuesta están en dos tablas:

- [`datos-reales.csv`](../../../hardware/pcb/datos-reales.csv): contorno, altura, paso y grueso de las patillas.
- [`datos-reales-patillas.csv`](../../../hardware/pcb/datos-reales-patillas.csv): el sitio y el nombre de cada patilla.

| Pieza | En la v1.0 | En la realidad | Fuente |
|---|---|---|---|
| **U2 y U3** (Pololu) | Patillas en el lado largo y en orden contrario: VIN y VOUT cruzados | En el lado **corto** (8,1 mm). La placa se aleja 13,1 mm. Con los componentes hacia ti y las patillas abajo: VOUT, GND, VIN | [Plano de Pololu](https://www.pololu.com/file/0J1921/step-up-voltage-regulator-u3v16fx-dimensions.pdf), leído |
| **U5** (Ra-02 con adaptador) | Una fila de 8 patillas | El adaptador tiene dos filas, separadas unos 25 mm | Fotos de un adaptador parecido, medido sobre foto |
| **U4** (ESP32) | 26 × 48 mm y filas a 22,86 mm | 28,17 × 51,31 mm y filas a **25,25 mm** | [Plano de Joy-it](https://joy-it.net/files/files/Produkte/SBC-NodeMCU-ESP32/SBC-NodeMCU-ESP32_dimensions.png), leído. Su hoja de datos dice 48 × 26: [PENDIENTE: medir la nuestra] |
| **U8** (microSD) | Girado: la tarjeta entraba por un lado de 22,8 mm | Entra por un lado de 25,4 mm, el contrario al de las patillas | [Archivos de Adafruit](https://raw.githubusercontent.com/adafruit/Adafruit-MicroSD-SPI-or-SDIO-card-breakout-PCB/master/Adafruit%20SDIO%20microSD.brd), leído |
| **S1 y S2** | 4 mm de ancho | 2,5 mm | [Plano de APEM](https://docs.rs-online.com/bb64/0900766b800b6598.pdf), leído |
| **F1 y F2** | 14,4 y 9,7 mm de alto | Hasta 18,4 y 13,7 mm: las patas llevan un doblez | [Hoja de Bourns](https://www.bourns.com/docs/product-datasheets/mf-r.pdf), leído |
| **Condensadores cerámicos** | Más pequeños que los que se venden | Hasta 5,1 × 3,2 × 6,6 mm; el de 1 µF, 9,1 × 7,6 × 3,8 | Kemet C330, leído en tiendas; C320, **supuesto**: es el mayor de los habituales |
| **Q1 y Q2** | Solo en el dibujo 3D: la lengüeta de metal, al revés. La placa estaba bien | Detrás, mirando las letras de frente | [Hoja de Infineon](https://www.infineon.com/dgdl/irfr9024npbf.pdf?fileId=5546d462533600a4015356311b8f2126), leído |
| Resistencias, D1, ferritas, BC547, R30 y R31 | Unas décimas más pequeñas que su máximo | Se usa el máximo de la hoja de datos | En la tabla |

U1, U6, U7, U9 y U10 coinciden con lo que dicen sus vendedores, pero **no hemos encontrado plano del fabricante**: hay que medirlos.

### Qué ha cambiado

- **Huellas nuevas** para U2, U3, U4, U5 y F2. Todas las piezas se han recolocado y las pistas se han vuelto a trazar. [Posiciones](../v4-pcb/posiciones-pcb.csv).
- **F1 y F2 van tumbados**, con las patas y su doblez a la vista. Así su altura real cabe de sobra: no hay que apretarlos contra la placa.
- **C5 y C6 pasan de la placa B a la A.** Son los filtros de las medidas de batería y de tapón. Es el mismo circuito y los mismos cables (W16 y W17), y quedan en la misma placa que el ESP32, que es quien los lee.
- **La tapa superior** cambia en dos sitios: las cuatro patas de la microSD, porque el lector va girado, y los huecos de los interruptores, de 2,5 mm en vez de 4. [Comparación de las 8 piezas](solucion-pcb-piezas-impresas.csv).
  - En el [`.fs`](../../cansat_piezas_v4.fs) de Onshape hay que cambiar cuatro parámetros: `sdX` = −9,57, `sdL` = 22,86, `sdW` = 25,4 y `swA` = 2,5. **No lo hemos tocado.**
- **Cables W09-W17**, entre las dos placas: siguen rectos y en orden, de 30,5 a 31,1 mm. En total hay 50 cables que suman 1.107 mm. [Largos](solucion-pcb-cables.csv).
- M01 y M02, en el BME280, se hacen con el cable de silicona de 30 AWG.

Exterior, varillas, propulsor y caja de alta tensión son iguales que en la v4.

## 3. Las dos placas

![PCB A, componentes](../imagenes-v4-pcb/07-placa-A-componentes.png)

![PCB B, componentes](../imagenes-v4-pcb/09-placa-B-componentes.png)

Los planos para imprimir están en [`cansat_A.pdf`](../../../hardware/pcb/cansat_A.pdf) y [`cansat_B.pdf`](../../../hardware/pcb/cansat_B.pdf): cada cara y el plano de montaje. El esquema, en [`cansat_pcb.pdf`](../../../hardware/pcb/cansat_pcb.pdf).

### La radio: ¿con adaptador o sin él?

| | (a) Ra-02 con adaptador de dos filas | (b) Ra-02 suelta, soldada por los bordes |
|---|---|---|
| ¿Cabe junto al ESP32? | **No.** Uno al lado del otro necesitan 48,6 mm y hay 46,8. Uno encima del otro, 71,7 y hay 61,0 | **Sí** |
| Masa (supuesta / leída) | Unos 4 g | 0,5 g, más 0,3 g del latiguillo |
| Medidas | Sin plano: habría que fiarse de fotos | Con [hoja de datos de Ai-Thinker](https://aithinker-static.oss-cn-shenzhen.aliyuncs.com/docs/Public%20Document%20Center/LoRa/lora/Specification/Ra-02_V1.1%20Specification-20171219.pdf) |
| Soldarla | Fácil: patillas cada 2,54 mm | Más difícil: 16 contactos cada 2 mm, por una sola cara |
| Cambiarla si se rompe | Desoldar 16 patillas | Difícil. Por eso se compran **dos** |
| Antena | – | Por el conector IPEX, con un latiguillo |

**Elegimos la (b).** No es la más cómoda, pero es la única que cabe, y la única con plano del fabricante.

**Qué hay que comprar:** 2 **Ai-Thinker RA-02** de 433 MHz (una de repuesto) y un latiguillo **Taoglas CAB.011**, de 95 mm, que se corta a unos 50. Ya están en la [lista de materiales](../../../hardware/lista-de-materiales.md).

**Cómo se suelda:**

1. **U5 se suelda antes que U4.** Sus contactos quedan a solo 0,4 mm del borde del ESP32: después el soldador no entra.
2. Pon estaño en una sola almohadilla de una esquina. Coloca la radio con el conector de antena hacia C8, funde ese estaño y mira que los 16 contactos estén centrados.
3. Suelda la esquina contraria. Luego, el resto, de uno en uno.
4. Con el polímetro, comprueba que no hay corto entre contactos vecinos. Dos vecinos que son GND sí deben pitar.
5. **No enciendas nunca la radio sin antena.**

**El ESP32 va casi pegado a la placa:** a 0,8 mm. Hay que quitar el plástico negro de sus tiras de pines y apoyarlo sobre una tira de 0,8 mm de grueso mientras se suelda.

### Ancho de las pistas

Una pista es un cable plano. Si es muy estrecha para su corriente, se calienta. Usamos la fórmula de la norma IPC-2221 para pistas exteriores:

> I = 0,048 · ΔT^0,44 · A^0,725 (I en amperios, ΔT en °C, A en milésimas de pulgada al cuadrado)

**Ejemplo, la batería.** El fusible F1 deja pasar 1,85 A. Aceptamos que la pista se caliente 10 °C. Sale A = 38 milésimas², que son 0,0245 mm². El cobre tiene 0,035 mm de grueso: 0,0245 / 0,035 = **0,70 mm de ancho**. Ponemos 1,2 mm.

| Red | Corriente | Ancho mínimo | Ancho elegido | Caída de tensión en 50 mm |
|---|---:|---:|---:|---:|
| Batería | 1,85 A (F1) | 0,70 mm | **1,2 mm** (0,8 entre patillas) | 38 mV |
| 5 V | 0,5 A (**supuesto**: 4 veces el consumo medio) | 0,12 mm | **0,6 mm** | 20 mV |
| Rama del propulsor antes de U3 | 0,5 A (F2) | 0,12 mm | **0,6 mm** | 20 mV |
| 3,3 V | 0,3 A (**supuesto**) | 0,06 mm | **0,4 mm** | 18 mV |
| 12 V | 0,13 A | 0,02 mm | **0,5 mm** | 6 mV |
| Señales | 0,02 A | 0,001 mm | **0,25 mm** | 2 mV |

Todas las redes están en [`anchos-de-pista.csv`](../../../hardware/pcb/anchos-de-pista.csv).

### Otras decisiones

- **Plano de masa.** El cobre que sobra en las dos caras es GND. La corriente vuelve por un camino corto y ancho, y hay menos ruido en las medidas. Cada patilla de GND se une al plano por cuatro brazos finos: si no, el cobre se llevaría el calor del soldador.
- **Antena del ESP32.** No hay cobre debajo, en ninguna cara, hasta el borde de la placa. Lo pide la [guía de Espressif](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32/pcb-layout-design.html), que además recomienda sacar la antena fuera de la placa. Aquí no cabe. En vuelo se usa la radio LoRa, no el wifi.
- **Antena de la Ra-02.** Sale por su conector IPEX, así que la placa no toca la señal de radio. Debajo del módulo solo hay masa: ninguna pista ni vía en esa cara.
- **Condensadores.** Los de 100 nF de alimentación quedan a entre 3,5 y 10,5 mm de su patilla. Los más alejados son C16 (100 µF, a 15,0 mm) y C7 (47 µF, a 14,0 mm); cada uno tiene más cerca otro de 100 nF. Es **peor que en la v1.0**, porque las piezas reales son más grandes. El peor de los de 100 nF es C8, el de la radio: [PENDIENTE: ver en el ensayo de la radio que los 3,3 V no caen al emitir].
- **Alta tensión.** El generador, el hilo y sus resistencias **no** tocan la placa. Solo entran las dos señales que ya entraban:
  - **ANILLO** (medida de corriente): D7 no la deja pasar de unos 25 V. Es la que recibiría una chispa, de 8 mA como mucho. Separación: **0,60 mm**, que en IPC-2221 vale hasta 100 V.
  - **VDIV** (medida de tensión): por 2 GΩ solo pasan 4 µA, y D8 y D9 la sujetan entre −0,4 y 3,7 V. Separación: **0,25 mm**, que vale hasta 30 V.
- **Serigrafía.** Cada pieza lleva su nombre en al menos una cara. Once de la placa B solo lo llevan por detrás, porque delante no cabe: Q1, R5, R10, R11, R14, R17, R18, R20, R21, R23 y R25. También están el +, la banda de los diodos, la patilla 1, el número de cada cable y «v1.1».

Esto no autoriza a encender nada: **la alta tensión solo se prueba con el mentor delante, y en vuelo solo con permiso escrito de la organización.**

## 4. ¿Por qué 1,6 mm?

| Grosor | Masa de las dos | Tensión a 20 g | FS | Se dobla | Frecuencia propia | Piezas impresas que cambian |
|---|---:|---:|---:|---:|---:|---:|
| 0,8 mm | 12,6 g | 6,4 MPa | 47 | 0,167 mm | 194 Hz | 1 (núcleo) |
| 1,0 mm | 14,9 g | 4,1 MPa | 73 | 0,085 mm | 272 Hz | 1 (núcleo) |
| **1,6 mm** | **21,9 g** | **1,6 MPa** | **188** | **0,021 mm** | **550 Hz** | **0** |

Todo **calculado**, como una viga apoyada en los dos carriles. **Supuesto:** el material aguanta 300 MPa y tiene un módulo de 22 GPa. Al doblar el grosor, la tensión baja 4 veces y lo que se dobla baja 8.

- **Resistir, resisten las tres.** La rigidez no decide.
- **El precio casi tampoco.** En JLCPCB las tres cuestan lo mismo. En Aisler, 0,8 mm sube de 24,07 a 129,48 € por diseño. En PCBWay, 0,8 cuesta como 1,6. [PENDIENTE: 1,0 mm en PCBWay]
- **La razón principal ya no vale.** Elegimos 1,6 para que las placas perforadas cupieran en el mismo núcleo. Como las perforadas no caben, esa ventaja ha desaparecido.
- **Mantenemos 1,6 porque es lo que está comprobado.** Pero 1,0 mm quita 7 g, cuesta lo mismo y el núcleo aún no está impreso. **Hay que decidirlo antes de pedir las placas y de imprimir el núcleo** (apartado 7).

El fabricante admite ±10 %: una placa de 1,6 puede medir 1,76 mm. El carril mide 1,8 mm, así que entra con solo 0,02 mm por lado. Hay que medirla con el calibre al llegar y, si roza, lijar el carril.

## 5. Comprobaciones

### Contra las piezas reales: lo que faltaba

[`comparar_modulos.py`](../../../hardware/pcb/programas/comparar_modulos.py) compara cada huella y cada pieza del modelo 3D con las dos tablas de datos reales. Esas tablas están **separadas del diseño**. El programa gira la pieza real hasta que encaja lo mejor posible en los agujeros, pero **nunca le da la vuelta como en un espejo**. Por eso una huella con las patillas al revés no puede pasar. Mira:

- que cada patilla real tenga su agujero, en su sitio y con su red;
- que la pata más gruesa quepa en el agujero más estrecho que admite el fabricante ([+0,13/−0,08 mm en JLCPCB](https://jlcpcb.com/help/article/difference-and-tolerance-explanation-between-via-and-pad-holes));
- que el contorno y la altura del modelo no sean menores que los reales;
- que dos piezas reales no se pisen, no se salgan de la placa y no toquen la funda.

**Resultado: 322 comparaciones de 88 piezas, todas bien.**

**¿Habría descubierto los errores de la v1.0?** Sí. Le hemos dado los datos guardados de la v1.0 y otros cuatro fallos:

| Fallo | ¿Lo detecta? | Qué dice |
|---|---|---|
| v1.0: **U2** | **Sí** | El módulo real se sale 10,8 mm del dibujo y pisa C1 y C15 más de 3,4 mm |
| v1.0: **U3** | **Sí** | Lo mismo que en U2 |
| v1.0: **U5** | **Sí** | 8 patillas sin agujero, y las otras hasta a 15 mm de su sitio |
| v1.0: U4 | Sí | Patillas a 1,2 mm de su agujero, y el módulo se sale 3,4 mm |
| U7 en espejo, en la placa y en el modelo a la vez | Sí | Se sale 10 mm de la placa |
| Radio con SCK y MISO cambiados | Sí | 2 patillas con una red que no es la suya |
| Q1 con la lengüeta al otro lado | Sí | Mira hacia donde no debe |
| Agujeros de 0,8 mm en el ESP32 | Sí | Al agujero le faltan 0,19 mm |

**Lo que no puede saber:** si la pieza que llegue es como su plano. Para eso hay que medirla.

### De las placas

| Comprobación | Resultado |
|---|---|
| Conexiones de cada PCB contra el circuito v4 | 109 en A y 151 en B: **0 diferencias** |
| Esquema contra el circuito v4 | 250 patillas, 0 diferencias; ERC sin avisos |
| DRC de KiCad con las reglas del fabricante | 0 errores y 0 avisos en las dos |
| Redes sin unir | 0 y 0 |
| Fallos a propósito en la placa | 5 de 5 detectados, y 1 de 1 en el esquema |

**Cómo se comparan.** El programa no se fía del nombre que KiCad da a cada red. Mira la forma del cobre, ve qué patillas quedan unidas y lo compara con el circuito. Así también se vería un corto. Los cinco fallos son: borrar un trozo de VBAT, quitar una vía, añadir una pista de más, cambiar dos patillas de Q1 y quitar el plano de masa.

Tablas: [placas y piezas reales](../../../hardware/pcb/comprobacion-pcb.csv) y [esquema](../../../hardware/pcb/comprobacion-esquema.csv).

### Del CanSat, las mismas de la v4

| Comprobación | v1.1, con las medidas reales |
|---|---|
| Choques | **0** en 525 sólidos (2.434 parejas) |
| Fuera de Ø66 × 115 mm | **0** |
| Redes de punta a punta | **60 de 60** |
| Rutas de los cables | 50 cables, 1.107 mm, sin puentes; ninguna curva por debajo de 1 diámetro |
| Alta tensión | 201 parejas a menos de 20 mm; mínimo, **3,0 mm de PLA**; 0 no cumplen |
| Montaje | **32 de 32** pasos entran; el soldador llega a **93 de 93** |
| Resistencia: FS más bajo (pedimos 4) | **4,1** |
| Aire del propulsor frente al diseño de 14 piezas | **+21 %** y **+34 %** |
| Holguras | **18 de 18** bien |
| Fallos a propósito | **14 de 14** detectados |

La v1.0 también pasaba esta lista, pero con contornos equivocados: por eso **sus resultados no valían**.

### Lo que va más justo

La tabla compara lo que la pieza **puede crecer** antes de tocar algo con lo que **dudamos** de su medida. Si puede crecer menos que la duda, hay que medirla.

| Pieza | Puede crecer (mm) | Duda (mm) |
|---|---:|---:|
| **U1 Protección** | 0,4 | 2,0 |
| **U10 Generador** | 0,4 | 1,0 |
| **U7 ADS1115** | 1,3 | 3,0 |
| U9 GPS | 0,3 | 0,5 |
| U8 microSD | 0,2 | 0,3 |
| U6 BME280 | 0,4 | 0,5 |

Las demás tienen más sitio que duda; la siguiente es C3, un electrolítico (0,6 frente a 0,5). Listas completas: [qué deja de caber](solucion-pcb-que-deja-de-caber.csv) y [holguras](solucion-pcb-holguras.csv).

## 6. Precio y plazo

Precios **leídos el 24-12-2026** en calculadoras públicas, dando solo medidas, capas, grosor y cantidad. Son para **los dos diseños**, con la cantidad mínima, 1,6 mm y estaño sin plomo. Totales con envío a Madrid, IVA del 21 % y aduana.

| Fabricante | Placas | Placas (€) | Envío (€) | Aduana (€) | IVA (€) | **Total (€)** | Fabricar | Enviar |
|---|---|---:|---:|---:|---:|---:|---|---|
| [JLCPCB](https://cart.jlcpcb.com/quote) (China), económico | 5 + 5 | 5,99 | 1,40 | 5,00 | 2,18 | **14,58** | 2 días | 10-12 laborables |
| **JLCPCB, DHL con aduana incluida** | 5 + 5 | 5,99 | 20,82 | 5,00 | 6,26 | **38,07** | 2 días | **2-4 laborables** |
| [PCBWay](https://www.pcbway.com/orderonline.aspx) (China), económico | 5 + 5 | 9,37 | 4,66 | 5,00 | 3,58 | **22,60** | 1 día | 6-10 laborables |
| PCBWay, FedEx | 5 + 5 | 9,37 | 20,17 | 5,00 | 6,83 | **41,37** | 1 día | 4-6 laborables |
| [Aisler](https://aisler.net/en) (Alemania), Budget | 3 + 3 | 40,45 | gratis | – | 8,50 | **48,95** | 10 laborables | [4-14 días](https://community.aisler.net/t/a-quick-primer-about-shipping-at-aisler/672) |
| Aisler, Blitz | 3 + 3 | 68,00 | gratis | – | 14,28 | **82,28** | 2 laborables | 4-14 días |
| [Multi-CB](https://portal.multi-circuit-boards.eu/) (Alemania) | 3 + 3 | 31,44 | [5,50](https://www.multi-circuit-boards.eu/en/pricing/delivery-costs/dhl-delivery-costs.html) | – | 7,76 | **44,70** | 8 laborables | 3-5 laborables |

Los totales son **calculados** con lo leído. Cambio: 1 € = 1,0678 $ (BCE, 23-12-2026).

- **JLCPCB:** no se ve si la oferta de 2 $ vale para los dos diseños a la vez. Si no vale, y el envío no tiene descuento, el económico sale por 24,19 €. [PENDIENTE: verlo en el carrito]
- **Aisler** no abre hasta el 4 de enero. **Multi-CB** solo vende a empresas y centros públicos: tendría que pedir el instituto.
- **Fabricante español:** no hemos encontrado ninguno con calculadora pública. [PENDIENTE: pedir presupuesto, si interesa]

### La aduana

Desde 2026 los paquetes pequeños de fuera de la UE ya no entran libres. Según la [Agencia Tributaria](https://sede.agenciatributaria.gob.es/Sede/aduanas/comercio-electronico-pipe-envios-particulares/compras-internet-envios-particulares/envios-valor-hasta-150-euros.html), hasta 150 € se pagan:

- **3 €** de arancel por cada clase de artículo, desde el 1 de julio de 2026. Contamos las dos placas como la misma clase (**supuesto**).
- **2 €** de tramitación, desde el 1 de noviembre de 2026.
- **IVA** del 21 %.

El transportista puede cobrar además su gestión. [PENDIENTE: importe en los envíos económicos]. Con DHL «aduana incluida» (DDP) no debería haber sorpresas.

### ¿Hasta cuándo se puede pedir?

La [lista de tareas](../../../documentos/lista-de-tareas.md) pone soldar la electrónica el **10 de febrero**. El Año Nuevo chino es el 6 de febrero: [PCBWay cierra del 4 al 7](https://www.pcbway.com/blog/News/Holiday_Schedule_of_Chinese_New_Year_2027_4665fdf4.html) y [NCAB da festivo del 5 al 12](https://www.ncabgroup.com/blog/news/chinese-new-year-2027). No hemos encontrado el calendario de 2027 de JLCPCB: contamos con que también para. [PENDIENTE]

| Paso | Fecha (con envío rápido) |
|---|---|
| Primer pedido, **como muy tarde** | **Jueves 14 de enero** (mejor, el lunes 11) |
| Llegan las placas | 20-22 de enero |
| Probar los módulos, medir y soldar una placa de prueba | Hasta el 27 de enero |
| Segundo pedido, si hace falta, **como muy tarde** | **Jueves 28 de enero** |
| Sale de China, antes de la fiesta | 1 de febrero |
| Llega la segunda tanda | 3-5 de febrero |
| Soldar la electrónica | 10 de febrero |

- **Con envío económico** la primera tanda hay que pedirla el **4 de enero**. Solo vale si para entonces ya están medidos los módulos.
- **Con Aisler** no hay fiesta, pero su envío va de 4 a 14 días: la segunda tanda podría llegar el 15 de febrero.
- **El problema real son los módulos.** Hay que tenerlos en la mano antes del 11 de enero. **U2, U3, U4, U5 y U7 se piden como muy tarde el 27 de diciembre** ([primera compra](../../../docs/primera-compra.md)). Si no llegan, mejor soldar más tarde que pedir a ciegas. **Ya no hay plan B con placas perforadas** (apartado 8).

**Lo más razonable:** JLCPCB, 1,6 mm, con envío DHL, 38,07 €. Si se repite, otros 38,07 €.

<a id="7-coste-de-lo-que-vuela"></a>

## 7. Coste y masa

### Coste de lo que vuela: 380,98 €

Ahora hay **una sola cifra**. Es la suma de las líneas que vuelan de [`hardware/lista-de-materiales.csv`](../../../hardware/lista-de-materiales.csv): el programa la lee de ahí y ya no lleva precios propios. El límite de las [bases](https://esero.es/wp-content/uploads/2026/09/bases-del-desafio-cansat-2026-2027.pdf) es de 500 €: sobran 119,02 €.

| Grupo | € |
|---|---:|
| Energía | 18,80 |
| Módulos de vuelo | 107,60 |
| Alta tensión y propulsor | 82,18 |
| Semiconductores y protección | 8,77 |
| Resistencias y condensadores | 6,59 |
| Montaje y cables, con el pedido entero de PCB (7,25 €) | 74,27 |
| Estructura | 36,86 |
| Paracaídas | 45,91 |
| **Total** | **380,98** |

**¿Por qué sube 22,13 €?** Casi todo son los elevadores de Pololu (+13,35 €), que estaban a precio de Estados Unidos, sin IVA. El resto, los transistores (+3,46 €) y la radio con su latiguillo (+4,38 €). El detalle está en la [lista de materiales](../../../hardware/lista-de-materiales.md).

**Dos precios de la lista son dudosos.** El cable de 30 AWG (5,45 €) son dólares con IVA, sin pasar a euros. Las 2 tuercas de ojo (5,55 €) no cuadran con las 1,19 libras de cada una. En los dos casos el precio real debería ser menor. [PENDIENTE: corregirlos en la lista cuando se compren]

Las bases no aclaran si cuentan las placas que sobran del pedido mínimo ni los envíos. Contamos el pedido entero, sin envío. Con el envío rápido y la aduana serían 411,80 €. [PENDIENTE: preguntar a la organización]

### Masa

| | v1.0 | **v1.1** |
|---|---:|---:|
| Todo en su mínimo | 296 g | **294 g** |
| Nominal | 332 g | **329 g** |
| Lo peor razonable | 342 g | **339 g** |
| Todo en su máximo | 381 g | **376 g** |

La radio sin adaptador quita 3,5 g. El latiguillo suma 0,3 g y la tapa superior, otros 0,3. El fijador de roscas y los terminales M3 de W50 y W51 están contados: van en las filas «Silicona neutra, barniz, fijador y pegamento» y «Cuatro tuercas M3, dos terminales…». Desglose: [`solucion-pcb-masa.csv`](solucion-pcb-masa.csv).

**La condición de Ricardo (D18) son 348 g en el peor caso, y estamos en 376: sobran 28 g.** Esto es lo que se puede hacer. **No hemos cambiado nada: lo tiene que decidir Ricardo.**

| Cambio | Quita | Qué se pierde |
|---|---:|---|
| **Pesar cada pieza al llegar** | Hasta 48 g **de duda**, no de masa | Nada. El máximo supone que todas las piezas salen a la vez lo más pesadas posible. Pesadas, el peor caso es lo que marque la balanza |
| **PCB de 1,0 mm** | 7 g | Casi nada: FS 73 en vez de 188. Cambia la ranura del núcleo, que aún no está impreso |
| PCB de 0,8 mm | 9,3 g | Lo mismo, con FS 47. Se dobla más: las soldaduras sufren más con las vibraciones |
| Celda 18500 en vez de 18650 | Unos 13 g | Un tercio de la batería, más o menos: de unas 13 h a unas 8-9 (**supuesto:** celda de 2.000 mAh; piden 4 h). Hay que rehacer la cuna y repetir las comprobaciones |
| Paredes de la caja a 1,2 mm por encima de z = 71 | Unos 2 g | Hay que repetir la comprobación de alta tensión |

- Los tres recortes juntos (PCB de 0,8, celda 18500 y paredes) quitan unos 24 g: el máximo bajaría a 352. **No llegan a 348 sin pesar.**
- El nominal (329 g) y lo peor razonable (339 g) **sí cumplen** los 348.
- **Nuestra propuesta:** pesar las piezas al recibirlas y pasar a PCB de 1,0 mm. Dejar la celda 18500 solo por si la balanza da malas noticias.

## 8. ¿Y las placas perforadas?

**No caben con las medidas reales.** Lo comprueba [`no_cabe.py`](../v4/no_cabe.py):

| Manera de poner el ESP32 y la radio en la placa A | Hacen falta | Hay | ¿Cabe? |
|---|---:|---:|---|
| Radio con adaptador, al lado | 48,6 mm | 46,8 mm | No |
| Radio con adaptador, encima | 71,7 mm | 61,0 mm | No |
| Radio suelta, al lado | 44,2 mm | 46,8 mm | De ancho sí, pero sus contactos van cada 2 mm y los agujeros cada 2,54: no coinciden |

El programa ha buscado además otra colocación con todas las piezas. La mejor de 8 búsquedas deja 6 piezas pisándose. **No la hemos forzado.**

Entonces, **¿cuál es el plan B?**

1. **Una segunda tanda de PCB**, pedida como muy tarde el **28 de enero**. Son otros 38 € y una semana.
2. **Si falla una pista,** se corta y se pone un cable. No hace falta otra tanda.
3. **Placas perforadas, solo en la mesa.** Fuera del CanSat sí sirven para probar los módulos y el programa mientras llegan las PCB. No sirven para volar.

Las PCB quitan además los **185 puentes a mano** de la versión perforada. Eran 185 ocasiones de equivocarse.

## 9. Qué hay que medir antes de pedir

Usa la [hoja de medidas](../../../documentos/imprimir/hoja-de-medidas-pcb.pdf), con calibre y tres veces cada medida.

| Pieza | Qué medir | Dibujado | Por qué |
|---|---|---|---|
| **U4 ESP32** | Distancia entre las dos filas de pines, ancho y largo | 25,25 mm; 28,17 × 51,31 mm | El plano y la hoja de datos de Joy-it **se contradicen**. Si las filas salen a 22,86, la placa no vale |
| **U7 ADS1115** | Largo, ancho y orden de los 10 pines | 28 × 17 mm | Se vende también uno de 30 × 20 |
| **U5 Ra-02** | Que los 16 contactos caigan sobre el plano 1:1 | 16 × 17 mm, cada 2 mm | Tiene plano, pero es la más difícil de cambiar |
| **U2 y U3** | Orden de VIN, GND y VOUT | VOUT, GND, VIN | Tienen plano. Es el error de la v1.0: se mira dos veces |
| **Condensadores** | Largo, ancho y alto de uno de cada clase | Cerámico, 5,1 × 3,2 × 6,6 mm; el de 1 µF, 9,1 × 3,8 × 7,6; electrolíticos, Ø6,3 × 11 y Ø5 × 11 | La tienda no da todas las medidas |
| **U1, U6, U9 y U10** | Los tres lados | 22 × 8 × 3; 15,4 × 11,6 × 2,5; 22 × 20 × 6; 42 × 25 × 21 mm | No tocan la PCB, pero sí las piezas impresas: antes de **imprimir** |
| **Latiguillo** | Pesarlo y ver que encaja a presión en la radio | 0,3 g | Es supuesto |

**La prueba de papel.** Imprime cada placa **a escala 1:1** desde KiCad y mide el borde: 50,8 mm. Pégala en un cartón y pincha los módulos. Cuesta cinco minutos y evita la mayoría de los errores. Ojo: `cansat_A.pdf` y `cansat_B.pdf` están a escala 3:1 y no sirven para esto.

**La prueba del carril.** Imprime un trozo de núcleo y prueba una placa de 1,6 mm.

Lo demás que pide medir la v4 ([apartado 10](solucion.md#10-qué-hay-que-medir-antes-de-imprimir)) sigue haciendo falta.

## 10. Cómo hacer el pedido

Lo hace una persona del equipo, con permiso del mentor. Nosotros **no** hemos creado cuentas ni subido archivos.

1. **Decidir el grosor:** 1,6 mm, como está, o 1,0 mm. Con 1,0 hay que cambiar antes el núcleo.
2. Medir los módulos. Si algo cambia, corregir `datos-reales.csv` y el diseño, y repetir `hacer_pcb.py`. Tiene que acabar en «BIEN».
3. Hacer la prueba de papel.
4. Subir [`cansat_A_v1.1.zip`](../../../hardware/pcb/fabricacion/cansat_A_v1.1.zip) y, como otro diseño, [`cansat_B_v1.1.zip`](../../../hardware/pcb/fabricacion/cansat_B_v1.1.zip). **Los que empiezan por `NO-PEDIR` no.**
5. Elegir: **2 capas, 50,8 × 60,96 mm, 5 unidades, 1,6 mm, cobre de 1 oz, estaño sin plomo (lead-free HASL), verde con letras blancas**. Lo demás, como viene.
6. Mirar la vista previa: contorno, agujeros y letras por las dos caras. Tiene que poner «v1.1». La zona sin cobre bajo la antena está bien así.
7. Comprobar en el carrito el precio de los dos diseños, el envío con aduana incluida (DDP) y la fecha de entrega.
8. Al llegar: medir el grosor, pesarlas y comprobar con el polímetro, **antes de soldar**, que no hay corto entre GND y batería, 5 V, 3,3 V y 12 V.

## 11. Otras cosas que hay que saber

- **Separación entre el hilo y el anillo: 12 mm como máximo.** La especificación permite de 8 a 14 mm con 20 mm libres encima. Las dos cosas a la vez no caben:
  - El anillo está a z = 8 mm y el conducto acaba a 40. Quedan 40 − 8 − separación. Con 12 mm, **20 libres**; con 14, solo 18.
  - Recolocar las placas no ayuda: están por encima del separador.
  - Subir el separador tampoco se puede: 43 mm, más la celda de 65, sus contactos y la tapa ya llenan los 115.
  - Si el ensayo P3 pide 14 mm, hay que imprimir la **base del conducto** con el anillo a 6 mm (`zAnillo` = 6). Es una pieza y no afecta a la electrónica.
- **Tuercas de ojo.** Si se aflojan, el cuerpo queda suelto. Propuesta: una gota de **fijador de roscas desmontable (azul)** en cada una y una **marca de rotulador** que cruce de la tuerca a la varilla. Si las dos mitades de la marca no coinciden, se ha movido.
  - **No estorba a la masa.** Los terminales de W50 y W51 están en las tuercas de en medio, sobre el separador. Ahí **no** se pone fijador: metal contra metal.
  - Con el fijador seco, medir con el polímetro entre cada tuerca de ojo y GND: menos de 1 Ω. Las tuercas de ojo también deben quedar a GND.
  - Algunos fijadores agrietan plásticos. Ponerlo dentro de la tuerca, sin que chorree. [PENDIENTE: probarlo en un trozo de PLA]
  - Hay que volver a ponerlo cada vez que se saque la microSD, porque para eso se aflojan estas tuercas.

## 12. Imágenes

Llevan el mismo número y encuadre que en la v4.

| Imagen | Qué enseña |
|---|---|
| [02](../imagenes-v4-pcb/02-interior-transparente.png) y [03](../imagenes-v4-pcb/03-interior-alta-tension.png) | Interior por los dos lados |
| [05](../imagenes-v4-pcb/05-corte-por-las-varillas.png) | Corte por las dos varillas |
| [07](../imagenes-v4-pcb/07-placa-A-componentes.png) y [08](../imagenes-v4-pcb/08-placa-A-soldaduras.png) | PCB A por sus dos caras |
| [09](../imagenes-v4-pcb/09-placa-B-componentes.png) y [10](../imagenes-v4-pcb/10-placa-B-soldaduras.png) | PCB B por sus dos caras |
| [11](../imagenes-v4-pcb/11-despiece.png) | Despiece |

El exterior es como el de la [v4](../imagenes-v4/01-exterior.png); solo cambian los huecos de los dos interruptores, que ahora son más estrechos.

## 13. Repetirlo

```
python hardware/pcb/programas/hacer_pcb.py              las placas, con sus comprobaciones (unos 3 minutos)
python hardware/pcb/programas/comparar_modulos.py       solo la comparación con las piezas reales, y con la v1.0
python mecanica/render/v4-pcb/hacer_v4_pcb.py           la mecánica y las imágenes
python mecanica/render/v4/no_cabe.py                    por qué no caben las placas perforadas
```

Se usa el mismo Python que en la v4, más KiCad 10. Con `hacer_pcb.py sin-pistas` se rehacen los archivos con las pistas ya trazadas.

| Carpeta | Qué hay |
|---|---|
| [`hardware/pcb/`](../../../hardware/pcb/) | Proyecto de KiCad, datos de las piezas reales, reglas, huellas, esquema y PDF |
| `hardware/pcb/fabricacion/` | Un zip por placa, con gerbers y taladros |
| `hardware/pcb/programas/` | Los programas que colocan, trazan, dibujan y comprueban las placas |
| [`mecanica/render/v4-pcb/`](../v4-pcb/) | Los cambios sobre los programas de la v4, que se usan sin copiarlos |
| `solucion-pcb-*.csv`, en esta carpeta | Todas las tablas |

Las posiciones salen de un solo archivo, que leen el modelo mecánico y KiCad. Así no pueden decir cosas distintas. Las medidas reales salen de **otro** archivo: así un error en uno se ve al compararlo con el otro.

## 14. Qué queda por actualizar

No lo hemos tocado:

- **Onshape:** los cuatro parámetros de la tapa superior (apartado 2).
- **El plan B:** la especificación (D8), la lista de tareas, la lista de materiales y la primera compra dicen que son las placas perforadas. Ya no lo son (apartado 8).
- **Masa:** la especificación da 331,5 y 380,9 g. Ahora son 328,6 y 376,5.
- **Guía de montaje y tabla de cables:** posiciones, largos, orden de soldadura (U5 antes que U4) y C5 y C6 en la placa A.
- **Regulación del hilo:** de 8 a 12 mm, no a 14.
