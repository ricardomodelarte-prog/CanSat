**Critical Design Review (CDR)**

CanSat Spain 2026-2027

**Equipo Newton\_CanSat**

Misión secundaria: un propulsor iónico en la atmósfera

Ricardo, Jorge, Mikel, Agustín, Pablo y Jaime · 1.º de Bachillerato

Mentor: Andrés Cidoncha · IES Isaac Newton, Madrid · Comunidad de Madrid

Borrador de trabajo del 24 de diciembre de 2026

| NOTA PARA EL EQUIPO: QUITAR ESTE CUADRO ANTES DE ENTREGAR |
| :---- |
| Este borrador se ha preparado con ayuda de una herramienta de IA a partir del PDR, la especificación y el repositorio. Las bases piden que la CDR la escriba el alumnado: **cada apartado hay que comprobarlo y reescribirlo con vuestras palabras**. Todavía no hay nada montado ni ensayado. Lo que falta está marcado así: \[PENDIENTE: qué dato, quién y con qué prueba\]. Revisión propuesta según el reparto del PDR: **Ricardo:** 1, 3.1 a 3.4 y 9.2 · **Jorge:** 3.8 y pruebas 6.7 y 6.8 · **Mikel:** 3.7, 4, 7 y pruebas 6.2 y 6.10 · **Agustín:** 2.2, 2.3, 3.5, 3.6 y pruebas 6.3 a 6.6 · **Pablo:** 2.1, 5, 8, 9.1, 10 y coordinación · **Jaime:** 11 y revisión de estilo. El mentor orienta y revisa la seguridad, pero no redacta. Al terminar, añadid los números de página (Insertar \> Números de página) y cambiad el índice por el automático (Insertar \> Índice). |

# **Índice**

1\. Introducción y equipo  
2\. Objetivos de la misión  
3\. Diseño del CanSat  
4\. Estación de tierra y comunicaciones  
5\. Cumplimiento de los requisitos técnicos  
6\. Pruebas y resultados  
7\. Análisis de los datos  
8\. Operaciones de la misión  
9\. Planificación y problemas abiertos  
10\. Presupuesto  
11\. Difusión y patrocinio  
12\. Bibliografía

# **1\. Introducción y equipo**

## **1.1 El proyecto y su estado**

Nuestro CanSat baja en paracaídas a unos 9 m/s. Durante la caída mide la temperatura y la presión y las envía por radio cada segundo (misión primaria). En la parte de abajo lleva un propulsor iónico, que empuja el aire con electricidad y sin piezas móviles. Lo encendemos y apagamos cada 2 s para estudiar cómo le afecta la densidad del aire (misión secundaria).

El diseño eléctrico, el programa y el modelo 3D de las piezas están hechos. **El CanSat no está montado y no se ha hecho ningún ensayo con piezas reales.** Por eso cada cifra lleva su origen: **(med.)** medida por nosotros, **(calc.)** calculada, **(ficha)** dato del fabricante o del vendedor y **(sup.)** supuesta. A día de hoy no hay ninguna cifra (med.).

## **1.2 Equipo y responsabilidades**

| Quién | Responde de | Suplente propuesto | Horas (centro / fuera) |
| :---- | :---- | :---- | :---- |
| Ricardo | Diseño mecánico 3D (Onshape) e integración | Jorge | \[PENDIENTE: horas, Ricardo, diario\] |
| Jorge | Paracaídas y apoyo en diseño 3D | Ricardo | \[PENDIENTE: horas, Jorge, diario\] |
| Mikel | Programa, estación de tierra y tratamiento de datos | Pablo | \[PENDIENTE: horas, Mikel, diario\] |
| Agustín | Física del propulsor, hipótesis y calidad de los datos | Ricardo | \[PENDIENTE: horas, Agustín, diario\] |
| Pablo | Misión primaria, presupuesto y documentación | Mikel | \[PENDIENTE: horas, Pablo, diario\] |
| Jaime | Difusión, patrocinio y vídeo | Jorge | \[PENDIENTE: horas, Jaime, diario\] |

El mentor, profesor de Tecnología e Ingeniería, orienta al equipo y está presente en todas las pruebas con alta tensión.

\[PENDIENTE: qué ha hecho cada alumno y qué ayuda externa se ha usado, incluida la IA; todo el equipo; con el diario de trabajo\]

## **1.3 Qué ha cambiado desde el PDR**

| En el PDR | Ahora | Por qué |
| :---- | :---- | :---- |
| Hilo a 15-20 kV | 6-8 kV negativos | Con más tensión no caben las distancias de seguridad en 66 mm |
| Generador de 3,7 V | Ionizador de 12 V con elevador regulado | El de 3,7 V da pulsos. Además, al gastarse la batería cambiaría la tensión y taparía el efecto buscado |
| Se mide la corriente | Se miden corriente y tensión | Un 1 % menos de tensión baja la corriente un 3-5 % (calc.) |
| Propulsor sin posición fijada | Abajo, dentro de un conducto | El viento de la caída altera la medida |
| Empuje a presión normal | También en campana de vacío | En vuelo el empuje es demasiado pequeño para medirlo |
| Balanza de 0,01 g | Balanza de 0,001 g | Esperamos 0,1-0,2 g (calc.): con 0,01 g el error sería del 5-10 % |
| Arduino Nano o ESP32 | ESP32 | Trabaja a 3,3 V como los módulos y tiene más memoria y dos núcleos |
| Encendido solo por programa | Tapón de armado, dos transistores y programa | Un fallo del programa no debe poder encender el propulsor |
| 155 € en total | 395,84 € lo que vuela | El PDR era una estimación; ahora hay precios de tienda y paquetes completos |

## **1.4 Recomendaciones recibidas sobre el PDR**

\[PENDIENTE: recomendaciones de la organización y respuesta a cada una; Pablo; al recibir la evaluación del PDR\]

