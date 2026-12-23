# Ensayo general con vuelo simulado

> **TODOS LOS DATOS DE ESTA GUÍA SON SIMULADOS. NO SON MEDIDAS.** Los genera un programa (`simulador.py`) con un modelo y números inventados. Sirven para ensayar al equipo y probar los programas de tierra. **No sirven para sacar conclusiones sobre el propulsor ni para el CDR.** Todos los archivos que salen llevan `SIMULADO` en el nombre.

**Qué es.** Un ensayo del día del lanzamiento **sin el CanSat**: practicáis los papeles, la lista de comprobación y el cronómetro con la estación de tierra de verdad (`ground-station/`) y un vuelo falso. Son tres vuelos: uno normal, uno con pérdida de radio y uno con un fallo que tenéis que diagnosticar.

**Por qué.** La lista de tareas pide un ensayo general que «salga bien dos veces seguidas». El jurado pregunta al alumnado: quien haya practicado cada paso sabrá explicarlo. Y un fallo se diagnostica mejor un martes en el taller que con el CanSat ya entregado.

**Lo que NO se ensaya aquí.** Nada de alta tensión: no se enciende ningún generador. **Alta tensión: nada se enciende sin el mentor presente, y en vuelo solo con permiso escrito de la organización** [PENDIENTE: la organización aún no ha contestado]. En el ensayo, el paso del tapón de armado se hace **de palabra**, como un ritual.

## 1. Antes de empezar

Se necesita un portátil con el proyecto preparado (`tools/preparar.py`, ver [instalación](../docs/instalacion.md)). Todos los comandos se escriben **desde la carpeta del proyecto**, en PowerShell, y usan el Python del proyecto, `.venv\Scripts\python.exe`.

Comprobación de 10 segundos (debe salir una ayuda con las opciones):

```text
.venv\Scripts\python.exe ground-station\recepcion.py -h
```

