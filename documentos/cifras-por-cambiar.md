# Cifras que hay que cambiar en los demás documentos

Hecho el 24 de diciembre de 2026, con las placas v1.2 y la lista de materiales de ese día. Todas las cifras son **calculadas**: no hay nada comprado, pesado ni ensayado.

**Estado (24 de diciembre): aplicada.** ✅ quiere decir hecho en el repositorio y en la copia de Drive. Quedan sin hacer:

- La hoja de Drive «CanSat: seguimiento de patrocinios». No se puede editar con el conector: hay que cambiarla a mano.
- El coste. Después de hacer esta lista se añadió el conector del generador (J2). La [lista de materiales](../hardware/lista-de-materiales.md) dice ahora 395,84 € en lo que vuela (quedan 104,16 €) y 945,68 € en total. La especificación, el [informe de la PCB](../mecanica/render/informe/solucion-pcb.md), el `README.md` y los documentos de esta lista siguen en 392,39 €.
- El conector J2 «para desenchufarlo sin soldar» contradice a la especificación, la guía de montaje y la CDR, donde el cable W42 va soldado. [PENDIENTE: decide el mentor]
- El vídeo 2 de Instagram (semana del 11 al 17 de enero) dice 312 g y ahora son 322 g: está en `tools/instagram/piezas/reel-2-lata.js` y en el Doc de Drive con los textos de los vídeos. No se ha tocado.
- Fuera de esta lista: el manual dice Yagi de 346, 328 y 311 mm y la guía de montaje, 333, 327 y 293 mm. [PENDIENTE: el equipo elige una]

**Cómo se usa.** Busca el texto viejo y pon el nuevo. La línea es la del archivo del repositorio; en Drive, usa «Buscar». Un programa ha comprobado que cada texto viejo está en su archivo. En Drive solo se ha mirado con el buscador, sin abrir los documentos: alguien puede haberlos cambiado.

## Las cifras de hoy

| Dato | Valor | De dónde sale |
|---|---|---|
| Masa nominal | **321,7 g** (unos 322) | [`masa.csv`](../hardware/masa.csv) |
| Masa, de mínimo a máximo | 287,9 a **368,9 g: el máximo pasa de 350 g** | Lo mismo |
| Lo peor razonable | 332,3 g | Lo mismo |
| Coste de lo que vuela | **392,39 €**. Quedan 107,61 € | [Lista de materiales](../hardware/lista-de-materiales.md) |
| Hay que comprar, sin la balanza de 0,001 g | 541,36 € | Lo mismo |
| Todo el proyecto | 938,78 €. Sin la balanza, 548,78 € | Lo mismo |
| Separación entre hilo y anillo | De 8 a 12 mm, con 20 mm libres encima | [Especificación](../docs/especificacion.md), D20 |
| Piezas impresas | 8 (antes, 14) | [Informe de la PCB](../mecanica/render/informe/solucion-pcb.md) |
| Placas | Dos PCB de 50,8 × 60,96 × 1,0 mm (v1.2) | Especificación, D8 |
| Elevador de 12 V | Pololu U3V16F12 (antes, MT3608) | Lista de materiales |
| Transistores | IRFU9024N (antes, IRF9540N) | Lista de materiales |

Cuando se pesen las piezas, estas cifras volverán a cambiar. **Propuesta:** cambiarlo todo una sola vez, después de pesar.

## Borrador de la CDR

Archivo: [`documentos/borrador-cdr.md`](borrador-cdr.md). En Drive: «CanSat: borrador de la CDR». Después hay que volver a sacar `borrador-cdr.pdf`. Las figuras 1 y 2 (`corte-lateral.png`, `planta.png` y `propulsor-detalle.png`) ya son las nuevas en el repositorio; en Drive hay que sustituirlas a mano.

