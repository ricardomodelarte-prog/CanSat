# Versión con PCB: la v4 con dos placas a medida

> **⛔ NO PEDIR la v1.0 (aviso del 24-12-2026).** Las huellas de U2, U3 y U5 no coinciden con los módulos reales: VIN y VOUT de los elevadores salen cruzados y el adaptador de la radio tiene dos filas de patillas, no una. Se están revisando todas las huellas y se prepara la v1.1. Hasta entonces, lo que dice este informe sobre choques, masa y sitio libre **no vale** para esos módulos.

**Estado: propuesta para comparar.** El equipo elegirá más adelante entre esta versión y la [v4 perforada](solucion.md). La decisión D8 de la especificación (solo placa perforada) **no se ha cambiado**. No hay nada pedido, impreso, montado ni ensayado.

Etiquetas: **calculado** (sale de un programa o de una cuenta), **leído** (precio o plazo visto en una web el 24-12-2026), **supuesto** (lo hemos puesto nosotros) y **[PENDIENTE: …]**. No hay ningún dato medido.

![Las dos placas dentro del CanSat](../imagenes-v4-pcb/02-interior-transparente.png)

## 1. El resultado en pocas líneas

- **Grosor elegido: 1,6 mm.** Así **no cambia ninguna de las 8 piezas impresas**, y las placas perforadas también caben en el mismo núcleo.
- **Los 185 puentes a mano pasan a ser 0.** Las uniones son pistas de cobre. Es la ventaja principal.
- **Mismo circuito:** 0 diferencias en 252 patillas y cables. Mismos pines del ESP32 y mismo programa.
- **0 choques, 0 errores del DRC y 0 redes sin unir.** Pasan todas las comprobaciones de la v4.
- **Masa: 332 g** (la v4, 327 g). Si todo saliera en su máximo serían **381 g, y eso pasa de 350 g**: hay que pesar cada pieza.
- **Coste de lo que vuela: 358,85 €**, 30,86 € menos que la v4 perforada. Casi todo el ahorro es el carrete de hilo Kynar.
- **Pedido: 38,07 € con envío rápido** desde China, unos 4-6 días laborables. Con envío económico, 14,58 € y unas tres semanas.
- **Fecha límite: jueves 14 de enero de 2027**, contando una segunda tanda por si la primera sale mal.
- **Antes de pedir hay que medir cinco módulos.** Si una huella está mal, la placa no sirve.

## 2. Qué cambia y qué no

| | Versión con PCB |
|---|---|
| Circuito, componentes, pines del ESP32 y programa | **Iguales** que en la v4 (con U3V16F12, IRFU9024N, J1 permutado, W50 y W51) |
| Piezas impresas | **Iguales las 8** (diferencia: 0,0 mm³). [Lista](solucion-pcb-piezas-impresas.csv) |
| Exterior, varillas, propulsor y caja de alta tensión | Iguales. Por eso no se repiten sus imágenes |
| Placas | Dos PCB de 2 caras, 50,8 × 60,96 × 1,6 mm, en vez de dos perforadas de 1,5 mm |
| Sitio de los componentes | Cambia: ya no hay que dejar paso a los puentes. [Posiciones](../v4-pcb/posiciones-pcb.csv) |
| Cables W09-W17, entre las dos placas | Van rectos, en orden y separados 2,4 mm. Miden de 30,5 a 31,0 mm; en la v4, de 30,7 a 37,4 |
| M01 y M02, en el BME280 | Se hacen con el cable de silicona de 30 AWG que ya se compra |

**¿Por qué no un conector para W09-W17?** Ocupa altura, pesa y puede soltarse con las vibraciones. Al ir los nueve en fila y con el mismo largo se pueden cortar todos a la vez. Es lo más sencillo.

**¿Se gana sitio?** Un poco. Entre las soldaduras y la caja de alta tensión quedan 0,62 mm; en la v4, 0,25.

## 3. Las dos placas

![PCB A, componentes](../imagenes-v4-pcb/07-placa-A-componentes.png)

