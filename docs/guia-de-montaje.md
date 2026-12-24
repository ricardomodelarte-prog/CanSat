# Guía de montaje

Esta guía explica cómo montar el CanSat con propulsor iónico y la estación de tierra, paso a paso. Está escrita para quien casi no ha soldado nunca. Las pruebas con los programas y la alta tensión están en [Pruebas, calibración y seguridad de alta tensión](montaje-y-pruebas.md).

> **Regla de oro: en ningún paso de esta guía hay alta tensión.** El generador de alta tensión es lo **último** que se conecta y **nunca se enciende durante el montaje**. Todo lo que tenga que ver con encenderlo se hace **siempre con el mentor**, con el tapón de armado **quitado** y descargando hilo y anillo con la varilla de descarga antes de tocar. El protocolo completo está en [Seguridad de alta tensión](montaje-y-pruebas.md#seguridad-de-alta-tension). No lo repetimos aquí para que no haya dos versiones distintas.

## Índice

0. [Cómo leer esta guía](#0-como-leer-esta-guia)
1. [Herramientas y materiales](#1-herramientas-y-materiales)
2. [Preparación de las piezas](#2-preparacion-de-las-piezas)
3. [Las dos placas](#3-distribucion-de-las-placas)
4. [Orden de soldadura](#4-orden-de-soldadura)
- [Dibujo de cableado](#dibujo-de-cableado)
5. [Tabla de cables](#5-tabla-de-cables)
6. [Comprobaciones con el polímetro](#6-comprobaciones-con-el-polimetro)
7. [Batería, protección, fusibles, interruptores y tapón](#7-bateria-proteccion-fusibles-interruptores-y-tapon)
8. [Antenas](#8-antenas)
9. [Propulsor, anillo e hilo](#9-propulsor-anillo-e-hilo)
10. [Apantallado y aislamiento de la alta tensión](#10-apantallado-y-aislamiento-de-la-alta-tension)
11. [Piezas impresas y montaje en el cuerpo](#11-piezas-impresas-y-montaje-en-el-cuerpo)
12. [Paracaídas y enganche](#12-paracaidas-y-enganche)
13. [Estación de tierra](#13-estacion-de-tierra)
14. [Pesado y lastre](#14-pesado-y-lastre)
15. [Cargar el programa](#15-cargar-el-programa)
16. [Comprobación final antes del lanzamiento](#16-comprobacion-final-antes-del-lanzamiento)
- [Apéndice A. Posición de cada pieza en las placas](#apendice-a-posicion-de-cada-pieza-en-las-placas)
- [Apéndice B. Qué falta por decidir o medir](#apendice-b-que-falta-por-decidir-o-medir)

<a id="0-como-leer-esta-guia"></a>

## 0. Cómo leer esta guía

> **No hay nada comprado, montado ni ensayado.** Esta guía sale del diseño con dos PCB a medida: el modelo en 3D, los archivos de KiCad y las hojas de datos. Las placas son las de la **v1.2** ([decisión D8](especificacion.md#decisions-log)). **La v1.0 y la v1.1 no se piden.** Si al medir las piezas cambia algo, se vuelven a ejecutar `tools/placas.py` y `tools/dibujos.py`, que rehacen las tablas de esta guía.

- Cada paso dice **qué se hace**, **cómo saber que está bien** (con el valor del polímetro cuando se puede) y **el error típico**.
- **[PENDIENTE: …]** significa que ese dato falta: hay que medirlo con la pieza real o decidirlo. **est.** significa estimado: sale de un cálculo o de un vendedor, no de una medida nuestra.
- Los nombres de las piezas (R1, Q1, U4...) son los del esquema ([`hardware/cansat.pdf`](../hardware/cansat.pdf) y [`hardware/tierra.pdf`](../hardware/tierra.pdf)). Qué patilla va a qué red está en la [tabla de pines](tabla-de-pines.md). **Si algo de esta guía no coincide con el esquema, manda el esquema** y se avisa a Ricardo.
- El orden de montaje (apartado 11) son **32 pasos comprobados en el modelo 3D**: cada pieza entra sin chocar con las que ya están puestas. Con las piezas de verdad todavía no se ha probado.

**Mapa de piezas.** El CanSat se monta con estas partes:

| Parte | Qué lleva | Cómo se monta |
|---|---|---|
| **Placa A** (control y radio) | ESP32 (U4), radio Ra-02 (U5), sus condensadores y resistencias, y los filtros C5 y C6 | PCB a medida, en un carril del núcleo |
| **Placa B** (alimentación y medida) | Elevadores de 5 V (U2) y 12 V (U3), fusibles, transistores de corte (Q1-Q4), ADS1115 (U7) y la referencia de 1,65 V | PCB a medida, en el carril de enfrente |
| **Tapa superior** | Interruptores S1 y S2, tapón J1, LED D2, D3 y D10, zumbador BZ1, GPS (U9) y microSD (U8) | Cada pieza en su hueco; cables cortos a las placas |
| **Núcleo** | Batería 18650, protección (U1), BME280 (U6) y la caja de alta tensión: generador (U10), R30, R31 y R33-R35 | Una sola pieza impresa. **El generador se enchufa el último** (conector J2) |
| **Conducto** | Hilo y anillo (X1) | Abajo, debajo del separador |

<a id="1-herramientas-y-materiales"></a>

## 1. Herramientas y materiales

**Para soldar**

| Qué | Para qué | Nota |
|---|---|---|
| Soldador con regulación de temperatura (o estación de soldadura) y punta fina (de 1 mm o menos) | Soldar. La radio tiene contactos cada 2 mm | Sin regulación se quema todo. Temperatura orientativa (mirad la ficha del estaño): unos 300-330 °C con estaño con plomo y unos 340-370 °C sin plomo (est.) |
| Estaño de 0,8 mm con fundente (lista de materiales: 100 g) | Soldar | Con plomo o sin plomo. Con plomo: ventilación y lavarse las manos después. Sin plomo: necesita más temperatura y queda más mate |
| Soporte del soldador con esponja o malla de latón | Limpiar la punta | Limpiar antes de cada soldadura |
| Malla desoldadora (trenza) | Quitar estaño de más | |
| Fundente (flux) en pasta o pluma | Ayuda en soldaduras difíciles y al desoldar | |
| Alfombrilla resistente al calor | Proteger la mesa | |
| Gafas de seguridad | Salpicaduras de estaño | **Obligatorias** al soldar y al cortar patillas |
| Extractor de humos o ventana abierta | Respirar menos humo | |
| Alicates de corte, pinzas finas, pelacables | Cortar patillas, sujetar, pelar cable | Al cortar patillas, sujetad el trozo para que no salte al ojo |
| «Tercera mano» o pinza para sujetar la placa | Tener las dos manos libres | |
| Alcohol isopropílico y un cepillo de dientes viejo | Limpiar restos de fundente | **Nunca** cerca de una prueba con alta tensión (ver [seguridad](montaje-y-pruebas.md#seguridad-de-alta-tension)) |

**Para medir y comprobar**

| Qué | Para qué |
|---|---|
| **Polímetro** con modo de continuidad (pitido), tensión continua (DC) y resistencia | Todas las comprobaciones de este documento |
| Calibre (pie de rey) y regla | Medir los módulos antes de pedir las placas, el grosor de las placas y la separación de 12 mm |
| **Balanza** (ver apartado 14) | Pesar piezas |
| Lupa o cámara del móvil | Mirar las soldaduras de cerca |
| Cuaderno | Apuntar los números |

**Para el cable y los acabados** (todo en la [lista de materiales](../hardware/lista-de-materiales.md)):

- Cable de silicona de **30 AWG** en seis colores. Es muy fino: 0,8 mm con su funda.
- Cable de silicona de **22 AWG** rojo y negro, para el camino de la batería.
- Latiguillo de antena Taoglas CAB.011, cinta Kapton, termorretráctil fino y bridas.
- J2, el conector del generador: cable Molex 2181130202, ya engastado (paso 4.13).
- Fijador de roscas **desmontable (azul)**, silicona **neutra**, cianoacrilato, barniz y tornillería M3.
- Dos tiras de cartón o plástico: una de **0,8 mm** de grueso (para apoyar el ESP32) y otra de **12 mm** de ancho (para la separación del hilo). Se comprueban con el calibre.

**Para la alta tensión**: la **varilla de descarga** y el material que pide [seguridad](montaje-y-pruebas.md#seguridad-de-alta-tension). Se cita aquí para que esté en la mesa, pero no se usa hasta el apartado 9 y siempre con el mentor.

**Reglas de la mesa**

1. Soldar siempre **sin batería conectada** y sin el USB puesto.
2. Una pieza nueva en la mesa, una pieza que se comprueba antes de soldar.
3. Pelo largo recogido; manos limpias; nada de comida ni bebida cerca.
4. Si algo huele raro, se desenchufa todo y se avisa al mentor.

<a id="2-preparacion-de-las-piezas"></a>

## 2. Preparación de las piezas

### 2.1. Resistencias: identificar y comprobar

**Qué se hace.** Con el dibujo de colores, identifica cada resistencia y mídela con el polímetro **antes de soldarla**. Pon el polímetro en ohmios (Ω), una punta en cada patilla y sin tocar las puntas metálicas con los dedos (si no, mides tu propio cuerpo).

![Colores de las resistencias](img/resistencias-colores.png)

**Está bien si** la medida cae dentro de la tolerancia: resistencias de banda dorada (5 %), dentro de ±5 % del valor (por ejemplo, una de 10 kΩ debe dar entre 9,5 y 10,5 kΩ). Las de **0,1 %** (R20, R23, R24 y R32) tienen que dar casi exacto: por ejemplo, 1 kΩ entre 0,995 y 1,005 kΩ. Si dan más de ±0,5 %, no se usan: son de medida y no se sustituyen por otras de 1 % (nota de la [lista de materiales](../hardware/lista-de-materiales.md)).

**Error típico.** Confundir marrón y rojo, o leer la tira al revés (la banda de tolerancia, dorada o violeta, va a la derecha). Si dudas, **manda el polímetro**.

Las resistencias de 1 GΩ (R30, R31) llevan el valor impreso y **no se miden con el polímetro**: marcarán «OL» (fuera de escala). Las de 330 kΩ VR37 (R33-R35) sí se pueden medir (330 kΩ). Todas ellas son de alta tensión: se cogen por las patillas y no se tocan con los dedos en el cuerpo (la grasa de la piel facilita fugas).

### 2.2. Diodos, LED, condensadores y supresores: polaridad

**Qué se hace.** Antes de soldar cualquier pieza con polaridad, mira el dibujo y busca en la placa la marca que dice hacia dónde va: el +, la banda o la patilla 1.

![Patillas y polaridad](img/patillas.png)

| Pieza | Referencias | Cómo se pone |
|---|---|---|
| Diodos 1N4148 y 1N5817, supresor P6KE15A | D1, D4, D5, D6, D8, D9 | La **banda** es el cátodo (K), la patilla 1 del esquema. D1: banda hacia +5V. D4: banda hacia +12V. D5: banda hacia VBIAS. D6: banda hacia ANILLO. D8: banda hacia +3V3. D9: banda hacia VDIV |
| Supresor P6KE18CA | D7 | **No tiene sentido**: es bidireccional. No lo confundas con el P6KE15A (D4) |
| LED | D2 (rojo), D3 (ámbar), D10 (verde) | Pata **larga** = ánodo (+), a la resistencia. Pata corta y lado plano = cátodo, a GND |
| Electrolíticos | C1, C3, C7, C9, C13, C15, C16, C19 | **Franja blanca = negativo = a GND**. La pata larga es el positivo |

**Está bien si** la pieza queda como en la tabla. En los LED, se comprueba al final con el polímetro en modo de diodo (el LED luce muy débil si está bien puesto).

**Error típico.** Un electrolítico al revés se calienta y puede reventar. Un diodo al revés en D1 o D4 cambia el comportamiento de toda la alimentación.

### 2.3. Transistores: patillas vistas de frente

**Qué se hace.** Comprueba qué patilla es cuál **antes de soldar**, mirando la pieza **de frente** (la cara con las letras hacia ti, las patillas hacia abajo).

- **IRFU9024N** (Q1 y Q2), canal P, IPAK: de izquierda a derecha **G (puerta, patilla 1), D (drenador, patilla 2), S (fuente, patilla 3)**. La chapa de metal queda **detrás** y también es D: no puede tocar nada. Comprueba que pone **FU9024N** y no FU024N (ese es de canal N y no sirve).
- **BC547B** (Q3, Q4 y Q5), TO-92: con la cara **plana** hacia ti, de izquierda a derecha **C (colector, 1), B (base, 2), E (emisor, 3)**.

**Está bien si** el esquema (`Q1.1 = G`, `Q1.2 = D`, `Q1.3 = S`; `Q3.1 = C`, `Q3.2 = B`, `Q3.3 = E`) coincide con lo que has mirado. En el esquema, S de Q1 va a +12V_HV (viene del elevador) y D de Q1 va a la fuente de Q2.

**Error típico.** Girar el BC547 y poner C y E cambiados: el transistor «funciona» al revés y el corte de 12 V no abre.

### 2.4. Módulos: qué mirar al recibirlos

Las PCB no se pueden cambiar a mano. **Por eso los módulos se miden antes de pedir las placas**, con la [hoja de medidas](../documentos/imprimir/hoja-de-medidas-pcb.pdf).

| Módulo | Comprobar |
|---|---|
| **ESP32 (U4)** | Joy-it SBC-NodeMCU-ESP32, de **30 pines** (no 38), con los nombres impresos como los de la [tabla de pines](tabla-de-pines.md). **Distancia entre las dos filas de pines: 25,25 mm** según el plano. La hoja de datos dice otra cosa: [PENDIENTE: medirlo]. Si salen 22,86 mm, la placa no vale |
| **Ra-02 (U5)** | Módulo **suelto**, sin adaptador, con 16 contactos en los bordes y conector de antena. De **433 MHz**: hay otros de 868 y 915 MHz iguales por fuera. Que los contactos caigan sobre el plano 1:1 |
| **BME280 (U6)** | Que sea BME280 y no BMP280 (el BMP280 no mide humedad). La prueba `02_bme280` lo confirma |
| **ADS1115 (U7)** | Que sea ADS1115 y no ADS1015. Placa de 28 × 17 mm (se vende otra de 30 × 20) y el orden de sus 10 pines |
| **microSD (U8)** | De 3,3 V **sin** regulador de 5 V |
| **GPS BN-220 (U9)** | Trae su cable. No el BN-220T ni el «Dual» |
| **Pololu U3V16F5 (U2) y U3V16F12 (U3)** | Son iguales por fuera: márcalos con rotulador, «5 V» y «12 V». Con los componentes hacia ti y las patillas abajo, de izquierda a derecha: **VOUT, GND, VIN**. Mira el rótulo: fue el error de la v1.0 de las placas |
| **Placa de protección (U1)** | Cuatro pads B+, B−, P+, P−; solo protección (no un cargador TP4056) |
| **Generador (U10)** | Módulo comercial cerrado. **No se abre ni se modifica.** Se guarda aparte, sin conectar |

**Está bien si** cada módulo es el de la lista y lo apuntas en el cuaderno (foto del rótulo incluida).

**Error típico.** Soldar sin leer el rótulo: dos módulos del mismo nombre pueden tener las patillas en otro orden.

### 2.5. Elevador de 12 V (U3): no se ajusta, se comprueba

El **U3V16F12** da **12 V fijos**: no tiene tornillo. Aun así, se prueba **solo, sobre la mesa**, antes de soldarlo. Si estuviera cambiado por el de 5 V, o al revés, se vería aquí y no con la placa hecha.

1. Con el módulo suelto y **nada conectado a su salida**, alimenta VIN y GND con 3,7 a 5 V. Mira la polaridad dos veces.
2. Polímetro en tensión continua, 20 V, entre **VOUT y GND**.
3. Haz lo mismo con U2.

**Está bien si** U3 da **12 V** (11,5 a 12,5 V, est.) y U2 da **5 V** (4,8 a 5,2 V, est.).

**Error típico.** Alimentarlo por VOUT: se estropea.

El elevador ajustable **MT3608 no vuela**, porque no cabe. Se queda en el taller para el [ensayo P2](montaje-y-pruebas.md#ensayos-del-propulsor-p2-a-p7), que necesita varias tensiones.

### 2.6. Cable y fusibles

- **Corta cada cable a la medida de la columna «Cortar a»** de la [tabla de cables](#5-tabla-de-cables). Ya incluye 5 mm de más para las dos puntas. **No dejes más sobra:** los cables van justos y un bucle de 20 mm no cabe.
- Pela 2 mm en cada punta, retuerce los hilos y ponles estaño. El cable debe pasar por su agujero sin forzarlo.
- El cable de 30 AWG se rompe si se dobla muchas veces en el mismo sitio. La silicona aguanta el calor del soldador; el cobre, tan fino, no aguanta los tirones.
- F1 (1,85 A) y F2 (0,5 A) son **fusibles rearmables**: se parecen. Márcalos con rotulador y comprueba la referencia en la bolsa (Bourns MF-R185 y MF-R050). No tienen polaridad.

<a id="3-distribucion-de-las-placas"></a>

## 3. Las dos placas

Son dos PCB de **2 caras, de 50,8 × 60,96 mm**. El grosor está en la [decisión D8](especificacion.md#decisions-log) de la especificación. Las pistas ya unen las piezas: **no hay puentes que hacer a mano**. Solo se sueldan las piezas y los cables.

| Condición | Cómo se cumple |
|---|---|
| **Alta tensión separada** | No está en ninguna de las dos placas: va en una caja aparte, con paredes de 3 mm de PLA macizo. A las placas solo llegan las dos medidas, ANILLO y VDIV |
| **ADS1115 y su referencia cerca** | U7 está en la placa B, junto a la referencia de 1,65 V (R23, R24, C19 y C20) y a las resistencias de medida |
| **Radio lejos del elevador** | La Ra-02 va en la placa A y el elevador de 12 V en la B: en lados opuestos, con la batería y la caja en medio |
| **Filtros junto a quien mide** | C5 y C6 están en la placa A, al lado del ESP32, que es quien lee la batería y el tapón |

### 3.1. Vista desde arriba y de lado

![Interior del CanSat en el modelo 3D](img/interior.jpg)

![Planta](img/planta.png)

![Corte lateral](img/corte-lateral.png)

### 3.2. Placa A (control y radio)

![Placa A, cara de componentes](img/placa-A-componentes.png)

![Placa A, cara de soldadura (espejo)](img/placa-A-soldadura.png)

- **ESP32 (U4):** la antena mira al borde de abajo y el USB, hacia los agujeros de los cables. Queda casi pegado a la placa, a **0,8 mm**.
- **Ra-02 (U5):** suelta, soldada por los bordes. El conector de antena mira hacia C8.

### 3.3. Placa B (alimentación y medida)

![Placa B, cara de componentes](img/placa-B-componentes.png)

![Placa B, cara de soldadura (espejo)](img/placa-B-soldadura.png)

- **F1 y F2 van tumbados**, con las patas y su doblez a la vista. No los aprietes contra la placa: es su altura normal.
- **U2 y U3 van de pie**, cada uno en su sitio. Son iguales por fuera y no se pueden cambiar.
- Once piezas llevan el nombre **solo por detrás**, porque delante no cabe: Q1, R5, R10, R11, R14, R17, R18, R20, R21, R23 y R25. Para esas, usa el dibujo de arriba.

**Cómo se leen los dibujos.** Cada pieza está en su sitio y a escala. El **círculo rojo** es la patilla 1. El **número azul** es el agujero de ese cable: 09 es el W09. **Cada cable se suelda en el agujero que lleva su número**, no en la patilla de una pieza. La posición exacta de cada patilla está en el [Apéndice A](#apendice-a-posicion-de-cada-pieza-en-las-placas).

### 3.4. Antes de pedir y al recibir las placas

**Antes de pedir: la prueba de papel.** Imprime las [plantillas a tamaño real](../documentos/imprimir/plantillas-placas-1a1.pdf) al 100 %, sin ajustar a la página. Mide la regla dibujada: debe dar 50 mm. Pega la hoja en un cartón y pincha en ella los módulos y una pieza de cada clase.

**Está bien si** todas las patillas caen en el centro de su agujero y ninguna pieza se sale del borde. **Si algo no coincide, no se pide la placa.** Se avisa a Ricardo.

**Al recibirlas**, antes de soldar nada:

1. Lee la versión escrita en la placa: tiene que poner **v1.2 1.0 mm**. No sirven la v1.0 ni la v1.1.
2. Mide el grosor con el calibre: **entre 0,9 y 1,1 mm**. Pesa cada placa. Apúntalo.
3. Métela en la **prueba de carril** (apartado 11.1). Tiene que bajar con la mano, sin forzar, y moverse menos de 0,7 mm. Si no entra, no lijes la placa: avisa a Ricardo.
4. Con el polímetro en pitido, comprueba que **no hay corto** entre GND y cada una de estas redes: batería (VBAT), 5 V, 3,3 V y 12 V.

**Error típico.** Soldar en la primera placa y descubrir después que tenía un corto de fábrica. Vienen cinco de cada una: aparta la que falle.

<a id="4-orden-de-soldadura"></a>

## 4. Orden de soldadura

**Regla general.** Dentro de cada etapa se suelda **de lo bajo a lo alto**: resistencias y diodos, cerámicos pequeños, transistores y, al final, electrolíticos, fusibles y módulos. Así la placa se apoya plana al darle la vuelta.

**Regla de oro del orden.** La **alimentación va primero** y **se comprueba antes de seguir**. Cada etapa termina con una comprobación del apartado 6. No se pasa a la siguiente hasta que da el valor esperado. **El generador se enchufa siempre el último.**

**Los módulos van soldados, sin zócalos:** con zócalo no caben. Por eso se prueban sueltos **antes** (apartado 2.4 y [pruebas módulo a módulo](montaje-y-pruebas.md#pruebas-modulo-a-modulo)). Desoldar un ESP32 es difícil y puede levantar las pistas.

![Cómo es una soldadura](img/soldaduras.png)

**Cómo se suelda una pata (todas las veces igual)**

1. Mete la pieza por la cara de componentes y dobla un poco las patas para que no se caiga.
2. Calienta **a la vez** la pata y el anillo de cobre con la punta, unos 2 s.
3. Acerca el estaño al punto de contacto (**no a la punta**) hasta que fluya y forme un cono. Retira el estaño, luego el soldador.
4. No muevas la pieza hasta que se enfríe (unos 3 s). Corta la pata sobrante: por detrás puede asomar **1 mm como mucho**. Las patas largas chocan con la batería o con la caja.
5. **Está bien si** la soldadura es brillante, con forma de volcán y cubre el anillo. **Errores típicos:** soldadura fría (mate, en bola), demasiado estaño, puente entre dos anillos.

Las patillas de GND tardan un poco más en calentarse, porque están unidas al cobre grande de la placa.

### Etapa 1. Alimentación de 5 V (placa B)

**Paso 4.1. Piezas de 5 V.** Suelda D1 (banda donde indica el apartado 2.2), C2 y C4; después C1 y C3 (pata larga en la patilla 1), F1 **tumbado** y U2 de pie. **Error típico:** D1 al revés, o poner U3 en el sitio de U2.

**Paso 4.2. Comprobaciones 1 y 2** (apartado 6), sin batería. **No pases a la batería hasta que den bien.**

**Paso 4.3. Primer encendido de 5 V.** Los cables definitivos aún no se ponen. Suelda **hilos provisionales**, largos y de color, en los agujeros 03 y 04 (batería, por U1) y un puente entre 05 y 06 en lugar de S1. **Comprobación 3.**

### Etapa 2. Rama de 12 V (placa B)

**Paso 4.4.** Suelda R3, D4 (banda a +12V), FB1 y C17; después C15 y C16, F2 **tumbado** y U3 de pie. Pon dos hilos provisionales en los agujeros 07 y 08: unirlos es «poner el tapón».

**Paso 4.5. Comprobación 4.** Sin unir 07 y 08, los 12 V valen 0 V. Unidos, 12 V.

### Etapa 3. Vigilancia, mando y medida (placa B)

**Paso 4.6. Vigilancia y mando.** Suelda R1, R2, R5, R6, R10 a R19, R21, R22, FB2, C18 y C24; luego Q3 y Q4 y, al final, Q1 y Q2. **Antes de soldar cada transistor, repasa el apartado 2.3.** Con el tapón provisional puesto y **sin el ESP32**, la salida del mando (HV_IN) debe valer 0 V. **Está bien si** el polímetro marca menos de 2 V (límite `HV_IN_APAGADO_MAX_V` del firmware). **Error típico:** un transistor al revés y HV_IN sube. **Comprobación 5.**

**Paso 4.7. Medida.** Suelda R20, R23 a R26, R32, D5 a D9, C12 y C19 a C23. Después, U7. Repite la Comprobación 2 en los puntos de medida **antes** de soldar U7.

### Etapa 4. Placa A

**Paso 4.8. La radio (U5) se suelda la primera, siempre antes que el ESP32.** Sus contactos quedan a 0,4 mm del borde de U4: después, el soldador no entra.

1. Pon estaño en **una sola** almohadilla de una esquina.
2. Coloca la radio con el conector de antena **hacia C8**. Funde ese estaño y centra los 16 contactos.
3. Suelda la esquina contraria. Mira otra vez con la lupa.
4. Suelda los demás, de uno en uno, con la punta fina y poco estaño.
5. Con el polímetro, comprueba que no hay corto entre contactos vecinos. Dos vecinos que son GND sí deben pitar.
6. Comprueba que cada señal llega a su agujero del ESP32, con la [tabla de pines](tabla-de-pines.md). **Es la última ocasión de corregirlo.**

**Paso 4.9. Piezas pequeñas.** R4, R7, R8, R9, R28 y R29; C5, C6, C8, C10, C11 y C14; Q5; y los electrolíticos C7, C9 y C13. **Comprobación 6.**

**Paso 4.10. El ESP32 (U4).**

1. Tiene que haber pasado ya sus pruebas, suelto y con el USB.
2. Quita el plástico negro de sus dos tiras de pines, sin doblarlos.
3. Mételo con la **antena hacia el borde de abajo**. Apóyalo en una tira de **0,8 mm** de grueso, para que quede a esa altura y paralelo a la placa.
4. Suelda dos esquinas opuestas y mira que está plano. Suelda el resto y saca la tira.

**Está bien si** hay 0,8 mm por los dos lados y el metal del USB no toca ninguna soldadura. **Error típico:** dejarlo más alto. Entonces la funda no entra.

**Paso 4.11. Pon ya la antena** en la Ra-02 (apartado 8.1). Se queda puesta. **Nunca se da corriente a la placa A sin antena.**

### Etapa 5. Cables

**Paso 4.12.** Quita los hilos provisionales y limpia sus agujeros con la malla. Los cables definitivos se sueldan en cinco momentos, que van dentro de los 32 pasos del apartado 11. La columna «Se suelda» de la [tabla de cables](#5-tabla-de-cables) dice el momento de cada punta. **Comprobaciones 7 y 8** con las dos placas unidas y abiertas como un libro.

### Etapa 6. Propulsor y alta tensión (siempre lo último)

<a id="paso-4-13"></a>

**Paso 4.13. Preparar J2, el conector del generador.** El generador se tiene que poder desenchufar sin soldar. Por eso su cable de 12 V (W42) y su masa (W43) llevan en medio un conector de dos polos. Se compra ya engastado y se corta por la mitad.

1. **Mide el macho** con el calibre. Tiene que ser de 8,0 × 5,1 × 3,9 mm como mucho. Si es más grande, no pasa por encima de la placa B: para y avisa. [PENDIENTE: medirlo; los distribuidores dan 8,0 × 4,25 × 3,2 mm]
2. **Marca los hilos antes de cortar.** Los dos son negros. Elige uno, míralo con el polímetro (pita de punta a punta) y ponle un anillo de termorretráctil **violeta** en cada extremo. Ese es **W42**. El otro es W43.
3. **Corta** 22 mm con la hembra y 45 mm con el macho, medidos desde la carcasa. El trozo de en medio sobra. Pela 3 mm.
4. **Junta las dos mitades un momento.** W42 pita con W42 y no con W43. Vuelve a separarlas.
5. **La hembra va a la placa B:** W42 en FB2.2 y W43 en C18.2 (momento 2). **El macho va al generador:** W42 en su entrada de +12 V y W43 en su masa (momento 1).
6. **Comprueba la hembra, sin batería:** el contacto de W42 pita con FB2.2 y no con GND. El de W43 pita con GND.

**¿Por qué la hembra en la placa?** Porque la placa es la que da corriente. La hembra no tiene metal a la vista, así que nada la puede cortocircuitar al rozarla.

El generador se mete en su caja con el resto de la alta tensión (pasos 6 a 13 del apartado 11). **J2 está desenchufado durante todo el montaje y cada vez que se carga un programa.** Mientras tanto, el macho lleva un capuchón: un trozo de termorretráctil sin encoger. **No hay corriente en ningún momento.**

<a id="paso-4-14"></a>

**Paso 4.14. Enchufar el generador: la última conexión.** Solo con el mentor delante, cuando todo lo demás ha pasado sus pruebas y **el programa definitivo ya está cargado**.

1. **Sin batería, sin USB y con el tapón quitado.** S1, en OFF.
2. Quita el capuchón y **enchufa: violeta con violeta**. Solo entra en una postura. Si no entra, no lo fuerces: dale la vuelta. Empuja hasta el fondo.
3. Tira un poco de las dos carcasas: no se tiene que soltar. Da **una vuelta de cinta Kapton** a la unión y dobla la punta, para poder quitarla.
4. Deja el conector **por fuera de la placa B**, encima de U7 y debajo de los LED, sin que sobresalga del borde de la tapa.
5. **Lo miran dos personas** y firman en la [lista final](#16-comprobacion-final-antes-del-lanzamiento). Cambia la etiqueta ([apartado 15](#esta-desenchufado)) y pon la funda.

**No se enciende.** Las pruebas con el generador están en [Ensayos del propulsor](montaje-y-pruebas.md#ensayos-del-propulsor-p2-a-p7).

**¿Hay que cambiar el programa después?** Se hace con el mentor: tapón quitado, S1 en OFF, varilla de descarga si se ha encendido el generador, batería fuera y funda fuera. Entonces **se desenchufa J2**, y ya se puede conectar el USB. No hay que soldar nada.

**Cómo se desenchufa.** Quita el Kapton y saca el conector unos 8 mm hacia fuera, hasta pasar el borde de la tapa. Coge las dos carcasas y tira en línea recta. Si la hembra asoma poco, tira de **sus dos hilos a la vez**, nunca de uno solo. Si no llegas con los dedos, usa pinzas de plástico. El fabricante lo ensaya con **30 usos**: apuntadlos y, si se afloja, se cambia por el de repuesto.

> **Lo que está calculado.** El conector queda a 35 mm de la pieza de alta tensión más cercana. A 20 g, él y sus cables tiran con unos 0,08 N, y Molex garantiza [1,8 N como mínimo para soltarlo tras 30 usos](https://extranet.mandieselturbo.com/electronics/datasheets/Molex/51021%20Series/PS-51021-009-001.pdf). El Kapton es una ayuda más. Las comprobaciones están en [`solucion-pcb-conector.csv`](../mecanica/render/informe/solucion-pcb-conector.csv).

<a id="dibujo-de-cableado"></a>

## Dibujo de cableado

La tabla de cables (apartado 5) dice **qué** se une con **qué**; el dibujo de cableado lo enseña **de un vistazo**. Cada módulo o grupo de piezas es un rectángulo con sus patillas **en el orden real**, y cada cable es una línea que va **de una patilla a otra**, sin empalmes a mitad de camino.

El dibujo no está hecho a mano: lo genera `tools/cableado.py` a partir del esquema (`hardware/redes_previstas.json`) y de la [tabla de cables](#5-tabla-de-cables). La lista de lo dibujado está en [`hardware/cableado.csv`](../hardware/cableado.csv). `tools/comprobar.py` comprueba que **cada línea dibujada es una conexión del esquema** y que **no falta ninguna conexión** entre módulos.

| Dibujo | Qué tiene | Para imprimir |
|---|---|---|
| [Todo el CanSat](img/cableado-cansat.png) ([SVG](img/cableado-cansat.svg)) | Las dos placas, los módulos sueltos y la zona de alta tensión: 112 cables y conexiones | A3 apaisado |
| [Alimentación](img/cableado-cansat-alimentacion.png) ([SVG](img/cableado-cansat-alimentacion.svg)) | Batería, protección, fusibles, 5 V, 12 V, interruptor y tapón | A4 apaisado |
| [Control y sensores](img/cableado-cansat-control.png) ([SVG](img/cableado-cansat-control.svg)) | ESP32, microSD, BME280, GPS, LED, zumbador e interruptor de radio | A4 apaisado |
| [Radio](img/cableado-cansat-radio.png) ([SVG](img/cableado-cansat-radio.svg)) | ESP32, Ra-02 y antena | A4 apaisado |
| [Alta tensión](img/cableado-cansat-alta-tension.png) ([SVG](img/cableado-cansat-alta-tension.svg)) | Corte del generador (Q1, Q2), generador, caja de alta tensión, propulsor y su medida (ADS1115) | A4 apaisado |
| [Estación de tierra](img/cableado-tierra.png) ([SVG](img/cableado-tierra.svg)) | ESP32, Ra-02 y conector de la Yagi: 12 cables y puentes | A4 apaisado |

Las cuatro hojas parciales tienen **los mismos cables y los mismos números** que el dibujo general; solo están más grandes. Cuando un cable sigue en otra hoja, acaba en una **flecha** con el texto de a dónde va (por ejemplo, «W14 mando Q1 HV_ARMAR»). Si se imprime en blanco y negro se pierden los colores: mejor imprimir en color, o usar el SVG en pantalla y ampliar.

![Dibujo de cableado de todo el CanSat](img/cableado-cansat.png)

### Cómo se lee

- **Color de la línea = red** (no el color del cable de verdad, que está en la tabla de cables):

  | Color en el dibujo | Red |
  |---|---|
  | negro | GND (masa) |
  | rojo | +5 V |
  | naranja | +3,3 V |
  | magenta | 12 V que va al generador (`+12V_HV`, `HV_IN`, `HV_IN_F`, `HV_MEDIO`) |
  | marrón | batería y su medida (`VBAT`, `BAT+`, `BAT-`, `BAT_PROT`, `BAT_MED`…) |
  | **violeta** | **alta tensión** (`HV_OUT`, `HV_S1`, `HV_S2`, `HILO`, `HV_DIV1`) |
  | otros colores (azules, verdes…) | señales: el nombre de la red va escrito sobre la línea |

- **Línea gruesa** = cable suelto. Su número **Wnn** es el de la [tabla de cables](#5-tabla-de-cables).
- **Línea fina** = **pista de la placa**: **Ann** en la placa A, **Bnn** en la placa B. Ya viene hecha: **no se suelda nada**. Sirve para buscar un fallo con el polímetro. **Mnn** = puente corto que sí se suelda, en el propio módulo (en el BME280, U6, une CSB con 3,3 V y SDO con GND).
- **Rectángulo de rayas** = grupo de piezas pequeñas que van juntas en una placa (por ejemplo «Filtro de la radio: C7 C8»). Debajo del título están las piezas que tiene. Si al lado de la red aparece una pieza entre paréntesis, como «+5V (C14)», el cable va a la red de esa pieza. **En la placa se suelda en el agujero que lleva su número**, no en la patilla.
- **Punto gordo** = ahí se separan dos cables que van soldados **a la misma patilla**. Donde dos líneas se cruzan **sin punto, NO están unidas**.
- Encima de cada rectángulo pone **dónde va**: «en la placa A», «en la placa B», «fuera de las placas» o «caja de alta tensión». «libre» = patilla sin conectar; «otra hoja» = esa patilla se usa, pero su cable está en otra hoja.
- **Zona de alta tensión**: el recuadro **violeta de rayas** con el rótulo «⚠ ZONA DE ALTA TENSIÓN (−6 a −8 kV)». Lo que hay dentro se conecta **lo último**, con el interruptor general S1 apagado y el tapón quitado (apartados 4.13, 4.14 y 10).
- **No se dibujan W47, W50 ni W51** (la malla de cobre del generador y las dos varillas de acero, unidas a GND) porque no son patillas del esquema. Están en la tabla de cables y en el apartado 10.

### Cómo se usa junto con los dibujos de las placas

Los dibujos de las placas (apartado 3) dicen **dónde** va cada pieza; el de cableado dice **a qué** se une cada patilla. Se usan así:

1. **Primero se sueldan las piezas** en su sitio con el [dibujo de la placa A](img/placa-A-componentes.png) o de la [placa B](img/placa-B-componentes.png) y el [Apéndice A](#apendice-a-posicion-de-cada-pieza-en-las-placas), siguiendo el orden del apartado 4.
2. Los **rectángulos de rayas** y las **líneas finas** ya están unidos por las pistas. En el dibujo de la placa, los puntos de color dicen a qué red va cada patilla.
3. Las **líneas gruesas** (Wnn) son los cables: se cortan, pelan y sueldan como dice el [apartado 2.6](#26-cable-y-fusibles), con la sección, el color y el momento de la tabla de cables.
4. Al acabar cada cable, se marca en una copia impresa del dibujo y se comprueba con el polímetro (apartado 6).
5. **Si falla una pista**, el dibujo dice qué dos patillas unía: se corta la pista mala y se unen con un cable.

**Está bien si** cada línea gruesa está tachada en la copia impresa y pita con el polímetro, y no pita con GND salvo las negras. **Error típico**: fiarse del color del dibujo para elegir el cable. El dibujo va por redes (rojo = 5 V); el cable de verdad, por la tabla (rojo = batería).

Si cambia el esquema o la tabla de cables, se vuelven a generar con `python tools/cableado.py`.

<a id="5-tabla-de-cables"></a>

## 5. Tabla de cables

Son **50 cables**: del W01 al W51 sin contar tres que no son de este tipo, y los dos puentes M01 y M02. Los otros tres también están en la tabla: W02 es la tira de níquel de la batería, y W44 y W49 son de alta tensión.

La tabla sale de la [tabla de pines, red a red](tabla-de-pines.md) y de los largos medidos **en el modelo 3D**. `tools/dibujos.py` comprueba que las patillas de cada fila están de verdad en la red indicada, y la escribe aquí y en [`hardware/tabla-de-cables.csv`](../hardware/tabla-de-cables.csv) (separador `;`). Se ve dibujada en el [dibujo de cableado](#dibujo-de-cableado), con los mismos números.

**Las columnas**

- **Largo:** lo que mide el cable en el modelo, de soldadura a soldadura. Es calculado: ninguno se ha montado.
- **Cortar a:** el largo más 5 mm, para pelar y meter las dos puntas. En W42 y W43 son dos trozos, el de la placa y el del generador: llevan más cable de sobra para poder sacar el conector.
- **Se suelda:** el momento de cada punta, primero la de la columna «De» y después la de la columna «A».

| Momento | Cuándo es | Pasos del apartado 11 |
|---|---|---|
| **1** | Antes de montar, con la pieza suelta | 1 a 14 |
| **2** | En la mesa, entre las placas y la tapa | 17 a 23 |
| **3** | En la mesa, con la microSD puesta | 24 |
| **4** | En la mesa, con las dos placas abiertas como un libro | 23 y 24 |
| **5** | Con todo montado y sin la funda | 25 |

**Convenio de colores** (del cable de verdad; el dibujo de cableado usa otros, por redes): rojo = batería, naranja = +5V, marrón = +3V3, violeta = 12 V al generador, **negro = GND (siempre)**; amarillo y verde = I2C y reloj; azul y blanco = otras señales; gris = medida. El kit de 30 AWG solo trae seis colores. Si falta uno, usa otro que **no sea negro** y ponle una etiqueta con su número.

**Sección.** El camino de la batería hasta el tapón (W01 y W03 a W07, hasta 1,85 A del fusible F1) va con **22 AWG (0,33 mm²)**. Los demás, con **30 AWG (0,05 mm²)**: por ellos pasa mucha menos corriente, y los de 26 AWG no caben. W42 y W43 son de **28 AWG**, porque es el cable que trae el conector J2.

**Los cables W09 a W17** unen las dos placas. Salen rectos y en orden, uno al lado de otro. Suéldalos por orden y no los cruces.

<!-- cables -->
| N.º | De | A | Red | Color | Sección | Largo (mm) | Cortar a (mm) | Se suelda | Nota |
|---|---|---|---|---|---|---:|---:|---|---|
| W01 | BT1.1 (contacto + de la tapita) | U1.1 (protección B+) | `BAT+` | rojo | 22 AWG | 69,5 | 75 | 5 · 5 | Del contacto de la tapita a la placa de protección; la celda NO se suelda. |
| W02 | BT1.2 (contacto - de la celda) | U1.2 (protección B-) | `BAT-` | (tira de níquel) | tira de níquel de 0,15 x 8 mm | a medida | — | 1 · 1 | No es un cable: es la cola de la propia tira de níquel, que se suelda a U1. |
| W03 | U1.3 (protección P+) | F1.1 (placa B) | `BAT_PROT` | rojo | 22 AWG | 48,7 | 54 | 5 · 4 | F1 es el fusible rearmable de 1,85 A. |
| W04 | U1.4 (protección P-) | C1.2 (placa B, GND) | `GND` | negro | 22 AWG | 48,0 | 53 | 5 · 4 | Aquí nace el GND de todo el CanSat. |
| W05 | F1.2 (placa B) | S1.1 (interruptor general) | `BAT_FUS` | rojo | 22 AWG | 10,4 | 16 | 2 · 2 | S1 va en la tapa superior. |
| W06 | S1.2 (interruptor general) | C1.1 (placa B) | `VBAT` | rojo | 22 AWG | 11,1 | 17 | 2 · 2 |  |
| W07 | C1.1 (placa B, VBAT) | J1.1 (tapón de armado) | `VBAT` | rojo | 22 AWG | 6,7 | 12 | 2 · 2 | J1 va en la tapa superior. |
| W08 | J1.2 (tapón de armado) | F2.1 (placa B) | `BAT_HV` | rojo | 30 AWG | 13,8 | 19 | 2 · 2 | Rama del propulsor: sin tapón no hay corriente. |
| W09 | C3.1 (placa B, +5V) | U4.15 (placa A, VIN) | `+5V` | naranja | 30 AWG | 32,2 | 38 | 4 · 4 |  |
| W10 | C3.2 (placa B, GND) | U4.14 (placa A, GND) | `GND` | negro | 30 AWG | 31,7 | 37 | 4 · 4 |  |
| W11 | U4.30 (placa A, 3V3) | C12.1 (placa B) | `+3V3` | marrón | 30 AWG | 31,7 | 37 | 4 · 4 | Alimenta ADS1115 y la referencia de 1,65 V. |
| W12 | U4.20 (placa A, GPIO21) | U7.4 (placa B, SDA) | `SDA` | amarillo | 30 AWG | 32,1 | 38 | 4 · 4 | I2C: no mas largo de lo necesario. |
| W13 | U4.17 (placa A, GPIO22) | U7.3 (placa B, SCL) | `SCL` | verde | 30 AWG | 31,8 | 37 | 4 · 4 |  |
| W14 | U4.8 (placa A, GPIO25) | R11.1 (placa B) | `HV_ARMAR` | azul | 30 AWG | 32,1 | 38 | 4 · 4 | Primera orden al transistor Q3/Q1. |
| W15 | U4.9 (placa A, GPIO26) | R14.1 (placa B) | `HV_DISPARO` | blanco | 30 AWG | 31,8 | 37 | 4 · 4 | Segunda orden al transistor Q4/Q2. |
| W16 | R1.2 (placa B) | U4.2 (placa A, GPIO36) | `BAT_MED` | azul | 30 AWG | 32,3 | 38 | 4 · 4 | Batería dividida entre 2. C5 está en la placa A. |
| W17 | R5.2 (placa B) | U4.3 (placa A, GPIO39) | `TAPON_MED` | azul | 30 AWG | 31,9 | 37 | 4 · 4 | Detecta el tapón puesto. C6 está en la placa A. |
| W18 | R3.2 (placa B) | D2.2 (LED rojo ARMADO, ánodo) | `LED_ARM` | rojo | 30 AWG | 7,5 | 13 | 2 · 2 | LED visible desde fuera. |
| W19 | D2.1 (LED rojo, cátodo) | C1.2 (placa B, GND) | `GND` | negro | 30 AWG | 8,4 | 14 | 2 · 2 |  |
| W20 | R21.2 (placa B) | D3.2 (LED ambar GENERADOR, ánodo) | `LED_HV` | naranja | 30 AWG | 4,8 | 10 | 2 · 2 |  |
| W21 | D3.1 (LED ambar, cátodo) | C2.2 (placa B, GND) | `GND` | negro | 30 AWG | 6,1 | 12 | 2 · 2 |  |
| W22 | R28.2 (placa A) | D10.2 (LED verde estado, ánodo) | `LED_A` | verde | 30 AWG | 3,6 | 9 | 2 · 2 |  |
| W23 | D10.1 (LED verde, cátodo) | U4.14 (placa A, GND) | `GND` | negro | 30 AWG | 6,0 | 11 | 2 · 2 |  |
| W24 | C13.1 (placa A, +5V) | BZ1.1 (zumbador +) | `+5V` | naranja | 30 AWG | 8,7 | 14 | 2 · 2 | Zumbador ACTIVO de 5 V. |
| W25 | Q5.1 (placa A, colector) | BZ1.2 (zumbador -) | `BZ_C` | blanco | 30 AWG | 3,1 | 9 | 2 · 2 |  |
| W26 | U4.10 (placa A, GPIO27) | S2.1 (interruptor de radio) | `RADIO_ACTIVA` | azul | 30 AWG | 18,6 | 24 | 4 · 2 | S2 va en la tapa superior. |
| W27 | S2.2 (interruptor de radio) | U4.14 (placa A, GND) | `GND` | negro | 30 AWG | 15,8 | 21 | 2 · 4 |  |
| W28 | C13.1 (placa A, +5V) | U9.1 (GPS VCC) | `+5V` | naranja | 30 AWG | 20,6 | 26 | 4 · 2 | El BN-220 trae su propio cable: se corta a este largo. |
| W29 | C13.2 (placa A, GND) | U9.2 (GPS GND) | `GND` | negro | 30 AWG | 21,2 | 27 | 4 · 2 |  |
| W30 | U4.25 (placa A, GPIO16) | U9.3 (GPS TX) | `GPS_TX` | verde | 30 AWG | 19,1 | 25 | 4 · 2 | TX del GPS al RX del ESP32. |
| W31 | U4.24 (placa A, GPIO17) | U9.4 (GPS RX) | `GPS_RX` | azul | 30 AWG | 17,3 | 23 | 4 · 2 |  |
| W32 | C11.1 (placa A, +3V3) | U6.1 (BME280 VCC) | `+3V3` | marrón | 30 AWG | 38,2 | 44 | 4 · 5 | El puente M01 lleva los 3,3 V a CSB. |
| W33 | C11.2 (placa A, GND) | U6.2 (BME280 GND) | `GND` | negro | 30 AWG | 33,9 | 39 | 4 · 5 | El puente M02 lleva GND a SDO (dirección 0x76). |
| W34 | R8.2 (placa A, SCL) | U6.3 (BME280 SCL) | `SCL` | verde | 30 AWG | 28,8 | 34 | 4 · 5 |  |
| W35 | R7.2 (placa A, SDA) | U6.4 (BME280 SDA) | `SDA` | amarillo | 30 AWG | 28,7 | 34 | 4 · 5 |  |
| W36 | C9.1 (placa A, +3V3) | U8.1 (microSD 3V) | `+3V3` | marrón | 30 AWG | 29,8 | 35 | 4 · 3 |  |
| W37 | C9.2 (placa A, GND) | U8.2 (microSD GND) | `GND` | negro | 30 AWG | 28,5 | 34 | 4 · 3 |  |
| W38 | U4.11 (placa A, GPIO14) | U8.3 (microSD SCK) | `SD_SCK` | verde | 30 AWG | 24,2 | 30 | 4 · 3 |  |
| W39 | U4.5 (placa A, GPIO35) | U8.4 (microSD MISO) | `SD_MISO` | amarillo | 30 AWG | 21,4 | 27 | 4 · 3 | R9 (10 k a 3V3) está en la placa A. |
| W40 | U4.13 (placa A, GPIO13) | U8.5 (microSD MOSI) | `SD_MOSI` | azul | 30 AWG | 17,1 | 23 | 4 · 3 |  |
| W41 | U4.28 (placa A, GPIO15) | U8.6 (microSD CS) | `SD_CS` | blanco | 30 AWG | 15,8 | 21 | 4 · 3 |  |
| W42 | FB2.2 (placa B) | U10.1 (generador, +12V) | `HV_IN_F` | violeta | 28 AWG | 43,2 | 22 + 45 | 2 · 1 | El hilo es negro: se marca con termorretráctil violeta. Lleva en medio el conector J2: la mitad con la hembra se suelda a la placa y la mitad con el macho, al generador. Se ENCHUFA lo último, con el mentor (paso 4.14). |
| W43 | C18.2 (placa B, GND) | U10.2 (generador, GND) | `GND` | negro | 28 AWG | 48,0 | 22 + 45 | 2 · 1 | Va con W42 en el mismo conector J2, con las mismas dos mitades. |
| W44 | R35.2 (caja de alta tensión) | X1.1 (hilo) | `HILO` | (cable de alta tensión) | cable de al menos 15 kV + funda | a medida | — | 1 · 1 | A medida. Baja recto por el separador y se ENCHUFA al hilo con un pin torneado. Doble aislamiento. |
| W45 | R31.2 (caja de alta tensión) | R32.1 (placa B) | `VDIV` | gris | 30 AWG | 25,5 | 31 | 1 · 5 | Aquí la tensión ya es de ~1,65 V (divisor de 20.001). La única R de alta tensión del tramo es R31. |
| W46 | X1.2 (anillo) | R20.1 (placa B) | `ANILLO` | marrón | 30 AWG | 12,9 | 18 | 1 · 2 | Son dos trozos: uno sube del anillo por su canal y el otro sale de la placa B. Se empalman junto a la varilla de -y. El largo es el del trozo de la placa. |
| W47 | malla de cobre de U10 (apantallado) | C18.2 (placa B, GND) | `GND` | negro | 30 AWG | 25,2 | 31 | 1 · 5 | El apantallado se une a GND en UN SOLO punto, sin tocar el cable de -HV. |
| W48 | AE1.1 (antena, hilo flexible) | U5.9 (placa A, conector IPEX de la Ra-02) | `ANT` | (latiguillo de la antena) | coaxial de 1,13 mm | 34,3 | 50 | 1 · 1 | Se corta a unos 50 mm. El hilo de 165 mm se suelda al alma, donde acaba la malla (apartado 8.1). NUNCA encender la radio sin ella. |
| W49 | U10.3 (generador, salida −HV) | R33.1 (caja de alta tensión) | `HV_OUT` | (cable de alta tensión) | cable de al menos 15 kV + funda | a medida | — | 1 · 1 | A medida. Dentro de la caja de alta tensión: es el propio cable de salida del generador, recortado. |
| W50 | varilla de acero del lado de la placa B (MASA-y) | C2.2 (placa B, GND) | `GND` | negro | 30 AWG | 10,8 | 16 | 5 · 2 | Terminal de anillo M3 soldado. Va en la tuerca de en medio, SIN fijador de roscas. |
| W51 | varilla de acero del lado de la placa A (MASA+y) | C7.2 (placa A, GND) | `GND` | negro | 30 AWG | 10,0 | 15 | 5 · 2 | Terminal de anillo M3 soldado. Va en la tuerca de en medio, SIN fijador de roscas. |
| M01 | U6.5 (BME280 CSB) | U6.1 (BME280 VCC) | `+3V3` | marrón | 30 AWG | 12,7 | 18 | 1 · 1 | Puente en el propio módulo. |
| M02 | U6.6 (BME280 SDO) | U6.2 (BME280 GND) | `GND` | negro | 30 AWG | 11,8 | 17 | 1 · 1 | Puente en el propio módulo: dirección 0x76. |
<!-- fin cables -->

**Antes de dar un cable por bueno**: con el polímetro en continuidad, un extremo en cada punta: **tiene que pitar**. Después, un extremo en el cable y el otro en GND: **no debe pitar** (salvo los cables de GND).

**Error típico**: soldar el cable en el agujero de al lado. Los agujeros están juntos y llevan el número escrito: léelo antes de cada soldadura.

<a id="6-comprobaciones-con-el-polimetro"></a>

## 6. Comprobaciones con el polímetro

Los valores se han calculado con el [esquema](../hardware/cansat.pdf) y la [tabla de pines](tabla-de-pines.md). El polímetro tiene su propia resistencia (unos 10 MΩ): mide **un 0,5 % menos** en los divisores de 100 kΩ. Con ±1 % de tolerancia en la lectura es suficiente.

**Cómo se mide.** Punta negra en GND (por ejemplo, la patilla 14 del ESP32 o el pad P− de U1). Punta roja en el punto que se quiere medir.

### Comprobación 1. Sin pilas: continuidad

Polímetro en modo de pitido. **Sin batería y sin USB.**

| Entre | Debe |
|---|---|
| C1.2, C3.2, U2.2 y el agujero 04 (placa B); U4.14, U4.29 y C7.2 (placa A) | **Pitar** entre sí los de la misma placa: todo es GND. Con W10 soldado, también los de una placa con los de la otra |
| S1.1 y S1.2 con S1 en ON | Pitar (y no pitar en OFF) |
| J1.1 y J1.2 con el tapón puesto | Pitar (y no pitar sin él) |
| F1.1 y F1.2, F2.1 y F2.2, FB1.1 y FB1.2, FB2.1 y FB2.2 | Pitar |
| Cada cable de la tabla de cables | Pitar |

**Error típico:** darlo por bueno sin mirar S1 y J1 en las dos posiciones.

### Comprobación 2. Sin pilas: no hay corto

Polímetro en **resistencia** (no en pitido). Punta negra en GND. Mide cada punto cuando estén soldadas sus piezas y **antes de soldar U7 y U4**:

| Punto (punta roja) | Valor esperado | Cómo sale |
|---|---|---|
| VBAT (C1.1), sin R1 y R2 | **Más de 100 kΩ** y subiendo | Solo condensadores y la entrada de U2 |
| VBAT, con R1 y R2, tapón quitado | ≈ 200 kΩ (sube despacio al cargarse C1) | R1 + R2 |
| VBAT, tapón puesto | ≈ 100 kΩ | R1 + R2 en paralelo con R5 + R6 |
| BAT_HV (F2.1) | ≈ 200 kΩ | R5 + R6 |
| +5V (C3.1) | **Más de 100 kΩ** y subiendo | Solo condensadores |
| +12V_HV (C16.1) | **Más de 100 kΩ** y subiendo | Solo condensadores y transistores cerrados |
| +3V3 (placa B sola, C12.1) | **2,0 kΩ** | R23 + R24 |
| VBIAS (C19.1) | **≈ 1 kΩ** | R24 |
| HV_IN (FB2.1) | **≈ 9,2 kΩ** | R22 (10 k) en paralelo con R16 + R17 (122 k) |
| HV_IN_MED (C24.1) | **≈ 18,3 kΩ** | R17 (22 k) en paralelo con R16 + 10 k |
| VDIV (R32.1) respecto a VBIAS | **100 kΩ** (±0,1 %) | R32 |
| ANILLO (R20.1) respecto a VBIAS | **≈ 1 kΩ** | R20 |

Los elevadores U2 y U3 pueden bajar la lectura de VBAT, +5V y +12V. [PENDIENTE: medir los dos módulos sueltos y apuntar su valor]

**Si algún punto marca menos de 100 Ω, hay un corto**: busca con la lupa puentes de estaño entre dos anillos vecinos y quítalos con la malla. **No pongas la batería.**

### Comprobación 3. Con batería: 5 V

Conecta la batería por medio de U1 (apartado 7). S1 en ON, o su puente provisional. **Tapón quitado.** Sin el ESP32: la placa B va sola.

| Qué | Entre | Esperado |
|---|---|---|
| Batería sola | BT1+ y BT− | Entre 3,3 y 4,2 V (4,2 V cargada). Si es menos de 3,3 V, **carga antes** |
| Salida protegida | U1.3 (P+) y U1.4 (P−) | Lo mismo que la batería (±0,05 V) |
| VBAT con S1 en ON | C1.1 y GND | Lo mismo que la batería. Con S1 en OFF: **0 V** |
| Salida del elevador | U2.3 y GND | **5,0 V** (hasta ±5 %, est.) |
| +5V tras el diodo D1 | C3.1 y GND | **4,6 a 5,1 V**: el 1N5817 (D1) quita unas décimas (est.) |

**Si no sale:** apaga, quita la batería y vuelve a la Comprobación 1. **Error típico:** S1 en OFF, D1 al revés, o la batería conectada sin U1.

### Comprobación 4. Con batería: 12 V

| Qué | Tapón | Esperado |
|---|---|---|
| BAT_HV (F2.1) | quitado | **0 V** y LED rojo D2 apagado |
| BAT_HV | puesto | Lo mismo que VBAT y **LED rojo D2 encendido** |
| BAT_HV_L (C15.1) | puesto | VBAT (menos unas centésimas por F2) |
| +12V_HV (C16.1) | puesto | **12 V** (11,5 a 12,5, est.). U3 no se ajusta |
| HV_IN (FB2.1), desde el paso 4.6 | puesto, sin ESP32 | **0 V** (menos de 2 V) y **LED ámbar D3 apagado** |

En la mesa aún no están los LED: se miran cuando estén soldados W18 a W21. El nodo **HV_MEDIO** (entre Q1 y Q2) **no se mide**: queda flotando cuando los dos transistores están cerrados y el polímetro daría un valor sin sentido.

**Error típico:** medir con el generador conectado. **Aquí no hay generador.**

### Comprobación 5. Vigilancia

| Qué | Esperado |
|---|---|
| BAT_MED (R1.2) | **VBAT / 2**: 2,10 V con 4,2 V, 1,85 V con 3,7 V, 1,65 V con 3,3 V (±0,03 V). Es lo que lee GPIO36 |
| TAPON_MED (R5.2) con tapón | **VBAT / 2** (igual que arriba) |
| TAPON_MED sin tapón | **0 V** |

### Comprobación 6. Placa A, antes de soldar el ESP32

Sin batería y con la placa A sola: **más de 100 kΩ** y subiendo entre +3V3 (C7.1) y GND, y entre +5V (C13.1) y GND. La Ra-02 puede bajar la lectura de +3V3 [PENDIENTE: medirla suelta]. No debe pitar nada entre +5V, +3V3 y GND.

### Comprobación 7. Las dos placas unidas, **sin USB** (batería + S1)

Con el ESP32 soldado, la **antena puesta** y los cables W09 a W17 soldados:

| Qué | Esperado |
|---|---|
| +3V3 (U4.30) | **3,3 V** (3,2 a 3,4) |
| RADIO_ACTIVA (U4.10) | **0 V** con S2 cerrado (puede emitir); **3,3 V** con S2 abierto |
| VBIAS (C19.1) | **la mitad de +3V3**: 1,65 V (±0,01 V) |

### Comprobación 8. Medida: ADS1115

Con U7 soldado, +3V3 puesto y **sin generador**: AIN0 (U7.7), AIN1 (U7.8) y A3 (U7.10) valen **1,65 V**; A2 (HV_IN_MED, U7.9) vale **0 V**. Lo que mide el ADS1115 se prueba con los programas `01` y `03` de [pruebas módulo a módulo](montaje-y-pruebas.md#pruebas-modulo-a-modulo); las constantes de medida se ajustan en [calibración](montaje-y-pruebas.md#calibracion).

**Error típico:** olvidar que el ADS1115 mide las entradas respecto a GND y esperar 0 V en vez de 1,65 V.

### Comprobación 9. Masa de las varillas y alta tensión, **sin batería**

| Entre | Esperado |
|---|---|
| Cada varilla de acero y GND, con W50 y W51 puestos | **Menos de 1 Ω** |
| Cada tuerca de ojo y GND, con el fijador ya seco | **Menos de 1 Ω** |
| HV_OUT (W49) y HILO (W44), antes de cerrar la caja | **990 kΩ** (±5 %): R33, R34 y R35 en serie |
| HILO y ANILLO | **OL** (no pita) |
| HILO y GND | **OL**: hay 2 GΩ de por medio (R30 y R31) |

<a id="7-bateria-proteccion-fusibles-interruptores-y-tapon"></a>

## 7. Batería, protección, fusibles, interruptores y tapón

**Qué se hace.** El camino de la corriente es:

`Batería 18650 (BT1) → placa de protección (U1) → fusible F1 (1,85 A) → interruptor general S1 → VBAT` (y de ahí, dos ramas):
- **Electrónica:** elevador de 5 V → 5 V → regulador del ESP32 → 3,3 V.
- **Propulsor:** `tapón J1 → fusible F2 (0,5 A) → elevador de 12 V → dos transistores en serie → generador`.

**Reglas de la batería 18650 (R3, seguridad)**

1. **No se cortocircuita.** Los extremos se tapan con cinta al guardarla y se transporta en una caja aislante.
2. **No se suelda directamente sobre la celda.** El calor la daña. El contacto positivo es una **lámina** (Keystone 209) en la tapita. El negativo es una **tira de níquel** en el fondo del hueco, que se suelda a U1 **sin la celda puesta** (es el W02).
3. La celda es **sin protección incorporada**: la protección es U1. Sin U1, no se conecta.
4. **Se carga fuera del CanSat**, con un cargador de Li-ion de 4,2 V (el de la lista de materiales) y **vigilada**, nunca de noche ni sin alguien en la sala.
5. **Última cosa que se conecta** de la electrónica de bajo voltaje. **Primera cosa que se desconecta.**
6. Batería caliente, hinchada o con olor: se desconecta y se lleva a un recipiente no inflamable (arena), fuera del alcance de la gente (esto también está en [seguridad](montaje-y-pruebas.md#seguridad-de-alta-tension)).

**Placa de protección (U1)**: cuatro pads. B+ al contacto de la tapita (W01), B− a la tira de níquel (W02), P+ a F1 (W03) y P− a GND (W04). Se sueldan los cables a los pads **rápido** (menos de 3 s por pad) y sin tocar el chip.

**Fusibles F1 y F2**: son rearmables (Bourns MF-R185 y MF-R050): si saltan, se enfrían y vuelven a conducir. **Si saltan, no «apañes»: busca el motivo.**

**Interruptores S1 (general, R5) y S2 (radio, R11)**: son deslizantes de 3 patillas; el esquema usa solo dos: la **central y una de los extremos**. Con el polímetro en pitido, desliza y marca cuál extremo da continuidad en cada posición. S1 en ON = corriente. S2 **cerrado = radio permitida** (RADIO_ACTIVA a GND); abierto, la radio no emite.

**Tapón de armado J1**: cabecera de 2 pines con puente. **Puesto = el propulsor puede recibir corriente** y se enciende el LED rojo D2 (sin depender del programa). **Quitado = el generador no tiene corriente aunque falle el programa.** Tiene que ser **fácil de quitar y de ver** y accesible desde fuera.

**Está bien si:** con S1 en OFF no hay tensión en ningún punto; con el tapón quitado, BAT_HV, +12V_HV y HV_IN valen 0 V; con el tapón puesto, el LED rojo luce.

**Error típico:** la batería al revés (el polímetro marca negativo) o un fusible puesto en el sitio del otro.

<a id="8-antenas"></a>

## 8. Antenas

### 8.1. Antena del CanSat (AE1)

![Antena del CanSat](img/antena-cansat.png)

- La antena es un **hilo flexible de 165 mm**, sujeto a una cuerda del paracaídas. Se une a la radio (U5) con un **latiguillo**: un cable coaxial muy fino con un conector que entra a presión en la Ra-02. En la tabla de cables es el W48.
- **λ = 299.792.458 / 433,5 MHz = 691,6 mm**; un cuarto de onda son **172,9 mm**. Los 165 mm son un 95 % (los hilos reales se acortan un poco; el valor 165 mm es el de la especificación, la reducción es nuestra explicación).
- Si la organización asigna otra frecuencia (P10), se recalcula con la misma fórmula.

**Qué se hace.**

1. Corta el latiguillo a unos **50 mm desde el conector pequeño** (U.FL). El conector grande (SMA) no se usa.
2. Pela la punta: quita 8 mm de funda, corta la malla y deja 4 mm de alma al aire. **La malla no puede tocar el alma.** Mira con el polímetro que no pitan entre sí.
3. Suelda el hilo de la antena **al alma**. Tapa la unión con termorretráctil. La malla queda sin conectar en esa punta.
4. Corta el hilo a **165 mm, medidos desde donde acaba la malla**.
5. Encaja el conector en la Ra-02 apretando recto con el dedo: hace «clic». Aguanta pocas puestas: no lo quites sin motivo.

**Está bien si** el hilo mide 165 mm desde donde acaba la malla hasta la punta, y el conector no se suelta al moverlo con suavidad. **Error típico:** **encender la radio sin antena**. Nunca se enciende la Ra-02 sin antena: se estropea.

### 8.2. Yagi de tres elementos (estación de tierra)

![Yagi de 3 elementos](img/yagi.png)

**Origen del diseño.** Las medidas son las fracciones de la longitud de onda **L** de la **Tabla 1 de la NBS Technical Note 688, «Yagi Antenna Design», P. P. Viezbicke (1976)** ([nist.gov](https://www.nist.gov/publications/yagi-antenna-design)), para una Yagi de **0,4 L** de largo (3 elementos): reflector **0,482 L**, director **0,424 L**, reflector a **0,2 L** del dipolo, director a **0,2 L**, elementos de diámetro 0,0085 L, ganancia de **7,1 dB** sobre un dipolo. El informe da solo los elementos parásitos; **el dipolo (0,473 L) lo estimamos nosotros** (valor habitual de un dipolo de media onda con extremos; no sale de esa tabla).

| Elemento | Fracción de L | Longitud (L = 691,6 mm) |
|---|---|---|
| Reflector | 0,482 | **333 mm** (est.) |
| Dipolo (alimentado) | 0,473 | **327 mm** (est.) |
| Director | 0,424 | **293 mm** (est.) |
| Reflector ↔ dipolo | 0,2 | **138 mm** |
| Dipolo ↔ director | 0,2 | **138 mm** |
| Largo total | 0,4 | 277 mm; el brazo de la lista de materiales es de unos 400 mm |

El diámetro de la tabla es 0,0085 L = 5,9 mm; la lista de materiales prevé 4 a 6 mm. **Con el diámetro, la fijación al brazo y el tipo de dipolo, las medidas se mueven unos milímetros: hay que ajustar midiendo.** Cortad los elementos unos milímetros largos y recortad poco a poco.

**Lo que NO sabemos (PENDIENTE):**
- **La adaptación a 50 Ω.** El informe de la NBS no da la impedancia. Según el material de la Universidad de Bucknell (ECEG 497, 2019), las Yagi con dipolo sencillo suelen dar unos 15-25 Ω, así que **no esperéis una buena adaptación sin un sistema de adaptación** (dipolo plegado, balun...). Se decide con el mentor.
- **Cómo medir el ajuste**: con un medidor de ROE o un analizador (no están en la lista) o con una prueba de alcance (ver nota del programa `06` en [pruebas módulo a módulo](montaje-y-pruebas.md#pruebas-modulo-a-modulo)).
- **La ganancia real**: la especificación y el firmware (`config.h`) suponen unos 5-6 dB (est.) y por eso la potencia de tierra baja a **2 dBm** (el CanSat emite **8 dBm**, 6,3 mW) para no pasar de 10 mW p.r.a. El informe da 7,1 dB sobre un dipolo (de un diseño ideal): hasta medir, se mantienen los valores del firmware.

**Cable.** Coaxial de 50 Ω (RG-316; vale RG-174) con SMA macho. **Sin el cable conectado a la antena, la radio no se enciende.**

**Está bien si** las tres medidas coinciden con la tabla (±1 mm) y los elementos quedan paralelos y perpendiculares al brazo. **Error típico:** medir desde el borde del tubo y no desde el centro.

<a id="9-propulsor-anillo-e-hilo"></a>

## 9. Propulsor, anillo e hilo

> **Sin alta tensión en ningún paso de este apartado.** El generador está desconectado y guardado aparte. Para el protocolo de la alta tensión, mira [seguridad](montaje-y-pruebas.md#seguridad-de-alta-tension).

![Propulsor: hilo y anillo](img/propulsor-detalle.png)

**Datos de la especificación**

| Dato | Valor |
|---|---|
| Hilo emisor | Nicrom (Ni80Cr20) **desnudo** de **0,05 mm** (no esmaltado), en **hexágono de unos 126 mm** de perímetro (lado 21 mm, radio 21 mm) |
| Anillo (colector) | **45 mm** de diámetro, de **tubo de aluminio de 4 mm** de diámetro exterior, **sin aristas**, a masa |
| Separación hilo-anillo | **12 mm** al empezar. Se regula de **8 a 12 mm** con cuatro varillas de nailon |
| Espacio libre sobre el hilo | **20 mm como mínimo** hasta el separador |
| Posición | Anillo abajo, a 8 mm del suelo del conducto; el hilo, por encima |

**¿Por qué 12 mm es el máximo?** El conducto mide 40 mm por dentro y el anillo está a 8 mm:

- Con 12 mm: 40 − 8 − 12 = **20 mm libres**. Cumple.
- Con 14 mm: 40 − 8 − 14 = **18 mm libres**. No cumple.

Si el ensayo P3 pide más de 12 mm, hay que imprimir otra base del conducto, con el anillo a 6 mm. Es una sola pieza y no cambia la electrónica.

### Paso 9.1. Anillo

**Qué se hace.** Dobla el tubo de aluminio de 4 mm en círculo de 45 mm (usa un cilindro de ese diámetro como molde) **sin aplastarlo**. Une los extremos y lima las rebabas. Hacen falta unos 141 mm de tubo. Pasa un trapo por la superficie para quitar el polvo. Une al anillo **el primer trozo de W46** antes de montarlo: dentro del conducto ya no llega el soldador. El aluminio casi no admite el estaño normal: [PENDIENTE: decidir si se aprieta con un tornillo sin aristas o se usa estaño para aluminio].

**Está bien si** el anillo es redondo, **sin aristas ni puntas** (las aristas favorecen las chispas), mide 45 mm medidos al centro del tubo y W46 da **menos de 1 Ω** con el anillo. **Error típico:** doblar el tubo con un ángulo y que se aplaste: ahí saltará la chispa.

### Paso 9.2. Soporte del hilo

Es una pieza impresa con **seis clavijas**, en un hexágono de 21 mm de lado, y una columnita con un **enchufe torneado** hembra. Va en **cuatro varillas M3 de nailon**, con tuercas de nailon por arriba y por abajo: girándolas, sube o baja. El cable de alta tensión (W44) acaba en un pin que entra en ese enchufe al cerrar el CanSat.

### Paso 9.3. Tensar el hilo (fuera del conducto)

**Qué se hace (propuesta, a probar).**

1. Corta unos 150 mm de nicrom: 126 del hexágono y el resto para las puntas.
2. Pásalo por las seis clavijas. No lo dobles ni lo pellizques: se rompe con facilidad.
3. Lleva los dos extremos al enchufe. El nicrom casi no admite el estaño con fundente normal. Por eso se **sujeta apretado** al terminal y después se suelda encima, para que no se mueva. **[PENDIENTE: probar esta unión en la mesa y que el mentor la dé por buena]**
4. Tensa hasta que no cuelgue, **sin estirar el hilo**. Uno flojo vibra y se acerca al anillo; uno demasiado tenso se rompe. **[PENDIENTE: medir la tensión correcta]**
5. Cubre las puntas y el nudo: una punta al aire también hace efecto corona.

**Está bien si** el hilo forma un hexágono tenso en un solo plano, sin nudos que sobresalgan, no toca nada más que las clavijas y da **continuidad con el enchufe**.

### Paso 9.4. Separación inicial de 12 mm

**Qué se hace.** Con una galga de 12 mm (un trozo de plástico cortado a esa medida y comprobado con el calibre) entre hilo y anillo, gira las tuercas de nailon. Repite la medida en tres puntos (cada 120°).

**Está bien si** la galga entra justa en los tres puntos y el hilo no se mueve al sacarla.

**Error típico:** medir con el hilo flojo. La separación definitiva se decide en el ensayo P3 (acercar hasta que salte la chispa y alejar un 25 %), siempre con el mentor.

### Paso 9.5. Comprobar con el polímetro (sin generador)

- **HILO ↔ ANILLO:** sin pitido y **OL** (no hay corto).
- **ANILLO ↔ GND**, con W46 ya soldado a la placa B: entre **1 y 2 kΩ** (R20 en serie con R24; el resto del circuito queda en paralelo y baja la lectura).
- **ANILLO ↔ VBIAS:** **1 kΩ o algo menos** (R20).

**Está bien si** salen valores de ese orden y no 0 Ω ni OL. Son lecturas sin alimentación: no esperes la cifra exacta. **Error típico:** hilo y anillo en contacto (pitido): hay que separar y repetir.

<a id="10-apantallado-y-aislamiento-de-la-alta-tension"></a>

## 10. Apantallado y aislamiento de la alta tensión

**Qué manda el esquema** (hoja 4, «Alta tensión y medida»): **20 mm de aire o 3 mm de PLA macizo** hasta cualquier otra pieza; cable con **doble aislamiento**; el **apantallado de cobre del generador se une a GND en un solo punto**, aislado del cable de −HV.

| Elemento | Cómo |
|---|---|
| **Caja de alta tensión** | Forma parte del **núcleo**, con paredes de **3 mm de PLA macizo** y su propia tapa. Dentro va el generador (42 × 25 × 21 mm) **de pie**. R30 y R31 van en un canal aparte, con pared de 3 mm; R33, R34 y R35, por debajo (**3 × 330 kΩ VR37 = 990 kΩ** en serie: limitan la corriente si salta una chispa) |
| **Separador** | Es el techo del conducto. **3 mm de PLA macizo.** Se pega al núcleo con un cordón de **silicona neutra**, que también tapa la junta por donde podría colarse una chispa |
| **Varillas de acero** | Son metal y pasan cerca del hilo. Por eso van **unidas a GND** con W50 y W51, y en el conducto las cubren dos **columnas de PLA** de la base. Por encima del separador llevan **termorretráctil fino**: pasan a 1 mm de algunas patillas de la placa B |
| **Cinta de cobre** | Envuelve el generador. **Un solo cable de masa**, soldado a la cinta (W47), a GND de la placa B. **No cierres la cinta en una espira** y no la unas a nada más |
| **Cinta Kapton** | Entre la cinta de cobre y todo lo demás, y donde dos metales podrían tocarse. Resiste el calor de soldar |
| **Cable de alta tensión** | Aislamiento de **15 kV o más** más una funda (silicona o termorretráctil gordo). Solo en W44 y W49 |
| **Paso por el separador** | W44 baja recto por su agujero y se enchufa al hilo. W46, el del anillo, sube por **otro** canal, junto a la varilla del lado de la placa B |

**Está bien si** las paredes se ven macizas al trasluz, el cable no hace curvas cerradas y, **con la regla**, hay 20 mm de aire o 3 mm de PLA. En el modelo 3D, lo más justo son 3,0 mm de PLA. **Error típico:** imprimir el núcleo con relleno del 20 %: con huecos, los 3 mm no aíslan. Va al **100 %**.

**Lo que no se hace:** abrir o modificar el generador; **puentear** el tapón o los transistores; dejar cables de 12 V sueltos y sin aislar cerca de la alta tensión.

<a id="11-piezas-impresas-y-montaje-en-el-cuerpo"></a>

## 11. Piezas impresas y montaje en el cuerpo

> **Las piezas están diseñadas, pero no impresas.** El diseño es la versión 4 (v4), en Onshape y en [`mecanica/README.md`](../mecanica/README.md). **No se imprime nada hasta medir los componentes** y hacer la prueba de carril: la ranura del núcleo depende del grosor de las placas.

![Despiece](img/despiece.jpg)

<a id="111-lista-de-piezas-a-diseñar"></a>

### 11.1. Las ocho piezas impresas

| Pieza | Para qué sirve | Impresión |
|---|---|---|
| **Funda** (cuerpo) | Cierra el CanSat. Ø exterior 66 mm, interior 63,6 mm. Entra desde arriba, como una camisa | Pared de 1,2 mm |
| **Tapa superior** | Lleva S1, S2, J1, los tres LED, el zumbador, el GPS y la microSD. Sujeta las placas por arriba | Normal |
| **Tapita de la celda** | Tapa la batería y lleva su contacto positivo. Dos tornillos M3 × 8 | Normal |
| **Base del conducto** | Rejilla, salidas de aire en laberinto, soporte del anillo y columnas que aíslan las varillas | **Maciza, 100 %** |
| **Soporte del hilo** | Seis clavijas y el enchufe de alta tensión | Normal |
| **Separador** | Techo del conducto, de 3 mm | **Macizo, 100 %** |
| **Núcleo** | Caja de alta tensión, cuna de la batería, carriles de las placas y sitio de U1 y del BME280 | **Macizo, 100 %** |
| **Tapa de la caja** | Cierra la caja de alta tensión | **Maciza, 100 %** |

**Antes de las piezas buenas**, imprime tres pruebas pequeñas, con los mismos ajustes que llevarán las piezas:

1. **La [prueba de carril](../mecanica/render/v4-pcb/prueba-de-carril.stl):** una rebanada de 6 mm del núcleo. Tarda una media hora (calculado). Está bien si entra el mango liso de una broca de **1,2 mm** y no entra el de **1,6**. Si no entra el de 1,2, **no imprimas el núcleo** ([qué hacer](../mecanica/render/informe/solucion-pcb.md#la-prueba-de-carril-antes-de-imprimir-el-núcleo)).
2. **Un anillo de funda** con un disco dentro.
3. **Una pared de 3 mm maciza,** para cortarla y ver que no tiene huecos.

**Por dónde va el tirón del paracaídas.** Paracaídas → brida en V → dos tuercas de ojo → dos varillas de acero → dos tuercas hundidas en la base. El plástico queda apretado entre tuercas: no cuelga de una capa impresa.

![Corte por las dos varillas](img/corte-varillas.jpg)

### 11.2. Los 32 pasos de montaje

El orden está comprobado en el modelo 3D: en los 32 pasos la pieza entra, y el soldador llega a todas las soldaduras ([tabla](../mecanica/render/informe/solucion-pcb-montaje.csv)). **Falta hacerlo con piezas de verdad.** Haced antes un ensayo **en seco**, sin pegamento, sin silicona y sin soldar.

**Bloque 1. El conducto**

| Paso | Pieza | Cómo | Está bien si |
|---:|---|---|---|
| 1 | Base del conducto | Boca arriba, sobre la mesa | Es maciza y la rejilla está limpia |
| 2 | Anillo | Con W46 ya puesto. Entra **inclinado unos 15°**: primero el lado contrario al canal y luego se tumba. W46 se enhebra por su canal | Apoya en todo el soporte y no baila |
| 3 | Cuatro varillas de nailon | Desde arriba, con una gota de pegamento | Quedan rectas. Se espera a que seque |
| 4 | Soporte del hilo y sus tuercas | Con el hilo ya tenso y unido a su enchufe (apartado 9) | La galga de 12 mm entra justa en tres puntos |
| 5 | Dos varillas de acero | Desde abajo. La tuerca de abajo lleva **fijador de roscas** y queda hundida en la base | La base se apoya plana en la mesa |

**Bloque 2. El núcleo** (sin corriente en ningún momento)

| Paso | Pieza | Cómo | Está bien si |
|---:|---|---|---|
| 6 | Generador con su cinta de cobre | Desde arriba. Lleva ya soldados W47 y la mitad de J2 con el **macho** (W42 y W43). El cable de alta tensión sale por la ranura del suelo | **J2 está desenchufado** y el macho lleva su capuchón |
| 7 | R30 y R31 | Ya soldadas entre sí. Desde arriba, por su canal, con W45 puesto | No se tocan con los dedos: la grasa facilita las fugas |
| 8 | R33, R34 y R35 | Por debajo, con el núcleo boca abajo | Suman **990 kΩ** |
| 9 | W44 y el nudo HILO | Por debajo. Última soldadura de alta tensión antes de cerrar | Comprobación 9, filas de alta tensión. **Lo mira el mentor** |
| 10 | U1, la protección | De lado, entre sus pestañas | Se leen los nombres de sus pads |
| 11 | Contacto negativo de níquel (W02) | En el fondo del hueco de la batería; la cola se suelda a B− de U1 | La tira está plana |
| 12 | Separador | Por debajo, con un cordón de **silicona neutra** en la ranura | El cordón es continuo y W44 asoma recto |
| 13 | Tapa de la caja | Con silicona neutra. Los tres cables del generador salen por la muesca | Los cables no quedan pellizcados |
| 14 | BME280 | De lado, con los puentes M01 y M02 ya hechos | Los agujeros del sensor miran hacia fuera |

> **Ensayo de la silicona, antes de seguir.** Cuando esté seca, sujeta el núcleo y cuelga **3 kg** del separador durante un minuto. Es 1,5 veces la carga a 20 g. Si se suelta, se limpia y se pega con epoxi. Entonces ya no se desmonta.

**Bloque 3. Unir las dos mitades**

| Paso | Pieza | Cómo | Está bien si |
|---:|---|---|---|
| 15 | Núcleo sobre la base | Baja guiado por las dos varillas. El pin de W44 **entra solo** en el enchufe del hilo | HILO da continuidad y la galga de 12 mm sigue entrando por el lado |
| 16 | Tuercas de en medio | Aprietan el separador. Debajo de cada una va el terminal de W50 o de W51. **Sin fijador de roscas:** tiene que haber metal contra metal. Encima, termorretráctil fino en las varillas | Cada varilla da **menos de 1 Ω** con su cable |

**Bloque 4. La tapa y las placas, en la mesa**

| Paso | Pieza | Cómo | Está bien si |
|---:|---|---|---|
| 17 | Tapa superior | Boca abajo | |
| 18 | Tuercas de la tapita | En sus dos huecos, con una gota de pegamento | El tornillo entra a mano |
| 19 | GPS | De lado, por el lado abierto de su marco, con sus cuatro cables | La antena (la parte cerámica) mira hacia arriba, al cielo |
| 20 | Interruptores, LED y zumbador | Por debajo de la tapa | Los LED: rojo, ámbar y verde en su sitio |
| 21 | J1 | Por arriba, en su pozo | El tapón entra y sale con los dedos |
| 22 | Placa A | Se apoya en el tope de la tapa. Ya con la antena puesta | |
| 23 | Placa B | Igual, enfrente. Se sueldan los cables del momento 2, también la mitad de J2 con la **hembra**. Después se abren como un libro y se sueldan W09 a W17 y el resto del momento 4 | Los nueve cables salen rectos y en orden |
| 24 | microSD con su tarjeta | De lado, por las ranuras de las cuatro patas (momento 3) | **Comprobaciones 1 a 8** y pruebas `01` a `08` |

**No pases al bloque 5 hasta que todo funcione.** Después cuesta mucho llegar a una soldadura.

**Bloque 5. Cerrar**

| Paso | Pieza | Cómo | Está bien si |
|---:|---|---|---|
| 25 | Tapa y placas sobre el núcleo | Antes, pega el macho de J2 encima de la tapa de la caja con un trocito de Kapton. Las dos placas bajan **a la vez** por sus carriles. Con unas pinzas de plástico, saca el macho **por encima de la placa B**, girándolo, entre la pata de la tapa y los LED. Se sueldan desde fuera los cables del momento 5: los del BME280, W01, W03, W04, W45, W47, W50, W51 y el empalme de W46, junto a la varilla de la placa B. Luego se mete la celda un momento, se repiten las comprobaciones y se carga el **programa definitivo**. Se saca la celda y se **fijan las placas** (debajo de esta tabla). **Lo último, enchufar J2** (paso 4.14) | Todo pasa antes de enchufar J2. **Sin batería, sin USB, con el tapón quitado y con el mentor.** Lo miran dos personas |
| 26 | Funda | Desde arriba, como una camisa. Mira el lado de la placa B: ahí está J2 | Baja sin pellizcar ningún cable. Las ventanas coinciden |
| 27 | Batería 18650 | Por el agujero de la tapa, con el **polo negativo hacia abajo** | S1 en OFF y tapón quitado |
| 28 | Tapita con el contacto positivo | Con W01 pasado por su ranura | El cable no queda pellizcado |
| 29 | Dos tornillos M3 × 8 | Avellanados, a ras | Nada sobresale de los 115 mm |
| 30 | Dos tuercas de ojo | Cierran la funda y la tapa a la vez. **Una gota de fijador azul y una marca de rotulador** que cruce de la tuerca a la varilla (apartado 11.3) | Con el fijador seco, **menos de 1 Ω** con GND |
| 31 | Conector USB | Solo para comprobar que entra, **con el otro extremo sin enchufar a nada**: el generador ya está conectado. Se quita y se tapa la ventana con la etiqueta «GENERADOR CONECTADO» ([apartado 15](#esta-desenchufado)) | Entra sin forzar |
| 32 | Tapón de armado | Lo último, justo antes del vuelo, con el mentor y con el permiso de la organización | LED rojo encendido |

**Cómo se fijan las placas (paso 25, antes de enchufar J2).** La ranura tiene 0,4 mm de juego para que la placa entre. Si no se fija, vibra.

1. Empuja cada placa **hacia fuera**, contra el labio del carril del lado de los componentes. Hacia dentro no: el conector USB rozaría con la tapa.
2. Pon **cuatro puntos de silicona neutra** por placa, en el rincón entre la placa y ese labio, a 1 cm de cada esquina.
3. Deja secar lo que diga el bote antes de poner la funda.

**Error típico:** cerrar antes de hacer las pruebas del apartado 6.

**R9 (aguantar 20 g).** Con todo cerrado, agita el CanSat: **no debe sonar nada suelto**.

### 11.3. Fijador de roscas: dónde sí y dónde no

| Tuerca | ¿Fijador? | Por qué |
|---|---|---|
| Las dos de abajo, hundidas en la base | **Sí** | Si se aflojan, el cuerpo queda suelto |
| Las dos **de en medio** (terminales de W50 y W51) | **No** | El fijador se mete entre los metales y podría estropear el contacto a GND |
| Las dos de ojo | **Sí**, y con marca | Aguantan el tirón del paracaídas |

- Usa el **desmontable, el azul**. Una gota **dentro de la tuerca**, sin que chorree: algunos fijadores agrietan los plásticos. [PENDIENTE: probarlo antes en un trozo de PLA]
- **La marca de rotulador** cruza de la tuerca a la varilla. Si sus dos mitades no coinciden, la tuerca se ha movido. Se mira antes de cada vuelo.

### 11.4. Abrirlo otra vez

- **Para cambiar la batería:** los dos tornillos de la tapita. El paracaídas no se toca.
- **Para sacar una placa:** corta sus cuatro puntos de silicona con un cúter, sin tocar los cables. Al volver a montar, silicona nueva.
- **Para sacar la microSD:** se aflojan las dos tuercas de ojo y se sube la funda. Al cerrar, **fijador y marca nuevos**.
- **Para cargar otro programa:** funda fuera y **J2 desenchufado**, con el mentor (paso 4.14). Después, etiqueta roja puesta.
- **Siempre antes:** tapón quitado, S1 en OFF y, si se ha encendido el generador, descarga con la varilla y el mentor delante.

<a id="12-paracaidas-y-enganche"></a>

## 12. Paracaídas y enganche

**Qué dicen las bases y la especificación**

| Dato | Valor |
|---|---|
| **R8** | Velocidad de descenso entre **8 y 12 m/s**; vuelo de hasta 120 s (recomendado) |
| Velocidad prevista | **9 m/s** (entre 56 s desde 500 m y 111 s desde 1.000 m) |
| **R7** | La unión del paracaídas aguanta **50 N**. Se comprueba con un peso de **5,1 kg** (especificación) |
| **R1** | Hasta 45 mm más de alto, solo por arriba: antena, enganche y paracaídas plegado |

**Materiales (lista de materiales):** ripstop de poliamida de **40 g/m²** (1 m × 1,35 m), cuerda de **1,5 a 2 mm** con carga de rotura de **100 N o más**, giratorio de pesca de **50 N o más** y mosquetón pequeño de **50 N o más**.

**Cálculo orientativo (est.).** Para bajar a 9 m/s con una masa de unos 0,33 kg, el área necesaria es `A = 2·m·g / (ρ·Cd·v²)`. Con ρ = 1,225 kg/m³ y un coeficiente de arrastre Cd de 0,75 a 1,0 **(supuesto, no medido)** sale un círculo de unos **29 a 33 cm**. `masa.csv` supone 4,4 g de tela a 48 g/m² (0,092 m², círculo de unos 34 cm). **El diámetro definitivo, el número de cuerdas y la forma se deciden con un ensayo de caída: PENDIENTE.**

**Qué se hace.** Cose o une (con cinta adhesiva para velas) las cuerdas al paño; sujétalas al giratorio y este al mosquetón; engancha el mosquetón a la **brida del CanSat**. La antena de 165 mm se sujeta a una de las cuerdas.

**El enganche.** Son las dos **tuercas de ojo** de las varillas de acero, unidas por una **brida en V**: una cuerda con dos ramas de **150 mm como mínimo** cada una. Con ramas más cortas, la cuerda tira de lado y dobla las varillas. La brida va plegada con el paracaídas. Antes de colgar nada, mira que las marcas de rotulador de las tuercas coinciden (apartado 11.3).

**Ensayo de R7.** Cuelga un peso de **5,1 kg** del paracaídas sujeto a la brida del CanSat y comprueba que **no se suelta ni se rompe nada**.

**Está bien si** el peso se queda colgado un minuto sin que ceda nada. **Error típico:** un nudo que se desliza, o cuerdas con carga de rotura menor que 100 N (comprueba la etiqueta).

**Plegado.** Al lado de la lata, el paracaídas plegado y la antena **no pueden sobrepasar los 45 mm** por encima de los 115 mm (R1) y **nada puede sobresalir por los lados**.

<a id="13-estacion-de-tierra"></a>

## 13. Estación de tierra

La estación (receptor) es un ESP32 + Ra-02 + antena Yagi + portátil. Se alimenta del USB del portátil. Usa **los mismos seis pines de radio** que el CanSat, así que sirve como placa de repuesto.

![Cableado de la estación de tierra](img/tierra-cableado.png)

El [dibujo de cableado de la estación de tierra](img/cableado-tierra.png) ([SVG](img/cableado-tierra.svg)) enseña los mismos cables patilla a patilla, con los colores del [dibujo de cableado](#dibujo-de-cableado) del CanSat.

Esquema: [`hardware/tierra.pdf`](../hardware/tierra.pdf).

| ESP32 (tierra) | Ra-02 | Señal |
|---|---|---|
| GPIO18 | 3 (SCK) | `LORA_SCK` |
| GPIO19 | 4 (MISO) | `LORA_MISO` |
| GPIO23 | 5 (MOSI) | `LORA_MOSI` |
| GPIO5 | 6 (NSS) | `LORA_NSS` |
| GPIO4 | 7 (RST) | `LORA_RST` |
| GPIO34 | 8 (DIO0) | `LORA_DIO0` |
| 3V3 | 1 (3V3) | alimentación |
| GND | 2 (GND) | masa |
| — | 9 (ANT) → centro del SMA J1 | antena |

**Qué se hace.**

1. Sobre una placa pequeña, monta los zócalos del ESP32 y de la Ra-02 y el conector SMA hembra (J1, centro a ANT, carcasa a GND).
2. Pega C1 (47 µF 16 V, + a 3V3) y C2 (100 nF) entre 3V3 y GND, **junto a la Ra-02**.
3. Cablea con 6 hilos de señal más 3V3 y GND según la tabla.
4. Monta la antena (apartado 8.2) y su cable coaxial con SMA macho.
5. **Antes de conectar el USB**: comprueba con el polímetro que **3V3 y GND no pitan entre sí** (con C1 y C2 puestos, la lectura sube).
6. Conecta al portátil por USB; **solo con la antena puesta**.

**Está bien si** con el USB conectado hay 3,3 V entre 3V3 y GND de la Ra-02 y no se calienta nada. **Errores típicos:** cruzar MISO y MOSI, y **encender la Ra-02 sin antena**.

**Las pruebas de radio y el alcance** están en [pruebas módulo a módulo](montaje-y-pruebas.md#pruebas-modulo-a-modulo). El programa del portátil y la instalación, en [instalación](instalacion.md).

<a id="14-pesado-y-lastre"></a>

## 14. Pesado y lastre

**Datos de masa**

| Caso | Masa calculada |
|---|---:|
| Todas las piezas en su mínimo | 288,0 g |
| **Nominal** | **322,0 g** |
| Lo peor razonable (no todas salen a la vez en su máximo) | 332,6 g |
| Todas las piezas en su máximo | **369,4 g: pasa de 350 g** |
| **Exigido por R2** | **300 a 350 g con paracaídas** |

Son cifras **calculadas y provisionales**: no hay ninguna pieza pesada. Lastre: probablemente ninguno. Lo que hay que vigilar es **no pasar de 350 g** ([reparto de masa](especificacion.md#reparto-de-masa-est)).

**Qué se hace.**

1. **Pesa cada pieza al recibirla** (P9) y escribe el valor en [`hardware/masa.csv`](../hardware/masa.csv): pon **el mismo número** en `min`, `nominal` y `max` cuando es medida real. Cambia también el origen a «Pesada (antes, solucion-pcb-masa.csv)».
2. Ejecuta `.venv/Scripts/python.exe tools/masa.py` (en Windows, desde la carpeta del proyecto): da el nominal, los intervalos y «Lastre necesario si sale nominal».
3. Con el CanSat **completo y con paracaídas**, pésalo.
4. Si pesa menos de 300 g, añade lastre hasta unos **310 g**. Si pesa más de 340 g, recortad antes de seguir. Lo primero es mirar qué pieza pesa más de lo previsto. Otras dos ideas: una celda 18500 (unos 13 g menos, pero un tercio menos de batería) y paredes más finas en la parte alta de la caja (unos 2 g menos). Las dos obligan a repetir comprobaciones: **lo decide Ricardo**.

**Balanza.** Para las piezas pequeñas está la balanza de **0,001 g** de la lista de materiales. **Aguanta 200 g**: no sirve para el CanSat entero (300-350 g). Para el CanSat entero está la **balanza de 500 g y 0,1 g** de la lista de materiales (preguntad antes si el instituto ya tiene una).

**Dónde poner el lastre (propuesta).**
- **Sujeto con tornillo o pegamento**: nada suelto (R9: 20 g).
- **Cerca del eje y del separador**, en la zona de la batería, **nunca en el conducto ni cerca del hilo**, y **a 20 mm de aire o 3 mm de PLA** de cualquier pieza de alta tensión (es metal).
- Se comprueba que el CanSat cuelga **recto** de su brida (si cuelga torcido, se cambia de sitio el lastre). **[PENDIENTE: medir el centro de masas real]**

**Está bien si** el CanSat completo pesa **entre 300 y 350 g** (mejor unos 310 g, para dejar margen) en la balanza. **Error típico:** pesarlo sin el paracaídas, o con la batería a medias montada.

<a id="15-cargar-el-programa"></a>

## 15. Cargar el programa

La instalación de herramientas y la carga de programas están en [instalación](instalacion.md). **No se repite aquí.**

> **NUNCA cargues un programa con el tapón de armado puesto ni con el generador conectado.** Al cargar, la placa se reinicia y sus pines pasan por estados raros. Antes de conectar el USB: **tapón quitado** y **generador desenchufado** (J2). Por eso el programa definitivo se carga **antes** de enchufarlo (paso 4.14).

<a id="esta-desenchufado"></a>

### ¿Está desenchufado? Cómo saberlo sin quitar la funda

**Con el polímetro no se puede.** El conector queda dentro y ningún punto suyo llega fuera. Tampoco lo dice el programa. Lo resolvemos con **dos etiquetas** hechas a mano: siempre tiene que haber una puesta, y nunca las dos.

| Cómo está J2 | Etiqueta | Dónde va |
|---|---|---|
| **Desenchufado** | Cinta **roja** colgando: «GENERADOR DESENCHUFADO. QUITAR ANTES DE VOLAR» | Atada a una tuerca de ojo |
| **Enchufado** | Pegatina: «GENERADOR CONECTADO. NO CARGAR PROGRAMAS» | **Tapando la ventana del USB:** para cargar un programa hay que despegarla, y eso obliga a pensar |

- La etiqueta la cambia **quien enchufa o desenchufa**, con la funda quitada y mirando el conector. La segunda persona lo comprueba.
- Haced una **foto de J2 enchufado** antes de poner la funda, en la que se vea la hora. Es la prueba de cómo se cerró.
- **Si no hay etiqueta o hay dudas, se trata como enchufado:** ni USB ni tapón. Se quita la funda con el mentor y se mira.
- La pegatina no debe tapar los agujeros del BME280: el sensor necesita aire. Pesa menos de 1 g (**supuesto**) y puede volar puesta.

**Está bien si** el LED rojo D2 está **apagado** antes de enchufar el USB. Si luce, **para**: el tapón está puesto.

<a id="16-comprobacion-final-antes-del-lanzamiento"></a>

## 16. Comprobación final antes del lanzamiento

Marcad cada casilla. Si algo falla, **no se lanza**.

**Físico**

- [ ] Altura total ≤ 115 mm; diámetro ≤ 66 mm. Nada sobresale por los lados (R1).
- [ ] **Tuercas de ojo:** las dos mitades de la marca de rotulador coinciden.
- [ ] Brida en V con dos ramas de 150 mm o más, sin cortes ni nudos flojos.
- [ ] Antena (165 mm), enganche y paracaídas plegado no pasan de 45 mm por arriba.
- [ ] Peso entre **300 y 350 g con paracaídas** (R2), pesado en una balanza adecuada.
- [ ] El peso de 5,1 kg del ensayo de R7 se aguantó (50 N).
- [ ] Todo sujeto: sin nada suelto al agitar (R9).
- [ ] La batería se cambia con facilidad (R4).

**Electrónica**

- [ ] S1 (general, R5) y S2 (radio, R11) accesibles desde fuera y comprobados en las dos posiciones.
- [ ] Con el **tapón quitado**: BAT_HV, +12V_HV y HV_IN valen 0 V; LED rojo apagado.
- [ ] Con el tapón puesto: LED rojo encendido; 12 V; HV_IN 0 V. **Se comprueba antes de poner la funda.**
- [ ] BAT_MED = VBAT/2; +5V entre 4,6 y 5,1 V; +3V3 de 3,2 a 3,4 V; VBIAS = +3V3/2.
- [ ] Las pruebas `01` a `08` de [pruebas módulo a módulo](montaje-y-pruebas.md#pruebas-modulo-a-modulo) dan OK **con el CanSat cerrado y el generador desenchufado**. Después se abre para enchufarlo.
- [ ] Batería cargada (4,2 V).
- [ ] La microSD está vacía o con espacio, en FAT32.
- [ ] Frecuencia de radio **asignada por la organización** puesta en `config.h` (R10, P10) y la misma en tierra.

**Alta tensión** (siempre con el mentor; ver [seguridad](montaje-y-pruebas.md#seguridad-de-alta-tension))

- [ ] Permiso de la organización para volar con alta tensión (P1) **o** Plan B: volar **sin el tapón** (D10).
- [ ] Hilo tenso, separación según la tarea P3, nada metálico cerca, cable sin cortes, 20 mm de aire o 3 mm de PLA.
- [ ] Generador **bien sujeto**, y el programa definitivo cargado con J2 **desenchufado**.
- [ ] **J2 enchufado, lo último** (paso 4.14): con el mentor, sin batería, sin USB y con el tapón quitado.
- [ ] **Dos personas han mirado J2 antes de poner la funda:** violeta con violeta, metido hasta el fondo y con su vuelta de Kapton. Persona 1: ____________ Persona 2: ____________
- [ ] La cinta roja «GENERADOR DESENCHUFADO» está **quitada**, y la ventana del USB, tapada con «GENERADOR CONECTADO». Desde aquí **no se carga ningún programa**.
- [ ] Varillas de acero y tuercas de ojo a GND: menos de 1 Ω.
- [ ] Varilla de descarga a mano; descarga hecha tras cada prueba.

**Estación de tierra**

- [ ] Yagi montada y con la antena conectada **antes** de encender (apartado 8.2).
- [ ] Recibe tramas del CanSat y el botón de **apagar el propulsor** funciona.

**Antes de despegar**

- [ ] Hoja de [El día del lanzamiento](montaje-y-pruebas.md#el-dia-del-lanzamiento) repasada.

<a id="apendice-a-posicion-de-cada-pieza-en-las-placas"></a>

## Apéndice A. Posición de cada pieza en las placas

Son milímetros desde la **esquina de arriba a la izquierda de la cara de componentes**: primero hacia la derecha y después hacia abajo. Salen de los archivos de KiCad; las escribe `tools/placas.py`. Las placas ya llevan el nombre de cada pieza: esta tabla sirve para comprobar dudas.

### Placa A

<!-- placa A -->
| Pieza | Valor | Patilla 1 (mm) | Las demás patillas (mm) | Hacia dónde va |
|---|---|---|---|---|
| C5 | 100 nF | 15,9; 47,6 | 10,8; 47,6 | No tiene |
| C6 | 100 nF | 19,1; 47,0 | 19,1; 52,1 | No tiene |
| C7 | 47 uF 16 V | 8,2; 43,9 | 5,7; 43,9 | Pata larga (+) en la patilla 1. Franja blanca = − |
| C8 | 100 nF | 8,9; 22,6 | 14,0; 22,6 | No tiene |
| C9 | 47 uF 16 V | 17,8; 15,3 | 17,8; 17,8 | Pata larga (+) en la patilla 1. Franja blanca = − |
| C10 | 100 nF | 19,0; 7,6 | 19,0; 12,7 | No tiene |
| C11 | 100 nF | 11,6; 7,6 | 11,6; 12,7 | No tiene |
| C13 | 47 uF 16 V | 8,3; 7,4 | 5,8; 7,4 | Pata larga (+) en la patilla 1. Franja blanca = − |
| C14 | 100 nF | 15,2; 7,6 | 15,2; 12,7 | No tiene |
| Q5 | BC547B | 15,9; 54,6 | 13,4; 54,6 · 10,8; 54,6 | Cara plana de frente, patas abajo: C, B, E = 1, 2, 3 |
| R4 | 10 k | 16,5; 21,0 | 19,1; 21,0 | No tiene |
| R7 | 4,7 k | 13,3; 15,2 | 13,3; 17,8 | No tiene |
| R8 | 4,7 k | 12,1; 44,4 | 14,6; 44,4 | No tiene |
| R9 | 10 k | 17,2; 44,4 | 19,7; 44,4 | No tiene |
| R28 | 330 | 2,9; 20,3 | 2,9; 10,2 | No tiene |
| R29 | 4,7 k | 15,8; 50,9 | 13,3; 50,9 | No tiene |
| U4 | ESP32 DevKit 30 pines | 47,8; 50,3 | 15 en 47,8; 14,8; 16 en 22,6; 50,3; 30 en 22,6; 14,8 | Antena hacia el borde de abajo; USB hacia los agujeros de cables |
| U5 | Ra-02 (SX1278) | 2,7; 31,0 | 8 en 2,7; 35,0 | Conector de antena hacia C8 |
<!-- fin placa A -->

### Placa B

<!-- placa B -->
| Pieza | Valor | Patilla 1 (mm) | Las demás patillas (mm) | Hacia dónde va |
|---|---|---|---|---|
| C1 | 100 uF 16 V | 16,6; 10,1 | 19,1; 10,1 | Pata larga (+) en la patilla 1. Franja blanca = − |
| C2 | 100 nF | 8,4; 8,2 | 13,4; 8,2 | No tiene |
| C3 | 100 uF 16 V | 21,0; 26,7 | 18,5; 26,7 | Pata larga (+) en la patilla 1. Franja blanca = − |
| C4 | 100 nF | 14,6; 24,8 | 14,6; 29,8 | No tiene |
| C12 | 100 nF | 28,5; 7,4 | 28,5; 12,5 | No tiene |
| C15 | 100 uF 16 V | 18,5; 36,7 | 21,0; 36,7 | Pata larga (+) en la patilla 1. Franja blanca = − |
| C16 | 100 uF 25 V | 19,6; 43,4 | 17,0; 43,4 | Pata larga (+) en la patilla 1. Franja blanca = − |
| C17 | 100 nF 50 V | 14,6; 37,5 | 14,6; 32,4 | No tiene |
| C18 | 100 nF 50 V | 20,1; 15,2 | 15,0; 15,2 | No tiene |
| C19 | 10 uF 16 V | 17,8; 53,3 | 20,3; 53,3 | Pata larga (+) en la patilla 1. Franja blanca = − |
| C20 | 100 nF | 35,0; 36,2 | 35,0; 41,3 | No tiene |
| C21 | 1 uF | 31,1; 36,7 | 31,1; 41,7 | No tiene |
| C22 | 10 nF | 24,9; 24,1 | 24,9; 29,2 | No tiene |
| C23 | 100 nF | 28,4; 27,1 | 28,4; 32,2 | No tiene |
| C24 | 100 nF | 28,4; 24,8 | 28,4; 19,8 | No tiene |
| D1 | 1N5817 | 18,2; 21,6 | 15,7; 21,6 | Banda (cátodo) en la patilla 1 |
| D4 | P6KE15A | 19,0; 48,7 | 16,5; 48,7 | Banda (cátodo) en la patilla 1 |
| D5 | 1N4148 | 43,8; 57,2 | 41,3; 57,2 | Banda (cátodo) en la patilla 1 |
| D6 | 1N4148 | 43,8; 52,1 | 43,8; 54,6 | Banda (cátodo) en la patilla 1 |
| D7 | P6KE18CA | 29,1; 52,8 | 29,1; 50,2 | No tiene sentido (bidireccional) |
| D8 | 1N4148 | 3,2; 20,3 | 3,2; 27,9 | Banda (cátodo) en la patilla 1 |
| D9 | 1N4148 | 22,9; 57,2 | 25,4; 57,2 | Banda (cátodo) en la patilla 1 |
| F1 | Rearmable 1,85 A | 11,2; 40,0 | 6,2; 40,0 | No tiene |
| F2 | Rearmable 0,5 A | 46,5; 36,2 | 41,5; 36,2 | No tiene |
| FB1 | Ferrita | 26,7; 38,1 | 24,2; 38,1 | No tiene |
| FB2 | Ferrita | 21,8; 19,1 | 21,8; 21,6 | No tiene |
| Q1 | IRFU9024N | 32,7; 47,4 | 30,4; 47,4 · 28,1; 47,4 | Letras de frente, patas abajo: G, D, S = 1, 2, 3 |
| Q2 | IRFU9024N | 38,3; 41,0 | 38,3; 38,7 · 38,3; 36,5 | Letras de frente, patas abajo: G, D, S = 1, 2, 3 |
| Q3 | BC547B | 22,8; 43,0 | 25,3; 43,0 · 27,8; 43,0 | Cara plana de frente, patas abajo: C, B, E = 1, 2, 3 |
| Q4 | BC547B | 38,1; 55,9 | 35,6; 55,9 · 33,0; 55,9 | Cara plana de frente, patas abajo: C, B, E = 1, 2, 3 |
| R1 | 100 k | 22,5; 10,2 | 22,5; 7,6 | No tiene |
| R2 | 100 k | 25,3; 10,2 | 25,3; 7,6 | No tiene |
| R3 | 1 k | 4,0; 17,8 | 4,0; 7,6 | No tiene |
| R5 | 100 k | 28,6; 17,3 | 28,6; 14,7 | No tiene |
| R6 | 100 k | 25,3; 15,2 | 25,3; 12,7 | No tiene |
| R10 | 10 k | 22,9; 49,1 | 25,4; 49,1 | No tiene |
| R11 | 4,7 k | 25,4; 46,3 | 22,8; 46,3 | No tiene |
| R12 | 47 k | 17,8; 31,8 | 20,4; 31,8 | No tiene |
| R13 | 10 k | 38,3; 48,9 | 38,3; 46,4 | No tiene |
| R14 | 4,7 k | 35,5; 48,9 | 35,5; 46,4 | No tiene |
| R15 | 47 k | 38,1; 43,8 | 35,6; 43,8 | No tiene |
| R16 | 100 k | 25,3; 19,0 | 25,3; 21,6 | No tiene |
| R17 | 22 k | 27,3; 34,7 | 24,8; 34,7 | No tiene |
| R18 | 1 k | 25,4; 51,9 | 22,9; 51,9 | No tiene |
| R19 | 1 k | 40,6; 52,1 | 40,6; 54,6 | No tiene |
| R20 | 1 k 0,1 % | 37,5; 52,1 | 35,0; 52,1 | No tiene |
| R21 | 4,7 k | 22,5; 15,2 | 22,5; 12,7 | No tiene |
| R22 | 10 k | 32,5; 52,6 | 32,5; 50,0 | No tiene |
| R23 | 1 k 0,1 % | 16,1; 18,4 | 18,7; 18,4 | No tiene |
| R24 | 1 k 0,1 % | 17,8; 57,4 | 20,3; 57,4 | No tiene |
| R25 | 1 k | 30,4; 44,6 | 33,0; 44,6 | No tiene |
| R26 | 1 k | 25,2; 31,8 | 22,7; 31,8 | No tiene |
| R32 | 100 k 0,1 % | 23,5; 54,6 | 26,0; 54,6 | No tiene |
| U2 | U3V16F5 | 7,1; 11,5 | 9,7; 11,5 · 12,2; 11,5 | Patilla 1 = VIN, 2 = GND, 3 = VOUT. Mirar el rótulo del módulo |
| U3 | U3V16F12 (12 V) | 11,1; 36,8 | 8,6; 36,8 · 6,0; 36,8 | Patilla 1 = VIN, 2 = GND, 3 = VOUT. Mirar el rótulo del módulo |
| U7 | ADS1115 (0x48) | 32,2; 9,5 | 10 en 32,2; 32,4 | VDD en la patilla 1. Mirar el rótulo del módulo |
<!-- fin placa B -->

<a id="apendice-b-que-falta-por-decidir-o-medir"></a>

## Apéndice B. Qué falta por decidir o medir

| Qué | Dónde se menciona |
|---|---|
| Ancho real de la ranura del núcleo (prueba de carril) | 3.4, 11.1 |
| Separación entre las dos filas de pines del ESP32 (25,25 mm en el plano) | 2.4 |
| Tamaño real de ADS1115, U1, BME280, GPS y generador | 2.4, 11 |
| Orden de patillas de los dos Pololu | 2.4 |
| Resistencia de entrada de U2, U3 y la Ra-02 sin corriente | 6 |
| Unión del hilo de nicrom con su enchufe; tensión del hilo | 9.3 |
| Unión de W46 con el anillo de aluminio | 9.1 |
| Tamaño real del macho de J2 y cuánto asoma la hembra al enchufarlo | 4.13, 4.14 |
| Fijador de roscas sobre PLA; ensayo de la silicona con 3 kg | 11 |
| Alcance de la radio con las varillas de acero puestas | 8.1 |
| Adaptación de la Yagi a 50 Ω; método de ajuste; dipolo estimado | 8.2 |
| Piezas impresas (todas) | 11 |
| Diámetro del paracaídas | 12 |
| Masa y centro de masas reales | 14 |