Los archivos del ensayo se guardan en `ground-station\datos\` (esa carpeta no se sube a GitHub). Los de la microSD simulada van a `ground-station\datos\ensayo\`.

Si en la pantalla ves signos raros en vez de tildes, escribe `chcp 65001` antes de los comandos.

**Qué hace cada programa.**

| Programa | Qué hace | Qué simula |
|---|---|---|
| `recepcion.py --simular` | La estación de tierra: recibe tramas, guarda un CSV y dibuja las gráficas | El receptor de radio y el CanSat en vuelo |
| `simulador.py --salida` | Escribe el CSV de la microSD de un vuelo entero | La tarjeta que se recupera al aterrizar |
| `analisis.py` | Lee el CSV de la microSD y escribe un informe con gráficas | Lo que haréis después del lanzamiento |

## 2. Papeles

Seis papeles más un árbitro. El reparto es una **propuesta** basada en el reparto del PDR [PENDIENTE: confirmarlo entre todos]. Rotad los papeles en el segundo ensayo: todos deben saber hacer todo.

| Papel | Quién (propuesta) | Qué hace |
|---|---|---|
| **Jefe de vuelo** | Pablo | Lee la lista en voz alta, da las órdenes y decide si se sigue. Pulsa el cronómetro |
| **Estación de tierra** | Mikel | Arranca `recepcion.py`, vigila tramas y *«Última trama: hace…»*. Guarda los archivos |
| **Seguridad y alta tensión** | Agustín | Hace de guardián del tapón de armado y de la orden de apagar. Repasa el protocolo con el mentor |
| **Inspección y montaje** | Ricardo | Comprueba medidas, masa e interruptores (con un objeto de mentira) |
| **Recuperación** | Jorge | Anota dónde «aterriza» el CanSat (GPS simulado) y lo «recupera» |
| **Registro, vídeo y diario** | Jaime | Anota la hora de cada suceso. Rellena el diario de pruebas el mismo día |
| **Árbitro** | El mentor, Andrés, o alguien que ese día no tenga papel | Lanza los fallos y **no dice cuál es**. Mira que nadie se salte un paso |

## 3. Lista de comprobación

Tachad cada paso **en voz alta**: lo dice quien lo hace y el jefe de vuelo responde «hecho». En el ensayo los pasos con (*se finge*) se hacen con un objeto de mentira (una lata, por ejemplo).

**A. La víspera** (Jorge y Jaime)
- [ ] Caja del día: 2 baterías cargadas, microSD de repuesto, cables, herramientas, portátil cargado, antena y báscula
- [ ] Portátil con el proyecto y con `recepcion.py` probado (**vuestro paso 1 de hoy**)

**B. Antes de la inspección**
- [ ] Frecuencia puesta: la que asigne la organización [PENDIENTE: la fija ella]. En el ensayo se practica con otra cualquiera (vuelo 1)
- [ ] Recepción comprobada: llegan tramas con el identificador del equipo
- [ ] Antena conectada y en su sitio

**C. Inspección** (Ricardo y Pablo; *se finge*)
- [ ] Medidas: como máximo 115 mm de alto y 66 mm de diámetro
- [ ] Masa entre 300 y 350 g con paracaídas
- [ ] Interruptor general y control de la radio accesibles
- [ ] Paracaídas bien plegado y unión revisada (aguanta 50 N)
- [ ] Radio con trama identificada

**D. Antes de entregarlo**
- [ ] Permiso **por escrito** de la organización para la alta tensión en vuelo [PENDIENTE]. Sin él, **no se pone el tapón**
- [ ] Tapón de armado: solo con el permiso y con el mentor presente (**de palabra en el ensayo**)
- [ ] Interruptores en ON, LED de estado correcto

**E. Vuelo**
- [ ] Jefe de vuelo: «estación lista». Mikel: «recibiendo»
- [ ] Cronómetro en marcha
- [ ] Jaime anota las horas de cada estado (ESPERA, ASCENSO, DESCENSO, ATERRIZADO)
- [ ] Agustín vigila el botón **APAGAR PROPULSOR** durante todo el descenso

**F. Recuperación** (nada se toca antes de copiar)
- [ ] Jorge anota la posición simulada de la última trama (latitud y longitud)
- [ ] **Mikel guarda una copia de la microSD y del CSV de la radio antes de tocar nada**
- [ ] Se quitan el tapón y la batería (*se finge*)

**G. Análisis** (Agustín, Mikel y Pablo): ver el apartado 6.

## 4. Cronómetro

El jefe de vuelo pone el cronómetro del móvil a cero al empezar el apartado B. Los tiempos de objetivo son una **propuesta nuestra** para practicar, no un horario oficial [PENDIENTE: la organización dirá cuánto tiempo hay el día del lanzamiento].

| Fase | Objetivo | Tiempo real (rellenar) |
|---|---|---|
| B. Frecuencia y recepción | 5 min | |
| C. Inspección | 10 min | |
| D. Armado | 3 min | |
| E. Vuelo simulado | 3 min (dura 157 s) | |
| F. Recuperación y copia | 5 min | |
| G. Análisis | 15 min | |
| **Total** | **41 min** | |

**El vuelo, visto desde la estación** (tiempos del CanSat simulado con `--altura 400 --semilla 21`, redondeados; con otras semillas varían unos segundos):

| Segundo | Qué pasa |
|---|---|
| 0 | ESPERA. Enciende la estación |
| 20 | El GPS simulado encuentra satélites |
| 21 | ASCENSO a 5 m/s |
| 90 | Suelta a 400 m |
| 94 | DESCENSO a unos 9 m/s. Empieza a ciclar el propulsor (2 s encendido y 2 s apagado, desde que cae a más de 3 m/s y por encima de 30 m de altura) |
| 133 | Último ciclo |
| 146 | ATERRIZADO |
| 157 | Fin de la simulación |

*Criterio para dar un ensayo por bueno (propuesta):* todos los pasos tachados sin saltarse ninguno, copia hecha antes de tocar nada, análisis con informe, y dentro del tiempo de objetivo. **Dos ensayos buenos seguidos** cumplen la tarea de la lista.

## 5. Los tres vuelos

Usad **la misma altura de suelta, 400 m**. Con 100 m el análisis no tendría ciclos suficientes; con 300 m queda justo (la densidad cambia solo un 2 %). Es una altura de práctica: la altura real la dirá la organización [PENDIENTE].

### Vuelo 1: normal

1. **Mikel** abre la estación en tiempo real, con la frecuencia de práctica. Aparece una ventana con la palabra **DATOS SIMULADOS** en rojo:

```text
.venv\Scripts\python.exe ground-station\recepcion.py --simular --altura 400 --semilla 21 --frecuencia 433.9 --segundos 175
```

2. Mirad la ventana durante los 157 s: altura, velocidad, corriente del propulsor y, a la derecha, estado, tramas, pérdidas y banderas. Debe salir **ATERRIZADO** y unas pocas tramas perdidas (alrededor del 3 %: el simulador pierde algunas a propósito). La estación termina sola a los 175 s y escribe `Datos guardados en: ...\datos\AAAA-MM-DD_HHMMSS_SIMULADO.csv`.
3. **Jorge «recupera» el CanSat** y Mikel «copia la microSD». En el ensayo, esa microSD se genera con el mismo vuelo (misma altura y semilla; el ruido de los sensores no es idéntico):

```text
.venv\Scripts\python.exe ground-station\simulador.py --salida ground-station\datos\ensayo\vuelo1_SIMULADO.csv --altura 400 --semilla 21
```

4. **Práctica del botón de apagar** (Agustín, con la estación sin ventana). Es el único botón que existe: la estación **no puede encender** el propulsor. Escribid `KILL` y Enter cuando queráis; debe salir `orden de apagar n.º 1 emitida`:

```text
.venv\Scripts\python.exe ground-station\recepcion.py --simular --sin-ventana --altura 400 --semilla 5 --aceleracion 30 --segundos 9 --frecuencia 433.9
```

(`--aceleracion 30` hace que el vuelo corra 30 veces más rápido: sirve para probar, no para ensayar tiempos.) Este vuelo de la semilla 5 **no se analiza**: tras `KILL` el propulsor queda apagado para siempre.

### Vuelo 2: con pérdida de radio

El árbitro lanza este vuelo **diciendo** qué ocurre: la radio se corta 25 s durante la caída. La microSD no se entera.

```text
.venv\Scripts\python.exe ground-station\recepcion.py --simular --altura 400 --semilla 22 --fallo perdida-radio --segundos 175
```

**Qué hay que hacer (procedimiento):**

1. Jaime anota la hora en que se corta. En la ventana, *«Última trama: hace X s»* sube sin parar y las *Perdidas* crecen.
2. **No se entra en pánico ni se toca nada.** El CanSat sigue grabando todo en la microSD: lo importante no se pierde.
3. Mikel comprueba lo que depende de tierra: antena, cable USB, frecuencia, portátil. Agustín recuerda que, si la radio no llega, el botón de apagar tampoco llega: el CanSat se apaga solo al aterrizar (así lo hace el simulador, que copia la lógica del programa de vuelo).
4. Cuando vuelve la radio, Jaime anota la hora.
5. Tras el aterrizaje, se **recupera y se usa la microSD**:

```text
.venv\Scripts\python.exe ground-station\simulador.py --salida ground-station\datos\ensayo\vuelo2_SIMULADO.csv --altura 400 --semilla 22 --fallo perdida-radio
```

**Preguntas** (contestad por escrito): ¿cuántas tramas faltan y entre qué segundos? (mirad en el CSV de la radio la columna `secuencia`: hay un salto de unos 25 números). ¿Cuántas filas hay en la microSD en esos mismos segundos? ¿Qué archivo usaríais para analizar este vuelo, y por qué?

### Vuelo 3: un fallo que hay que diagnosticar

**El árbitro** elige un fallo de la tabla del apartado 7 **sin decir cuál**, y lo lanza en otra ventana de PowerShell (para que nadie vea el comando). Ejemplo, con el primero (cambia `--fallo` por `bme-colgado` en el segundo ensayo):

```text
.venv\Scripts\python.exe ground-station\recepcion.py --simular --altura 400 --semilla 23 --fallo sin-tapon --segundos 175
.venv\Scripts\python.exe ground-station\simulador.py --salida ground-station\datos\ensayo\vuelo3_SIMULADO.csv --altura 400 --semilla 23 --fallo sin-tapon
```

**Mikel y Agustín diagnostican** con tres pistas, en este orden:

1. **En directo:** ¿llega a DESCENSO? ¿Se mueve la altura? ¿Cicla el propulsor? ¿Qué banderas hay en la ventana?
2. **En el CSV de la radio** (`banderas_texto`, `estado`, `altura_m`): ¿qué banderas faltan y desde qué segundo?
3. **En la microSD y en el análisis:** abrid `vuelo3_SIMULADO.csv` (columnas `tapon`, `hv_on`, `estado`, `altura_m`) y ejecutad el análisis del apartado 6. Leed el apartado *«¿Este vuelo permite comprobar el efecto?»* del informe.

Escribid en una frase **qué ha fallado, cómo lo sabéis y qué haríais** en el taller. Solo entonces el árbitro dice la solución (apartado 7). El archivo de la microSD avisa de que hay un fallo (`fallo_simulado=si`) pero **no dice cuál**.

## 6. Análisis final de los datos

Para cada vuelo, con su microSD (cambiad el nombre del archivo). La calibración de ejemplo, también simulada, ya está en el proyecto:

```text
.venv\Scripts\python.exe ground-station\analisis.py ground-station\datos\ensayo\vuelo1_SIMULADO.csv --calibracion ground-station\calibracion_ejemplo_SIMULADA.csv
```

Sale en pantalla un resumen y se crea la carpeta `vuelo1_SIMULADO_analisis` con `informe.md` y las gráficas (`01_altura.png`, `02_corriente.png`, `03_tension.png`, `04_corriente_vs_densidad.png`). Con el vuelo 1 de la semilla 21 deben salir unos 10 ciclos válidos y un cambio de densidad del 3 %. Si no sale parecido, algo habéis cambiado.

**Qué mirar en el informe (en este orden):**

1. **Datos:** filas leídas y descartadas, duración y altura máxima.
2. **Ciclos del propulsor:** cuántos hay y cuántos son válidos (hacen falta al menos 5 y un cambio de densidad de al menos el 2 %).
3. **Corriente frente a densidad:** pendiente y error. La gráfica `04` es la clave.
4. **El aviso en negrita sobre el empuje:** en vuelo el empuje **se calcula, no se mide**. Con datos simulados, además, ni siquiera es un resultado.
5. **Límites del análisis.**

**Preguntas finales** (cada una la contesta alguien distinto del que la leyó):

1. ¿Por qué el vuelo 2 sale igual de bien que el 1 aunque la radio fallara? (Comparad los informes: los dos tienen unos 10 ciclos válidos y un cambio de densidad del 3 %. Usan semillas distintas, así que los números no son idénticos.)
2. ¿Por qué el vuelo 3 no se puede analizar y qué dato del informe lo dice?
3. ¿Qué hubiera pasado con una suelta a 100 m?
4. ¿Qué diferencia hay entre una corriente medida y un empuje calculado?
5. **Escribid en el diario de pruebas:** fecha, quién hizo qué, resultado, fotos de la ventana, tiempos del cronómetro y **qué cambiáis** para el siguiente ensayo.

Para guardar una imagen de la ventana al terminar, añadid a `recepcion.py` la opción `--captura ground-station\datos\ensayo\ventana_SIMULADA.png`.

## 7. Soluciones (no mirar antes de diagnosticar)

| Opción del árbitro | Qué se ve | Causa y qué haríais |
|---|---|---|
| `--fallo perdida-radio` | Hueco de 25 tramas en `secuencia` en la radio; la microSD está completa | La radio se corta en el descenso. Usar la microSD. En la realidad: antena, frecuencia, alcance |
| `--fallo sin-tapon` | Estado llega a ATERRIZADO, pero el propulsor **nunca** cicla. Falta la bandera `TAPON`. En la microSD, `tapon=0` y `hv_on=0` siempre. Informe: 0 ciclos | El tapón de armado no está puesto. Es lo **normal** si la organización no ha autorizado la alta tensión. Si debía estar puesto (con permiso y mentor), revisar el tapón y su conector |
| `--fallo bme-colgado` | A los ~31 s falta la bandera `BME_OK`; la altura se queda clavada en unos 100 m, la presión no cambia, el estado se queda en ASCENSO y el propulsor **nunca** cicla. En la microSD, la presión sale vacía | El BME280 deja de contestar. Como el estado depende de la altura, el programa nunca detecta la caída. Revisar cable I2C, alimentación de 3,3 V y soldaduras |

El fallo `bme-colgado` es el más instructivo: **un solo sensor parado cancela la misión del propulsor**. Es una buena pregunta para el jurado.

## 8. Qué es supuesto y qué falta

- **Todos los datos son simulados.** El modelo del propulsor y sus números (30 µA a 7200 V, V0 = 4500 V, µ0 = 2,1·10⁻⁴ m²/(V·s)) son supuestos del simulador, no medidas.
- **Supuesto:** los papeles, los tiempos de objetivo y la altura de 400 m.
- **Calculado:** las horas del vuelo (apartado 4), a partir del simulador con la semilla 21.
- **[PENDIENTE]:** frecuencia asignada, horario del lanzamiento, altura de suelta, permiso de la organización para la alta tensión y fecha del lanzamiento de Madrid.
- No se ha ensayado con el CanSat ni con el receptor de radio reales: el día que existan, el mismo ensayo se repite con `--puerto auto` en lugar de `--simular`.
- Los comandos de `simulador.py` y `analisis.py` se ejecutaron en PowerShell de Windows 11 con el Python de `.venv`, y los de `recepcion.py` (con y sin ventana, `--frecuencia`, `KILL`, `--captura`) en Windows 11 con el mismo Python.
