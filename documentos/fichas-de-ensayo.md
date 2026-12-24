# CanSat: fichas de ensayo

Newton_CanSat, IES Isaac Newton (Madrid). Versión del 23 de diciembre de 2026. **Todavía no se ha hecho ningún ensayo.** Las cifras que ya aparecen son calculadas o supuestas, nunca medidas.

## Cómo se usan

1. Imprimid una ficha por ensayo y rellenadla **a bolígrafo, mientras medís**. No paséis los datos a limpio: un tachón también es información.
2. Leed la pregunta y escribid vuestra predicción antes de empezar.
3. Cambiad una sola cosa cada vez. Si algo falla, apuntad qué y repetid la ficha entera en una hoja nueva.
4. Guardad foto, vídeo y archivo de datos con el mismo nombre: `AAAA-MM-DD_ficha-07_caida-3`.
5. Un compañero que no haya medido repasa las cuentas.

## Orden recomendado

| **Bloque** | **Fichas** | **Por qué** |
|---|---|---|
| Mínimo viable | 1, 2, 4, 8 y 7, con un bulto; después 6, 5, 9 y 15 | Son las que hacen falta para volar sin alta tensión |
| Si llega el GPS | 3 | Las bases lo recomiendan, no lo exigen |
| Propulsor | 10, 11, 12, 13 y 14 | Solo con el mentor y con el protocolo de alta tensión firmado |

## Incertidumbre en cuatro líneas

- **Media:** sumad las n medidas y dividid entre n.
- **Desviación típica:** s = √(Σ(x − media)²/(n − 1)). Dice cuánto se separan las medidas.
- **Incertidumbre de la media:** u = s/√n. Con 4 veces más medidas, la mitad de incertidumbre.
- **Resultado:** media ± u, con unidades y con las mismas cifras decimales. Ejemplo: (9,1 ± 0,3) m/s.

## Seguridad para todas

> En las fichas 1 a 9 y 15 el generador está **desenchufado** (conector J2 separado) y el tapón de armado, **fuera**. Nunca se carga un programa con el tapón puesto. La radio no se enciende sin antena. Las fichas 10 a 14 son de **alta tensión**: nada se enciende sin el mentor delante.

