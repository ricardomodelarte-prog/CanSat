# Resistencia del enganche (50 N) y de la estructura (20 g)

Cálculo a mano, con fórmulas sencillas, del diseño actual de [`cansat_piezas.fs`](cansat_piezas.fs). Las cuentas las repite [`resistencia.py`](resistencia.py) (`python mecanica/resistencia.py`).

> **Es una estimación. No sustituye al ensayo con 5,1 kg (R7) ni al de 20 g (R9).** Las piezas aún no se han impreso.

## Resultado en una tabla

| Requisito | Punto más débil | Factor de seguridad | ¿Llega a 4? |
|---|---|---:|---|
| 50 N en el enganche | La **tapa superior se dobla** junto al ojal | **1,5** | No |
| 20 g de pie (a lo largo del eje) | El separador no tiene cómo atornillarse (ver «Fallos de diseño») | sin sujeción hacia arriba | No |
| 20 g de lado | El **alojamiento de la celda** y las **guías de las placas**, si trabajan solos | **0,08** y **0,56** | No: se romperían |

**Factor de seguridad (FS)** = lo que aguanta el material / lo que le pedimos. Con FS menor que 1 se rompe. Pedimos **FS ≥ 4** (criterio nuestro, no de las bases): el PLA impreso varía mucho de una impresora a otra, el tirón es un golpe y las esquinas concentran tensión.

## 1. Qué aguanta el PLA impreso

La pieza se imprime en capas horizontales. A lo largo de la capa el plástico es continuo; entre capas solo está soldado, y ahí es más débil. Unidades: 1 MPa = 1 N/mm².

| Esfuerzo | Valor usado | De dónde sale |
|---|---:|---|
| Tracción y flexión **en el plano** de las capas | 45 MPa | Ficha de Ultimaker [1]: 45,5 MPa en rotura, probeta tumbada. La flexión real aguanta más (96,8 MPa) |
| Tracción **entre capas** | 14 MPa | Ficha de Prusament [2]: adhesión entre capas 17 ± 3 MPa; se toma el mínimo. Ultimaker da 33,1 MPa en vertical |
| Cortante **entre capas** | 10 MPa | Un estudio [3] mide unos 18 MPa en probetas verticales; se rebaja a poco más de la mitad (decisión nuestra) |
| Aplastamiento | 45 MPa | **Supuesto**: igual que la tracción. No hemos encontrado un dato directo |

Las fichas usan probetas con el 100 % de relleno. **Todo este cálculo supone piezas macizas.** Los valores bajan con calor: el PLA se ablanda a partir de unos 55 °C [2].

## 2. Fórmulas

| Esfuerzo | Fórmula | Qué es cada letra |
|---|---|---|
| Tracción | σ = F / A | F, fuerza (N); A, sección que se rompe (mm²) |
| Cortante | τ = F / A | A, superficie que desliza |
| Flexión | σ = M / W, con W = b·h²/6 | M, momento (N·mm) = fuerza × distancia; b, ancho; h, grueso |
| Aplastamiento | σ = F / (d·t) | d, diámetro del tornillo; t, grosor de la pared |
| Inercia | F = m·a = m·20·9,81 | m en kg; F en N |

En flexión manda el grueso **al cuadrado**: con el doble de grueso, la tensión baja a la cuarta parte.

## 3. Enganche a 50 N

```
                 F = 50 N
                    ↑
               ┌────┴────┐
               │   ( )   │  ojal: 16 × 8 × 10 mm, agujero de 5,5 mm
   ════════════╧═════════╧════════════   tapa: disco de 2 mm
   ║▌                                ▐║
   ║●  ← M3 a 0°          a 180° →   ●║   pestañas de 2 mm y pared de 1,2 mm
   ║                                  ║
   ↓ 25 N                        25 N ↓
   |←───────── 63,2 mm ──────────→|

   Desde arriba:   180° ●────[ojal]────● 0°
                              |
                              ● 270°  (casi no trabaja)
```

**Reparto entre los tornillos.** Hay tres, a 0°, 180° y 270°, pero no se reparten la carga por igual. El ojal está justo en la línea que une los de 0° y 180°. Tomando momentos respecto a esa línea, la fuerza del tercero es **cero**. Cada uno de los otros dos lleva F₁ = 50 / 2 = **25 N**.

**La tapa se dobla.** Funciona como una viga apoyada en dos tornillos. Justo al borde del ojal, a 8 mm del centro:

- M = 25 N × (31,6 − 8) mm = 590 N·mm
- No dobla todo el disco, sino una franja junto al ojal. Se toma un ancho eficaz de **30 mm** (estimado): W = 30 × 2² / 6 = 20 mm³
- σ = 590 / 20 = **29,5 MPa** → FS = 45 / 29,5 = **1,5**

**Los demás puntos:**