| Recomendación | Qué hemos cambiado | Dónde se ve en este informe |
| :---- | :---- | :---- |
|  |  |  |
|  |  |  |

# **2\. Objetivos de la misión**

## **2.1 Misión primaria**

Medir la temperatura del aire y la presión durante el descenso, enviarlas a tierra al menos una vez por segundo y recuperar el CanSat entero. Usamos un sensor BME280, que también mide la humedad. Con la presión *p* y la presión del suelo *p*0, medida justo antes de volar, calculamos la altura:

*h* \= 44.330 · \[1 − (*p* / *p*0)0,1903\]

Ejemplo (calc.): si *p*0 \= 1.013 hPa y *p* \= 954 hPa, *h* ≈ 500 m. La velocidad sale de cómo cambia la altura con el tiempo. Dibujaremos la altura frente al tiempo y la temperatura frente a la altura.

## **2.2 Misión secundaria: pregunta e hipótesis**

**Pregunta.** ¿Cómo cambia el rendimiento de un propulsor iónico cuando el aire es menos denso?

**Cómo funciona.** Un hilo muy fino a miles de voltios carga las moléculas de aire que tiene al lado (efecto corona). Esos iones van hacia un anillo de aluminio unido a masa y, al chocar con el resto del aire, lo empujan. Por la tercera ley de Newton, el propulsor recibe un empuje en sentido contrario. El modelo más sencillo es:

*T* \= *I* · *d* / *μ*

*T* es el empuje (N), *I* la corriente (A), *d* la separación entre hilo y anillo (m) y *μ* la movilidad de los iones, que indica con qué facilidad avanzan. Con *I* \= 30 µA, *d* \= 12 mm y *μ* \= 2·10−4 m²/(V·s) salen *T* \= 1,8 mN (calc.), como el peso de 0,18 g.

**Hipótesis.** En aire menos denso hay menos choques y *μ* aumenta. Por tanto, *T*/*I* debe bajar **en la misma proporción que la densidad**. Calculamos la densidad del aire seco con *ρ* \= *p* / (287 · *T*aire), con *p* en Pa y la temperatura en K.

**Dónde se comprueba.** En vuelo el empuje sería unas 1.800 veces menor que el peso y no se puede medir. Por eso el experimento tiene dos partes:

|  | En vuelo | En tierra, en campana de vacío |
| :---- | :---- | :---- |
| Medimos | Corriente, tensión, presión, temperatura y humedad | Lo mismo y, además, el empuje |
| Responde a | Si el propulsor funciona cayendo, cómo cambia su corriente y si molesta a la radio | Si *T*/*I* baja como la densidad. **Aquí se comprueba la hipótesis** |

**Predicción para el vuelo.** A tensión constante, un 1 % menos de densidad *sube* la corriente cerca de un 2 % (calc.), porque los iones se mueven mejor. Lo que debe bajar es *T*/*I*.

## **2.3 La altura de suelta cambia lo que podemos demostrar**

No sabemos todavía desde qué altura se soltará en Madrid. Estos valores son calculados, con una caída a 9 m/s:

| Altura | La densidad baja | Caída | Ciclos de 4 s | Ciclos de 1 s |
| :---- | :---- | :---- | :---- | :---- |
| 100 m | 0,9-1,0 % | 11 s | 1 | 8 |
| 120 m | 1,1-1,2 % | 13 s | 1 | 10 |
| 500 m | 4,6-4,9 % | 56 s | 12 | 52 |
| 1.000 m | 9,0-9,6 % | 111 s | 26 | 108 |

Por debajo de unos 250 m usaremos el «perfil bajo»: 0,5 s encendido y 0,5 s apagado. Con una suelta a 100 m la hipótesis **no** se puede comprobar en vuelo. El vuelo sería una demostración técnica y la respuesta saldría de la campana. \[PENDIENTE: altura y medio de lanzamiento; mentor y Pablo; consulta escrita a la organización, P12\]

## **2.4 Cuándo consideraremos que la misión ha salido bien**

> * **Mínimo:** datos de temperatura y presión recibidos, sus gráficas y el CanSat recuperado.  
> * **Demostración técnica:** el propulsor funciona cayendo y no aumentan las tramas de radio perdidas.  
> * **Completo:** gráfica de *T*/*I* frente a la densidad con su incertidumbre, confirme o no la hipótesis.

# **3\. Diseño del CanSat**

## **3.1 Diagrama de bloques**

| Energía | Control y datos | Propulsor |
| :---- | :---- | :---- |
| Batería 18650 ↓ protección y fusible F1 (1,85 A) ↓ interruptor general ↓ elevador a 5 V ↓ regulador a 3,3 V → ESP32 y módulos | BME280 y GPS → **ESP32** ESP32 → tarjeta microSD ESP32 ↔ radio LoRa ↔ estación de tierra ESP32 → zumbador y LED Interruptor de radio → ESP32 | Batería → tapón de armado → fusible F2 (0,5 A) → elevador a 12 V ↓ dos transistores en serie ↓ ionizador (−6 a −8 kV, ficha) ↓ hilo → aire → anillo a masa ↓ medida: ADS1115 → ESP32 |

## **3.2 Diseño mecánico**

El cuerpo es un cilindro de PLA impreso, de 66 mm de diámetro exterior, 63,6 mm interior y 115 mm de alto con las tapas. Los 40 mm de abajo forman el conducto del propulsor. Encima, separados por una placa de PLA, van 68 mm de electrónica (de 43 a 111 mm): la batería de pie, el generador en su caja aislante y dos placas a medida (PCB) de 50,8 × 61 mm y 1,0 mm de grueso. El paracaídas tira de dos varillas M3 de acero, que llevan el esfuerzo de una tapa a la otra. El paracaídas plegado y la antena van arriba, dentro de los 45 mm extra que permite R1.