| Línea | Valor viejo | Valor nuevo | Hecho |
|---:|---|---|:-:|
| 140 | 113 mm de alto con las tapas | 115 mm de alto con las tapas | ✅ |
| 140 | van 73 mm de electrónica | van 68 mm de electrónica (de 43 a 111 mm) | ✅ |
| 140 | en su caja aislante y dos placas perforadas | en su caja aislante y dos placas a medida (PCB) de 50,8 × 61 mm | ✅ |
| 148 | En Onshape hay 14 piezas impresas | El diseño tiene 8 piezas impresas | ✅ |
| 156 | Batería, protección y contactos \| 50,0 g | Batería, protección, contactos y fusible \| 48,8 g | ✅ |
| 157 | Electrónica, placas y cables \| 85,3 g | Electrónica, dos PCB, soldaduras y cables \| 60,7 g | ✅ |
| 158 | Alta tensión, con la caja del generador \| 65,5 g | Alta tensión, sin la caja (va con el PLA) \| 47,4 g | ✅ |
| 159 | Propulsor \| 7,5 g | Propulsor \| 5,0 g | ✅ |
| 160 | Estructura de PLA y tornillería \| 90,0 g | Dos filas: 8 piezas de PLA, 121,5 g; varillas, tuercas y pegamentos, 23,3 g | ✅ |
| 162 | **313,3 g** (probable: 302-327 g) | **321,7 g** (probable: 314-332 g) | ✅ |
| 164 | El modelo 3D da 103,4 g de piezas de PLA macizo y en la tabla hay 89 g para esas piezas. Con el dato del modelo, el CanSat pesaría unos **328 g** (calc.) y quedarían 22 g hasta el máximo. | Quitar la primera frase. Después: «Quedarían 28 g hasta el máximo.» | ✅ |
| 164 | serían 377 g y | serían 369 g y | ✅ |
| 164 | caja del generador (unos 7 g), una varilla de acero (6 g), soportes (4-6 g) y celda 18500 en lugar de 18650 (unos 13 g) | celda 18500 en lugar de 18650 (unos 13 g) y paredes altas de la caja más finas (unos 2 g). La varilla ya no se puede quitar: sujeta el paracaídas | ✅ |
| 177 | MT3608 (12 V) | U3V16F12 (12 V) | ✅ |
| 179 | Los circuitos van en dos placas perforadas. | Los circuitos van en dos placas a medida (PCB) de 1,0 mm. | ✅ |
| 193 | 12 mm, regulable de 8 a 14 mm | 12 mm, regulable de 8 a 12 mm | ✅ |
| 232 | Con ese paracaídas y 328 g bajaría a 8,6 m/s | Con ese paracaídas y 322 g bajaría a 8,5 m/s | ✅ |
| 264 | Cuerpo de 113 × 66 mm | Cuerpo de 115 × 66 mm | ✅ |
| 264 | **Problema abierto:** las placas de 57 mm no caben y varios componentes se salen (apartado 9.2) | Resuelto en el modelo 3D: 0 choques. Falta comprobarlo con las piezas reales | ✅ |
| 265 | 313-328 g previstos | 322 g previstos; 369 g si todo sale en su máximo | ✅ |
| 270 | Ninguna: falta también el cálculo | Calculado: factor de seguridad de 5,4. Falta el ensayo | ✅ |
| 272 | Placas atornilladas, cables sujetos y tornillos con barniz | Placas en carriles con silicona, cables sujetos y tuercas de ojo con fijador | ✅ |
| 272 | 0,328 kg · 20 · 9,81 \= 64 N | 0,322 kg · 20 · 9,81 = 63 N | ✅ |
| 313 | Empezamos en 14 mm y acercamos | Empezamos en 12 mm y acercamos | ✅ |
| 313 | Si salen más de 14 mm, habrá que alargar el conducto. | Si salen más de 12 mm, habrá que imprimir otra base, con el anillo a 6 mm. | ✅ |
| 315 | Separación (mm) \| 14 \| 13 \| 12 | Separación (mm) \| 12 \| (quitar las columnas 14 y 13) | ✅ |
| 433 | **Las placas de 57 mm no caben** (P8) | Quitar la fila: resuelto con las PCB de 50,8 mm | ✅ |
| 434 | **El interior va muy lleno** (P8) | Reescribir la fila: 0 choques en el modelo con las medidas de los fabricantes; falta medir las piezas (P13) | ✅ |
| 435 | 328 g previstos y 377 g en el peor caso | 322 g previstos y 369 g en el peor caso | ✅ |
| 444 | Radio: 10,69 | Radio y latiguillo: 10,13 y 4,94 | ✅ |
| 444 | Lector microSD: 3,00 | Lector microSD: 3,90 | ✅ |
| 444 | GPS: 13,18 (est.) | GPS: 31,99 | ✅ |
| 444 | Elevadores: 6,85 y 2,00 | Elevadores: 14,25 y 14,25 | ✅ |
| 444 | 63,86 € | 107,60 € | ✅ |
| 445 | Varilla de nailon y funda: 6,00 (est.) | Varilla de nailon y funda: 13,00 (est.) · Kapton: 3,16 | ✅ |
| 445 | 75,18 € | 85,34 € | ✅ |
| 446 | Transistores, diodos, LED, fusibles y ferritas: 5,41 | Transistores, diodos, LED, fusibles y ferritas: 8,77 | ✅ |
| 446 | 12,00 € | 15,36 € | ✅ |
| 447 | Placa perforada: 8,03 · Cable: 15,45 · Contactos: 10,89 · Pines y tapón: 2,64 | Dos PCB: 7,25 · Cables: 15,45 y 5,10 · Contactos: 0,39 y 12,10 · Pines, tapón y enchufe: 5,64 | ✅ |
| 447 | 65,00 € | 73,92 € | ✅ |
| 448 | Varilla de acero: 3,00 (est.) · Pegamento, barniz y bridas: 10,87 | Varilla de acero: 1,06 · Tuercas de ojo y terminales: 3,16 · Pegamento, barniz y bridas: 10,87 · Silicona: 5,39 · Fijador: 10,99 | ✅ |
| 448 | 27,86 € | 45,46 € | ✅ |
| 450 | 22,18 € (7 %) son precios estimados (est.). Quedan 191,39 € hasta el límite | 16,00 € (4 %) son precios estimados (est.). Quedan 107,61 € hasta el límite | ✅ |
| 450 | **308,61 €** | **392,39 €** | ✅ |
| 451 | 37,80 € | 48,49 € | ✅ |
| 452 | Cargador, repuestos, báscula y consumibles: 87,22 \| 477,22 € | Cargador, repuestos, báscula y consumibles: 107,90 \| 497,90 € | ✅ |
| 453 | Sin la balanza serían 433,63 € | Sin la balanza serían 548,78 € | ✅ |
| 453 | **823,63 €** | **938,78 €** | ✅ |
| 455 | No hay tienda confirmada para el GPS BN-220. | El GPS BN-220 está en UpgradeRC (31,99 €). | ✅ |