| Punto | Cuenta | Tensión (MPa) | Límite (MPa) | FS |
|---|---|---:|---:|---:|
| Ojal, tracción a los lados del agujero | 50 / ((16 − 5,5) × 8) | 0,60 | 14 | 23,5 |
| Ojal, flexión del puente de arriba (1,75 mm) | M = 50 × 5,5 / 4; W = 8 × 1,75² / 6 | 16,8 | 45 | 2,7 |
| Ojal, cortante del puente | 1,5 × 50 / (2 × 1,75 × 8) | 2,7 | 10 | 3,7 |
| Unión del ojal con la tapa, tirón recto | 50 / (16 × 8) | 0,39 | 14 | 35,8 |
| Unión del ojal con la tapa, tirón a 45° | tracción + flexión, brazo de 8,25 mm | 2,0 | 14 | 7,0 |
| **Tapa, flexión junto al ojal** | 590 / 20 | **29,5** | 45 | **1,5** |
| M3, aplastamiento de la pared del cuerpo | 25 / (3 × 1,2) | 6,9 | 45 | 6,5 |
| M3, desgarro de la pared hacia el borde | 25 / (2 × 3,4 × 1,2) | 3,1 | 10 | 3,3 |
| M3, aplastamiento de la pestaña | 25 / (3 × 2) | 4,2 | 45 | 10,8 |
| M3, desgarro de la pestaña | 25 / (2 × 1,4 × 2) | 4,5 | 10 | 2,2 |
| Pestaña, tracción y flexión en el agujero | 25 / (10,8 × 2) + 25 × 1 / 7,2 | 4,6 | 14 | 3,0 |
| Pared del cuerpo (60 % de la sección, por las ventanas) | 50 / 147 | 0,34 | 14 | 41 |

**Comprobación con ordenador.** Como el ancho eficaz es una estimación, se ha calculado también la tapa con elementos finitos (cubos de 0,5 mm, material igual en todas direcciones; ese programa no está en el repositorio). A 1 mm del ojal salen **18 MPa** (FS 2,5) y en la esquina misma, 33 MPa (FS 1,4). Con tirones a 45° cambia poco. Coincide con el cálculo a mano en el orden de magnitud y en el sitio.

**Ojo con la esquina del ojal.** El FS de 35,8 de la unión es con la tensión **media**. En la esquina viva, el modelo da picos de más de 20 MPa entre capas, por encima de los 14 MPa. Ese pico crece al afinar la malla, así que el número no vale como medida, pero avisa de que **puede empezar una grieta ahí**. Se arregla redondeando la esquina.

## 4. Estructura a 20 g

a = 20 × 9,81 = 196,2 m/s². Masas nominales de `hardware/masa.csv` y del CAD (casi todas estimadas):

| Pieza | Masa (g) | F = m·a (N) |
|---|---:|---:|
| Celda 18650 | 46 | 9,0 |
| Generador de alta tensión | 42 | 8,2 |
| Caja de alta tensión con su tapa (CAD) | 24,8 | 4,9 |
| Cada placa con componentes y cables (la mitad de 65 g) | 32,5 | 6,4 |
| GPS con su soporte | 6,8 | 1,3 |
| Anillo, hilo, varillas y soportes | 11,7 | 2,3 |
| Todo lo que apoya en el separador, con él | 209 | 41,0 |
| CanSat entero (aprox.) | 325 | **63,8** |

Si el tirón de 20 g llega por el ojal, son 63,8 N, más que los 50 N: el FS de la tapa bajaría de 1,5 a **1,2**.

| Punto | Tensión (MPa) | Límite (MPa) | FS |
|---|---:|---:|---:|
| Hacia abajo: resalte del cuerpo que sujeta el separador | 0,10 | 10 | 97 |
| Hacia abajo: el separador se dobla (disco apoyado, carga repartida) | 1,8 | 45 | 25 |
| Tapa inferior con el propulsor (25 g), un solo tornillo | 1,4 | 45 | 33 |
| De lado: la caja de alta tensión se despega (**si está pegada** en toda la base) | 0,09 | 14 | 148 |
| De lado: placa contra los dos labios exteriores | 12,2 | 14 | 1,15 |
| **De lado: placa contra el labio interior** | **25,0** | 14 | **0,56** |
| **De lado: celda contra un «dedo» de su alojamiento** | **172** | 14 | **0,08** |

**Por qué falla de lado.** La placa mide 67 mm de alto y solo la sujetan 6 mm de guía por abajo. Al empujarla de lado, hace palanca: M = 6,4 N × 33,5 mm = 214 N·mm, sobre un labio de 1,6 mm de grueso y 20 mm de largo que se dobla **entre capas**. En la celda, los tres huecos dejan la pared en tres dedos sueltos de 8,7 mm de ancho y 1,2 mm de grueso: M = 9,0 × 32,5 = 293 N·mm sobre uno solo.