![Corte lateral](../docs/img/corte-lateral.png)

![Planta](../docs/img/planta.png)

![Interior en 3D](../mecanica/render/imagenes-v4-pcb/02-interior-transparente.png)

Figura 1\. Corte lateral, planta e interior en 3D (diseño, no son fotos; las medidas son de fabricantes y vendedores, sin comprobar con las piezas).

El diseño tiene 8 piezas impresas con sus medidas como parámetros. En el modelo 3D, con las medidas de los fabricantes, no choca nada (comprobado en el ordenador, no con piezas reales).

\[PENDIENTE: foto del CanSat montado y medidas con calibre; Ricardo y Jorge; montaje, P8\]

## **3.3 Masa**

| Parte | Prevista (calc., ficha o sup.) | Pesada (med.) |
| :---- | :---- | :---- |
| Batería, protección, contactos y fusible | 48,8 g |  |
| Electrónica, dos PCB, soldaduras, cables y conector J2 | 61,0 g |  |
| Alta tensión, sin la caja (va con el PLA) | 47,4 g |  |
| Propulsor | 5,0 g |  |
| Las 8 piezas de PLA | 121,5 g |  |
| Varillas, tuercas, silicona, barniz y pegamento | 23,3 g |  |
| Paracaídas y enganche | 15,0 g |  |
| **Total** | **322,0 g (probable: 314-333 g)** | \[PENDIENTE: masas; Ricardo; báscula, P9\] |

Todas estas masas son calculadas: cambiarán cuando pesemos las piezas. Con 322 g quedarían 28 g hasta el máximo. Si todas las piezas de la tabla saliesen en su valor más alto a la vez, serían 369 g y **no cumpliríamos R2**. Pesaremos cada pieza al recibirla. Si el conjunto pasa de 340 g recortaremos en este orden: celda 18500 en lugar de 18650 (unos 13 g) y paredes altas de la caja del generador más finas (unos 2 g). Con los dos, el peor caso quedaría en unos 354 g, todavía por encima. La varilla ya no se puede quitar: sujeta el paracaídas.

## **3.4 Diseño eléctrico y consumo**

| Componente | Para qué sirve |
| :---- | :---- |
| ESP32 de 30 pines | Lee los sensores, guarda, transmite y controla el propulsor |
| BME280 | Presión, temperatura y humedad, con el sensor en contacto con el aire de fuera |
| GPS BN-220 y zumbador | Encontrar el CanSat después de aterrizar |
| Lector microSD | Copia completa: 50 filas por segundo |
| Radio LoRa Ra-02 (SX1278) | Envía datos y recibe la orden de apagado |
| ADS1115, conversor de 16 bits | Mide la corriente y la tensión del propulsor |
| Celda Samsung 30Q, 18650 de ion-litio, 3 Ah | Alimenta todo. Cuerpo metálico; no es una LiPo |
| Elevadores U3V16F5 (5 V) y U3V16F12 (12 V) | Dan tensiones estables aunque la batería se gaste |

