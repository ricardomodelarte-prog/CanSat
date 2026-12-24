# Versión con PCB: la v4 con dos placas a medida (v1.2, de 1,0 mm)

> **✅ Los archivos buenos son los de la v1.2, de 1,0 mm. ⛔ NO PIDAS ni la v1.0 ni la v1.1.** La v1.0 tenía mal cuatro huellas. La v1.1 es el mismo circuito, pero de 1,6 mm: **una placa de 1,6 ya no entra en la ranura del núcleo.** Sus zip se guardan con el nombre `NO-PEDIR_…`.
>
> **La v1.2 tampoco se pide todavía.** Primero hay que medir las piezas y hacer la prueba de papel (apartado 9).

**Estado: es la versión elegida.** Ricardo decidió el 24-12-2026 usar PCB a medida (decisión [D8](../../../docs/especificacion.md#decisions-log)) y, el mismo día, que sean de **1,0 mm**. No hay nada pedido, impreso, montado ni ensayado.

Etiquetas: **calculado** (sale de un programa o de una cuenta), **leído** (visto en un plano, una hoja de datos o una web), **medido sobre foto**, **supuesto** (lo hemos puesto nosotros) y **[PENDIENTE: …]**. No hay ningún dato medido con calibre.

![Las dos placas dentro del CanSat](../imagenes-v4-pcb/02-interior-transparente.png)

## 1. El resultado en pocas líneas

- **La placa es la misma que en la v1.1.** Mismo circuito, mismos sitios, mismas pistas y mismos agujeros. Solo cambian el grosor y las letras, que ahora dicen «v1.2 1.0 mm».
- **Todo cabe con las medidas reales.** 0 choques, 0 errores del DRC (el revisor de placas de KiCad), 0 redes sin unir y 0 diferencias en 250 patillas del esquema.
- **Cambia una pieza impresa respecto a la v1.1: el núcleo,** por la ranura. Respecto a la versión de las placas perforadas son dos: el núcleo y la tapa superior. Aún no se ha impreso ninguna.
- **La placa entra con más juego:** 0,4 mm en vez de 0,2. Se apoya en el labio de **fuera** (apartado 4).
- **Aguantar 20 g, aguanta de sobra** (factor de seguridad 78). **Lo que empeora es la vibración:** se dobla casi 4 veces más que la de 1,6 (apartado 4).
- **Masa: 322 g** (antes, 329). Si todo saliera en su máximo, **369 g** (antes, 376). **Sigue sin cumplir los 348 g del peor caso** que pidió Ricardo (apartado 7).
- **El precio no cambia:** 38,07 € con envío rápido. **Coste de lo que vuela: 395,84 €** (apartado 7).
- **El generador se desenchufa sin soldar,** con un conector en su cable (J2). No cambia ni la PCB ni las piezas impresas ([apartado 11](#conector-j2)).
- **Fecha buena para pedir,** el **lunes 11 de enero**; como muy tarde, el **jueves 14**.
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

### Qué cambió en la v1.1

- **Huellas nuevas** para U2, U3, U4, U5 y F2. Todas las piezas se han recolocado y las pistas se han vuelto a trazar. [Posiciones](../v4-pcb/posiciones-pcb.csv).
- **F1 y F2 van tumbados**, con las patas y su doblez a la vista. Así su altura real cabe de sobra: no hay que apretarlos contra la placa.
- **C5 y C6 pasan de la placa B a la A.** Son los filtros de las medidas de batería y de tapón. Es el mismo circuito y los mismos cables (W16 y W17), y quedan en la misma placa que el ESP32, que es quien los lee.
- **La tapa superior** cambia en dos sitios: las cuatro patas de la microSD, porque el lector va girado, y los huecos de los interruptores, de 2,5 mm en vez de 4. [Comparación de las 8 piezas](solucion-pcb-piezas-impresas.csv).
- **Cables W09-W17**, entre las dos placas: siguen rectos y en orden. En la v1.2 miden de 31,7 a 32,3 mm, 1,2 más que en la v1.1, porque la cara de soldar queda más lejos del centro. En total hay 50 cables que suman 1.157 mm; dos de ellos, W42 y W43, van partidos por el conector J2. [Largos](solucion-pcb-cables.csv).
- M01 y M02, en el BME280, se hacen con el cable de silicona de 30 AWG.

Exterior, varillas, propulsor y caja de alta tensión son iguales que en la v4.

### Qué cambia en la v1.2

- **Grosor de las dos placas:** de 1,6 a 1,0 mm. Pesan 7,0 g menos.
- **Letras por las dos caras:** «CanSat PCB-A v1.2 1.0 mm» y lo mismo en la B. Los gerbers no dicen el grosor: **se elige a mano en el pedido**. Con las letras y un calibre se ve si han mandado otra cosa.
- **Núcleo:** ranura de 1,4 mm en vez de 1,8, y más hacia fuera. Pesa 0,1 g más.
- **Los componentes no se mueven:** la cara de los componentes está en el mismo sitio que en la v1.1. Lo que se ha comprobado que cabía sigue cabiendo igual.
- **Onshape:** [`mecanica/cansat_piezas_v4.fs`](../../cansat_piezas_v4.fs) ya lleva la tapa superior y el núcleo nuevos, y las dos PCB con sus agujeros y sus componentes de verdad. Compila en Onshape sin errores ni avisos (24-12-2026): [Feature Studio «CanSat piezas v4 (PCB 1,0 mm)»](https://cad.onshape.com/documents/6d1e92f70ba0df8f1b39c078/w/e435904da991fb2ff7f6d9b0/e/f05ecd68f04b21cedfcc986d). Salen las 8 piezas con [los volúmenes esperados](../../onshape-v4-esperado.csv) y 0 choques ([resultados](../../README.md#qué-se-ha-comprobado-en-onshape)). **Esta es la versión buena**; la «(perforada)» ya no vale, porque no cabe con las medidas reales.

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
- **Serigrafía.** Cada pieza lleva su nombre en al menos una cara. Once de la placa B solo lo llevan por detrás, porque delante no cabe: Q1, R5, R10, R11, R14, R17, R18, R20, R21, R23 y R25. También están el +, la banda de los diodos, la patilla 1, el número de cada cable y «v1.2 1.0 mm».

Esto no autoriza a encender nada: **la alta tensión solo se prueba con el mentor delante, y en vuelo solo con permiso escrito de la organización.**

## 4. La placa de 1,0 mm: ranura, rigidez y vibración

### La ranura del núcleo

| | v1.1 | **v1.2** |
|---|---:|---:|
| Placa | 1,6 mm (de 1,44 a 1,76) | **1,0 mm (de 0,9 a 1,1)** |
| Ranura dibujada, desde el eje del CanSat | de 15,95 a 17,75 mm | **de 16,30 a 17,70 mm** |
| Ancho de la ranura | 1,8 mm | **1,4 mm** |
| Juego total con la placa normal | 0,2 mm | **0,4 mm** |
| Juego con la placa más gruesa | 0,04 mm | **0,3 mm** |
| Y si además la ranura sale 0,2 mm más estrecha | **no entra** | **0,1 mm: entra** |

**¿Por qué 0,4 mm de juego?** Hay que sumar dos errores:

- **El fabricante.** El grosor puede variar un [±10 %](https://jlcpcb.com/capabilities/Capabilities) (leído): la placa puede llegar de 1,1 mm. Son 0,1 mm.
- **La impresora.** Las ranuras suelen salir más estrechas que en el dibujo, porque el plástico se ensancha al salir. Contamos 0,2 mm en total (**supuesto**: lo mide la prueba de carril del apartado 9).

1,0 + 0,1 + 0,2 = 1,3 mm. Dejamos 1,4 para que aun así sobre 0,1.

**¿Hacia qué cara se apoya? Hacia fuera,** contra el labio del lado de los componentes. Por tres razones:

1. **Los componentes se quedan donde estaban.** Las holguras más justas están en ese lado: con las varillas y con la ventana del USB.
2. **Lo que se gana queda dentro,** en el lado de las soldaduras: 0,6 mm más de sitio hasta la caja de alta tensión.
3. **Si se apoyara dentro,** el conector USB quedaría 0,35 mm más adentro y la clavija rozaría la tapa. Habría que cambiar también la tapa superior y la funda.

Como hay juego, **la placa hay que fijarla**: se empuja hacia fuera y se ponen **cuatro puntos de silicona neutra** en el rincón entre la placa y el labio de fuera, a 1 cm de cada esquina. Se llega bien antes de poner la funda. Esa silicona ya está en la cuenta de la masa.

**Hemos probado los extremos.** El programa [`carril.py`](../v4-pcb/carril.py) mueve las placas con todo lo que llevan soldado. Prueba 18 casos: placa de 0,9, 1,0 y 1,1 mm; ranura de 1,2, 1,4 y 1,6; apoyada fuera y apoyada dentro.

| Qué se mira | Placa y ranura normales, apoyada fuera | El peor de los 18 casos |
|---|---:|---:|
| Componentes con lo que tienen alrededor | 0,41 mm (FB1 con la varilla) | **0,31 mm** |
| Patillas y soldaduras con lo que tienen alrededor | 0,62 mm (con el separador, por abajo) | **0,62 mm** |
| Clavija USB en su ventana (clavija de 8 mm de alto, **supuesta**) | 0,35 mm | **0,25 mm** apoyada fuera; **roza 0,25 mm** apoyada dentro |

- **Nada toca, por ninguno de los dos lados.** Los cables no están en esta cuenta: son blandos y ceden.
- **Una placa de 1,6 mm no entra.** El programa lo detecta, y también si los componentes estuvieran 1 mm más afuera.
- **Recorta las patillas a 1 mm como mucho** por detrás. Con una placa más fina asoman 0,6 mm más que antes.

Tabla completa: [`solucion-pcb-carril.csv`](solucion-pcb-carril.csv).

### Rigidez y vibración

**Cómo está calculado.** Dividimos cada placa en 480 rectángulos (elementos finitos). Va sujeta por los dos carriles y lleva el peso máximo de cada componente en su sitio: 26 g la A y 27 g la B. El método se ha probado antes con dos placas de libro: el error es menor que un 0,1 %. **Supuestos:** el material aguanta 300 MPa y tiene un módulo de 22 GPa, menos lo que quitan los agujeros (de un 6 a un 9 %). No contamos la ayuda del cobre ni la de los módulos.

| La peor de las dos placas | 0,8 mm | **1,0 mm** | 1,6 mm |
|---|---:|---:|---:|
| Masa de las dos | 12,6 g | **14,9 g** | 21,9 g |
| Tensión a 20 g | 5,8 MPa | **3,9 MPa** | 1,7 MPa |
| Factor de seguridad (pedimos 4) | 52 | **78** | 179 |
| Se dobla a 20 g | 0,19 mm | **0,10 mm** | 0,03 mm |
| Frecuencia propia | 189 Hz | **259 Hz** | 497 Hz |
| Alabeo debajo de la Ra-02 a 20 g | 0,020 mm | **0,011 mm** | 0,003 mm |
| Vibración de la placa que aguantan las soldaduras de la Ra-02 | 20 g | **31 g** | 71 g |

**¿Qué empeora de verdad?**

- **Romperse, no.** Hay margen de sobra. Sujeta solo por los cuatro puntos de silicona, el factor de seguridad es 46.
- **Tocar algo al doblarse, tampoco:** 0,1 mm es menos que cualquier holgura.
- **La vibración, sí.** La placa se dobla casi 4 veces más, vibra a la mitad de frecuencia y sus soldaduras aguantan **menos de la mitad** de vibración que con 1,6 mm.

**¿Es un problema para la Ra-02?** Es la pieza más delicada: no tiene patas que cedan, y sus 16 soldaduras se llevan todo lo que se dobla la placa. Usamos la [regla de Steinberg](https://www.vibrationdata.com/tutorials2/electronic_rd_n.pdf), que da cuánto puede doblarse una placa al vibrar sin que se cansen las soldaduras. Hemos puesto el valor más duro de su tabla y la pieza en el centro.

- **A 20 g quietos:** se dobla 0,10 mm y la regla permite 0,15. Bien.
- **Un golpe:** la regla permite 6 veces más, 0,92 mm. Un golpe de 20 g de repente dobla la placa el doble que una carga lenta, 0,20 mm. Bien.
- **Vibración larga justo a 259 Hz:** es lo peor. La placa se mueve entonces de 10 a 20 veces más que el cohete (**supuesto**): bastarían de 1,5 a 3 g del cohete para llegar al límite. Pero ese límite es para 20 millones de vaivenes: a 259 Hz son **21 horas seguidas**, y el vuelo dura minutos.

**Conclusión:** 1,0 mm vale, con dos condiciones: los cuatro puntos de silicona y mirar con lupa las 16 soldaduras de la Ra-02 después del ensayo de 20 g. [PENDIENTE: preguntar a la organización qué vibración da el cohete; nuestro requisito R9 solo habla de 20 g]

Tablas: [rigidez](solucion-pcb-rigidez.csv) y [resumen por grosor](solucion-pcb-grosor.csv).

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
| Grosor en KiCad y en el zip, y letras «v1.2 1.0 mm» | Bien en las dos placas y en las cuatro caras |
| Fallos a propósito en la placa | 5 de 5 detectados, y 1 de 1 en el esquema |

**Cómo se comparan.** El programa no se fía del nombre que KiCad da a cada red. Mira la forma del cobre, ve qué patillas quedan unidas y lo compara con el circuito. Así también se vería un corto. Los cinco fallos son: borrar un trozo de VBAT, quitar una vía, añadir una pista de más, cambiar dos patillas de Q1 y quitar el plano de masa.

Tablas: [placas y piezas reales](../../../hardware/pcb/comprobacion-pcb.csv) y [esquema](../../../hardware/pcb/comprobacion-esquema.csv).

### Del CanSat, las mismas de la v4

| Comprobación | v1.2 |
|---|---|
| Choques | **0** en 531 sólidos (2.578 parejas) |
| Fuera de Ø66 × 115 mm | **0** |
| Redes de punta a punta | **60 de 60** |
| Rutas de los cables | 50 cables, 1.157 mm, sin puentes; ninguna curva por debajo de 1 diámetro |
| Alta tensión | 196 parejas a menos de 20 mm; mínimo, **3,0 mm de PLA**; 0 no cumplen |
| Montaje | **32 de 32** pasos entran, y J2 se enchufa al final del 25; el soldador llega a **93 de 93** |
| Conector del generador (J2) | **12 de 12** bien ([tabla](solucion-pcb-conector.csv)) |
| Resistencia: FS más bajo (pedimos 4) | **4,1** |
| Aire del propulsor frente al diseño de 14 piezas | **+21 %** y **+34 %** |
| Holguras | **19 de 19** bien |
| Ranura y placa en sus extremos | **18 de 18** casos bien |
| Archivo de Onshape contra el modelo | 8 de 8 piezas iguales; 0 choques entre 120 cuerpos. Dentro de Onshape sale lo mismo ([tabla](../../README.md#qué-se-ha-comprobado-en-onshape)) |
| Fallos a propósito | **28 de 28** detectados: 18 en el modelo y el montaje, 3 en el conector, 2 en la ranura y 5 en el archivo de Onshape |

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

Precios **leídos el 24-12-2026** en calculadoras públicas, dando solo medidas, capas, grosor y cantidad. Son para **los dos diseños**, con la cantidad mínima y estaño sin plomo. Totales con envío a Madrid, IVA del 21 % y aduana.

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

**¿Cambia con 1,0 mm? En JLCPCB, no.** Lo hemos vuelto a leer: 2,00 $ más 1,20 $ del estaño sin plomo, **3,20 $ por diseño**, tanto con 1,0 como con 1,6 mm. El envío por DHL sigue en 22,23 $. Los precios de los otros fabricantes son los de 1,6 mm. [PENDIENTE: leerlos con 1,0 mm si se pide a otro]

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

**Lo más razonable:** JLCPCB, 1,0 mm, con envío DHL, 38,07 €. Si se repite, otros 38,07 €.

<a id="7-coste-de-lo-que-vuela"></a>

## 7. Coste y masa

### Coste de lo que vuela: 395,84 €

Hay **una sola cifra**. Es la suma de las líneas que vuelan de [`hardware/lista-de-materiales.csv`](../../../hardware/lista-de-materiales.csv): el programa la lee de ahí y no lleva precios propios. El límite de las [bases](https://esero.es/wp-content/uploads/2026/09/bases-del-desafio-cansat-2026-2027.pdf) es de 500 €: sobran 104,16 €.

| Grupo | € |
|---|---:|
| Energía | 18,80 |
| Módulos de vuelo | 107,60 |
| Alta tensión y propulsor, con el conector J2 (3,45 €) | 88,79 |
| Semiconductores y protección | 8,77 |
| Resistencias y condensadores | 6,59 |
| Montaje y cables, con el pedido entero de PCB (7,25 €) | 73,92 |
| Estructura | 45,46 |
| Paracaídas | 45,91 |
| **Total** | **395,84** |

**¿Por qué sube de 380,98 a 395,84 €?** No es por el grosor. Se han corregido dos precios (el cable de 30 AWG y las tuercas de ojo) y se han añadido cuatro cosas que faltaban: el fijador de roscas (10,99 €), el conector del generador (3,45 €), la cinta Kapton (3,16 €) y dos terminales M3 (0,30 €). El detalle está en la [lista de materiales](../../../hardware/lista-de-materiales.md).

Las bases no aclaran si cuentan las placas que sobran del pedido mínimo ni los envíos. Contamos el pedido entero, sin envío. Con el envío rápido y la aduana serían 426,66 €. [PENDIENTE: preguntar a la organización]

### Masa

| | v1.0 | v1.1 | **v1.2** |
|---|---:|---:|---:|
| Todo en su mínimo | 296 g | 294 g | **288 g** |
| Nominal | 332 g | 329 g | **322 g** |
| Lo peor razonable | 342 g | 339 g | **333 g** |
| Todo en su máximo | 381 g | 376 g | **369 g** |

Las dos PCB pasan de 21,9 a **14,9 g** (de 13,2 a 16,7). Las ocho piezas impresas pesan 121,5 g. Desglose: [`solucion-pcb-masa.csv`](solucion-pcb-masa.csv).

**La condición de Ricardo (D18) son 348 g en el peor caso, y estamos en 369: sobran 21 g.** Antes sobraban 28. Esto es lo que se puede hacer todavía. **No hemos cambiado nada: lo tiene que decidir Ricardo.**

| Cambio | Quita | Qué se pierde |
|---|---:|---|
| **Pesar cada pieza al llegar** | Hasta 47 g **de duda**, no de masa | Nada. El máximo supone que todas las piezas salen a la vez lo más pesadas posible. Pesadas, el peor caso es lo que marque la balanza |
| PCB de 0,8 mm | 2,3 g más | Se dobla el doble que la de 1,0. **No compensa** |
| Celda 18500 en vez de 18650 | Unos 13 g | Un tercio de la batería, más o menos: de unas 13 h a unas 8-9 (**supuesto:** celda de 2.000 mAh; piden 4 h). Hay que rehacer la cuna y repetir las comprobaciones |
| Paredes de la caja a 1,2 mm por encima de z = 71 | Unos 2 g | Hay que repetir la comprobación de alta tensión |

- La celda 18500 y las paredes quitan juntas unos 15 g: el máximo bajaría a 354. **No llegan a 348 sin pesar.**
- El nominal (322 g) y lo peor razonable (333 g) **sí cumplen** los 348.
- **Nuestra propuesta:** pesar las piezas al recibirlas. Dejar la celda 18500 solo por si la balanza da malas noticias.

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

### La prueba de carril: antes de imprimir el núcleo

El archivo [`prueba-de-carril.stl`](../v4-pcb/prueba-de-carril.stl) es una **rebanada de 6 mm del núcleo de verdad**, con sus cuatro ranuras. Mide 60 × 39 × 6 mm y gasta unos 5 g de PLA.

- **Tarda de 26 a 32 minutos,** más lo que tarde en calentarse. Está calculado con el programa CuraEngine 5.14: capas de 0,2 mm, boquilla de 0,4 y 100 % de relleno. No hemos impreso nada.
- **Cómo se imprime:** tumbada, como viene, sin soportes y con los **mismos ajustes** que llevará el núcleo. Si no, no vale.

| Qué se prueba | Cómo | Está bien si |
|---|---|---|
| **Ancho de la ranura** (se puede hacer sin tener las placas) | Con el mango liso de dos brocas | Entra el de 1,2 mm y no entra el de 1,6 |
| **La placa de verdad,** cuando llegue | Se mete desnuda por arriba en las dos ranuras de un lado, y luego en las del otro | Baja con la mano, sin forzar ni lijar, y se mueve menos de 0,7 mm |
| **Distancia entre carriles** | Calibre, de fondo a fondo de las ranuras | 51,3 mm; nunca menos de 51,0 |
| **Cuna de la celda,** de paso | Se mete la celda 18650 | Entra sin forzar |

- **Ojo con la primera capa:** suele salir más ancha y cierra la ranura por abajo. Se repasa con un cúter y se prueba otra vez.
- **Si no entra la broca de 1,2,** no imprimas el núcleo. Hay que corregir la impresora (en Cura, «expansión horizontal» de −0,05 mm) o ensanchar la ranura: es el número `JUEGO` de `cambios.py`.
- **Lo que no prueba:** que una ranura de 68 mm salga recta. Al acabar el núcleo entero, mete la placa desnuda antes de soldar nada.

Lo demás que pide medir la v4 ([apartado 10](solucion.md#10-qué-hay-que-medir-antes-de-imprimir)) sigue haciendo falta.

## 10. Cómo hacer el pedido

Lo hace una persona del equipo, con permiso del mentor. Nosotros **no** hemos creado cuentas ni subido archivos.

1. El grosor ya está decidido: **1,0 mm**.
2. Medir los módulos. Si algo cambia, corregir `datos-reales.csv` y el diseño, y repetir `hacer_pcb.py`. Tiene que acabar en «BIEN».
3. Hacer la prueba de papel.
4. Subir [`cansat_A_v1.2.zip`](../../../hardware/pcb/fabricacion/cansat_A_v1.2.zip) y, como otro diseño, [`cansat_B_v1.2.zip`](../../../hardware/pcb/fabricacion/cansat_B_v1.2.zip). **Los que empiezan por `NO-PEDIR` no.**
5. Elegir: **2 capas, 50,8 × 60,96 mm, 5 unidades, 1,0 mm, cobre de 1 oz, estaño sin plomo (lead-free HASL), verde con letras blancas**. Lo demás, como viene. **Ojo con el grosor (*PCB Thickness*): la web trae marcado 1,6 mm. Hay que cambiarlo a 1.0mm en los dos diseños** y mirarlo otra vez en el carrito.
6. Mirar la vista previa: contorno, agujeros y letras por las dos caras. Tiene que poner «v1.2 1.0 mm». La zona sin cobre bajo la antena está bien así.
7. Comprobar en el carrito el precio de los dos diseños, el envío con aduana incluida (DDP) y la fecha de entrega.
8. Al llegar: medir el grosor con el calibre (**entre 0,9 y 1,1 mm**; si son de 1,6 no entran), pesarlas, probarlas en la prueba de carril y comprobar con el polímetro, **antes de soldar**, que no hay corto entre GND y batería, 5 V, 3,3 V y 12 V.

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

<a id="conector-j2"></a>

### J2: el generador se desenchufa sin soldar

**Decidido por Ricardo y el mentor el 24-12-2026.** No se puede cargar un programa con el generador conectado. Con W42 y W43 soldados había que desoldar cada vez. Ahora llevan en medio un conector de dos polos. **El circuito, la PCB y las piezas impresas no cambian:** los cables salen de los mismos agujeros.

**El elegido: Molex 2181130202.** Es un cable corto con las dos mitades ya puestas. Se corta por la mitad.

| Modelo | Corriente | Qué lo sujeta | ¿Ya engastado? | Precio y tienda (24-12-2026) | ¿Cabe? |
|---|---|---|---|---|---|
| **[Molex PicoBlade 2181130202](https://www.digikey.es/es/products/detail/molex/2181130202/14309339)** | 1,5 A con 28 AWG | Fricción: [1,8 N como mínimo tras 30 usos](https://extranet.mandieselturbo.com/electronics/datasheets/Molex/51021%20Series/PS-51021-009-001.pdf); ensayado a 50 g | **Sí**, hembra y macho | 3,45 €, DigiKey, 867 | **Sí** |
| [Molex Micro-Lock Plus](https://services.dac-group.com/stocking-packages/I/MOL/987651-4888.pdf) de 1,25 mm | Más de 2 A con 30 AWG | Pestillo | No: el macho de cable hay que engastarlo | – | No lo hemos mirado |
| [JST SM](https://static.rapidonline.com/pdf/04-4893_v1.pdf) | 3 A | Brazo con pestillo | Sí, pero DigiKey ya no lo vende | – | **No:** 22,9 × 9,8 × 8,7 mm |
| Adafruit 4720, parecido al elegido | No la hemos leído | Fricción | Sí | 1,05 €, DigiKey, **0 existencias** | Sí |

Por W42 pasan unos 0,13 A (calculado). Todos valen para eso. Manda el tamaño y que venga engastado: los alumnos no tienen crimpadora.

**Es de fricción, no de pestillo. ¿Basta a 20 g?** Sí, de sobra. El conector con sus cables pesa unos 0,4 g y a 20 g tira con 0,08 N. Hacen falta 1,8 N para soltarlo: más de 20 veces más (calculado). Aun así, lleva una vuelta de Kapton.

**Dónde va.** Por fuera de la placa B, encima de U7 y debajo de los LED. Al quitar la funda es lo primero que se ve. Todo esto está comprobado en el modelo:

| Qué | Resultado |
|---|---|
| Hueco más pequeño alrededor | 0,8 mm (con la funda) |
| Distancia en línea recta a la alta tensión (R31) | 35 mm. Hay además plástico en medio |
| Separar las dos mitades y sacar el macho | Camino libre |
| Cogerlo con pinzas de 2 mm, sin moverlo | Caben |
| Sacarlo hacia fuera con el cable que sobra | 8,9 mm. Pasa el borde de la tapa y ahí caben los dedos |
| Pasar el macho por encima de la placa B, girándolo | Pasa si mide 8,0 × 5,1 × 3,9 mm o menos |

**Lo que no sabemos.** No hemos podido leer el plano del macho. Los distribuidores dan 8,0 × 4,25 × 3,2 mm. En el modelo lo hemos dibujado más gordo, 8,0 × 5,5 × 4,2, para ir sobre seguro. Con ese tamaño cabe en su sitio, pero **no pasaría por encima de la placa B**. [PENDIENTE: medir el macho al recibirlo, y cuánto asoma la hembra cuando está enchufada]

El orden de montaje y las etiquetas para saber si está enchufado están en la guía: [paso 4.14](../../../docs/guia-de-montaje.md#paso-4-14) y [apartado 15](../../../docs/guia-de-montaje.md#esta-desenchufado).

## 12. Imágenes

Llevan el mismo número y encuadre que en la v4.

| Imagen | Qué enseña |
|---|---|
| [02](../imagenes-v4-pcb/02-interior-transparente.png) y [03](../imagenes-v4-pcb/03-interior-alta-tension.png) | Interior por los dos lados |
| [05](../imagenes-v4-pcb/05-corte-por-las-varillas.png) | Corte por las dos varillas |
| [07](../imagenes-v4-pcb/07-placa-A-componentes.png) y [08](../imagenes-v4-pcb/08-placa-A-soldaduras.png) | PCB A por sus dos caras |
| [09](../imagenes-v4-pcb/09-placa-B-componentes.png) y [10](../imagenes-v4-pcb/10-placa-B-soldaduras.png) | PCB B por sus dos caras |
| [11](../imagenes-v4-pcb/11-despiece.png) | Despiece |

El exterior es como el de la [v4](../imagenes-v4/01-exterior.png); solo cambian los huecos de los dos interruptores, que ahora son más estrechos. La ranura de 1,4 mm no se distingue a simple vista.

## 13. Repetirlo

```
python hardware/pcb/programas/hacer_pcb.py              las placas, con sus comprobaciones (unos 3 minutos)
python hardware/pcb/programas/comparar_modulos.py       solo la comparación con las piezas reales, y con la v1.0
python mecanica/render/v4-pcb/hacer_v4_pcb.py           la mecánica y las imágenes
python mecanica/render/v4-pcb/carril.py                 solo la ranura en sus extremos y el STL de la prueba
python mecanica/render/v4-pcb/grosores.py               solo la rigidez
python mecanica/render/v4/fs_v4.py                      pone al día el archivo de Onshape y lo comprueba
python mecanica/render/v4/fs_v4.py esperado             los valores que tienen que salir en Onshape (unos 3 minutos)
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

- **Onshape:** insertar la operación en una Part Studio de «cansat» ([pasos](../../README.md#cómo-verla)). El código ya está compilado y comprobado.
- **Masa:** ahora son 322,0 g (nominal) y 369,4 (máximo). Los 328,6 y 376,5 son de la v1.1.
- **Guía de montaje:** los cuatro puntos de silicona de las placas, apoyadas hacia fuera, y recortar las patillas a 1 mm.
- **Tabla de cables:** W09 a W17 miden de 31,7 a 32,3 mm. Los demás largos, en [`solucion-pcb-cables.csv`](solucion-pcb-cables.csv).
- **Lista de tareas:** la prueba de carril, antes de imprimir el núcleo.