Los pasos salen de [pruebas y seguridad](https://github.com/ricardomodelarte-prog/CanSat/blob/master/docs/montaje-y-pruebas.md) y los requisitos (R1 a R15), de las [bases 2026-2027](https://esero.es/wp-content/uploads/2026/09/bases-del-desafio-cansat-2026-2027.pdf). Donde pone «meta del equipo», el límite lo proponemos nosotros, no las bases. Los apartados de la CDR son los del borrador del 23 de diciembre: si cambian, corregidlos aquí.

# Ficha 1. BME280: presión, temperatura y humedad

> Fecha: ____________ Lugar: ______________________ Quién mide: ______________________________<br>Quién repasa: ________________________ Nuestra predicción: __________________________________

| **Pregunta** | **¿Mide bien el sensor de la misión primaria?** |
|---|---|
| **Requisito** | Apartado 3.1 de las bases: temperatura y presión |
| **Material** | ESP32, BME280, programa `02_bme280`, termómetro, metro y presión de una estación meteorológica cercana |
| **Seguridad** | Baja tensión. No toquéis el sensor: lo calentáis. |

**Pasos**

1. Dejad el sensor 15 min encendido, lejos del sol y de las manos.
2. Apuntad cinco lecturas, una por minuto, y las de referencia.
3. Subid el sensor 2,00 m, esperad 10 s y bajadlo. Hacedlo cinco veces.

**Datos**

| **Medida** | **1** | **2** | **3** | **4** | **5** | **Media** |
|---|---|---|---|---|---|---|
| p del sensor (hPa) |  |  |  |  |  |  |
| p de referencia (hPa) |  |  |  |  |  |  |
| T del sensor (°C) |  |  |  |  |  |  |
| T de referencia (°C) |  |  |  |  |  |  |
| Humedad (%) |  |  |  |  |  |  |
| Altura al subir 2 m (m) |  |  |  |  |  |  |

| **Cálculo e incertidumbre** | Diferencia = media del sensor − media de referencia. La presión de una web suele estar pasada al nivel del mar: usad la de la estación y corregid la altura (1 hPa cada 8 m, aprox.). Incertidumbre de la media: u = s/√n, con s la desviación típica y n = 5. Densidad: ρ = p/(287·T), con p en Pa y T en K; u(ρ)/ρ = √((u(p)/p)² + (u(T)/T)²). |
|---|---|
| **Resultado** | <br>________________ ± ________________ unidades: ____________ |
| **Aprobado si** | Al subir 2 m, la altura sube 2 ± 1 m y hay dato de humedad. Meta del equipo: T a menos de 1 °C de la referencia.<br>**☐ Aprobado   ☐ No aprobado   ☐ Se repite** |
| **Foto o vídeo** | Foto del montaje con el termómetro y captura del monitor serie |
| **Va a la CDR en** | 6.2 Módulos por separado; 2.1 Misión primaria |
| **Notas y cambios** |  |

# Ficha 2. microSD: grabar sin perder datos

> Fecha: ____________ Lugar: ______________________ Quién mide: ______________________________<br>Quién repasa: ________________________ Nuestra predicción: __________________________________

| **Pregunta** | **¿Se guardan todos los datos aunque falle la radio?** |
|---|---|
| **Requisito** | No la exigen las bases. Es la copia de seguridad del diseño |
| **Material** | CanSat o montaje de mesa, tarjeta en FAT32, programas `04_microsd` y `cansat`, cronómetro |
| **Seguridad** | Apagad antes de sacar la tarjeta. El lector va a 3,3 V. |

**Pasos**

1. Pasad `04_microsd` tres veces y apuntad el peor retraso.
2. Con `firmware/cansat`, grabad 10 min. Escribid `estado` y apuntad «perdidos».
3. Apagad, abrid el CSV y contad las filas y los huecos de tiempo de más de 0,4 s.

**Datos**

| **Prueba** | **Peor retraso (ms)** | **Duración (s)** | **Filas** | **Perdidos** | **Huecos** |
|---|---|---|---|---|---|
| 1 |  |  |  |  |  |
| 2 |  |  |  |  |  |
| 3 |  |  |  |  |  |

| **Cálculo e incertidumbre** | En ESPERA graba 5 filas/s: filas esperadas = 5 · duración. Pérdida (%) = 100 · (esperadas − reales)/esperadas. El cronómetro añade ±1 s, es decir, ±5 filas. A 50 filas/s solo graba en vuelo: el programa 04 es el que comprueba que la tarjeta llega a esa velocidad. |
|---|---|
| **Resultado** | <br>________________ ± ________________ unidades: ____________ |
| **Aprobado si** | Tres `OK:`, peor retraso menor de 20 ms, perdidos = 0 y filas esperadas ± 1 %.<br>**☐ Aprobado   ☐ No aprobado   ☐ Se repite** |
| **Foto o vídeo** | Captura de los tres OK y el CSV, sin modificar |
| **Va a la CDR en** | 6.2 Módulos por separado |
| **Notas y cambios** |  |

# Ficha 3. GPS: posición y tiempo de arranque

> Fecha: ____________ Lugar: ______________________ Quién mide: ______________________________<br>Quién repasa: ________________________ Nuestra predicción: __________________________________

| **Pregunta** | **¿Sabremos dónde ha caído?** |
|---|---|
| **Requisito** | R13 (recomendado): ayuda para encontrarlo |
| **Material** | GPS BN-220, programa `05_gps`, cronómetro, lugar abierto y un mapa. **[PENDIENTE: aún no hay GPS]** |
| **Seguridad** | Elegid un sitio sin tráfico. No publiquéis coordenadas de una casa. |

**Pasos**

1. Al aire libre, encended y medid cuánto tarda en salir «posicion valida».
2. Sin moverlo, apuntad 5 posiciones, una por minuto.
3. Buscad el punto real en un mapa y medid la distancia a cada posición.
4. Apagad 5 min y repetid el arranque.

**Datos**

| **Lectura** | **Tiempo hasta posición (s)** | **Latitud (°)** | **Longitud (°)** | **Satélites** | **Error (m)** |
|---|---|---|---|---|---|
| 1 |  |  |  |  |  |
| 2 |  |  |  |  |  |
| 3 |  |  |  |  |  |
| 4 |  |  |  |  |  |
| 5 |  |  |  |  |  |

| **Cálculo e incertidumbre** | 1° de latitud son unos 111.000 m; 1° de longitud en Madrid, 111.000 · cos(40,4°) ≈ 84.500 m. Error = √((Δlat · 111.000)² + (Δlon · 84.500)²). Dad la media y la desviación típica. El punto del mapa también tiene error: unos metros. |
|---|---|
| **Resultado** | <br>________________ ± ________________ unidades: ____________ |
| **Aprobado si** | Posición en menos de 5 min. Meta del equipo: error medio menor de 15 m.<br>**☐ Aprobado   ☐ No aprobado   ☐ Se repite** |
| **Foto o vídeo** | Foto del montaje al aire libre y tabla de posiciones |
| **Va a la CDR en** | 6.2 Módulos por separado; 8 Operaciones |
| **Notas y cambios** |  |

# Ficha 4. Radio y alcance

> Fecha: ____________ Lugar: ______________________ Quién mide: ______________________________<br>Quién repasa: ________________________ Nuestra predicción: __________________________________

| **Pregunta** | **¿Llegan los datos a la distancia del vuelo?** |
|---|---|
| **Requisito** | Apartado 3.1 (telemetría), R10, R11 y R12 |
| **Material** | CanSat, estación de tierra, las dos antenas, portátil, metro o mapa. Un adulto si es fuera del centro |
| **Seguridad** | Nunca sin antena. No subáis la potencia: 8 dBm es el límite del diseño. |

**Pasos**

1. Cambiad la frecuencia por USB con `freq` en las **dos** placas y comprobad que se oyen. Volved a 433,500 MHz.
2. Apagad y encended S2: las tramas deben parar y volver.
3. Con línea de visión, medid 5 min a cada distancia. Apuntad RSSI y SNR.

**Datos**

| **Distancia (m)** | **Tramas enviadas** | **Tramas recibidas** | **Pérdida (%)** | **RSSI medio (dBm)** | **SNR medio (dB)** |
|---|---|---|---|---|---|
| 2 |  |  |  |  |  |
| 50 |  |  |  |  |  |
| 200 |  |  |  |  |  |
| 500 |  |  |  |  |  |
| 1.000 |  |  |  |  |  |

| **Cálculo e incertidumbre** | Enviadas = último número de secuencia − primero + 1. Pérdida p = 1 − recibidas/enviadas. Incertidumbre: u(p) = √(p(1 − p)/n). Ejemplo inventado para la cuenta: con p = 0,10 y n = 300, u = 0,017, o sea, (10 ± 2) %. Al doblar la distancia, el RSSI debería bajar unos 6 dB si no hay obstáculos. |
|---|---|
| **Resultado** | <br>________________ ± ________________ unidades: ____________ |
| **Aprobado si** | Pérdida menor del 20 % hasta la altura de suelta prevista [PENDIENTE: altura]. S2 corta la radio. Solo se aceptan tramas con nuestro identificador.<br>**☐ Aprobado   ☐ No aprobado   ☐ Se repite** |
| **Foto o vídeo** | Vídeo de S2, captura con dos frecuencias y los CSV |
| **Va a la CDR en** | 6.10 Alcance de la radio; 4 Estación de tierra |
| **Notas y cambios** |  |

# Ficha 5. Autonomía de 4 horas

> Fecha: ____________ Lugar: ______________________ Quién mide: ______________________________<br>Quién repasa: ________________________ Nuestra predicción: __________________________________

| **Pregunta** | **¿Aguanta encendido toda la espera?** |
|---|---|
| **Requisito** | R4: al menos 4 h seguidas y batería accesible |
| **Material** | CanSat completo, celda cargada (4,2 V), estación de tierra, polímetro y reloj |
| **Seguridad** | Siempre con alguien delante. Si la celda se calienta mucho, se hincha o huele, parad y avisad al mentor. Sin tapón. |

**Pasos**

1. Apuntad la tensión y la hora. Encended con S1 y S2.
2. Dejadlo emitiendo y grabando. Apuntad cada 30 min.
3. A las 4 h comprobad que siguen llegando tramas. Apagad.
4. Cambiad la celda y cronometrad el cambio.

**Datos**

| **Hora (h)** | **Tensión (V)** | **Tramas perdidas** | **Temperatura al tacto** | **¿Reinicios?** |
|---|---|---|---|---|
| 0 |  |  |  |  |
| 0,5 |  |  |  |  |
| 1 |  |  |  |  |
| 1,5 |  |  |  |  |
| 2 |  |  |  |  |
| 2,5 |  |  |  |  |
| 3 |  |  |  |  |
| 3,5 |  |  |  |  |
| 4 |  |  |  |  |

| **Cálculo e incertidumbre** | Consumo previsto: 0,21 A; autonomía = 3,0 Ah / 0,21 A ≈ 14 h, unas 12-13 h útiles (calculado). En 4 h se gastan 0,21 · 4 = 0,84 Ah, un 28 %. La tensión se lee a ±0,01 V con el polímetro. No calculéis las horas con una regla de tres de la tensión: la curva de la celda no es una recta. |
|---|---|
| **Resultado** | <br>________________ ± ________________ unidades: ____________ |
| **Aprobado si** | 4 h seguidas, 0 reinicios, tensión final por encima de 3,3 V (meta del equipo) y tramas hasta el final.<br>**☐ Aprobado   ☐ No aprobado   ☐ Se repite** |
| **Foto o vídeo** | Fotos con reloj al empezar y al acabar; vídeo del cambio de celda |
| **Va a la CDR en** | 6.9 Autonomía, masa y medidas |
| **Notas y cambios** |  |

# Ficha 6. Masa y dimensiones

> Fecha: ____________ Lugar: ______________________ Quién mide: ______________________________<br>Quién repasa: ________________________ Nuestra predicción: __________________________________

| **Pregunta** | **¿Cumple el tamaño y el peso exactos?** |
|---|---|
| **Requisito** | R1 y R2 |
| **Material** | CanSat listo para volar con paracaídas, balanza de 500 g (0,1 g), calibre y una pesa conocida |
| **Seguridad** | Sin tapón y apagado. |

**Pasos**

1. Comprobad la balanza con la pesa conocida.
2. Pesad el CanSat **con paracaídas y batería** cinco veces, quitándolo cada vez.
3. Medid el diámetro en cinco sitios y la altura en cinco.
4. Medid lo que sobresale por arriba con el paracaídas plegado.

**Datos**

| **Medida** | **1** | **2** | **3** | **4** | **5** | **Media** |
|---|---|---|---|---|---|---|
| Masa (g) |  |  |  |  |  |  |
| Diámetro (mm) |  |  |  |  |  |  |
| Altura del cuerpo (mm) |  |  |  |  |  |  |
| Lo que sobresale (mm) |  |  |  |  |  |  |

| **Cálculo e incertidumbre** | u = √(u_A² + u_B²), con u_A = s/√5 y u_B = resolución/√12. Ejemplo: con 0,1 g de resolución, u_B = 0,03 g. Para el diámetro cuenta el **mayor** valor, no la media. Lastre = 310 g − masa medida, si pesa menos de 300 g. |
|---|---|
| **Resultado** | <br>________________ ± ________________ unidades: ____________ |
| **Aprobado si** | Masa entre 300 y 350 g (meta: 305-345 g). Diámetro máximo 66 mm, altura máxima 115 mm y hasta 45 mm más por arriba.<br>**☐ Aprobado   ☐ No aprobado   ☐ Se repite** |
| **Foto o vídeo** | Foto de la balanza con la cifra y foto con el calibre |
| **Va a la CDR en** | 6.9 Autonomía, masa y medidas; 3.3 Masa |
| **Notas y cambios** |  |

# Ficha 7. Caída y velocidad de descenso

> Fecha: ____________ Lugar: ______________________ Quién mide: ______________________________<br>Quién repasa: ________________________ Nuestra predicción: __________________________________

| **Pregunta** | **¿Baja a una velocidad segura?** |
|---|---|
| **Requisito** | R6 y R8: 8-12 m/s (recomendado) |
| **Material** | Paracaídas, bulto con el mismo peso, metro, cámara a 60 fotos/s o más y marcas en la pared cada metro. Mentor |
| **Seguridad** | El mentor elige el sitio. Zona de caída cerrada y vacía. Nadie se asoma ni se sube a nada. Sin viento. |

**Pasos**

1. Pesad el bulto con el paracaídas.
2. Soltad con el paracaídas ya abierto desde 8 m o más.
3. Grabad de frente y lejos. Contad las fotos que tarda en recorrer los últimos 2 m.
4. Hacedlo cinco veces. El CanSat real, solo al final.

**Datos**

| **Caída** | **Altura de suelta (m)** | **Tramo (m)** | **Fotos** | **Tiempo (s)** | **v medida (m/s)** | **v límite (m/s)** |
|---|---|---|---|---|---|---|
| 1 |  |  |  |  |  |  |
| 2 |  |  |  |  |  |  |
| 3 |  |  |  |  |  |  |
| 4 |  |  |  |  |  |  |
| 5 |  |  |  |  |  |  |

| **Cálculo e incertidumbre** | v = tramo · fotos por segundo / número de fotos. Aún está acelerando: desde el reposo, v(h) = v_lím · √(1 − e^(−2gh/v_lím²)). Si v_lím ≈ 9 m/s, tras caer 7 m lleva el 90 % y tras 9 m, el 94 %: dividid v entre 0,90 o 0,94. Error: ±1 foto en 14 es un 7 %. Con otra masa, v cambia como √m. Diámetro nuevo = diámetro · v/9. |
|---|---|
| **Resultado** | <br>________________ ± ________________ unidades: ____________ |
| **Aprobado si** | v límite media entre 8 y 12 m/s, abre las cinco veces y no se enredan las cuerdas.<br>**☐ Aprobado   ☐ No aprobado   ☐ Se repite** |
| **Foto o vídeo** | Vídeo de las cinco caídas con las marcas a la vista |
| **Va a la CDR en** | 6.7 Caída con paracaídas; 3.8 Recuperación |
| **Notas y cambios** |  |

# Ficha 8. Unión de 50 N

> Fecha: ____________ Lugar: ______________________ Quién mide: ______________________________<br>Quién repasa: ________________________ Nuestra predicción: __________________________________

| **Pregunta** | **¿Aguanta el enganche el tirón del paracaídas?** |
|---|---|
| **Requisito** | R7: al menos 50 N, con prueba previa |
| **Material** | Cuerpo con su enganche real, mosquetón, giratorio y cuerdas; saco de hasta 5,2 kg, balanza, cronómetro |
| **Seguridad** | Nadie debajo ni con los pies cerca. Gafas. Sin batería dentro. |

**Pasos**

1. Pesad el saco.
2. Colgad del paracaídas el cuerpo y, del cuerpo, el saco. El saco queda a 10 cm del suelo, sobre una colchoneta.
3. Cargad despacio: 2, 4 y 5,2 kg. Aguantad 60 s en la última.
4. Descargad y buscad grietas, nudos corridos y tela rota.

**Datos**

| **Carga (kg)** | **Fuerza (N)** | **Tiempo (s)** | **¿Se mueve un nudo?** | **¿Grietas?** |
|---|---|---|---|---|
| 2 |  |  |  |  |
| 4 |  |  |  |  |
| 5,2 |  |  |  |  |
| Repetición: 5,2 |  |  |  |  |

| **Cálculo e incertidumbre** | F = m·g. Hacen falta 50/9,81 = 5,10 kg. Con una balanza de ±0,05 kg, poned al menos 5,2 kg: F = 5,2 · 9,81 = (51,0 ± 0,5) N, por encima de 50 N con seguridad. Un tirón al abrirse puede ser mayor que el peso: por eso el margen importa. |
|---|---|
| **Resultado** | <br>________________ ± ________________ unidades: ____________ |
| **Aprobado si** | Aguanta 60 s con 50 N o más, sin daños. Si se rompe, se rediseña y se repite **entero**.<br>**☐ Aprobado   ☐ No aprobado   ☐ Se repite** |
| **Foto o vídeo** | Vídeo seguido: pesar el saco, colgar, 60 s y revisar |
| **Va a la CDR en** | 6.8 Resistencia; 5 Requisitos |
| **Notas y cambios** |  |

# Ficha 9. Resistencia a 20 g

> Fecha: ____________ Lugar: ______________________ Quién mide: ______________________________<br>Quién repasa: ________________________ Nuestra predicción: __________________________________

| **Pregunta** | **¿Sigue entero y funcionando tras el lanzamiento?** |
|---|---|
| **Requisito** | R9: hasta 20 g. **[PENDIENTE: que el mentor acepte el método]** |
| **Material** | CanSat, 7,0 kg de peso, espuma, regla, cámara lenta y báscula |
| **Seguridad** | Manos y pies fuera. Sin tapón. Si la celda recibe un golpe directo, se retira. No hagáis girar el CanSat con una cuerda. |

**Pasos**

1. **A. Carga quieta.** Con el cuerpo de pie y sin batería, apoyad 7,0 kg repartidos sobre la tapa durante 60 s.
2. **B. Frenada.** Con un bulto igual, dejad caer desde 0,50 m sobre espuma y medid en el vídeo cuánto se hunde (d). Cambiad la espuma hasta que d sea 2,5 cm o menos.
3. Repetid B con el CanSat encendido: B1 y B2 de pie, B3 de lado.
4. Abridlo y buscad piezas sueltas.

**Datos**

| **Prueba** | **Altura h (m)** | **Hundimiento d (m)** | **Frenada (g)** | **¿Reinicio?** | **¿Algo suelto?** |
|---|---|---|---|---|---|
| A |  |  |  |  |  |
| B1 |  |  |  |  |  |
| B2 |  |  |  |  |  |
| B3 |  |  |  |  |  |

| **Cálculo e incertidumbre** | A: F = 20·m·g = 20 · 0,35 · 9,81 = 69 N, el peso de 7,0 kg. B: frenada media ≈ h/d veces g; 0,50/0,025 = 20 g. Incertidumbre: u(a)/a = √((u(h)/h)² + (u(d)/d)²); con d = 2,5 ± 0,5 cm es un 20 %, o sea, (20 ± 4) g. Es una frenada **media**: el pico es mayor. No equivale a un cohete; decidlo en la CDR. |
|---|---|
| **Resultado** | <br>________________ ± ________________ unidades: ____________ |
| **Aprobado si** | Tres frenadas de 20 g o más, sin reinicios, nada suelto y los ensayos 1, 2 y 4 siguen bien.<br>**☐ Aprobado   ☐ No aprobado   ☐ Se repite** |
| **Foto o vídeo** | Cámara lenta con la regla a la vista y fotos del interior |
| **Va a la CDR en** | 6.8 Resistencia; 5 Requisitos |
| **Notas y cambios** |  |

# Ficha 10. Generador: polaridad, tensión y estabilidad

> Fecha: ____________ Lugar: ______________________ Quién mide: ______________________________<br>Quién repasa: ________________________ Nuestra predicción: __________________________________

| **Pregunta** | **¿Da el generador una tensión que podamos usar?** |
|---|---|
| **Requisito** | No lo piden las bases. Misión secundaria (P2 y P4) |
| **Material** | Montaje de banco, `09_propulsor_banco`, polímetro, varilla de descarga y protocolo firmado |
| **Seguridad** | **ALTA TENSIÓN. Solo con el mentor y el protocolo firmado.** Quitar tapón, 30 s y descargar antes de tocar. |

**Pasos**

1. Desconectado y descargado: medid si el negativo de entrada y el retorno de alta tensión están unidos.
2. `cero` y `pulso 3`: comprobad los signos.
3. Con el tapón quitado, ajustad la entrada a 9,0 V. Seguid el protocolo, poned el tapón y haced `pulso 300`. Repetid **todo** a 10, 11 y 12 V.
4. Para la corriente de entrada, conectad el polímetro en serie (escala de 10 A) con el tapón quitado.

**Datos**

| **Entrada (V)** | **V a 0 min (V)** | **V a 5 min (V)** | **I del hilo (µA)** | **I de entrada (A)** | **Variación (%)** |
|---|---|---|---|---|---|
| 9,0 |  |  |  |  |  |
| 10,0 |  |  |  |  |  |
| 11,0 |  |  |  |  |  |
| 12,0 |  |  |  |  |  |

| **Cálculo e incertidumbre** | Variación (%) = 100 · (V máx − V mín)/V media. La tensión tiene ±1,5 % por las resistencias del divisor; ese error es igual en todas las medidas y no afecta a la variación. Potencia de entrada P = V·I. |
|---|---|
| **Resultado** | <br>________________ ± ________________ unidades: ____________ |
| **Aprobado si** | Tensión negativa y corriente positiva. Con 12 V llega a 6 kV o más y varía menos del 2 % en 5 min. La entrada no pasa de 0,1 A.<br>**☐ Aprobado   ☐ No aprobado   ☐ Se repite** |
| **Foto o vídeo** | Foto del montaje **apagado** y el texto del monitor serie |
| **Va a la CDR en** | 6.3 Generador |
| **Notas y cambios** |  |

# Ficha 11. Empuje y corriente a presión normal

> Fecha: ____________ Lugar: ______________________ Quién mide: ______________________________<br>Quién repasa: ________________________ Nuestra predicción: __________________________________

| **Pregunta** | **¿Cuánto empuja el propulsor?** |
|---|---|
| **Requisito** | Misión secundaria: datos y evaluación (apartado 3.2) |
| **Material** | Cabeza del propulsor sobre soporte aislante de 10 cm, balanza de 0,001 g, caja contra corrientes, programa `09` |
| **Seguridad** | **ALTA TENSIÓN. Solo con el mentor y el protocolo firmado.** No pongáis la balanza cerca del hilo: 20 mm de aire como mínimo. |

**Pasos**

1. Fijad antes la separación (P3): chispa más un 25 %.
2. Comprobad la balanza con una pesa conocida.
3. Alternad 10 s apagado, `pulso 10` y 10 s apagado. Diez veces.
4. Copiad cada línea `CAL` y añadid el empuje en mN.

**Datos**

| **Ciclo** | **Apagado antes (g)** | **Encendido (g)** | **Apagado después (g)** | **Empuje (mN)** | **I (µA)** | **V (V)** |
|---|---|---|---|---|---|---|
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

| **Cálculo e incertidumbre** | Δm = \|encendido − media de los dos apagados\|. T (mN) = Δm (g) · 9,807. Media y u(T) = s/√10. T/I: u(T/I)/(T/I) = √((u(T)/T)² + (u(I)/I)²). Teoría: T/I = d/µ = 0,012/(2,26·10⁻⁴) = 53 N/A a 1,14 kg/m³ (calculado, movilidad supuesta; aquí T es el empuje). Con 20 µA serían 1,1 mN, unos 0,11 g. |
|---|---|
| **Resultado** | <br>________________ ± ________________ unidades: ____________ |
| **Aprobado si** | Diez ciclos sin chispa y empuje mayor que 3 · u(T). Que no coincida con la teoría **no es suspender**: hay que explicarlo.<br>**☐ Aprobado   ☐ No aprobado   ☐ Se repite** |
| **Foto o vídeo** | Foto del montaje apagado, CSV y gráfica de empuje frente a corriente con barras de error |
| **Va a la CDR en** | 6.5 Empuje y densidad; 7 Análisis de los datos |
| **Notas y cambios** |  |

# Ficha 12. Campana de vacío: empuje y densidad

> Fecha: ____________ Lugar: ______________________ Quién mide: ______________________________<br>Quién repasa: ________________________ Nuestra predicción: __________________________________

| **Pregunta** | **¿Baja el empuje por unidad de corriente en la misma proporción que la densidad?** |
|---|---|
| **Requisito** | Misión secundaria: nuestra hipótesis (P6) |
| **Material** | Campana, bomba, propulsor, balanza, BME280 dentro y paso de cables. **[PENDIENTE: saber si el instituto la tiene y si cabe todo]** |
| **Seguridad** | **ALTA TENSIÓN. Solo con el mentor y el protocolo firmado.** A menos presión salta antes la chispa: si salta, no bajéis más. Gafas por la campana. |

**Pasos**

1. Medid a la presión del día (930-950 hPa).
2. Bajad por escalones hasta unos 800 hPa. Esperad 2 min en cada uno.
3. En cada escalón, tres `pulso 10`.
4. Volved a la presión inicial y repetid: así se ve si algo ha cambiado.

**Datos**

| **Presión (hPa)** | **T (°C)** | **ρ (kg/m³)** | **T/I 1 (mN/µA)** | **T/I 2 (mN/µA)** | **T/I 3 (mN/µA)** | **Media ± u** |
|---|---|---|---|---|---|---|
| Del día: ____ |  |  |  |  |  |  |
| 900 |  |  |  |  |  |  |
| 870 |  |  |  |  |  |  |
| 840 |  |  |  |  |  |  |
| 800 |  |  |  |  |  |  |
| Del día otra vez |  |  |  |  |  |  |

| **Cálculo e incertidumbre** | ρ = p/(287·T). En T/I, T es el empuje. El modelo es T/I = a·ρⁿ, y la teoría dice n = 1. `python ground-station/ensayo_vacio.py ensayo.csv` da n y su incertidumbre. Se compara: ¿está el 1 dentro de n ± 2u? De 940 a 800 hPa, ρ baja un 15 %: el empuje cambiaría de 0,11 g a 0,09 g, unos 16 pasos de la balanza. |
|---|---|
| **Resultado** | <br>________________ ± ________________ unidades: ____________ |
| **Aprobado si** | Al menos cuatro densidades con tres repeticiones y sin chispas. La medida final coincide con la inicial dentro del error. **El valor de n no aprueba ni suspende.**<br>**☐ Aprobado   ☐ No aprobado   ☐ Se repite** |
| **Foto o vídeo** | Foto de la campana, CSV y la gráfica del programa |
| **Va a la CDR en** | 6.5 Empuje y densidad; 7 Análisis de los datos |
| **Notas y cambios** |  |

# Ficha 13. Viento y conducto

> Fecha: ____________ Lugar: ______________________ Quién mide: ______________________________<br>Quién repasa: ________________________ Nuestra predicción: __________________________________

| **Pregunta** | **¿Cambia el viento de la caída lo que medimos?** |
|---|---|
| **Requisito** | Misión secundaria: limitaciones del experimento (P5) |
| **Material** | Propulsor en banco, ventilador, anemómetro, conducto impreso y programa `09` |
| **Seguridad** | **ALTA TENSIÓN. Solo con el mentor y el protocolo firmado.** El ventilador, sujeto y a más de 30 cm; nada suelto que pueda volar. |

**Pasos**

1. Medid el viento con el anemómetro en el sitio del propulsor, **antes** de encender.
2. Buscad la distancia a la que hay 9 m/s.
3. `pulso 10` tres veces en cada caso de la tabla.
4. Alternad con viento y sin viento.

**Datos**

| **Caso** | **Viento (m/s)** | **I 1 (µA)** | **I 2 (µA)** | **I 3 (µA)** | **Media ± u (µA)** | **V (V)** |
|---|---|---|---|---|---|---|
| Sin conducto, sin viento |  |  |  |  |  |  |
| Sin conducto, de frente |  |  |  |  |  |  |
| Sin conducto, de lado |  |  |  |  |  |  |
| Con conducto, sin viento |  |  |  |  |  |  |
| Con conducto, de frente |  |  |  |  |  |  |
| Con conducto, de lado |  |  |  |  |  |  |

| **Cálculo e incertidumbre** | Cambio (%) = 100 · (I con viento − I sin viento)/I sin viento. u(diferencia) = √(u₁² + u₂²). Si la diferencia es menor que 2 · u, no podemos decir que haya cambio. Comparadlo con el 2-3 % que cambiaría la corriente en un vuelo bajo (estimado). |
|---|---|
| **Resultado** | <br>________________ ± ________________ unidades: ____________ |
| **Aprobado si** | Los seis casos medidos tres veces. El conducto sirve si reduce el cambio debido al viento.<br>**☐ Aprobado   ☐ No aprobado   ☐ Se repite** |
| **Foto o vídeo** | Foto con el anemómetro y tabla de datos |
| **Va a la CDR en** | 6.6 Viento e interferencias |
| **Notas y cambios** |  |

# Ficha 14. Interferencias

> Fecha: ____________ Lugar: ______________________ Quién mide: ______________________________<br>Quién repasa: ________________________ Nuestra predicción: __________________________________

| **Pregunta** | **¿Estropea el propulsor la radio o los sensores?** |
|---|---|
| **Requisito** | R10, y objetivo 4 del PDR (P7) |
| **Material** | Banco con `09`; otra placa con `06_radio_cansat` y su antena; estación con `06_radio_tierra` a 2 m |
| **Seguridad** | **ALTA TENSIÓN. Solo con el mentor y el protocolo firmado.** No mováis placas ni antenas con el tapón puesto. |

**Pasos**

1. Pegad la segunda placa al propulsor, sin que entre en los 20 mm de alta tensión.
2. Contad tramas 5 min con todo apagado.
3. Repetid 5 min con pulsos de alta tensión.
4. Con `estado`, comparad presión y temperatura antes y después. Alternad tres veces.

**Datos**

| **Propulsor** | **Tramas enviadas** | **Recibidas** | **Pérdida (%)** | **RSSI (dBm)** | **Ruido de p (Pa)** | **Reinicios** |
|---|---|---|---|---|---|---|
| Apagado 1 |  |  |  |  |  |  |
| Encendido 1 |  |  |  |  |  |  |
| Apagado 2 |  |  |  |  |  |  |
| Encendido 2 |  |  |  |  |  |  |
| Apagado 3 |  |  |  |  |  |  |
| Encendido 3 |  |  |  |  |  |  |

| **Cálculo e incertidumbre** | Pérdida p = 1 − recibidas/enviadas y u(p) = √(p(1 − p)/n). Diferencia D = p encendido − p apagado, con u(D) = √(u₁² + u₂²). Hay interferencia clara si D es mayor que 2 · u(D). El ruido es la desviación típica de las lecturas. |
|---|---|
| **Resultado** | <br>________________ ± ________________ unidades: ____________ |
| **Aprobado si** | 0 reinicios y ningún sensor deja de contestar. Meta del equipo: la pérdida no sube más de 5 puntos.<br>**☐ Aprobado   ☐ No aprobado   ☐ Se repite** |
| **Foto o vídeo** | Foto apagado y los registros de las dos placas |
| **Va a la CDR en** | 6.6 Viento e interferencias |
| **Notas y cambios** |  |

# Ficha 15. Ensayo general

> Fecha: ____________ Lugar: ______________________ Quién mide: ______________________________<br>Quién repasa: ________________________ Nuestra predicción: __________________________________

| **Pregunta** | **¿Sabemos hacerlo todo, en orden y a tiempo?** |
|---|---|
| **Requisito** | R5, R11, R15 y apartado 7 (inspección y lanzamiento) |
| **Material** | CanSat completo, estación de tierra, caja del día, lista de comprobación y cronómetro |
| **Seguridad** | Sin tapón de armado. Para la suelta valen las normas del ensayo 7. |

**Pasos**

1. Inspección: otro compañero revisa medidas, masa, S1, S2, frecuencia y paracaídas.
2. Encended, esperad el pitido y comprobad que llegan tramas.
3. Soltad como en el ensayo 7, con el mentor.
4. Recuperad, apagad, copiad los datos y sacad la gráfica de altura.
5. Repetidlo otro día. Cada uno hace la tarea de otro.

**Datos**

| **Fase** | **Previsto (min)** | **Ensayo 1 (min)** | **Ensayo 2 (min)** | **Fallos y quién los arregla** |
|---|---|---|---|---|
| Inspección |  |  |  |  |
| Encendido y radio |  |  |  |  |
| Suelta y recuperación |  |  |  |  |
| Copia de datos |  |  |  |  |
| Gráfica y conclusión |  |  |  |  |
| Total |  |  |  |  |

| **Cálculo e incertidumbre** | Tiempo total y diferencia entre los dos ensayos. Desde 8 m, la altura del BME280 tiene un ruido parecido a 1 m y el programa graba 5 filas/s: sirve para probar el método, no para medir la velocidad con precisión. |
|---|---|
| **Resultado** | <br>________________ ± ________________ unidades: ____________ |
| **Aprobado si** | Dos ensayos seguidos sin fallos graves, datos en la tarjeta **y** en el portátil, y gráfica hecha. Tiempo máximo de preparación [PENDIENTE: lo fija la organización].<br>**☐ Aprobado   ☐ No aprobado   ☐ Se repite** |
| **Foto o vídeo** | Vídeo completo, lista firmada por quien revisa y los dos CSV |
| **Va a la CDR en** | 8 Operaciones de la misión |
| **Notas y cambios** |  |