Los circuitos van en dos placas a medida (PCB) de 1,0 mm, así que no hay puentes que hacer a mano. En la A están el ESP32 y la radio. En la B, la alimentación y la medida, para alejar la radio del elevador de 12 V. Los esquemas completos y la tabla de cables están en el [repositorio del proyecto](https://github.com/ricardomodelarte-prog/CanSat/tree/master/hardware).

**Autonomía (calc.).** La electrónica gasta 113 mA a 5 V, es decir, 0,57 W. Con un elevador del 85 % (sup.) y 3,7 V de batería: 0,57 / 0,85 / 3,7 \= 0,18 A. Diseñamos con 0,21 A para tener margen: 3 Ah / 0,21 A \= 14 h, que dejamos en **12-13 h** porque no se aprovecha toda la carga. Las bases piden 4 h. El propulsor apenas influye, porque solo funciona en la caída (unos 12 mAh, calc.).

## **3.5 El propulsor y su medida**

![Hilo, anillo y conducto](../docs/img/propulsor-detalle.png)

Figura 2\. Hilo, anillo y conducto (medidas de diseño).

| Decisión | Valor | Motivo |
| :---- | :---- | :---- |
| Hilo emisor | Nicrom de 0,05 mm, hexágono de 126 mm | La corona empezaría a 4,3 kV; con hilo de 0,1 mm, a 6 kV (calc., ley de Peek) |
| Anillo colector | 45 mm de diámetro, tubo de aluminio de 4 mm | Sin aristas, que favorecen las chispas |
| Separación | 12 mm, regulable de 8 a 12 mm | Se fijará con la distancia de chispa más un 25 % |
| Hueco sobre el hilo | 20 mm como mínimo | La corriente debe ir al anillo y no a la electrónica |
| Corriente esperada | 10-50 µA (calc.) | Leyes de Peek y Townsend |

**Corriente.** Pasa por una resistencia de 1 kΩ: 50 µA producen 50 mV. **Tensión.** Un divisor de 2 GΩ y 100 kΩ convierte 8.000 V en 0,4 V: 8.000 · 105 / (2·109) \= 0,4 V. Las dos se miden respecto a una referencia de 1,65 V, porque el generador es negativo y el conversor no admite valores por debajo de 0 V. Sin sonda de alta tensión para calibrar, la incertidumbre de la tensión será de un ±1,5 % (calc., por la tolerancia de las resistencias).

**Por qué ciclos de 2 s.** Al restar la corriente apagada de la encendida se elimina lo que cambia despacio, como el calentamiento de un sensor. Quitando los primeros 0,3 s quedan 85 datos por fase; promediarlos divide el ruido entre √85 ≈ 9\.

## **3.6 Seguridad de la alta tensión**

El propulsor está apagado mientras no se cumplan **todas** estas condiciones a la vez:

> * El tapón de armado está puesto. Sin él, el generador no recibe corriente aunque falle el programa.  
> * Los dos transistores en serie reciben su orden, cada uno por separado.  
> * El CanSat está en DESCENSO, cae a más de 3 m/s y está a más de 30 m (15 m en el perfil bajo).  
> * Han pasado menos de 180 s desde el primer encendido, la batería supera 3,3 V y el sensor de presión, la corriente y la tensión son normales.  
> * No ha llegado la orden de apagado. Por radio se puede apagar, pero nunca encender.

Si el control se bloquea 200 ms, un temporizador aparte apaga los transistores. En el taller, las pruebas se hacen siempre con el mentor. Antes de tocar nada se quita el tapón, se esperan 30 s y se descarga el hilo con una varilla unida a masa. El generador se puede desenchufar sin soldar, porque su cable lleva un conector (J2). Va desenchufado en todo el montaje y al cargar programas. Se enchufa lo último: con el mentor, sin batería, sin USB, con el tapón quitado y con dos personas mirando. No tiene pestillo: se sujeta por fricción y con una vuelta de Kapton. \[PENDIENTE: protocolo de alta tensión firmado; Agustín y mentor; antes de la prueba 6.3\]

## **3.7 Programa de vuelo**

Está escrito en C++ para Arduino. El ESP32 reparte el trabajo en tres tareas: **control** (cada 20 ms, la más importante), **radio y GPS**, y **tarjeta microSD**. Si la tarjeta falla, el vuelo sigue. El programa pasa por cuatro estados:

| Estado | Se entra cuando | Perfil bajo | Propulsor |
| :---- | :---- | :---- | :---- |
| ESPERA ↓ | Se enciende | Igual | Apagado |
| ASCENSO ↓ | Supera 50 m durante 1 s | 25 m | Apagado |
| DESCENSO ↓ | Ha bajado 10 m y cae a más de 5 m/s durante 1 s | 5 m y 0,5 s | En ciclos, si se cumple 3.6 |
| ATERRIZADO | Altura estable 10 s, o 300 s de descenso | Igual | Apagado para siempre |

Se guardan 50 medidas por segundo de corriente y tensión y 25 de presión. Por radio va un resumen cada segundo.

## **3.8 Sistema de recuperación**

Paracaídas circular de nailon ripstop de color vivo, con abertura central para reducir el balanceo, cordino y mosquetón giratorio. A velocidad constante, el peso y el freno del aire son iguales. De ahí sale el área:

*A* \= 2 · *m* · *g* / (*ρ* · *C*d · *v*²) \= 2 · 0,35 · 9,81 / (1,2 · 0,8 · 9²) \= 0,088 m²

Son unos **34 cm de diámetro** (calc.), sin contar la tela que quita la abertura. Con ese paracaídas y 322 g (masa calculada, aún sin pesar) bajaría a 8,5 m/s (calc.), dentro de los 8-12 m/s recomendados. El valor *C*d \= 0,8 es supuesto y lo corregirá la prueba de caída. A 9 m/s, desde 1.000 m tardaría 111 s, menos de los 120 s recomendados. El patrón de corte que vamos a coser está calculado para 325 g: 32,6 cm de diámetro acabado (se corta a 34,6 cm), con una abertura de 4 cm. Con 322 g bajaría a unos 9 m/s (calc.).

La unión debe aguantar 50 N, que es el peso de 50 / 9,81 \= 5,1 kg. En el diseño, el paracaídas tira de dos tuercas de ojo y de las dos varillas de acero, con un factor de seguridad de 5,4 (calc.). \[PENDIENTE: foto del paracaídas y ensayo del enganche; Jorge; pruebas 6.7 y 6.8\]

# **4\. Estación de tierra y comunicaciones**

La estación tiene una antena Yagi de 3 elementos, una radio Ra-02, un segundo ESP32 y un portátil. Un programa en Python guarda cada trama en un archivo CSV, dibuja las gráficas en directo y tiene un botón para apagar el propulsor. También guarda la potencia recibida (RSSI) y cuánto destaca la señal del ruido (SNR).

![Conexiones de la estación de tierra](../docs/img/tierra-cableado.png)

![Antena Yagi](../docs/img/yagi.png)

Figura 3\. Conexiones de la estación de tierra y medidas de partida de la Yagi (calc., sin ajustar).

| Ajuste | Valor | Motivo |
| :---- | :---- | :---- |
| Frecuencia | 433,5 MHz por defecto | Se cambia por USB, sin recompilar, de 433,175 a 434,665 MHz |
| Modulación | LoRa, SF7, 125 kHz | Mucho alcance con poca potencia |
| Potencia | 8 dBm (6,3 mW) en el CanSat; 2 dBm en tierra | No pasar de 10 mW radiados, contando la ganancia de la Yagi |
| Trama | 40 bytes, una por segundo | 82 ms en el aire: ocupa el canal un 8,2 % (límite previsto: 10 %) |
| Antena del CanSat | Hilo de 165 mm | Un cuarto de onda: 300 / 433,5 / 4 \= 0,173 m, y se corta algo menos |

Cada trama lleva el identificador del equipo (0x4E43), un número de orden, los datos y un código de control. Así sabemos que es nuestra, si se ha perdido alguna y si ha llegado bien. Lo que no llegue por radio queda en la microSD.

**Límites.** La radio no funciona a 868 MHz: si nos asignan esa banda, habrá que cambiar el módulo, las antenas y parte del cableado. \[PENDIENTE: frecuencia asignada; mentor y Mikel; respuesta de la organización, P10\] \[PENDIENTE: confirmar el límite de 10 mW en la nota UN-30 vigente; Mikel; lectura del CNAF, P11\]

# **5\. Cumplimiento de los requisitos técnicos**

La evidencia que hay es de diseño: cálculos, esquemas, programa o modelo 3D. Ningún requisito está verificado todavía con el CanSat real.

| Requisito | Cómo se cumple | Evidencia que hay | Evidencia que falta |
| :---- | :---- | :---- | :---- |
| **R1.** 115 × 66 mm; hasta 45 mm más de alto, nada por los lados | Cuerpo de 115 × 66 mm; antena y paracaídas arriba: 159,5 mm en total (calc.), con un límite de 160 | Modelo 3D. **En el modelo:** 0 choques. Falta medir las piezas y el CanSat montado | \[PENDIENTE: foto con calibre; Ricardo; 6.9\] |
| **R2.** 300-350 g con paracaídas | 322 g calculados (cambiarán al pesar); 369 g si todo sale en su máximo; recortes preparados | Cálculo pieza a pieza | \[PENDIENTE: foto en báscula; Ricardo; 6.9\] |
| **R3.** Sin LiPo, explosivos ni materiales peligrosos | 18650 de ion-litio con cuerpo metálico, protección y dos fusibles | Hoja de datos de la celda | \[PENDIENTE: respuesta sobre la alta tensión y ficha de seguridad; mentor y Agustín; P1\] |
| **R4.** 4 h encendido; batería accesible | 12-13 h previstas; la celda sale por la tapa superior | Cálculo de consumo | \[PENDIENTE: registro de 4 h y vídeo del cambio; Mikel y Pablo; 6.9\] |
| **R5.** Interruptor general accesible | Interruptor deslizante en la tapa superior | Esquema y modelo 3D | \[PENDIENTE: vídeo; Ricardo; montaje\] |
| **R6.** Recuperación segura y reutilizable | Paracaídas de ripstop de color vivo | Cálculo | \[PENDIENTE: vídeo de 10 caídas; Jorge; 6.7\] |
| **R7.** La unión aguanta 50 N | El paracaídas tira de dos tuercas de ojo y de dos varillas de acero, no del plástico | Calculado: factor de seguridad de 5,4. Falta el ensayo | \[PENDIENTE: vídeo con 5,1 kg; Jorge; 6.8\] |
| **R8.** 8-12 m/s y 120 s como máximo (recomendado) | 32,6 cm de diámetro acabado para unos 9 m/s; 111 s desde 1.000 m | Cálculo | \[PENDIENTE: velocidad medida; Jorge; 6.7\] |
| **R9.** Aguanta 20 g | Placas en carriles con silicona, cables sujetos y tuercas de ojo con fijador | Cálculo de la carga: 0,322 kg (masa calculada) · 20 · 9,81 \= 63 N | \[PENDIENTE: ensayo; Ricardo y mentor; 6.8\] |
| **R10.** Frecuencia modificable | Orden por USB dentro de 433 MHz | Programa escrito | \[PENDIENTE: captura con dos frecuencias; Mikel; 6.10\] |
| **R11.** Activar y desactivar la radio | Segundo interruptor en la tapa superior | Esquema y programa | \[PENDIENTE: vídeo; Mikel; 6.2\] |
| **R12.** Datos identificables | Identificador del equipo y código de control | Pruebas del programa en el ordenador | \[PENDIENTE: tramas reales y ajenas; Mikel; 6.10\] |
| **R13.** Localización (recomendado) | GPS y zumbador que pita cada 2 s al aterrizar | Esquema y programa | \[PENDIENTE: posición real y alcance del pitido; Mikel; 6.2\] |
| **R14.** 500 € como máximo en lo que vuela | 395,84 € | Lista de precios del 23 y el 24-12-2026 | \[PENDIENTE: facturas; Pablo; al comprar\] |
| **R15.** Preparación rápida y segura | Dos interruptores, avisos de luz y sonido y lista de comprobación | Procedimiento del apartado 8 | \[PENDIENTE: tiempo de preparación cronometrado; todos; ensayo general\] |

# **6\. Pruebas y resultados**

**No hay resultados con piezas reales.** Las tablas están preparadas para rellenarlas. En cada prueba añadiremos fecha, autor, foto o vídeo, incertidumbre y una frase de análisis: qué esperábamos, qué ha salido y qué cambiamos.

## **6.1 Comprobaciones hechas en el ordenador**

El programa de vuelo, el de tierra y los 10 programas de prueba compilan para el ESP32 sin errores (18-12-2026); el de vuelo ocupa el 35 % de la memoria. La lógica del vuelo pasa 92 comprobaciones y el programa del portátil, 24 pruebas, sin fallos (23-12-2026). Los esquemas no tienen errores eléctricos en KiCad y los 21 pines del programa coinciden con ellos (23-12-2026). Esto demuestra que el diseño y el programa son coherentes. No demuestra que funcionen en la placa.

## **6.2 Módulos por separado (enero)**

| Módulo | Se da por bueno si | Resultado |
| :---- | :---- | :---- |
| BME280 | Al subirlo 2 m, la altura sube 2 ± 1 m | \[PENDIENTE: altura; Pablo; programa 02\] |
| ADS1115 en reposo | Corriente menor de 1 µA | \[PENDIENTE: valor del cero; Agustín; programa 03\] |
| microSD | Peor retraso menor de 20 ms y 10 min sin perder filas | \[PENDIENTE: retraso; Mikel; programa 04\] |
| GPS | Posición al aire libre en menos de 5 min | \[PENDIENTE: tiempo; Mikel; programa 05\] |
| Radio y orden de apagado | Menos del 20 % de tramas perdidas y orden confirmada | \[PENDIENTE: pérdidas; Mikel; programa 06\] |
| Batería, tapón, interruptor, zumbador y LED | Batería a ±0,05 V del polímetro; el resto responde | \[PENDIENTE: lecturas; Mikel; programa 07\] |
| Dos transistores, sin generador | Solo hay 12 V con las dos órdenes a la vez | \[PENDIENTE: cuatro casos; Agustín; programa 08\] |

## **6.3 Generador (P2 y P4, antes del 20 de enero)**

Con 12 V debe llegar a 6 kV o más con el hilo puesto, variar menos del 2 % en 5 min y gastar menos de 0,1 A. \[PENDIENTE: tabla y polaridad; Agustín, Ricardo y mentor; programa 09\]

| Entrada (V) | Tensión inicial (kV) | A los 5 min (kV) | Variación (%) | Corriente del hilo (µA) | Corriente de entrada (A) |
| :---- | :---- | :---- | :---- | :---- | :---- |
| 9 |  |  |  |  |  |
| 10 |  |  |  |  |  |
| 11 |  |  |  |  |  |
| 12 |  |  |  |  |  |

## **6.4 Separación entre hilo y anillo (P3, antes del 31 de enero)**

Empezamos en 12 mm y acercamos 1 mm cada vez hasta que salte la chispa. Usaremos esa distancia más un 25 %. Si salen más de 12 mm, habrá que imprimir otra base, con el anillo a 6 mm. \[PENDIENTE: tabla y separación final; Ricardo, Agustín y mentor; ensayo P3\]

| Separación (mm) | 12 | 11 | 10 | 9 | 8 |
| :---- | :---- | :---- | :---- | :---- | :---- |
| Corriente (µA) |  |  |  |  |  |
| Tensión (kV) |  |  |  |  |  |
| ¿Chispa? |  |  |  |  |  |

## **6.5 Empuje y densidad en la campana de vacío (P6, antes del 28 de febrero)**

Es el ensayo principal. La balanza de 0,001 g solo admite 200 g, así que pesaremos únicamente la cabeza del propulsor (hilo, anillo y soporte). En cada presión haremos 10 ciclos y restaremos encendido menos apagado. Bajaremos desde la presión del día (930-950 hPa en Madrid) hasta unos 800 hPa. A temperatura constante, la densidad baja lo mismo que la presión: un 14-16 % (calc.), más que en un vuelo de 1.000 m. El modelo predice *T*/*I* \= *d*/*μ* \= 60 N/A a presión normal. \[PENDIENTE: confirmar que hay campana, que cabe todo y que tiene paso de cables; Agustín; visita al laboratorio\] \[PENDIENTE: tabla y gráfica T/I frente a densidad; Agustín y mentor; ensayo P6\]

| p (hPa) | T aire (°C) | Humedad (%) | ρ (kg/m³) | V (kV) | I (µA) | Empuje (mN) | T/I (N/A) |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| Del día |  |  |  |  |  |  |  |
| 900 |  |  |  |  |  |  |  |
| 875 |  |  |  |  |  |  |  |
| 850 |  |  |  |  |  |  |  |
| 825 |  |  |  |  |  |  |  |
| 800 |  |  |  |  |  |  |  |

## **6.6 Viento e interferencias (P5 y P7, antes del 28 de febrero)**

Los iones irían a unos 117 m/s y el CanSat cae a 9 m/s: un 8 % (calc.), casi tanto como el efecto buscado. Por eso probamos el conducto con un ventilador a 9 m/s. También comprobamos si el propulsor hace perder tramas. \[PENDIENTE: tabla; Agustín y Ricardo (viento), Mikel (radio); ensayos P5 y P7\]

| Viento | I (µA) | Cambio (%) | Radio, 5 min por serie | Perdidas (%) | RSSI (dBm) | Reinicios |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| Sin conducto, calma / 9 m/s |  |  | Propulsor apagado |  |  |  |
| Con conducto, calma / 9 m/s |  |  | Propulsor en ciclos |  |  |  |

## **6.7 Caída con paracaídas (R6 y R8, antes del 20 de febrero)**

Soltaremos 10 veces un peso con la masa y la forma del CanSat desde un lugar autorizado. Grabaremos en vídeo los últimos 5 m: *v* \= 5 / *t*. A 9 m/s son 0,56 s. \[PENDIENTE: tabla, Cd medido y vídeo; Jorge y mentor; prueba de caída\]

| Caída | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| Tiempo (s) |  |  |  |  |  |  |  |  |  |  |
| v (m/s) |  |  |  |  |  |  |  |  |  |  |
| ¿Abre bien? |  |  |  |  |  |  |  |  |  |  |

## **6.8 Resistencia: 50 N (R7) y 20 g (R9)**

Para R7 colgaremos 5,1 kg de la unión completa durante 1 min, tres veces. Para R9 falta elegir el método con el mentor: carga repartida, caída sobre espuma con acelerómetro o centrífuga de un laboratorio.

| Prueba | Valor aplicado | Duración | Daños | ¿Cumple? |
| :---- | :---- | :---- | :---- | :---- |
| Unión, 3 intentos |  |  |  | \[PENDIENTE: resultado y vídeo; Jorge; 5,1 kg\] |
| 20 g, tres ejes |  |  |  | \[PENDIENTE: método y resultado; Ricardo y mentor; antes del 10 de marzo\] |

## **6.9 Autonomía, masa y medidas (R1, R2 y R4, antes del 5 de marzo)**

Cumple si sigue enviando datos a las 4 h sin reiniciarse. \[PENDIENTE: tabla; Mikel y Pablo; 4 h encendido, P9\]

| Tiempo (h) | 0 | 0,5 | 1 | 1,5 | 2 | 2,5 | 3 | 3,5 | 4 |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| Batería (V) |  |  |  |  |  |  |  |  |  |

Masa total: \[PENDIENTE: g; Ricardo; báscula\]. Alto y diámetro máximos: \[PENDIENTE: mm; Ricardo; calibre\].

## **6.10 Alcance de la radio (R10 a R12, antes del 7 de marzo)**

En campo abierto, 5 min por distancia y en dos frecuencias. Esperamos unos −70 dBm a 1 km (calc.); la radio distingue hasta −125 dBm (ficha). \[PENDIENTE: tabla; Mikel y Jaime; prueba en campo\]

| Distancia (m) | Enviadas | Recibidas | Pérdidas (%) | RSSI (dBm) | SNR (dB) |
| :---- | :---- | :---- | :---- | :---- | :---- |
| 100 |  |  |  |  |  |
| 300 |  |  |  |  |  |
| 500 |  |  |  |  |  |
| 1.000 |  |  |  |  |  |

# **7\. Análisis de los datos**

> 1. Copiar la tarjeta y los datos de radio sin modificar los originales.  
> 2. Recalcular altura, velocidad y densidad a partir de la presión, y separar subida, descenso y suelo.  
> 3. En cada ciclo, restar la corriente apagada de la encendida y corregirla si ha cambiado la tensión.  
> 4. Dibujar altura-tiempo, temperatura-altura, velocidad-tiempo y corriente-densidad, con unidades y barras de error.  
> 5. Con los datos de la campana, dibujar *T*/*I* frente a la densidad, los dos divididos entre su valor a la presión del día. La hipótesis predice una recta de pendiente 1\.

Diremos que los datos son compatibles con la hipótesis si la pendiente se separa de 1 menos de dos veces su incertidumbre. No presentaremos como medido el empuje en vuelo: sería una estimación que ya usa la relación de tierra.

**Limitaciones.** El modelo no tiene en cuenta el rozamiento con el anillo y el conducto. La humedad cambia la movilidad de los iones. La balanza puede notar fuerzas eléctricas o corrientes de aire. \[PENDIENTE: gráficas y conclusiones; Agustín, Mikel y Pablo; después de 6.5 y de los ensayos completos\]

# **8\. Operaciones de la misión**

| Fase | Qué se hace | Quién (propuesta) |
| :---- | :---- | :---- |
| La víspera | Cargar dos baterías, vaciar la microSD, elegir perfil, revisar masa y medidas, y ensayar 10 min | Todos |
| Inspección | Radio apagada hasta tener permiso. Poner la frecuencia en las dos radios. Enseñar interruptores, paracaídas y evidencias | Ricardo, Mikel y Pablo |
| Antes de entregarlo | Encender y esperar un pitido y el LED verde lento. Comprobar tramas, GPS y altura cercana a 0 m. Revisar paracaídas y antena | Ricardo y Jorge |
| Último paso | Poner el tapón **solo con permiso escrito** para la alta tensión. Se enciende el LED rojo | Agustín y mentor |
| Vuelo | Apuntar la Yagi, leer estado y altura en voz alta, vigilar el propulsor y apagarlo si algo va mal | Jaime, Mikel y Agustín |
| Recuperación | Esperar a la organización. Usar el GPS y el zumbador. Quitar el tapón, esperar 30 s y descargar el hilo | Jorge, Agustín y mentor |
| Datos | Dos copias antes de abrir nada; después, el análisis del apartado 7 | Mikel, Agustín y Pablo |

**Si algo falla.** Sin permiso para la alta tensión, volamos sin tapón y la misión primaria queda completa. Si se pierde la radio, los datos siguen en la tarjeta. Si el CanSat se reinicia en vuelo, el propulsor ya no vuelve a encenderse.

# **9\. Planificación y problemas abiertos**

## **9.1 Calendario**

| Fecha | Hito | Responsable | Estado el 24-12-2026 |
| :---- | :---- | :---- | :---- |
| 18 dic 2026 | PDR (fecha oficial) | Pablo | Entregado |
| 21-22 dic | Consultas a la organización y comprobar la campana de vacío | Mentor, Agustín y Pablo | \[PENDIENTE: confirmar si está hecho; Pablo; lista de tareas\] |
| 8 ene 2027 | Todo pedido | Pablo | Lista de compra hecha; nada comprado. Las PCB se piden después de medir las piezas, como muy tarde el 14 de enero |
| 20 ene | Saber si el generador sirve (P2, P4) | Agustín | Sin empezar |
| 31 ene | Módulos probados, separación fijada y encaje en 3D | Mikel, Agustín y Ricardo | Modelo 3D sin choques; faltan las piezas reales |
| 28 feb | CanSat montado; caída, 50 N y campana de vacío | Todos | Sin empezar |
| 5-10 mar | 4 h de autonomía, alcance y 20 g | Mikel y Ricardo | Sin empezar |
| Marzo-abril | Entrega de la CDR y fase autonómica | Todos | \[PENDIENTE: fechas de Madrid; mentor y Pablo; respuesta de la organización\] |

Las fechas que no son oficiales son objetivos nuestros. Cada semana revisamos la lista de tareas.

## **9.2 Problemas abiertos y qué haremos**

| Problema | Por qué importa | Decisión o plan |
| :---- | :---- | :---- |
| **Permiso para la alta tensión** (P1) | R3 prohíbe elementos peligrosos y las bases no hablan de generadores de 6-8 kV | Pedirlo por escrito antes del 15 de enero. Sin permiso, volamos sin tapón y la hipótesis se estudia en tierra |
| **Altura de suelta sin confirmar** (P12) | Con 100 m la densidad solo cambia un 1 % | Perfil bajo y campana de vacío |
| **Generador sin medir** (P2, P4) | No tiene hoja de datos del fabricante: tensión, estabilidad, consumo y tamaño son datos del vendedor | Comprarlo primero y medirlo. Si no sirve, probar otra unidad u otro modelo antes de imprimir |
| **Piezas sin medir** (P13) | En el modelo 3D hay 0 choques y las dos PCB caben, pero ninguna pieza se ha medido. Si una mide distinto, su sitio en la placa puede no valer, y repetir el pedido cuesta unos 38 € y una semana. | Medir las piezas y hacer la prueba de papel a escala 1:1 antes de pedir las PCB (13 de enero; pedido, como muy tarde el 14\) |
| **Margen de masa** (P9) | 322 g calculados y 369 g en el peor caso; cambiarán al pesar | Pesar cada pieza y recortar si pasa de 340 g |

# **10\. Presupuesto**

Precios con IVA consultados el 23 y el 24 de diciembre de 2026, sin envíos. Contamos el paquete completo cuando no se vende suelto. El ESP32 ya lo tenemos, pero cuenta a precio de mercado, como piden las bases.

| Grupo | Piezas principales (€) | Subtotal |
| :---- | :---- | :---- |
| Energía | Celda 18650: 8,44 · Placas de protección, paquete de 5: 10,36 | 18,80 € |
| Módulos de vuelo | ESP32: 7,42 · Radio y latiguillo: 10,13 y 4,94 · BME280: 6,00 · ADS1115: 5,27 · Lector microSD: 3,90 · Tarjeta: 8,08 · GPS: 31,99 · Elevadores: 14,25 y 14,25 · Zumbador: 1,37 | 107,60 € |
| Alta tensión y propulsor | Generador: 12,89 · Resistencias de alta tensión: 12,02 y 1,92 · Nicrom: 8,00 · Tubo de aluminio: 11,99 · Cable: 13,77 · Cinta de cobre: 8,59 · Varilla de nailon y funda: 13,00 (est.) · Kapton: 3,16 · Conector J2 del generador: 3,45 | 88,79 € |
| Componentes electrónicos | Transistores, diodos, LED, fusibles y ferritas: 8,77 · Resistencias y condensadores: 6,59 | 15,36 € |
| Montaje y cables | Interruptores: 3,00 · Dos PCB: 7,25 · Cables: 15,45 y 5,10 · Contactos: 0,39 y 12,10 · Pines, tapón y enchufe: 5,64 · Tornillería: 24,99 | 73,92 € |
| Estructura | PLA, 1 kg: 13,99 · Varilla de acero: 1,06 · Tuercas de ojo y terminales: 3,16 · Pegamento, barniz y bridas: 10,87 · Silicona: 5,39 · Fijador: 10,99 | 45,46 € |
| Paracaídas | Tela: 13,99 · Cuerda: 7,99 · Giratorios: 11,99 · Mosquetón: 11,94 | 45,91 € |
| **Total que cuenta para R14** | 16,00 € (4 %) son precios estimados (est.). Quedan 104,16 € hasta el límite | **395,84 €** |
| Estación de tierra (no vuela) | ESP32, radio y antena Yagi | 48,49 € |
| Taller y repuestos (no vuela) | Balanza de 0,001 g: 390,00 · Cargador, repuestos, báscula y consumibles: 111,35 | 501,35 € |
| **Todo el proyecto** | Sin la balanza serían 555,68 € | **945,68 €** |

El mayor gasto es la balanza. Antes de comprarla intentaremos que nos la presten. El GPS BN-220 está en UpgradeRC (31,99 €). \[PENDIENTE: precios pagados, envíos y facturas; Pablo; hoja de gastos\] \[PENDIENTE: balanza prestada o comprada; Agustín; consulta a institutos o universidades\]

# **11\. Difusión y patrocinio**

Tenemos logotipo del equipo. El resto son acciones previstas en el PDR y de momento no hay pruebas guardadas de que se hayan hecho.

| Acción prevista | Público y fecha | Resultado y enlace |
| :---- | :---- | :---- |
| Instagram con el avance semanal | Alumnado y familias; cada semana | \[PENDIENTE: enlace, publicaciones y alcance; Jaime; estadísticas de la cuenta\] |
| Charla sobre la misión | 1.º y 2.º de ESO; febrero | \[PENDIENTE: fecha, asistentes y foto; Jaime; charla\] |
| Noticia en la web del instituto | Comunidad educativa; febrero | \[PENDIENTE: enlace; Jaime; publicación\] |
| Petición de patrocinio a la AMPA y a Voronda | Antes del 15 de enero | \[PENDIENTE: carta enviada y respuesta; Jaime; correos guardados\] |

Pediremos primero lo que más pesa en el presupuesto: el préstamo de la balanza y el uso de una campana de vacío. A cambio ofrecemos el logotipo del colaborador en el CanSat, en este informe y en las redes. Ninguna entidad ha confirmado todavía su apoyo.

# **12\. Bibliografía**

> * ESERO Spain. [Bases del desafío CanSat 2026-2027](https://esero.es/wp-content/uploads/2026/09/bases-del-desafio-cansat-2026-2027.pdf).  
> * K. Masuyama (2012). [Performance Characterization of Electrohydrodynamic Propulsion Devices](https://dspace.mit.edu/handle/1721.1/77114). Tesis de máster, MIT.  
> * H. Xu y otros (2018). [Flight of an aeroplane with solid-state propulsion](https://doi.org/10.1038/s41586-018-0707-9). Nature 563\.  
> * Quan y otros (2023). [Fuerza electrohidrodinámica a presión reducida](https://doi.org/10.1088/1674-1056/acac11). Chinese Physics B 32\.  
> * NASA. [TN D-6423](https://ntrs.nasa.gov/citations/19710023919): coeficiente de arrastre de paracaídas planos.  
> * Hojas de datos: [BME280](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bme280-ds002.pdf), [ADS1115](https://www.ti.com/lit/ds/symlink/ads1115.pdf), [Ra-02](https://docs.ai-thinker.com/en/Ra-02/) y [Samsung 30Q](https://cdn-reichelt.de/documents/datenblatt/D500/SAM1865030Q_DS-EN.pdf).  
> * Equipo Newton\_CanSat. [Esquemas, código y cálculos del proyecto](https://github.com/ricardomodelarte-prog/CanSat).
