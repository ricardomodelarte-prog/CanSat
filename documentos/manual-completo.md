# **CanSat: manual completo**

Propulsor iónico en la atmósfera · CanSat Spain 2026-2027  
Para el equipo de 1.º de Bachillerato y su mentor  
Versión 3 · 24 de diciembre de 2026 · Sigue la especificación del diseño, versión 4

| Esto es material de estudio. Las bases piden que el diseño, la construcción, el programa, el análisis y los documentos sean del alumnado, y el jurado pregunta a los alumnos. Usad este manual para entender y para comprobar vuestro trabajo. El CDR lo tiene que escribir el equipo, con sus palabras, sus fotos y sus medidas. No copiéis párrafos de aquí: lo que no sepáis explicar sin leerlo todavía no está aprendido. |
| :---- |

## **Cómo leer las cifras**

Este proyecto todavía no tiene medidas propias. Por eso cada cifra importante lleva una marca:

| Marca | Qué significa |
| :---- | :---- |
| **medido** | Lo ha medido el equipo y está en el diario de pruebas. Hoy no hay ninguna cifra así. |
| **calc.** | Calculado con una fórmula conocida a partir de datos conocidos. |
| **est.** | Estimado: depende de una suposición o de lo que dice un vendedor. Puede fallar bastante. |
| **pendiente** | Aún no existe. Se dice de qué depende. P1 a P12 son las pruebas pendientes del apartado 15\. |

## **Índice**

| N.º | Apartado | Responde a |
| :---- | :---- | :---- |
| 1 | Cómo usar el manual | Qué leo primero |
| 2 | El concurso | Qué piden, cuándo y cómo puntúan |
| 3 | La misión | Qué queremos averiguar |
| 4 | La física desde cero | Por qué funciona, con ejemplos resueltos |
| 5 | El diseño completo | Qué lleva dentro y por qué |
| 6 | El programa | Qué decide el ordenador de a bordo |
| 7 | Montaje y pruebas por módulos | En qué orden se construye |
| 8 | Ensayos | Cómo se demuestra que cumple |
| 9 | Seguridad | Qué no se hace nunca |
| 10 | Operación | Listas para el día del vuelo |
| 11 | Análisis de datos | Del archivo a la conclusión |
| 12 | Averías frecuentes | No funciona, ¿qué miro? |
| 13 | Preguntas del jurado | Qué nos pueden preguntar |
| 14 | Organización | Quién hace qué, dinero y difusión |
| 15 | Qué queda pendiente | Qué no sabemos todavía |
| 16 | Glosario y fuentes | Qué significa esta palabra |

# **1\. Cómo usar el manual**

Nadie necesita leerlo de una vez. Todos leen los apartados 2, 3 y 9\. Después, cada uno empieza por lo suyo. El reparto es el del PDR.

| Quién | Papel principal | Lee primero | Y después |
| :---- | :---- | :---- | :---- |
| Ricardo | Diseño mecánico en 3D e integración | 5 (estructura, masa) y 7 | 8 (50 N, 20 g) y 10 |
| Jorge | Paracaídas y apoyo en el diseño 3D | 4 (paracaídas) y 8 (caída, 50 N) | 5 (estructura) y 10 |
| Mikel | Programa, adquisición y tratamiento de datos | 6 y 11 | 5 (radio, medida) y 12 |
| Agustín | Física del propulsor, hipótesis y calidad de los datos | 3, 4 y 9 | 8 (propulsor) y 11 |
| Pablo | Misión primaria, presupuesto y documentación | 2 y 5 (BME280, presupuesto) | 11 y 14 |
| Jaime | Difusión, patrocinio y vídeo | 14 y 3 | 13 y 5 (antenas) |
| Mentor | Orientar, acompañar y supervisar la alta tensión | 9 y 2 | 8 y 15 |

## **Un método que funciona**

> 1. Lee un apartado y ciérralo.  
> 2. Explícaselo a un compañero en dos minutos, sin mirar.  
> 3. Haz la cuenta del ejemplo con otros números.  
> 4. Contesta a las preguntas de ese tema del apartado 13\.  
> 5. Apunta lo que no hayas sabido responder y vuelve a esa parte.

Cada pieza debe tener dos personas que sepan explicarla: quien la hace y un suplente. El día de la defensa puede faltar alguien o puede que el jurado pregunte a otro.

## **Qué documento manda**

Si dos textos se contradicen, gana el primero de esta lista:

> 1. Las [bases oficiales](https://esero.es/wp-content/uploads/2026/09/bases-del-desafio-cansat-2026-2027.pdf) y lo que comunique por escrito la organización.  
> 2. La especificación del diseño (archivo docs/especificacion.md del proyecto).  
> 3. Los esquemas, el código, la lista de materiales, la lista de masas y la [guía de montaje](https://docs.google.com/document/d/12dXXRpoJmgWVBdLTncR_B8_fUwuxU8_hQXnVXbVaIic/edit) del proyecto.  
> 4. Este manual.  
> 5. El PDR. Sus objetivos siguen valiendo, pero algunas cifras cambiaron después.

### **Qué ha cambiado desde el PDR**

| Tema | En el PDR | Ahora |
| :---- | :---- | :---- |
| Alta tensión | 15-20 kV | 6-8 kV negativos. Con más no caben las distancias de seguridad |
| Generador | Módulo de 3,7 V | Ionizador comercial de 12 V, porque da tensión continua |
| Qué se mide en vuelo | Corriente | Corriente y tensión |
| Propulsor | Sin concretar | Dentro de un conducto, en la parte baja |
| Ensayo a baja presión | No estaba | En una campana de vacío. Es la prueba principal de la hipótesis |
| Balanza | 0,01 g | 0,001 g, porque el empuje previsto es de 0,1-0,2 g (est.) |
| Placa | Arduino Nano o ESP32 | ESP32 |

Es normal y positivo que un diseño cambie. Las bases valoran explicar por qué. Contadlo en el CDR.

### **Qué ha cambiado en esta versión del manual**

La versión 4 de la especificación cambia el montaje: dos placas de circuito impreso (PCB) a medida en vez de placas perforadas. Este manual se ha puesto al día con ella (24 de diciembre de 2026):

* **Masa:** 322,0 g nominales (est.), calculados con las dos PCB; cambiarán al pesar las piezas. No se prevé lastre, pero en el peor caso se pasaría de 350 g (apartado 5).  
* **Coste:** 395,84 € en lo que vuela, según la lista de materiales.  
* **Generador:** lleva un conector (J2). Se enchufa lo último y se desenchufa sin soldar.  
* **Radio:** 8 dBm en el CanSat y 2 dBm en tierra; la frecuencia se cambia por USB dentro de 433 MHz.  
* **Propulsor:** separación regulable de 8 a 12 mm; tres resistencias de 330 kΩ y fusibles rearmables, como en el esquema.  
* **Seguridad:** temporizador de hombre muerto de 200 ms y orden de apagado repetida hasta que el CanSat la confirma.  
* **Campana de vacío:** desde la presión del día hasta unos 800 hPa, a decidir por el equipo.  
* **Ya existen:** esquemas, programa de vuelo, receptor, programas de prueba, órdenes de compilación y guía de montaje. Nada está probado todavía con piezas reales.

# **2\. El concurso**

CanSat es un desafío de la Agencia Espacial Europea (ESA). En España lo coordina ESERO Spain. Hay que meter en el volumen de una lata un pequeño satélite de prueba, soltarlo desde cierta altura, recibir sus datos y explicar lo aprendido. Todo este apartado resume las [bases 2026-2027](https://esero.es/wp-content/uploads/2026/09/bases-del-desafio-cansat-2026-2027.pdf). Ante la duda, leed el original.

## **Fases y fechas oficiales**

| Fecha | Qué ocurre |
| :---- | :---- |
| 24 sep \- 30 nov 2026 (23:59) | **Fase 1, Imagina.** Inscripción y primera idea |
| 18 de diciembre de 2026 | Límite del **PDR**. El texto dice «antes del 18 de diciembre» y el calendario pone el 18 como fecha límite. Consta como entregado |
| Enero \- marzo de 2027 | **Fase 2, Construye.** Diseño, montaje, pruebas y CDR. Las bases no dan fechas de inicio y fin de esta fase |
| Marzo \- abril de 2027 | Límite del **CDR** y **Fase 3**, lanzamientos autonómicos. La fecha exacta la pone cada comunidad. **Pendiente** |
| 30 de abril de 2027 (23:59) | Límite del **PLR**, solo para los equipos que pasan a la fase nacional |
| 12 y 13 de mayo de 2027 | **Fase 4\.** Final nacional en Granada |
| 30 de junio \- 2 de julio de 2027 | **Fase 5\.** Cumbre de Ingeniería Espacial CanSat en ESTEC (Noordwijk, Países Bajos), para el equipo ganador |

La plaza para la final es de un equipo por comunidad o ciudad autónoma. Si en un territorio no hay fase propia, ESERO Spain selecciona por internet.

## **Reglas de participación**

> * Equipos de 3 a 6 estudiantes de 14 a 19 años, de ESO, Bachillerato o Grado Medio. Cada alumno está en un solo equipo.  
> * Al menos la mitad del equipo debe tener la nacionalidad de un Estado miembro o asociado de la ESA.  
> * El adulto responsable (Team Leader) orienta, asesora y acompaña. **No puede hacer** el diseño, la construcción, el programa, el análisis ni los documentos.  
> * La comunidad autónoma puede añadir condiciones y trámites propios. Hay que comprobarlo.  
> * Las decisiones del jurado son definitivas.

## **Los tres documentos**

Los elabora el alumnado. ESERO Spain publica indicaciones de formato para cada uno: buscadlas antes de escribir.

### **PDR, revisión preliminar del diseño**

Describe la propuesta antes de construir. Debe incluir: composición y organización del equipo, misión primaria, objetivos e idea de la misión secundaria, características previstas, planificación, presupuesto inicial y estrategia de difusión. Puede volver con recomendaciones: hay que responder a cada una en el CDR.

### **CDR, revisión crítica del diseño**

**Máximo 20 páginas.** Demuestra que el diseño es viable y que está avanzado. El CanSat no tiene que estar terminado. Puede llevar enlaces a vídeos breves. Contenido mínimo:

|  | Lo que piden las bases | De dónde sale vuestro material |
| :---- | :---- | :---- |
| ☐ | Objetivos de las misiones primaria y secundaria | Apartado 3 y vuestro PDR |
| ☐ | Diseño, componentes y sistemas principales | Apartado 5, esquemas y Onshape |
| ☐ | Estación terrena y comunicaciones | Apartados 5 y 6 |
| ☐ | Evidencias de que se cumplen los requisitos | Tabla R1-R15 y fotos |
| ☐ | Pruebas realizadas y análisis de resultados | Apartado 8 y diario de pruebas |
| ☐ | Plan de operaciones durante la misión | Apartado 10 |
| ☐ | Presupuesto actualizado y detallado | Hoja de gastos |
| ☐ | Organización y reparto de responsabilidades | Apartado 14 |
| ☐ | Difusión realizada | Registro de Jaime |
| ☐ | Búsqueda de financiación o patrocinio, si la hubo | Correos y respuestas |
| ☐ | Qué se hizo con las recomendaciones del PDR, si corresponde | Tabla recomendación \- respuesta |

### **PLR, informe previo al lanzamiento**

Solo si pasáis a la final. Refleja el estado final. Contenido mínimo: descripción final de las dos misiones; diseño y configuración final; sistemas, componentes y software; estación terrena y comunicaciones; resultados de las pruebas; evidencias de los requisitos; procedimiento de lanzamiento, adquisición de datos y recuperación; problemas encontrados y soluciones; presupuesto final; y mejoras hechas por las recomendaciones y por lo aprendido en la fase autonómica.

## **Requisitos R1 a R15**

«Cómo lo cumplimos» describe el diseño. Ninguna prueba está hecha todavía, así que todas las evidencias están **pendientes**. Guardad foto, vídeo o tabla de cada una.

| Requisito | Qué piden las bases | Cómo lo cumplimos | Cómo se demuestra |
| :---- | :---- | :---- | :---- |
| **R1** Dimensiones | 115 mm de alto y 66 mm de diámetro. Antenas de radio y GPS, arriba o abajo, nunca a los lados. Antenas, enganches y paracaídas plegado sobresalen como mucho 45 mm en altura y nada por los lados | Cuerpo de 66 mm por fuera, 63,6 mm por dentro. Antena plegada con el paracaídas | Foto con calibre y paso por una plantilla de 66 mm. Medir el diámetro en varios puntos: el PLA impreso puede quedar algo más grande |
| **R2** Masa | 300-350 g con el sistema de recuperación. Si falta masa, se añade lastre | 322 g (est., cambiará al pesar); lo probable, 314-333 g. Si todo saliese en su máximo, 369 g: hay que pesar cada pieza y recortar si pasa de 340 g | Foto en la báscula, completo |
| **R3** Materiales | Prohibidos explosivos, detonadores, pirotecnia y materiales inflamables o peligrosos, incluidas las LiPo. Pueden pedir la ficha de seguridad (SDS) | Celda 18650 de ion-litio con cuerpo metálico, protección y fusibles rearmables. Alta tensión consultada por escrito (P1) | Fichas de la celda y respuesta de la organización |
| **R4** Alimentación | Autónoma, 4 horas seguidas encendido, baterías fáciles de cambiar | 0,21 A y 3 Ah: unas 13 h (est.) | Registro de 4 h y vídeo del cambio de batería |
| **R5** Encendido | Interruptor o sistema general accesible | Interruptor deslizante en la tapa superior | Foto y demostración |
| **R6** Recuperación | Paracaídas o equivalente, seguro y reutilizable. Se recomiendan colores llamativos | Paracaídas circular con abertura central, de color vivo | Vídeos de varias caídas con el mismo paracaídas |
| **R7** Resistencia | La unión con el CanSat aguanta al menos 50 N, probado antes | Anclaje, cordino y mosquetón dimensionados para ello | Vídeo con 5,1 kg colgados |
| **R8** Velocidad | Recomendado: 8-12 m/s y 120 s como máximo (170 s si hay aterrizaje controlado) | 9 m/s: 56 s desde 500 m y 111 s desde 1.000 m (calc.) | Vídeo y cálculo de la caída |
| **R9** Estructura | Soportar hasta 20 g en el lanzamiento | Placas en carriles con silicona, cables sujetos y fijador en las tuercas de ojo | Informe del ensayo acordado con el mentor |
| **R10** Frecuencia | Usar la frecuencia asignada. El sistema debe permitir cambiarla | Se cambia por USB, sin recompilar, entre 433,175 y 434,665 MHz. Solo en ESPERA; la placa se reinicia sola | Recepción grabada en dos frecuencias |
| **R11** Control de radio | Mando accesible para activar o desactivar la transmisión | Segundo interruptor en la tapa superior | Vídeo: se apaga y dejan de llegar tramas |
| **R12** Identificación | Distinguir sin duda vuestros datos de los de otros equipos | Identificador del equipo y código de control en cada trama | Prueba con una trama de otro identificador, que se descarta |
| **R13** Localización | Recomendado: GPS, zumbador o similar | GPS y zumbador | Búsqueda real en un parque |
| **R14** Presupuesto | 500 € como máximo en lo que vuela, donaciones incluidas a precio de mercado. La estación de tierra y las herramientas no cuentan | 395,84 € según la lista de materiales; 16,00 € (4 %) son precios estimados | Hoja de gastos con facturas o enlaces |
| **R15** Preparación | Quedar listo para volar, rápido y con seguridad, en el tiempo que dé la organización | Dos interruptores y tapón accesibles, y listas de comprobación | Ensayo cronometrado, dos veces seguidas |

**Ojo con R10.** El módulo de radio elegido, el Ra-02, solo funciona entre 410 y 525 MHz. Dentro de la banda de 433 MHz basta con la orden freq. Si la organización asignase 868 MHz, haría falta: otro módulo de 868 MHz (por ejemplo, Ra-01H o RFM95W), con otras patillas, así que habría que volver a cablear y a dibujar el esquema; cambiar el tipo de radio y los límites de frecuencia en el código; una antena de unos 82 mm y otra Yagi. Además, en 868,0-868,6 MHz solo se puede emitir el 1 % del tiempo: una trama cada 10 s, o usar 869,4-869,65 MHz, que admite el 10 %. Preguntad la banda en la misma consulta que la altura.

## **Inspección técnica**

Ningún CanSat vuela sin pasarla y sin autorización. Comprueban: dimensiones y masa, integración de las piezas, acceso al encendido, recuperación y su fijación, configuración de la radio y posibilidad de usar la frecuencia asignada, activación y desactivación de la transmisión, y estado general sin nada que comprometa la seguridad. Para lo que no se ve a simple vista (50 N, 4 h, 20 g) pueden pedir evidencias o que repitáis la prueba. Si algo falla, se puede arreglar dentro del tiempo disponible y si es seguro hacerlo.

## **Día del lanzamiento**

> 1. Inspección y asignación de frecuencia. No se transmite hasta que la organización lo diga.  
> 2. Preparación y entrega al personal. **Desde ese momento no se toca** sin permiso expreso.  
> 3. Vuelo. Recibís y guardáis los datos en tierra.  
> 4. Recuperación según las indicaciones. Nadie entra por su cuenta en la zona de lanzamiento ni sale de las áreas habilitadas.  
> 5. Cuando lo devuelven, descargáis los datos, los analizáis y preparáis la defensa.

En la final, los cohetes suben entre 500 y 1.000 m (orientativo). En la fase autonómica, la organización elige cohete, avión, dron, globo u otro medio. **No sabemos todavía la altura** (P12).

El jurado puede preguntar durante toda la jornada, también mientras esperáis. Contestan los alumnos.

## **Evaluación: cómo se reparte la nota**

| Bloque | Peso | Qué valoran las bases |
| :---- | :---- | :---- |
| A. Logros técnicos | **35 %** | Calidad técnica y objetivos alcanzados; diseño e integración; hardware, software, radio y recuperación; proceso de diseño, construcción y pruebas; resolución de problemas y mejoras. Si algo falla en vuelo, analizar las causas y proponer soluciones |
| B. Valor científico | **30 %** | Sobre todo la misión secundaria: preguntas y objetivos claros, sensores y métodos adecuados, calidad de los datos, análisis, conclusiones, principios científicos, limitaciones y mejoras |
| C. Competencias profesionales | **25 %** | Planificación, reparto, coordinación, tiempo y recursos; documentación y defensa; terminología y unidades; participación activa y equilibrada; pruebas de que el trabajo es del alumnado |
| D. Difusión y financiación | **10 %** | Calidad y alcance de la difusión; detectar necesidades, gestionar un presupuesto y buscar recursos. Conseguir dinero no da más puntos por sí mismo: cuenta la estrategia |

### **Qué hacer para puntuar en cada bloque**

|  | Hacedlo | Evitad |
| :---- | :---- | :---- |
| **A** | Una tabla de requisitos con su evidencia. Antes y después de cada mejora. Ensayar dos veces el vuelo completo. Tener un plan para cada fallo | Decir «funciona» sin una medida. Esconder un fallo |
| **B** | Escribir la predicción antes de medir. Repetir al menos 10 veces. Gráficas con unidades y barras de error. Comparar con la teoría y decir qué no se puede concluir | Elegir solo los datos que gustan. Presentar como medido el empuje calculado en vuelo |
| **C** | Diario de pruebas con autor y fecha. Reunión semanal con acta de tres líneas. Que hablen los seis y que cada uno explique también una parte ajena | Que conteste siempre el mismo o el mentor. Unidades mal escritas |
| **D** | Plan con público, medio y fecha. Guardar alcance, fotos y respuestas, también los «no» de las empresas | Publicar mucho sin explicar nada. Prometer un logo sin permiso |

### **Premios de la fase nacional**

Mejor Proyecto CanSat (la mayor puntuación global; representa a España), Mejor Logro Técnico, Misión Científica más Destacada, Mejor Difusión y Patrocinio, y Equipo más Profesional. Puede haber un Premio Honorífico. Los premios específicos no se acumulan.

### **Final nacional**

Programa provisional. Miércoles 12 de mayo: acreditación, inspección y frecuencias. Jueves 13: lanzamientos, análisis, defensa, premios y clausura. ESERO Spain paga alojamiento y comida de hasta seis estudiantes y el Team Leader. **El viaje a Granada lo paga el equipo**: prevedlo en la búsqueda de financiación. Consultas generales: cansat@esero.es.

# **3\. La misión**

## **La misión en un minuto**

El CanSat baja en paracaídas a unos 9 m/s. Mide temperatura, presión y humedad y las envía por radio una vez por segundo. Esa es la **misión primaria**, obligatoria e igual para todos (las bases piden temperatura y presión).

En la parte de abajo lleva un **propulsor iónico**: un hilo muy fino a unos −6 a −8 kV (miles de voltios, negativos) y un anillo de aluminio unido a masa, que es el cero de tensión del circuito. El hilo carga moléculas de aire, estas viajan hacia el anillo y empujan el aire. Durante la caída se enciende y se apaga cada 2 segundos y se miden su corriente y su tensión. Esa es la **misión secundaria**.

| Pregunta. ¿Cómo cambia el rendimiento de un propulsor iónico cuando el aire es menos denso? Hipótesis. El empuje por cada amperio, T/I, baja en la misma proporción que la densidad del aire. Si la densidad baja un 9 %, T/I baja un 9 %. |
| :---- |

## **De dónde sale la hipótesis**

Un ion (molécula con carga eléctrica) avanza chocando con moléculas neutras. En cada choque les da parte de su impulso. El modelo más sencillo dice que el empuje *T* es:

*T* \= *I* · *d* / *μ*

*I* es la corriente, *d* la separación entre hilo y anillo, y *μ* (mu) la movilidad, que dice con qué facilidad se mueven los iones. En aire menos denso hay menos choques y *μ* aumenta: *μ* es inversamente proporcional a la densidad *ρ* (ro). Entonces *T*/*I* \= *d*/*μ* es proporcional a *ρ*.

## **Qué se mide y dónde**

|  | En vuelo | En tierra |
| :---- | :---- | :---- |
| Se mide | Corriente y tensión del propulsor, presión, temperatura y humedad | Empuje, corriente, tensión, presión, temperatura y humedad |
| No se mide | **El empuje.** Es unas 1.800 veces menor que el peso (calc. con 1,8 mN y 322 g, masa calculada) y queda oculto por los movimientos de la caída | El efecto de la caída real |
| Responde a | Cómo cambian corriente y tensión con la densidad. Si el propulsor funciona cayendo. Si molesta a la radio | Si T/I baja como la densidad. **Aquí se comprueba la hipótesis** |
| Cuándo | El día del lanzamiento | Febrero de 2027, en la campana de vacío |

En vuelo se puede *estimar* el empuje con la corriente medida y la relación T/I obtenida en tierra. Hay que llamarlo siempre **empuje estimado**. Usarlo como prueba de la hipótesis sería un razonamiento circular, porque ya la da por buena.

## **Por qué hay que medir tres cosas más**

> * **Tensión.** Si la tensión baja un 1 %, la corriente baja un 3-5 % (est.). Sin medirla, confundiríamos un fallo del generador con un efecto del aire.  
> * **Humedad y temperatura.** Hacen falta para calcular la densidad, y la humedad cambia los iones que se forman.  
> * **El propulsor apagado.** La diferencia entre encendido y apagado elimina errores que cambian despacio.

## **Cuánto cambia el aire según la altura**

Cambio de densidad desde el suelo de Madrid (calc. con la atmósfera estándar: 6,5 °C menos por kilómetro). No depende de la presión del suelo, que en Madrid es de unos 930-950 hPa, sino de su temperatura: cada intervalo va de un día a 25 °C a uno a 5 °C. Los ciclos útiles cuentan desde que se detecta la caída hasta que el propulsor se apaga cerca del suelo. Del tramo de caída se descuentan los 10 m bajo el máximo que hacen falta para detectar la caída, 1 s de confirmación (9 m a 9 m/s) y los 30 m finales, con el propulsor apagado; en el perfil bajo, 5 m, 0,5 s (4,5 m) y 15 m. Quedan H − 49 m (perfil normal) y H − 24,5 m (perfil bajo), que a 9 m/s se reparten en ciclos enteros de 4 s y de 1 s. Por ejemplo, a 500 m: 451 m son 50,1 s, es decir, 12 ciclos de 4 s; y 475,5 m son 52,8 s, es decir, 52 ciclos de 1 s. No se cuenta la aceleración del principio de la caída.

| Suelta | La densidad baja | Caída a 9 m/s | Ciclos normales (4 s) | Ciclos cortos (1 s) |
| :---- | :---- | :---- | :---- | :---- |
| 100 m | 0,9-1,0 % | 11 s | 1 | 7 |
| 120 m | 1,1-1,2 % | 13 s | 1 | 9 |
| 500 m | 4,6-4,9 % | 56 s | 12 | 52 |
| 1.000 m | 9,0-9,6 % | 111 s | 26 | 108 |

Son las cifras de la especificación, y coinciden con la cuenta de docs/manual/cuentas.py. En el vuelo real cambiarán un poco: dependen de la velocidad de caída de verdad.

## **Si la suelta es baja: 100-120 m**

Con un dron, la densidad cambia solo un 1 %. Eso movería la corriente un 2-3 % (est.), lo mismo que una pequeña variación de tensión o de humedad. **En ese vuelo no se puede comprobar la hipótesis.** Decirlo con claridad suma puntos: demuestra que entendéis el límite del experimento. El plan es:

> 1. Elegir el **perfil bajo** por USB: ciclos de 0,5 s encendido y 0,5 s apagado.  
> 2. Cambiar el objetivo del vuelo: demostrar que funciona cayendo, medir cuánto se repiten los ciclos y comprobar que no estropea la radio ni los sensores.  
> 3. Responder a la hipótesis con la campana de vacío, que no depende del lanzamiento.

Se usa el perfil bajo por debajo de unos 250 m. La altura real es una pregunta pendiente (P12).

## **Qué sería un buen resultado**

| Nivel | Qué se puede afirmar |
| :---- | :---- |
| Mínimo | Misión primaria completa: datos recibidos, gráficas de altitud y temperatura, y CanSat recuperado |
| Demostración tecnológica | El propulsor funcionó en la caída, con seguridad y sin perder más tramas de radio |
| Resultado parcial | La corriente cambió con la densidad, con la tensión controlada |
| Resultado completo | En tierra, T/I frente a densidad comparado con la teoría, con su incertidumbre. Vale tanto si confirma la hipótesis como si no |

# **4\. La física desde cero**

Cada tema tiene la idea, la fórmula y un ejemplo resuelto. Los resultados son cálculos, no medidas.

## **Unidades y prefijos**

| Magnitud | Unidad | Equivalencia útil |
| :---- | :---- | :---- |
| Presión (p) | pascal, Pa | 1 hPa \= 100 Pa \= 1 mbar |
| Temperatura (T) | kelvin, K | T(K) \= t(°C) \+ 273,15 |
| Fuerza | newton, N | El peso de 1 g es 0,0098 N \= 9,8 mN |
| Tensión (V) | voltio, V | 1 kV \= 1.000 V |
| Corriente (I) | amperio, A | 1 µA \= 10−6 A |
| Resistencia (R) | ohmio, Ω | 1 GΩ \= 109 Ω; 1 MΩ \= 106 Ω; 1 kΩ \= 1.000 Ω |
| Potencia (P) | vatio, W | 1 W \= 1 J por segundo |
| Capacidad (C) | faradio, F | 1 µF \= 10−6 F; 1 nF \= 10−9 F |

**Regla de oro:** antes de meter un número en una fórmula, pásalo a la unidad base (Pa, K, V, A, Ω, m, kg, s). Cuidado con las letras repetidas: en este tema T es temperatura o empuje según la fórmula, y siempre lo indicamos.

## **Presión y altitud**

**Idea.** La presión es el peso del aire que tenemos encima, repartido por cada metro cuadrado. Al subir queda menos aire encima y la presión baja: cerca del nivel del mar, 1 hPa cada 8,3 m; a 650 m de altitud, 1 hPa cada 8,9 m (calc.).

**Fórmula** de la atmósfera estándar:

*h* \= (*T*0 / 0,0065) · \[1 − (*p* / *p*0)0,1903\]

*h* es la altura sobre la salida en metros, *p*0 y *T*0 la presión y la temperatura (en kelvin) en la salida, y 0,0065 K/m lo que se enfría el aire al subir. Con *T*0 \= 288,15 K (15 °C), el primer factor vale 44.330 m, que es el número que veréis en muchos libros.

**Ejemplo.** *p*0 \= 1.013,25 hPa, *p* \= 954,6 hPa, 15 °C. El cociente es 0,9421; elevado a 0,1903 da 0,9887. Entonces *h* \= 44.330 · (1 − 0,9887) ≈ **500 m**.

**Por qué se mide p₀ justo antes de volar.** El tiempo atmosférico mueve la presión varios hPa en unas horas. Con 3 hPa de error, la altitud sale mal en unos 25 m. El programa actualiza despacio esa referencia mientras espera en la rampa.

## **Velocidad de caída a partir de la altitud**

La velocidad es lo que cambia la altura dividido entre el tiempo: *v* \= Δ*h* / Δ*t*. Si pasa de 430 m a 412 m en 2 s, *v* \= −18 / 2 \= **−9 m/s**. El signo menos indica que baja.

Restar dos medidas seguidas amplifica el ruido. Si la altura tiene un error de 0,2 m y se mide cada 0,04 s, el error de la velocidad sería de unos 7 m/s. Por eso el programa usa un filtro: predice la siguiente altura, la compara con la medida y corrige solo una parte de la diferencia.

## **Densidad del aire**

**Idea.** La densidad dice cuánta masa de aire hay en cada metro cúbico. Sube con la presión y baja con la temperatura.

*ρ* \= *p* / (287 · *T*)

Con *p* en pascales, *T* en kelvin y *ρ* en kg/m³. El 287 es la constante del aire seco, en J/(kg·K).

**Ejemplo 1\.** 101.325 Pa y 15 °C: *ρ* \= 101.325 / (287 · 288,15) \= **1,225 kg/m³**.

**Ejemplo 2\.** 94.000 Pa y 25 °C: *ρ* \= 94.000 / (287 · 298,15) \= **1,10 kg/m³**. Un día de calor en Madrid ya tiene un 10 % menos de densidad que el aire estándar a nivel del mar.

**Humedad.** El vapor de agua pesa menos que el aire seco, así que el aire húmedo es menos denso. A 940 hPa y 20 °C, pasar del 0 al 60 % de humedad baja la densidad un 0,6 % (calc.). Es poco, pero en un vuelo de 100 m el cambio total es del 1 %. El programa hace esta corrección.

**Sensibilidad.** Un error de 1 °C cambia la densidad un 0,35 %. Uno de 1 hPa, un 0,1 %. Aquí la temperatura es más delicada que la presión.

## **Velocidad límite y paracaídas**

**Idea.** Al caer, el aire frena con una fuerza que crece con el cuadrado de la velocidad. Cuando esa fuerza iguala al peso, la fuerza total es cero y la velocidad deja de aumentar: es la **velocidad límite**.

*v* \= √(2 · *m* · *g* / (*ρ* · *C*d · *A*))  
*A* \= 2 · *m* · *g* / (*ρ* · *C*d · *v*²)

*m* es la masa, *g* \= 9,81 m/s², *A* el área de la tela y *C*d un número sin unidades que depende de la forma. Para un círculo plano tomamos 0,8 (est.). Lo corregirá la prueba de caída.

**Ejemplo.** *m* \= 0,35 kg, *v* \= 9 m/s, *ρ* \= 1,2 kg/m³:

*A* \= 2 · 0,35 · 9,81 / (1,2 · 0,8 · 81\) \= 0,0883 m²  
diámetro \= 2 · √(*A* / π) \= 0,335 m ≈ **34 cm**

| Masa | Diámetro para 8 m/s | Diámetro para 9 m/s | Diámetro para 12 m/s |
| :---- | :---- | :---- | :---- |
| 300 g | 35 cm | 31 cm | 23 cm |
| 310 g | 36 cm | 32 cm | 24 cm |
| 350 g | 38 cm | 34 cm | 25 cm |

Son diámetros del círculo con el área efectiva, calculados con *ρ* \= 1,2 kg/m³. Si la abertura central quita tela, hay que compensarlo. Un paracaídas hecho para 350 g baja un CanSat de 322 g (calculado) a 8,6 m/s, que sigue dentro de 8-12 m/s. En altura, con menos densidad, cae un poco más deprisa: con *ρ* \= 1,0 pasaría de 8,6 a 9,4 m/s. El patrón que vamos a coser está calculado para 325 g: 32,6 cm de diámetro acabado (34,6 cm al cortar).

**La apertura.** En caída libre se llega a 9 m/s en 0,9 s y 4 m. El tirón al abrirse es mucho mayor que el peso, que es de solo 3 N. De ahí los 50 N de las bases.

**Masa colgada para 50 N:** *m* \= *F* / *g* \= 50 / 9,81 \= **5,1 kg**.

## **Ley de Ohm y potencia**

**Idea.** La tensión empuja las cargas, la corriente es cuánta carga pasa por segundo y la resistencia se opone.

*V* \= *I* · *R* *P* \= *V* · *I*

**Ejemplo 1, medir la corriente.** Por la resistencia de 1 kΩ pasan 50 µA: *V* \= 50·10−6 · 1.000 \= **0,050 V**. Medimos esa tensión y deducimos la corriente.

**Ejemplo 2, potencia del propulsor.** 7.000 V y 30 µA: *P* \= 7.000 · 30·10−6 \= **0,21 W**. Mucha tensión con muy poca corriente es poca potencia.

**Ejemplo 3, autonomía.** La batería guarda 3 Ah (3 amperios durante una hora). Con 0,21 A: 3 / 0,21 \= 14,3 h. Contando solo el 90 % útil, **unas 13 h** (est.).

**Ejemplo 4, un elevador no regala energía.** Para dar 12 V y 0,1 A (1,2 W) con un 85 % de rendimiento desde una batería de 3,7 V, hay que sacar 1,2 / (3,7 · 0,85) \= **0,38 A**. Sube la tensión y, a cambio, pide más corriente. El 0,1 A es un valor de ejemplo: el consumo del ionizador está pendiente de medir. Con la misma cuenta al revés, el fusible rearmable F2 de 0,5 A deja al generador como mucho 3,7 · 0,5 · 0,85 / 12 \= **0,13 A a 12 V** (est.). Por eso en P2 se mide su corriente de entrada.

## **Divisor de tensión**

**Idea.** Dos resistencias en serie comparten la misma corriente y se reparten la tensión en proporción a su valor. Así, una tensión enorme se convierte en una pequeña que sí se puede medir.

*V*medida \= *V* · *R*baja / (*R*alta \+ *R*baja)

**Ejemplo.** 8.000 V, *R*alta \= 2 GΩ (dos de 1 GΩ) y *R*baja \= 100 kΩ. La corriente es 8.000 / 2.000.100.000 \= 4 µA. En la resistencia pequeña quedan **0,40 V**.

**Cuánto se fía uno de ese 0,40 V.** Sin una sonda de alta tensión no se puede calibrar el divisor. La tensión del hilo se da entonces con la tolerancia de las resistencias: un 1 % en cada una de 1 GΩ y un 0,1 % en la de 100 kΩ, unos **±1,5 %** en total según la especificación.

**Por qué dos de 1 GΩ.** Cada una soporta la mitad, unos 4 kV. Una sola tendría 8 kV entre sus patas y podría saltar una chispa por fuera.

**Por qué no sirve un polímetro normal.** No está hecho para esa tensión y es peligroso. Además, su resistencia interna, normalmente de unos 10 MΩ, dejaría pasar una corriente enorme para el ionizador y la tensión se hundiría: el aparato cambiaría lo que mide.

## **Condensadores**

**Idea.** Guardan carga eléctrica. Junto a un módulo, dan un empujón de corriente cuando la radio lo necesita. En la alta tensión son un peligro, porque siguen cargados después de apagar.

*Q* \= *C* · *V* Δ*V* \= *I* · *t* / *C* *τ* \= *R* · *C*

**Ejemplo 1\.** Un condensador de 100 µF da 0,1 A durante 1 ms. Su tensión baja Δ*V* \= 0,1 · 0,001 / 0,0001 \= **1 V**. Es demasiado para 3,3 V, así que el regulador debe ayudar o el condensador debe ser mayor.

**Ejemplo 2, por qué se esperan 30 s.** *τ* (tau) es el tiempo en que la tensión baja al 37 %. Si el ionizador tuviese 1 nF (suposición), se descargaría por los 2 GΩ del divisor con *τ* \= 2·109 · 10−9 \= 2 s. Para pasar de 8.000 V a 50 V hacen falta 5 veces *τ*, unos 10 s. Los 30 s dejan margen. La capacidad real es desconocida: por eso, **además de esperar, se toca con la varilla de descarga**.

## **Campo eléctrico y efecto corona**

**Campo.** Es la fuerza que sentiría cada culombio de carga. Entre dos placas planas vale *E* \= *V* / *d*. El aire seco aguanta unos 3 kV por milímetro; después salta una chispa.

**Corona.** Alrededor de una punta o de un hilo fino el campo es mucho mayor que lejos de él. Puede superar el límite solo en una capa muy delgada: el aire se ioniza ahí, con un brillo violeta débil y un siseo, sin que la chispa llegue al otro lado. Eso es el efecto corona. Si la zona ionizada alcanza el anillo, salta la chispa.

**Ley de Peek.** Es una fórmula experimental que da el campo en la superficie de un hilo limpio cuando empieza la corona:

*E*0 \= 30 · *δ* · (1 \+ 0,301 / √(*δ* · *r*)) kV/cm

*r* es el radio del hilo en centímetros y *δ* (delta) la densidad del aire dividida entre la del aire normal. Es la versión para hilos. Con *r* \= 0,0025 cm y *δ* \= 1, *E*0 \= 211 kV/cm. La tesis de Masuyama usa la variante para cilindros coaxiales, con 31 y 0,308, que da un 5 % más. Si se aproxima el anillo a un cilindro de 4 mm de grosor colocado a 12 mm, la corona empieza a estas tensiones (est.):

| Hilo | Separación 8 mm | Separación 12 mm (máxima) |
| :---- | :---- | :---- |
| **0,05 mm** (elegido) | 4,0 kV | **4,3 kV** |
| 0,1 mm | 5,4 kV | 6,0 kV |

Con un ionizador de 6-8 kV, el hilo de 0,1 mm casi no arrancaría. Por eso se eligió el de 0,05 mm. El hilo real tiene polvo y es un hexágono, así que el valor verdadero se medirá.

**Corriente.** Desde que empieza la corona crece deprisa con la tensión, según la ley de Townsend:

*I* \= *k* · *μ* · *V* · (*V* − *V*0)

*V*0 es la tensión de inicio y *k* depende de la geometría. Para nuestra geometría la estimación da unos 15 µA a 6 kV, 29 µA a 7 kV y 45 µA a 8 kV. La especificación prevé 10-50 µA (est.).

**Dos efectos que se confunden.** A 7 kV, estas fórmulas dicen que un 1 % menos de tensión baja la corriente un 3,7 %, y que un 1 % menos de densidad la **sube** un 2 %, porque los iones se mueven mejor y la corona empieza antes (est.). Atención: en vuelo la corriente debería ser *mayor* arriba. Lo que baja con la altura es T/I.

## **Movilidad iónica**

**Idea.** Un ion empujado por un campo no acelera sin fin, porque choca miles de millones de veces por segundo. Alcanza una velocidad media proporcional al campo:

*v*ion \= *μ* · *E* *μ* \= *μ*0 · *ρ*0 / *ρ*

En aire normal, *μ* ≈ 2·10−4 m²/(V·s). Depende del tipo de ion y, sobre todo, de la humedad: la tesis de Masuyama cita 2,16·10−4 en aire seco y 1,60·10−4 en aire saturado, un 26 % menos. Por eso hay que anotar la humedad en cada medida y mantenerla lo más constante posible en la campana. No hace falta conocer *μ* con exactitud si comparamos medidas hechas con el mismo aparato y la misma humedad.

**Ejemplo.** 7.000 V en 12 mm dan un campo medio de 583.000 V/m. Los iones irían a 2·10−4 · 583.000 \= **117 m/s** y cruzarían en 0,1 ms (est.).

**Por qué el viento importa.** El CanSat cae a 9 m/s. Si ese aire entrase entero en el propulsor, se sumaría o se restaría a los iones: 9 / 117 \= 8 %. Es casi lo mismo que el efecto de bajar 1.000 m. De ahí el conducto y la prueba del ventilador (P5).

## **Empuje electrohidrodinámico**

**Idea.** La fuerza eléctrica empuja a los iones y ellos, con sus choques, empujan el aire. Por la tercera ley de Newton, el aire empuja al propulsor en sentido contrario. La carga que hay en vuelo en cada momento es *Q* \= *I* · *t*, con *t* \= *d* / (*μ*·*E*). La fuerza es *Q* · *E*, y al sustituir queda:

*T* \= *I* · *d* / *μ*

**Ejemplo.** *I* \= 30 µA, *d* \= 0,012 m, *μ* \= 2·10−4: *T* \= 30·10−6 · 0,012 / 2·10−4 \= 0,0018 N \= **1,8 mN**. La balanza vería 0,18 g.

| Corriente | 10 µA | 20 µA | 50 µA |
| :---- | :---- | :---- | :---- |
| Empuje (est.) | 0,6 mN | 1,2 mN | 3,0 mN |
| Lectura en la balanza | 0,06 g | 0,12 g | 0,31 g |

**Límites del modelo.** Supone que todo va en línea recta, que no hay pérdidas y que el aire exterior está quieto. El empuje real suele ser menor: el aire roza con el anillo y con el conducto. El modelo sirve para predecir la *forma* de la relación; el valor se mide.

## **Ruido, promedios y señal**

**Ruido** es lo que cambia al azar de una medida a otra. **Deriva** es lo que cambia despacio, como un sensor que se calienta. **Señal** es lo que buscamos.

> * **Promediar** reduce el ruido. Con *N* medidas independientes, el error de la media es *s* / √*N*. Con 4 veces más datos, la mitad de error.  
> * **Encender y apagar** elimina la deriva, porque se resta lo que ya había sin propulsor.  
> * **Nada de esto** quita un error sistemático, como una resistencia mal medida. Para eso se calibra.

**Ejemplo.** Cada ciclo normal deja 1,7 s útiles, porque se descartan los primeros 0,3 s. A 50 medidas por segundo son 85 datos. Si cada uno tiene un ruido de 0,5 µA, la media tiene 0,5 / √85 \= **0,05 µA**. Con el perfil corto solo quedan 10 datos por fase y el error sería de 0,16 µA.

## **Incertidumbre**

Una medida sin su incertidumbre está incompleta. Se escribe (valor ± incertidumbre) unidad, con una o dos cifras en la incertidumbre y las mismas decimales en el valor.

**Ejemplo con datos inventados para practicar.** Diferencia entre encendido y apagado en 8 ciclos, en µA: 22,9; 22,5; 23,1; 22,7; 23,3; 22,5; 22,9; 23,1.

> 1. Media: 22,88 µA.  
> 2. Desviación típica (cuánto se separan los datos de la media): *s* \= 0,29 µA.  
> 3. Incertidumbre de la media: 0,29 / √8 \= 0,10 µA.  
> 4. Resultado: **(22,9 ± 0,1) µA**, contando solo el azar.

**Combinar errores.** Si un resultado es un producto o un cociente de magnitudes independientes, se combinan los porcentajes: √(a² \+ b² \+ …). Con un 3 % en la corriente, un 4 % en la separación y un 10 % en la movilidad, el empuje teórico tiene √(9 \+ 16 \+ 100\) \= **11 %**. El error mayor manda: mejorar los pequeños no ayuda.

**Comparar.** Si dos resultados se separan menos que su incertidumbre combinada, los datos son compatibles. Eso no demuestra que sean iguales.

# **5\. El diseño completo**

Es el diseño aprobado en la especificación. Su versión 4 cambia el montaje: la electrónica va en dos PCB a medida. Los esquemas eléctricos están dibujados en KiCad (hardware/cansat.pdf y hardware/tierra.pdf) y pasan sin errores la comprobación eléctrica, pero todavía nadie los ha montado. Dónde va cada pieza en las placas, el orden de soldadura y la tabla de cables están en la [guía de montaje](https://docs.google.com/document/d/12dXXRpoJmgWVBdLTncR_B8_fUwuxU8_hQXnVXbVaIic/edit).

## **Diagrama de bloques**

La energía baja de arriba abajo. A la izquierda, la rama que hace funcionar el CanSat; a la derecha, la del propulsor, que se puede cortar entera.

| Batería 18650 → placa de protección → fusible rearmable F1 (1,85 A) → interruptor general |  |
| :---- | :---- |
| **Rama de la electrónica** ↓ Elevador a 5 V ↓ Regulador de la placa ESP32: 3,3 V ↓ **ESP32** y módulos | **Rama del propulsor** ↓ **Tapón de armado** ↓ Fusible rearmable F2 (0,5 A) y elevador a 12 V ↓ **Transistor 1 y transistor 2**, en serie |
| Sensores: BME280 y GPS Datos: microSD Radio LoRa e interruptor de radio Avisos: zumbador y LED | **Ionizador: −6 a −8 kV** ↓ Tres resistencias de 330 kΩ (990 kΩ) ↓ Hilo emisor → aire → anillo a masa ↓ Medida: ADS1115 → ESP32 |
| **En tierra:** antena Yagi → radio LoRa → ESP32 → USB → portátil. Única orden que puede enviar: apagar el propulsor |  |

## **Cómo va colocado**

| De arriba abajo | Altura | Qué hay |
| :---- | :---- | :---- |
| Fuera del cuerpo | Hasta 45 mm | Paracaídas plegado, anclaje, mosquetón y antena de hilo. Nada sobresale por los lados |
| Tapa superior | 2 mm | Interruptor general, interruptor de radio y anclaje |
| Zona de electrónica | 68 mm | Batería de pie, dos PCB y módulos. El sensor BME280, en contacto con el aire exterior |
| Placa separadora | 3 mm, aparte de los 68 | Aísla la electrónica de la alta tensión. Es de PLA macizo, como pide el esquema. Ya está decidido |
| Zona del propulsor | 40 mm, con la tapa inferior | 20 mm libres como mínimo, hilo, 12 mm de separación, anillo y tapa con rejilla. Salidas laterales en laberinto |

Total: 115 mm. El reparto está dibujado en el diseño 3D (Onshape); falta comprobarlo con las piezas reales (P8).

## **Cerebro: ESP32**

**Qué hace.** Ejecuta el programa: lee sensores, guarda, transmite y decide si el propulsor puede encenderse.

**Cómo funciona.** Es un **microcontrolador**: procesador, memoria y conexiones en un solo chip. Trabaja a 3,3 V y tiene dos núcleos, así que uno puede medir mientras el otro espera a la tarjeta. Cada pin numerado se llama **GPIO** y puede leer o dar una señal.

**Por qué.** Tiene memoria y pines de sobra, el mismo voltaje que la radio y los sensores, y el equipo ya tiene uno. **Descartados:** Arduino Nano, con poca memoria y 5 V; y Pico, porque obligaría a mantener dos tipos de código.

**Errores típicos.** Meter 5 V en un pin. Usar como salida los GPIO 34, 35, 36 o 39, que solo sirven de entrada. Alimentarlo a la vez por USB y por batería sin haber comprobado el esquema.

| Conexión | Cómo funciona | Quién la usa |
| :---- | :---- | :---- |
| **I2C** | Dos cables compartidos. Cada pieza tiene una dirección, como el número de una casa | BME280 (0x76) y ADS1115 (0x48) |
| **SPI** | Más rápida. Reloj, ida y vuelta, más un cable para elegir con quién se habla | Radio y microSD, cada una con su propio grupo de pines |
| **UART** | Un cable para enviar y otro para recibir, entre dos aparatos | GPS |

### **Pines**

Coinciden firmware/libraries/CansatComun/src/config.h y docs/tabla-de-pines.md. Esa tabla dice también qué patilla física es cada GPIO y todas las conexiones del esquema. La tabla la genera un programa a partir del esquema. Antes de soldar, comprobad que los nombres impresos en vuestra placa coinciden.

| Función | GPIO | Notas |
| :---- | :---- | :---- |
| I2C | SDA 21, SCL 22 | BME280 y ADS1115 |
| Radio | SCK 18, MISO 19, MOSI 23, NSS 5, RST 4, DIO0 34 | Los mismos en la estación de tierra |
| microSD | SCK 14, MISO 35, MOSI 13, CS 15 | MISO necesita una resistencia externa a 3,3 V |
| GPS | RX 16, TX 17 | RX recibe del TX del GPS |
| Transistores del propulsor | 25 (armar) y 26 (disparo) | Órdenes separadas |
| Vigilancia | Batería 36, tapón 39, interruptor de radio 27 | Batería y tapón, divididos entre 2 |
| Avisos | Zumbador 32, LED 33 | El zumbador va a través de un transistor |
| No usar | 12 | Si recibe tensión al arrancar, la placa no arranca |

## **Sensores y datos**

### **BME280: presión, temperatura y humedad**

**Qué hace.** Da los datos de la misión primaria y los necesarios para la densidad.

**Cómo funciona.** La presión dobla una membrana diminuta y cambia su resistencia eléctrica. La humedad cambia la capacidad de un condensador. La temperatura cambia la tensión de un componente del chip. El propio sensor lo convierte en números y lo envía por I2C.

**Por qué.** Un solo módulo pequeño y barato mide las tres cosas. El BMP280 se parece mucho, pero no mide humedad y no nos sirve.

**Errores típicos.** Comprar un BMP280 por error. Ponerlo pegado al ESP32, que se calienta. Taparlo con barniz o dejarlo en un rincón sin aire: la temperatura llegará tarde. Dejarle sol directo.

### **GPS BN-220**

**Qué hace.** Da la posición para recuperarlo. **Cómo funciona.** Cada satélite envía su posición y la hora. El receptor calcula la distancia por el retraso de la señal. Necesita cuatro satélites: tres para situarse y otro para corregir su reloj.

**Por qué.** Pesa 5,3 g y mide 22 × 20 × 6 mm. **Descartado:** GY-NEO6MV2, de 16-22 g. El programa lee el formato estándar NMEA y admite los dos.

**Errores típicos.** Probarlo dentro de clase. Esperar posición al instante: la primera vez puede tardar minutos. Cruzar mal TX y RX. Taparlo con metal. Para la altitud usamos la presión, que nota cambios más pequeños.

### **Tarjeta microSD**

**Qué hace.** Guarda todo: 50 medidas por segundo de corriente y tensión y 25 de presión. Por radio solo va un resumen. **Por qué.** Si la radio falla, los datos siguen ahí.

**Errores típicos.** Tarjeta sin formato FAT32. Apagar mientras escribe. Que salte con el golpe: hay que sujetarla. Guardar solo al final: el programa vacía los datos a la tarjeta cada segundo, así que se pierde como mucho 1 s.

### **Zumbador y LED**

El zumbador ayuda a encontrar el CanSat por el sonido. El LED de estado lo controla el programa. El **LED rojo del tapón** va conectado directamente a la línea de armado: avisa aunque el programa falle.

## **Alimentación**

### **Batería 18650 de ion-litio**

**Qué hace.** Guarda la energía. Da 4,2 V llena y unos 3,6 V de media. La prevista es una Samsung INR18650-30Q de 3 Ah y 45,5-48 g.

**Cómo funciona.** Los iones de litio pasan de un electrodo a otro dentro de la celda mientras los electrones recorren el circuito. **Por qué.** Tiene cuerpo metálico y energía de sobra. **Descartados:** LiPo, prohibida por las bases; dos baterías, 46 g más para nada; y celda con protección incorporada, demasiado larga para ir de pie.

**Errores típicos.** Ponerla al revés. Soldar sobre ella. Llevarla suelta en un bolsillo con llaves. Comprar una que promete 9.900 mAh: esa capacidad no existe en este tamaño.

### **Protección, fusibles e interruptor general**

La **placa de protección** corta si la celda se descarga demasiado, se sobrecarga o hay un cortocircuito. Los **fusibles rearmables** son la última defensa: cortan si pasa demasiada corriente y vuelven a conducir al enfriarse. F1, de 1,85 A, protege todo; F2, de 0,5 A, la rama del propulsor. F2 deja al generador unos 0,13 A a 12 V como mucho (est., apartado 4): si en P2 gasta más de 0,1 A, hay que revisar F2 y el elevador. El **interruptor general** apaga todo y está en la tapa superior (R5).

### **Elevadores y regulador**

**Cómo funciona un elevador.** Un interruptor electrónico carga y descarga una bobina miles de veces por segundo. La bobina devuelve esa energía con más tensión y menos corriente.

> * **Elevador a 5 V** (Pololu U3V16F5): alimenta la placa ESP32, aunque la batería baje.  
> * **Regulador de 3,3 V:** está en la propia placa. Baja de 5 a 3,3 V y pierde el resto como calor.  
> * **Elevador a 12 V** (Pololu U3V16F12, fijo): alimenta el ionizador. Si este colgase de la batería, su tensión bajaría con la carga y taparía el efecto del aire.

**Errores típicos.** Confundir los dos Pololu: por fuera son iguales. Se marcan «5 V» y «12 V». Olvidar los condensadores junto a la radio.

## **Propulsor iónico**

### **Tapón de armado**

Conector que cierra el circuito de la rama de 12 V. **Sin él, el generador no recibe corriente aunque el programa falle.** Es el seguro principal y también el plan B: si no autorizan la alta tensión, se vuela sin tapón y no hay que rediseñar nada. **Descartados:** un sensor en el paracaídas y un interruptor deslizante, menos visibles o más fáciles de accionar sin querer.

### **Dos transistores IRFU9024N**

**Cómo funcionan.** Un **MOSFET** es un interruptor sin piezas móviles: la tensión en una patilla, la puerta, deja pasar la corriente o la corta. Van en serie, así que los dos deben conducir. Cada uno recibe su propia orden.

**Por qué cortan el positivo.** Si cortasen la masa, un contacto accidental entre el retorno y masa se saltaría los dos seguros. Cortando el positivo, ese contacto no enciende nada y un cortocircuito a masa hace saltar el fusible rearmable F2. Una resistencia en cada puerta los mantiene apagados mientras el ESP32 arranca.

**Errores típicos.** Conectar la puerta directamente al ESP32: son transistores de canal P a 12 V y necesitan un circuito que adapte los niveles (en el esquema, un transistor pequeño para cada uno). Confundir patillas. Tocar la puerta sin descargar la electricidad estática.

### **Ionizador de 12 V**

**Qué hace.** Convierte 12 V en unos −6 a −8 kV (dato de vendedor, P2). Es un **módulo comercial cerrado** de muy baja corriente: se compra, se prueba y no se abre ni se modifica. Compramos dos unidades.

**Por qué.** Da tensión continua y cuesta unos 10 € (est.). **Descartados:** un módulo de 3,7 V, que da pulsos; y uno de laboratorio, de unos 420 dólares y sin existencias.

**Qué puede salir mal.** Que no llegue a 6 kV con carga, que varíe más del 2 % o que su cable negativo no sea el retorno de alta tensión (P4). Por eso es lo primero que se prueba.

### **Hilo, anillo y separación**

| Pieza | Cómo es | Por qué |
| :---- | :---- | :---- |
| Hilo emisor | Nicrom de 0,05 mm, en hexágono de unos 126 mm de perímetro | Cuanto más fino, más campo. Con 0,1 mm quizá no arrancase |
| Anillo colector | 45 mm de diámetro, tubo de aluminio de 4 mm, sin aristas | Una arista concentra el campo y atrae chispas |
| Separación | 12 mm, regulable de 8 a 12 mm con varillas de nailon | Se fija en P3 con un 25 % de margen. Con más de 12 mm no quedarían 20 mm libres sobre el hilo dentro de los 40 mm del conducto |
| Espacio sobre el hilo | 20 mm como mínimo hasta la placa separadora | La corriente debe ir al anillo y no a la electrónica |
| Posición | Hilo dentro y anillo, a masa, junto a la tapa inferior | Lo más cercano a los dedos no tiene alta tensión |

**Errores típicos.** Hilo flojo o con un pico. Huellas de grasa. Rebabas en el anillo. Un cable de alta tensión pegado a la placa.

### **Conducto, resistencias de alta tensión y apantallado**

El **conducto** son los 40 mm inferiores del propio cuerpo, con rejilla y salidas en laberinto. Frena el viento de la caída. Un tubo abierto por los dos lados no lo frenaría. Se descartó dejar el propulsor al aire o ponerlo arriba. Tres **resistencias de 330 kΩ** en serie (R33-R35, 990 kΩ en total) limitan la corriente si salta una chispa. Son de un tipo especial que aguanta 3,5 kV cada una. El generador va de pie en una caja de PLA con paredes de 3 mm, y el **apantallado** de cinta de cobre, unido a masa en un solo punto, recoge buena parte del ruido eléctrico.

## **Cómo se mide el propulsor**

| Pieza | Qué hace y por qué |
| :---- | :---- |
| Resistencia de 1 kΩ | Está entre el anillo y la referencia de 1,65 V. 50 µA producen 50 mV. Por eso el anillo queda a menos de 2 V de masa: a efectos de alta tensión, es masa |
| Dos de 1 GΩ y una de 100 kΩ | Divisor: 8 kV se convierten en 0,4 V. Al apagar, descarga el ionizador. Sin sonda de alta tensión para calibrarlo, la tensión se conoce con unos ±1,5 % |
| Referencia de 1,65 V | El ionizador es negativo y el conversor no admite entradas por debajo de 0 V. Se mide la diferencia con 1,65 V |
| Diodos, supresor y resistencias en serie | Desvían un pico y limitan la corriente que llega al conversor |
| ADS1115 | Conversor analógico-digital de 16 bits: convierte tensiones en números. Cada paso equivale a 0,008 µA o a 1,25 V de alta tensión (calc.). El ruido real será mayor |

**Por qué un ADS1115.** El conversor del ESP32 es menos preciso y tiene más ruido. **Error típico:** creer que 16 bits dan 16 bits de exactitud. La exactitud depende de las resistencias, así que se calibra. **Otro:** medir solo la corriente.

## **Comunicación**

### **Radio LoRa Ra-02**

**Cómo funciona.** Cada símbolo es un barrido de frecuencia, parecido a un silbido que sube. El receptor conoce ese dibujo y lo distingue aunque haya mucho ruido. A cambio, es lenta.

| Ajuste | Valor | Qué significa |
| :---- | :---- | :---- |
| Frecuencia | 433,5 MHz por defecto | La definitiva la asigna la organización (P10) |
| Potencia | 8 dBm \= 6,3 mW en el CanSat; 2 dBm en tierra | dBm es una escala de potencia: 10 más es 10 veces más. Queda por debajo de 10 mW p.r.a. aunque la antena gane algo |
| SF7 y 125 kHz | Rápido y ancho normal | Subir SF da alcance, pero alarga cada trama |
| Trama | 40 bytes | 82 ms en el aire (calc.) |
| Ocupación | 8,2 % | 82 ms de cada 1.000. El límite habitual de la banda es el 10 %, por confirmar en P11 |

**Por qué LoRa.** Mucho alcance con poca potencia. **Errores típicos.** Encender la radio sin antena: puede dañarse. Distinta frecuencia o ajustes en las dos radios. Soldar la antena cerca del propulsor.

### **Antenas**

**CanSat.** Un hilo flexible de 165 mm sujeto a una cuerda del paracaídas. Sale de un cuarto de la longitud de onda: 300 / 433,5 \= 0,692 m, y entre 4 son 173 mm. Se corta algo más corto y se ajusta probando. Debe colgar recto, sin nudos ni metal al lado.

**Tierra.** Yagi de 3 elementos: reflector detrás, elemento activo en el centro y director delante. Concentra la señal en una dirección, como un foco, y alguien tiene que apuntarla. Su ganancia es de unos 5 dB sobre un dipolo (est.). Se descartó una vertical: más cómoda, con menos señal.

Medidas de partida para construirla (est.; hay que ajustarla con pruebas): reflector de 333 mm, activo de 327 mm, director de 293 mm y unos 138 mm entre elementos. Todos paralelos y en la misma orientación que la antena del CanSat.

**Legal.** Una Yagi concentra también lo que se transmite. Para no pasar de 10 mW radiados, la estación emite a 2 dBm: con los 5-6 dB de la Yagi (est.) quedan unos 7-8 dBm. El límite exacto está pendiente de leer la nota UN-30 vigente (P11).

## **Recuperación y estructura**

### **Paracaídas**

Nailon ripstop: una tela con hilos de refuerzo que evitan que un roto crezca. Forma circular, color vivo y **abertura central**, que deja salir aire y reduce el balanceo. Un **mosquetón giratorio** evita que las cuerdas se retuerzan. Debe abrirse a la primera, ser reutilizable y caber plegado en 45 mm de alto.

**Errores típicos.** Cuerdas de distinta longitud. Nudos sin comprobar. Plegarlo con la antena enrollada dentro. Costuras solo en el borde de la tela.

### **Cuerpo**

PLA impreso con pared de 1,2 mm. Dos varillas de acero M3 llevan la carga entre las tapas. El PLA es más débil entre capas, así que se imprime pensando en la dirección del tirón. El anclaje del paracaídas debe tirar de las varillas, no solo de una tapa de plástico. **Montaje:** dos PCB a medida de 1,0 mm. Las placas perforadas no caben con las medidas reales: el ESP32 y la radio necesitan 48,6 mm de ancho y solo hay 46,8.

**Error típico.** Dejar el PLA en un coche al sol: se ablanda hacia los 55-60 °C (est.).

## **Masa**

Suma del archivo hardware/masa.csv con tools/masa.py. Ninguna cifra es una medida: son cálculos, datos de vendedores o estimaciones. Incluye las dos PCB (14,9 g) y la caja del generador. Cambiará al pesar las piezas reales.

| Parte | Masa nominal (est.) |
| :---- | :---- |
| Batería, protección, contactos y fusible | 48,8 g |
| Electrónica, PCB, soldaduras, cables y el conector J2 | 61,0 g |
| Alta tensión, sin la caja | 47,4 g |
| Propulsor | 5,0 g |
| Las 8 piezas de PLA, con la caja del generador | 121,5 g |
| Varillas, tuercas, silicona, barniz y pegamento | 23,3 g |
| Paracaídas y enganche | 15,0 g |
| **Total** | **322,0 g** |

Todas las piezas en su mínimo: 288,0 g. Intervalo probable: 314-333 g. Todas en su máximo: **369,4 g**. **Conclusión:** lo más probable es que pese entre 314 y 333 g, dentro de los 300-350 g y sin lastre. Pero si todo saliese en su máximo a la vez, se pasaría de 350 g. Por eso:

1. Pesad cada pieza al recibirla (P9) y anotadla en masa.csv, con el mismo número en mínimo, nominal y máximo.  
2. Si el conjunto pasa de 340 g, recortad antes de seguir: usar una celda 18500 (unos 13 g menos) y hacer más finas las paredes altas de la caja del generador (unos 2 g; hay que repetir la comprobación de alta tensión). Con los dos, el peor caso baja a unos 354 g (est.): todavía por encima. Las varillas de acero ya no se pueden quitar: sujetan el paracaídas.  
3. Si no llega a 300 g, lastre fijo hasta unos 310 g, cerca del eje y lejos de la alta tensión.

## **Presupuesto de lo que vuela**

Datos de hardware/lista-de-materiales.md, con precios consultados entre el 17 y el 24 de diciembre de 2026\. El límite es 500 € (R14). La versión 2 de la especificación estimaba 110-130 €; ahora se usa la cifra de la lista, que incluye todas las piezas del esquema y lo que pide la guía de montaje.

| Grupo (solo lo que vuela) | Subtotal |
| :---- | :---- |
| Energía | 18,80 € |
| Módulos de vuelo | 107,60 € |
| Alta tensión y propulsor | 88,79 € |
| Semiconductores y protección | 8,77 € |
| Resistencias y condensadores | 6,59 € |
| Montaje y cables | 73,92 € |
| Estructura | 45,46 € |
| Paracaídas | 45,91 € |
| **Total** | **395,84 €** |

**Cuidado con esta cifra.** 16,00 € (el 4 %) son precios **estimados**, no ofertas de una tienda. Los envíos no están incluidos. Algunos precios venían en libras o en dólares y se pasaron a euros. El precio real se sabrá al comprar. Quedan 104,16 € hasta los 500 €.

No cuentan en los 500 € porque no vuelan: la estación de tierra (48,49 €) y el taller y los repuestos (501,35 €): generador de repuesto, balanzas, cargador y herramientas. Todo el proyecto suma 945,68 €. Lo regalado o prestado que vuela sí cuenta, a precio de mercado. Por ejemplo, el ESP32 que ya tenéis está contado a 7,42 €.

Antes de comprar, leed el apartado «Qué mirar antes de comprar» de la lista de materiales. Allí se explican los errores típicos, como comprar un BMP280 en vez de un BME280 o un generador de 3,7 V que da pulsos.

# **6\. El programa**

**Estado a 18 de diciembre.** Ya están escritos el programa de vuelo, el del receptor de tierra, los nueve programas de prueba, la lógica común con sus pruebas en el ordenador y los programas del portátil. Según el registro de comprobación del proyecto (tools/comprobar.py, 18 de diciembre), todos compilan para el ESP32, pasan las 92 comprobaciones de la lógica en C++ y los 24 tests de Python. **Eso no significa que funcionen en la placa:** nada se ha probado aún con piezas reales. Cada módulo se da por bueno solo cuando pasa su prueba del apartado 7\.

## **Qué es cada parte**

| Archivo o carpeta | Qué hace |
| :---- | :---- |
| config.h | Todos los pines y constantes. Es el único sitio donde se cambian |
| atmosfera.h | Altitud, densidad, velocidad filtrada y presión del suelo |
| medida.h | Convierte las lecturas del ADS1115 en microamperios y voltios |
| vuelo.h | Los cuatro estados del vuelo |
| propulsor.h | Los seguros: cuándo se puede encender |
| protocolo.h | La trama de radio y la orden de apagado |
| registro.h | La fila de la microSD |
| firmware/cansat | **Programa de vuelo.** Nunca enciende el propulsor en el suelo |
| firmware/ground | Receptor de tierra: pasa las tramas al portátil y emite la orden de apagado |
| firmware/tests | Nueve programas de prueba, del 01 al 09\. Solo el 09 enciende la alta tensión |
| firmware/tests\_pc | Vuelos simulados y averías, sin ninguna placa |
| ground-station/recepcion.py | Estación de tierra: guarda las tramas en CSV, dibuja en directo y tiene el botón de apagado |
| ground-station/simulador.py | Inventa un vuelo para probar los programas. **Sus números son simulados**, nunca medidas |
| ground-station/analisis.py | Analiza el archivo de la microSD después del vuelo y las líneas de calibración del programa 09 |
| ground-station/ensayo\_vacio.py | Analiza el ensayo de la campana de vacío |

Los archivos terminados en .h están en firmware/libraries/CansatComun/src.

## **Cómo está organizado el programa de vuelo**

El ESP32 tiene dos núcleos y el programa reparte el trabajo en tres **tareas**, que funcionan a la vez:

| Tarea | Qué hace |
| :---- | :---- |
| **Control** | Núcleo 1, prioridad alta, cada 20 ms. Mide corriente y tensión, lee la presión cada 40 ms, calcula altura y velocidad, decide el estado del vuelo y aplica los seguros del propulsor |
| **Radio y GPS** | Núcleo 0\. Envía una trama por segundo, escucha la orden de apagado y lee el GPS |
| **microSD** | Núcleo 0, prioridad baja. Escribe los datos y los asegura en la tarjeta cada segundo. Si la tarjeta falla, el vuelo sigue igual |
| Bucle principal | Zumbador, LED y órdenes por USB |

## **Qué hace el programa sin parar**

> 1. 50 veces por segundo mide corriente, tensión y entrada del generador.  
> 2. 25 veces por segundo mide la presión y calcula altura y velocidad.  
> 3. Decide en qué estado está el vuelo.  
> 4. Comprueba todos los seguros y enciende o apaga el propulsor.  
> 5. Guarda los datos en la microSD y los asegura cada segundo.  
> 6. Una vez por segundo envía un resumen por radio y escucha si llega la orden de apagado.

## **Estados del vuelo**

| Estado | Se entra cuando (perfil normal) | Perfil bajo | Propulsor |
| :---- | :---- | :---- | :---- |
| **ESPERA** | Al encender | Igual | Apagado |
| **ASCENSO** | Más de 50 m durante 1 s | Más de 25 m durante 1 s | Apagado |
| **DESCENSO** | Ha bajado 10 m desde el máximo y cae a más de 5 m/s durante 1 s | 5 m y 5 m/s durante 0,5 s | En ciclos, si se cumplen los seguros |
| **ATERRIZADO** | Casi quieto (menos de 0,7 m/s) durante 10 s, o 300 s de descenso | Igual | Apagado para siempre |

**Por qué 5 m/s.** Un dron que baja despacio con el CanSat puesto no debe parecer una suelta. Hay que confirmar a qué velocidad baja (P12). Si vuelve al suelo sin soltarse, el programa regresa a ESPERA a los 30 s.

**Por qué «durante 1 s».** Una racha o una lectura mala dura menos. Exigir que la condición se mantenga evita falsas alarmas.

## **Los seguros del propulsor**

Por defecto está apagado. Se enciende solo si se cumple **todo** a la vez:

| Condición | Límite | Si deja de cumplirse |
| :---- | :---- | :---- |
| Tapón de armado | Puesto | Sin corriente, aunque el programa falle |
| Estado | DESCENSO | Se apaga |
| Velocidad de caída | Más de 3 m/s | Se apaga |
| Altura | Más de 30 m (15 m en perfil bajo) | Se apaga y ya no vuelve |
| Tiempo total | 180 s desde el primer encendido | Se apaga y ya no vuelve |
| Sensor de presión | Dato de hace menos de 0,5 s | Se apaga |
| ADS1115 | Responde | Se apaga, porque no se podría vigilar |
| Batería | 3,3 V o más | Se apaga |
| Corriente | 200 µA como máximo | Pausa de 2 s. Al quinto fallo, ya no vuelve |
| Alta tensión | Entre 3 y 12 kV, pasados 0,3 s | Igual que la corriente |
| Entrada del generador | 9 V o más encendido; 2 V o menos apagado | Si hay tensión con todo apagado, hay un transistor averiado: ya no vuelve y el zumbador suena sin parar |
| Orden de tierra | No recibida | Se apaga y ya no vuelve |
| Tarea de control | Da señales cada 200 ms como mucho | El temporizador de hombre muerto apaga los transistores. Si estaban encendidos, ya no vuelve |

**Dos vigilantes distintos.** El **hombre muerto** es un temporizador aparte que se ejecuta cada 50 ms: si la tarea de control lleva más de 200 ms sin dar señales, apaga los dos transistores. Se añadió en la versión 3 de la especificación porque el otro vigilante, el **watchdog** de tareas, tarda 1,5 s en reaccionar, y con el propulsor encendido es demasiado. El watchdog reinicia la placa si se bloquea la tarea de control o la de radio. Tras un reinicio en vuelo, el propulsor queda apagado para el resto del vuelo.

No existe ninguna orden de radio para encender el propulsor. El programa de vuelo no tiene modo de banco: para el taller está el programa 09, aparte.

## **Avisos de sonido y luz**

| Qué se oye o se ve | Qué significa |
| :---- | :---- |
| Un pitido largo a los 3 s de encender | Responden el BME280, el ADS1115, la microSD y la radio |
| Tres pitidos cortos a los 3 s | Falta algún módulo. Escribid estado por USB para saber cuál |
| LED verde lento (una vez por segundo) | Todo va bien. Si parpadea deprisa, falla algún módulo |
| Un pitido corto cada 5 s, en ESPERA | El tapón de armado está puesto |
| Pitidos sin parar | Fallo de transistor: hay tensión en el generador con todo apagado. Quitad el tapón |
| Un pitido cada 2 s | Ha aterrizado. Es la baliza para encontrarlo |
| LED rojo | Tapón puesto. No depende del programa |

## **La trama de radio**

Una **trama** es un paquete de datos. Ocupa 40 bytes y lleva:

| Contenido | Para qué |
| :---- | :---- |
| Identificador del equipo: 0x4E43 | Saber que es nuestra (R12) |
| Tipo, estado y número de orden | Saber en qué fase está y cuántas se han perdido |
| Tiempo en milisegundos | Colocar cada dato en las gráficas |
| Presión, temperatura, humedad | Misión primaria y densidad. La presión va en pasos de 2 Pa |
| Altura y velocidad | Calculadas a bordo |
| Corriente encendido, corriente apagado y tensión | Medias de cada fase del ciclo |
| Batería, posición y satélites | Vigilancia y búsqueda |
| Banderas | Once avisos de sí o no: tapón, propulsor encendido, apagado definitivo, orden de apagado recibida, fallo de transistor, sensores, GPS, reinicio, perfil bajo… |
| Código de control (CRC) | Número calculado a partir de los demás. Si un bit cambia por el camino, no coincide y la trama se descarta |

Los datos que faltan viajan con un valor especial de «sin dato». **Nunca se envía un cero inventado.** En el CSV, el hueco se lee como NaN, que significa «no es un número».

## **La orden de apagado**

En el portátil, el botón rojo (o escribir KILL) manda la orden al receptor de tierra. El receptor la emite justo después de cada trama que recibe y, si no llegan tramas, cada 1,5 s, hasta que el CanSat confirma en su trama que la ha recibido. Así no se pisa con las tramas del CanSat. Una vez recibida, el propulsor se apaga para el resto del vuelo.

## **Formato de los datos**

**CSV** es un archivo de texto con una fila por medida y columnas separadas. Para cada trama recibida se guardan estos 16 campos, en unidades escritas en el propio nombre:

secuencia, estado, banderas, tiempo\_ms, presion\_pa, temperatura\_c, humedad\_pct, altura\_m, velocidad\_ms, corriente\_on\_ua, corriente\_off\_ua, tension\_v, bateria\_v, lat\_e7, lon\_e7, satelites

lat\_e7 y lon\_e7 son grados multiplicados por diez millones: 404168000 son 40,4168°. Un 0 en las dos significa sin posición. En la microSD, el programa crea un archivo nuevo en cada arranque, VUELO\_000.CSV, VUELO\_001.CSV…, sin borrar nunca los anteriores. Tiene 50 filas por segundo (5 por segundo mientras espera en la rampa). Empieza con unas líneas de información que comienzan por \#, como la versión del programa, y después viene la cabecera, definida en registro.h:

t\_ms, estado, presion\_pa, temperatura\_c, humedad\_pct, altura\_m, velocidad\_ms, corriente\_ua, tension\_v, hv\_in\_v, bateria\_v, tapon, hv\_on, hv\_estable, motivos, fallos, lat\_e7, lon\_e7, satelites, radio\_on

Un hueco vacío significa «sin dato». hv\_on dice si el propulsor estaba encendido en esa fila, y motivos guarda qué condiciones de seguridad faltaban, como un número en el que cada bit es un motivo. Por ejemplo, 0x10000 significa «orden de apagado recibida».

## **Estación de tierra**

La antena recibe, el ESP32 de tierra comprueba y pasa la trama por USB, y el portátil la guarda en la carpeta ground-station/datos, dibuja las gráficas en directo y cuenta las perdidas. Junto a cada trama se guarda el **RSSI**, que es la potencia recibida en dBm, y el **SNR**, cuánto destaca la señal sobre el ruido. −60 dBm es más fuerte que −100 dBm.

Se puede practicar sin placa: recepcion.py \--simular muestra un vuelo inventado. **Esos datos son simulados** y nunca se presentan como medidas.

**Antes del vuelo,** comprobad tres cosas: que el archivo crece, que el reloj del portátil está en hora y que la pantalla no se apaga sola.

## **Preparar el ordenador, compilar y cargar**

**Compilar** es traducir el código a instrucciones de la placa. **Cargar** es copiarlas por USB. Todo se hace desde la carpeta del proyecto, con las herramientas instaladas dentro de ella. La guía paso a paso, con Windows, macOS y Linux, está en docs/instalacion.md. Resumen:

> 1. Instalad Git y Python 3.10 o más nuevo.  
> 2. En Windows, guardad el proyecto en una carpeta de ruta corta, de 50 caracteres como mucho, por ejemplo C:\\CanSat. Con una ruta más larga, el compilador del ESP32 falla con bits/c++config.h: No such file or directory. Activar las rutas largas de Windows no lo arregla.  
> 3. python tools/preparar.py instala arduino-cli, la plataforma ESP32 y las librerías **con las versiones fijadas**. Ocupa unos 10 GB y tarda.  
> 4. .venv\\Scripts\\python.exe tools/comprobar.py (en Windows) comprueba versiones, tests, pines, enlaces y que todo compile. Debe terminar con 0 FALLO.  
> 5. Conectad la placa con un cable USB **de datos** y buscad su puerto, por ejemplo COM5. Si no aparece, falta el controlador CP210x o CH340.

**Versiones fijadas.** Plataforma ESP32 4.0.0 y RadioLib 8.0.0, entre otras; la lista está en tools/versiones.json. No actualicéis nada por vuestra cuenta: RadioLib 8 cambió la forma de iniciar la radio, y con otra versión el programa puede no compilar o funcionar distinto.

| Antes de cargar cualquier programa: tapón de armado quitado y generador desenchufado (J2). Al cargar, la placa se reinicia y sus pines pasan por estados raros. El programa 09 enciende la alta tensión: solo se carga con el mentor delante. |
| :---- |

**El conector del generador (J2).** El cable de 12 V y su masa llevan en medio un conector de dos polos. Así se puede cargar un programa sin desoldar nada. J2 está desenchufado durante el montaje y cada vez que se carga un programa. Se enchufa lo último: con el mentor, sin batería, sin USB, con el tapón quitado y con dos personas mirando. No tiene pestillo: se sujeta por fricción y con una vuelta de cinta Kapton. Está explicado en los pasos 4.13 y 4.14 de la guía de montaje.

Órdenes en Windows (en macOS y Linux, el programa es tools/descargas/arduino-cli/arduino-cli). Cambiad COM5 por vuestro puerto y firmware/cansat por la carpeta del programa que queráis:

tools\\descargas\\arduino-cli\\arduino-cli.exe \--config-file tools/arduino-cli.yaml compile \--fqbn esp32:esp32:esp32doit-devkit-v1 firmware/cansat  
tools\\descargas\\arduino-cli\\arduino-cli.exe \--config-file tools/arduino-cli.yaml upload \-p COM5 \--fqbn esp32:esp32:esp32doit-devkit-v1 firmware/cansat  
tools\\descargas\\arduino-cli\\arduino-cli.exe \--config-file tools/arduino-cli.yaml monitor \-p COM5 \-c baudrate=115200

La primera compilación tarda varios minutos. Si la carga se queda en Connecting..., mantened pulsado el botón BOOT mientras empieza. Solo un programa puede usar el puerto a la vez: cerrad el monitor antes de abrir la estación de tierra.

### **Órdenes por USB del programa de vuelo**

Se escriben en el monitor serie a 115200 baudios. Las que cambian algo **solo se aceptan en ESPERA** y con el propulsor apagado: en vuelo, el programa contesta «NO».

| Orden | Qué hace |
| :---- | :---- |
| estado | Muestra todos los datos: sensores, batería, tapón, tarjeta, radio, GPS y motivos |
| freq 433.900 | Cambia la frecuencia, sin recompilar. Solo admite de 433,175 a 434,665 MHz. La guarda y **reinicia la placa**. Hay que cambiarla también en el receptor de tierra, que tiene la misma orden |
| perfil normal | Umbrales para lanzamientos de 500 m o más y ciclos de 2 s encendido y 2 s apagado. Lo guarda y reinicia |
| perfil bajo | Umbrales para 100-150 m y ciclos de 0,5 s. Lo guarda y reinicia |
| ayuda | La lista de órdenes |

Después de cada cambio, escribid estado y comprobad perfil y frecuencia. Anotadlo en la lista de vuelo.

## **Cómo defender un programa hecho con ayuda**

El jurado valora que el alumnado haya programado y entienda el código. Si habéis usado ayuda, decidlo. Mikel y su suplente deben poder abrir vuelo.h y propulsor.h, explicar cada condición y cambiar un límite delante del jurado. Ejercicio: cambiad en una copia la altura mínima de 30 m, predecid qué prueba del ordenador fallará (firmware/tests\_pc) y comprobadlo.

# **7\. Montaje y pruebas por módulos**

| Cómo se monta, paso a paso, está en la [guía de montaje](https://docs.google.com/document/d/12dXXRpoJmgWVBdLTncR_B8_fUwuxU8_hQXnVXbVaIic/edit): herramientas, identificación de piezas, distribución de las placas, orden de soldadura, tabla de cables, comprobaciones con el polímetro, antenas, propulsor, aislamiento de la alta tensión, paracaídas, estación de tierra y pesado. Este apartado no la copia: resume el orden de trabajo y las pruebas. El original es docs/guia-de-montaje.md, con los dibujos en docs/img; el documento de Google es una copia sin los dibujos. Las pruebas detalladas y la calibración están en docs/montaje-y-pruebas.md. |
| :---- |

## **Reglas del taller**

> * **Un cambio cada vez.** Si cambiáis tres cosas y funciona, no sabréis por qué.  
> * **Cada módulo, solo**, antes de unirlo a los demás.  
> * Para soldar o mover un cable, batería fuera y USB desconectado.  
> * Antes de dar corriente: revisad polaridad y que no haya continuidad entre positivo y masa.  
> * Cada prueba se anota el mismo día: fecha, quién, qué se hizo, resultado, foto y qué cambia.

## **Orden de trabajo**

Primero se prueba lo que puede obligar a cambiar el diseño.

| Paso | Qué se hace | No se sigue hasta que |
| :---- | :---- | :---- |
| 1 | Comprobar, identificar y **pesar** cada pieza | Cada masa está en masa.csv |
| 2 | Ionizador: tensión, estabilidad y polaridad (P2 y P4), con el mentor | Llega a 6 kV y varía menos del 2 % |
| 3 | Módulos uno a uno, con los programas de prueba | Cada uno da su línea OK |
| 4 | Separación hilo-anillo (P3), viento y empuje (P5 y P6), con el mentor | Separación fijada, sin chispas |
| 5 | Montaje virtual en Onshape con medidas reales (P8) | Todo cabe en 115 × 66 mm |
| 6 | Soldar por etapas, en el orden de la guía de montaje, con sus comprobaciones con el polímetro | Cada etapa pasa su comprobación: 5,0 V, 3,3 V y 12,0 V correctos |
| 7 | Soldar el control, los sensores y la radio | Los programas de prueba vuelven a dar OK |
| 8 | Prueba del programa de vuelo en el suelo, con el generador desconectado (ver abajo) | Pitido de arranque, tramas en tierra, tapón detectado y orden de apagado confirmada |
| 9 | Imprimir, montar y añadir el propulsor | Pesa 300-350 g y pasa la plantilla |
| 10 | Interferencias, autonomía y demás ensayos (P7 y P9) | Evidencias guardadas |

## **Soldar las dos PCB**

> 1. Antes de pedirlas, haced la prueba de papel a escala 1:1. Al recibirlas, comprobad que ponen «v1.2 1.0 mm».  
> 2. Soldad por etapas, en el orden de la guía de montaje. Sin zócalos: no caben.  
> 3. Soldador a unos 330-350 °C con estaño sin plomo (orientativo; mirad el envase). Calentad pata y cobre a la vez unos 2 s y acercad el estaño a la unión, no a la punta.  
> 4. Una buena soldadura es lisa y con forma de volcán. Una bola suelta o mate suele ser mala.  
> 5. Marcad cada pieza soldada en la hoja de montaje.  
> 6. Con el polímetro en continuidad, comprobad cada cable y que no haya puentes entre patas vecinas.

## **Pruebas de cada módulo**

Los programas 01 a 09 están escritos y compilan, pero nadie los ha probado aún con piezas reales. Todos apagan los transistores del propulsor nada más arrancar. Cada uno explica al principio de su archivo qué conectar, qué se debe ver y qué mirar si falla. Se leen en el monitor serie a 115200, con fin de línea «Nueva línea». **Del 01 al 08, el generador va desenchufado**: las dos mitades de su conector, J2, separadas. Antes de alimentar nada nuevo, pasad las comprobaciones con el polímetro de la guía de montaje.

### **Alimentación**

| Material | Celda cargada, protección, fusibles, interruptor, elevadores y polímetro. Sin ESP32 y sin ionizador |
| :---- | :---- |
| Pasos | 1\. Medir la celda. 2\. Conectar hasta el interruptor y medir. 3\. Medir la salida de 5 V. 4\. Con el tapón puesto, medir los 12 V (de 11,5 a 12,5). No se ajusta nada. 5\. Quitar el tapón y comprobar que los 12 V desaparecen |
| Esperado | Celda: 3,6-4,2 V. Elevadores: 5,0 V y 12,0 V. El LED rojo luce solo con el tapón |
| Si falla | 0 V: protección bloqueada (se suele recuperar al conectar el cargador), fusible rearmable o interruptor. Algo se calienta: desconectar y buscar un cortocircuito |

### **01, bus I2C**

| Material | ESP32, BME280, ADS1115 y cables a 3,3 V |
| :---- | :---- |
| Pasos | Cargar 01\_i2c y abrir el monitor |
| Esperado | Dos direcciones, 0x76 y 0x48, y una línea OK cada 3 s |
| Si falla | Ninguna: SDA y SCL cruzados, o falta alimentación. Aparece 0x77: unir SDO a masa. Falta 0x48: unir ADDR a masa |

### **02, BME280**

| Material | Lo anterior, un termómetro y los datos de una estación meteorológica cercana |
| :---- | :---- |
| Pasos | 1\. Cargar 02\_bme280 y no moverlo 5 s. 2\. Subirlo 2 m. 3\. Respirar cerca. 4\. Anotar 10 lecturas y compararlas con la referencia |
| Esperado | Temperatura de la sala. Presión real del lugar: a 650 m, unos 940 hPa. Altura: unos 2 m más, con ruido de ±1 m. La humedad sube al respirar |
| Si falla | Avisa de BMP280: pieza equivocada. 1 o 2 °C de más: está cerca del ESP32. La presión no coincide con la web: suelen publicarla **reducida al nivel del mar**; buscad la presión de la estación |

### **03, ADS1115 en reposo**

| Material | Circuito de medida montado. Tapón quitado y generador sin conectar |
| :---- | :---- |
| Pasos | Cargar 03\_ads1115 y anotar media y desviación. La desviación es vuestro ruido de base |
| Esperado | Corriente menor de 1 µA, tensión del hilo menor de 50 V y entrada del generador casi 0 V. **Apuntad las medias: son el «cero»** |
| Si falla | Valores que bailan: una entrada suelta. Corriente lejos de cero: referencia de 1,65 V mal. Entrada con tensión: tapón puesto o transistor averiado. Parad y avisad al mentor |

### **04, microSD**

| Material | Lector de 3,3 V y tarjeta FAT32 de 32 GB o menos, sin nada importante dentro |
| :---- | :---- |
| Pasos | Cargar 04\_microsd. Repetir cinco veces. Después, grabar 10 minutos seguidos |
| Esperado | Lo escrito se lee igual y la escritura más lenta dura menos de 20 ms |
| Si falla | No monta: cables, formato o resistencia de MISO. Más de 20 ms: otra tarjeta, y anotar la marca |

### **05, GPS**

| Material | BN-220 y portátil, al aire libre |
| :---- | :---- |
| Pasos | Cargar 05\_gps, antena cerámica hacia el cielo y cronómetro en marcha |
| Esperado | Primero llegan datos sin posición. En unos minutos, posición y satélites. Anotad el tiempo |
| Si falla | Nada: TX y RX sin cruzar. Caracteres sin sentido: otra velocidad. 0 satélites: estáis bajo techo |

### **06, radio**

| Material | Dos ESP32, dos Ra-02 y dos antenas puestas antes de dar corriente. Para esta prueba basta un hilo de 165 mm en cada placa |
| :---- | :---- |
| Pasos | Cargar 06\_radio\_cansat en una placa y 06\_radio\_tierra en la otra, a más de 1 m. Mover el interruptor de radio. Escribir a en tierra para enviar la orden de apagado |
| Esperado | Una trama por segundo con menos del 20 % de pérdidas (a pocos metros, casi 0 %), RSSI de −30 a −70 dBm. Al abrir el interruptor, deja de emitir. Al escribir a, el CanSat dice «orden de apagar recibida» |
| Si falla | Error −2: cables SPI o alimentación. Error −5: cable DIO0. Todo bien pero no llega nada: frecuencia distinta. Muchas pérdidas a menos de 30 cm: demasiado cerca |

### **07, batería, tapón, interruptor y avisos**

| Material | Placa con batería. Sin el generador de alta tensión |
| :---- | :---- |
| Pasos | Cargar 07\_entradas. Poner y quitar el tapón y mover el interruptor |
| Esperado | La batería coincide con el polímetro (±0,05 V). El programa dice lo que hacéis. LED y zumbador funcionan |
| Si falla | El doble o la mitad: resistencias del divisor. Siempre «quitado»: conector o divisor |

### **08, transistores, sin alta tensión**

| Material | Batería, tapón puesto, elevador a 12 V, los dos transistores y el ADS1115. El ionizador, desconectado. Siempre con el mentor |
| :---- | :---- |
| Pasos | Cargar 08\_transistores. El programa espera a que escribáis SIN MODULO. Después prueba las cuatro combinaciones de las dos órdenes, un segundo cada una, y mide la entrada del generador. Al final, pulsad el botón EN y comprobad que no aparece tensión al reiniciar |
| Esperado | Menos de 2 V en las tres combinaciones con alguna orden apagada. Unos 12 V solo con las dos. Termina con «OK: los dos transistores funcionan» |
| Si falla | Tensión con una sola orden: el otro transistor conduce sin orden (mal puesto o averiado). Tensión sin ninguna: transistor en corto o faltan las resistencias de puerta. No se conecta el ionizador hasta resolverlo |

### **09, propulsor en el banco**

Es el único programa que enciende la alta tensión. Se usa para los ensayos del apartado 8, siempre con el mentor y con el protocolo del apartado 9\. Pide escribir MENTOR PRESENTE, que lo desbloquea durante 15 minutos. cero mide 3 s con todo apagado; pulso N avisa con tres pitidos y enciende N segundos, de 1 a 300; cualquier tecla y Enter lo apaga al momento. Se apaga solo si la corriente se dispara (chispa), si la entrada pasa de 14 V, si el ADS1115 deja de responder o si el programa se cuelga. Al final de cada pulso escribe una línea CAL,… con las medias, para el análisis.

## **Prueba del programa de vuelo en el suelo**

El programa de vuelo se queda en ESPERA y nunca enciende el propulsor en el suelo. Generador desconectado y tapón quitado.

1. Cargad firmware/cansat. A los 3 s debe sonar **un pitido** si responden el BME280, el ADS1115, la microSD y la radio, o **tres** si falta algo. El LED verde parpadea despacio si todo va bien.  
2. En el monitor sale una línea por segundo. Probad estado y ayuda.  
3. Con el receptor y recepcion.py, deben llegar tramas cada segundo.  
4. Poned el tapón, con el generador **desconectado**: el zumbador pita cada 5 s y estado dice «tapon PUESTO». Quitadlo.  
5. Pulsad el botón de apagado en el portátil: en la siguiente trama aparece la orden de apagado y la estación dice que el CanSat la confirma.  
6. Apagad y mirad la tarjeta: hay un VUELO\_NNN.CSV nuevo que se abre con analisis.py.  
7. Para ver los cambios de estado sin volar: perfil bajo, que pasa a ASCENSO a 25 m, y subir el CanSat por un edificio o en un ascensor de más de 25 m, **siempre con el generador desconectado y sin tapón**. Un ascensor rápido puede bajar a más de 5 m/s y el programa lo tomaría por una caída. Al acabar, volved al perfil que toque.

Los seguros, uno por uno, se comprueban en el ordenador con firmware/tests\_pc, que simula vuelos y averías. En la placa no se puede forzar un descenso real sin volar.

## **Calibración**

Los valores se escriben en config.h y después se vuelve a compilar y cargar el programa de vuelo. Apuntad el valor antiguo, el nuevo y cómo se midió. El detalle está en docs/montaje-y-pruebas.md.

| Qué | Cómo |
| :---- | :---- |
| Batería | Con el programa 07, comparad con el polímetro. Si difieren más de 0,03 V, DIVISOR\_BATERIA \= 2,0 · (polímetro / programa) |
| Corriente del anillo | **Sin alta tensión.** Una resistencia de 100 kΩ medida, entre el punto del anillo y masa, hace pasar unos 16 µA desde la referencia de 1,65 V. Con el programa 03, CAL\_CORRIENTE \= corriente real / corriente del programa. Si sale fuera de 0,95-1,05, algo está mal: no se tapa con la calibración |
| Tensión del hilo | Solo si el instituto tiene una sonda de alta tensión, y la usa el mentor en P2. Si no, se deja en 1,000 y se da con unos ±1,5 % |
| Presión | No hace falta: la altura se mide respecto a la presión del suelo, y un error fijo se cancela |

## **Montaje final**

> 1. Pasad las piezas impresas por la plantilla de 66 mm.  
> 2. Montad el anillo y el hilo. Mirad con lupa que no haya puntas. Medid la separación en seis puntos.  
> 3. Colocad la placa separadora y el ionizador en su caja, con su apantallado. El esquema pide **20 mm de aire o 3 mm de PLA macizo** entre la alta tensión y cualquier otra pieza.  
> 4. Placas en sus carriles, varillas y batería (el orden exacto está en los 32 pasos de la guía de montaje). Sujetad cada cable: un cable que se mueve acaba roto.  
> 5. BME280 en su hueco ventilado y GPS mirando hacia arriba.  
> 6. Tapa superior, con los dos interruptores y el tapón accesibles.  
> 7. Mosquetón, paracaídas y antena.  
> 8. Pesad el conjunto con el paracaídas. Si pasa de 340 g, recortad (apartado 5). Si no llega a 300 g, añadid lastre fijo hasta unos 310 g y volved a pesar.  
> 9. Agitadlo con la mano junto al oído: no debe sonar nada.

# **8\. Ensayos**

Un ensayo sirve si otra persona puede repetirlo y llegar a lo mismo. Las tablas están vacías a propósito: se rellenan con vuestros datos. Copiadlas en el diario de pruebas.

## **Cómo se escribe cada ensayo**

> 1. **Pregunta** y requisito que comprueba.  
> 2. **Predicción** escrita antes de medir.  
> 3. **Material**, con el modelo de cada instrumento.  
> 4. **Montaje**, con foto y distancias.  
> 5. **Datos**, todos, también los raros. Si se descarta uno, se dice por qué.  
> 6. **Resultado** con incertidumbre y unidades.  
> 7. **Decisión:** ¿cumple?, ¿qué cambiamos?

| Los cinco primeros ensayos usan alta tensión: solo con el mentor delante y con el protocolo escrito y firmado del apartado 9\. Para cambiar cualquier cosa del montaje: tapón fuera, 30 s, varilla de descarga y comprobar que la corriente y la tensión están a cero. Nunca se mueve el hilo ni el anillo con tensión. |
| :---- |

## **1\. Ionizador (P2 y P4, antes del 20 de enero)**

**Pregunta.** ¿Llega a 6 kV con carga y es estable? ¿Por dónde vuelve la corriente?

**Material.** Placa del CanSat con el programa 09, ionizador cerrado, divisor de 2 GΩ ya comprobado a baja tensión, ADS1115, propulsor de pruebas, polímetro y cronómetro. Con polímetro normal **no** se mide la alta tensión. En este ensayo, y solo en este, el elevador ajustable MT3608 ocupa el sitio de U3: se cambia la tensión con su tornillo, sin el tapón y midiendo con el polímetro. Al acabar se vuelve a poner el Pololu de 12 V fijos.

> 1. Antes de dar tensión, el mentor revisa el montaje y la conexión a masa.  
> 2. P4 primero: con pulso 3, la tensión del hilo debe salir **negativa** y la corriente positiva. Si la tensión sale positiva, el generador no es el previsto: parad y avisad.  
> 3. Con 9 V de entrada, pulso 300: 5 minutos. Medid también la corriente de entrada del generador con el polímetro en serie (escala de 10 A, conectado sin el tapón). Si pasa de 0,1 A, parad: el fusible F2 y el elevador no darían para el vuelo. Desconectar y descargar.  
> 4. Repetir con 10, 11 y 12 V.  
> 5. P4: con todo desconectado y descargado, comprobar con el polímetro si el cable negativo de entrada y el retorno están unidos. El mentor decide si hace falta otra prueba.

**Sirve si** la tensión con carga es de 6 kV o más, y varía menos del 2 % en los 5 minutos. Con 7.000 V, ese 2 % son 140 V. **Si no sirve,** se prueba la segunda unidad y después otro módulo comercial de tensión continua.

| Entrada | Tensión inicial | Tensión a 5 min | Variación % | Corriente µA | Notas |
| :---- | :---- | :---- | :---- | :---- | :---- |
| 9 V |  |  |  |  |  |
| 10 V |  |  |  |  |  |
| 11 V |  |  |  |  |  |
| 12 V |  |  |  |  |  |

## **2\. Separación entre hilo y anillo (P3, antes del 31 de enero)**

**Pregunta.** ¿A qué distancia salta la chispa y cuál usamos?

> 1. Empezad con la separación máxima que permite el conducto, 12 mm, medida en seis puntos.  
> 2. pulso 10, quitad el tapón y descargad. Anotad corriente, tensión y si hay chispas.  
> 3. Reducid 1 mm, siempre descargado, y repetid. Parad en cuanto aparezca una chispa (el programa se apaga solo y avisa), o al llegar a 8 mm.  
> 4. Sumad un 25 % a la distancia de chispa: *d* \= 1,25 · *d*chispa. Ejemplo: 9 mm · 1,25 \= 11,3 mm, así que 12 mm valen.

**Por qué un 25 %.** A 1.000 m más de altura el aire aguanta cerca de un 9 % menos. El resto cubre golpes, humedad y polvo. **Si con 12 mm ya salta la chispa, o la separación con el 25 % pasa de 12 mm** (una chispa a más de 9,6 mm), no vale esta base: hay que imprimir otra, con el anillo a 6 mm, para mantener 20 mm libres sobre el hilo. Avisad antes de seguir.

| Separación | Corriente µA | Tensión kV | ¿Chispa? | p, T y humedad |
| :---- | :---- | :---- | :---- | :---- |
| 12 mm |  |  |  |  |
| 11 mm |  |  |  |  |
| 10 mm |  |  |  |  |
| 9 mm |  |  |  |  |
| 8 mm |  |  |  |  |

## **3\. Empuje a presión normal (antes del 20 de febrero)**

**Pregunta.** ¿Cuánto empuja por cada microamperio?

**Montaje.** La balanza de 0,001 g admite como mucho 200 g, y el CanSat pesa más de 300 g. Por eso **solo se pesa la cabeza del propulsor**: anillo, hilo y su soporte, encima de un soporte aislante de al menos 10 cm. El generador y la electrónica van fuera de la balanza, con cables finos y flexibles bien sujetos. El cable de alta tensión llega por el lado, flojo y fijo a otro soporte, para que no tire. La balanza se protege con una rejilla metálica unida a masa.

| Cuidado con el aire. Si el chorro golpea el plato de la balanza, la empuja hacia abajo y anula parte del efecto. Para medir, orientad el propulsor de forma que el aire salga hacia arriba: el empuje irá hacia abajo y la lectura aumentará. |
| :---- |

> 1. Encended la balanza 30 minutos antes y cerrad ventanas.  
> 2. Poned la balanza a cero con el propulsor apagado.  
> 3. Alternad 10 s encendido y 10 s apagado, 10 veces. Anotad las dos lecturas de cada ciclo.  
> 4. Restad encendido menos apagado en cada ciclo y calculad media e incertidumbre. Alternar cancela la deriva de la balanza.  
> 5. Copiad cada línea CAL del programa 09 en un archivo, debajo de la cabecera que da la orden cabecera, y escribid el empuje en mN en el hueco vacío. analisis.py hace las cuentas.  
> 6. Repetid con tres o cuatro tensiones entre 5,5 y 8 kV.  
> 7. **Prueba de control:** dad la vuelta al propulsor, lejos del plato. El cambio de lectura debe cambiar de signo. Si no cambia, estáis midiendo una atracción eléctrica o un tirón del cable.

**Esperado.** De 0,06 a 0,3 g (est.). Con 30 µA, 1,8 mN o 0,18 g. Para pasar a newtons: *T* \= (lectura en g / 1.000) · 9,81.

| Ciclo | Encendido g | Apagado g | Diferencia g | I µA | V kV | T/I N/A |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| 1 |  |  |  |  |  |  |
| 2 |  |  |  |  |  |  |
| 3 |  |  |  |  |  |  |
| 4 |  |  |  |  |  |  |
| 5 |  |  |  |  |  |  |
| 6 |  |  |  |  |  |  |
| 7 |  |  |  |  |  |  |
| 8 |  |  |  |  |  |  |
| 9 |  |  |  |  |  |  |
| 10 |  |  |  |  |  |  |

La teoría predice *T*/*I* \= *d*/*μ* \= 0,012 / 2·10−4 \= **60 N/A**. Es normal que salga menos.

## **4\. Campana de vacío (P6, antes del 28 de febrero)**

**Pregunta.** ¿Baja T/I en proporción a la densidad? **Es el ensayo más importante del proyecto.** Antes hay que confirmar que el instituto tiene campana, que caben balanza y propulsor y que existe un paso seguro para los cables.

| Intervalo de presiones: lo decide el equipo. Una campana solo puede *bajar* la presión, y en Madrid el suelo ya está a 930-950 hPa: los 1.013 hPa del nivel del mar no se alcanzan. La especificación propone empezar en la presión del día y bajar hasta unos 800 hPa. A temperatura constante, la densidad baja en la misma proporción que la presión: de 930-950 a 800 hPa es un 14-16 % menos (calc.), más que en un vuelo de 1.000 m (9,0-9,6 %). |
| :---- |

> 1. Gafas para todos y campana sin grietas, apta para vacío. Con 140 hPa de diferencia, una tapa de 25 cm de diámetro soporta unos 690 N (calc.), como el peso de 70 kg.  
> 2. Haced el ensayo 3 completo con la campana cerrada a la presión del día.  
> 3. Bajad 20 hPa. Esperad 2 minutos a que se estabilice la temperatura. Poned la balanza a cero otra vez.  
> 4. Diez ciclos a la misma tensión. Anotad presión, temperatura y humedad.  
> 5. Seguid hasta 800 hPa, sin bajar más. Después repetid algunos puntos **subiendo**. Si no coinciden, algo está derivando.  
> 6. Al acabar: apagad, descargad, igualad la presión y ventilad. Dentro se acumula ozono.

Con menos presión la chispa salta antes. Si aparece, se para. Hay que vigilar también la humedad: la bomba puede cambiarla.

| p hPa | T °C | HR % | ρ kg/m³ | V kV | I µA | T mN | T/I N/A |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| del día |  |  |  |  |  |  |  |
| 920 |  |  |  |  |  |  |  |
| 900 |  |  |  |  |  |  |  |
| 880 |  |  |  |  |  |  |  |
| 860 |  |  |  |  |  |  |  |
| 840 |  |  |  |  |  |  |  |
| 820 |  |  |  |  |  |  |  |
| 800 |  |  |  |  |  |  |  |

## **5\. Viento e interferencias (P5 y P7, antes del 28 de febrero)**

### **Viento**

**Pregunta.** ¿Cuánto cambia la corriente por caer a 9 m/s, con y sin conducto? Medid la velocidad del ventilador con un anemómetro, en el sitio exacto del propulsor. Diez ciclos en cada caso, alternando el orden. **Criterio propuesto:** con conducto, el cambio debe ser bastante menor que el efecto buscado en el vuelo. Si no lo es, hay que corregirlo o reconocerlo como límite.

| Caso | Viento m/s | I µA | V kV | Cambio % |
| :---- | :---- | :---- | :---- | :---- |
| Sin conducto, en calma |  |  |  |  |
| Sin conducto, viento |  |  |  |  |
| Con conducto, en calma |  |  |  |  |
| Con conducto, viento |  |  |  |  |

### **Interferencias**

**Pregunta.** ¿Estropea el propulsor la radio o los sensores? El programa de vuelo no enciende el propulsor en el suelo, así que se hace en dos partes:

1. **Sensores:** con el programa 09, comparad el ruido de la corriente y las lecturas de presión y temperatura con el propulsor encendido y apagado.  
2. **Radio:** el programa 09 no emite. Poned una segunda placa con 06\_radio\_cansat y su antena pegada al propulsor, y la estación con 06\_radio\_tierra a unos 2 m. Comparad tramas perdidas, RSSI y SNR con el propulsor encendido y apagado.

Registrad 5 minutos de cada, y repetidlo tres veces alternando. En 5 minutos se envían 300 tramas. **Sirve si** no hay reinicios, los sensores no saltan y las pérdidas no aumentan de forma clara.

| Serie | Enviadas | Perdidas % | RSSI medio | Ruido p (Pa) | Reinicios |
| :---- | :---- | :---- | :---- | :---- | :---- |
| Apagado 1 |  |  |  |  |  |
| En ciclos 1 |  |  |  |  |  |
| Apagado 2 |  |  |  |  |  |
| En ciclos 2 |  |  |  |  |  |
| Apagado 3 |  |  |  |  |  |
| En ciclos 3 |  |  |  |  |  |

## **6\. Caída del paracaídas (R6 y R8, antes del 20 de febrero)**

**Pregunta.** ¿Cae entre 8 y 12 m/s y se abre siempre? Se usa un peso con la misma masa y forma, no el CanSat. Lugar autorizado por el centro, con el mentor y la zona de abajo cerrada.

> 1. Colocad una escala vertical visible y grabad a 60 imágenes por segundo o más, de lado y desde lejos.  
> 2. Dejad pasar los primeros metros: sin frenar, hacen falta 4 m solo para llegar a 9 m/s.  
> 3. Medid el tiempo en los últimos 5 m: *v* \= 5 / *t*. A 9 m/s son 0,56 s. Una imagen de error en cada extremo supone un 4 %.  
> 4. Diez caídas. Anotad si abre, si gira y si se balancea.  
> 5. Calculad el *C*d real: 2·*m*·*g* / (*ρ*·*A*·*v*²). Con él, corregid el tamaño.

**Corrección rápida.** Si la velocidad medida es *v*, el diámetro nuevo es el antiguo multiplicado por *v*/9. Con 32 cm y 11 m/s: 32 · 11/9 \= 39 cm.

| Caída | Masa g | Tiempo s | v m/s | ¿Abre? | Giro y balanceo |
| :---- | :---- | :---- | :---- | :---- | :---- |
| 1 |  |  |  |  |  |
| 2 |  |  |  |  |  |
| 3 |  |  |  |  |  |
| 4 |  |  |  |  |  |
| 5 |  |  |  |  |  |
| 6 |  |  |  |  |  |
| 7 |  |  |  |  |  |
| 8 |  |  |  |  |  |
| 9 |  |  |  |  |  |
| 10 |  |  |  |  |  |

## **7\. Resistencia de 50 N (R7, antes del 20 de febrero)**

Colgad de la unión **completa** (anclaje, cordino y mosquetón, en la estructura real sin electrónica) un peso de 5,1 kg. Pesad la carga antes. Dejad poca altura hasta el suelo, algo blando debajo y los pies lejos. Mantenedlo 1 minuto y repetid tres veces. Grabad el vídeo con la báscula y la carga visibles. **Cumple si** nada se rompe, se abre ni se deforma. Añadir una prueba con 6 kg da margen.

| Intento | Masa kg | Fuerza N | Tiempo s | Daños o deformación |
| :---- | :---- | :---- | :---- | :---- |
| 1 |  |  |  |  |
| 2 |  |  |  |  |
| 3 |  |  |  |  |

## **8\. Aceleración de 20 g (R9, antes del 10 de marzo)**

**Qué significa.** 20 g es una aceleración 20 veces la de la gravedad. Un CanSat de 322 g (calculado) «pesaría» 63 N, como 6,4 kg. Una pieza de 10 g tiraría como 200 g de sus soldaduras.

El método lo acuerdan el equipo y el mentor. Está **pendiente**. Opciones:

| Método | Cuenta | Límites |
| :---- | :---- | :---- |
| Carga estática | Apoyar 6,2 kg repartidos sobre la estructura, en cada eje | Seguro. No prueba cables ni soldaduras |
| Caída sobre espuma | Deceleración media en g \= altura / distancia de frenado. 1 m y 5 cm: 20 g | Es un pico corto. Hay que medir con un acelerómetro. Empezad con una maqueta |
| Centrífuga de laboratorio o universidad | A 0,5 m de radio, 20 g son 189 vueltas por minuto | La mejor. Nunca girar el CanSat a mano con una cuerda: con 350 g tiraría con 69 N |

Antes y después: pesar, hacer fotos, agitar y pasar todos los programas de prueba. **Sin alta tensión ni tapón.**

| Eje | Método | g alcanzados | ¿Funciona después? | Daños |
| :---- | :---- | :---- | :---- | :---- |
| Vertical |  |  |  |  |
| Lateral 1 |  |  |  |  |
| Lateral 2 |  |  |  |  |

## **9\. Autonomía y masa (R2, R4 y P9, antes del 5 de marzo)**

Batería cargada, programa de vuelo y radio transmitiendo con su antena. Encendedlo 4 horas seguidas y, si podéis, 5\. Anotad la tensión cada 30 minutos. **Cumple si** sigue enviando datos a las 4 h sin reinicios. Haced una segunda prueba con frío, porque la batería rinde menos. Grabad también cuánto tardáis en cambiar la celda. Pesad cada parte y el conjunto con el paracaídas: debe quedar entre 300 y 350 g; si pasa de 340 g, recortad (apartado 5).

| Hora | Batería V | Temperatura °C | Tramas perdidas | Notas |
| :---- | :---- | :---- | :---- | :---- |
| 0:00 |  |  |  |  |
| 0:30 |  |  |  |  |
| 1:00 |  |  |  |  |
| 1:30 |  |  |  |  |
| 2:00 |  |  |  |  |
| 2:30 |  |  |  |  |
| 3:00 |  |  |  |  |
| 3:30 |  |  |  |  |
| 4:00 |  |  |  |  |

## **10\. Alcance de la radio (R10 a R12, antes del 7 de marzo)**

En campo abierto, con vista directa. El CanSat, en alto y con la antena colgando como en vuelo. La Yagi, apuntando. Registrad 5 minutos en cada distancia, también con el CanSat girado. Probad dos frecuencias.

**Esperado.** Sin obstáculos, el cálculo da unos −70 dBm a 1 km con 8 dBm emitidos (est.) y el módulo, según su [ficha](https://aithinker-static.oss-cn-shenzhen.aliyuncs.com/docs/Public%20Document%20Center/LoRa/lora/Specification/Ra-02_V1.1%20Specification-20171219.pdf), distingue hasta −125 dBm con nuestros ajustes. Sobra mucho margen sobre el papel. En la práctica, el suelo, el cuerpo de una persona y una antena mal orientada quitan bastante.

| Distancia | Enviadas | Recibidas | Pérdidas % | RSSI dBm | SNR dB |
| :---- | :---- | :---- | :---- | :---- | :---- |
| 100 m |  |  |  |  |  |
| 300 m |  |  |  |  |  |
| 500 m |  |  |  |  |  |
| 1.000 m |  |  |  |  |  |
| Máxima |  |  |  |  |  |

# **9\. Seguridad**

| Tres reglas sin excepciones. 1\. Toda prueba de alta tensión se hace con el mentor delante. Sin él, no se conecta. 2\. El generador es un módulo comercial cerrado. No se abre, no se modifica y no se fabrica uno. 3\. Cualquiera puede decir «¡Para\!» y se para. No hace falta dar explicaciones. |
| :---- |

## **Alta tensión**

**El riesgo real.** El ionizador da muy poca corriente, pero 6-8 kV pueden dar una descarga dolorosa y provocar un movimiento brusco: golpear algo, tirar un soldador o caerse. Además, los condensadores y las superficies aislantes guardan carga después de apagar. Que sea poca corriente **no lo convierte en un juguete**, y la corriente real de nuestro módulo aún no está medida.

### **Quién no debe acercarse**

Personas con marcapasos, desfibrilador, bomba de insulina u otro dispositivo médico electrónico. No tienen que explicar el motivo: basta con decir que prefieren estar en otra tarea.

### **Antes de conectar**

| ☐ | El mentor está presente y ha revisado el montaje |
| :---- | :---- |
| ☐ | Hay dos personas como mínimo y tres alumnos como mucho en la zona. Una solo vigila y tiene a mano el corte de corriente. Una sola persona maneja el ordenador y otra el tapón |
| ☐ | Lugar ventilado, seco y despejado. Nada de disolventes, sprays, alcohol, papel suelto ni baterías sin proteger |
| ☐ | Zona señalizada. Nadie más a menos de 1 m, distancia propuesta que confirmará el mentor |
| ☐ | Sin anillos, relojes, pulseras ni cascos con cable. Pelo recogido y manos secas |
| ☐ | Varilla de descarga con mango aislante de al menos 20 cm, conectada a masa y a mano. Entre la punta y el cable lleva tres resistencias de 330 kΩ en serie, como R33-R35, para que la descarga no haga chispa ni rompa el hilo |
| ☐ | Masa unida antes que la alimentación. 20 mm de aire o 3 mm de PLA macizo alrededor de la alta tensión, como pide el esquema |
| ☐ | Teléfono de emergencias, **112**, visible |

### **Durante la prueba**

El protocolo detallado del proyecto, paso a paso con el programa 09, está en docs/montaje-y-pruebas.md, en «Seguridad de alta tensión». Antes de poner el tapón, con cero, la entrada del generador debe estar por debajo de 2 V: si no, un transistor conduce y se para. Nadie toca ni acerca nada. Ni cables, ni el soporte, ni la mesa metálica. Se avisa en voz alta: «¡Conecto\!». Si hay chispas, humo, olor fuerte o una lectura rara, se corta.

### **Para volver a tocar el montaje, siempre en este orden**

> 1. Orden de apagado en el programa.  
> 2. **Quitar el tapón de armado** o la alimentación. Quien lo quita se lo guarda.  
> 3. Esperar 30 segundos.  
> 4. Tocar el hilo con la varilla de descarga unida a masa y dejarla un momento.  
> 5. Comprobar que corriente y tensión están a cero.  
> 6. El mentor dice «¡Libre\!».

### **Si alguien recibe una descarga**

Cortad la corriente **antes** de tocar a la persona. Si está inconsciente, no respira bien, tiene dolor en el pecho, palpitaciones, quemaduras o se ha golpeado al caer, llamad al 112\. Aunque parezca que no ha pasado nada, avisad al mentor y a la familia. La prueba de ese día se ha terminado.

## **Ozono**

El efecto corona transforma parte del oxígeno en **ozono**, un gas que irrita ojos y pulmones. Se nota por un olor picante, como de fotocopiadora. En España, el límite para una jornada de trabajo está entre 0,05 y 0,1 partes por millón según el esfuerzo: muy poco.

> * Pruebas cortas y con ventilación cruzada. Nada de probar dentro de un armario o una caja sin abrir.  
> * Tras la campana de vacío, ventilar antes de acercar la cara.  
> * Si huele, se apaga y se ventila. El olfato se acostumbra: que ya no huela no significa que no haya.  
> * Si alguien tiene asma, que esté lejos de estas pruebas.

## **Batería 18650**

Una celda de ion-litio puede dar muchos amperios. Un cortocircuito la calienta en segundos y puede arder.

> * Siempre con su funda y con placa de protección. Se transporta en caja de plástico, nunca suelta con llaves o monedas.  
> * Comprobar la polaridad dos veces. No soldar sobre la celda: va sujeta con los contactos de lámina y la tira de níquel.  
> * Cargar con un cargador para 18650, sobre una superficie que no arda, con un adulto delante. Nunca por la noche ni dentro del CanSat sin vigilancia.  
> * Retirar si está golpeada, hinchada, oxidada, caliente o con la funda rota. Se lleva a un punto de recogida de pilas.  
> * Si se calienta o echa humo: alejarse, avisar, evacuar y llamar al 112\. No respirar el humo.

Es legal en el concurso porque las bases prohíben las LiPo, que van en bolsa blanda. La nuestra tiene cuerpo metálico. Aun así, llevad su ficha de seguridad.

## **Soldadura, corte e impresión 3D**

> * La punta supera los 300 °C. Soporte fijo, nunca en la mesa. Gafas, pelo recogido y extracción o ventana abierta: el humo del fundente irrita.  
> * Estaño sin plomo. Lavarse las manos al acabar y no comer en el taller.  
> * Quemadura: agua fresca, no helada, unos 20 minutos, sin cremas. Avisar.  
> * Cortar el tubo de aluminio en un tornillo de banco, con gafas, y quitar rebabas con lima. El hilo de 0,05 mm casi no se ve y pincha: gafas y recoger los trozos con cinta.  
> * La impresora 3D quema y pellizca. Esperar a que se enfríe.

## **Trabajo en altura y caídas de prueba**

> * Solo en un lugar autorizado por el centro, con barandilla o ventana segura y con el mentor. Nadie se asoma ni se sube a nada.  
> * Zona de caída cerrada, con una persona vigilando abajo y otra arriba. Se suelta solo después de oír «¡Libre abajo\!».  
> * Primero un peso blando. Un CanSat sin paracaídas desde 10 m llega a unos 14 m/s (calc., sin contar el aire).  
> * Si se queda en un tejado o en un árbol, no se trepa.

## **Laboratorio y campana de vacío**

> * Gafas siempre. Campana sin grietas ni golpes y con pantalla protectora si el mentor la pide.  
> * Nunca meter recipientes cerrados ni baterías dañadas.  
> * Se usa la bomba según su manual y no se baja de la presión acordada.  
> * Igualar la presión despacio antes de abrir.

## **El día del lanzamiento**

Con el programa de vuelo, el tapón puesto en ESPERA se reconoce porque el zumbador pita cada 5 s; después del aterrizaje pita cada 2 s; si suena sin parar, hay un fallo de transistor y no se toca nada antes de quitar el tapón. El tapón de armado se transporta aparte y con una cinta visible. Se pone solo si la organización ha autorizado por escrito la alta tensión y en el momento que ella indique. Al recuperar el CanSat, **lo primero es quitar el tapón**, esperar 30 s y descargar el hilo, aunque parezca apagado o esté roto.

## **Protocolo firmado**

Antes de la primera prueba, el equipo y el mentor escriben en una página: quién puede conectar, quién vigila, los pasos de conexión y descarga, la distancia de seguridad y qué se hace en una emergencia. Se firma y se cuelga en el taller. Está **pendiente**. Este apartado y el protocolo de docs/montaje-y-pruebas.md son una base, no sustituyen las normas del centro.

# **10\. Operación**

El día del vuelo hay prisa y nervios. Por eso se lee la lista en voz alta: uno lee, otro hace y contesta «hecho». No se marca nada de memoria.

## **Papeles del día**

| Papel | Propuesta | Responsabilidad |
| :---- | :---- | :---- |
| Jefe de vuelo | Ricardo | Lee las listas y da el visto bueno. Integración |
| Estación de tierra | Mikel | Frecuencia, recepción y copia de datos |
| Antena Yagi | Jaime | Apunta al CanSat todo el descenso |
| Paracaídas | Jorge | Plegado, anclaje y herramientas |
| Propulsor | Agustín y mentor | Tapón, descarga y lectura en directo |
| Documentación | Pablo | Evidencias, horas, meteorología y trato con la organización |

Es una propuesta basada en el reparto del PDR. Cada papel necesita un suplente: escribidlo en la lista.

## **La víspera**

| ☐ | Dos baterías cargadas y medidas (unos 4,2 V), en su caja. Cargador |
| :---- | :---- |
| ☐ | microSD vacía, en FAT32 y probada. Otra de repuesto |
| ☐ | Programa de vuelo definitivo cargado. Nada de cambios de última hora. Versión anotada |
| ☐ | Perfil normal o bajo elegido, según la altura comunicada |
| ☐ | Ensayo completo de 10 minutos: encender, transmitir, recibir, apagar y leer la tarjeta |
| ☐ | Masa entre 300 y 350 g y paso por la plantilla |
| ☐ | Portátil cargado, con espacio libre, sin actualizaciones pendientes y con la pantalla siempre encendida |
| ☐ | Receptor, Yagi, cables USB (dos), batería externa y trípode |
| ☐ | Caja: destornilladores, polímetro, bridas, cinta, tijeras, tornillos, cordino, paracaídas de repuesto, calibre y báscula |
| ☐ | Tapón de armado y repuesto, guardados aparte. Varilla de descarga |
| ☐ | Carpeta: respuesta sobre la alta tensión, fichas de seguridad, evidencias, CDR y listas |
| ☐ | Teléfonos, ubicación, horario, agua, gorra y ropa de abrigo |

## **Al llegar e inspección**

| ☐ | Preguntar frecuencia, altura, medio de lanzamiento, orden de salida y cuándo se puede transmitir |
| :---- | :---- |
| ☐ | Interruptor de radio en apagado hasta tener permiso |
| ☐ | Poner la frecuencia asignada en **las dos** radios con freq por USB. El CanSat solo la acepta en ESPERA y se reinicia solo. Comprobar con estado |
| ☐ | Recibir 60 tramas propias seguidas y ver que las ajenas se descartan |
| ☐ | Mostrar: medidas, masa, dos interruptores, paracaídas y unión, batería accesible |
| ☐ | Enseñar las evidencias de 50 N, 4 horas y 20 g |
| ☐ | Confirmar por escrito si se vuela con o sin tapón |

## **Antes de entregarlo**

| ☐ | Batería nueva puesta, sujeta y medida |
| :---- | :---- |
| ☐ | microSD dentro y sujeta |
| ☐ | Interruptor general encendido. Anotar la hora: hay autonomía para horas, pero no infinita |
| ☐ | Interruptor de radio encendido, con permiso |
| ☐ | Un pitido largo a los 3 s de encender (tres cortos: falta algo) y LED verde lento. En la pantalla: estado ESPERA, batería, sensores, tarjeta y GPS correctos, altura cerca de 0 m |
| ☐ | El archivo del portátil crece. Frecuencia y perfil anotados |
| ☐ | Paracaídas plegado, mosquetón cerrado, cuerdas libres, antena recta y sin pillar |
| ☐ | Foto del conjunto y anotación de presión, temperatura, humedad y viento |
| ☐ | **Último paso.** Con permiso: mentor y Agustín ponen el tapón. Luce el LED rojo y el zumbador pita cada 5 s. Sin permiso: se vuela sin tapón |
| ☐ | Entrega. A partir de aquí no se toca |

## **Durante el vuelo**

> 1. Jaime apunta la Yagi y la mueve despacio. Si se pierde la señal, gira la antena sobre su eje y barre alrededor de la última dirección.  
> 2. Mikel canta en voz alta estado, altura y velocidad cada pocos segundos. Pablo apunta la hora de suelta y de aterrizaje.  
> 3. Agustín vigila corriente y tensión. Si hay algo raro, como un aviso de fallo de transistor o una caída extraña, pide la orden de apagado. La estación la repite hasta que el CanSat confirma. **Solo apaga; no existe orden para encender.**  
> 4. No se cierra el programa al tocar suelo: la última posición del GPS es la más útil.

## **Recuperación**

| ☐ | Esperar a la organización. Nadie entra por su cuenta en la zona |
| :---- | :---- |
| ☐ | Dar la última posición del GPS y escuchar el zumbador: tras aterrizar, pita cada 2 s |
| ☐ | Si lo recoge otra persona, avisar antes: «lleva un tapón con cinta y no hay que meter los dedos por abajo» |
| ☐ | Foto antes de moverlo |
| ☐ | Quitar el tapón, esperar 30 s y descargar el hilo, con el mentor |
| ☐ | No hace falta esperar a que se cierre el archivo: el programa lo asegura en la tarjeta cada segundo. Al apagar se pierde como mucho el último segundo |
| ☐ | Apagar la radio y después el interruptor general |
| ☐ | Revisar daños: batería, hilo, estructura y paracaídas. Anotar y fotografiar |

## **Copia de los datos**

> 1. **Antes de abrir ningún archivo,** copiad la tarjeta entera al portátil.  
> 2. Haced una segunda copia en una memoria USB, también de lo recibido por radio.  
> 3. Marcad los originales como solo lectura y guardad la tarjeta. Nadie trabaja sobre el original.  
> 4. Anotad nombre, tamaño y número de filas.  
> 5. Abrid una copia y comprobad que tiene datos de todo el vuelo.

## **Si algo sale mal**

| Situación | Qué hacer |
| :---- | :---- |
| No autorizan la alta tensión | Volar sin tapón. La misión primaria sigue completa y el propulsor se defiende con los ensayos en tierra |
| No llega señal antes de entregarlo | Interruptor de radio, frecuencia, antena y reinicio, en ese orden. Si no se resuelve, los datos quedan en la tarjeta |
| Se pierde la señal en vuelo | No tocar el programa. Barrer con la antena. La tarjeta sigue grabando |
| El GPS no fija | Esperar al aire libre. Si no llega, volar igual: es una ayuda, no un requisito |
| Se supera la masa | Quitar el lastre, si lo lleva. Después, los recortes del apartado 5 |
| Se reinicia en vuelo | El propulsor queda apagado para el resto del vuelo. Anotarlo y explicarlo |
| Fallo de transistor (zumbador sin parar) | Orden de apagado. Al recogerlo, lo primero es quitar el tapón. No volar más hasta repetir la prueba 08 |
| No aparece el CanSat | Analizar los datos recibidos por radio. Para eso se envían |

# **11\. Análisis de datos**

El jurado valora tanto el análisis como el vuelo. Un vuelo con problemas bien analizado puntúa más que uno perfecto mal explicado.

## **Del archivo a la conclusión**

> 1. **Copiar y no tocar** el original.  
> 2. **Limpiar.** Quitar tramas repetidas, marcar las perdidas y anotar reinicios. No borrar datos raros sin explicar el motivo.  
> 3. **Poner un tiempo común.** Segundos desde la suelta.  
> 4. **Recalcular a partir de la presión**: altitud con la presión del suelo medida justo antes, densidad y velocidad.  
> 5. **Separar las fases**: espera, ascenso, descenso y suelo.  
> 6. **Restar encendido menos apagado** en cada ciclo del propulsor.  
> 7. **Hacer las gráficas** con unidades, título y barras de error.  
> 8. **Comparar con la predicción** escrita antes del vuelo.  
> 9. **Concluir:** qué se puede afirmar, con qué incertidumbre y qué no.

## **Gráficas que hay que hacer**

| Gráfica | Qué se busca |
| :---- | :---- |
| Altitud frente a tiempo | Pedida por las bases. Momento de la suelta, altura máxima y aterrizaje |
| Temperatura frente a altitud | Pedida por las bases. En la atmósfera estándar baja 6,5 °C por kilómetro: 3 °C en 500 m. Si la curva de bajada no coincide con la de subida, el sensor tarda en reaccionar |
| Velocidad frente a tiempo | ¿Se estabiliza entre 8 y 12 m/s? ¿Coincide con la prueba de caída? |
| Densidad frente a altitud | Comparar con la atmósfera estándar |
| Corriente y tensión frente a tiempo | Los ciclos se deben ver. Comprobar si la tensión se mantiene |
| Diferencia de corriente frente a densidad | El resultado del vuelo. Se espera que suba al bajar la densidad (est.) |
| T/I frente a densidad, en tierra | La prueba de la hipótesis: una recta que pasa por el origen |
| Pérdidas de radio y RSSI frente a tiempo | ¿Coinciden las pérdidas con el propulsor encendido? |

## **Un programa para empezar**

Este código en Python lee el CSV de tierra, recalcula altura y densidad, separa el descenso y dibuja las dos gráficas obligatorias. Lo hemos probado con un vuelo inventado. Necesita las librerías pandas, numpy y matplotlib. Mikel y su suplente deben entender cada línea antes de usarlo.

import pandas as pd, numpy as np, matplotlib.pyplot as plt

d \= pd.read\_csv("vuelo.csv").drop\_duplicates("secuencia")  
d\["t"\] \= (d.tiempo\_ms \- d.tiempo\_ms.iloc\[0\]) / 1000            \# segundos  
p0 \= d.presion\_pa\[d.estado \== 0\].tail(30).mean()               \# suelo  
T0 \= d.temperatura\_c\[d.estado \== 0\].tail(30).mean() \+ 273.15  
d\["h"\] \= T0 / 0.0065 \* (1 \- (d.presion\_pa / p0) \*\* 0.1903)     \# altura, m  
d\["rho"\] \= d.presion\_pa / (287.05 \* (d.temperatura\_c \+ 273.15))  
d\["dI"\] \= d.corriente\_on\_ua \- d.corriente\_off\_ua               \# efecto del propulsor

baja \= d\[d.estado \== 2\].dropna(subset=\["dI"\])  
x \= baja.rho / baja.rho.max()                                   \# densidad relativa  
y \= baja.dI / baja.dI\[x.idxmax()\]                               \# corriente relativa  
m, b \= np.polyfit(x, y, 1\)  
print(f"p0 \= {p0/100:.1f} hPa, altura máxima \= {d.h.max():.0f} m")  
print(f"pendiente \= {m:.2f}  (tramas en descenso: {len(baja)})")

fig, ax \= plt.subplots(1, 2, figsize=(10, 4))  
ax\[0\].plot(d.t, d.h); ax\[0\].set\_xlabel("tiempo (s)"); ax\[0\].set\_ylabel("altura (m)")  
ax\[1\].plot(d.temperatura\_c, d.h, "."); ax\[1\].set\_xlabel("temperatura (°C)"); ax\[1\].set\_ylabel("altura (m)")  
fig.tight\_layout(); fig.savefig("vuelo.png", dpi=150)

Los datos de la microSD, con 50 filas por segundo, permiten repetir el análisis con mucho más detalle. Su cabecera está en el apartado 6\. El proyecto incluye ground-station/analisis.py, que busca los ciclos, resta la corriente apagada, ajusta la recta frente a la densidad y guarda gráficas y un informe. Usadlo, pero haced antes vosotros a mano un ciclo o dos: el jurado preguntará cómo se calcula cada número. El simulador del proyecto genera archivos de prueba marcados como **SIMULADO**. Nunca los mezcléis con datos reales.

## **Cómo separar el efecto de la tensión**

La corriente depende de la tensión y de la densidad. Si la tensión cambia en vuelo, hay que corregirla:

> 1. En tierra, a densidad constante, medid la corriente a varias tensiones. Obtendréis cuánto cambia la corriente por cada 1 % de tensión. La estimación es un 3-5 %.  
> 2. En vuelo, corregid cada medida a una tensión de referencia con ese número.  
> 3. Si la tensión ha variado menos de un 0,2 %, la corrección es pequeña. Decidlo y seguid.

## **Cómo probar la hipótesis con los datos de la campana**

> 1. Calculad *ρ* en cada paso con presión, temperatura y humedad.  
> 2. Calculad T/I con su incertidumbre: la de la media de las diferencias de la balanza, combinada con la de la corriente.  
> 3. Dividid cada valor entre el de la presión del día: (T/I)rel y *ρ*rel.  
> 4. Dibujad (T/I)rel frente a *ρ*rel. La hipótesis predice una recta de pendiente 1\.  
> 5. Ajustad una recta y calculad la incertidumbre de la pendiente. Una hoja de cálculo lo hace con la función ESTIMACION.LINEAL. El programa ground-station/ensayo\_vacio.py hace el mismo ajuste en escala logarítmica y da el exponente con su incertidumbre.  
> 6. Si la pendiente se aleja de 1 menos de dos veces su incertidumbre, los datos son compatibles con la hipótesis.

**Ejemplo inventado.** Pendiente 0,8 ± 0,15. La diferencia con 1 es 0,2, menos que 2 · 0,15 \= 0,3. Es compatible, pero el resultado también sería compatible con 0,6. La conclusión honesta es: «Los datos apoyan la hipótesis, pero con un 15 % de incertidumbre no descartan otros modelos.»

## **Si la hipótesis no se confirma**

No es un fracaso. Las bases piden identificar las limitaciones del experimento y proponer mejoras. Una respuesta ordenada tiene cuatro partes:

> 1. **Qué se esperaba** y por qué: T/I proporcional a la densidad, según *T* \= *I*·*d*/*μ*.  
> 2. **Qué se ha medido**, con su incertidumbre.  
> 3. **Causas posibles, ordenadas por cuánto pueden influir:**  
   * El modelo es demasiado simple: hay rozamiento con el anillo y con el conducto, y el campo no es uniforme. Un estudio a presión reducida (Quan y otros, 2023\) encontró que la fuerza deja de ser proporcional a la corriente.  
   * La humedad cambió durante el ensayo y con ella la movilidad.  
   * La balanza notó fuerzas eléctricas o corrientes de aire.  
   * La temperatura cambió dentro de la campana.  
   * El intervalo de densidades era corto para la incertidumbre conseguida.  
> 4. **Qué haríais distinto:** más repeticiones, control de la humedad, otra geometría o un intervalo de presión mayor.

## **Errores frecuentes de análisis**

> * Calcular la altitud con 1.013,25 hPa como presión del suelo.  
> * Llamar «medido» al empuje en vuelo, que es estimado.  
> * Unir con líneas puntos que tienen huecos por tramas perdidas.  
> * Dar 8 decimales. Con una incertidumbre de 0,1 µA no se escriben milésimas.  
> * Escribir mal las unidades: es µA, hPa y m/s, no «micros», «milibares» ni «m/seg».  
> * Elegir los ciclos que salen bien. Se usan todos o se explica qué criterio se aplicó, escrito antes de mirar el resultado.

# **12\. Averías frecuentes**

Antes de cambiar nada, anotad el síntoma exacto y la última cosa que se cambió. La mitad de las averías están en el último cambio.

| Síntoma | Causa probable | Solución |
| :---- | :---- | :---- |
| No enciende nada | Batería vacía o al revés, protección bloqueada, fusible rearmable abierto o interruptor | Medir en cada punto, desde la batería hacia delante |
| Se reinicia al transmitir | Caída de tensión por el pico de la radio | Condensadores junto a la radio y cables de alimentación cortos y gruesos |
| Se reinicia al encender el propulsor | Ruido eléctrico o caída en la batería | Ferrita, apantallado unido a masa y cables de alta tensión alejados. Parar y revisar con el mentor |
| El ordenador no ve la placa | Cable USB que solo carga, o falta el controlador USB | Otro cable. Instalar el controlador del chip USB de la placa |
| Error al cargar el programa | Puerto equivocado o placa ocupada | Elegir el puerto bien. Mantener pulsado BOOT al empezar la carga |
| Tres pitidos al arrancar | Falta un módulo: sensor, ADS1115, tarjeta o radio | Escribir estado por USB: dice cuál falla |
| No acepta freq ni perfil | No está en ESPERA o el propulsor no está apagado | Es a propósito. Apagar, encender y cambiarlo nada más arrancar |
| No compila | Versiones distintas de las fijadas o, en Windows, carpeta del proyecto con una ruta de más de 50 caracteres | Ejecutar tools/comprobar.py, que avisa de las dos cosas, y, si lo pide, tools/preparar.py. Si la ruta es larga, mover el proyecto a una carpeta como C:\\CanSat |
| No aparece el BME280 | Dirección 0x77, cables o pieza equivocada | Programa 01\. SDO a masa. Comprobar que no sea un BMP280 |
| Altitud que deriva en la rampa | Cambio de presión atmosférica o calor del sol | Normal hasta cierto punto. La referencia se corrige sola en ESPERA. Sombra para el CanSat |
| Temperatura alta | Calor del ESP32 o del sol | Separar el sensor y ventilar su hueco |
| microSD no monta | Formato, cables o resistencia de MISO | FAT32, programa 04 y otra tarjeta |
| Faltan filas en la microSD | Escrituras lentas | Otra tarjeta. Anotar la marca que funciona |
| GPS sin posición | Interior, poco tiempo o TX y RX sin cruzar | Al aire libre, esperar 5 minutos, cruzar los cables |
| No llega ninguna trama | Radio desactivada, otra frecuencia o ajustes distintos | Interruptor de radio, freq en las dos placas y mismos ajustes |
| Muchas tramas perdidas | Antena mal, demasiado cerca o interferencia | Antena recta y del largo correcto. Más de 1 m entre equipos. Apuntar la Yagi |
| Tramas «ajenas o dañadas» | Otro equipo en la frecuencia o ruido | Es normal que haya alguna. Si son muchas, avisar a la organización |
| Corriente del propulsor siempre 0 | Sin tapón, generador sin 12 V, cable suelto o un seguro activo | Mirar las banderas de la trama: dicen qué seguro bloquea |
| Corriente de 200 µA o más, o saltos | Chispa: separación pequeña, punta en el hilo o suciedad | Apagar y descargar. Revisar con lupa, limpiar y aumentar la separación |
| Tensión del hilo menor de lo previsto | Generador débil, 12 V que bajan o fugas por suciedad o humedad | Medir la entrada de 12 V. Limpiar con alcohol, sin tensión, y dejar secar |
| Zumbido o siseo fuerte | Corona en un sitio que no es el hilo: punta, soldadura o cable | Apagar. Redondear y cubrir soldaduras de alta tensión. Revisar aislamientos |
| Olor a ozono intenso | Mucha corona o poca ventilación | Apagar, ventilar y acortar las pruebas |
| Aviso de transistor averiado | Hay tensión en el generador con todo apagado | No volar con tapón. Cambiar el transistor y repetir la prueba 08 |
| El propulsor nunca entra en ciclos en el vuelo de prueba | No llega a DESCENSO: altura o velocidad insuficientes | Normal en un dron lento. Perfil bajo y revisar P12 |
| Pasa de 340 g | Piezas más pesadas de lo previsto | Recortes de la especificación: celda 18500 o paredes altas de la caja |
| No cabe en la plantilla | PLA impreso algo más grande | Ajustar la compensación del modelo o lijar con cuidado |
| El paracaídas no abre | Plegado apretado o cuerdas enredadas | Plegar siempre igual, con foto del método. Cuerdas encima |
| Cae demasiado rápido | Cd real menor o masa mayor | Agrandar con la fórmula del ensayo 6 |
| Gira mucho al caer | Paracaídas asimétrico | Cuerdas iguales y giratorio que gire libre |

# **13\. Preguntas del jurado**

Responded con vuestras palabras, en voz alta, cronometrando un minuto. Si no sabéis algo, decidlo y explicad cómo lo averiguaríais: es mejor que inventar. Una buena respuesta da un dato, el porqué y el límite.

## **Misión y ciencia**

| N.º | Pregunta | Respuesta razonada |
| :---- | :---- | :---- |
| 1 | ¿Qué queréis averiguar? | Si el empuje por amperio de un propulsor iónico baja en la misma proporción que la densidad del aire. Es lo que predice el modelo *T* \= *I*·*d*/*μ* |
| 2 | ¿Por qué cambiaría con la densidad? | Porque la movilidad de los iones es inversa a la densidad: con menos moléculas, chocan menos. Si *μ* sube, *d*/*μ* baja |
| 3 | ¿Medís el empuje en vuelo? | No. Es unas 1.800 veces menor que el peso y los movimientos de la caída lo tapan. En vuelo medimos corriente y tensión. El empuje se mide en tierra, en la campana de vacío |
| 4 | Entonces, ¿para qué lo encendéis en vuelo? | Para ver cómo cambian corriente y tensión con la densidad real, demostrar que funciona cayendo y comprobar que no estorba a la radio ni a los sensores |
| 5 | ¿Cuánto cambia la densidad en vuestro vuelo? | Un 0,9-1,0 % en 100 m, un 4,6-4,9 % en 500 m y un 9,0-9,6 % en 1.000 m, saliendo del suelo de Madrid (calc.; depende de la temperatura del día) |
| 6 | ¿Y si os sueltan a 100 m? | Con un 1 % de cambio no se puede comprobar la hipótesis en vuelo. Usamos ciclos cortos, el vuelo sirve como demostración y la hipótesis se responde en la campana |
| 7 | ¿Por qué encender y apagar? | Porque al restar apagado de encendido se elimina lo que cambia despacio, como la temperatura del circuito. Promediar muchos ciclos reduce el ruido |
| 8 | ¿Por qué medís la tensión? | Porque un 1 % menos de tensión baja la corriente un 3-5 % (est.), más que el efecto del aire en un vuelo bajo. Sin medirla confundiríamos las dos cosas |
| 9 | ¿Qué esperáis que haga la corriente al subir? | Que aumente un poco: unos 2 % por cada 1 % menos de densidad (est.). Lo que debe bajar es T/I, no la corriente |
| 10 | ¿Cuánto empuja? | Entre 0,6 y 3 mN (est.), el peso de 0,06 a 0,3 g. Con 30 µA, unos 1,8 mN |
| 11 | ¿Cómo calculáis la altitud? | Con la presión y la fórmula de la atmósfera estándar, tomando como cero la presión del suelo medida justo antes del vuelo |
| 12 | ¿Por qué no con el GPS? | Porque la presión nota cambios de pocos metros y responde más deprisa. El GPS sirve para encontrar el CanSat |
| 13 | ¿Qué limitaciones tiene vuestro experimento? | El modelo es ideal; el viento de la caída cambia el movimiento de los iones; la humedad cambia la movilidad; la balanza puede notar fuerzas eléctricas; y el cambio de densidad en vuelo es pequeño |
| 14 | ¿Y si no se confirma la hipótesis? | Lo contaremos igual, con su incertidumbre, y explicaremos las causas posibles. Hay estudios a baja presión que también encuentran desviaciones del modelo simple |
| 15 | ¿Para qué sirve esto en el espacio? | Directamente para nada: en el vacío no hay aire que empujar. Es una tecnología de propulsión eléctrica para la atmósfera, la misma idea física que los motores iónicos de satélites, que aceleran iones con campos eléctricos |

## **Diseño y técnica**

| N.º | Pregunta | Respuesta razonada |
| :---- | :---- | :---- |
| 16 | ¿Por qué un hilo tan fino? | Cuanto más fino, más intenso el campo a su alrededor. Con 0,1 mm, la corona empezaría hacia 6 kV y el ionizador apenas la mantendría |
| 17 | ¿Por qué el anillo es redondeado? | Una arista concentra el campo y favorece las chispas. El anillo debe recoger los iones sin ionizar él |
| 18 | ¿Por qué 12 mm de separación? | Se decide midiendo la distancia de chispa y sumando un 25 %. Cubre el 9 % menos de rigidez del aire a 1.000 m y deja margen. Se puede regular de 8 a 12 mm: con más no quedarían 20 mm libres sobre el hilo |
| 19 | ¿Por qué un conducto? | Los iones se mueven a unos 117 m/s y el aire de la caída a 9 m/s: un 8 %, como todo el efecto buscado. El conducto lo reduce. Lo comprobamos con un ventilador |
| 20 | ¿Por qué bajasteis de 15-20 kV a 6-8 kV? | Con más tensión no cabían las distancias de seguridad en una lata de 66 mm. Además, un módulo de 12 V da tensión continua y estable |
| 21 | ¿Por qué un elevador de 12 V y no la batería? | Porque la batería baja de 4,2 a 3,6 V durante el uso. El ionizador cambiaría y lo confundiríamos con el efecto del aire |
| 22 | ¿Cómo medís 8.000 V? | Con un divisor de 2 GΩ y 100 kΩ: quedan 0,4 V, que mide el conversor. Un polímetro normal no aguanta y además cargaría el generador |
| 23 | ¿Por qué la referencia de 1,65 V? | El ionizador es negativo y el conversor no admite tensiones bajo 0 V. Medimos la diferencia respecto a 1,65 V |
| 24 | ¿Por qué un ESP32? | Trabaja a 3,3 V como la radio y los sensores, tiene dos núcleos y memoria de sobra. El Arduino Nano tenía poca memoria y trabaja a 5 V |
| 25 | ¿Por qué LoRa? | Mucho alcance con 10 mW y tolera el ruido. A cambio es lenta: 82 ms por trama de 40 bytes |
| 26 | ¿Cómo distinguís vuestras tramas? | Llevan nuestro identificador y un código de control calculado con todos los bytes. Si no coincide, se descartan |
| 27 | ¿Cómo cambiáis de frecuencia? | Con la orden freq por USB, sin recompilar, en las dos radios. El CanSat solo la acepta en ESPERA y se reinicia. Lo probamos en dos frecuencias. Si nos dieran 868 MHz, harían falta otro módulo, recablear, otra antena y emitir solo el 1 % del tiempo |
| 28 | ¿Con cuánta potencia emitís? | 8 dBm en el CanSat y 2 dBm en tierra, porque la Yagi gana unos 5-6 dB. Así no pasamos de 10 mW p.r.a., el límite que hemos encontrado para 433 MHz, que aún debemos confirmar en la nota UN-30 (P11) |
| 29 | ¿Qué pasa si se pierde la radio? | Todo queda en la microSD con 50 medidas por segundo. Por radio solo va un resumen |
| 30 | ¿Cómo calculasteis el paracaídas? | Igualando peso y resistencia del aire: *A* \= 2*mg*/(*ρ*·*C*d·*v*²). Para 350 g y 9 m/s salen 0,088 m², unos 34 cm. El *C*d real sale de la prueba de caída |
| 31 | ¿Cómo demostráis los 50 N? | Colgando 5,1 kg de la unión completa. Está en vídeo |
| 32 | ¿Cuánto dura la batería? | Unas 13 h según el consumo estimado. La prueba de 4 horas lo demuestra. Si cuando os pregunten ya la habéis hecho, dad la tensión final medida |
| 33 | ¿Cuánto pesa y cuánto cuesta? | Dad el dato de la báscula y de la hoja de gastos. Hoy solo hay estimaciones: unos 322 g (calculado; lo probable, 314-333 g) y 395,84 € de lo que vuela, con el 4 % de los precios aún estimados |

## **Seguridad**

| N.º | Pregunta | Respuesta razonada |
| :---- | :---- | :---- |
| 34 | ¿Es peligrosa la alta tensión? | La corriente es muy baja, pero una descarga duele y puede causar un movimiento brusco. Por eso: generador cerrado, tapón de armado, dos transistores, descarga antes de tocar y pruebas siempre con el mentor |
| 35 | ¿Qué impide que se encienda en la mano? | Sin tapón no hay corriente. Con tapón, hacen falta las dos órdenes, estar cayendo a más de 3 m/s y a más de 30 m, y que todo esté bien. Las resistencias de las puertas lo mantienen apagado al arrancar |
| 36 | ¿Y si el programa se cuelga? | Si la tarea de control se para 200 ms, un temporizador aparte apaga los dos transistores. Si se bloquea más, el vigilante reinicia la placa y el propulsor ya no se vuelve a encender en ese vuelo |
| 37 | ¿Por qué cortáis el positivo y no la masa? | Si cortáramos la masa, un contacto accidental con masa se saltaría los dos transistores. Así, ese contacto no enciende nada |
| 38 | ¿Y el ozono? | Se produce poco, pero irrita. Pruebas cortas y con ventilación. El límite laboral en España es de 0,05 a 0,1 partes por millón |
| 39 | ¿Por qué una 18650 si prohíben las LiPo? | Las bases prohíben las LiPo, de bolsa blanda. La 18650 tiene cuerpo metálico, y la usamos con protección y fusibles rearmables. Llevamos su ficha de seguridad |
| 40 | ¿Qué hacéis si la organización no permite la alta tensión? | Volar sin tapón. No hay que rediseñar nada y el experimento principal es en tierra |

## **Equipo y proceso**

| N.º | Pregunta | Respuesta razonada |
| :---- | :---- | :---- |
| 41 | ¿Qué parte hiciste tú? | Contestad en primera persona, con un ejemplo concreto: «Yo calculé y cosí el paracaídas; la primera versión caía a 11 m/s y la agrandé a…» |
| 42 | ¿Qué hizo vuestro mentor? | Orientar, revisar la seguridad y estar en las pruebas de alta tensión. Decid también qué ayudas externas habéis tenido y para qué |
| 43 | ¿Qué cambiasteis desde el PDR y por qué? | Tensión, generador, conducto, medida de la tensión, campana de vacío y balanza. Cada cambio tiene un motivo medido o calculado |
| 44 | ¿Cuál fue el mayor problema? | Uno real, con síntoma, causa, solución y qué aprendisteis. Preparad dos |
| 45 | ¿Cómo os organizáis? | Reparto con responsable y suplente, lista de tareas con fecha y criterio de terminado, reunión semanal y diario de pruebas |
| 46 | ¿Qué difusión habéis hecho? | Acciones, público, alcance y pruebas, también lo que no funcionó |

# **14\. Organización**

## **Papeles**

Cada área tiene un responsable, que responde de que se haga, y un suplente, que sabe explicarla. El reparto de responsables es el del PDR. Los suplentes son una propuesta.

| Quién | Responde de | Suplente | Evidencias que guarda |
| :---- | :---- | :---- | :---- |
| Ricardo | Diseño 3D, integración, masa y volumen | Jorge | Modelos de Onshape, fotos y pesadas |
| Jorge | Paracaídas y unión, apoyo en 3D | Ricardo | Vídeos de caída y de 50 N |
| Mikel | Programa, estación de tierra y datos | Pablo | Versiones, registros y CSV |
| Agustín | Física del propulsor, hipótesis, ensayos y calidad de datos | Ricardo | Diario de alta tensión y tablas |
| Pablo | Misión primaria, presupuesto y documentos | Mikel | Hoja de gastos y CDR |
| Jaime | Difusión, patrocinio y vídeo | Jorge | Publicaciones, alcance y correos |

## **Calendario**

La lista de tareas al día está en [CanSat: lista de tareas](https://docs.google.com/document/d/1zFc1v1KwPb0g9H2E07mw9IE9D5MyVGjt6WOUD4dOjPU/edit). Aquí solo van los hitos.

| Fecha | Hito |
| :---- | :---- |
| Antes de Navidad | Consultas por escrito sobre la alta tensión y el lanzamiento (P1, P10, P12). Campana de vacío localizada |
| 8 de enero | Todo pedido. Balanza de 0,001 g disponible |
| 15 de enero | Respuesta de la organización, o fecha en que la darán |
| 20 de enero | Se sabe si el ionizador sirve (P2 y P4) |
| 31 de enero | Módulos probados uno a uno. Separación fijada. Encaje virtual en Onshape |
| 28 de febrero | CanSat completo y empuje medido en la campana |
| Marzo | Autonomía, alcance, 20 g, ensayo general y CDR |
| Marzo-abril | Lanzamiento autonómico, en fecha pendiente |
| 30 de abril, 23:59 | PLR, si se pasa a la final |

## **Compras**

> 1. Primero lo que puede obligar a cambiar el diseño: dos ionizadores, elevador de 12 V, ADS1115 y resistencias de alta tensión.  
> 2. Antes de pagar, comprobad modelo exacto, tensión, medidas, plazo y devolución. Ojo con BMP280 en vez de BME280 y con radios de 868 MHz en vez de 433\.  
> 3. Comprad repuestos de lo barato y frágil: hilo, ESP32, radio y sensor.  
> 4. Al recibir: foto, peso apuntado en masa.csv, precio real con enlace o factura, y prueba básica en la primera semana.

## **Dinero**

Hay tres cuentas distintas y no hay que mezclarlas:

| Cuenta | Qué incluye | Límite |
| :---- | :---- | :---- |
| Lo que vuela (R14) | Todo lo que va dentro, a precio de mercado, aunque sea regalado | 500 € |
| Proyecto | Además: estación de tierra, repuestos, balanza, cargador, PLA de pruebas y herramientas | El que tenga el equipo |
| Viajes | Desplazamiento a la fase autonómica y, si se gana, a Granada. ESERO paga alojamiento y comida en la final, no el viaje | Por estimar |

Hoja de gastos con columnas: fecha, pieza, cantidad, precio, enlace o factura, ¿vuela?, ¿donado?, persona que pagó y si se ha devuelto.

## **Patrocinio y difusión**

Las bases valoran la estrategia, no la cantidad conseguida. Este bloque vale el 10 % de la nota.

> * **Plan:** público, mensaje, canal y frecuencia. Por ejemplo: alumnos de ESO, el viento iónico, charla en febrero.  
> * **Patrocinio:** carta corta con qué es el proyecto, qué necesitáis, cuánto cuesta y qué ofrecéis: logo en el CanSat, el CDR y las redes. Guardad todas las respuestas.  
> * **Redes:** publicación semanal con algo aprendido y no solo fotos. Pedid permiso antes de publicar caras. Revisad que no se vean datos personales.  
> * **Charla y demostración:** la del viento iónico, siempre con el mentor y con el protocolo de alta tensión.  
> * **Medir:** seguidores, visualizaciones, asistentes, apariciones en medios y dinero o material conseguido.

## **Diario y reuniones**

**Diario de pruebas**, compartido: fecha, autor, objetivo, montaje, datos, foto, resultado y decisión. Es la evidencia principal de que el trabajo es vuestro.

**Reunión semanal** de 20 minutos: qué se hizo, qué bloquea y qué toca. Se revisa la lista de tareas y se escribe un acta de tres líneas.

**El CDR** lo coordina Pablo y lo escriben todos, cada uno su parte. Una semana antes del plazo, otro compañero relee cada sección.

# **15\. Qué queda pendiente**

## **Pruebas y consultas P1 a P12**

| ID | Qué falta | Cómo se resuelve | Límite |
| :---- | :---- | :---- | :---- |
| P1 | Permiso para volar con alta tensión | Consulta por escrito del mentor. Plan B: volar sin tapón | **15-01-2027** |
| P2 | Tensión real y estabilidad del ionizador | Ensayo 1, a 9, 10, 11 y 12 V. Sirve si llega a 6 kV con carga y varía menos del 2 %. Medir también su corriente de entrada: si pasa de 0,1 A, revisar F2 y el elevador | 20-01-2027 |
| P3 | Separación definitiva del hilo | Ensayo 2: chispa más un 25 %, entre 8 y 12 mm. Si sale más, otra base con el anillo a 6 mm | 31-01-2027 |
| P4 | Polaridad y masa del ionizador | Comprobar si el negativo de entrada es también el retorno de alta tensión | 20-01-2027 |
| P5 | Influencia del viento y del conducto | Ensayo 5, con un ventilador a 9 m/s | 28-02-2027 |
| P6 | Empuje frente a densidad | Ensayo 4, en la campana, desde la presión del día (930-950 hPa en Madrid) hasta unos 800 hPa. **El intervalo exacto lo decide el equipo.** Antes, confirmar que la campana existe y que cabe todo | 28-02-2027 |
| P7 | Interferencias | Ensayo 5, propulsor encendido frente a apagado | 28-02-2027 |
| P8 | Que todo quepa en la lata | Montaje virtual en Onshape con las medidas reales | 31-01-2027 |
| P9 | Autonomía y masa reales | Ensayo 9\. Pesar cada pieza al recibirla y recortar si el conjunto pasa de 340 g | 28-02-2027 |
| P10 | Frecuencia asignada | La comunica la organización. Preguntar también la banda | Antes del vuelo |
| P11 | Límite legal en 433 MHz | Leer el texto vigente de la nota UN-30 del CNAF (y la UN-115). La versión que hemos encontrado (Orden TDF/732/2026, BOE del 17-07-2026) da 10 mW de potencia radiada aparente con un 10 % de ocupación. Mientras tanto, 8 dBm en el CanSat y 2 dBm en tierra. Debe confirmarlo el equipo | 31-01-2027 |
| P12 | Medio y altura del vuelo autonómico, y velocidad de bajada si es un dron | Preguntar junto con P1. Por debajo de unos 250 m, perfil bajo | **15-01-2027** |

## **Qué existe ya y qué no**

Desde la primera versión de este manual se han terminado los esquemas, los programas y la guía de montaje. Que algo exista no quiere decir que esté probado:

| Parte | Estado | Qué falta |
| :---- | :---- | :---- |
| Esquemas en KiCad (hardware/cansat.pdf y tierra.pdf) | Hechos. Sin errores en la comprobación eléctrica de KiCad | Montarlos y probarlos con piezas reales |
| Tabla de pines | Hecha, generada del esquema | Comprobar los nombres impresos en vuestra placa |
| Programa de vuelo y receptor | Escritos. Compilan y pasan las pruebas en el ordenador | Probarlos en la placa (apartado 7\) |
| Programas de prueba 01 a 09 | Escritos y compilan | Usarlos con las piezas reales |
| Programas del portátil | Escritos, con tests y simulador | Probarlos con el receptor real |
| Guía de montaje | Hecha ([enlace](https://docs.google.com/document/d/12dXXRpoJmgWVBdLTncR_B8_fUwuxU8_hQXnVXbVaIic/edit)) | Su apéndice B lista lo que falta: ver abajo |
| Lista de materiales | Hecha: 395,84 € lo que vuela | Precios reales: 16,00 € (4 %) son estimados |
| Masa | Calculada: 322,0 g; cambiará al pesar | Pesar cada pieza (P9) |

## **Lo que sigue pendiente**

| Pendiente | Por qué importa |
| :---- | :---- |
| Las 8 piezas impresas en 3D | Diseñadas; ninguna impresa todavía |
| Medidas reales de los módulos (P13) | Las PCB se han dibujado con medidas de fabricantes; hay que medir antes de pedirlas |
| Ficha del generador | El vendedor no da tamaño, corriente ni si la tensión es continua. Pedidla antes de comprar |
| Hojas de datos del fabricante del GPS BN-220 (Beitian) y de la celda 30Q (Samsung SDI) | Solo hay fichas de vendedores o de terceros. Pedidlas al comprar |
| Piezas que no se han encontrado | Tubo de aluminio de 4 mm, varilla M3 de nailon y cable de 15 kV de venta suelta. Si cambian, cambia el diseño del propulsor |
| Unión del hilo de nicrom con el cable de alta tensión | Está en el apéndice B de la guía de montaje |
| Centro de masas real | Decide dónde va el lastre, si hace falta |
| Ajuste de la Yagi | Las medidas son de partida (est.) |
| Protocolo de alta tensión firmado | Base en el apartado 9 y en docs/montaje-y-pruebas.md |

## **Decisiones que debe tomar el equipo**

> * Intervalo de presiones de la campana. La especificación propone ir de la presión del día a unos 800 hPa.  
> * Qué recortar si el peso pasa de 340 g: celda 18500 o paredes altas de la caja. Las varillas ya no se pueden quitar: sujetan el paracaídas.  
> * Fecha de pedido de las PCB, después de medir (como muy tarde, el 14 de enero).  
> * Método del ensayo de 20 g.  
> * Suplentes de cada papel.  
> * Fecha interna de cierre del CDR, cuando se sepa la oficial.

# **16\. Glosario y fuentes**

## **Glosario**

| Término | Significado |
| :---- | :---- |
| ADS1115 | Conversor analógico-digital de 16 bits: convierte tensiones en números |
| Alta tensión | Aquí, los miles de voltios del propulsor |
| Anillo colector | Electrodo a masa que recoge los iones |
| Apantallado | Lámina conductora unida a masa que recoge campos eléctricos y reduce el ruido |
| Atmósfera estándar (ISA) | Modelo de referencia: 1.013,25 hPa y 15 °C al nivel del mar, y 6,5 °C menos por kilómetro |
| Baudio | Símbolo por segundo en una comunicación serie. Aquí equivale a bit por segundo |
| Banderas | Bits de una trama que indican sí o no |
| CDR | Revisión crítica del diseño, de 20 páginas como máximo |
| Ciclo de trabajo | Fracción del tiempo que una radio está emitiendo |
| Coeficiente de arrastre (Cd) | Número que dice cuánto frena el aire una forma |
| Compilar | Traducir el código a instrucciones del microcontrolador |
| Condensador | Componente que guarda carga eléctrica |
| CRC | Código de control calculado con los datos. Detecta si una trama llega dañada |
| CSV | Archivo de texto con datos en columnas separadas por comas |
| dBm | Potencia en escala logarítmica respecto a 1 mW. 0 dBm \= 1 mW, 10 dBm \= 10 mW |
| Densidad (ρ) | Masa por unidad de volumen, en kg/m³ |
| Desviación típica | Cuánto se separan los datos de su media |
| Divisor de tensión | Resistencias en serie que reducen una tensión de forma proporcional |
| Efecto corona | Ionización del aire alrededor de un conductor fino, sin que salte una chispa completa |
| EHD | Electrohidrodinámico: movimiento de un fluido causado por fuerzas eléctricas |
| Elevador | Circuito que sube una tensión continua |
| Empuje (T) | Fuerza que produce el propulsor, en newtons |
| ESP32 | Microcontrolador de dos núcleos a 3,3 V, con radio Wi-Fi y Bluetooth que no usamos |
| Estación de tierra | Receptor, antena y portátil que reciben y guardan los datos |
| Evidencia | Prueba guardada (foto, vídeo, tabla) de que se cumple un requisito |
| Fondo de escala | Tensión máxima que mide un conversor en un ajuste |
| Fusible rearmable | Componente que corta si pasa demasiada corriente y vuelve a conducir al enfriarse |
| GPIO | Pin de uso general del microcontrolador |
| hPa | Hectopascal: 100 Pa. La presión normal al nivel del mar es 1.013,25 hPa |
| I2C | Conexión de dos cables compartidos, con una dirección para cada pieza |
| Incertidumbre | Intervalo en el que razonablemente está el valor verdadero |
| Ion | Átomo o molécula con carga eléctrica |
| Ionizador | Módulo comercial que convierte 12 V en alta tensión negativa |
| Hombre muerto | Temporizador aparte que apaga el propulsor si la tarea de control deja de dar señales 200 ms. Reacciona antes que el vigilante |
| Lastre | Masa añadida para llegar a 300 g |
| LiPo | Batería de polímero de litio en bolsa blanda. Prohibida en el concurso |
| LoRa | Técnica de radio de largo alcance y poca velocidad, con barridos de frecuencia |
| Masa | En electrónica, el punto de referencia de 0 V. En física, la cantidad de materia |
| Microcontrolador | Ordenador pequeño en un chip que repite un programa |
| MOSFET | Transistor que funciona como interruptor controlado por tensión |
| Movilidad (μ) | Velocidad de un ion por cada V/m de campo, en m²/(V·s) |
| NaN | «No es un número». Marca un dato que falta |
| NMEA | Formato de texto estándar de los GPS |
| Ozono | Gas de tres átomos de oxígeno. Irrita ojos y pulmones |
| Paso (LSB) | El cambio más pequeño que distingue un conversor |
| PDR | Revisión preliminar del diseño |
| Perfil bajo | Ajustes del programa para sueltas de menos de unos 250 m |
| PLA | Plástico de impresión 3D. Se ablanda con el calor |
| PLR | Informe previo al lanzamiento, para la final nacional |
| p.r.a. | Potencia radiada aparente: la que habría que dar a una antena dipolo para radiar lo mismo |
| Ripstop | Tela con hilos de refuerzo que no deja crecer un roto |
| RSSI | Potencia de la señal recibida, en dBm |
| Ruido | Variación al azar de una medida |
| SDS | Ficha de datos de seguridad de un material |
| SNR | Relación señal/ruido, en dB |
| SPI | Conexión rápida con reloj, dos líneas de datos y una de selección |
| Tapón de armado | Conector que, puesto, permite alimentar el generador |
| Team Leader | Adulto responsable del equipo |
| Trama | Paquete de datos enviado por radio |
| UART | Conexión serie con un cable para enviar y otro para recibir |
| Velocidad límite | Velocidad a la que el freno del aire iguala al peso |
| Vigilante (watchdog) | Temporizador que reinicia la placa si el programa se bloquea |
| Viento iónico | Corriente de aire producida por los iones al chocar con moléculas neutras |
| Yagi | Antena direccional con un elemento activo, un reflector y directores |

## **Fuentes**

### **Concurso y proyecto**

> * ESERO Spain. [Bases del desafío CanSat 2026-2027](https://esero.es/wp-content/uploads/2026/09/bases-del-desafio-cansat-2026-2027.pdf) y [página del desafío](https://esero.es/desafios/cansat/).  
> * Especificación del diseño, versión 4: docs/especificacion.md. Esquemas: hardware/cansat.pdf y hardware/tierra.pdf. Código: firmware/ y ground-station/. Masas: hardware/masa.csv. Precios: hardware/lista-de-materiales.md. Pines: docs/tabla-de-pines.md.  
> * Proyecto. [Guía de montaje](https://docs.google.com/document/d/12dXXRpoJmgWVBdLTncR_B8_fUwuxU8_hQXnVXbVaIic/edit) (original en docs/guia-de-montaje.md), docs/montaje-y-pruebas.md (pruebas, calibración y seguridad de alta tensión), docs/instalacion.md (herramientas, compilar y cargar) y docs/consumo.md (consumo y autonomía, est.).  
> * Equipo. [CanSat: lista de tareas](https://docs.google.com/document/d/1zFc1v1KwPb0g9H2E07mw9IE9D5MyVGjt6WOUD4dOjPU/edit) y [Qué hace cada componente y cómo funciona](https://docs.google.com/document/d/1C8ZDFClbnVQ28v1eB97M27T-HRyXP_D2JHT6byU09tw/edit).

### **Física del propulsor**

> * K. Masuyama (2012). [Performance Characterization of Electrohydrodynamic Propulsion Devices](https://dspace.mit.edu/handle/1721.1/77114). Tesis de máster, MIT. Fórmulas *F* \= *I*·*d*/*μ*, de Peek y de la corriente de corona, y movilidad de 2·10−4 m²/(V·s).  
> * K. Masuyama y S. Barrett (2013). On the performance of electrohydrodynamic propulsion. Proc. R. Soc. A. [doi:10.1098/rspa.2012.0623](https://doi.org/10.1098/rspa.2012.0623).  
> * H. Xu y otros (2018). Flight of an aeroplane with solid-state propulsion. Nature 563\. [doi:10.1038/s41586-018-0707-9](https://doi.org/10.1038/s41586-018-0707-9).  
> * J. Wilson, H. Perkins y W. Thompson (2009). [An Investigation of Ionic Wind Propulsion](https://ntrs.nasa.gov/citations/20100000021). NASA/TM-2009-215822. Recoge que el empuje baja al bajar la densidad.  
> * Quan y otros (2023). Fuerza EHD a presión reducida. Chinese Physics B 32\. [doi:10.1088/1674-1056/acac11](https://doi.org/10.1088/1674-1056/acac11).

### **Atmósfera, paracaídas y medida**

> * NASA. [NASA/TP-2022-0000355](https://ntrs.nasa.gov/citations/20230003601), apéndice con la atmósfera estándar.  
> * NASA. [TN D-6423](https://ntrs.nasa.gov/citations/19710023919): coeficiente de arrastre de paracaídas planos, de 0,78 a 0,81.  
> * Centro Español de Metrología. [Guía para la expresión de la incertidumbre de medida](https://www.cem.es/sites/default/files/gum20digital1202010_0.pdf).

### **Hojas de datos**

> * Espressif. [ESP32](https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf), [guía de ESP32-DevKitC](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html) y [Arduino para ESP32](https://docs.espressif.com/projects/arduino-esp32/en/latest/).  
> * Bosch Sensortec. [BME280](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bme280-ds002.pdf): presión ±1 hPa absoluta y ±0,12 hPa relativa; temperatura ±0,5 °C; humedad ±3 %.  
> * Texas Instruments. [ADS1115](https://www.ti.com/lit/ds/symlink/ads1115.pdf): 16 bits, hasta 860 medidas por segundo, entradas entre 0 V y la alimentación.  
> * Ai-Thinker. [Ra-02](https://aithinker-static.oss-cn-shenzhen.aliyuncs.com/docs/Public%20Document%20Center/LoRa/lora/Specification/Ra-02_V1.1%20Specification-20171219.pdf): 410-525 MHz y sensibilidad de −125 dBm a 433 MHz con SF7. Semtech: [SX1278](https://www.semtech.com/products/wireless-rf/lora-connect/sx1278).  
> * Infineon. [IRFU9024N](https://www.infineon.com/dgdl/irfr9024npbf.pdf?fileId=5546d462533600a4015356311b8f2126): canal P, −55 V, 11 A, puerta hasta ±20 V.  
> * Pololu. [U3V16F5](https://www.pololu.com/product/4941), elevador a 5 V de 0,4 g.  
> * Pololu. [U3V16F12](https://www.pololu.com/product/4945), elevador a 12 V fijos. El MT3608 queda solo para el ensayo P2.  
> * Samsung INR18650-30Q: [ficha provisional publicada por terceros](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/196/samsung_5F00_30q_5F00_data_5F00_sheet.pdf). 3 Ah, 3,6 V nominales, carga a 4,2 V y corte a 2,5 V. **Falta la hoja de datos del fabricante** (Samsung SDI): pedidla a la tienda.  
> * GPS BN-220: **falta la hoja de datos del fabricante** (Beitian); pedidla al comprar. Datos de [un distribuidor](https://makerselectronics.com/product/bn-220-gps-module): 22 × 20 × 6 mm, 5,3 g, NMEA a 9.600 baudios.

### **Programas y librerías**

> * [RadioLib](https://github.com/jgromes/RadioLib), [Adafruit BME280](https://github.com/adafruit/Adafruit_BME280_Library), [TinyGPSPlus](https://github.com/mikalhart/TinyGPSPlus), [arduino-cli](https://arduino.github.io/arduino-cli/), [KiCad](https://www.kicad.org/) y [Onshape para educación](https://www.onshape.com/en/education/).

### **Seguridad y normativa**

> * INSST. [Límites de exposición profesional del ozono](https://www.insst.es/documentacion/material-normativo/limites-de-exposicion-profesional-lep/ozono-trabajo-ligero): 0,05 ppm en trabajo pesado, 0,08 en moderado y 0,1 en ligero.  
> * INSST. [NTP 400, Corriente eléctrica: efectos al atravesar el organismo humano](https://www.insst.es/InshtWeb/Contenidos/Documentacion/FichasTecnicas/NTP/Ficheros/301a400/ntp_400.pdf).  
> * CPSC (EE. UU.). [Aviso sobre celdas 18650 sueltas](https://www.cpsc.gov/Newsroom/News-Releases/2021/CPSC-Issues-Consumer-Safety-Warning-Serious-Injury-or-Death-Can-Occur-if-Lithium-Ion-Battery-Cells-Are-Separated-from-Battery-Packs-and-Used-to-Power-Devices).  
> * BOE. [Orden TDF/732/2026, Cuadro Nacional de Atribución de Frecuencias](https://www.boe.es/buscar/act.php?id=BOE-A-2026-15661), nota UN-30.

Manual preparado con ayuda de herramientas de inteligencia artificial y revisado frente a las bases y la especificación. Las cuentas se pueden repetir con docs/manual/cuentas.py.
