# CanSat: guía del producto mínimo viable

Newton_CanSat, IES Isaac Newton (Madrid). 24 de diciembre de 2026. Hoy no hay nada comprado, montado ni ensayado, que sepamos.

## 1. Lo importante en dos minutos

**Meta:** tener el **26 de febrero de 2027** un CanSat que se pueda lanzar y defender, **sin alta tensión**. El propulsor va después y en paralelo. Si algo falla con él, seguimos teniendo CanSat.

| Nivel | Qué hace | Fecha propuesta |
|---|---|---|
| **1. En la mesa** | El ESP32 mide presión y temperatura y las manda por radio una vez por segundo. El portátil las guarda. | 15 de enero |
| **2. MÍNIMO VIABLE** | Lo mismo a batería, con microSD, dentro del cuerpo impreso, con paracaídas, entre 300 y 350 g y con los ensayos obligatorios hechos. Propulsor desconectado, **sin tapón de armado**. | Montado: 12 de febrero<br>Ensayado: 26 de febrero |
| **3. Propulsor** | Medido en tierra con el mentor. En vuelo, solo con permiso escrito de la organización. | Desde febrero, sin frenar el nivel 2 |

**La misión secundaria no se puede dejar fuera.** Las bases piden un CanSat «capaz de realizar dos misiones». Proponemos una versión mínima que no necesita comprar nada: medir **cómo cambia la densidad del aire durante la caída** con el mismo BME280. Es la variable de nuestra pregunta sobre el propulsor (apartado 2).

### Qué hace cada uno esta semana

| Quién | Primera tarea | Está hecha cuando |
|---|---|---|
| Pablo | Inventario del taller y pedido de la compra mínima (apartado 4) | El pedido está hecho y apuntado |
| Agustín, con el mentor | Preguntar por escrito a la organización (lista en el apartado 7) | La consulta está enviada y guardada |
| Mikel | Preparar los portátiles y cargar el programa en el ESP32 que ya tenemos (paso 1) | La placa contesta a `estado` |
| Ricardo | Medir las piezas con Jorge para las PCB e imprimir la prueba de carril | En la prueba entra una broca de 1,2 mm y no una de 1,6 |
| Jorge | Patrón de papel del paracaídas de 33 cm | El patrón está cortado y medido |
| Jaime | Grabar el proceso y preparar la petición a la AMPA | Hay fotos fechadas y un texto listo |

> **Tres reglas.** (1) En los niveles 1 y 2 el generador **no se conecta** y el tapón **no se pone**. (2) La radio nunca se enciende sin antena. (3) Un paso está terminado cuando cumple su «funciona si» y hay foto o archivo que lo demuestra.

Las fechas de esta guía son **propuestas nuestras**, no oficiales. Los tiempos son **estimaciones** de trabajo en el taller, sin contar esperas. Si los paquetes llegan tarde, todo se mueve los mismos días.

## 2. Qué piden las bases

