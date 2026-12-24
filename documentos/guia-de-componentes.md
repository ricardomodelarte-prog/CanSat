# **Qué hace cada componente del CanSat y cómo funciona**

Esta guía sirve para que cualquiera del equipo pueda explicar el CanSat completo. El jurado pregunta a los alumnos y valora que entiendan lo que han construido. Al final de cada bloque hay preguntas para comprobarlo, con las respuestas en la última sección.

El diseño es la versión 4 de la especificación, del 24 de diciembre de 2026, con dos placas de circuito impreso (PCB) a medida. Las masas son calculadas y cambiarán al pesar las piezas. Los valores marcados con "est." son estimaciones y habrá que medirlos.

## **El CanSat en un minuto**

El CanSat cae en paracaídas a unos 9 m/s. Durante la caída hace dos trabajos:

> * **Misión primaria:** mide temperatura y presión, las envía por radio una vez por segundo y las guarda. Con la presión se calcula la altitud.  
> * **Misión secundaria:** enciende y apaga un propulsor iónico cada 2 segundos y mide su corriente y su tensión, para ver cómo cambian con la densidad del aire.

Los componentes se agrupan en seis bloques:

| Bloque | Para qué sirve | Componentes |
| :---- | :---- | :---- |
| Cerebro | Da las órdenes y ejecuta el programa | ESP32 |
| Sensores y datos | Miden, localizan y guardan | BME280, GPS, microSD, zumbador |
| Comunicación | Lleva los datos a tierra | Radio LoRa, antenas, estación de tierra |
| Alimentación | Da la tensión correcta a cada pieza | Batería, protección, fusible, interruptores, elevadores y regulador |
| Propulsor | Crea el viento iónico y lo mide | Tapón de armado, transistores, ionizador, hilo, anillo, ADS1115 |
| Recuperación | Frena la caída | Paracaídas, cordino, mosquetón giratorio |

## **Cerebro: ESP32**

**Qué hace.** Lee los sensores, guarda los datos, envía las tramas de radio y decide cuándo se puede encender el propulsor.

**Cómo funciona.** Es un microcontrolador: un procesador, memoria y conexiones en un solo chip. Repite un programa sin parar. Tiene dos núcleos, así que uno puede medir mientras el otro graba en la tarjeta.

**Por qué este.** El Arduino Nano tiene muy poca memoria y trabaja a 5 V. El ESP32 trabaja a 3,3 V, igual que la radio y los sensores.

**Cómo habla con las demás piezas:**

| Conexión | Cómo funciona | Quién la usa |
| :---- | :---- | :---- |
| I2C | Dos cables compartidos. Cada pieza tiene una dirección, como el número de una casa | BME280 y ADS1115 |
| SPI | Más rápida. Comparte tres cables y usa uno más para elegir con quién habla | Radio LoRa y microSD |
| UART | Un cable para enviar y otro para recibir, entre dos aparatos | GPS |

**A vigilar.** Sus pines no aguantan 5 V. Si el programa se bloquea, un temporizador llamado vigilante (watchdog) reinicia la placa y el propulsor queda apagado.

**Preguntas**

> 1. ¿Por qué conviene tener dos núcleos?  
> 2. ¿Cómo pueden compartir el BME280 y el ADS1115 los mismos dos cables?

## **Sensores y datos**

### **BME280: temperatura, presión y humedad**

**Qué hace.** Da los datos de la misión primaria y los que necesitamos para calcular la densidad del aire.

**Cómo funciona.** La presión dobla una membrana diminuta y eso cambia su resistencia eléctrica. La humedad cambia la capacidad de un condensador. La temperatura se mide con un componente cuya tensión depende del calor. El chip convierte todo en números.

**De la presión a la altitud.** Cuanto más subimos, menos aire queda encima y menor es la presión. Cerca del suelo baja alrededor de 1 hPa cada 8 m. La fórmula es:

h \= 44.330 · \[1 − (p / p₀)^0,1903\]

Aquí p₀ es la presión medida en el punto de salida y h es la altura en metros. Ejemplo: si p₀ \= 1.013 hPa y p \= 954 hPa, h ≈ 500 m.

**De la presión a la densidad.** Para aire seco, ρ \= p / (287 · T), con la presión en pascales y la temperatura en kelvin. A 1.013 hPa y 15 °C sale 1,22 kg/m³. La humedad se usa para una corrección pequeña.

**A vigilar.** Debe estar en contacto con el aire de fuera y lejos del ESP32, que se calienta. Hay módulos parecidos llamados BMP280 que no miden humedad.

### **GPS: encontrar el CanSat**