**Al aplicarla:** se cambió también 308,61 € donde aparecía en otras líneas, y en Drive se sustituyeron las figuras. La cifra vieja del corte lateral (113 y 73 mm) se corrigió en `tools/dibujos.py`.

## Guía MVP

Archivo: [`documentos/guia-mvp.md`](guia-mvp.md). En Drive: «CanSat: guía del producto mínimo viable». Después, volver a sacar `guia-mvp.pdf`. Los totales nuevos son la suma de la lista de materiales de hoy, con el mismo reparto de la guía.

| Línea | Valor viejo | Valor nuevo | Hecho |
|---:|---|---|:-:|
| 38 | Cuerpo de 66 × 113 mm (diseño) | Cuerpo de 66 × 115 mm (diseño) | ✅ |
| 44 | Todo atornillado o embridado | Placas en carriles con silicona; lo demás, atornillado o embridado | ✅ |
| 89 | contactos 10,89 | contactos 12,49 | ✅ |
| 89 | elevador de 5 V (U2) 6,85 | elevador de 5 V (U2) 14,25 | ✅ |
| 89 | lector (U8) 3,00 | lector (U8) 3,90 | ✅ |
| 89 | placa perforada 8,03 | dos PCB 7,25 · radio suelta y latiguillo 15,07 · cable de 30 AWG 5,10 | ✅ |
| 89 | LED y transistores 6,95 | LED y transistores 10,31 | ✅ |
| 89 | **76,03 €** | **108,68 €** | ✅ |
| 90 | varilla de acero 3,00 · pegamento, barniz y bridas 10,87 | varilla de acero 1,06 · tuercas de ojo y terminales 3,16 · pegamento, barniz y bridas 10,87 · silicona 5,39 · fijador 10,99 | ✅ |
| 90 | **98,76 €** | **116,36 €** | ✅ |
| 92 | queda en **183,08 €** | queda en **233,33 €** | ✅ |
| 92 | **292,82 €** | **343,07 €** | ✅ |
| 96 | Hoy no hay tienda con existencias \| 13,18 € (est.) | Lo vende UpgradeRC \| 31,99 € | ✅ |
| 98 | 100,62 € | 146,71 € (con 20,68 € de repuestos y el MT3608 del taller) | ✅ |
| 100 | suman los 816,21 € de la lista | suman los 931,36 € de la lista | ✅ |
| 100 | **523,39 €** | **588,29 €** | ✅ |
| 102 | U2 viene de Pololu y U8 de Adafruit, las dos en EE. UU. Para U8 hay alternativa en la UE (Electrokit, unos 5,3 €). Para U2: **[PENDIENTE: buscar vendedor en la UE]**. F1 es la única pieza mínima de DigiKey. | U2 se compra en Opencircuit (Países Bajos). U8, F1, la radio suelta y el latiguillo, en DigiKey, en un solo pedido. | ✅ |
| 144 | **No cortar todavía la placa perforada:** las de 57 mm chocan con el cuerpo a 15 mm del eje y con la caja del generador a 13,3 mm (`mecanica/README.md`) | **No pedir las PCB hasta medir las piezas** (`docs/primera-compra.md`) | ✅ |
| 162 | faltarán unos **45-60 g** para llegar a 310 g | faltarán unos **46 g** para llegar a 310 g | ✅ |

## Manual completo