Los planos para imprimir están en [`cansat_A.pdf`](../../../hardware/pcb/cansat_A.pdf) y [`cansat_B.pdf`](../../../hardware/pcb/cansat_B.pdf): cada cara y el plano de montaje. El esquema, en [`cansat_pcb.pdf`](../../../hardware/pcb/cansat_pcb.pdf).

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

- **Plano de masa.** El cobre que sobra en las dos caras es GND. La corriente vuelve por un camino corto y ancho, y hay menos ruido en las medidas.
- **Antena del ESP32.** No hay cobre debajo, en ninguna cara, hasta el borde de la placa. Lo pide la [guía de Espressif](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32/pcb-layout-design.html), que además recomienda sacar la antena fuera de la placa. Aquí no cabe. En vuelo se usa la radio LoRa, no el wifi.
- **Antena de la Ra-02.** Es un hilo. Quitamos el cobre alrededor de su soldadura (6,4 × 6,9 mm). El tamaño es criterio nuestro. [PENDIENTE: leer la hoja de datos de la Ra-02; no se pudo descargar]
- **Condensadores.** Los de 100 nF de cada módulo están a 2,5-6 mm de su patilla. El más alejado es C7 (47 µF, para la radio), a 14,2 mm: tiene C8 más cerca.
- **Alta tensión.** El generador, el hilo y sus resistencias **no** tocan la placa. Solo entran las dos señales que ya entraban:
  - **ANILLO** (medida de corriente): D7 no la deja pasar de unos 25 V. Es la que recibiría una chispa, de 8 mA como mucho. Separación: **0,60 mm**, que en IPC-2221 vale hasta 100 V.
  - **VDIV** (medida de tensión): por 2 GΩ solo pasan 4 µA, y D8 y D9 la sujetan entre −0,4 y 3,7 V. Separación: **0,25 mm**, que vale hasta 30 V.
- **Serigrafía.** Cada pieza lleva su nombre en al menos una cara. También están el +, la banda de los diodos, la patilla 1, el número de cada cable y «v1.0». Junto a D9 no cabe texto: la placa pone «D9: entre R19 y R15».

Esto no autoriza a encender nada: **la alta tensión solo se prueba con el mentor delante, y en vuelo solo con permiso escrito de la organización.**

## 4. ¿Por qué 1,6 mm?

| Grosor | Masa de las dos | Tensión a 20 g | FS | Se dobla | Frecuencia propia | Piezas impresas que cambian |
|---|---:|---:|---:|---:|---:|---:|
| 0,8 mm | 12,5 g | 6,4 MPa | 47 | 0,167 mm | 194 Hz | 1 (núcleo) |
| 1,0 mm | 14,9 g | 4,1 MPa | 73 | 0,085 mm | 272 Hz | 1 (núcleo) |
| **1,6 mm** | **21,9 g** | **1,6 MPa** | **188** | **0,021 mm** | **550 Hz** | **0** |

Todo **calculado**, como una viga apoyada en los dos carriles. **Supuesto:** el material aguanta 300 MPa y tiene un módulo de 22 GPa. Al doblar el grosor, la tensión baja 4 veces y lo que se dobla baja 8.

- **Resistir, resisten las tres.** La rigidez no decide.
- **El precio casi tampoco.** En JLCPCB las tres cuestan lo mismo. En Aisler, 0,8 mm sube de 24,07 a 129,48 € por diseño. En PCBWay, 0,8 cuesta como 1,6. [PENDIENTE: 1,0 mm en PCBWay]
- **Decide el plan B.** Con 1,6 mm vale el núcleo de la v4. Si la PCB llega tarde o mal, se meten las placas perforadas **sin volver a imprimir**.
- **Lo que se paga: 9,4 g** más que con 0,8 mm. Si al pesar el CanSat sobra masa, este es el primer cambio que hay que mirar.

El fabricante admite ±10 %: una placa de 1,6 puede medir 1,76 mm. El carril mide 1,8 mm, así que entra con solo 0,02 mm por lado. Hay que medirla con el calibre al llegar y, si roza, lijar el carril.

La v4 calculaba 9 g para dos placas de 0,8 mm. Salen 12,5 porque ahora se cuentan el cobre y el barniz.

## 5. Comprobaciones

### De las placas