**Qué hace.** Da la posición para recuperarlo después del aterrizaje.

**Cómo funciona.** Cada satélite envía la hora exacta y su posición. El receptor calcula la distancia a cada uno por el tiempo que tarda la señal. Necesita al menos cuatro satélites: tres para la posición y otro para corregir su reloj.

**A vigilar.** Puede tardar minutos en encontrar los satélites al encenderlo. La antena necesita ver el cielo. Para la altitud usamos la presión, que responde mejor a cambios pequeños.

### **MicroSD: la copia completa**

**Qué hace.** Guarda 50 medidas por segundo de corriente y tensión y 25 de presión. Por radio solo se envía un resumen cada segundo.

**Cómo funciona.** Es memoria flash: conserva los datos sin electricidad. El programa los junta en grupos y los graba, porque escribir línea a línea es lento.

**A vigilar.** Un golpe puede sacar la tarjeta o cortar la corriente. Por eso hay que sujetarla y guardar el archivo a menudo.

### **Zumbador: localizarlo por el sonido**

**Qué hace.** Pita después de aterrizar.

**Cómo funciona.** Una lámina vibra cuando recibe una señal eléctrica y mueve el aire.

**Preguntas**

> 1. ¿Por qué se mide la presión en el suelo antes de volar?  
> 2. ¿Por qué no basta con los datos de la radio para estudiar el propulsor?  
> 3. ¿Para qué sirve el cuarto satélite del GPS?

## **Comunicación**

### **Radio LoRa Ra-02 (SX1278)**

**Qué hace.** Envía a tierra una trama de unos 40 bytes cada segundo. También puede recibir una sola orden: apagar el propulsor. En el CanSat va suelta, soldada a la PCB; en tierra, con una placa adaptadora.

**Cómo funciona.** En vez de usar un tono fijo, cada símbolo es un barrido de frecuencia, parecido a un silbido que sube. El receptor conoce ese dibujo y lo reconoce aunque haya mucho ruido. A cambio, envía los datos despacio.

**Qué lleva cada trama.** El identificador del equipo, un número de orden, los datos y un código de control. Así sabemos que es nuestra, si se ha perdido alguna y si ha llegado bien.

**A vigilar.** La frecuencia prevista es 433 MHz, pero hay que usar la que asigne la organización. No se debe encender la radio sin antena, porque puede dañarse. Un interruptor accesible permite apagar la transmisión.

### **Antena del CanSat**

**Qué hace.** Convierte la señal eléctrica en ondas de radio.

**Cómo funciona.** Un hilo emite bien cuando mide alrededor de un cuarto de la longitud de onda. A 433 MHz la onda mide 300 / 433 \= 0,69 m, y un cuarto son 17,3 cm. En la práctica se corta algo más corto, unos 16,5 cm. Un latiguillo (un cable corto con conector) la une a la radio.

### **Estación de tierra y antena Yagi**

**Qué hace.** Un segundo ESP32 con otra radio recibe las tramas y las pasa por USB al portátil, que las guarda y dibuja las gráficas.

**Cómo funciona la Yagi.** Tiene tres varillas. La del centro recibe la señal, la de detrás (reflector) la devuelve y la de delante (director) la refuerza. Así recibe mucho mejor en una dirección, pero alguien tiene que apuntarla al CanSat.

**Preguntas**

> 1. ¿Cómo sabemos que una trama es nuestra y no de otro equipo?  
> 2. ¿Qué ganamos y qué perdemos con una Yagi?

## **Alimentación**

El camino de la electricidad es: batería, protección, fusible e interruptor general. Después se divide en una rama para la electrónica y otra para el propulsor.

| Componente | Qué hace | Cómo funciona |
| :---- | :---- | :---- |
| Batería 18650 | Guarda la energía. Da entre 3,0 y 4,2 V | Los iones de litio pasan de un electrodo al otro dentro de la celda mientras los electrones recorren el circuito. Tiene cuerpo metálico; las LiPo están prohibidas |
| Contacto de lámina y tira de níquel | Conectan la batería | Una lámina en la tapa toca el polo positivo y una tira de níquel, el negativo. La celda se pone y se quita sin soldarla |
| Placa de protección | Evita daños en la batería | Vigila la tensión y la corriente. Abre el circuito si se descarga demasiado, se sobrecarga o hay un cortocircuito |
| Fusible | Última protección contra un exceso de corriente | Es rearmable: si pasa demasiada corriente, se calienta, su resistencia sube mucho y deja pasar muy poca. Al enfriarse vuelve a conducir. Hay uno para todo el CanSat y otro para el generador |
| Interruptor general | Enciende y apaga todo | Abre o cierra el paso de la corriente. Va en la tapa superior porque las bases piden que sea accesible |
| Elevador a 5 V (Pololu U3V16F5) | Sube la tensión de la batería | Un interruptor electrónico carga y descarga una bobina muchas veces por segundo. La bobina entrega la energía a mayor tensión y con menos corriente |
| Regulador de 3,3 V | Da una tensión estable a los módulos | Está en la placa del ESP32. Ajusta su resistencia interna para que la salida no cambie, y pierde el resto en forma de calor |
| Elevador a 12 V (Pololu U3V16F12) | Alimenta el ionizador | Funciona como el de 5 V y por fuera es igual: hay que marcarlos. Da 12 V fijos, sin ajustar nada, aunque la batería se gaste; si no, el propulsor cambiaría por la batería y no por el aire |
| Condensadores | Evitan caídas breves de tensión | Guardan un poco de carga junto a cada módulo y la sueltan cuando hay un pico, por ejemplo al transmitir |