Archivo: [`documentos/manual-completo.md`](manual-completo.md). En Drive: «CanSat: manual completo». Las fuentes son `docs/manual/01.html` a `16.html` y se junta con `docs/manual/construir.py`. **Ya iba por detrás:** su coste es el del 18 de diciembre.

| Línea | Valor viejo | Valor nuevo | Hecho |
|---:|---|---|:-:|
| 94 | 311,8 g nominales (est.) | 321,7 g nominales (est.) | ✅ |
| 95 | 199,86 € en lo que vuela, según la lista de materiales. | 392,39 € en lo que vuela, según la lista de materiales. | ✅ |
| 97 | separación regulable de 8 a 14 mm; | separación regulable de 8 a 12 mm; | ✅ |
| 165 | 312 g (est.); lo probable, 300-326 g. Si todo saliese en su máximo, 376 g | 322 g (est.); lo probable, 314-332 g. Si todo saliese en su máximo, 369 g | ✅ |
| 172 | Placas atornilladas, cables sujetos y barniz en los ajustes | Placas en carriles con silicona, cables sujetos y fijador en las tuercas de ojo | ✅ |
| 177 | 199,86 € según la lista de materiales; 123,10 € (62 %) son precios estimados | 392,39 € según la lista de materiales; 16,00 € (4 %) son precios estimados | ✅ |
| 423 | Separación 14 mm (máxima) | Quitar la columna: el máximo son 12 mm | ✅ |
| 510 | Zona de electrónica \| 73 mm \| Batería de pie, dos placas perforadas y módulos. | Zona de electrónica \| 68 mm \| Batería de pie, dos PCB y módulos. | ✅ |
| 511 | 2,4-3 mm, dentro de los 73 | 3 mm macizos, aparte de los 68. Ya está decidido | ✅ |
| 597 | **Elevador a 12 V** (MT3608) | **Elevador a 12 V** (Pololu U3V16F12, fijo) | ✅ |
| 599 | Conectar el MT3608 sin ajustarlo antes: se gira su tornillo con un polímetro en la salida, sin el ionizador, hasta 12,0 V. No fijar el tornillo después. | Confundir los dos Pololu: por fuera son iguales. Se marcan «5 V» y «12 V». | ✅ |
| 607 | Dos transistores IRF9540N | Dos transistores IRFU9024N | ✅ |
| 629 | 12 mm, regulable de 8 a 14 mm con varillas de nailon | 12 mm, regulable de 8 a 12 mm con varillas de nailon | ✅ |
| 629 | Con más de 14 mm no quedarían 20 mm libres | Con más de 12 mm no quedarían 20 mm libres | ✅ |
| 687 | **Montaje:** solo placa perforada. Se descartó una placa de circuito impreso propia para gastar menos y no esperar. | **Montaje:** dos PCB a medida de 1,0 mm. Las placas perforadas no caben con las medidas reales. | ✅ |
| 693 | Incluye las dos placas perforadas de la guía de montaje (76 cm²) | Incluye las dos PCB (14,9 g) | ✅ |
| 697 | Batería, protección y fusible \| 50,0 g | Batería, protección, contactos y fusible \| 48,8 g | ✅ |
| 698 | Electrónica, placas perforadas y cables \| 85,3 g | Electrónica, PCB, soldaduras y cables \| 60,7 g | ✅ |
| 699 | Alta tensión, con la caja del generador \| 65,5 g | Alta tensión, sin la caja \| 47,4 g | ✅ |
| 700 | Propulsor \| 6,0 g | Propulsor \| 5,0 g | ✅ |
| 701 | Estructura de PLA y tornillería \| 90,0 g | Dos filas: PLA, 121,5 g; varillas, tuercas y pegamentos, 23,3 g | ✅ |
| 703 | **Total** \| **311,8 g** | **Total** \| **321,7 g** | ✅ |
| 705 | en su mínimo: 262,7 g. Intervalo probable: 300-326 g. Todas en su máximo: **375,9 g** | en su mínimo: 287,9 g. Intervalo probable: 314-332 g. Todas en su máximo: **368,9 g** | ✅ |
| 705 | pese entre 300 y 326 g | pese entre 314 y 332 g | ✅ |
| 708 | Con los dos primeros, el peor caso baja a unos 363 g; añadiendo la 18500, a unos 350 g (est.). | Recortes de hoy: celda 18500 (13 g) y paredes altas de la caja (2 g). El peor caso baja a unos 354 g. | ✅ |
| 717 | Energía \| 4,79 € | Energía \| 18,80 € | ✅ |
| 718 | Módulos de vuelo \| 67,18 € | Módulos de vuelo \| 107,60 € | ✅ |
| 719 | Alta tensión y propulsor \| 48,74 € | Alta tensión y propulsor \| 85,34 € | ✅ |
| 720 | Semiconductores y protección \| 7,07 € | Semiconductores y protección \| 8,77 € | ✅ |
| 721 | Resistencias y condensadores \| 5,43 € | Resistencias y condensadores \| 6,59 € | ✅ |
| 722 | Montaje y cables \| 24,70 € | Montaje y cables \| 73,92 € | ✅ |
| 723 | Estructura \| 25,95 € | Estructura \| 45,46 € | ✅ |
| 724 | Paracaídas \| 16,00 € | Paracaídas \| 45,91 € | ✅ |
| 725 | **199,86 €** | **392,39 €** | ✅ |
| 727 | 123,10 € (el 62 %) son precios **estimados** | 16,00 € (el 4 %) son precios **estimados** | ✅ |
| 727 | lo que vuela subiría a 308,86 € | Quitar la frase: el nicrom ya tiene tienda (8,00 €) | ✅ |
| 729 | la estación de tierra (35,15 €) y el taller y los repuestos (463,29 €) | la estación de tierra (48,49 €) y el taller y los repuestos (497,90 €) | ✅ |
| 729 | Todo el proyecto suma 698,30 € | Todo el proyecto suma 938,78 € | ✅ |
| 729 | está contado a 8,50 € | está contado a 7,42 € | ✅ |
| 941 | **Soldar en placa perforada** | **Soldar las dos PCB**. Además, sin zócalos: no caben | ✅ |
| 958 | Con el tapón puesto, ajustar el elevador hasta 12,0 V. | Con el tapón puesto, medir los 12 V (de 11,5 a 12,5). No se ajusta nada. | ✅ |
| 960 | muchos MT3608 piden girar el tornillo bastantes vueltas | Quitar la frase | ✅ |
| 1109 | la separación máxima que permite el conducto, 14 mm | la separación máxima que permite el conducto, 12 mm | ✅ |
| 1114 | **Si con 14 mm ya salta la chispa, o la separación con el 25 % pasa de 14 mm** (una chispa a más de 11,2 mm), no vale este conducto: hay que alargarlo | **Si con 12 mm ya salta la chispa, o la separación con el 25 % pasa de 12 mm** (una chispa a más de 9,6 mm), no vale esta base: hay que imprimir otra, con el anillo a 6 mm, | ✅ |
| 1118 | 14 mm \|  \|  \|  \| | Quitar las filas de 14 y 13 mm | ✅ |
| 1623 | Recortes de la especificación: caja del generador, varilla, soportes o celda 18500 | Recortes de la especificación: celda 18500 o paredes altas de la caja | ✅ |
| 1659 | Se puede regular de 8 a 14 mm | Se puede regular de 8 a 12 mm | ✅ |
| 1674 | unos 312 g (lo probable, 300-326 g) y 199,86 € de lo que vuela, con el 62 % de los precios aún estimados | unos 322 g (lo probable, 314-332 g) y 392,39 € de lo que vuela, con el 4 % de los precios aún estimados | ✅ |
| 1775 | entre 8 y 14 mm. Si sale más, alargar el conducto | entre 8 y 12 mm. Si sale más, otra base con el anillo a 6 mm | ✅ |
| 1798 | Hecha: 199,86 € lo que vuela \| Precios reales: 123,10 € (62 %) son estimados | Hecha: 392,39 € lo que vuela \| Precios reales: 16,00 € (4 %) son estimados | ✅ |
| 1799 | Masa \| Calculada: 311,8 g | Masa \| Calculada: 321,7 g | ✅ |
| 1819 | caja del generador, una varilla, soportes o celda 18500\. | celda 18500 o paredes altas de la caja. La varilla ya no | ✅ |
| 1925 | Infineon. [IRF9540N] | Infineon. [IRFU9024N], con su hoja de datos | ✅ |
| 1927 | Aerosemi. [MT3608] | Pololu. [U3V16F12]. El MT3608 queda solo para el ensayo P2 | ✅ |

