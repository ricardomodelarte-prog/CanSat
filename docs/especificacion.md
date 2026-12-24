# Especificación del CanSat con propulsor iónico (EHD)

Estado: **visto bueno de Ricardo el 2026-12-17**, con la condición de comprobar el peso (hecho: ver «Reparto de masa») · Versión 4 (24-12-2026: Ricardo decide usar **dos PCB a medida** en vez de placas perforadas, ver [Cambios de la versión 4](#cambios-de-la-versión-4))

Este documento recoge lo que se ha decidido, por qué y qué falta por medir. El esquema y el código salen de aquí. Las cifras marcadas con **(est.)** son cálculos o datos de vendedores, no medidas nuestras. **No hay nada comprado, montado ni ensayado.**

> **⚠️ Todo es calculado.** Las cifras de masa y tamaño son de la **v1.2** de las placas, de **1,0 mm** (D8). Hasta pesar y medir las piezas son provisionales: **(prov.)**. **No se pide ni la v1.0**, que tenía mal cuatro huellas, **ni la v1.1**, que es de 1,6 mm y no entra en el núcleo. La v1.2 se pide solo después de medir las piezas (P13).

## Resumen

Un CanSat que baja en paracaídas mide temperatura, presión y humedad y las envía por radio una vez por segundo. En la parte inferior lleva un propulsor iónico: un hilo a unos −6 a −8 kV y un anillo de aluminio a masa. Durante la caída se enciende y se apaga cada 2 s, y se miden su corriente y su tensión. La pregunta es cómo cambia su funcionamiento cuando el aire es menos denso.

- **En vuelo** se comprueba cómo cambian la corriente y la tensión con la densidad.
- **En tierra**, en una campana de vacío, se mide el empuje. Esa es la prueba que responde de verdad a la hipótesis.

## Requisitos oficiales que hay que cumplir

Fuente: [bases CanSat Spain 2026-2027](https://esero.es/wp-content/uploads/2026/09/bases-del-desafio-cansat-2026-2027.pdf), apartado 4.

| Requisito | Qué piden | Cómo se cumple |
|---|---|---|
| R1 | Lata de 115 × 66 mm. Antenas, enganches y paracaídas plegado: hasta 45 mm más de alto, nunca por los lados | Cuerpo de 66 mm por fuera y 63,6 mm por dentro (pared de 1,2 mm), de 115 mm de alto. Por encima solo asoman la antena, las tuercas de ojo y el paracaídas: 159,5 mm en total (calculado, prov.), con un límite de 160. **Sobran solo 0,5 mm:** hay que medirlo montado |
| R2 | 300-350 g con paracaídas | 322 g (calculado, prov.); 332 g en lo peor razonable. **Si todo saliese en su máximo serían 369 g, y eso pasa de 350 g**: hay que pesar cada pieza (ver «Reparto de masa») |
| R3 | Sin LiPo, explosivos ni materiales inflamables o peligrosos | Batería 18650 de ion-litio con cuerpo metálico, placa de protección y fusibles rearmables. La alta tensión se consulta por escrito (P1) |
| R4 | 4 horas encendido, batería fácil de cambiar | Consumo de 0,21 A (est.); una 18650 de 3 Ah da unas 13 h (est.) |
| R5 | Interruptor general accesible | Interruptor deslizante en la tapa superior |
| R7 | La unión del paracaídas aguanta 50 N | El tirón va del paracaídas a dos tuercas de ojo y de ahí a dos varillas M3 de acero, no al plástico. Factor de seguridad de 5,4 (calculado). Ensayo con un peso de 5,1 kg |
| R8 | Entre 8 y 12 m/s, vuelo de 120 s como máximo (recomendado) | 9 m/s: entre 56 s (500 m) y 111 s (1.000 m) |
| R9 | Aguantar 20 g | Las placas van metidas en carriles, con topes en la tapa superior; ya no van atornilladas. Cables sujetos. Factor de seguridad más bajo: 4,1 (calculado). Falta el ensayo |
| R10 | Frecuencia de radio modificable | Por USB, sin recompilar, dentro de 433,175-434,665 MHz. El Ra-02 solo funciona en 410-525 MHz: si la organización asignase 868 MHz habría que cambiar de módulo (ver [Radio](#radio)) |
| R11 | Control accesible para activar o desactivar la radio | Segundo interruptor en la tapa superior |
| R12 | Datos identificables | Cada trama lleva el identificador del equipo y un código de control |
| R13 | Ayuda para encontrarlo (recomendado) | GPS y zumbador |
| R14 | 500 € como máximo en lo que vuela | 395,84 € según la [lista de materiales](../hardware/lista-de-materiales.md) (calculado, sin envíos, precios de tienda leídos el 23 y el 24-12-2026): sobran 104,16 €. De ellos, 16,00 € (4 %) son precios estimados. Que los envíos no cuentan lo suponemos nosotros. [PENDIENTE: preguntarlo a la organización] |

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
| Separación | **12 mm**, regulable de **8 a 12 mm** con cuatro varillas de nailon | Se fija en P3 con un 25 % de margen frente a la chispa. **12 mm es el máximo:** el anillo está a 8 mm del suelo y el conducto mide 40, así que quedan 40 − 8 − 12 = **20 mm libres** sobre el hilo, justo lo que pedimos. Si P3 pide 14 mm, se imprime otra vez la base con el anillo a 6 mm (`zAnillo` = 6): 40 − 6 − 14 = 20 |
| Posición | Hilo por dentro y anillo, a masa, en el lado de la tapa inferior | Lo que queda más cerca de los dedos no tiene tensión |
| Espacio libre sobre el hilo | 20 mm como mínimo hasta la placa que lo separa de la electrónica | La corriente debe ir al anillo, no a la electrónica |
| Conducto | Los 40 mm inferiores del propio cuerpo, con rejilla abajo y salidas laterales en laberinto | Un tubo abierto por los dos lados no frena el viento. Usar el cuerpo como conducto ahorra unos 12 g |
| Corriente prevista | 10-50 µA (est.) | Fórmulas de Peek y de Townsend |
| Empuje previsto | 1-2 mN, es decir, 0,1-0,2 g (est.) | T = I·d/µ |

### Medida de la corriente y la tensión

- **Corriente:** resistencia de 1 kΩ entre el anillo y una referencia de 1,65 V. A 50 µA caen 50 mV. El conversor ADS1115 distingue 0,008 µA.
- **Tensión:** dos resistencias de 1 GΩ en serie y una de 100 kΩ. A 8 kV circulan 4 µA. Al apagar, ese mismo camino descarga el módulo.
- **Por qué hace falta la referencia de 1,65 V:** el ionizador da tensión negativa y el ADS1115 no admite entradas por debajo de 0 V.
- **Protección:** resistencias en serie con las entradas, diodos y un supresor de picos. Tres resistencias de 330 kΩ en serie (R33-R35, 990 kΩ) en el cable de alta tensión limitan la corriente si salta una chispa.

### Ritmo de medida

- 50 medidas por segundo de corriente y tensión y 25 de presión en la microSD.
- 1 trama por segundo por radio.
- Ciclo del propulsor: 2 s encendido y 2 s apagado. Son entre 12 (500 m) y 26 (1.000 m) ciclos útiles por vuelo.

### Alimentación

Una 18650 → placa de protección → fusible rearmable F1 (1,85 A) → interruptor general. A partir de ahí hay dos ramas:

1. **Electrónica:** elevador fijo a 5 V (U2, Pololu U3V16F5) → regulador de la placa ESP32 → 3,3 V para todos los módulos.
2. **Propulsor:** tapón de armado → fusible rearmable F2 (0,5 A) → elevador fijo a 12 V (U3, Pololu U3V16F12) → dos transistores en serie → módulo ionizador.

**El corte se hace en el lado positivo de los 12 V**, con dos transistores IRFU9024N (canal P, −55 V, 11 A). Aquí trabajan a 12 V y a unos 0,1 A. La masa del ionizador queda siempre unida a la del CanSat. Si el corte se hiciera hacia masa, bastaría con que el apantallado o el retorno de alta tensión tocasen la masa para saltarse los dos transistores. Con el corte en el positivo, ese mismo contacto no enciende nada y un cortocircuito de los 12 V a masa hace saltar el fusible rearmable F2.

U3 ya no se ajusta: siempre da 12 V. Para el ensayo P2, que pide de 9 a 12 V, se usa en el taller un elevador ajustable MT3608 que **no vuela**.

La tensión regulada de 12 V es imprescindible. Si el módulo colgase de la batería, su tensión bajaría con la carga y taparía el efecto buscado.

### Radio

- Módulo LoRa Ra-02 (SX1278), suelto y soldado a la PCB; el de tierra lleva placa adaptadora. 433,5 MHz por defecto, SF7, 125 kHz. Potencia: 8 dBm (6,3 mW) a la antena, para quedar por debajo de 10 mW p.r.a. aunque la antena gane algo.
- Tramas de 40 bytes: 82 ms en el aire por segundo, un 8,2 %. El límite habitual en la banda es del 10 %.
- La única orden que acepta el CanSat es **apagar el propulsor**. No existe ninguna orden para encenderlo.
- Con la antena Yagi (unos 5-6 dB, est.) la potencia de tierra baja a 2 dBm, para no pasar de 10 mW p.r.a.
- **Límite legal (P11):** la Orden ETD/625/2023 cita las notas UN-30 y UN-115 del CNAF como transposición de la decisión europea de dispositivos de corto alcance (2006/771/CE). En la banda de 433,05-434,79 MHz el límite europeo es 10 mW p.r.a. con un ciclo de trabajo de como mucho el 10 %; los 25 mW son de la banda de 868 MHz. Se diseña con el más estricto, 10 mW, hasta leer el texto vigente de la UN-30.
- **Cambiar la frecuencia:** por USB (`freq 433.900`) dentro de 433,175-434,665 MHz, que es la banda menos medio canal. El Ra-02 no puede salir de 410-525 MHz. Si la organización asignase 868 MHz haría falta: cambiar el Ra-02 por un módulo SX1276 de 868 MHz (por ejemplo, Ra-01H o RFM95W; sus patillas no son iguales y habría que volver a cablear y a dibujar el esquema), cambiar `SX1278` por `SX1276` y los límites de frecuencia en el código, una antena de 82 mm y otra Yagi. Y en 868,0-868,6 MHz el ciclo de trabajo máximo es del 1 %: una trama cada 10 s, o usar 869,4-869,65 MHz (10 %).
- Antena del CanSat: hilo flexible de 165 mm sujeto a una cuerda del paracaídas. Se une a la Ra-02 con un latiguillo de conector IPEX MHF1 (U.FL) de unos 50 mm. Se suelda solo el alma; la malla se corta y se aísla.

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
| 100 m | 0,9-1,0 % | 11 s | 1 | 8 |
| 120 m | 1,1-1,2 % | 13 s | 1 | 10 |
| 500 m | 4,6-4,9 % | 56 s | 12 | 52 |
| 1.000 m | 9,0-9,6 % | 111 s | 26 | 108 |

El cambio de densidad se calcula con la atmósfera estándar (6,5 °C menos por cada 1.000 m) desde el suelo de Madrid. No depende de la presión del suelo (930-950 hPa), sino de su temperatura: el intervalo va de un suelo a 25 °C a uno a 5 °C. Los ciclos útiles cuentan desde que se detecta la caída hasta que el propulsor se apaga cerca del suelo. Del tramo de caída se descuentan: los 10 m bajo el máximo que hacen falta para detectar la caída, más 1 s de confirmación (9 m a 9 m/s), y los 30 m finales en los que el propulsor ya va apagado. En el perfil bajo son 5 m, 0,5 s (4,5 m) y 15 m. Quedan H − 49 m (perfil normal) y H − 24,5 m (perfil bajo), que a 9 m/s se dividen en ciclos enteros de 4 s y de 1 s. Por ejemplo, a 500 m: 451 m son 50,1 s, es decir, 12 ciclos de 4 s; y 475,5 m son 52,8 s, es decir, 52 ciclos de 1 s. No se cuenta la aceleración del principio de la caída.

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

Es la suma de la versión con PCB a medida, calculada con el modelo 3D y con datos de fabricantes y vendedores. **No hay ninguna pieza pesada.** Detalle pieza a pieza en [`solucion-pcb-masa.csv`](../mecanica/render/informe/solucion-pcb-masa.csv). Está calculada con la PCB v1.2, de 1,0 mm. **Es provisional** hasta pesar cada pieza.

| Parte | Masa nominal (prov.) |
|---|---|
| Batería, protección, contactos y fusible | 48,8 g |
| Electrónica: módulos, componentes, dos PCB (14,9 g), soldaduras, cables y el conector J2 | 61,0 g |
| Alta tensión: generador, cable, resistencias y cinta de cobre | 47,4 g |
| Propulsor | 5,0 g |
| Las 8 piezas de PLA, con la caja del generador | 121,5 g |
| Varillas y tuercas de acero, silicona, barniz y pegamento | 23,3 g |
| Paracaídas y enganche | 15,0 g |
| **Total** | **322,0 g** |

| Caso | Masa (prov.) | ¿Cumple 300-350 g? |
|---|---|---|
| Todas las piezas en su mínimo | 288,0 g | Faltan 12,0 g: haría falta un poco de lastre |
| Lo normal (nominal) | **322,0 g** | Sí |
| Lo peor razonable | 332,6 g | Sí, por 17,4 g |
| Todas las piezas en su máximo | **369,4 g** | **No: sobran 19,4 g** |

**¿Qué es «lo peor razonable»?** Es muy raro que todas las piezas salgan pesadas a la vez. Por eso los márgenes no se suman tal cual: se suma la raíz de la suma de sus cuadrados. Sale 322,0 + 10,6 = 332,6 g.

**Conclusión (versión 4):** lo más probable es que cumpla, sin lastre. Pero el máximo pasa de 350 g, y la condición del visto bueno (que dé el peso) no se cumple en ese caso. Hay que **pesar cada pieza al recibirla (P9)** y rehacer la suma.

Si sobra peso, estos son los recortes previstos (calculados):

| Recorte | Quita | A cambio |
|---|---|---|
| Celda 18500 en vez de 18650 | Unos 13 g | Menos horas de batería |
| Paredes más finas en la parte alta de la caja del generador | Unos 2 g | Hay que repetir la comprobación de alta tensión |

Los dos juntos quitan unos 15 g: **no bastan para el peor caso**, que quedaría en unos 354 g. Las placas ya son de 1,0 mm: quitaron 7 g. Por eso importa pesar pronto. Quitar una varilla de acero **ya no es un recorte posible**: ahora las dos sujetan el paracaídas.

Las mismas cifras están en `hardware/masa.csv`, y `tools/masa.py` las suma.

**Altura.** El propulsor ocupa los 40 mm de abajo y el separador, 3 mm más. La electrónica va desde ahí hasta la tapa superior, a 111 mm: 68 mm. La batería mide 65 mm sin protección incorporada y va de pie en una cuna impresa. Por eso la protección va en una placa aparte.

### Placas y mecánica (prov.)

| Dato | Valor |
|---|---|
| Placas | Dos PCB de 2 caras, de 50,8 × 60,96 mm y **1,0 mm** de grueso (D8) |
| ¿Por qué 1,0 mm? | Quita unos 7 g y en JLCPCB cuesta lo mismo que 1,6. Aguanta de sobra: factor de seguridad de 78 a 20 g (calculado). A cambio, se dobla casi 4 veces más al vibrar. Por eso cada placa se fija con cuatro puntos de silicona neutra |
| Ranura del núcleo | 1,4 mm. Se comprueba con la [prueba de carril](../mecanica/render/informe/solucion-pcb.md#la-prueba-de-carril-antes-de-imprimir-el-núcleo) antes de imprimir el núcleo |
| Piezas impresas | 8: un esqueleto donde se monta todo y una funda que se baja al final |
| Varillas | Dos M3 de acero de 118,8 mm, de abajo a arriba y unidas a masa (cables W50 y W51) |
| Montaje | 32 pasos. Los puentes hechos a mano pasan de 185 a **0** |
| Comprobado con el ordenador (v1.2) | 0 choques, 0 diferencias con el circuito y 322 comparaciones con los planos de las piezas. Falta comprobarlo con las piezas reales (P13) |

Todo está en el [informe de la versión con PCB](../mecanica/render/informe/solucion-pcb.md). **Las placas perforadas no caben con las medidas reales:** el ESP32 y la radio necesitan 48,6 mm de ancho y hay 46,8 ([cuentas](../mecanica/render/informe/solucion-pcb.md#8-y-las-placas-perforadas)).

## Pendiente de medir o consultar

| ID | Qué falta | Prueba que lo resuelve | Fecha límite |
|---|---|---|---|
| P1 | Permiso de la organización para volar con alta tensión | Consulta por escrito del mentor. Plan B: volar sin tapón de armado | **15-01-2027** |
| P2 | Tensión real y estabilidad del ionizador | Medir con el divisor durante 5 min a 9, 10, 11 y 12 V, con el elevador ajustable MT3608 en el taller. Sirve si llega a 6 kV con carga y varía menos del 2 % | 20-01-2027 |
| P3 | Separación definitiva del hilo | Acercar hasta que salte la chispa y alejar un 25 % | 31-01-2027 |
| P4 | Polaridad y masa del ionizador | Comprobar si el cable negativo de entrada es también el retorno de alta tensión | 20-01-2027 |
| P5 | Influencia del viento y del conducto | Repetir la medida con un ventilador a 9 m/s, con y sin conducto | 28-02-2027 |
| P6 | Empuje frente a densidad | Ensayo en campana de vacío desde la presión del día (930-950 hPa en Madrid) hasta unos 800 hPa: la presión baja un 14-16 %. Dentro de la campana la temperatura es la del taller y apenas cambia, así que la densidad (ρ = p / (287 · T)) baja lo mismo, un 14-16 %; si la temperatura variase ±2 °C, la densidad cambiaría un ±0,7 % más. Es más que en un vuelo de 1.000 m (9,0-9,6 %). **El intervalo exacto lo decide el equipo.** Antes, confirmar que el instituto tiene la campana y que cabe todo | 28-02-2027 |
| P7 | Interferencias | Comparar tramas perdidas y ruido de los sensores con el propulsor encendido y apagado | 28-02-2027 |
| P8 | Que todo quepa en la lata | El montaje virtual de la v4 no tiene choques, pero usa medidas de catálogo. Repetirlo con las medidas reales de los módulos | 31-01-2027 |
| P9 | Autonomía y masa reales | 4 h encendido y pesar cada parte | 28-02-2027 |
| P10 | Frecuencia asignada | La comunica la organización | Antes del lanzamiento |
| P11 | Límite legal vigente en 433 MHz | Leer el texto vigente de la nota UN-30 del CNAF (y la UN-115) en la web del Ministerio. Mientras tanto, 8 dBm en el CanSat y 2 dBm en tierra | 31-01-2027 |
| P12 | Altura y medio del vuelo autonómico (dron, cohete, globo) y velocidad de bajada del dron | Preguntar junto con P1. Por debajo de unos 250 m se usa el perfil bajo | **15-01-2027** |
| P13 | Que las huellas de la PCB sean las de las piezas reales | Medir U2, U3, U4, U5 (la Ra-02 suelta), U7, Q1, Q2, F1 y F2 con la [hoja de medidas](primera-compra.md#hoja-de-medidas) y hacer la prueba de papel a escala 1:1 | **13-01-2027** (las PCB se piden como muy tarde el 14) |

## Cambios de la versión 4

Son del 24-12-2026. Salen de una sola decisión de Ricardo: **dos PCB a medida en vez de placas perforadas** (D8). El circuito, los pines del ESP32 y el programa no cambian.

1. **Placas:** dos PCB de 1,0 mm. Las perforadas no caben con las medidas reales: solo sirven para probar en la mesa.
2. **Mecánica v4:** esqueleto y funda, 8 piezas impresas en vez de 14. El paracaídas tira de dos varillas de acero.
3. **U3:** Pololu U3V16F12, de 12 V fijos. El MT3608 no cabe y se queda en el taller para P2.
4. **Q1 y Q2:** IRFU9024N, más pequeños. Los IRF9540N no caben.
5. **Batería:** contacto de lámina Keystone 209 en el positivo y tira de níquel en el negativo. Los de muelle no caben en altura.
6. **Cables:** silicona de 30 AWG, menos el camino de la batería, que sigue en 22 AWG, y los dos del generador (28 AWG, los que trae su conector).
7. **Radio (U5):** Ra-02 suelta, soldada a la PCB, con un latiguillo hasta el hilo de antena. El módulo con adaptador de la v1.0 no tenía las patillas donde se había dibujado.
8. **Masa:** 322,0 g nominales (antes 311,8) y 369,4 g en el máximo (antes 375,9), con placas de 1,0 mm. Calculado y provisional.
9. **Coste:** 395,84 € (antes 332,48).
10. **R9:** las placas van en carriles, no atornilladas.
11. **Separación del hilo:** 12 mm como máximo, no 14 (D20).
12. **Tuercas de ojo:** gota de fijador de roscas desmontable y marca de rotulador. Las tuercas de los cables de masa W50 y W51 no llevan fijador.
13. **Generador con conector (J2):** su entrada de 12 V se enchufa y se desenchufa sin soldar. Lo decidieron Ricardo y el mentor. Va desenchufado en todo el montaje y al cargar programas; se enchufa lo último ([paso 4.14](guia-de-montaje.md#paso-4-14)). El circuito y las PCB no cambian.

**Lo que aún no coincide (24-12-2026):** el manual, la guía de componentes, la guía MVP, el borrador de la CDR, la presentación, el material de difusión, el [esquema general](../hardware/cansat.pdf), el [de la PCB](../hardware/pcb/cansat_pcb.pdf), la [guía de montaje](guia-de-montaje.md) y la tabla de cables ya describen la versión 4, con J2. Quedan tres excepciones: el PDR entregado describe el diseño anterior y no se cambia; el vídeo 2 de Instagram dice 312 g y ahora son 322 g; y la hoja de Drive de seguimiento de patrocinios tiene seis celdas atrasadas, que hay que cambiar a mano (son las del archivo [`seguimiento-patrocinios.csv`](../documentos/difusion/seguimiento-patrocinios.csv)).

## Cambios de la versión 3

Lo aprobado en la versión 2 no cambia. Estos son detalles que salieron al escribir el código y las pruebas, y correcciones de la revisión hecha al escribir el manual (18-12-2026):

1. **"Hombre muerto" además del vigilante:** si la tarea de control deja de dar señales 200 ms, un temporizador aparte apaga los dos transistores. Si estaba encendido, se bloquea para el resto del vuelo (motivo `M_VIGILANTE`).
2. **Cambiar frecuencia o perfil por USB reinicia la placa.** Solo se acepta en ESPERA.
3. **Fusible F2 (0,5 A):** limita el generador a unos 0,13 A a 12 V (est.). En P2 se mide también la corriente de entrada del generador ([consumo](consumo.md)).
4. **Tensión del hilo:** sin sonda de alta tensión no se puede calibrar. Se da con la tolerancia de las resistencias, unos ±1,5 %.
5. **Calibración del empuje:** la balanza de 0,001 g prevista aguanta 200 g, así que se pesa solo la cabeza del propulsor ([pruebas](montaje-y-pruebas.md#calibracion-del-empuje)).
6. **Orden de apagar:** la estación de tierra la emite justo después de cada trama recibida y, si no llegan tramas, cada 1,5 s, hasta que el CanSat confirma que la ha recibido.
7. **Versiones fijadas:** placa ESP32 4.0.0, RadioLib 8.0.0 (cambió la forma de iniciar la radio) y el resto en `tools/versiones.json`.
8. **Ciclos y tiempos:** entre 12 y 26 ciclos útiles de 4 s (antes ponía 13 y 27); 500 m a 9 m/s son 55,6 s, redondeados a 56 s en todas partes.
9. **Densidad y ciclos en la tabla de vuelo bajo:** densidad recalculada desde el suelo de Madrid con su intervalo de temperaturas (0,9-1,0 % a 100 m; 9,0-9,6 % a 1.000 m). Ciclos de 1 s del perfil bajo: 8, 10, 52 y 108 (antes 7, 9, 51 y 107), y 1 ciclo de 4 s a 120 m (antes 1-2). Se explica qué tramos de altura se descuentan.
10. **Coste (R14):** 332,48 € según la lista de materiales (antes 199,86 € con precios casi todos estimados); 13,00 € de ellos (4 %) son precios estimados. Los envíos no cuentan. Subió porque ahora vale lo que cuestan los paquetes reales (tornillería de 280 piezas, celdas de 2 en 2, 14 telas, 50 giratorios, el BN-220 a 31,99 €...).
11. **Texto igual que el esquema:** la resistencia del cable de alta tensión son 3 × 330 kΩ = 990 kΩ, y los fusibles son rearmables (F1 de 1,85 A y F2 de 0,5 A).
12. **P6:** desde la presión del día en Madrid (930-950 hPa) hasta unos 800 hPa, a decidir por el equipo (antes 1.013-860 hPa, que es la presión del nivel del mar). La presión y la densidad bajan un 14-16 %.
13. **Separación del hilo:** regulable de 8 a 14 mm (antes 8 a 18 mm), para mantener 20 mm libres sobre el hilo dentro de los 40 mm de conducto.
14. **R10:** la frecuencia se cambia por USB dentro de 433 MHz. Se explica qué haría falta si se asignase 868 MHz.
15. **Potencia de radio del lado seguro:** 8 dBm en el CanSat (antes 10 dBm) y 2 dBm en tierra (antes 5 dBm), para no pasar de 10 mW p.r.a. con la ganancia de las antenas. Cambiado en `config.h`.
16. **Hojas de datos:** la lista de materiales indica que faltan las del fabricante del BN-220 y de la 30Q.
17. **Masa:** con las placas de la guía de montaje (76 cm²) y la caja del generador, 311,8 g nominales (antes 286,8 g) y 375,9 g en el peor caso (antes 347,9 g). El peor caso pasa de 350 g: ver «Reparto de masa».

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
| D8 | Montaje | **Dos PCB a medida de 1,0 mm.** Plan B: una segunda tanda, pedida como muy tarde el **28 de enero de 2027**. Si solo falla una pista, se corta y se puentea con un cable | Quita los 185 puentes a mano: son 185 ocasiones de equivocarse, y un fallo ahí cuesta mucho encontrarlo. En contra: una huella mal dibujada obliga a repetir el pedido (unos 38 € y una semana). Por eso no se pide sin medir antes las piezas (P13). **1,0 mm en vez de 1,6:** quita unos 7 g, cuesta lo mismo en JLCPCB y aguanta de sobra; a cambio, se dobla más al vibrar y cambia la ranura del núcleo, que aún no está impreso. Las placas perforadas **no caben** con las medidas reales: solo valen para probar en la mesa. Sustituye a la decisión del 17-12-2026 («solo placa perforada», por barata y sin esperas). Se mantiene que todas las piezas sean de patillas o módulos; la única que se suelda por el borde es la radio | Ricardo | 2026-12-24 |
| D9 | Ensayo a baja presión | Sí, con campana de vacío del instituto | En vuelo el empuje no se puede medir | Interview | 2026-12-17 |
| D10 | Plan B | Volar sin el tapón de armado | No obliga a rediseñar nada | Interview | 2026-12-17 |
| D11 | Programas | KiCad instalado; compilador y librerías dentro del proyecto | Autorizado por Ricardo | Interview | 2026-12-17 |
| D12 | Batería | Una 18650 con placa de protección aparte | Decisión técnica: sobra autonomía. Descartadas: dos baterías (46 g más) y celda protegida (no cabe de pie) | Interview | 2026-12-17 |
| D13 | Hilo y separación | 0,05 mm y 12 mm | Decisión técnica: con 6-8 kV un hilo más grueso quizá no arranque | Interview | 2026-12-17 |
| D14 | GPS | Beitian BN-220, por puerto serie | Decisión técnica: 5,3 g y 22 × 20 × 6 mm. Descartado: GY-NEO6MV2, que pesa 16-22 g. El código usa el formato estándar NMEA y admite los dos | Interview | 2026-12-17 |
| D15 | Balanza | 0,001 g en vez de 0,01 g | Decisión técnica propuesta: el empuje previsto es de 0,1-0,2 g. No cuenta en los 500 € | Interview | 2026-12-17 |
| D16 | Corte del generador | Dos transistores en el lado positivo de los 12 V | Un contacto entre el retorno y masa no puede saltarse el seguro. Descartado: corte hacia masa | Red Team | 2026-12-17 |
| D17 | Vuelo bajo | Perfil bajo con ciclos de 1 s, elegible por USB | Con 100-120 m solo habría 1-2 ciclos de 4 s y un 1 % de cambio de densidad | Red Team | 2026-12-17 |
| D18 | Peso | Pared de 1,2 mm, GPS BN-220 y lastre hasta unos 310 g | Condición de Ricardo para el visto bueno: 348 g en el peor caso. **Hoy no se cumple:** el peor caso calculado es de 369 g, y no hace falta lastre. [PENDIENTE: que Ricardo confirme o cambie la condición] | Interview | 2026-12-17 |
| D19 | Hombre muerto | Temporizador aparte que apaga los transistores si el control se para 200 ms | El vigilante de tareas tarda 1,5 s; con el propulsor encendido es demasiado | Red Team | 2026-12-18 |
| D20 | Separación máxima | 12 mm (antes, 14) | Mantener 20 mm libres sobre el hilo en 40 mm de conducto, con el anillo a 8 mm del suelo. Descartado: reducir el hueco libre. Si P3 pide 14, base nueva con el anillo a 6 mm | Red Team; corregida al medir la mecánica v4 | 2026-12-24 |
| D21 | Potencia de radio | 8 dBm en el CanSat y 2 dBm en tierra | Quedar por debajo de 10 mW p.r.a. (433 MHz) con margen para la ganancia de las antenas, hasta confirmar P11 | Red Team | 2026-12-18 |
| D22 | Ensayo de vacío | De la presión del día a unos 800 hPa, pendiente de confirmar por el equipo | En Madrid el suelo está a 930-950 hPa: 1.013 hPa no se puede reproducir sin compresor | Red Team | 2026-12-18 |
| D23 | Piezas que cambian con las placas | U3 = Pololu U3V16F12, Q1 y Q2 = IRFU9024N, contactos Keystone 209 y tira de níquel, U5 = Ra-02 suelta con latiguillo, mecánica v4 | Con las piezas anteriores no cabe todo, y el adaptador de la radio no coincidía con la PCB. La función eléctrica es la misma | Consecuencia de D8 | 2026-12-24 |
| D24 | Entrada del generador | Con un **conector** en el cable, J2 (Molex 2181130202), y no soldada | Para cargar un programa hay que tener el generador desconectado, y con soldadura había que desoldar cada vez. Descartados: los que tienen pestillo, porque uno no cabe (JST SM) y otro hay que engastarlo (Micro-Lock Plus). En contra: se sujeta por fricción. Molex garantiza 1,8 N y a 20 g tira con 0,08 N (calculado) | Ricardo y el mentor | 2026-12-24 |

## Dependency Graph & Implementation Order

1. Pines y constantes (`config.h`) → esquema y código.
2. Esquemas de KiCad → comprobación eléctrica → PDF, lista de materiales y tabla de pines.
3. Lógica de vuelo sin hardware → tests en el ordenador.
4. Programa de vuelo, receptor y programas de prueba → compilación.
5. Programa del portátil y simulador → tests.
6. PCB v1.2 → medir las piezas y prueba de papel (P13) → pedido → revisión al llegar → soldadura.
7. Guía de montaje y pruebas.

En el taller, el orden es P2 y P4 → P3 → P5 y P6 → integración → P7 y P9.