| Comprobación | Resultado |
|---|---|
| Conexiones de cada PCB contra el circuito v4 | 97 en A y 155 en B: **0 diferencias** |
| Esquema contra el circuito v4 | 250 patillas, 0 diferencias; ERC sin avisos |
| DRC de KiCad con las reglas del fabricante | 0 errores y 0 avisos en las dos |
| Redes sin unir | 0 y 0 |
| Fallos a propósito | 5 de 5 detectados, y 1 de 1 en el esquema |

**Cómo se comparan.** El programa no se fía del nombre que KiCad da a cada red. Mira la forma del cobre, ve qué patillas quedan unidas y lo compara con el circuito. Así también se vería un corto. Los cinco fallos son: borrar un trozo de VBAT, quitar una vía, añadir una pista de más, cambiar dos patillas de Q1 y quitar el plano de masa.

Tablas: [placas](../../../hardware/pcb/comprobacion-pcb.csv) y [esquema](../../../hardware/pcb/comprobacion-esquema.csv).

### Del CanSat, las mismas de la v4

| Comprobación | v4 perforada | Con PCB |
|---|---|---|
| Choques | 0 | **0** en 522 sólidos (2.389 parejas) |
| Fuera de Ø66 × 115 mm | 0 | **0** |
| Redes de punta a punta | 60 de 60 | **60 de 60** |
| Rutas de los cables | 50 cables, 1.030 mm, y 2,6 m de puentes | **50 cables, 1.053 mm**, sin puentes; ninguna curva por debajo de 1 diámetro |
| Alta tensión | Mínimo, 3,0 mm de PLA | **Mínimo, 3,0 mm de PLA** |
| Montaje | 32 de 32 pasos; soldador, 93 de 93 | **32 de 32; 93 de 93** |
| Resistencia: FS más bajo (pedimos 4) | 4,1 | **4,1** |
| Aire del propulsor frente al diseño actual | +21 % y +34 % | **+21 % y +34 %** |
| Holguras | Todas bien | **Todas bien**; la menor de la placa en su carril, 0,10 mm |
| Fallos a propósito | 13 de 13 | **14 de 14** |

La v4 perforada se ha vuelto a comprobar con sus programas: sale **lo mismo que está publicado**, 389,71 € incluidos. No se ha tocado ninguno de sus archivos.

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
- **El problema real son los módulos.** La lista prevé pedir varios el 8 de enero, y hay que tenerlos en la mano antes del 14. **U2, U3, U4, U5 y U7 deben pedirse los primeros.** Si no llegan, mejor las placas perforadas o soldar más tarde que pedir a ciegas.

**Lo más razonable:** JLCPCB, 1,6 mm, con envío DHL, 38,07 €. Si se repite, otros 38,07 €.

## 7. Coste de lo que vuela

