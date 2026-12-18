# Especificación del CanSat con propulsor iónico (EHD)

Estado: **visto bueno de Ricardo el 2026-12-17**, con la condición de comprobar el peso (hecho: ver «Reparto de masa») · Versión 2

Este documento recoge lo que se ha decidido, por qué y qué falta por medir. El esquema y el código salen de aquí. Las cifras marcadas con **(est.)** son cálculos o datos de vendedores, no medidas nuestras.

## Resumen

Un CanSat que baja en paracaídas mide temperatura, presión y humedad y las envía por radio una vez por segundo. En la parte inferior lleva un propulsor iónico: un hilo a unos −6 a −8 kV y un anillo de aluminio a masa. Durante la caída se enciende y se apaga cada 2 s, y se miden su corriente y su tensión. La pregunta es cómo cambia su funcionamiento cuando el aire es menos denso.

- **En vuelo** se comprueba cómo cambian la corriente y la tensión con la densidad.
- **En tierra**, en una campana de vacío, se mide el empuje. Esa es la prueba que responde de verdad a la hipótesis.

## Requisitos oficiales que hay que cumplir

Fuente: [bases CanSat Spain 2026-2027](https://esero.es/wp-content/uploads/2026/09/bases-del-desafio-cansat-2026-2027.pdf), apartado 4.

| Requisito | Qué piden | Cómo se cumple |
|---|---|---|
| R1 | Lata de 115 × 66 mm. Antenas, enganches y paracaídas plegado: hasta 45 mm más de alto, nunca por los lados | Cuerpo de 66 mm por fuera y 63,6 mm por dentro (pared de 1,2 mm). La antena va plegada con el paracaídas |
| R2 | 300-350 g con paracaídas | 287 g más unos 13-25 g de lastre (est.); 348 g en el peor caso |
| R3 | Sin LiPo, explosivos ni materiales inflamables o peligrosos | Batería 18650 de ion-litio con cuerpo metálico, protección y fusible. La alta tensión se consulta por escrito (P1) |
| R4 | 4 horas encendido, batería fácil de cambiar | Consumo de 0,21 A (est.); una 18650 de 3 Ah da unas 13 h (est.) |
| R5 | Interruptor general accesible | Interruptor deslizante en la tapa superior |
| R7 | La unión del paracaídas aguanta 50 N | Ensayo con un peso de 5,1 kg |
| R8 | Entre 8 y 12 m/s, vuelo de 120 s como máximo (recomendado) | 9 m/s: entre 55 s (500 m) y 111 s (1.000 m) |
| R9 | Aguantar 20 g | Placas atornilladas, cables sujetos y barniz en los ajustes |
| R10 | Frecuencia de radio modificable | Se cambia en una línea de `config.h` o por USB sin recompilar |
| R11 | Control accesible para activar o desactivar la radio | Segundo interruptor en la tapa superior |
| R12 | Datos identificables | Cada trama lleva el identificador del equipo y un código de control |
| R13 | Ayuda para encontrarlo (recomendado) | GPS y zumbador |
| R14 | 500 € como máximo en lo que vuela | Unos 110-130 € (est.) |

## Cambios respecto al PDR

1. La tensión baja de 15-20 kV a 6-8 kV. Con más tensión no caben las distancias de seguridad.
2. Además de la corriente se mide la tensión.
3. El generador de 3,7 V se sustituye por un módulo ionizador de 12 V.
4. El propulsor va dentro de un conducto.
5. Se añade el ensayo de empuje a baja presión.
6. La balanza debería ser de 0,001 g en vez de 0,01 g. El empuje previsto es de solo 0,1-0,2 g (est.), y con 0,01 g cada lectura tendría un error del 5-10 %, tan grande como el efecto buscado.

## Diseño técnico

### Propulsor

| Dato | Valor | Motivo |
|---|---|---|
| Hilo emisor | Nicrom de **0,05 mm**, en hexágono de unos 126 mm de perímetro | Con 0,1 mm el efecto corona empezaría hacia 6 kV (est.) y quizá no arrancase |
| Colector | Anillo de 45 mm de diámetro, de tubo de aluminio de 4 mm, sin aristas | Las aristas favorecen las chispas |
| Separación | **12 mm**, regulable de 8 a 18 mm con varillas de nailon | Se fija en P3 con un 25 % de margen frente a la chispa |
| Posición | Hilo por dentro y anillo, a masa, en el lado de la tapa inferior | Lo que queda más cerca de los dedos no tiene tensión |
| Espacio libre sobre el hilo | 20 mm como mínimo hasta la placa que lo separa de la electrónica | La corriente debe ir al anillo, no a la electrónica |
| Conducto | Los 40 mm inferiores del propio cuerpo, con rejilla abajo y salidas laterales en laberinto | Un tubo abierto por los dos lados no frena el viento. Usar el cuerpo como conducto ahorra unos 12 g |
| Corriente prevista | 10-50 µA (est.) | Fórmulas de Peek y de Townsend |
| Empuje previsto | 1-2 mN, es decir, 0,1-0,2 g (est.) | T = I·d/µ |

### Medida de la corriente y la tensión

- **Corriente:** resistencia de 1 kΩ entre el anillo y una referencia de 1,65 V. A 50 µA caen 50 mV. El conversor ADS1115 distingue 0,008 µA.
- **Tensión:** dos resistencias de 1 GΩ en serie y una de 100 kΩ. A 8 kV circulan 4 µA. Al apagar, ese mismo camino descarga el módulo.
- **Por qué hace falta la referencia de 1,65 V:** el ionizador da tensión negativa y el ADS1115 no admite entradas por debajo de 0 V.
- **Protección:** resistencias en serie con las entradas, diodos y un supresor de picos. Una resistencia de 1 MΩ en el cable de alta tensión limita la corriente si salta una chispa.

### Ritmo de medida

- 50 medidas por segundo de corriente y tensión y 25 de presión en la microSD.
- 1 trama por segundo por radio.
- Ciclo del propulsor: 2 s encendido y 2 s apagado. Son entre 13 y 27 ciclos por vuelo.

### Alimentación

Una 18650 → placa de protección → fusible → interruptor general. A partir de ahí hay dos ramas:

1. **Electrónica:** elevador fijo a 5 V → regulador de la placa ESP32 → 3,3 V para todos los módulos.
2. **Propulsor:** tapón de armado → fusible → elevador a 12 V → dos transistores en serie → módulo ionizador.

**El corte se hace en el lado positivo de los 12 V**, con dos transistores IRF9540N. La masa del ionizador queda siempre unida a la del CanSat. Si el corte se hiciera hacia masa, bastaría con que el apantallado o el retorno de alta tensión tocasen la masa para saltarse los dos transistores. Con el corte en el positivo, ese mismo contacto no enciende nada y un cortocircuito de los 12 V a masa hace saltar el fusible.

La tensión regulada de 12 V es imprescindible. Si el módulo colgase de la batería, su tensión bajaría con la carga y taparía el efecto buscado.

### Radio

- Módulo LoRa Ra-02 (SX1278), 433 MHz por defecto, 10 mW, SF7, 125 kHz.
- Tramas de 40 bytes: 82 ms en el aire por segundo, un 8,2 %. El límite habitual en la banda es del 10 %.
- La única orden que acepta el CanSat es **apagar el propulsor**. No existe ninguna orden para encenderlo.
- Con la antena Yagi hay que bajar la potencia de tierra a 5 dBm para no pasar de 10 mW radiados.
- Antena del CanSat: hilo flexible de 165 mm sujeto a una cuerda del paracaídas.

### Estados del vuelo

| Estado | Cuándo se entra | Propulsor |
|---|---|---|
| ESPERA | Al encender | Apagado |
| ASCENSO | Más de 50 m sobre el punto de salida durante 1 s (25 m en el perfil bajo) | Apagado |
| DESCENSO | Ha bajado 10 m desde el máximo y cae a más de 5 m/s durante 1 s (5 m y 0,5 s en el perfil bajo) | Ciclos, si se cumplen todas las condiciones |
| ATERRIZADO | Altura estable durante 10 s, o 300 s de descenso | Apagado para siempre |

El umbral de 5 m/s evita confundir la bajada de un dron con la suelta. Si la organización usa un dron, hay que preguntar a qué velocidad baja (P12).

### Si el lanzamiento es bajo (100-120 m)

Los lanzamientos autonómicos pueden hacerse con dron, y entonces casi todo cambia:

| Altura de suelta | Cambio de densidad | Tiempo de caída a 9 m/s | Ciclos útiles de 4 s | Ciclos útiles de 1 s (perfil bajo) |
|---|---|---|---|---|
| 100 m | 1,0 % | 11 s | 1 | 7 |
| 120 m | 1,2 % | 13 s | 1-2 | 9 |
| 500 m | 4,8 % | 56 s | 12 | 51 |
| 1.000 m | 9,4 % | 111 s | 26 | 107 |

Con un 1 % de densidad, la corriente cambiaría sobre un 2-3 % (est.). Eso es parecido a lo que pueden causar la humedad o una variación del 1 % en la tensión. **En un vuelo de 100 m no se podría comprobar la hipótesis.** El plan para ese caso es:

1. Elegir el **perfil bajo** por USB (`perfil bajo`), sin recompilar: ciclos de 0,5 s encendido y 0,5 s apagado, ASCENSO a partir de 25 m y apagado por debajo de 15 m.
2. Cambiar el objetivo del vuelo: demostrar que el propulsor funciona cayendo, medir cuánto se repiten los ciclos y comprobar que no estropea la radio ni los sensores.
3. Responder a la hipótesis con el ensayo en la campana de vacío, que no depende de la altura del vuelo.

## Seguridad

El propulsor solo funciona si se cumple **todo** a la vez:

1. El tapón de armado está puesto. Sin él, el generador no tiene corriente aunque falle el programa.
2. Los dos transistores reciben sus órdenes separadas. Una resistencia en cada puerta los mantiene apagados durante el arranque.
3. El estado es DESCENSO, cae a más de 3 m/s y la altura supera los 30 m (15 m en el perfil bajo).
4. Han pasado menos de 180 s desde el primer encendido.
5. El sensor de presión funciona, la batería supera 3,3 V y la corriente y la tensión están dentro de los límites.
6. No ha llegado la orden de apagado.

Además:

- Si el programa se bloquea, el vigilante reinicia la placa. Los transistores quedan abiertos y no se vuelve a encender en ese vuelo.
- Un LED rojo conectado directamente a la línea de armado indica que el tapón está puesto, sin depender del programa.
- El programa de vuelo **no tiene modo de banco**. Para las pruebas en el taller hay un programa aparte.
- Antes de tocar nada: quitar el tapón, esperar 30 s y tocar el hilo con la varilla de descarga conectada a masa.
- Pruebas siempre con el mentor, en un lugar ventilado y lejos de materiales inflamables.

## Estación de tierra

Segundo ESP32 DevKit, otro Ra-02 y una antena Yagi de 3 elementos. Se conecta por USB al portátil. Un programa en Python guarda todo en CSV, dibuja las gráficas en directo y tiene un botón para apagar el propulsor.

## Reparto de masa (est.)

Detalle pieza a pieza en `hardware/masa.csv`. Se recalcula con `python tools/masa.py`.

| Parte | Masa nominal |
|---|---|
| Batería, protección y fusible | 50,0 g |
| Electrónica, placas perforadas y cables | 76,3 g |
| Alta tensión | 49,5 g |
| Propulsor | 6,0 g |
| Estructura de PLA y tornillería | 90,0 g |
| Paracaídas y enganche | 15,0 g |
| **Total** | **286,8 g** |

| Caso | Masa |
|---|---|
| Todas las piezas en su mínimo | 241,7 g |
| Intervalo probable | 276-301 g |
| Todas las piezas en su máximo | 347,9 g |

**Conclusión:** el diseño cabe en los 350 g incluso en el peor caso, aunque entonces solo sobran 2 g. Lo más probable es que haya que añadir lastre hasta unos 310 g. Casi la mitad de las masas son estimaciones, así que hay que pesar cada pieza al recibirla (P9) y apuntarla en `hardware/masa.csv`.

Si sobrase peso, los recortes previstos son: quitar una varilla de acero (6 g), adelgazar los soportes (4-6 g) o usar una celda 18500 (unos 13 g menos).

Altura: 40 mm para el propulsor y 73 mm para la electrónica. La batería (65 mm sin protección incorporada) cabe de pie solo con un soporte impreso; los soportes comerciales miden unos 77 mm. Por eso la protección va en una placa aparte.

## Pendiente de medir o consultar

| ID | Qué falta | Prueba que lo resuelve | Fecha límite |
|---|---|---|---|
| P1 | Permiso de la organización para volar con alta tensión | Consulta por escrito del mentor. Plan B: volar sin tapón de armado | **15-01-2027** |
| P2 | Tensión real y estabilidad del ionizador | Medir con el divisor durante 5 min a 9, 10, 11 y 12 V. Sirve si llega a 6 kV con carga y varía menos del 2 % | 20-01-2027 |
| P3 | Separación definitiva del hilo | Acercar hasta que salte la chispa y alejar un 25 % | 31-01-2027 |
| P4 | Polaridad y masa del ionizador | Comprobar si el cable negativo de entrada es también el retorno de alta tensión | 20-01-2027 |
| P5 | Influencia del viento y del conducto | Repetir la medida con un ventilador a 9 m/s, con y sin conducto | 28-02-2027 |
| P6 | Empuje frente a densidad | Ensayo en campana de vacío entre 1.013 y 860 hPa. Antes, confirmar que el instituto la tiene y que cabe todo | 28-02-2027 |
| P7 | Interferencias | Comparar tramas perdidas y ruido de los sensores con el propulsor encendido y apagado | 28-02-2027 |
| P8 | Que todo quepa en la lata | Montaje virtual en Onshape con las medidas reales de los módulos | 31-01-2027 |
| P9 | Autonomía y masa reales | 4 h encendido y pesar cada parte | 28-02-2027 |
| P10 | Frecuencia asignada | La comunica la organización | Antes del lanzamiento |
| P11 | Límite legal vigente en 433 MHz | Consultar la nota UN-30 del CNAF en la web del Ministerio | 31-01-2027 |
| P12 | Altura y medio del vuelo autonómico (dron, cohete, globo) y velocidad de bajada del dron | Preguntar junto con P1. Por debajo de unos 250 m se usa el perfil bajo | **15-01-2027** |

## Decisions Log

| ID | Topic | Decision | Rationale | Source | Date |
|---|---|---|---|---|---|
| D1 | Placa | ESP32 DevKit de 30 pines (Ricardo ya tiene una) | Dos núcleos, 3,3 V y pines suficientes. Descartados: Arduino Nano (poca memoria, 5 V) y Pico (dos tipos de código) | Interview | 2026-12-17 |
| D2 | Generador | Ionizador de 12 V, −6 a −8 kV anunciados; 2 unidades | Da tensión continua y cuesta unos 10 €. Descartados: módulo de 3,7 V (da pulsos) y XP Power Q101N-5 (unos 420 dólares y sin existencias) | Interview | 2026-12-17 |
| D3 | Medida | Corriente y tensión | Un 1 % menos de tensión baja la corriente un 4 % (est.). Descartado: solo corriente | Interview | 2026-12-17 |
| D4 | Posición del propulsor | Abajo y dentro de un conducto | Medidas con menos viento. Descartados: abierto al aire (era lo recomendado) y arriba | Interview | 2026-12-17 |
| D5 | Seguro físico | Tapón de armado y dos transistores | Visible e independiente del programa. Descartados: sensor en el paracaídas e interruptor deslizante | Interview | 2026-12-17 |
| D6 | Órdenes por radio | Solo apagar el propulsor | Más seguridad sin coste. Descartados: solo bajada y cambio de ajustes | Interview | 2026-12-17 |
| D7 | Antena de tierra | Yagi de 3 elementos | Más señal. Descartada: vertical | Interview | 2026-12-17 |
| D8 | Montaje | Solo placa perforada | Barato y sin esperas. Descartada: PCB propia (era lo recomendado para febrero). Por eso todas las piezas son de patillas o módulos | Interview | 2026-12-17 |
| D9 | Ensayo a baja presión | Sí, con campana de vacío del instituto | En vuelo el empuje no se puede medir | Interview | 2026-12-17 |
| D10 | Plan B | Volar sin el tapón de armado | No obliga a rediseñar nada | Interview | 2026-12-17 |
| D11 | Programas | KiCad instalado; compilador y librerías dentro del proyecto | Autorizado por Ricardo | Interview | 2026-12-17 |
| D12 | Batería | Una 18650 con placa de protección aparte | Decisión técnica: sobra autonomía. Descartadas: dos baterías (46 g más) y celda protegida (no cabe de pie) | Interview | 2026-12-17 |
| D13 | Hilo y separación | 0,05 mm y 12 mm | Decisión técnica: con 6-8 kV un hilo más grueso quizá no arranque | Interview | 2026-12-17 |
| D14 | GPS | Beitian BN-220, por puerto serie | Decisión técnica: 5,3 g y 22 × 20 × 6 mm. Descartado: GY-NEO6MV2, que pesa 16-22 g. El código usa el formato estándar NMEA y admite los dos | Interview | 2026-12-17 |
| D15 | Balanza | 0,001 g en vez de 0,01 g | Decisión técnica propuesta: el empuje previsto es de 0,1-0,2 g. No cuenta en los 500 € | Interview | 2026-12-17 |
| D16 | Corte del generador | Dos transistores en el lado positivo de los 12 V | Un contacto entre el retorno y masa no puede saltarse el seguro. Descartado: corte hacia masa | Red Team | 2026-12-17 |
| D17 | Vuelo bajo | Perfil bajo con ciclos de 1 s, elegible por USB | Con 100-120 m solo habría 1-2 ciclos de 4 s y un 1 % de cambio de densidad | Red Team | 2026-12-17 |
| D18 | Peso | Pared de 1,2 mm, GPS BN-220 y lastre hasta unos 310 g | Condición de Ricardo para el visto bueno: 348 g en el peor caso | Interview | 2026-12-17 |

## Dependency Graph & Implementation Order

1. Pines y constantes (`config.h`) → esquema y código.
2. Esquemas de KiCad → comprobación eléctrica → PDF, lista de materiales y tabla de pines.
3. Lógica de vuelo sin hardware → tests en el ordenador.
4. Programa de vuelo, receptor y programas de prueba → compilación.
5. Programa del portátil y simulador → tests.
6. Guía de montaje y pruebas.

En el taller, el orden es P2 y P4 → P3 → P5 y P6 → integración → P7 y P9.