Fuente: [bases 2026-2027](https://esero.es/wp-content/uploads/2026/09/bases-del-desafio-cansat-2026-2027.pdf), apartados 3, 4, 6 y 7. Sin pasar la inspección no se vuela.

| Requisito | Cómo lo cumple el nivel 2 | Prueba que guardamos |
|---|---|---|
| R1. 115 × 66 mm; hasta 45 mm más solo en altura | Cuerpo de 66 × 115 mm (diseño) | Foto con calibre |
| R2. 300-350 g con paracaídas | Lastre fijo hasta unos 310-325 g | Foto en la balanza |
| R3. Sin LiPo ni materiales peligrosos | Celda 18650 de ion-litio con placa de protección. Alta tensión desconectada | Ficha de la celda |
| R4. 4 h encendido, batería accesible | Unas 12-13 h (calculado); celda en contactos, sin soldar | Tabla de 4 h y vídeo del cambio |
| R5 y R11. Interruptor general y de radio | S1 y S2 en la tapa superior | Vídeo de los dos |
| R6, R7 y R8. Paracaídas; unión de 50 N; 8-12 m/s (recomendado) | 33 cm de diámetro para unos 9 m/s (calculado) | Vídeo con 5,1 kg y de la caída |
| R9. Aguantar 20 g | Placas en carriles con silicona; lo demás, atornillado o embridado | Informe del ensayo |
| R10 y R12. Frecuencia modificable; datos identificables | `freq 433.900` por USB; cada trama lleva nuestro identificador | Captura con dos frecuencias |
| R14. Hasta 500 € lo que vuela | 395,84 € el CanSat completo; el mínimo cuesta menos | Hoja de gastos |
| R15. Preparación rápida | Lista de comprobación | Tiempo del ensayo general |

R13 (GPS o zumbador para encontrarlo) es una **recomendación**. El zumbador la cubre, así que el GPS puede esperar.

### La versión mínima de la misión secundaria

Las bases no fijan un tamaño mínimo. Piden que tenga objetivos claros, que expliquemos qué esperamos y **cómo evaluaremos los resultados**, y que justifiquemos su valor. Presentar solo «el propulsor no se ha encendido» no cumple eso.

- **Pregunta:** ¿cuánto baja la densidad del aire al subir y qué cambio de empuje predice eso en un propulsor iónico?
- **En vuelo:** el BME280 da presión, temperatura y humedad. Se calcula la densidad, ρ ≈ p / (287 · T), con T en kelvin. El programa ya graba y emite los tres datos.
- **Qué esperamos (calculado, suelo a 15 °C):** ρ baja un 1,0 % a 100 m, un 4,7 % a 500 m y un 9,3 % a 1.000 m.
- **¿Se puede medir?** Con ±1 hPa y ±1 °C (tolerancias habituales del BME280), el error es √((1/940)² + (1/288)²) = 0,0036, un 0,36 %. A 500 m se ve bien. A 100 m, el cambio es solo unas tres veces el error.
- **En tierra:** el propulsor en la mesa (nivel 3) da el empuje. Si no llega a tiempo, se presenta como diseño y predicción, **sin decir que se ha comprobado**.

Falta un programa corto que dibuje densidad frente a altura: `analisis.py` solo la calcula en los ciclos del propulsor. Lo escribe Mikel y Agustín comprueba la cuenta a mano. La fórmula está en `densidad_kgm3`. **[PENDIENTE: que el equipo y el mentor aprueben esta versión y que la organización confirme que la acepta, porque el PDR contaba con el propulsor en vuelo].**

Para presentar no hace falta que esté terminado: según las bases, al entregar la CDR (20 páginas como máximo) **no es necesario que el CanSat esté completo**, pero sí que el proyecto esté avanzado y sea viable.

## 3. Qué hace el programa si falta una pieza

Leído en `firmware/cansat` y comprobado en el ordenador en lo que es lógica (seguros, tramas y filas). **No está probado con una placa real.**

| Falta | Qué ocurre | Qué hacéis |
|---|---|---|
| **GPS** | Todo funciona. La posición sale 0, 0 y 0 satélites. **No avisa**: el pitido de «todo bien» suena igual. | Nada |
| **ADS1115** | Mide, emite y graba. Corriente y tensión salen vacías. El propulsor no puede encenderse. Al arrancar da **siempre tres pitidos** y el LED va rápido. | Mejor ponerlo (5,27 €): si no, el aviso de fallo suena siempre y no se nota un fallo de verdad |
| **ADS1115 puesto, con la entrada A2 al aire** | Una entrada suelta puede marcar cualquier cosa. Si el programa entiende más de 2 V, cree que hay un transistor averiado y **pita sin parar**. | Unir A2 a GND con R17 (22 kΩ). Ignorar las columnas de corriente y tensión |
| **Generador** | No cambia nada: sin tapón, el programa nunca da la orden de encender. | No poner el tapón. Con tapón y sin generador lo intenta 5 veces y se bloquea |
| **microSD** | Emite por radio con normalidad. Lo intenta cada 5 s. Esos datos **no quedan en el CanSat**. Tres pitidos. | Sirve en el nivel 1, no en el 2 |
| **BME280** | Emite tramas vacías. No hay altura, así que tampoco cambia de estado. **No hay misión primaria.** | Arreglarlo antes de seguir |
| **Interruptor S2** | La radio **no emite** si GPIO27 no está unido a GND, aunque suene el pitido de «todo bien». | En la mesa, un cable de GPIO27 a GND |
| **Divisor del tapón** | GPIO39 queda al aire y puede «ver» un tapón que no existe. | En la mesa, GPIO39 a GND. En la placa, soldar R5, R6 y C6 |

Otra cosa útil: en ESPERA graba 5 filas por segundo. Las 50 por segundo empiezan al subir de 50 m (25 m con `perfil bajo`). Por eso, en una prueba de caída desde un edificio la velocidad se mide **con vídeo**.

## 4. Qué comprar

Precios con IVA y **sin envíos**, de la [lista de materiales](https://github.com/ricardomodelarte-prog/CanSat/blob/master/hardware/lista-de-materiales.md) del 24 de diciembre. Antes de pedir, mirad qué hay en el taller.

| Compra mínima | Piezas (referencia) | Precio |
|---|---|---|
| **A. Nivel 1.** Pedir ya | 2 radios Ra-02 con adaptador (paquete T-U2: la de tierra y otra para la mesa) 21,38 · ESP32 de tierra (T-U1) 7,42 · BME280 (U6) 6,00 · ADS1115 (U7) 5,27 · cable, también para las antenas 15,45 · tiras de pines 2,62 · estaño 16,29 | **74,43 €** |
| **B. Electrónica del nivel 2** | 2 celdas 18650 (BT1 y repuesto) 16,88 · protección (U1) 10,36 · contactos 12,49 · elevador de 5 V (U2) 14,25 · fusible (F1) 0,62 · lector (U8) 3,90 y tarjeta microSD 8,08 · interruptores (S1, S2) 3,00 · zumbador (BZ1) 1,37 · dos PCB 7,25 · radio suelta y latiguillo 15,07 · cable de 30 AWG 5,10 · resistencias, condensadores, diodos, LED y transistores 10,31 | **108,68 €** |
| **C. Estructura y paracaídas** | PLA 13,99 · tornillería M3 24,99 · varilla de acero 1,06 · tuercas de ojo y terminales 3,16 · pegamento, barniz y bridas 10,87 · silicona 5,39 · fijador 10,99 · tela 13,99 · cuerda 7,99 · giratorio 11,99 · mosquetón 11,94 | **116,36 €** |
| **D. Taller** | Cargador de 18650 22,95 · balanza de 500 g 8,65 · consumibles 12,00 (est.) | **43,60 €** |
| **Total mínimo** | Si el instituto ya tiene estaño, PLA, tornillos, pegamento, cargador, balanza y consumibles, baja 109,74 € y queda en **233,33 €** | **343,07 €** |

| Puede esperar | Por qué | Precio |
|---|---|---|
| GPS BN-220 (U9) | Recomendado, no obligatorio. Lo vende UpgradeRC | 31,99 € |
| Antena Yagi y conectores | Sobra señal sin ella: 85 dB de pérdida a 1 km en línea recta dejan unos −77 dBm, y la radio oye hasta unos −123 dBm (calculado). En tierra vale otro hilo de 165 mm | 19,59 € |
| Propulsor y su medida (U3, U10 y repuesto, R20, R23, R24, R30-R35, D7, F2, hilo, anillo, cables, conector J2, varilla de descarga), más 24,13 € de repuestos y el MT3608 del taller | Nivel 3 | 153,61 € |
| Balanza de 0,001 g | Pedirla prestada en Química | 390,00 € |
| **Total que espera** | Con la compra mínima suman los 938,26 € de la lista | **595,19 €** |

**Cuidado con los envíos.** U2 se compra en Opencircuit (Países Bajos). U8, F1, la radio suelta y el latiguillo, en DigiKey, en un solo pedido. **No están en la lista** la placa de pruebas (protoboard), los cables para ella y el cable USB: pedidlos en el taller.

## 5. Los pasos, en orden

Los programas de prueba están en `firmware/tests/`; cómo cargarlos, en [instalación](https://github.com/ricardomodelarte-prog/CanSat/blob/master/docs/instalacion.md). Los ensayos del paso 8 tienen su ficha en «CanSat: fichas de ensayo».

### Paso 1. Preparar los portátiles y la placa que ya tenemos

| **Quién, tiempo, piezas** | Mikel y Pablo · 3 h (est.) · ESP32 (U4) y cable USB, 0 € |
|---|---|
| **Qué hacer** | `tools/preparar.py`, después `tools/comprobar.py` y `ground-station/recepcion.py --simular`. Cargar `firmware/cansat` en el ESP32 solo, con GPIO27 y GPIO39 a GND. Escribir `estado` |
| **Funciona si** | `comprobar.py` acaba con 0 FALLO y la placa contesta. Dirá FALLO en todos los módulos: es lo correcto, no hay ninguno |
| **Si falla** | Cable USB solo de carga, falta el driver o carpeta con ruta larga. «Connecting...»: mantener pulsado BOOT |

### Paso 2. El sensor en la mesa

| **Quién, tiempo, piezas** | Pablo, con Mikel · 2 h (est.) · U4, U6 y U7: 11,27 € |
|---|---|
| **Qué hacer** | Cablear según `docs/tabla-de-pines.md`: SDA a GPIO21, SCL a GPIO22, 3,3 V y GND. En el BME280, SDO a GND y CSB a 3,3 V. En el ADS1115, A2 a GND. Pasar `01_i2c` y `02_bme280` |
| **Funciona si** | Salen 0x76 y 0x48, hay humedad y al subir el sensor 2 m la altura sube 2 ± 1 m |
| **Si falla** | Sale 0x77: SDO no está a GND. No hay humedad: es un BMP280, hay que devolverlo |

### Paso 3. La radio y la estación de tierra: fin del nivel 1

| **Quién, tiempo, piezas** | Mikel y Agustín · 4 h (est.) · U5, T-U1 y T-U2: 28,80 €, más dos hilos de 165 mm |
|---|---|
| **Qué hacer** | Soldar primero las antenas. Pasar `06_radio_cansat` y `06_radio_tierra`. Después, `firmware/cansat`, `firmware/ground` y `recepcion.py --puerto auto`. GPIO27 a GND |
| **Funciona si** | En 10 min (600 tramas) se pierde menos del 20 %, el criterio de `docs/montaje-y-pruebas.md`. En la mesa debería perderse mucho menos. El CSV queda en `ground-station/datos/` |
| **Si falla** | Código −2: cables SPI o 3,3 V. Código −5: DIO0 a GPIO34. Emite y no llega: distinta frecuencia o GPIO27 suelto |

### Paso 4. La microSD

| **Quién, tiempo, piezas** | Mikel · 1,5 h (est.) · U8, tarjeta y resistencia de GPIO35 a 3,3 V: 11,18 € |
|---|---|
| **Qué hacer** | Formatear en FAT32. Pasar `04_microsd` y después el programa de vuelo 10 min |
| **Funciona si** | Tres `OK:`, peor retraso menor de 20 ms, y el archivo VUELO_000.CSV tiene unas 3.000 filas (5 por segundo) con «perdidos 0» en `estado` |
| **Si falla** | Otra tarjeta de marca, cables más cortos. El lector va a 3,3 V, no a 5 V |

### Paso 5. Medir las piezas y comprobar las PCB

| **Quién, tiempo, piezas** | Ricardo y Jorge · 3 h (est.) · Calibre y balanza (8,65 €) |
|---|---|
| **Qué hacer** | Pesar y medir cada pieza al llegar. Apuntarlo en `hardware/medidas-componentes.csv` y `hardware/masa.csv`. **No pedir las PCB hasta medir las piezas** (`docs/primera-compra.md`) |
| **Funciona si** | La prueba de papel a escala 1:1 coincide con las piezas reales y las PCB se han pedido (como muy tarde, el 14 de enero) |
| **Si falla** | Corregir la huella antes de pedir. Pedir sin medir puede obligar a repetir el pedido (unos 38 € y una semana) |

### Paso 6. Soldar la electrónica del nivel 2

| **Quién, tiempo, piezas** | Ricardo y Mikel · 12 h (est.) · Grupo B: 108,68 € |
|---|---|
| **Qué hacer** | `docs/guia-de-montaje.md`, apartado 4: etapa 1 (5 V); de la 3, solo la vigilancia (R1, R2, R5 y R6; C5 y C6 van ahora en la placa A); el ADS1115 con R17 de A2 a GND; etapa 4 y etapa 5 (cables). **Se dejan sin montar** la rama de 12 V (etapa 2), el mando del generador y la etapa 6 (propulsor), pero sus huecos quedan en las PCB |
| **Funciona si** | Comprobaciones 1, 2, 3, 6 y 7 bien (sin VBIAS, que no se monta), un solo pitido al arrancar y radio funcionando a batería, sin USB. Al faltar piezas, algunas resistencias medidas saldrán distintas: calculadlas antes |
| **Si falla** | Quitar la batería y volver a la comprobación 1. Nunca saltarse U1 ni F1 |

### Paso 7. Imprimir, coser, montar y pesar

| **Quién, tiempo, piezas** | Ricardo (cuerpo) y Jorge (paracaídas) · 10 h de trabajo y unas 15 h de impresora (est.) · Grupo C: 116,36 € |
|---|---|
| **Qué hacer** | Exportar las piezas de Onshape (`mecanica/cansat_piezas_v4.fs`). No hace falta el soporte del hilo. Coser un paracaídas de 33 cm con un agujero central. Montar según el apartado 11.2 de la guía |
| **La cuenta del paracaídas** | A = 2mg/(ρ·Cd·v²) = 2 · 0,325 · 9,81 / (1,14 · 0,8 · 81) = 0,086 m², es decir, 33 cm. Cd = 0,8 es un supuesto: con 0,6 serían 38 cm y con 1,0, 30 cm. Por eso se ensaya |
| **El lastre** | En el nivel 2 proponemos no llevar el generador a bordo. Sin él, sin propulsor y sin GPS faltarán unos **46 g** para llegar a 310 g (masa calculada con `tools/masa.py`: cambiará al pesar). Van en el hueco del generador, que tiene 22 cm³; 60 g de tornillos de acero ocupan unos 8 cm³. Bien fijos: nada suelto |
| **Funciona si** | Mide como mucho 115 × 66 mm, pesa 305-345 g con paracaídas y no suena nada al agitarlo |
| **Si falla** | Pesa de más: quitar lastre y, si aún pesa de más, usar una celda 18500 (13 g menos). Las varillas no se quitan: sujetan el paracaídas. No cierra: buscar qué pieza choca, no forzar |

### Paso 8. Ensayar lo que exigen las bases

| **Quién, tiempo, piezas** | Todos, con el mentor en caída y 20 g · 14 h (est.), más las 4 h encendido · Sin compras: hacen falta 5,1 kg de peso y espuma |
|---|---|
| **Qué hacer** | Primero, con un bulto del mismo peso: caída y 50 N. Después, con el CanSat: 4 h, alcance, 20 g y ensayo general |
| **Funciona si** | Cada ficha está rellena y aprobada. El ensayo general sale bien **dos veces seguidas** |
| **Si falla** | Se apunta el fallo, se cambia una sola cosa y se repite. Un fallo bien explicado también cuenta para el jurado |

## 6. Qué va en paralelo

| Línea | Semanas 1-3 (8-29 enero) | Semanas 4-5 (hasta 12 febrero) | Semanas 6-7 (hasta 26 febrero) |
|---|---|---|---|
| Mikel, Pablo | Pasos 1, 2, 3 y 4, en ese orden | Paso 6 | 4 h, alcance, programa de densidad |
| Ricardo | Paso 5, pieza de prueba | Pasos 6 y 7 | 20 g, masa y dimensiones |
| Jorge | Paracaídas, 50 N y caída con un bulto | Paso 7 | Caída con el definitivo |
| Agustín | Consulta, cálculos de densidad, fichas | Protocolo con el mentor | Nivel 3 en la mesa, si está aprobado |
| Jaime, Pablo | Presupuesto, patrocinio, vídeo | Borrador de la CDR | Presentación |

**No se puede adelantar:** soldar (6) sin medir antes las piezas (5); cerrar (7) sin que funcione la electrónica (6); los ensayos finales (8) sin el CanSat cerrado y pesado.

## 7. Puntos de decisión

| Fecha | Pregunta | Si la respuesta es no |
|---|---|---|
| 28 dic | ¿Está hecho el pedido A y quién lo paga? [PENDIENTE] | Pedir solo radios, ESP32 y BME280 (34,80 €) |
| 8 ene | ¿Han llegado U2, U8 y las radios? | Comprar equivalentes en la UE antes del 11 |
| **15 ene** | ¿Funciona el nivel 1? ¿Está enviada la consulta (P1 y P12)? | Hasta el 22 todos ayudan con la radio. Sin permiso escrito, se vuela sin tapón |
| 28 ene | ¿Han llegado las PCB y caben las piezas reales? | Pedir ese mismo día una segunda tanda de PCB (unos 38 €) |
| **12 feb** | ¿Está cerrado y pesa 300-350 g? | Parar el nivel 3 y pasar a todos al montaje |
| **26 feb** | ¿Están aprobados todos los ensayos? | Solo se arreglan fallos. No se añade nada nuevo |
| Una semana antes de la CDR [PENDIENTE: fecha de Madrid] | ¿Hay datos del propulsor? | Se presenta la secundaria mínima, sin inventar resultados |

**Preguntas para la organización,** por escrito: ¿se puede volar con un generador de 6-8 kV? ¿Se puede llevar apagado y desconectado? ¿Aceptan la secundaria mínima? ¿Medio, altura y fecha del lanzamiento de Madrid? ¿Fecha de la CDR? ¿Qué frecuencia? Si es 868 MHz, hay que cambiar de radio y de antena. Oficialmente, Madrid será en marzo o abril; la fase nacional, el 12 y 13 de mayo.

## 8. En Navidad, sin piezas

- **Mikel:** paso 1 entero y el programa de densidad con un vuelo **simulado** (`simulador.py --salida vuelo_SIMULADO.csv`). Los datos simulados nunca se presentan como medidas.
- **Agustín:** repetir a mano las cuentas de densidad y de error; preparar la reunión de seguridad con el mentor.
- **Ricardo y Jorge:** prueba de papel de las PCB a escala 1:1 y prueba de carril, si alguien tiene impresora; patrón y práctica de costura con tela vieja.
- **Pablo:** hoja de gastos y apartados de la CDR que no dependen de ensayos. **Jaime:** guion del vídeo y cartas de patrocinio.
- **Todos:** explicar la parte de otro compañero. El jurado pregunta a los alumnos, no al mentor.

## 9. Nivel 3 y lo que se deja para después

El nivel 3 empieza cuando el mentor ha revisado y firmado el protocolo de alta tensión. Orden: polaridad (P4), tensión y estabilidad (P2), separación del hilo (P3), empuje a presión normal y campana de vacío (P6). Programa: `09_propulsor_banco`. En vuelo solo con permiso escrito **y** con todos los ensayos repetidos, porque cambian la masa y el circuito.

Esta guía cambia el orden de la lista de tareas, que ponía primero los ionizadores y su medida el 20 de enero. **[PENDIENTE: que el equipo lo apruebe].** Ventaja: hay CanSat aunque falle el propulsor. Riesgo: si el generador no sirve, se sabrá más tarde.

**Después del 26 de febrero, y solo si sobra tiempo:** GPS, antena Yagi, efecto del viento, interferencias, encendido en vuelo y mejoras estéticas.
