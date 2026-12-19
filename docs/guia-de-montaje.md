# Guía de montaje

Esta guía explica cómo montar el CanSat con propulsor iónico y la estación de tierra, paso a paso. Está escrita para quien casi no ha soldado nunca. Las pruebas con los programas y la alta tensión están en [Pruebas, calibración y seguridad de alta tensión](montaje-y-pruebas.md).

> **Regla de oro: en ningún paso de esta guía hay alta tensión.** El generador de alta tensión es lo **último** que se conecta y **nunca se enciende durante el montaje**. Todo lo que tenga que ver con encenderlo se hace **siempre con el mentor**, con el tapón de armado **quitado** y descargando hilo y anillo con la varilla de descarga antes de tocar. El protocolo completo está en [Seguridad de alta tensión](montaje-y-pruebas.md#seguridad-de-alta-tension). No lo repetimos aquí para que no haya dos versiones distintas.

## Índice

0. [Cómo leer esta guía](#0-como-leer-esta-guia)
1. [Herramientas y materiales](#1-herramientas-y-materiales)
2. [Preparación de las piezas](#2-preparacion-de-las-piezas)
3. [Distribución de las placas perforadas](#3-distribucion-de-las-placas-perforadas)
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

- Cada paso dice **qué se hace**, **cómo saber que está bien** (con el valor del polímetro cuando se puede) y **el error típico**.
- **PENDIENTE DE MEDIR** significa que ese dato no está en la especificación ni en ninguna hoja de datos que hayamos leído: hay que medirlo con la pieza real. **est.** significa estimado: sale de un cálculo o de un vendedor, no de una medida nuestra.
- Los nombres de las piezas (R1, Q1, U4...) son los del esquema ([`hardware/cansat.pdf`](../hardware/cansat.pdf) y [`hardware/tierra.pdf`](../hardware/tierra.pdf)). Qué patilla va a qué red está en la [tabla de pines](tabla-de-pines.md). **Si algo de esta guía no coincide con el esquema, manda el esquema** y se avisa a Ricardo.
- Las **piezas impresas todavía no existen**: Ricardo y Jorge las diseñan en Onshape. Todo lo que dependa de ellas está marcado como «cuando estén las piezas» (apartado 11).
- La distribución de las placas (apartado 3) y la posición de las piezas dentro del cuerpo son una **propuesta**. Hay que comprobarla con las piezas reales antes de cortar o soldar de verdad (es la tarea P8 de la [especificación](especificacion.md)).

**Mapa de piezas.** El CanSat se monta con estas partes:

| Parte | Qué lleva | Cómo se monta |
|---|---|---|
| **Placa A** (control y radio) | ESP32 (U4), radio Ra-02 (U5) y sus condensadores y resistencias | Placa perforada |
| **Placa B** (alimentación y medida) | Elevadores de 5 V (U2) y 12 V (U3), fusibles, transistores de corte (Q1-Q4), ADS1115 (U7) y la referencia de 1,65 V | Placa perforada |
| **Sueltos** | Batería, placa de protección (U1), interruptores S1 y S2, tapón J1, LED D2, D3 y D10, zumbador BZ1, BME280 (U6), microSD (U8), GPS (U9) | Fijados al cuerpo y unidos con cables |
| **Zona de alta tensión** | Generador (U10), resistencias R30, R31, R33-R35 | Caja aislada. **Se conecta el último** |
| **Propulsor** | Hilo y anillo (X1) | Abajo, dentro del conducto |

<a id="1-herramientas-y-materiales"></a>

## 1. Herramientas y materiales

**Para soldar**

| Qué | Para qué | Nota |
|---|---|---|
| Soldador con regulación de temperatura (o estación de soldadura) y punta fina | Soldar | Sin regulación se quema todo. Temperatura orientativa (mirad la ficha del estaño): unos 300-330 °C con estaño con plomo y unos 340-370 °C sin plomo (est.) |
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
| Calibre (pie de rey) y regla | Medir piezas y la separación de 12 mm |
| **Balanza** (ver apartado 14) | Pesar piezas |
| Lupa o cámara del móvil | Mirar las soldaduras de cerca |
| Cuaderno | Apuntar los números |

**Para el cable y los acabados**: cable de silicona de 26 AWG de varios colores, cable de silicona de 22 AWG rojo y negro para la batería, cinta Kapton, termorretráctil, bridas pequeñas, barniz, cianoacrilato y tornillería M3 (todo en la [lista de materiales](../hardware/lista-de-materiales.md)).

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

**Qué se hace.** Antes de soldar cualquier pieza con polaridad, mira el dibujo y marca en la placa o en el esquema hacia dónde va.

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

- **IRF9540N** (Q1 y Q2), canal P, TO-220: de izquierda a derecha **G (puerta, patilla 1), D (drenador, patilla 2), S (fuente, patilla 3)**. La chapa metálica es D. Comprueba que pone **IRF9540N** y no IRF540N (ese es de canal N y no sirve).
- **BC547B** (Q3, Q4 y Q5), TO-92: con la cara **plana** hacia ti, de izquierda a derecha **C (colector, 1), B (base, 2), E (emisor, 3)**.

**Está bien si** el esquema (`Q1.1 = G`, `Q1.2 = D`, `Q1.3 = S`; `Q3.1 = C`, `Q3.2 = B`, `Q3.3 = E`) coincide con lo que has mirado. En el esquema, S de Q1 va a +12V_HV (viene del elevador) y D de Q1 va a la fuente de Q2.

**Error típico.** Girar el BC547 y poner C y E cambiados: el transistor «funciona» al revés y el corte de 12 V no abre.

### 2.4. Módulos: qué mirar al recibirlos

| Módulo | Comprobar |
|---|---|
| **ESP32 (U4)** | De **30 pines** (no 38) y con los nombres impresos como los de la [tabla de pines](tabla-de-pines.md). Cuenta las patillas desde la antena. **Antes de soldar, comprobad que los nombres impresos en vuestra placa coinciden** |
| **Ra-02 (U5)** | De **433 MHz** (hay versiones de 868 y 915 MHz iguales por fuera) y con adaptador de 2,54 mm |
| **BME280 (U6)** | Que sea BME280 y no BMP280 (el BMP280 no mide humedad). La prueba `02_bme280` lo confirma |
| **ADS1115 (U7)** | Que sea ADS1115 y no ADS1015. Dirección 0x48 con ADDR a GND |
| **microSD (U8)** | De 3,3 V **sin** regulador de 5 V |
| **GPS BN-220 (U9)** | Trae su cable. No el BN-220T ni el «Dual» |
| **Pololu U3V16F5 (U2)** | El de 5 V fijo. El orden de sus tres patillas (VIN, GND, VOUT) **hay que comprobarlo con la serigrafía** de vuestro módulo |
| **Placa de protección (U1)** | Cuatro pads B+, B−, P+, P−; solo protección (no un cargador TP4056) |
| **Generador (U10)** | Módulo comercial cerrado. **No se abre ni se modifica.** Se guarda aparte, con su cable de 12 V sin conectar |

**Está bien si** cada módulo es el de la lista y lo apuntas en el cuaderno (foto de la serigrafía incluida).

**Error típico.** Soldar sin leer la serigrafía: dos módulos del mismo nombre pueden tener las patillas en otro orden.

### 2.5. MT3608 (U3): ajustar a 12,0 V **antes de conectar nada**

El MT3608 viene sin ajustar: puede dar una tensión mucho mayor que 12 V. Si se suelda sin ajustar, puede romper C16 (25 V), los transistores o el generador. **Se ajusta primero, solo, sobre la mesa.**

**Qué se hace.**

1. Con el módulo suelto y **nada conectado a su salida** (ni generador, ni la placa), alimenta la entrada (IN+ e IN−) con la batería o con una fuente de 3,7 a 5 V. Mira la polaridad dos veces.
2. Polímetro en tensión continua (DC), 20 V, en **OUT+ y OUT−**.
3. Gira poco a poco el tornillo del ajuste con un destornillador pequeño de plástico. Si la tensión sube, sigue en ese sentido hasta 12,0 V; si baja, gira al revés.
4. Quita la alimentación, espera unos segundos y vuelve a dar: tiene que volver a salir **12,0 V**.
5. Fija el tornillo con una gota de **barniz** (el esquema lo pide) para que las vibraciones no lo muevan.

**Está bien si** el polímetro marca **12,0 V** (entre 11,9 y 12,1 V) con la salida sin carga.

**Error típico.** Girar demasiado rápido y pasarse de tensión; o ajustar con la placa ya montada y el generador conectado.

### 2.6. Cable y fusibles

- Corta los cables a la longitud de la [tabla de cables](#5-tabla-de-cables) **más 20 mm de sobra** (las longitudes son estimadas), pela 3 mm y estaña la punta (se pone un poco de estaño en el cobre). Un cable estañado se suelda mucho mejor.
- F1 (1,85 A) y F2 (0,5 A) son **fusibles rearmables**: se parecen. Márcalos con rotulador y comprueba la referencia en la bolsa (Bourns MF-R185 y MF-R050). No tienen polaridad.

<a id="3-distribucion-de-las-placas-perforadas"></a>

## 3. Distribución de las placas perforadas

> **Es una propuesta.** Está calculada con piezas de las que solo conocemos algunas medidas. **Comprobadla con las piezas reales** colocándolas encima de la placa sin soldar antes de cortar nada. Si cambia algo, se vuelve a ejecutar `tools/dibujos.py` y se rehacen los dibujos.

**Qué respeta la propuesta**

| Condición | Cómo se cumple |
|---|---|
| **Zona de alta tensión separada** y con distancias de aislamiento | La alta tensión **no está en ninguna de las dos placas**: va en una caja aparte con paredes de 3 mm de PLA macizo (el esquema pide 20 mm de aire o 3 mm de PLA macizo hasta cualquier otra pieza) |
| **ADS1115 y su referencia cerca** | U7 está en la parte baja de la placa B, junto a R23, R24, C19 y C20 (referencia de 1,65 V) y a las resistencias de medida |
| **Radio lejos del elevador** | La Ra-02 (U5) está en la placa A y el MT3608 (U3) en la placa B, en lados opuestos del cuerpo, con la batería y la caja de alta tensión en medio (unos 30 mm entre placas según la planta) |
| Superficie de placa del reparto de masa | Cada placa propuesta mide 22 × 26 agujeros, unos 57 × 67 mm (≈ 38 cm²), así que son ≈ 76 cm² en total (antes se suponían 48 cm²). `masa.csv` ya cuenta los 76 cm² (20-26 g, est.) y con ellos sale la masa nominal de 311,8 g: probablemente no hará falta lastre (apartado 14) |

**Qué hay que comprobar**

1. **Altura de las piezas.** Las piezas altas (ESP32 con sus zócalos, módulos, electrolíticos y los IRF9540N) tienen que ir en la franja central de cada placa (las rayas del dibujo): con el cuerpo de 63,6 mm por dentro y la placa a 15 mm del eje (suposición), hay sitio para unos 10 mm de altura (est.) y menos hacia los bordes. **La altura real del ESP32 con zócalos es PENDIENTE DE MEDIR**; si no cabe, se suelda la placa directamente, sin zócalo.
2. **Tamaño de los módulos.** El ESP32 se dibujó de 51,5 × 28,3 mm (las fuentes difieren entre sí) y la separación entre sus dos filas de pines en 10 agujeros (25,4 mm): **PENDIENTE DE MEDIR con vuestra placa**. Ra-02 (10 × 7 agujeros), ADS1115 (11 × 7), MT3608 (15 × 7, de pie) y Pololu (5 × 3) son **estimados**.
3. **Altura total.** Las placas de 67 mm caben en los 70,6 mm que quedan tras la placa separadora, con unos 3 mm de margen (est.).

### 3.1. Vista desde arriba y de lado

![Planta propuesta](img/planta.png)

![Corte lateral propuesto](img/corte-lateral.png)

### 3.2. Placa A (control y radio)

**Cuadrícula:** 22 columnas (letras A a V) × 26 filas (números 1 a 26), agujeros cada 2,54 mm. Las letras y números del dibujo son los de la **cara de componentes**; en la cara de soldadura se ven al revés (en espejo).

![Placa A, cara de componentes](img/placa-A-componentes.png)

![Placa A, cara de soldadura (espejo)](img/placa-A-soldadura.png)

- **ESP32 (U4)** en el centro, con la antena a la izquierda y el USB a la derecha. Fila de arriba: patillas 16 a 30; fila de abajo: patillas 1 a 15 (contadas desde la antena).
- **Ra-02 (U5)** arriba, con C7 y C8 pegados a ella.
- Abajo, los condensadores y resistencias de los módulos que van sueltos (microSD, BME280, GPS).
- **Cada cable que sale de la placa se suelda a la patilla de un componente de la misma red** (por ejemplo, el GPS_TX va a la patilla del ESP32 U4.25). Así no hacen falta regletas.

### 3.3. Placa B (alimentación y medida)

![Placa B, cara de componentes](img/placa-B-componentes.png)

![Placa B, cara de soldadura (espejo)](img/placa-B-soldadura.png)

- Arriba: **alimentación de 5 V** (F1, U2, D1, C1-C4) y R3.
- A la izquierda y en el centro: el **MT3608 (U3) de pie**, y a su derecha el **resto de la rama de 12 V** (F2, FB1, C15-C17, D4), la **vigilancia** (R1, R2, C5, R5, R6, C6) y el **mando de los transistores** (Q1-Q4 y sus resistencias).
- Abajo: **ADS1115 (U7)** con la **referencia de 1,65 V** y las resistencias de medida (R20, R23-R26, R32, C19-C23, D5-D9).

La [tabla de posiciones](#apendice-a-posicion-de-cada-pieza-en-las-placas) dice en qué agujero va cada patilla.

**Está bien si** al colocar las piezas reales sin soldar no hay dos que se toquen y los módulos no sobresalen de la placa. **Error típico:** soldar sin probar que cabe el ESP32 y descubrir que sus filas están a otra distancia.

<a id="4-orden-de-soldadura"></a>

## 4. Orden de soldadura

**Regla general.** Se suelda **de lo bajo a lo alto**: primero las piezas planas (resistencias y diodos), luego las cerámicas pequeñas, los zócalos y regletas, los transistores y, al final, lo alto (electrolíticos, módulos). Así la placa se apoya plana al darle la vuelta.

**Regla de oro del orden.** La **alimentación va primero** y **se comprueba antes de seguir**. Cada etapa termina con una comprobación del apartado 6; no se pasa a la siguiente hasta que da el valor esperado. El **generador va siempre el último**.

![Cómo es una soldadura](img/soldaduras.png)

**Cómo se suelda una pata (todas las veces igual)**

1. Mete la pieza por la cara de componentes y dobla un poco las patas para que no se caiga.
2. Calienta **a la vez** la pata y la isla de cobre con la punta, unos 2 s.
3. Acerca el estaño al punto de contacto (**no a la punta**) hasta que fluya y forme un cono. Retira el estaño, luego el soldador.
4. No muevas la pieza hasta que se enfríe (unos 3 s). Corta la pata sobrante.
5. **Está bien si** la soldadura es brillante, con forma de volcán y cubre la isla. **Errores típicos:** soldadura fría (mate, en bola), demasiado estaño, puente entre dos islas.

### Etapa 1. Alimentación de 5 V (placa B)

**Paso 4.1. Cortar y preparar las placas.** Corta dos placas de 22 × 26 agujeros (con una sierra fina, tronzándolas con cuidado) y lija los bordes. Marca las columnas con letras y las filas con números con un rotulador permanente. **Está bien si** los agujeros de las esquinas están enteros. **Error típico:** cortar por una fila de agujeros y dejar la última sin isla.

**Paso 4.2. Piezas bajas de la placa B (5 V).** Suelda F1, D1 (banda donde indica el apartado 2.2), C2, C4. Después, los electrolíticos C1 y C3 (+ a VBAT y +5V respectivamente) y la tira de pines para U2. **Está bien si** al mirar la placa de soldadura (espejo) las patillas coinciden con el dibujo. **Error típico:** D1 al revés.

**Paso 4.3. Comprobación 1 y 2** (apartado 6): sin batería, continuidad y no corto. **No pases a la batería hasta que den bien.**

**Paso 4.4. Primer encendido de la rama de 5 V.** Con U2 pinchado en su sitio, conecta la batería (a través de U1, F1 y S1, apartado 7) y mide **VBAT y +5V**. Detalle en la Comprobación 3.

### Etapa 2. Rama de 12 V (placa B)

**Paso 4.5. MT3608 ya ajustado** (apartado 2.5). Suelda D4 (banda a +12V), FB1, C17, F2, C15 y C16 y la tira de pines del U3. Conecta J1 con sus cables (cables W07 y W08) **con el tapón quitado**.

**Paso 4.6. Comprobación 4.** Con **J1 quitado**: 12 V debe valer 0 V. Con **J1 puesto** (y **sin generador**): 12,0 V y LED rojo D2 encendido. **No hay ningún cable ni generador conectado a la salida de 12 V del mando.**

### Etapa 3. Vigilancia y mando del generador (placa B)

**Paso 4.7. Vigilancia.** Suelda R1, R2, C5, R5, R6, C6 y R3. **Comprobación 5.**

**Paso 4.8. Mando.** Resistencias R10 a R19, R21, R22, FB2, C18, C24, los BC547 Q3 y Q4 y, al final, los IRF9540N Q1 y Q2. **Antes de soldar cada transistor, repasa el apartado 2.3.** Con el tapón puesto y el ESP32 **sin programar**, la salida del mando (HV_IN) debe valer 0 V. **Está bien si** el polímetro marca menos de 2 V (límite `HV_IN_APAGADO_MAX_V` del firmware) y el LED ámbar D3 está apagado. **Error típico:** un transistor al revés y HV_IN sube.

### Etapa 4. Placa A

**Paso 4.9. Placa A.** Suelda R4, R7, R8, R9, R28, R29, Q5, C8, C10, C11, C14; luego C7, C9 y C13 (electrolíticos); por último los **zócalos** del ESP32 y de la Ra-02. **No pinches todavía los módulos.** **Comprobación 6** (antes de pinchar).

**Paso 4.10. Unir A y B con cables** W09 a W17 (apartado 5). **Comprobación 7** (3,3 V y 1,65 V) con el ESP32 pinchado y **sin USB**.

### Etapa 5. Medida (placa B)

**Paso 4.11. ADS1115 y referencia.** Suelda R20, R23 a R26, R32, D5 a D9, C12, C19 a C23 y la tira de U7. **Los dos módulos pegados**: la referencia de 1,65 V y el ADS1115 están en la misma zona de la placa a propósito. **Comprobación 8:** con +3V3 puesto, VBIAS, A0 y A1 valen 1,65 V.

### Etapa 6. Módulos sueltos y avisos

**Paso 4.12.** Suelda a cada módulo suelto (BME280 U6, microSD U8, GPS U9) sus cables de la tabla del apartado 5 y fíjalos a su sitio **cuando estén las piezas impresas** (apartado 11). Del mismo modo, los LED, el zumbador y los interruptores. **Está bien si** `01_i2c` y el resto de programas de [pruebas módulo a módulo](montaje-y-pruebas.md#pruebas-modulo-a-modulo) dan OK.

### Etapa 7. Propulsor y alta tensión (siempre el último)

**Paso 4.13.** Monta el propulsor (apartado 9), las resistencias de la zona de alta tensión (R33-R35, R30, R31) y los cables (apartado 10) **sin conectar nada al generador**.

**Paso 4.14. El generador, lo último.** Solo con el mentor y cuando todo lo demás pasa sus pruebas. Se conectan **primero** la masa (cable W43) y la salida de alta tensión a R33 (W49), y **después** el cable de 12 V (W42), **con el tapón quitado** y el interruptor general apagado. **No se enciende.** Las pruebas con el generador están en [Ensayos del propulsor](montaje-y-pruebas.md#ensayos-del-propulsor-p2-a-p7).

<a id="dibujo-de-cableado"></a>

## Dibujo de cableado

La tabla de cables (apartado 5) dice **qué** se une con **qué**; el dibujo de cableado lo enseña **de un vistazo**. Cada módulo o grupo de piezas es un rectángulo con sus patillas **en el orden real**, y cada cable es una línea que va **de una patilla a otra**, sin empalmes a mitad de camino.

El dibujo no está hecho a mano: lo genera `tools/cableado.py` a partir del esquema (`hardware/redes_previstas.json`) y de la [tabla de cables](#5-tabla-de-cables). La lista de lo dibujado está en [`hardware/cableado.csv`](../hardware/cableado.csv). `tools/comprobar.py` comprueba que **cada línea dibujada es una conexión del esquema** y que **no falta ninguna conexión** entre módulos.

| Dibujo | Qué tiene | Para imprimir |
|---|---|---|
| [Todo el CanSat](img/cableado-cansat.png) ([SVG](img/cableado-cansat.svg)) | Las dos placas, los módulos sueltos y la zona de alta tensión: 109 cables y puentes | A3 apaisado |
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
- **Línea fina** = puente por debajo de la placa: **Ann** en la placa A, **Bnn** en la placa B. **Mnn** = puente corto soldado en el propio módulo (en el BME280, U6, une CSB con 3,3 V y SDO con GND).
- **Rectángulo de rayas** = grupo de piezas pequeñas que van juntas en una placa (por ejemplo «Filtro de la radio: C7 C8»). Debajo del título están las piezas que tiene. Si al lado de la red aparece una pieza entre paréntesis, como «+5V (C14)», el cable se suelda **en la patilla de esa pieza** que está en esa red.
- **Punto gordo** = ahí se separan dos cables que van soldados **a la misma patilla**. Donde dos líneas se cruzan **sin punto, NO están unidas**.
- Encima de cada rectángulo pone **dónde va**: «en la placa A», «en la placa B», «fuera de las placas» o «caja de alta tensión». «libre» = patilla sin conectar; «otra hoja» = esa patilla se usa, pero su cable está en otra hoja.
- **Zona de alta tensión**: el recuadro **violeta de rayas** con el rótulo «⚠ ZONA DE ALTA TENSIÓN (−6 a −8 kV)». Lo que hay dentro se conecta **lo último**, con el interruptor general S1 apagado y el tapón quitado (apartados 4.13, 4.14 y 10).
- **No se dibuja W47** (la malla de cobre que apantalla el generador, unida a GND en un solo punto) porque no es una patilla del esquema. Está en la tabla de cables y en el apartado 10.

### Cómo se usa junto con los dibujos de las placas

Los dibujos de las placas (apartado 3) dicen **dónde** va cada pieza; el de cableado dice **a qué** se une cada patilla. Se usan así:

1. **Primero se sueldan las piezas** en su sitio con el [dibujo de la placa A](img/placa-A-componentes.png) o de la [placa B](img/placa-B-componentes.png) y el [Apéndice A](#apendice-a-posicion-de-cada-pieza-en-las-placas), siguiendo el orden del apartado 4.
2. Para un **rectángulo de rayas**, se buscan sus piezas (las que pone debajo del título) en el dibujo de la placa. En ese dibujo **los puntos de color dicen a qué red va cada patilla**: todas las patillas de una misma red dentro de un grupo se unen por debajo de la placa, con estaño o con un trozo de hilo.
3. Las **líneas finas** (Ann, Bnn) unen grupos y módulos de **la misma placa**: se hacen por la cara de soldadura. Ojo: el dibujo de la [cara de soldadura de la placa A](img/placa-A-soldadura.png) (y de la [placa B](img/placa-B-soldadura.png)) está **en espejo**.
4. Las **líneas gruesas** (Wnn) son los cables que salen de la placa: se cortan, pelan y sueldan como dice el [apartado 2.6](#26-cable-y-fusibles), con la sección y el color de la tabla de cables.
5. Al acabar cada cable o puente, se marca en una copia impresa del dibujo y se comprueba con el polímetro (apartado 6).

**Está bien si** cada línea del dibujo está tachada en la copia impresa y pita con el polímetro, y no pita con GND salvo las negras. **Error típico**: fiarse del color del dibujo para elegir el cable. El dibujo va por redes (rojo = 5 V); el cable de verdad, por la tabla (rojo = batería).

Si cambia el esquema o la tabla de cables, se vuelven a generar con `python tools/cableado.py`.

<a id="5-tabla-de-cables"></a>

## 5. Tabla de cables

Sale de la [tabla de pines, red a red](tabla-de-pines.md). Cada cable une dos patillas **de la misma red**. El script `tools/dibujos.py` comprueba que las patillas de cada fila están de verdad en la red indicada. Está también en [`hardware/tabla-de-cables.csv`](../hardware/tabla-de-cables.csv) (separador `;`).

Se ve dibujada en el [dibujo de cableado](#dibujo-de-cableado), con los mismos números Wnn.

**Convenio de colores** (del cable de verdad; el dibujo de cableado usa otros, por redes): rojo = batería, naranja = +5V, marrón = +3V3, violeta = 12 V al generador, **negro = GND (siempre)**; amarillo y verde = I2C y reloj; azul y blanco = otras señales; gris = medida. Solo el camino de la batería (W01-W07, de 22 AWG), los cables de alta tensión (W44 y W49) y el hilo de la antena (W48) no son de 26 AWG.

**Sección**: casi todo va con cable de silicona de **26 AWG (0,13 mm²)**. El camino de la batería hasta el tapón (W01-W07, hasta 1,85 A del fusible F1) va con **22 AWG (0,33 mm²)**, que está en la lista de materiales. Las **longitudes son estimadas** (distancias entre puntos más la holgura): se rehacen con las piezas reales. La excepción es W48, la antena: mide **165 mm exactos**.

| N.º | De | A | Red | Color | Sección | Long. (mm, est.) | Nota |
|---|---|---|---|---|---|---:|---|
| W01 | BT1.1 (portapilas +) | U1.1 (protección B+) | `BAT+` | rojo | 22 AWG (0,33 mm2) | 60 | Del portapilas a la placa de protección; la celda NO se suelda. |
| W02 | BT1.2 (portapilas -) | U1.2 (protección B-) | `BAT-` | negro | 22 AWG (0,33 mm2) | 60 |  |
| W03 | U1.3 (protección P+) | F1.1 (placa B) | `BAT_PROT` | rojo | 22 AWG (0,33 mm2) | 70 | F1 es el fusible rearmable de 1,85 A. |
| W04 | U1.4 (protección P-) | C1.2 (placa B, GND) | `GND` | negro | 22 AWG (0,33 mm2) | 70 | Aquí nace el GND de todo el CanSat. |
| W05 | F1.2 (placa B) | S1.1 (interruptor general) | `BAT_FUS` | rojo | 22 AWG (0,33 mm2) | 90 | S1 va en la tapa superior. |
| W06 | S1.2 (interruptor general) | C1.1 (placa B) | `VBAT` | rojo | 22 AWG (0,33 mm2) | 90 |  |
| W07 | C1.1 (placa B, VBAT) | J1.1 (tapón de armado) | `VBAT` | rojo | 22 AWG (0,33 mm2) | 90 | J1 accesible desde fuera. |
| W08 | J1.2 (tapón de armado) | F2.1 (placa B) | `BAT_HV` | rojo | 26 AWG (0,13 mm2) | 90 | Rama del propulsor: sin tapón no hay corriente. |
| W09 | C3.1 (placa B, +5V) | U4.15 (placa A, VIN) | `+5V` | naranja | 26 AWG (0,13 mm2) | 100 |  |
| W10 | C3.2 (placa B, GND) | U4.14 (placa A, GND) | `GND` | negro | 26 AWG (0,13 mm2) | 100 |  |
| W11 | U4.30 (placa A, 3V3) | C12.1 (placa B) | `+3V3` | marrón | 26 AWG (0,13 mm2) | 100 | Alimenta ADS1115 y la referencia de 1,65 V. |
| W12 | U4.20 (placa A, GPIO21) | U7.4 (placa B, SDA) | `SDA` | amarillo | 26 AWG (0,13 mm2) | 100 | I2C: no mas largo de lo necesario. |
| W13 | U4.17 (placa A, GPIO22) | U7.3 (placa B, SCL) | `SCL` | verde | 26 AWG (0,13 mm2) | 100 |  |
| W14 | U4.8 (placa A, GPIO25) | R11.1 (placa B) | `HV_ARMAR` | azul | 26 AWG (0,13 mm2) | 100 | Primera orden al transistor Q3/Q1. |
| W15 | U4.9 (placa A, GPIO26) | R14.1 (placa B) | `HV_DISPARO` | blanco | 26 AWG (0,13 mm2) | 100 | Segunda orden al transistor Q4/Q2. |
| W16 | R1.2 (placa B) | U4.2 (placa A, GPIO36) | `BAT_MED` | azul | 26 AWG (0,13 mm2) | 100 | Batería dividida entre 2. |
| W17 | R5.2 (placa B) | U4.3 (placa A, GPIO39) | `TAPON_MED` | azul | 26 AWG (0,13 mm2) | 100 | Detecta el tapón puesto. |
| W18 | R3.2 (placa B) | D2.2 (LED rojo ARMADO, ánodo) | `LED_ARM` | rojo | 26 AWG (0,13 mm2) | 120 | LED visible desde fuera. |
| W19 | D2.1 (LED rojo, cátodo) | C1.2 (placa B, GND) | `GND` | negro | 26 AWG (0,13 mm2) | 120 |  |
| W20 | R21.2 (placa B) | D3.2 (LED ambar GENERADOR, ánodo) | `LED_HV` | naranja | 26 AWG (0,13 mm2) | 120 |  |
| W21 | D3.1 (LED ambar, cátodo) | C2.2 (placa B, GND) | `GND` | negro | 26 AWG (0,13 mm2) | 120 |  |
| W22 | R28.2 (placa A) | D10.2 (LED verde estado, ánodo) | `LED_A` | verde | 26 AWG (0,13 mm2) | 120 |  |
| W23 | D10.1 (LED verde, cátodo) | U4.14 (placa A, GND) | `GND` | negro | 26 AWG (0,13 mm2) | 120 |  |
| W24 | C13.1 (placa A, +5V) | BZ1.1 (zumbador +) | `+5V` | naranja | 26 AWG (0,13 mm2) | 100 | Zumbador ACTIVO de 5 V. |
| W25 | Q5.1 (placa A, colector) | BZ1.2 (zumbador -) | `BZ_C` | blanco | 26 AWG (0,13 mm2) | 100 |  |
| W26 | U4.10 (placa A, GPIO27) | S2.1 (interruptor de radio) | `RADIO_ACTIVA` | azul | 26 AWG (0,13 mm2) | 100 | S2 va en la tapa superior. |
| W27 | S2.2 (interruptor de radio) | U4.14 (placa A, GND) | `GND` | negro | 26 AWG (0,13 mm2) | 100 |  |
| W28 | C13.1 (placa A, +5V) | U9.1 (GPS VCC) | `+5V` | naranja | 26 AWG (0,13 mm2) | 100 | El BN-220 trae su propio cable; si es corto, se alarga. |
| W29 | C13.2 (placa A, GND) | U9.2 (GPS GND) | `GND` | negro | 26 AWG (0,13 mm2) | 100 |  |
| W30 | U4.25 (placa A, GPIO16) | U9.3 (GPS TX) | `GPS_TX` | verde | 26 AWG (0,13 mm2) | 100 | TX del GPS al RX del ESP32. |
| W31 | U4.24 (placa A, GPIO17) | U9.4 (GPS RX) | `GPS_RX` | azul | 26 AWG (0,13 mm2) | 100 |  |
| W32 | C11.1 (placa A, +3V3) | U6.1 (BME280 VCC) | `+3V3` | marrón | 26 AWG (0,13 mm2) | 80 | También sirve para CSB: puente corto en el módulo U6.1-U6.5. |
| W33 | C11.2 (placa A, GND) | U6.2 (BME280 GND) | `GND` | negro | 26 AWG (0,13 mm2) | 80 | También para SDO: puente corto en el módulo U6.2-U6.6 (dirección 0x76). |
| W34 | R8.2 (placa A, SCL) | U6.3 (BME280 SCL) | `SCL` | verde | 26 AWG (0,13 mm2) | 80 |  |
| W35 | R7.2 (placa A, SDA) | U6.4 (BME280 SDA) | `SDA` | amarillo | 26 AWG (0,13 mm2) | 80 |  |
| W36 | C9.1 (placa A, +3V3) | U8.1 (microSD 3V) | `+3V3` | marrón | 26 AWG (0,13 mm2) | 80 |  |
| W37 | C9.2 (placa A, GND) | U8.2 (microSD GND) | `GND` | negro | 26 AWG (0,13 mm2) | 80 |  |
| W38 | U4.11 (placa A, GPIO14) | U8.3 (microSD SCK) | `SD_SCK` | verde | 26 AWG (0,13 mm2) | 80 |  |
| W39 | U4.5 (placa A, GPIO35) | U8.4 (microSD MISO) | `SD_MISO` | amarillo | 26 AWG (0,13 mm2) | 80 | R9 (10 k a 3V3) ya esta en la placa A. |
| W40 | U4.13 (placa A, GPIO13) | U8.5 (microSD MOSI) | `SD_MOSI` | azul | 26 AWG (0,13 mm2) | 80 |  |
| W41 | U4.28 (placa A, GPIO15) | U8.6 (microSD CS) | `SD_CS` | blanco | 26 AWG (0,13 mm2) | 80 |  |
| W42 | FB2.2 (placa B) | U10.1 (generador, +12V) | `HV_IN_F` | violeta | 26 AWG (0,13 mm2) | 130 | El generador se conecta el ULTIMO. Hasta entonces, la punta aislada con termorretractil. |
| W43 | C18.2 (placa B, GND) | U10.2 (generador, GND) | `GND` | negro | 26 AWG (0,13 mm2) | 130 | También se conecta el ultimo. |
| W44 | R35.2 (caja de alta tensión) | X1.1 (hilo) | `HILO` | (cable de alta tensión) | cable de al menos 15 kV + funda (ver lista de materiales) | 90 | Atraviesa la placa separadora. Doble aislamiento. |
| W45 | R31.2 (caja de alta tensión) | R32.1 (placa B) | `VDIV` | gris | 26 AWG (0,13 mm2) | 100 | Aquí la tensión ya es de ~1,65 V (divisor de 20.001). La única R de alta tensión del tramo es R31. |
| W46 | X1.2 (anillo) | R20.1 (placa B) | `ANILLO` | marrón | 26 AWG (0,13 mm2) | 140 | El anillo está a masa a través de R20 y VBIAS; D7 protege. |
| W47 | malla de cobre de U10 (apantallado) | C18.2 (placa B, GND) | `GND` | negro | 26 AWG (0,13 mm2) | 130 | De la nota del esquema (hoja 4): el apantallado se une a GND en UN SOLO punto, sin tocar el cable de -HV. No sale en la tabla de pines. |
| W48 | AE1.1 (antena, hilo flexible) | U5.9 (placa A, Ra-02 ANT) | `ANT` | (el propio hilo de la antena) | hilo flexible de la antena (AE1, lista de materiales) | 165 | Es la antena misma: 165 mm exactos (especificación) desde la soldadura hasta la punta, sin cable añadido (apartado 8.1). NUNCA encender la radio sin ella. |
| W49 | U10.3 (generador, salida −HV) | R33.1 (caja de alta tensión) | `HV_OUT` | (cable de alta tensión) | cable de al menos 15 kV + funda (ver lista de materiales) | 50 | Dentro de la caja de alta tensión. Si el generador trae su cable de salida, se usa ese, recortado. Lejos del cable de 12 V. Se conecta con el generador, antes que W42 (paso 4.14). |

**Antes de dar un cable por bueno**: con el polímetro en continuidad, un extremo en cada patilla: **tiene que pitar**. Después, un extremo en el cable y el otro en GND: **no debe pitar** (salvo los cables de GND).

**Error típico**: soldar dos cables en la misma patilla del ESP32 y que se toquen. Aíslalos con termorretráctil.

<a id="6-comprobaciones-con-el-polimetro"></a>

## 6. Comprobaciones con el polímetro

Los valores se han calculado con el [esquema](../hardware/cansat.pdf) y la [tabla de pines](tabla-de-pines.md). El polímetro tiene su propia resistencia (unos 10 MΩ): mide **un 0,5 % menos** en los divisores de 100 kΩ. Con ±1 % de tolerancia en la lectura es suficiente.

**Cómo se mide.** Punta negra en GND (por ejemplo, la patilla 14 del ESP32 o el pad P− de U1). Punta roja en el punto que se quiere medir.

### Comprobación 1. Sin pilas: continuidad

Polímetro en modo de pitido. **Sin batería y sin USB.**

| Entre | Debe |
|---|---|
| U1.4 (P−), U4.14, U4.29, U2.2, C1.2, C3.2 y U10.2 (cable al generador, extremo suelto) | **Pitar** entre sí: todo es GND |
| S1.1 y S1.2 con S1 en ON | Pitar (y no pitar en OFF) |
| J1.1 y J1.2 con el tapón puesto | Pitar (y no pitar sin él) |
| F1.1 y F1.2, F2.1 y F2.2, FB1.1 y FB1.2, FB2.1 y FB2.2 | Pitar |
| Cada cable de la tabla de cables | Pitar |

**Error típico:** darlo por bueno sin mirar S1 y J1 en las dos posiciones.

### Comprobación 2. Sin pilas: no hay corto

Polímetro en **resistencia** (no en pitido). Punta negra en GND. Con los módulos **sin pinchar**:

| Punto (punta roja) | Valor esperado | Cómo sale |
|---|---|---|
| VBAT (S1.2 o C1.1), J1 quitado | ≈ 200 kΩ (sube despacio al cargarse C1) | R1 + R2 |
| VBAT, J1 puesto | ≈ 100 kΩ | R1 + R2 en paralelo con R5 + R6 |
| BAT_HV (F2.1) | ≈ 200 kΩ | R5 + R6 |
| +5V (C3.1) | **Más de 100 kΩ** y subiendo | Solo condensadores |
| +12V_HV (C16.1) | **Más de 100 kΩ** y subiendo | Solo condensadores y transistores cerrados |
| +3V3 (placa B sola, C12.1) | **2,0 kΩ** | R23 + R24 |
| +3V3 (A y B unidas, S2 cerrado) | **1,7 kΩ** | (R23 + R24) en paralelo con R4 (10 kΩ) |
| VBIAS (C19.1) | **≈ 1 kΩ** (0,9 a 1,0 kΩ) | R24, con R23 + el resto por el otro lado |
| HV_IN (FB2.1) | **≈ 9,2 kΩ** | R22 (10 k) en paralelo con R16 + R17 (122 k) |
| HV_IN_MED (C24.1) | **≈ 18,3 kΩ** | R17 (22 k) en paralelo con R16 + 10 k |
| VDIV (R32.1) respecto a VBIAS | **100 kΩ** (±0,1 %) | R32 |
| ANILLO (R20.1) respecto a VBIAS | **≈ 1 kΩ** (o algo menos) | R20, con el resto del circuito en paralelo |
| HILO y ANILLO | **OL** (no pita): son 2 GΩ de por medio | R30 + R31 |

**Si alguno marca menos de 1 kΩ y no es R23/R24/R4/R20, hay un corto**: revisa puentes de estaño entre islas contiguas con la lupa y desuelda con la malla. **No pongas la batería.**

### Comprobación 3. Con batería: 5 V

Conecta la batería (apartado 7). S1 en ON, **tapón quitado**, ESP32 sin pinchar.

| Qué | Entre | Esperado |
|---|---|---|
| Batería sola | BT1+ y BT− | Entre 3,3 y 4,2 V (4,2 V cargada). Si es menos de 3,3 V, **carga antes** |
| Salida protegida | U1.3 (P+) y U1.4 (P−) | Lo mismo que la batería (±0,05 V) |
| VBAT con S1 en ON | S1.2 y GND | Lo mismo que la batería. Con S1 en OFF: **0 V** |
| Salida del elevador | U2.3 y GND | **5,0 V** (hasta ±5 %, est.) |
| +5V tras el diodo D1 | C3.1 y GND | **4,6 a 5,1 V**: el 1N5817 (D1) quita unas décimas (est.) |

**Si no sale:** apaga, quita la batería y vuelve a la Comprobación 1. **Error típico:** S1 en OFF, o U2 con las patillas en otro orden (apartado 2.4).

### Comprobación 4. Con batería: 12 V

| Qué | Tapón | Esperado |
|---|---|---|
| BAT_HV (F2.1) | quitado | **0 V** y LED rojo D2 apagado |
| BAT_HV | puesto | Lo mismo que VBAT y **LED rojo D2 encendido** |
| BAT_HV_L (C15.1) | puesto | VBAT (menos unas centésimas por F2) |
| +12V_HV (C16.1) | puesto | **12,0 V** (11,9 a 12,1) |
| HV_IN (FB2.1) | puesto, ESP32 sin programa | **0 V** (menos de 2 V) y **LED ámbar D3 apagado** |

El nodo **HV_MEDIO** (entre Q1 y Q2) **no se mide**: queda flotando cuando los dos transistores están cerrados y el polímetro daría un valor sin sentido.

**Error típico:** medir con el generador conectado. **Aquí no hay generador.**

### Comprobación 5. Vigilancia

| Qué | Esperado |
|---|---|
| BAT_MED (R1.2) | **VBAT / 2**: 2,10 V con 4,2 V, 1,85 V con 3,7 V, 1,65 V con 3,3 V (±0,03 V). Es lo que lee GPIO36 |
| TAPON_MED (R5.2) con tapón | **VBAT / 2** (igual que arriba) |
| TAPON_MED sin tapón | **0 V** |

### Comprobación 6. Placa A sin módulos pinchados

Sin batería: **+3V3 a GND ≈ 1,7 kΩ o más** (R4 en paralelo con lo de la placa B si ya está unida) y +5V a GND: **más de 100 kΩ**. No debe pitar nada entre +5V, +3V3 y GND.

### Comprobación 7. Con ESP32 pinchado y **sin USB** (batería + S1)

| Qué | Esperado |
|---|---|
| +3V3 (U4.30) | **3,3 V** (3,2 a 3,4) |
| RADIO_ACTIVA (U4.10) | **0 V** con S2 cerrado (puede emitir); **3,3 V** con S2 abierto |
| VBIAS (C19.1) | **la mitad de +3V3**: 1,65 V (±0,01 V) |

### Comprobación 8. Medida: ADS1115

Con U7 pinchado, +3V3 puesto y **sin generador**: AIN0 (U7.7), AIN1 (U7.8) y A3 (U7.10) valen **1,65 V**; A2 (HV_IN_MED, U7.9) vale **0 V**. Lo que mide el ADS1115 se prueba con los programas `01` y `03` de [pruebas módulo a módulo](montaje-y-pruebas.md#pruebas-modulo-a-modulo); las constantes de medida se ajustan en [calibración](montaje-y-pruebas.md#calibracion).

**Error típico:** olvidar que el ADS1115 mide las entradas respecto a GND y esperar 0 V en vez de 1,65 V.

<a id="7-bateria-proteccion-fusibles-interruptores-y-tapon"></a>

## 7. Batería, protección, fusibles, interruptores y tapón

**Qué se hace.** El camino de la corriente es:

`Batería 18650 (BT1) → placa de protección (U1) → fusible F1 (1,85 A) → interruptor general S1 → VBAT` (y de ahí, dos ramas):
- **Electrónica:** elevador de 5 V → 5 V → regulador del ESP32 → 3,3 V.
- **Propulsor:** `tapón J1 → fusible F2 (0,5 A) → elevador de 12 V → dos transistores en serie → generador`.

**Reglas de la batería 18650 (R3, seguridad)**

1. **No se cortocircuita.** Los extremos se tapan con cinta al guardarla y se transporta en una caja aislante.
2. **No se suelda directamente sobre la celda.** El calor la daña. Se usan los **contactos de muelle o de lámina** de la lista de materiales, montados en el soporte impreso.
3. La celda es **sin protección incorporada**: la protección es U1. Sin U1, no se conecta.
4. **Se carga fuera del CanSat**, con un cargador de Li-ion de 4,2 V (el de la lista de materiales) y **vigilada**, nunca de noche ni sin alguien en la sala.
5. **Última cosa que se conecta** de la electrónica de bajo voltaje. **Primera cosa que se desconecta.**
6. Batería caliente, hinchada o con olor: se desconecta y se lleva a un recipiente no inflamable (arena), fuera del alcance de la gente (esto también está en [seguridad](montaje-y-pruebas.md#seguridad-de-alta-tension)).

**Placa de protección (U1)**: cuatro pads. B+ y B− a la celda; P+ a F1 y P− a GND. Se sueldan los cables a los pads **rápido** (menos de 3 s por pad) y sin tocar el chip.

**Fusibles F1 y F2**: son rearmables (Bourns MF-R185 y MF-R050): si saltan, se enfrían y vuelven a conducir. **Si saltan, no «apañes»: busca el motivo.**

**Interruptores S1 (general, R5) y S2 (radio, R11)**: son deslizantes de 3 patillas; el esquema usa solo dos: la **central y una de los extremos**. Con el polímetro en pitido, desliza y marca cuál extremo da continuidad en cada posición. S1 en ON = corriente. S2 **cerrado = radio permitida** (RADIO_ACTIVA a GND); abierto, la radio no emite.

**Tapón de armado J1**: cabecera de 2 pines con puente. **Puesto = el propulsor puede recibir corriente** y se enciende el LED rojo D2 (sin depender del programa). **Quitado = el generador no tiene corriente aunque falle el programa.** Tiene que ser **fácil de quitar y de ver** y accesible desde fuera.

**Está bien si:** con S1 en OFF no hay tensión en ningún punto; con el tapón quitado, BAT_HV, +12V_HV y HV_IN valen 0 V; con el tapón puesto, el LED rojo luce.

**Error típico:** la batería al revés (el polímetro marca negativo) o un fusible puesto en el sitio del otro.

<a id="8-antenas"></a>

## 8. Antenas

### 8.1. Antena del CanSat (AE1)

![Antena del CanSat](img/antena-cansat.png)

- Es un **hilo flexible de 165 mm** (especificación) soldado a la patilla ANT de la Ra-02 (U5, patilla 9; es el W48 de la tabla de cables) y sujeto a una cuerda del paracaídas.
- **λ = 299.792.458 / 433,5 MHz = 691,6 mm**; un cuarto de onda son **172,9 mm**. Los 165 mm son un 95 % (los hilos reales se acortan un poco; el valor 165 mm es el de la especificación, la reducción es nuestra explicación).
- Si la organización asigna otra frecuencia (P10), se recalcula con la misma fórmula.

**Está bien si** el hilo mide 165 mm desde la soldadura hasta la punta y no hay cable de más enrollado. **Error típico:** **encender la radio sin antena**. Nunca se enciende el Ra-02 sin antena: se estropea.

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
| Separación hilo-anillo | **12 mm** inicial, regulable de **8 a 14 mm** con varillas de nailon (con más de 14 mm no quedarían los 20 mm libres sobre el hilo dentro de los 40 mm de conducto: si P3 pide más, hay que alargar el conducto) |
| Espacio libre sobre el hilo | **20 mm como mínimo** hasta la placa separadora |
| Posición | Hilo por dentro, anillo hacia la tapa inferior |

**Cómo se interpreta.** La separación de 12 mm es la **distancia a lo largo del eje** (el hilo, 12 mm por encima del anillo): en el plano, el hexágono (radio 21 mm) queda dentro del anillo (45 mm). La especificación no dice «hacia arriba» ni «hacia abajo»; lo dibujado es nuestra interpretación y **hay que confirmarla con Ricardo**.

### Paso 9.1. Anillo

**Qué se hace.** Dobla el tubo de aluminio de 4 mm en círculo de 45 mm (usa un cilindro de ese diámetro como molde) **sin aplastarlo**. Une los extremos y lima las rebabas. El ancho necesario son unos 141 mm de tubo. Pasa un trapo por la superficie para quitar el polvo.

**Está bien si** el anillo es redondo, **sin aristas ni puntas** (las aristas favorecen las chispas) y mide 45 mm medidos al centro del tubo. **Error típico:** doblar el tubo con un ángulo y que se aplaste: una arista es una chispa asegurada.

### Paso 9.2. Soporte del hilo (cuando estén las piezas)

Hace falta una pieza impresa que sujete el hilo en un hexágono de 21 mm de lado y se pueda subir o bajar entre 8 y 14 mm sobre el anillo con **varillas M3 de nailon y tuercas**. Esta pieza **aún no existe** (apartado 11).

### Paso 9.3. Tensar el hilo

**Qué se hace (propuesta, a probar).**

1. Corta unos 130 mm de nicrom (la lista de materiales dice «unos 130 mm»).
2. Pásalo alrededor de los seis soportes, **sin pinchar el hilo con los dedos** (se rompe con facilidad y se dobla).
3. Un extremo se **sujeta mecánicamente**: el nicrom casi no acepta estaño con fundente normal, así que no cuentes con soldarlo. Una opción es un tornillo M3 con arandela y tuerca **sin puntas ni aristas** (cubiertas con un poco de pegamento o termorretráctil). **La unión del hilo con el cable de alta tensión está PENDIENTE DE DECIDIR con el mentor.**
4. Tensa hasta que no cuelgue, **sin estirar el hilo**. Un hilo flojo vibra y se acerca al anillo; uno demasiado tenso se rompe. **La tensión correcta es PENDIENTE DE MEDIR.**

**Está bien si** el hilo forma un hexágono tenso en un solo plano, sin nudos que sobresalgan, y no toca nada.

### Paso 9.4. Separación inicial de 12 mm

**Qué se hace.** Con una galga de 12 mm (un trozo de plástico o madera cortado a esa medida, comprobado con el calibre) entre hilo y anillo, aprieta las tuercas de las varillas. Repite la medida en tres puntos (cada 120°).

**Está bien si** la galga de 12 mm entra justa en los tres puntos y el hilo no toca la galga al moverla.

**Error típico:** medir con el hilo flojo. La separación definitiva se decide en la tarea P3 (acercar hasta que salte la chispa y alejar un 25 %), siempre con el mentor.

### Paso 9.5. Comprobar con el polímetro (sin generador)

- **HILO ↔ ANILLO:** sin pitido y **OL** (no hay corto).
- **ANILLO ↔ GND:** entre **1 y 2 kΩ** (R20 en serie con R24; R23 y el resto del circuito quedan en paralelo y bajan la lectura).
- **ANILLO ↔ VBIAS:** **1 kΩ o algo menos** (R20, con el resto del circuito en paralelo).

**Está bien si** salen valores de ese orden y no 0 Ω ni OL. Son lecturas sin alimentación: no esperes la cifra exacta. **Error típico:** hilo y anillo en contacto (pitido): hay que separar y repetir.

<a id="10-apantallado-y-aislamiento-de-la-alta-tension"></a>

## 10. Apantallado y aislamiento de la alta tensión

**Qué manda el esquema** (hoja 4, «Alta tensión y medida»): **20 mm de aire o 3 mm de PLA macizo** hasta cualquier otra pieza; cable con **doble aislamiento**; el **apantallado de cobre del generador se une a GND en un solo punto**, aislado del cable de −HV.

| Elemento | Cómo |
|---|---|
| **Caja de alta tensión** | El generador (42 × 25 × 21 mm) va **de pie** en una caja impresa de paredes de **3 mm de PLA macizo** (propuesta; ver apartados 3 y 11). Solo dentro de la caja van R30, R31 y R33-R35 (**3 × 330 kΩ VR37 = 990 kΩ** en serie en el cable de alta tensión: limitan la corriente si salta una chispa) |
| **Placa separadora** | Separa el conducto (hilo y anillo) de la electrónica. **PLA macizo, de 3 mm como mínimo** (el esquema pide 3 mm; la tabla de masas supone 2,4 mm: **hay una contradicción**, ver apéndice B). Con 20 mm de espacio libre sobre el hilo |
| **Cinta de cobre** | Envuelve el generador. **Un solo cable de masa**, soldado a la cinta (W47), a GND de la placa B. **No cierres la cinta en una espira** y no la unas a nada más |
| **Cinta Kapton** | Entre la cinta de cobre y todo lo demás; en los bordes de la caja; en las uniones donde dos metales podrían tocarse. Resiste el calor de soldar |
| **Cable de alta tensión** | Aislamiento de **15 kV o más** más una funda (silicona o termorretráctil gordo). **No es de 26 AWG** (lista de materiales) |
| **Paso del cable por la placa** | Un agujero para el cable de alta tensión (R35 → hilo) y otro, aparte, para el del anillo; sin que se toquen. **Medidas PENDIENTES** (dependen del cable) |
| **Distancias a respetar** | Entre el cable o las resistencias de alta tensión y **cualquier otra pieza o cable**: 20 mm de aire **o** 3 mm de PLA macizo de por medio |

**Está bien si** el cable no hace curvas cerradas, no cuelga cerca de una pieza metálica y, **con la regla**, mide ≥ 20 mm o hay 3 mm de PLA. **Error típico:** apretar el cable de alta tensión contra la placa B para ahorrar sitio.

**Lo que no se hace:** abrir o modificar el generador; **puentear** el tapón o los transistores; dejar cables de 12 V sueltos y sin aislar cerca de la alta tensión.

<a id="11-piezas-impresas-y-montaje-en-el-cuerpo"></a>

## 11. Piezas impresas y montaje en el cuerpo

> **Las piezas impresas aún no existen (están diseñadas, no impresas).** Hay un primer diseño en Onshape, con sus volúmenes, masas y medidas pendientes, en [`mecanica/README.md`](../mecanica/README.md). Las diseñan Ricardo y Jorge en Onshape. Esta lista es **lo que necesita el montaje**: las medidas de la columna «Se sabe» salen de la especificación o de la lista de materiales; las de «Falta» hay que medirlas. No se da por hecha ninguna pieza.

**Reglas de diseño que valen para todas (est.).** Dejad holgura: unos **0,2 mm** en ajustes deslizantes y **0,3-0,4 mm** en alojamientos de piezas (valor habitual de impresión FDM; **se comprueba con una pieza de prueba corta de la vuestra impresora**). Paredes de **1,2 mm** (la del cuerpo) y **3 mm macizos** donde haya alta tensión. Todos los agujeros de tornillo M3: **3,2 mm** (est.). Imprimid con los ejes de las piezas en vertical cuando haya que resistir los 20 g (R9).

### 11.1. Lista de piezas a diseñar

| Pieza | Se sabe | Falta |
|---|---|---|
| **Cuerpo** | Ø exterior 66 mm, interior 63,6 mm (pared 1,2 mm). Altura de la parte impresa: 113 mm en total (40 mm de conducto + 73 mm de electrónica; el límite es 115 mm) | Cómo se unen cuerpo y tapas (rosca, tornillos); dónde van las ventanas |
| **Tapa superior** | 2 mm (est. de `masa.py`). Lleva **S1** y **S2** (R5 y R11), los **tres LED** (D2, D3, D10) y el enganche | Tamaño de los agujeros de los interruptores y de los LED (3 o 5 mm: se decide); posición del enganche; paso de la antena (hilo de 0,5 mm² aprox.) |
| **Tapa inferior con rejilla** | 2 mm, 50 % de abertura (`masa.py`) | Dibujo de la rejilla; cómo se fija |
| **Placa separadora** | PLA macizo; 3 mm (esquema) o 2,4 mm (`masa.py`) | **Grosor definitivo**; paso para el cable de alta tensión (Ø según el cable) y para el del anillo; cómo se fija al cuerpo |
| **Conducto: salidas en laberinto** | Los 40 mm inferiores del cuerpo; rejilla abajo y **salidas laterales en laberinto** | Altura y forma de las salidas (en `masa.py`, 4 g de laberinto) |
| **Soporte del hilo (marco hexagonal)** | Hexágono de 21 mm de lado (126 mm de perímetro), a 20 mm bajo la placa separadora; regulable de 8 a 14 mm con **varillas M3 de nailon** | Número y forma de los soportes del hilo; agujeros para las varillas (3,2 mm) |
| **Soporte del anillo** | Anillo de 45 mm de diámetro, tubo de 4 mm, a 12 mm bajo el hilo (est. posición exacta) | Forma del encaje del tubo (Ø 4 mm + 0,3 mm de holgura) |
| **Alojamiento de la 18650** | Celda **18 mm × 65 mm** sin protección, de pie; hay 70,6 mm entre la placa separadora y la tapa (est.) | Diámetro real de la celda (**PENDIENTE DE MEDIR**); contactos de los dos extremos (muelle y chapa) que caben en los ~5,6 mm de margen; salida de los cables |
| **Ranuras o soportes de las dos placas** | Placa de FR4 de 1,6 mm (`masa.py`); placas propuestas de 22 × 26 agujeros (≈ 57 × 67 mm) a 15 mm del eje (suposición) | Ancho de la ranura (1,6 mm + holgura, est. 2 mm); si se atornillan con las varillas M3 de acero |
| **Caja de alta tensión** | Generador de **42 × 25 × 21 mm**; paredes de **3 mm macizas**; exterior propuesto 31 × 27 mm, 48 mm de alto | Qué lado del generador es el largo y por dónde salen sus cables; **medida real del generador (PENDIENTE: la ficha no se ha abierto)**; paso de los cables |
| **Soporte del GPS** | BN-220: 22 × 20 × 6 mm, con vista al cielo (arriba, bajo la tapa) | Cómo sale su cable |
| **Soporte del BME280** | Módulo pequeño; necesita **entrada de aire** (agujeros en la pared) y estar lejos del calor del elevador | Medidas del módulo |
| **Soporte de la microSD** | Módulo de 3 V; hay que poder **sacar la tarjeta** | Medidas del módulo y posición del acceso |
| **Soporte de la placa de protección U1** | 4 pads; pequeña | Medidas |
| **Alojamiento del zumbador** | Zumbador activo de 12 mm | Agujero para el sonido |
| **Ventana del USB del ESP32** | Hay que poder programar y leer sin desmontar todo | Tipo de conector (PENDIENTE DE MEDIR) y posición |
| **Tapa o ventana del tapón J1** | **Accesible desde fuera**, fácil de ver y de quitar | Medidas del puente (jumper) y de la cabecera de 2 pines |
| **Pasos para la antena y la cuerda** | Antena de 165 mm sujeta a una cuerda del paracaídas (especificación) | Agujeros y anclaje de la cuerda en el cuerpo (**PENDIENTE**) |
| **Sujeción del lastre** | Solo si el CanSat pesa menos de 300 g (con la masa nominal no hace falta); lejos de la alta tensión | Forma y lugar, si hace falta (apartado 14) |

### 11.2. Pasos de montaje: «cuando estén las piezas»

Estos pasos **no se pueden hacer todavía**. Quedan escritos como guion; se rehacen con las piezas reales.

1. **Cuando estén las piezas:** comprobar cada pieza impresa con el calibre contra la lista de arriba y anotar las diferencias.
2. **Cuando estén las piezas:** montar la **tapa inferior** y la **placa separadora** y comprobar que el conducto mide 40 mm por dentro y que entran hilo, anillo y los 20 mm libres.
3. **Cuando estén las piezas:** fijar el anillo y el soporte del hilo, ajustar los 12 mm (apartado 9). **Todavía sin cables de alta tensión.**
4. **Cuando estén las piezas:** meter la **batería** con su soporte y comprobar que se saca y se mete con facilidad (R4: batería fácil de cambiar).
5. **Cuando estén las piezas:** deslizar las placas A y B en sus ranuras o atornillarlas. Comprobar que **no se tocan** con la batería ni con la pared.
6. **Cuando estén las piezas:** instalar los módulos sueltos (GPS arriba, BME280 con aire, microSD con acceso, U1) y atar los cables con bridas **sin tirar de ellos**.
7. **Cuando estén las piezas:** montar S1, S2, los tres LED, el zumbador y J1 en la tapa o la ventana, y soldar sus cables.
8. **Cuando estén las piezas:** montar la **caja de alta tensión** con el generador **desconectado**, y los cables de alta tensión (apartado 10).
9. **Cuando estén las piezas:** cerrar el cuerpo, comprobar la altura total (**≤ 115 mm**, sin contar antena, enganche ni paracaídas) y repetir **todas** las comprobaciones del apartado 6 con el CanSat cerrado.
10. **R9 (aguantar 20 g):** todo sujeto, tornillos con una gota de barniz, cables atados con bridas. Se agita el CanSat cerrado: **no debe sonar nada suelto**.

**Está bien si** cada paso se puede repetir sin herramientas especiales. **Error típico:** cerrar el cuerpo antes de hacer las pruebas del apartado 6.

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

**Cálculo orientativo (est.).** Para bajar a 9 m/s con una masa de unos 0,31 kg, el área necesaria es `A = 2·m·g / (ρ·Cd·v²)`. Con ρ = 1,225 kg/m³ y un coeficiente de arrastre Cd de 0,75 a 1,0 **(supuesto, no medido)** sale un círculo de unos **28 a 32 cm**. `masa.csv` supone 4,4 g de tela a 48 g/m² (0,092 m², círculo de unos 34 cm). **El diámetro definitivo, el número de cuerdas y la forma se deciden con un ensayo de caída: PENDIENTE.**

**Qué se hace.** Cose o une (con cinta adhesiva para velas) las cuerdas al paño; sujétalas al giratorio y este al mosquetón; engancha el mosquetón al **enganche del CanSat**. **Dónde y cómo va el enganche en el cuerpo: PENDIENTE (apartado 11).** La antena de 165 mm se sujeta a una de las cuerdas.

**Ensayo de R7.** Cuelga un peso de **5,1 kg** del paracaídas sujeto al enganche del CanSat y comprueba que **no se suelta ni se rompe nada**.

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

| Caso | Masa |
|---|---|
| Nominal | **311,8 g** (`python tools/masa.py`, con las placas de esta guía y la caja del generador) |
| Intervalo probable | 300 a 326 g |
| Todas las piezas en su mínimo / su máximo | 262,7 g / **375,9 g: pasa de 350 g** |
| **Exigido por R2** | **300 a 350 g con paracaídas** |
| Lastre previsto | Probablemente ninguno. Lo que hay que vigilar es **no pasar de 350 g** (ver la [especificación](especificacion.md#reparto-de-masa-est)) |

**Qué se hace.**

1. **Pesa cada pieza al recibirla** (P9) y escribe el valor en [`hardware/masa.csv`](../hardware/masa.csv): pon **el mismo número** en `min`, `nominal` y `max` cuando es medida real.
2. Ejecuta `.venv/Scripts/python.exe tools/masa.py` (en Windows, desde la carpeta del proyecto): da el nominal, los intervalos y «Lastre necesario si sale nominal».
3. Con el CanSat **completo y con paracaídas**, pésalo.
4. Si pesa menos de 300 g, añade lastre hasta unos **310 g**. Si pesa más de 340 g, recortad antes de seguir: hacer la caja del generador con paredes de 3 mm solo donde falten 20 mm de aire (unos 7 g menos), quitar una varilla de acero (6 g), adelgazar los soportes (4-6 g) o usar una celda 18500 (unos 13 g menos).

**Balanza.** Para las piezas pequeñas está la balanza de **0,001 g** de la lista de materiales. **Aguanta 200 g**: no sirve para el CanSat entero (300-350 g). Para el CanSat entero está la **balanza de 500 g y 0,1 g** de la lista de materiales (preguntad antes si el instituto ya tiene una).

**Dónde poner el lastre (propuesta).**
- **Sujeto con tornillo o pegamento**: nada suelto (R9: 20 g).
- **Cerca del eje y de la placa separadora**, en la zona de la batería, **nunca en el conducto ni cerca del hilo**, y **a 20 mm de aire o 3 mm de PLA** de cualquier pieza de alta tensión (es metal).
- Se comprueba que el CanSat cuelga **recto** colgado del enganche (si cuelga torcido, se corrige el lugar del lastre). **El centro de masas real: PENDIENTE DE MEDIR.**

**Nota.** La caja de alta tensión propuesta (paredes de 3 mm macizas) pesaría **unos 19 g si es toda maciza** (volumen de las paredes de 31 × 27 × 45 mm menos el interior de 25 × 21 × 42 mm, PLA a 1,24 g/cm³: cálculo nuestro). Ya está en `masa.csv` (12-19 g).

**Está bien si** el CanSat completo pesa **entre 300 y 350 g** (mejor unos 310 g, para dejar margen) en la balanza. **Error típico:** pesarlo sin el paracaídas, o con la batería a medias montada.

<a id="15-cargar-el-programa"></a>

## 15. Cargar el programa

La instalación de herramientas y la carga de programas están en [instalación](instalacion.md). **No se repite aquí.**

> **NUNCA cargues un programa con el tapón de armado puesto ni con el generador conectado.** Al cargar, la placa se reinicia y sus pines pasan por estados raros. Antes de conectar el USB: **tapón quitado** y **generador desconectado**.

**Está bien si** el LED rojo D2 está **apagado** antes de enchufar el USB. Si luce, **para**: el tapón está puesto.

<a id="16-comprobacion-final-antes-del-lanzamiento"></a>

## 16. Comprobación final antes del lanzamiento

Marcad cada casilla. Si algo falla, **no se lanza**.

**Físico**

- [ ] Altura total ≤ 115 mm; diámetro ≤ 66 mm. Nada sobresale por los lados (R1).
- [ ] Antena (165 mm), enganche y paracaídas plegado no pasan de 45 mm por arriba.
- [ ] Peso entre **300 y 350 g con paracaídas** (R2), pesado en una balanza adecuada.
- [ ] El peso de 5,1 kg del ensayo de R7 se aguantó (50 N).
- [ ] Todo sujeto: sin nada suelto al agitar (R9).
- [ ] La batería se cambia con facilidad (R4).

**Electrónica**

- [ ] S1 (general, R5) y S2 (radio, R11) accesibles desde fuera y comprobados en las dos posiciones.
- [ ] Con el **tapón quitado**: BAT_HV, +12V_HV y HV_IN valen 0 V; LED rojo apagado.
- [ ] Con el tapón puesto: LED rojo encendido; 12,0 V; HV_IN 0 V.
- [ ] BAT_MED = VBAT/2; +5V entre 4,6 y 5,1 V; +3V3 de 3,2 a 3,4 V; VBIAS = +3V3/2.
- [ ] Las pruebas `01` a `08` de [pruebas módulo a módulo](montaje-y-pruebas.md#pruebas-modulo-a-modulo) dan OK **con el CanSat cerrado**.
- [ ] Batería cargada (4,2 V).
- [ ] La microSD está vacía o con espacio, en FAT32.
- [ ] Frecuencia de radio **asignada por la organización** puesta en `config.h` (R10, P10) y la misma en tierra.

**Alta tensión** (siempre con el mentor; ver [seguridad](montaje-y-pruebas.md#seguridad-de-alta-tension))

- [ ] Permiso de la organización para volar con alta tensión (P1) **o** Plan B: volar **sin el tapón** (D10).
- [ ] Hilo tenso, separación según la tarea P3, nada metálico cerca, cable sin cortes, 20 mm de aire o 3 mm de PLA.
- [ ] Generador **bien sujeto**, conectado **el último**.
- [ ] Varilla de descarga a mano; descarga hecha tras cada prueba.

**Estación de tierra**

- [ ] Yagi montada y con la antena conectada **antes** de encender (apartado 8.2).
- [ ] Recibe tramas del CanSat y el botón de **apagar el propulsor** funciona.

**Antes de despegar**

- [ ] Hoja de [El día del lanzamiento](montaje-y-pruebas.md#el-dia-del-lanzamiento) repasada.

<a id="apendice-a-posicion-de-cada-pieza-en-las-placas"></a>

## Apéndice A. Posición de cada pieza en las placas

La posición es **la de la propuesta de este documento**; las letras y números son los de la cara de componentes (columna A a V, fila 1 a 26). «Todas las patillas» van en el orden de las patillas 1, 2, 3...

### Placa A

| Pieza | Valor | Patilla 1 en el agujero | Todas las patillas |
|---|---|---|---|
| C7 | 47 uF 16 V | P2 | P2, Q2 |
| C8 | 100 nF | O4 | O4, Q4 |
| C9 | 47 uF 16 V | E25 | E25, F25 |
| C10 | 100 nF | A24 | A24, C24 |
| C11 | 100 nF | L24 | L24, N24 |
| C13 | 47 uF 16 V | I25 | I25, J25 |
| C14 | 100 nF | R4 | R4, T4 |
| Q5 | BC547B | S2 | S2, T2, U2 |
| R4 | 10 k | U4 | U4, U5 |
| R7 | 4,7 k | O24 | O24, O25 |
| R8 | 4,7 k | P24 | P24, P25 |
| R9 | 10 k | V23 | V23, V24 |
| R28 | 330 | V4 | V4, V5 |
| R29 | 4,7 k | O5 | O5, O6 |
| U4 | ESP32 DevKit 30 pines | E22 | fila de arriba (patillas 16 a 30): E12 a S12; fila de abajo (patillas 1 a 15): E22 a S22 |
| U5 | Ra-02 (SX1278) | E8 | E8, F8, G8, H8, I8, J8, K8, L8 |

### Placa B

| Pieza | Valor | Patilla 1 en el agujero | Todas las patillas |
|---|---|---|---|
| C1 | 100 uF 16 V | E2 | E2, F2 |
| C2 | 100 nF | R1 | R1, T1 |
| C3 | 100 uF 16 V | I2 | I2, J2 |
| C4 | 100 nF | R2 | R2, T2 |
| C5 | 100 nF | P15 | P15, R15 |
| C6 | 100 nF | K16 | K16, M16 |
| C12 | 100 nF | D20 | D20, F20 |
| C15 | 100 uF 16 V | L6 | L6, M6 |
| C16 | 100 uF 25 V | P6 | P6, Q6 |
| C17 | 100 nF 50 V | T10 | T10, V10 |
| C18 | 100 nF 50 V | T11 | T11, V11 |
| C19 | 10 uF 16 V | E22 | E22, F22 |
| C20 | 100 nF | A20 | A20, C20 |
| C21 | 1 uF | A21 | A21, C21 |
| C22 | 10 nF | A22 | A22, C22 |
| C23 | 100 nF | A23 | A23, C23 |
| C24 | 100 nF | P12 | P12, R12 |
| D1 | 1N5817 | U1 | U1, U2 |
| D4 | P6KE15A | T12 | T12, T13 |
| D5 | 1N4148 | T18 | T18, T19 |
| D6 | 1N4148 | U18 | U18, U19 |
| D7 | P6KE18CA | V18 | V18, V19 |
| D8 | 1N4148 | T20 | T20, T21 |
| D9 | 1N4148 | U20 | U20, U21 |
| F1 | Rearmable 1,85 A | A1 | A1, C1 |
| F2 | Rearmable 0,5 A | P10 | P10, R10 |
| FB1 | Ferrita | S12 | S12, S13 |
| FB2 | Ferrita | U14 | U14, U15 |
| Q1 | IRF9540N | L9 | L9, M9, N9 |
| Q2 | IRF9540N | L12 | L12, M12, N12 |
| Q3 | BC547B | S6 | S6, T6, U6 |
| Q4 | BC547B | S8 | S8, T8, U8 |
| R1 | 100 k | V14 | V14, V15 |
| R2 | 100 k | N16 | N16, N17 |
| R3 | 1 k | V1 | V1, V2 |
| R5 | 100 k | O16 | O16, O17 |
| R6 | 100 k | P16 | P16, P17 |
| R10 | 10 k | U12 | U12, U13 |
| R11 | 4,7 k | V12 | V12, V13 |
| R12 | 47 k | P13 | P13, P14 |
| R13 | 10 k | Q13 | Q13, Q14 |
| R14 | 4,7 k | R13 | R13, R14 |
| R15 | 47 k | K14 | K14, K15 |
| R16 | 100 k | S14 | S14, S15 |
| R17 | 22 k | T14 | T14, T15 |
| R18 | 1 k | L14 | L14, L15 |
| R19 | 1 k | M14 | M14, M15 |
| R20 | 1 k 0,1 % | C24 | C24, C25 |
| R21 | 4,7 k | N14 | N14, N15 |
| R22 | 10 k | O14 | O14, O15 |
| R23 | 1 k 0,1 % | A24 | A24, A25 |
| R24 | 1 k 0,1 % | B24 | B24, B25 |
| R25 | 1 k | D24 | D24, D25 |
| R26 | 1 k | E24 | E24, E25 |
| R32 | 100 k 0,1 % | F24 | F24, F25 |
| U2 | U3V16F5 | M4 | M4, N4, O4 |
| U3 | MT3608 a 12,0 V | D5 | D5, J5, D19, J19 |
| U7 | ADS1115 (0x48) | H26 | H26, I26, J26, K26, L26, M26, N26, O26, P26, Q26 |

<a id="apendice-b-que-falta-por-decidir-o-medir"></a>

## Apéndice B. Qué falta por decidir o medir

| Qué | Dónde se menciona |
|---|---|
| Separación entre las dos filas de pines del ESP32 y altura real con zócalos | 3 |
| Tamaño real de Ra-02, ADS1115, MT3608, microSD, BME280, U1 | 3, 11 |
| Orden de patillas del Pololu U3V16F5 en vuestro módulo | 2.4 |
| Modelo concreto de los contactos de la 18650 (en la lista, sin tienda) | 7, 11 |
| Diámetro real de la celda | 11 |
| Unión del hilo de nicrom con el cable de alta tensión; tensión del hilo | 9 |
| Adaptación de la Yagi a 50 Ω; método de ajuste; dipolo estimado | 8.2 |
| Grosor de la placa separadora (3 mm esquema, 2,4 mm masa) | 10, 11 |
| Piezas impresas (todas) | 11 |
| Posición y forma del enganche; diámetro del paracaídas | 12 |
| Centro de masas real | 14 |
| Medida real del generador y orientación | 11 |
| Posición del anillo sobre la rejilla (unos 8 mm de sobra); sentido del hilo respecto al anillo | 9 |