**Al aplicarla:** también se corrigió «1.700 veces» por «1.800 veces» (empuje frente a peso) y se aclaró que el MT3608 solo se usa en el ensayo P2. El capítulo 6 sigue titulado «Estado a 18 de diciembre» y la tabla del paracaídas conserva la fila de 310 g.

## Guía de componentes

Archivo: [`documentos/guia-de-componentes.md`](guia-de-componentes.md). En Drive: «CanSat: qué hace cada componente y cómo funciona». Es la única cifra vieja.

| Línea | Valor viejo | Valor nuevo | Hecho |
|---:|---|---|:-:|
| 159 | El CanSat pesará unos 310 g | El CanSat pesará unos 322 g | ✅ |

**Al aplicarla:** además de esta línea, se pasó el documento entero a la versión 4 (dos PCB, piezas nuevas y campana de vacío). Se mantienen los 34 cm del paracaídas para 350 g; el patrón para 325 g mide 32,6 cm.

## Presentación: guion

Archivo: [`documentos/guion-presentacion.md`](guion-presentacion.md). En Drive: «CanSat: guion de la presentación». Las líneas salen de `tools/difusion/presentacion_guion.py`: se cambia ahí y se vuelve a generar.

| Línea | Valor viejo | Valor nuevo | Hecho |
|---:|---|---|:-:|
| 38 | 12 \| Lo que vuela cuesta 332,48 € | 12 \| Lo que vuela cuesta 392,39 € | ✅ |
| 272 | ### 12. Lo que vuela cuesta 332,48 € | ### 12. Lo que vuela cuesta 392,39 € | ✅ |
| 280 | trescientos treinta y dos euros con cuarenta y ocho | trescientos noventa y dos euros con treinta y nueve | ✅ |
| 360 | Masa \| 313 g en la tabla; 325-327 g con las piezas de Onshape | Masa \| 322 g; 369 g si todo sale en su máximo | ✅ |
| 361 | Placas \| 57 mm; hueco de 55,2 mm | Placas \| Antes, 57 mm en un hueco de 55,2 mm; ahora, PCB de 50,8 mm | ✅ |
| 362 | Factor 1,5; con nervio, 3,3; objetivo, 4 | Factor 5,4; objetivo, 4 (el tirón va a las varillas) | ✅ |
| 363 | Coste de lo que vuela \| 332,48 €, sin envíos | Coste de lo que vuela \| 392,39 €, sin envíos | ✅ |