**Autonomía.** Con un consumo de 0,21 A (est.), una batería de 3 Ah dura unas 13 horas con margen. Las bases piden 4\.

**A vigilar.** Nunca conectéis la batería al revés ni soldéis directamente sobre ella. Se carga con un cargador para 18650 y con alguien delante.

**Preguntas**

> 1. Si el elevador sube la tensión, ¿está creando energía?  
> 2. ¿Qué error cometeríamos si el ionizador funcionase directamente con la batería?

## **Propulsor iónico**

### **La idea**

Un hilo muy fino se pone a unos 6.000-8.000 V negativos respecto a un anillo de aluminio. Junto al hilo, el campo eléctrico es tan intenso que carga las moléculas de aire. Eso es el **efecto corona**.

Los iones viajan hacia el anillo. Por el camino chocan con moléculas sin carga y las arrastran, y así se forma el **viento iónico**. El aire sale hacia abajo y el propulsor recibe una fuerza hacia arriba, por la tercera ley de Newton.

**Cuánta fuerza es.** T \= I · d / μ, donde I es la corriente, d la separación y μ la movilidad de los iones, es decir, la facilidad con que se mueven por el aire. Con I \= 20 µA, d \= 12 mm y μ \= 2 · 10⁻⁴ m²/(V·s):

T \= 0,000020 · 0,012 / 0,0002 \= 0,0012 N, que equivale al peso de unos 0,12 g.

El CanSat pesará unos 322 g (calculado; cambiará al pesar las piezas), así que **el propulsor no frenará la caída de forma apreciable**. Es un experimento de medida. En vuelo medimos corriente y tensión; el empuje se mide en tierra.

**La hipótesis.** Si el aire es menos denso, los iones chocan menos y μ aumenta. Por eso T / I \= d / μ debería bajar en la misma proporción que la densidad: alrededor de un 9 % entre el suelo y 1.000 m.

### **Piezas que crean la alta tensión**

| Componente | Qué hace | Cómo funciona |
| :---- | :---- | :---- |
| Tapón de armado | Seguro físico del propulsor | Es un conector que completa el circuito. Si no está puesto, el generador no recibe corriente aunque falle el programa |
| Conector del generador (J2) | Permite desenchufar el generador sin soldar | Dos mitades que encajan en el cable de 12 V y en su masa. Se enchufa lo último: con el mentor, sin batería, sin USB, con el tapón quitado y con dos personas mirando. No tiene pestillo: se sujeta por fricción y con una vuelta de Kapton |
| Dos transistores MOSFET (IRFU9024N) | Encienden y apagan el ionizador | Son interruptores sin piezas móviles: una tensión en la puerta deja pasar o corta la corriente. Van en serie, así que los dos deben estar encendidos. Cortan el cable positivo de 12 V, para que un contacto accidental con masa no pueda saltarse el seguro |
| Resistencias de puerta | Mantienen el propulsor apagado al arrancar | Unen la puerta del transistor con su patilla fuente. Sin diferencia de tensión entre las dos, el transistor no conduce. Así queda cortado mientras el ESP32 no da órdenes |
| Ionizador de 12 V | Convierte 12 V en unos −6 a −8 kV | Hace oscilar la corriente, la sube con un transformador pequeño y la multiplica con diodos y condensadores. Es un módulo comercial cerrado, de muy baja corriente |
| Tres resistencias de 330 kΩ (990 kΩ) | Limita la corriente si salta una chispa | Con mucha corriente, parte de la tensión se queda en la resistencia y la chispa pierde fuerza |
| Hilo emisor de 0,05 mm | Crea los iones | Cuanto más fino es un conductor, más intenso es el campo a su alrededor |
| Anillo colector | Recoge los iones | Es un tubo de aluminio redondeado. Una arista concentraría el campo y favorecería las chispas |
| Conducto | Reduce el viento de la caída sobre el propulsor | Es la parte baja del propio cuerpo. Su rejilla y sus salidas en laberinto frenan el aire exterior, que también empuja a los iones |
| Apantallado | Protege la radio y los sensores del ruido | Una cinta de cobre unida a masa, aislada con cinta Kapton, rodea el generador y recoge buena parte del campo eléctrico. Todo va en una caja de PLA macizo con paredes de 3 mm |