Las [bases](https://esero.es/wp-content/uploads/2026/09/bases-del-desafio-cansat-2026-2027.pdf) limitan a 500 € «el coste total de los componentes que formen parte del CanSat durante el vuelo». **No dicen** qué hacer con las placas que sobran de un pedido mínimo. Por eso damos las dos cifras:

| | € |
|---|---:|
| v4 perforada | 389,71 |
| Se quita la placa perforada | −8,03 |
| Se quita el hilo Kynar (carrete de 30 m) | −30,08 |
| Se añade el pedido entero, 5 + 5 placas, con IVA y sin envío | +7,25 |
| **Total, contando el pedido entero** | **358,85** |
| Total, contando solo las dos placas que vuelan (1,45 €) | 353,05 |
| Total, contando también envío rápido y aduana (38,07 €) | 389,67 |

Usamos **358,85 €**: es el criterio del resto de la lista (paquetes enteros, sin envíos) y no nos favorece. En los tres casos sobra margen hasta 500 €. Ojo: que los envíos no cuentan lo dice nuestra especificación (R14); las bases no lo aclaran. [PENDIENTE: preguntar a la organización] Desglose: [`solucion-pcb-coste.csv`](solucion-pcb-coste.csv).

**Masa.** Las dos PCB pesan 21,9 g; las perforadas con sus puentes, 17,9 g. Desglose: [`solucion-pcb-masa.csv`](solucion-pcb-masa.csv).

## 8. Perforada o PCB

| | Placas perforadas (v4) | PCB a medida |
|---|---|---|
| Masa mínima / nominal / máxima | 293 / 327 / 377 g | 296 / 332 / 381 g |
| Lo peor razonable | 338 g | 342 g |
| Coste de lo que vuela | 389,71 € | 358,85 € |
| Dinero que hay que gastar en las placas | Unos 38 €, con el Kynar | 38,07 € por tanda, con envío rápido |
| Plazo | El de comprar las piezas | 4-6 días laborables desde el pedido; límite, 14 de enero |
| Puentes a mano | **185** (370 puntas que pelar y soldar) | **0** |
| Agujeros que soldar en las placas | 252 | 252 |
| Horas de montaje | [PENDIENTE: cronometrar] | [PENDIENTE: cronometrar]. Hay 370 puntas menos que soldar |
| Riesgo principal | Un puente mal puesto entre 185, difícil de encontrar | Una huella mal medida, o que la placa llegue tarde |
| **Si hay un fallo de diseño** | Se desuelda un puente y se pone otro. Minutos | Si es una pista: se corta y se pone un cable. Si es una huella: **otra tanda**, 38 € y una semana |
| Repetir la placa si se quema | Otra vez los puentes | Quedan cuatro de cada |
| Qué se aprende | A cablear y a revisar con el polímetro | A diseñar una placa y a comprobarla |
| Decisión D8 | La cumple | Habría que cambiarla |

**Para saber las horas:** cronometrar 10 puentes en un trozo de placa y multiplicar por 18,5. No damos un número porque nadie lo ha medido.

**Nuestra recomendación:** la PCB, **si los cinco módulos están medidos antes del 14 de enero**. Quita 185 ocasiones de equivocarse. Si no llegan a tiempo, las perforadas: caben en el mismo núcleo.

## 9. Qué hay que medir antes de pedir

1. **U4 (ESP32):** separación entre sus dos filas de pines (dibujada: 22,86 mm) y orden de los pines.
2. **U5 (Ra-02 con adaptador):** tamaño, orden de los 8 pines y sitio de la antena.
3. **U7 (ADS1115):** tamaño y orden de los 10 pines. Se venden dos modelos: el nuestro es el de 28 × 17 mm.
4. **U2 y U3 (Pololu):** orden de VIN, GND y VOUT mirando la placa.
5. **Q1, Q2, F1 y F2:** que sus patillas entren en los agujeros (1,2, 1,1 y 0,8 mm).

**La prueba de papel.** Imprime cada placa **a escala 1:1** desde KiCad y mide el borde: 50,8 mm. Pégala en un cartón y pincha los módulos. Cuesta cinco minutos y evita la mayoría de los errores.

**La prueba del carril.** Imprime un trozo de núcleo y prueba una placa de 1,6 mm.

Lo demás que pide medir la v4 ([apartado 10](solucion.md#10-qué-hay-que-medir-antes-de-imprimir)) sigue haciendo falta.

## 10. Cómo hacer el pedido

Lo hace una persona del equipo, con permiso del mentor. Nosotros **no** hemos creado cuentas ni subido archivos.

1. Medir los módulos. Si algo cambia, corregirlo y repetir `hacer_pcb.py`. Tiene que acabar en «BIEN».
2. Hacer la prueba de papel.
3. Subir [`NO-PEDIR_cansat_A_v1.0.zip`](../../../hardware/pcb/fabricacion/NO-PEDIR_cansat_A_v1.0.zip) y, como otro diseño, [`NO-PEDIR_cansat_B_v1.0.zip`](../../../hardware/pcb/fabricacion/NO-PEDIR_cansat_B_v1.0.zip).
4. Elegir: **2 capas, 50,8 × 60,96 mm, 5 unidades, 1,6 mm, cobre de 1 oz, estaño sin plomo (lead-free HASL), verde con letras blancas**. Lo demás, como viene.
5. Mirar la vista previa: contorno, agujeros y letras por las dos caras. La zona sin cobre bajo la antena está bien así.
6. Comprobar en el carrito el precio de los dos diseños, el envío con aduana incluida (DDP) y la fecha de entrega.
7. Al llegar: medir el grosor, pesarlas y comprobar con el polímetro, **antes de soldar**, que no hay corto entre GND y batería, 5 V, 3,3 V y 12 V.

## 11. Margen de mejora

- **Tuercas de ojo.** Si se aflojan, el cuerpo queda suelto. Propuesta: una gota de **fijador de roscas desmontable (azul)** en cada una y una **marca de rotulador** que cruce de la tuerca a la varilla. Si las dos mitades de la marca no coinciden, se ha movido.
  - **No estorba a la masa.** Los terminales de W50 y W51 están en las tuercas de en medio, sobre el separador. Ahí **no** se pone fijador: metal contra metal.
  - Con el fijador seco, medir con el polímetro entre cada tuerca de ojo y GND: menos de 1 Ω. Las tuercas de ojo también deben quedar a GND.
  - Algunos fijadores agrietan plásticos. Ponerlo dentro de la tuerca, sin que chorree. [PENDIENTE: probarlo en un trozo de PLA]
  - Hay que volver a ponerlo cada vez que se saque la microSD, porque para eso se aflojan estas tuercas.
- **Componentes SMD: solo una sugerencia.** Pasar resistencias y condensadores pequeños a tamaño 0805 dejaría sitio y quitaría algún gramo. A cambio, cuesta más soldarlos y repararlos. Ahora no compensa.
- **Placas más finas.** Con 1,0 mm se quitan 7 g, pero hay que reimprimir el núcleo y se pierde el plan B.

## 12. Imágenes

Llevan el mismo número y encuadre que en la v4, para compararlas.

| Imagen | Qué enseña |
|---|---|
| [02](../imagenes-v4-pcb/02-interior-transparente.png) y [03](../imagenes-v4-pcb/03-interior-alta-tension.png) | Interior por los dos lados |
| [05](../imagenes-v4-pcb/05-corte-por-las-varillas.png) | Corte por las dos varillas |
| [07](../imagenes-v4-pcb/07-placa-A-componentes.png) y [08](../imagenes-v4-pcb/08-placa-A-soldaduras.png) | PCB A por sus dos caras |
| [09](../imagenes-v4-pcb/09-placa-B-componentes.png) y [10](../imagenes-v4-pcb/10-placa-B-soldaduras.png) | PCB B por sus dos caras |
| [11](../imagenes-v4-pcb/11-despiece.png) | Despiece |

El exterior es igual que en la [v4](../imagenes-v4/01-exterior.png).

## 13. Repetirlo

```
python hardware/pcb/programas/hacer_pcb.py              las placas, con sus comprobaciones (unos 3 minutos)
python mecanica/render/v4-pcb/hacer_v4_pcb.py           la mecánica y las imágenes
python mecanica/render/v4-pcb/hacer_v4_pcb.py --v4      la v4 perforada, para ver que sigue igual
```

Se usa el mismo Python que en la v4, más KiCad 10. Con `hacer_pcb.py sin-pistas` se rehacen los archivos con las pistas ya trazadas.

| Carpeta | Qué hay |
|---|---|
| [`hardware/pcb/`](../../../hardware/pcb/) | Proyecto de KiCad, reglas, huellas, esquema y PDF |
| `hardware/pcb/fabricacion/` | Un zip por placa, con gerbers y taladros |
| `hardware/pcb/programas/` | Los programas que colocan, trazan, dibujan y comprueban las placas |
| [`mecanica/render/v4-pcb/`](../v4-pcb/) | Los cambios sobre los programas de la v4, que se usan sin copiarlos ni tocarlos |
| `solucion-pcb-*.csv`, en esta carpeta | Todas las tablas |

Las posiciones salen de un solo archivo, que leen el modelo mecánico y KiCad. Así no pueden decir cosas distintas.

## 14. Si se elige esta versión

Habría que cambiar la D8, la lista de materiales y la de compra, la guía de montaje, la tabla de cables y la lista de tareas (pedir módulos y placas en enero). También la masa y el coste. **No lo hemos tocado.**