Es el caso **peor**: supone que nada más las sujeta. En el diseño actual las placas quedan a menos de 1 mm de la caja de alta tensión, que las frenaría hacia dentro. No conviene fiarse de eso: R9 pide placas atornilladas y ahora no lo están.

## 5. Fallos de diseño encontrados al calcular

1. **El separador no se puede atornillar.** El cuerpo tiene agujeros M3 a la altura del separador, pero este mide 3 mm de grueso y el agujero es de 3,2 mm: el tornillo no cabe en el canto. Hacia abajo apoya en el resalte; hacia arriba no lo sujeta nada, y a 20 g tira con 41 N.
2. **Las pestañas y el aro de las tapas no tienen agujeros.** Los M3 atraviesan la pared del cuerpo y se encuentran plástico macizo. Falta el agujero en la tapa y decidir si lleva rosca, tuerca o inserto. Este cálculo supone que el tornillo queda bien sujeto.
3. **Faltan las dos varillas M3 de acero.** El manual dice que llevan la carga entre las tapas y que el paracaídas debe tirar de ellas, y `masa.csv` cuenta 13 g por ellas. El diseño de Onshape no las tiene.

## 6. Cambios propuestos (sin aplicar: decide Ricardo)

**Para los 50 N, el principal: un nervio sobre la tapa superior**, de 16 mm de ancho y 2 mm de alto, de tornillo a tornillo y pasando por el ojal. La tapa pasa de 2 a 4 mm justo donde se dobla.

- A mano (solo el nervio, sin contar el resto): σ = 590 / (16 × 4² / 6) = 13,8 MPa → FS **3,3**.
- Con elementos finitos, a 1 mm del ojal: de 18 a **8,5 MPa** → FS 5,3.
- Cuesta unos 2 g. La altura pasa de 113 a 115 mm, **justo el límite**, sin margen. No toca los agujeros de S1, S2, LED, antena ni cuerda.
- Engordar la tapa hacia dentro no vale: la placa de 67 mm ya solo tiene 1 mm de margen.

Con el nervio, el punto débil pasa a ser el **desgarro de la pestaña** (FS 2,2). Para que todo llegue a 4 harían falta además:

- Pestañas más largas: con 9 mm en vez de 6 y el agujero a la misma altura quedan 4,4 mm de plástico bajo el tornillo (FS 7).
- 1,5 mm más de material sobre el agujero del ojal, y esquinas redondeadas (radio de 2 a 3 mm) en su base.
- **O la alternativa del manual**, que el ojal tire de dos varillas M3 de acero que unan las tapas: el PLA casi no trabajaría. Es lo más seguro, pero hay que buscarles sitio.

**Para los 20 g:** sujetar las placas también por arriba (peine en la tapa o tornillos); cerrar el alojamiento de la celda con un aro o una brida, y sujetarla por arriba; añadir tacos al separador para los M3.

## 7. Límites de este cálculo

- **No sustituye a los ensayos** de 5,1 kg ni de 20 g. Sirve para saber qué mirar y qué cambiar antes de imprimir.
- Carga quieta y repartida. Un tirón brusco, los golpes repetidos o el calor lo empeoran.
- PLA de ficha técnica, no el nuestro. Relleno, temperatura, humedad y ventilador cambian la unión entre capas.
- Las fórmulas de vigas no ven las esquinas ni los agujeros, donde la tensión sube.
- Pegamentos, cuerda, giratorio y mosquetón no están calculados. Se supone pegado todo lo que en el diseño son piezas sueltas (caja, alojamiento de la celda, soportes).
- Los 50 N son la carga de las bases; el tirón real al abrirse el paracaídas no está medido.

**Ensayo recomendado:** imprimir solo la tapa superior y un trozo corto de cuerpo, atornillarlos y colgar peso poco a poco (1, 2, 3, 4 y 5,1 kg), con algo blando debajo y los pies lejos. Mirar la zona del ojal y las pestañas después de cada paso.

## Fuentes

1. [Ultimaker PLA, ficha técnica v2.00 (20-04-2022)](https://www.alloys.com.au/Documents/Ultimaker-PLA-TDS-v5.00.pdf). ASTM D3039 e ISO 178, 100 % de relleno.
2. [Prusament PLA, ficha técnica 1.1 (27-07-2022)](https://www.matterhackers.com/r/xFvGl8). Adhesión entre capas con método propio de Prusa.
3. [Estudio de PLA impreso, Int. J. Adv. Manuf. Technol. (2020)](https://link.springer.com/article/10.1007/s00170-020-06138-4): cortante de unos 36 MPa tumbada y 18 MPa vertical. Dato tomado del resumen; no hemos leído el artículo completo.