### **Piezas que miden el propulsor**

| Componente | Qué hace | Cómo funciona |
| :---- | :---- | :---- |
| Resistencia de 1 kΩ | Convierte la corriente en una tensión medible | Ley de Ohm: V \= I · R. Con 50 µA aparecen 0,050 V |
| Divisor de 2 GΩ y 100 kΩ | Reduce la alta tensión a un valor seguro para medir | La misma corriente pasa por las dos partes y la tensión se reparte según la resistencia. Con 8.000 V circulan 4 µA y en la de 100 kΩ quedan 0,4 V. También descarga el generador al apagarlo |
| Conversor ADS1115 | Convierte esas tensiones en números | Compara la entrada con una referencia interna en pasos muy pequeños. Puede distinguir unos 0,008 µA; el ruido real será mayor |
| Referencia de 1,65 V | Desplaza la medida para que no sea negativa | El ionizador es negativo y el ADS1115 no admite tensiones bajo 0 V. Se mide la diferencia respecto a 1,65 V |
| Diodos, supresor y resistencias en serie | Protegen el conversor de un pico | Desvían el exceso de tensión y limitan la corriente que llega a la entrada |

### **Por qué se enciende y se apaga cada 2 segundos**

Los sensores tienen ruido y se desvían poco a poco. Si restamos la medida con el propulsor apagado de la medida con el propulsor encendido, eliminamos buena parte de esos errores. Al promediar varios ciclos, el resultado mejora. Si la suelta es a menos de unos 250 m, se usan ciclos más cortos: medio segundo encendido y medio segundo apagado.

### **Cuándo puede encenderse**

Tienen que cumplirse todas estas condiciones:

> * El tapón de armado está puesto.  
> * El CanSat ha detectado que está cayendo, baja a más de 3 m/s y está a más de 30 m de altura (15 m si la suelta es baja).  
> * No han pasado más de 180 segundos desde el primer encendido.  
> * El sensor de presión, la batería, la corriente y la tensión están dentro de los límites.  
> * No ha llegado la orden de apagado desde tierra.

### **Seguridad**

**Nadie trabaja solo con la alta tensión: siempre está el mentor.** Aunque la corriente sea muy baja, una descarga duele, puede provocar un movimiento brusco y los condensadores pueden guardar carga después de apagar.

> * Trabajad en un lugar ventilado, porque el efecto corona produce ozono, y lejos de materiales inflamables.  
> * Antes de acercar la mano, quitad el tapón, esperad 30 segundos y descargad el hilo con la varilla conectada a masa.  
> * No midáis la alta tensión con un polímetro normal. Usad el divisor del diseño.  
> * Quien lleve marcapasos u otro dispositivo médico electrónico no debe acercarse.

**Preguntas**

> 1. ¿Por qué el hilo es fino y el anillo es redondeado?  
> 2. ¿Por qué hay que medir también la tensión y no solo la corriente?  
> 3. ¿Qué ocurre con T / I si la densidad baja un 5 %?  
> 4. Si se bloquea el programa, ¿qué impide que el propulsor siga encendido?

## **Recuperación, estructura y placas**

| Componente | Qué hace | Cómo funciona |
| :---- | :---- | :---- |
| Paracaídas | Mantiene la caída a unos 9 m/s | El aire lo frena. La velocidad se estabiliza cuando la resistencia del aire iguala al peso |
| Abertura central | Reduce el balanceo | Deja salir parte del aire por el centro en vez de por los bordes |
| Mosquetón giratorio | Evita que se enreden las cuerdas | Permite que el CanSat gire sin retorcer el cordino |
| Brida, tuercas de ojo y varillas | Unen el paracaídas al CanSat | Una cuerda en V tira de dos tuercas de ojo y de dos varillas M3 de acero, no del plástico. Debe aguantar 50 N, como un peso de 5,1 kg. Factor de seguridad de 5,4 (calculado) |
| Estructura de PLA | Sujeta y protege las piezas | Se imprime por capas. Es más débil entre capas, así que hay que orientar la pieza pensando en el esfuerzo. Son 8 piezas: un esqueleto donde se monta todo y una funda que se baja al final |
| Dos PCB de 1,0 mm (placas A y B) | Sujetan las piezas y las unen | Láminas de fibra de vidrio con las pistas de cobre ya dibujadas. Evitan los 185 puentes de cable a mano, que eran 185 ocasiones de equivocarse. En la A van el ESP32 y la radio; en la B, la alimentación y la medida. Entran en carriles y se fijan con cuatro puntos de silicona |
| Cables de silicona de 30 AWG | Unen las placas con lo demás | Son finos y flexibles. El camino de la batería usa un cable más grueso (22 AWG) porque lleva más corriente. Los dos del generador son de 28 AWG: son los que trae su conector, J2 |