## Presentación: diapositivas

Archivo: [`tools/difusion/presentacion_jurado.py`](../tools/difusion/presentacion_jurado.py). Genera `documentos/presentacion-cansat.pptx`. Todo está en la **diapositiva 12**; el título sale del guion. En las notas de esa diapositiva está también la frase en letras del guion.

| Línea | Valor viejo | Valor nuevo | Hecho |
|---:|---|---|:-:|
| 250 | ANCHO * 332.48 / 500 | ANCHO * 392.39 / 500 | ✅ |
| 251 | "332,48 €" | "392,39 €" | ✅ |
| 252 | "quedan 167,52 €" | "quedan 107,61 €" | ✅ |
| 252 | 0.8 + ANCHO * 0.665, 2.2, ANCHO * 0.335 | 0.8 + ANCHO * 0.785, 2.2, ANCHO * 0.215. El hueco se estrecha: mirar si el texto cabe | ✅ |

## Simulacro del jurado

Archivo: [`tools/difusion/simulacro_datos.py`](../tools/difusion/simulacro_datos.py). En Drive: «CanSat: simulacro de jurado». `documentos/simulacro-jurado.md` se genera con `tools/difusion/generar_simulacro.py` y cambia solo.

| Línea | Valor viejo | Valor nuevo | Hecho |
|---:|---|---|:-:|
| 41 | pesa unos 312 g (≈ 3,1 N), así que el empuje es unas 2.500 veces menor | pesa unos 322 g (≈ 3,2 N), así que el empuje es unas 2.600 veces menor | ✅ |
| 102 | 312 g estimados (probable 300-326 g; 376 g si todo saliese en su máximo), 113 mm de alto en el modelo, 332,48 € | 322 g calculados (probable 314-332 g; 369 g si todo saliese en su máximo), 115 mm de alto en el modelo, 392,39 € | ✅ |
| 108 | Lo que vuela cuesta 332,48 € (límite R14: 500 €, solo cuenta lo que vuela). Lo que hay que comprar, sin la balanza de 0,001 g, suma 450,08 € | Lo que vuela cuesta 392,39 € (…). Lo que hay que comprar, sin la balanza de 0,001 g, suma 541,36 € | ✅ |
| 111 | «lo que vuela» (332,48 €) con «lo que hay que comprar» (450,08 €) | «lo que vuela» (392,39 €) con «lo que hay que comprar» (541,36 €) | ✅ |
| 117 | la masa en el peor caso es 376 g | la masa en el peor caso es 369 g | ✅ |
| 117 | las placas de 57 mm no caben entre la pared y la caja de alta tensión (decisión pendiente) | las placas de 57 mm no cabían: ahora son PCB de 50,8 mm | ✅ |
| 149 | cuerpo y tapas suman 113 mm: 40 mm de conducto y 73 mm de electrónica | cuerpo y tapas suman 115 mm: 40 mm de conducto, 3 de separador, 68 de electrónica y la tapa | ✅ |
| 160 | Es regulable de 8 a 14 mm. | Es regulable de 8 a 12 mm. | ✅ |
| 161 | Con más de 14 mm de separación no cabrían los 20 mm libres dentro de los 40 mm de conducto: habría que alargarlo. | Con más de 12 mm no cabrían los 20 mm libres: habría que imprimir otra base, con el anillo a 6 mm. | ✅ |
| 166 | Estimado: 311,8 g (probable 300-326 g; 375,9 g si todas | Calculado: 321,7 g (probable 314-332 g; 368,9 g si todas | ✅ |
| 166 | Con las piezas del modelo Onshape (PLA macizo) salen unos 13 g más, es decir, unos 325 g (cálculo aproximado). | Quitar la frase: ya está incluido. Y cambiar los recortes: celda 18500 (13 g) y paredes altas de la caja (2 g); la varilla ya no | ✅ |
| 169 | Decir «pesa 312 g» | Decir «pesa 322 g» | ✅ |
| 173 | Las placas de 57 mm no caben entre la pared y la caja de alta tensión. A ±15 mm | Reescribir RIC-5: el problema está resuelto en el modelo con dos PCB de 50,8 mm en carriles. Falta medir las piezas reales | ✅ |
| 187 | Con placas atornilladas, cables atados con bridas y tornillos con una gota de barniz. 20 g sobre 0,312 kg son unos 61 N (20 · 0,312 kg · 9,81 m/s²) | Con placas en carriles y silicona, cables sujetos y tuercas de ojo con fijador. 20 g sobre 0,322 kg son unos 63 N (20 · 0,322 kg · 9,81 m/s²) | ✅ |
| 211 | Si el CanSat pesa 0,312 kg, la misma fórmula da unos 8,5 m/s | Si el CanSat pesa 0,322 kg, la misma fórmula da unos 8,6 m/s | ✅ |
| 233 | un peso igual al CanSat (unos 312 g) | un peso igual al CanSat (unos 322 g) | ✅ |
| 396 | se empieza en 14 mm | se empieza en 12 mm | ✅ |
| 397 | Si el resultado pasa de 14 mm, el conducto actual no sirve y hay que alargarlo | Si el resultado pasa de 12 mm, hay que imprimir otra base, con el anillo a 6 mm, | ✅ |
| 425 | "332,48 € según la lista de materiales (precios de tienda del 23-12-2026, sin envíos) | "392,39 € según la lista de materiales (precios de tienda del 23 y el 24-12-2026, sin envíos) | ✅ |
| 430 | ¿Por qué ahora son 332,48 € y 450,08 €? | ¿Por qué ahora son 392,39 € y 541,36 €? | ✅ |
| 432 | 332,48 € es lo que vuela; 450,08 € es lo que hay que comprar | 392,39 € es lo que vuela; 541,36 € es lo que hay que comprar | ✅ |
| 516 | "Lo que vuela cuesta 332,48 € y el límite es 500 €. | "Lo que vuela cuesta 392,39 € y el límite es 500 €. | ✅ |

## Plan de Instagram

Archivo: [`tools/difusion/plan_instagram.py`](../tools/difusion/plan_instagram.py). En Drive: «CanSat: Instagram, un vídeo corto cada semana (borrador)». `documentos/difusion/plan-instagram.md` sale de este programa.

| Línea | Valor viejo | Valor nuevo | Hecho |
|---:|---|---|:-:|
| 24 | «66 mm», «113 mm» | «66 mm», «115 mm» | ✅ |
| 32 | Estimamos unos 312 g | Calculamos unos 322 g | ✅ |
| 35 | hasta 312 g con el reparto de `hardware/masa.csv` (batería 50 g, electrónica 85 g, alta tensión 65 g, estructura 90 g, resto 22 g) | hasta 322 g con el reparto de `hardware/masa.csv` (batería 49 g, electrónica 61 g, alta tensión 47 g, estructura 145 g, resto 20 g) | ✅ |
| 112 | frente a 312 g del CanSat completo | frente a 322 g del CanSat completo | ✅ |

**Al aplicarla:** el programa `plan_instagram.py` no tiene el apartado «Orden propuesto para enero», que se añadió a mano en el `.md`. Si se vuelve a generar, se pierde: los cambios se hicieron en los dos archivos.

## Carta a la AMPA

Archivo: [`documentos/difusion/carta-patrocinio-ampa.md`](difusion/carta-patrocinio-ampa.md). En Drive: «CanSat: carta de patrocinio para la AMPA (borrador)». Es «hay que comprar»: no cuenta el ESP32, que ya se tiene (7,42 €), ni la balanza.

| Línea | Valor viejo | Valor nuevo | Hecho |
|---:|---|---|:-:|
| 23 | 325,06 € | 384,97 € | ✅ |
| 24 | 125,02 € | 156,39 € | ✅ |
| 25 | **450,08 €** | **541,36 €** | ✅ |

## Correos a patrocinadores

Archivo: [`documentos/difusion/correos-patrocinadores.md`](difusion/correos-patrocinadores.md). En Drive: «CanSat: correos a patrocinadores».

| Línea | Valor viejo | Valor nuevo | Hecho |
|---:|---|---|:-:|
| 13 | Hoy la lista suma 308,61 € | Hoy la lista suma 392,39 € | ✅ |
| 18 | sale hacia 325 g (cálculo aproximado) con un margen de 25 g | sale hacia 322 g (calculado) con un margen de 28 g | ✅ |
| 157 | El CanSat lleva 14 piezas impresas | El CanSat lleva 8 piezas impresas | ✅ |
| 206 | cuya estructura son 14 piezas impresas | cuya estructura son 8 piezas impresas | ✅ |
| 219 | un CanSat que pesa 325 g | un CanSat que pesa 322 g | ✅ |
| 223 | pesa unos 325 g (aproximado) | pesa unos 322 g (calculado) | ✅ |
| 240 | diodos, la placa perforada y una celda 18650 para un CanSat. Suman 89,07 € | diodos y una celda 18650 para un CanSat. Suman 79,76 € (39 líneas de Reichelt, sin los ESP32 de vuelo). Repetir la suma al preparar el pedido | ✅ |
| 257 | no encontramos en ninguna tienda en línea | La trenza y el termorretráctil sí tienen tienda ya (Reichelt), y el GPS también (UpgradeRC). Quedan sin tienda fiable la varilla de nailon y la funda: 13,00 € (est.) | ✅ |
| 276 | about 6.85 € | about 14.25 € | ✅ |

## Seguimiento de patrocinios

Archivo: [`documentos/difusion/seguimiento-patrocinios.csv`](difusion/seguimiento-patrocinios.csv). En Drive: hoja «CanSat: seguimiento de patrocinios».

| Línea | Valor viejo | Valor nuevo | Hecho |
|---:|---|---|:-:|
| 13 | ≈325 g | ≈322 g | ✅ CSV; falta la hoja de Drive |
| 16 | 6,85 € | 14,25 € | ✅ CSV; falta la hoja de Drive |

## Charla para la ESO

Archivo: [`tools/difusion/charla_eso.py`](../tools/difusion/charla_eso.py). En Drive: «CanSat: charla para 1.º y 2.º de ESO». Genera `documentos/difusion/charla-eso.pptx`; está en las notas de la última diapositiva.

| Línea | Valor viejo | Valor nuevo | Hecho |
|---:|---|---|:-:|
| 342 | lo que vuela ronda los 330 € | lo que vuela ronda los 390 € | ✅ |

**Al aplicarla:** la charla también decía 34 cm de paracaídas y «unos 300 g»: ahora son 33 cm y unos 320 g (calculado).

## Lo que no lleva cifras viejas, pero hay que mirar

- **Póster** (`documentos/difusion/poster-a2.pdf`): no tiene ninguna cifra vieja. Usa `docs/img/corte-lateral.png`, que ya es el dibujo nuevo: basta con volver a generarlo con `tools/difusion/poster.py`. ✅ **Hecho: render de la versión con PCB, rótulo del propulsor y cabecera sin cortes.**
- **Presentación, apartado 6** («las placas no cabían»): sigue siendo verdad como historia. Falta el final: ahora son dos PCB de 50,8 mm y en el modelo no choca nada. ✅ **Hecho.**
- **Vídeo 3 de Instagram** («Nuestro primer diseño no cabía»): sus cifras son del diseño antiguo y se cuentan como tal. No hay que cambiarlo. **No se ha tocado.**
- **Protocolo de alta tensión y fichas de ensayo:** ninguna cifra vieja. Pero las dos hojas dicen de cargar programas «con el generador desconectado», y en el diseño nuevo su cable (W42) va soldado. [PENDIENTE: el mentor decide si hace falta un conector] **No se ha tocado.**
- **Lista de tareas de Drive:** es la del 18 de diciembre. Se sustituye entera por [`lista-de-tareas.md`](lista-de-tareas.md). ✅ **Hecho.**
- **Guía de montaje de Drive:** describe las placas perforadas. Se sustituye entera por [`guia-de-montaje.md`](../docs/guia-de-montaje.md). ✅ **Hecho, con los dibujos. En el Doc, cada fila de una tabla va en una línea.**
- **Drive, «CanSat: índice de PDF para imprimir»:** enlaza con los PDF del repositorio, que ya son los nuevos. Solo hay que cambiar «49 cables» por «50 cables y 3 más: la tira de níquel y los dos de alta tensión». **Quien haya impreso las plantillas viejas, que las tire:** tienen otras posiciones. ✅ **Hecho.**
- **PDR:** está entregado. No se cambia. Las diferencias se explican en la CDR. **No se ha tocado.**
