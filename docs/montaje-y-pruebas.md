# Pruebas, calibración y seguridad de alta tensión

Esta guía va después del montaje de cada parte ([guía de montaje](guia-de-montaje.md)). Para cargar los programas en la placa, mira [instalación](instalacion.md).

> **Que algo compile o pase los tests en el ordenador NO significa que funcione en la placa.** Cada módulo se da por bueno solo cuando su prueba de esta guía sale bien con el hardware de verdad. Apuntad en el cuaderno la fecha, quién la hizo y el resultado (con los números).

## Índice

1. [Reglas que valen para todas las pruebas](#reglas-que-valen-para-todas-las-pruebas)
2. [Pruebas módulo a módulo](#pruebas-modulo-a-modulo)
3. [Calibración](#calibracion)
4. [Seguridad de alta tensión](#seguridad-de-alta-tension)
5. [Ensayos del propulsor (P2 a P7)](#ensayos-del-propulsor-p2-a-p7)
6. [Prueba del programa de vuelo en el suelo](#prueba-del-programa-de-vuelo-en-el-suelo)
7. [El día del lanzamiento](#el-dia-del-lanzamiento)

<a id="reglas-que-valen-para-todas-las-pruebas"></a>

## Reglas que valen para todas las pruebas

- **Nunca cargues un programa con el tapón de armado puesto ni con el generador de alta tensión conectado.** Al cargar, la placa se reinicia y sus pines pasan por estados raros.
- Del 01 al 08, el generador va **desconectado** (las dos mitades de su conector, J2, separadas). El único programa que lo enciende es el 09, y solo con el mentor.
- Monitor serie a **115200 baudios**, con fin de línea "Nueva línea".
- Prueba un módulo cada vez, en este orden. Si uno falla, no sigas con el siguiente hasta arreglarlo.
- Antes de alimentar nada nuevo, pasa las comprobaciones con el polímetro de la [guía de montaje](guia-de-montaje.md) (sobre todo que no haya corto entre la alimentación y GND).

<a id="pruebas-modulo-a-modulo"></a>

## Pruebas módulo a módulo

Los programas están en `firmware/tests/`. Cada uno explica al principio qué hay que conectar, qué se debe ver y qué mirar si falla. Aquí está el resumen y el criterio para darlo por bueno.

| # | Programa | Qué prueba | Se da por bueno si |
|---|---|---|---|
| 01 | `01_i2c` | Que el BME280 y el ADS1115 responden en el bus I2C | Sale `OK:` con las dos direcciones, 0x76 y 0x48 |
| 02 | `02_bme280` | Presión, temperatura, humedad, densidad y altura | Valores razonables de la habitación; al subir el sensor 2 m, la altura sube unos 2 m (±1 m) |
| 03 | `03_ads1115` | Las tres medidas del propulsor con todo apagado | Corriente por debajo de 1 µA, tensión del hilo y entrada del generador cerca de 0. **Apunta las medias: son el "cero"** |
| 04 | `04_microsd` | Montaje de la tarjeta, escritura y lectura, velocidad | Tres `OK:`; peor retraso por debajo de 20 ms. Si una tarjeta da más, prueba otra (FAT32, de marca) |
| 05 | `05_gps` | Llegan frases NMEA y, en el exterior, posición | Primero `OK: llegan datos`; en el exterior, `OK: posicion valida` en menos de 5 min |
| 06 | `06_radio_cansat` + `06_radio_tierra` | Enlace de radio entre dos placas y la orden de apagar | Llegan tramas con menos del 20 % de pérdidas; al escribir `a` en tierra, el CanSat dice `orden de apagar recibida` |
| 07 | `07_entradas` | Batería, tapón de armado, interruptor de radio, zumbador y LED | La batería coincide con el polímetro (±0,05 V); el tapón se detecta al ponerlo y al quitarlo; el interruptor cambia; suenan el zumbador y el LED |
| 08 | `08_transistores` | Los dos transistores del corte de 12 V, **sin el generador** | Las cuatro combinaciones salen `OK:`: solo hay 12 V con las dos órdenes a la vez |
| 09 | `09_propulsor_banco` | El propulsor con alta tensión | Ver [Ensayos del propulsor](#ensayos-del-propulsor-p2-a-p7). Solo con el mentor |

Notas:

- **06, la radio:** no enciendas nunca un Ra-02 sin antena. Para estas pruebas basta un hilo de 165 mm en cada placa. La prueba de alcance de verdad se hace al aire libre con la Yagi: apunta la distancia, el RSSI y el SNR (empieza por 200 m y sube).
- **08, los transistores:** el programa pide escribir `SIN MODULO`. Necesita el tapón puesto (para que haya 12 V antes de los transistores), por eso **el generador tiene que estar desconectado**. Si con las dos órdenes apagadas aparece tensión a la salida, un transistor está mal: no sigas sin el mentor.

<a id="calibracion"></a>

## Calibración

Los valores de calibración se escriben en `firmware/libraries/CansatComun/src/config.h` y después hay que volver a compilar y cargar el programa de vuelo. Apuntad siempre el valor antiguo, el nuevo y cómo se midió.

### Batería (`DIVISOR_BATERIA`)

1. Con `07_entradas` en marcha, mide la batería con el polímetro en sus bornes.
2. Si la lectura del programa difiere en más de 0,03 V: `DIVISOR_BATERIA = 2,0 × (tensión del polímetro ÷ tensión del programa)`.
3. Repite con la batería más cargada y más descargada. Si la corrección cambia mucho, el problema es el conversor del ESP32 (no es lineal en los extremos) y basta con que acierte entre 3,3 y 4,2 V.

### Corriente del anillo (`CAL_CORRIENTE`)

Se hace **sin alta tensión**: el generador desconectado y el tapón quitado. Se usa la referencia de 1,65 V de la propia placa para hacer pasar una corriente conocida.

1. Mide con el polímetro una resistencia de 100 kΩ (apunta el valor exacto, por ejemplo 99,6 kΩ).
2. Suelta el cable del anillo (X1, patilla 2) y conecta esa resistencia entre el punto `ANILLO` y GND.
3. Con `03_ads1115` en marcha, mide con el polímetro la tensión en la resistencia (unos 1,63 V). La corriente real es esa tensión dividida por la resistencia (unos 16 µA).
4. La corriente que da el programa debería salir parecida y **positiva**. Si sale negativa, hay entradas cambiadas en el ADS1115: revisa el cableado antes de seguir.
5. `CAL_CORRIENTE = corriente real ÷ corriente del programa`. Si sale fuera de 0,95 a 1,05, algo está mal (R20 equivocada, una soldadura): no lo tapes con la calibración.
6. Quita la resistencia y vuelve a conectar el anillo.

### Tensión del hilo (`CAL_TENSION`)

El divisor tiene 2 GΩ y un polímetro normal no puede medirlo. Hay dos opciones:

- **Si el instituto tiene una sonda de alta tensión** (por ejemplo 1000:1 para polímetro): durante el ensayo P2, el mentor mide la tensión del hilo con la sonda y se compara con la del programa. `CAL_TENSION = tensión de la sonda ÷ tensión del programa`. La sonda carga al generador: apunta las dos medidas a la vez.
- **Si no la tiene:** se deja `CAL_TENSION = 1,000` y la tensión se da con la tolerancia de R30 y R31 (±1 % cada una, según la ficha) y de R32 (±0,1 %): en total, alrededor de **±1,5 %**. Escribidlo así en el informe.

Las resistencias de 1 GΩ se limpian con alcohol isopropílico y no se tocan con los dedos: la grasa de la piel conduce y falsea la medida. Con mucha humedad la medida empeora.

### Entrada del generador y presión

- **Entrada del generador** (R16 y R17): en `08_transistores`, compara la tensión con las dos órdenes encendidas con la del polímetro. Si difieren más de 0,3 V, revisa R16 y R17. No hay constante de calibración: solo se usa para vigilar.
- **Presión:** no hace falta calibrarla. La altura se calcula respecto a la presión del suelo medida en la rampa, así que un error fijo del sensor se cancela.

<a id="seguridad-de-alta-tension"></a>

## Seguridad de alta tensión

El generador da entre 6 y 8 kV (est.). La corriente es pequeña, pero un calambre puede hacer que alguien se aparte de golpe, se caiga o tire algo, y una chispa puede encender vapores. Por eso estas reglas son **obligatorias** y no se negocian.

### Quién y dónde

- **El mentor está presente siempre** que el generador esté conectado, aunque esté apagado. Él decide cuándo se enciende y puede parar la prueba en cualquier momento.
- Como mucho tres alumnos en la zona de trabajo. Una sola persona maneja el ordenador y otra el tapón. Nadie trabaja solo.
- **Ninguna persona con marcapasos u otro implante electrónico** en la sala.
- Mesa de material aislante, seca, despejada de metales sueltos, sin líquidos ni disolventes cerca (el alcohol de limpiar se guarda antes de empezar). Lugar ventilado: el efecto corona produce algo de ozono.
- Un cartel de "ALTA TENSIÓN – PRUEBA EN CURSO" mientras dure la sesión.
- Gafas de seguridad para quien esté cerca del propulsor.

### Material que tiene que estar en la mesa antes de empezar

- **Varilla de descarga:** una punta metálica en un mango aislante de al menos 20 cm, con un cable que termina en una pinza de cocodrilo. Entre la punta y el cable van tres resistencias de 330 kΩ VR37 en serie (las mismas que R33-R35; en total 990 kΩ), para que la descarga no haga chispa y no rompa el hilo de 0,05 mm.
- El tapón de armado, **fuera** de la placa.
- Polímetro y cuaderno.

### Antes de encender

1. Con el generador **desenchufado** (J2 separado) y el tapón **quitado**, carga `09_propulsor_banco`. Después, apaga el interruptor general y **desconecta el USB**.
2. Con el mentor, revisa: cables de alta tensión sin cortes, aislante en buen estado, nada metálico cerca del hilo, hilo tensado y a la separación prevista del anillo, generador bien sujeto.
3. Conecta la pinza de la varilla de descarga a GND de la placa (el anillo está a masa).
4. **Enchufa el generador** (J2: violeta con violeta) con todo apagado: S1 en OFF, sin USB y sin tapón. Dos personas lo miran. Después enciende el interruptor general. **Todavía sin tapón.**
5. Conecta el USB solo para leer y abre el monitor serie, **sin cargar nada**. Escribe `estado` y `cero`: con todo apagado la entrada del generador debe estar por debajo de 2 V. Si no, **para**: un transistor conduce.
6. Todos a más de 30 cm del propulsor, manos fuera de la mesa.
7. El mentor da el visto bueno. Se escribe `MENTOR PRESENTE`.
8. Se pone el tapón. Se enciende el LED rojo de armado. El zumbador no suena con este programa.

### Durante el encendido

- `pulso N` avisa con tres pitidos y enciende N segundos. **Cualquier tecla y Enter lo apaga.** Quitar el tapón también lo apaga, sin depender del programa.
- El programa se apaga solo si la corriente se dispara (chispa) o si se queda colgado.
- Nadie acerca nada al propulsor mientras el LED rojo esté encendido, aunque el programa diga que está apagado.

### Después de cada encendido (antes de tocar nada)

1. **Quita el tapón.** Comprueba que el LED rojo se apaga.
2. Espera **30 s**: el divisor de 2 GΩ descarga el generador poco a poco.
3. Con la varilla (pinza ya a GND), toca primero el anillo y después el hilo, dos veces cada uno.
4. Solo entonces se puede tocar, ajustar la separación o desconectar.

### Si pasa algo

- **Chispa repetida, olor a quemado, humo o ruido raro:** quita el tapón, apaga el interruptor general y aléjate. No toques nada hasta que el mentor lo revise y se haya descargado con la varilla.
- **Calambre:** se para la sesión. El mentor valora si hace falta atención médica y se apunta lo ocurrido.
- **Batería caliente o hinchada:** apaga, desconecta si se puede sin tocarla con las manos desnudas y llévala a un recipiente no inflamable (arena) fuera del alcance de la gente.

### Prohibido

- Tocar o ajustar con el tapón puesto.
- Abrir o modificar el generador. Es un módulo comercial cerrado.
- Puentear el tapón, los transistores o las protecciones, aunque sea "para probar un momento".
- Cargar programas con el tapón puesto o con el generador conectado.
- Dejar el montaje con la batería conectada y sin vigilancia.

Al terminar la sesión: tapón quitado, varilla, S1 en OFF, generador desenchufado (J2) y con su cinta roja puesta, batería desconectada y apuntado en el cuaderno qué se hizo y con qué resultado.

<a id="ensayos-del-propulsor-p2-a-p7"></a>

## Ensayos del propulsor (P2 a P7)

Los códigos P2-P12 son los pendientes de [la especificación](especificacion.md#pendiente-de-medir-o-consultar). Todos con `09_propulsor_banco` y el protocolo de [seguridad de alta tensión](#seguridad-de-alta-tension). Antes de cada sesión, haz `cero` y apunta el resultado.

`09_propulsor_banco` escribe una línea por segundo durante el pulso y, al final, una línea `CAL,...` con las medias. Esas líneas se pueden copiar a un archivo `.csv` (la orden `cabecera` escribe la primera línea) y analizar con `ground-station/analisis.py`.

### P4. Polaridad (primero)

1. Con el generador **desconectado y descargado**, mide con el polímetro si hay continuidad entre el cable negativo de entrada del generador y su cable de retorno de alta tensión. Apunta el resultado.
2. Haz `pulso 3`. La tensión del hilo debe salir **negativa** (por ejemplo `V= -7100 V`) y la corriente **positiva**. Si la tensión sale positiva, el generador no es el previsto: para y avisa.

### P2. Tensión real y estabilidad

1. En este ensayo, y solo en este, se usa el elevador ajustable **MT3608** en el sitio de U3, que da 12 V fijos. El MT3608 no vuela. Con el tapón quitado, ajústalo a 9,0 V midiendo con el polímetro.
2. `pulso 300` (5 min). Apunta la tensión al principio y al final, y la desviación.
   Mide también la corriente de entrada del generador con el polímetro en serie (escala de 10 A, conectado con el tapón quitado). Si pasa de 0,1 A, para: el fusible F2 y el elevador no darían para el vuelo ([consumo](consumo.md)).
3. Repite a 10, 11 y 12 V.
4. **Sirve si** con 12 V llega a 6 kV o más con el hilo puesto y varía menos del 2 % en los 5 min.

### P3. Separación definitiva del hilo

1. Empieza con 12 mm, el máximo que permite el conducto. `pulso 5`.
2. Quita el tapón, descarga, baja 1 mm el soporte del hilo con sus tuercas de nailon y repite. El anillo no se mueve.
3. Cuando salte la chispa (el programa se apaga solo y dice "chispa?"), apunta esa distancia.
4. **La separación definitiva es esa distancia más un 25 %.** Apunta también la corriente a la separación elegida.
5. Si con 12 mm ya salta la chispa, o la separación con el 25 % de margen pasa de 12 mm, **para y avisa**. Con más de 12 mm no quedan 20 mm libres sobre el hilo. Hasta 14 mm se arregla imprimiendo otra base, con el anillo a 6 mm del suelo en vez de a 8. Más de 14 mm no caben.

<a id="calibracion-del-empuje"></a>

### Calibración del empuje

El empuje previsto es de 1-2 mN (0,1-0,2 g, est.), así que hace falta una balanza de 0,001 g.

- La balanza de la lista de materiales aguanta 200 g, y el CanSat entero pesa unos 330 g (calculado). Por eso **solo se pesa la cabeza del propulsor** (anillo, hilo y su soporte), puesta sobre un soporte aislante de al menos 10 cm, para que el chorro de aire no empuje el plato. El generador y la electrónica van fuera de la balanza, con cables finos y flexibles sujetos para que no se muevan.
- Protege la balanza de corrientes de aire (una caja de cartón abierta por arriba vale).
- Alterna: 10 s apagado (lee), `pulso 10` (lee al final), 10 s apagado (lee)... cinco veces. El empuje es la diferencia entre la media apagado y la media encendido: en mN = gramos × 9,807. Alternar cancela la deriva de la balanza.
- Copia cada línea `CAL` en el archivo y escribe el empuje en el hueco vacío. Con varias separaciones o tensiones de entrada distintas, `analisis.py` calcula también V0.

### P5. Viento y conducto

Repite `pulso 10` con un ventilador delante: sin conducto y con conducto, y con el aire de frente y de lado. La velocidad del aire tiene que medirse con un anemómetro (la prevista es 9 m/s, la del descenso). Compara la corriente con y sin viento.

### P6. Empuje frente a densidad (campana de vacío)

- Antes: confirmad que el instituto tiene la campana, que caben el propulsor y la electrónica, y si tiene un paso de cables (para el USB). Si no tiene paso de cables, el ensayo hay que replantearlo: avisad antes de improvisar.
- Se baja la presión por escalones desde la presión del día (930-950 hPa en Madrid) hasta unos 800 hPa: la densidad baja un 14-16 %. El intervalo exacto lo decide el equipo (P6 de la especificación). En cada escalón, `pulso 10` tres veces. El BME280 de la placa da la presión dentro de la campana.
- La alta tensión a baja presión hace chispa más fácilmente: empezad con la separación de P3 y, si salta, no reduzcáis más la presión.
- Para analizarlo: `ground-station/ensayo_vacio.py`.

### P7. Interferencias

Con `cansat` (el programa de vuelo) no se puede encender el propulsor en el suelo. Se hace en dos partes:

1. **Sensores:** con `09_propulsor_banco`, compara el ruido con el propulsor encendido y apagado: la desviación de la corriente que da el programa, y la presión y la temperatura de `estado` antes y después.
2. **Radio:** el 09 no emite. Pon una segunda placa con `06_radio_cansat` (y su antena) pegada al propulsor, y la estación con `06_radio_tierra` a unos 2 m. Compara las tramas perdidas, el RSSI y el SNR con el propulsor encendido y apagado.

<a id="prueba-del-programa-de-vuelo-en-el-suelo"></a>

## Prueba del programa de vuelo en el suelo

`firmware/cansat` es el programa que vuela. En el suelo se queda en ESPERA y nunca enciende el propulsor.

1. Generador desenchufado (J2 separado), tapón quitado. Carga el programa.
2. A los 3 s: **un pitido** si responden el BME280, el ADS1115, la microSD y la radio; **tres pitidos** si falta algo. El LED verde parpadea despacio si todo va bien y deprisa si falla algo.
3. En el monitor serie sale una línea por segundo. Escribe `estado` para ver todos los datos y `ayuda` para las órdenes.
4. Con la estación de tierra (`firmware/ground` y `ground-station/recepcion.py`) deben llegar tramas cada segundo.
5. Pon el tapón (con el generador **desconectado**): el zumbador da un pitido corto cada 5 s para recordar que está armado, y `estado` dice `tapon PUESTO`. Quítalo.
6. Pulsa KILL en la estación de tierra: en la siguiente trama debe aparecer "orden de apagar" (`motivos` incluye 0x10000) y la estación dice que el CanSat la confirma.
7. Apaga y mira la tarjeta: hay un `VUELO_NNN.CSV` nuevo que se abre con `python ground-station/analisis.py` (sin ciclos del propulsor, claro).
8. **Ensayo de subida y bajada:** para comprobar los cambios de estado sin volar, el perfil bajo (`perfil bajo`) cambia de estado a 25 m. Se puede probar subiendo el CanSat en un edificio alto o en un ascensor de más de 25 m, **siempre con el generador desconectado y el tapón quitado** (un ascensor rápido puede bajar a más de 5 m/s, y el programa lo tomaría por una caída). Los estados y las alturas quedan en la tarjeta. Al acabar, vuelve a `perfil normal` si hace falta.

Órdenes por USB (solo en ESPERA):

| Orden | Qué hace |
|---|---|
| `estado` | Todos los datos |
| `freq 433.900` | Cambia la frecuencia (de 433,175 a 434,665 MHz) y reinicia |
| `perfil normal` / `perfil bajo` | Umbrales para lanzamientos de 500 m o más / de 100-150 m, y reinicia |
| `ayuda` | La lista |

<a id="el-dia-del-lanzamiento"></a>

## El día del lanzamiento

1. **En casa:** batería cargada, microSD vacía y formateada, perfil y frecuencia puestos (`estado`), estación de tierra probada.
2. **En la mesa de preparación,** con el mentor. El programa definitivo ya está cargado. **Sin batería, sin USB y con el tapón quitado, enchufa el generador** (J2). **Dos personas lo miran** y firman la [lista final](guia-de-montaje.md#16-comprobacion-final-antes-del-lanzamiento). Quita la cinta roja, cierra el CanSat y tapa la ventana del USB con la etiqueta «GENERADOR CONECTADO» ([las etiquetas](guia-de-montaje.md#esta-desenchufado)). Pon la batería. **Desde aquí no se carga ningún programa.** Enciende el interruptor general y el de radio. Espera el pitido de "todo bien" y comprueba en la estación que llegan tramas, con GPS.
3. **En la rampa, lo último:** con el mentor, pon el tapón. Se enciende el LED rojo y el zumbador pita cada 5 s. A partir de aquí nadie mete los dedos en el conducto.
4. **Durante el vuelo:** la estación de tierra guarda todo. Si algo va mal (por ejemplo `FALLO TRANSISTOR` o una caída rara), pulsa **KILL**.
5. **Al recogerlo:** el zumbador pita cada 2 s (baliza). Lo primero es **quitar el tapón**, después apagar el interruptor general y descargar con la varilla antes de abrir.
6. Copia la microSD y analiza con `python ground-station/analisis.py ruta/VUELO_NNN.CSV`.