**Tamaño del paracaídas.** v \= √(2 · m · g / (ρ · Cd · A)). Con m \= 0,35 kg, v \= 9 m/s, ρ \= 1,2 kg/m³ y Cd \= 0,8, sale A ≈ 0,09 m², un círculo de unos 34 cm de diámetro. El valor de Cd es una estimación; lo corregirá la prueba de caída. El patrón que vamos a coser está calculado para 325 g: 32,6 cm de diámetro acabado (34,6 cm al cortar), con una abertura de 4 cm.

**Preguntas**

> 1. Si el CanSat cae demasiado deprisa, ¿hay que hacer el paracaídas mayor o menor?  
> 2. ¿Por qué la velocidad acaba siendo constante?

## **Instrumentos que se quedan en tierra**

| Instrumento | Qué hace | Cómo lo usamos |
| :---- | :---- | :---- |
| Balanza de 0,001 g | Mide el empuje | El propulsor empuja hacia arriba o hacia abajo y cambia la lectura. Un gramo equivale a 0,0098 N. Hay que proteger la balanza del viento iónico y del campo eléctrico |
| Campana de vacío | Reproduce la presión de las alturas | Se extrae aire desde la presión del día (930-950 hPa en Madrid) hasta unos 800 hPa y se mide el empuje en cada paso. Así se comprueba la hipótesis |
| Polímetro | Mide tensiones bajas y continuidad | Se usa para revisar las soldaduras antes de conectar la batería |

## **Un segundo de vuelo, paso a paso**

> 1. La batería alimenta las dos ramas.  
> 2. El BME280 mide y el ESP32 calcula altitud, velocidad y densidad.  
> 3. El ESP32 comprueba los seguros y decide si el propulsor puede encenderse.  
> 4. El ADS1115 mide la corriente y la tensión del propulsor.  
> 5. Todas las medidas se guardan en la microSD.  
> 6. La radio envía un resumen con el identificador del equipo.  
> 7. La Yagi lo recibe y el portátil lo guarda y lo dibuja.

## **Respuestas**

**Cerebro.** 1\) Uno puede medir a ritmo constante mientras el otro espera a la tarjeta. 2\) Cada uno tiene una dirección distinta.

**Sensores y datos.** 1\) La presión del suelo cambia con el tiempo atmosférico; es el cero de la altitud. 2\) La radio envía una trama por segundo, muy poco para ver bien ciclos de 2 segundos. 3\) Para corregir el error del reloj del receptor.

**Comunicación.** 1\) Por el identificador del equipo y el código de control. 2\) Ganamos señal en una dirección y perdemos en las demás, así que hay que apuntarla.

**Alimentación.** 1\) No: sube la tensión a cambio de pedir más corriente a la batería, y una parte se pierde en calor. 2\) Confundiríamos la bajada de la batería con el efecto de la densidad del aire.

**Propulsor.** 1\) El hilo fino crea un campo intenso para ionizar; el anillo redondeado evita las chispas. 2\) Un cambio pequeño de tensión cambia mucho la corriente y podría confundirse con el efecto del aire. 3\) Según la hipótesis, baja también un 5 %. 4\) El vigilante reinicia la placa, las resistencias mantienen los transistores apagados y el programa no vuelve a encender el propulsor en ese vuelo.

**Recuperación.** 1\) Mayor. 2\) La resistencia del aire crece con la velocidad hasta igualar al peso; entonces la fuerza total es cero.

## **Fuentes**

[Bases oficiales de CanSat Spain 2026-2027](https://esero.es/wp-content/uploads/2026/09/bases-del-desafio-cansat-2026-2027.pdf), el PDR del equipo, la especificación del diseño (versión 4\) y la [tesis de K. Masuyama sobre propulsión electrohidrodinámica](https://dspace.mit.edu/handle/1721.1/77114) citada en el PDR.
