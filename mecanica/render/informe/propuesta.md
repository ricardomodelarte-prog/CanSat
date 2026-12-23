# Propuesta de recolocación sin choques

La escribe `propuesta.py`; no la edites a mano. **No está aplicada**: ni al `.fs`, ni a la guía, ni a las imágenes, que enseñan el diseño actual.

**Resultado: 124 sólidos comprobados, 0 choques entre piezas y nada fuera de Ø66 mm** (cada componente de placa, como una caja con su altura máxima).

**Lo que esta comprobación no cubre:** no se han trazado los cables ni los puentes con esta colocación, y las medidas marcadas como supuestas siguen siéndolo. Hay que medir las piezas reales antes de imprimir o soldar.

Ejes: z desde la cara inferior del cuerpo; +x hacia la batería; placa A en +y, placa B en -y.

## 1. Ideas principales

- Las placas se separan a ±15,8 mm y se estrechan a 52 mm (A: 19 columnas, con un agujero en el centro; B: 20 columnas). Así las soldaduras no tocan la caja y se conservan los **3 mm de PLA** que pide la guía.
- La caja de alta tensión crece: cara derecha en x = 5,0 mm, caras en y = ±13,8 mm y, a la izquierda, una pared curva de radio 31,4 mm pegada al cuerpo. Dentro caben el generador, el cable W44 y R30-R35.
- El ADS1115 (U7) y dos condensadores suyos (C12 y C21) pasan de la placa B a la A.
- Los módulos se sueldan sin el separador de plástico de sus pines: U2, U4, U5 y U7 a 1 mm de la placa y U3 a 0,5 mm. Q1 y Q2 van tumbados. La postura de cada pieza está en el apartado 4.
- Los 9 tornillos M3 tienen que ir sin cabeza (prisioneros), a ras del cuerpo: la cabeza de un M3 normal sobresale 1,7 mm.

**Patillas frente a la caja.** En el diseño actual, 7 piezas de la placa A (C11, C13, R7, R8, R9, U4, U5) y 20 de la B (C6, C12, C19, C20, C21, C22, C23, Q1, Q2, R15, R18, R19, R20, R23, R24, R25, R26, R32, U3, U7) tienen patillas frente a la caja, donde solo quedan unos 0,4 mm: una soldadura de 1,0 mm no cabe. Con la propuesta quedan **1,25 mm** entre la placa y la caja. Sigue habiendo 14 piezas en la A y 29 en la B, pero sus soldaduras caben con 0,25 mm de margen. Ahí hay que cortar las patillas a 1,0 mm como máximo, y los puentes no pueden cruzarse uno sobre otro.

## 2. Coordenadas de lo que no va en las placas

| Pieza | Posición propuesta (mm) |
|---|---|
| BT1 | x 6,7 a 25,7; y -9,2 a 11,5; z 43,8 a 109,2 |
| U1 | x 28,3 a 30,4; y -4,0 a 4,0; z 64,0 a 86,0 |
| U6 | x 28,3 a 30,4; y -5,8 a 5,8; z 44,0 a 59,4 |
| U8 | x -26,8 a 0,2; y -11,4 a 11,4; z 99,0 a 102,5 |
| U9 | x -26,0 a -4,0; y -10,0 a 10,0; z 104,7 a 110,9 |
| U10 | x -23,3 a 1,8; y -10,6 a 10,6; z 45,3 a 87,3 |
| R30 | x -25,7 a 1,7; y 0,1 a 8,8; z 87,6 a 90,1 |
| R31 | x -25,7 a 1,7; y -8,8 a -0,2; z 87,6 a 90,1 |
| R33 | x -17,8 a -3,8; y 4,0 a 8,0; z 90,4 a 94,4 |
| R34 | x -17,8 a -3,8; y -2,0 a 2,0; z 90,4 a 94,4 |
| R35 | x -17,8 a -3,8; y -8,0 a -4,0; z 90,4 a 94,4 |
| BZ1 | x -6,0 a 6,0; y 18,1 a 30,1; z 98,2 a 110,7 |
| S1 | x -21,2 a -11,2; y -22,5 a -18,5; z 103,9 a 114,9 |
| S2 | x -9,8 a 0,2; y -22,5 a -18,5; z 103,9 a 114,9 |
| D2 | x 1,3 a 7,1; y -24,4 a -18,6; z 102,2 a 114,8 |
| D3 | x 8,3 a 14,1; y -24,4 a -18,6; z 102,2 a 114,8 |
| D10 | x 15,3 a 21,1; y -24,4 a -18,6; z 102,2 a 114,8 |
| J1 | x 19,4 a 30,1; y -14,9 a -8,8; z 97,5 a 102,5 |
| W44 (alta tensión) | baja recto por x = -25,35, y = 7,0, desde z = 87,3 hasta el conducto |

## 3. Piezas del `.fs` que habría que cambiar

| Pieza | Cambio |
|---|---|
| Caja de alta tensión | Forma nueva (apartado 1); suelo de 2,0 mm; agujero del cable Ø4,4 en (-25,35; 7,0) en vez de en el centro. Hay que tocar el código, no solo parámetros |
| Tapa de la caja de alta tensión | El mismo contorno; 2 mm de grueso y 1 mm de encaje |
| Placa separadora | Quitar el agujero central y hacer uno de Ø4,4 en (-25,35; 7,0); ranuras a la nueva separación |
| Cuerpo | Mover las ventanas del USB, de J1 y de la microSD (esta, a z = 100,8 mm) |
| Tapa superior | Mover los huecos de S1, S2, LED y zumbador; alargar los de los interruptores; el resalte sobre la celda sube |
| Alojamiento de la celda | Más ancho, 1,6 mm hacia +x y con el suelo más fino |
| Soporte de la microSD | Más ancho y más alto (z) |
| Soporte del BME280 y soporte de U1 | Más hacia fuera, y separados en altura para que salgan los cables del BME280 |

Sin cambios: tapa inferior, laberinto, soporte del hilo, soporte del anillo y soporte del GPS.

| Parámetro | Ahora | Propuesto |
|---|---:|---:|
| `separacionPlacas` | 30,0 | 31,6 |
| `anchoPlaca` | 57,0 | 52,0 |
| `grosorPlaca` | 1,6 | 1,5 |
| `celdaD` | 18,0 | 18,4 |
| `celdaX` | 14,3 | 15,9 |
| `celdaAlto` | 65,0 | 65,6 |
| `sueloCelda` | 1,5 | 0,8 |
| `sdL` | 25,0 | 25,4 |
| `sdW` | 18,0 | 22,8 |
| `sdH` | 4,0 | 3,8 |
| `bmeL` | 15,0 | 15,4 |
| `bmeW` | 11,0 | 11,6 |
| `bmeH` | 3,0 | 2,4 |
| `bmeX` | 28,3 | 29,5 |
| `apilarU1SobreBME` | sí | no |
| `u1X` | 28,3 | 29,8 |
| `u1Z` | 60,0 | 63,0 |
| `grosorTapaCaja` | 3,0 | 2,0 |
| `enchufeTapaCaja` | 1,5 | 1,0 |
| `extraCajaAlto` | 0,0 | 7,4 |
| `swAncho` | 9,0 | 10,0 |
| `s1X` | -13,0 | -16,2 |
| `s2X` | -3,0 | -4,8 |
| `s1Y` | -21,0 | -20,5 |
| `s2Y` | -21,0 | -20,5 |
| `ledX0` | 4,0 | 4,2 |
| `ledY` | -20,0 | -21,5 |
| `j1Angulo` | -30,0 | -25,0 |
| `j1Ancho` | 12,0 | 8,0 |
| `j1Alto` | 8,0 | 12,0 |
| `buzY` | 23,8 | 24,1 |
| `guiaDerX0` | 4,0 | 5,3 |
| `usbAngulo` | 30,0 | 141,0 |
| `usbZ` | 77,0 | 62,5 |
| `usbAlto` | 7,0 | 12,0 |

## 4. Posición de cada componente en las placas

Columna A = la de la izquierda mirando la cara de componentes; fila 1 = la de arriba. Están en el orden de las patillas. x y z son el centro de la pieza.

| Pieza | Valor | Placa | Agujeros | x | z | Alto | Postura |
|---|---|---|---|---:|---:|---:|---|
| C7 | 47 uF 16 V | A | I7, I6 | 2,5 | 94,3 | 11,5 | de pie |
| C8 | 100 nF | A | Q3, Q1 | -17,8 | 105,7 | 5,8 | de pie |
| C9 | 47 uF 16 V | A | H11, I11 | 3,8 | 82,9 | 11,5 | de pie |
| C10 | 100 nF | A | R3, R1 | -20,3 | 105,7 | 5,8 | de pie |
| C11 | 100 nF | A | J13, H13 | 2,5 | 77,8 | 5,8 | de pie |
| C12 | 100 nF | A | P6, P4 | -15,2 | 98,1 | 5,8 | de pie |
| C13 | 47 uF 16 V | A | I26, I25 | 2,5 | 46,0 | 11,5 | de pie |
| C14 | 100 nF | A | R6, R4 | -20,3 | 98,1 | 5,8 | de pie |
| C21 | 1 uF | A | D1, B1 | 17,8 | 108,2 | 5,8 | de pie |
| Q5 | BC547B | A | J9, I9, H9 | 2,5 | 87,9 | 7,8 | de pie |
| R4 | 10 k | A | Q5, Q6 | -17,8 | 97,2 | 8,7 | de pie |
| R7 | 4,7 k | A | N2, N6 | -10,2 | 100,6 | 2,6 | tumbada |
| R8 | 4,7 k | A | O2, O6 | -12,7 | 100,6 | 2,6 | tumbada |
| R9 | 10 k | A | S1, S5 | -22,9 | 103,2 | 2,6 | tumbada |
| R28 | 330 | A | P2, P3 | -15,2 | 104,9 | 8,7 | de pie |
| R29 | 4,7 k | A | K25, K26 | -2,5 | 46,4 | 8,7 | de pie |
| U4 | ESP32 DevKit 30 pines | A | D24 a R24; D14 a R14 | -0,1 | 62,5 | 5,8 | horizontal |
| U5 | Ra-02 (SX1278) | A | K13 a R13 | -11,4 | 85,2 | 5,4 | horizontal |
| U7 | ADS1115 (0x48) | A | A3 a A12 | 15,8 | 91,7 | 3,6 | vertical |
| C1 | 100 uF 16 V | B | K6, L6 | 2,5 | 95,5 | 11,5 | de pie |
| C2 | 100 nF | B | D9, B9 | -19,0 | 87,9 | 5,8 | de pie |
| C3 | 100 uF 16 V | B | O7, O8 | 11,4 | 91,7 | 11,5 | de pie |
| C4 | 100 nF | B | B10, D10 | -19,1 | 85,4 | 5,8 | de pie |
| C5 | 100 nF | B | D11, B11 | -19,0 | 82,9 | 5,8 | de pie |
| C6 | 100 nF | B | N9, N11 | 8,9 | 85,4 | 5,8 | de pie |
| C15 | 100 uF 16 V | B | G5, F5 | -10,2 | 98,1 | 11,5 | de pie |
| C16 | 100 uF 25 V | B | J25, K25 | 0,0 | 47,3 | 11,5 | de pie |
| C17 | 100 nF 50 V | B | O11, O9 | 11,4 | 85,4 | 5,8 | de pie |
| C18 | 100 nF 50 V | B | N22, N24 | 8,9 | 52,4 | 5,8 | de pie |
| C19 | 10 uF 16 V | B | O5, N5 | 10,2 | 98,1 | 11,5 | de pie |
| C20 | 100 nF | B | C14, C16 | -19,1 | 72,7 | 5,8 | de pie |
| C22 | 10 nF | B | D14, D12 | -16,5 | 77,8 | 5,8 | de pie |
| C23 | 100 nF | B | Q8, Q6 | 16,5 | 93,0 | 5,8 | de pie |
| C24 | 100 nF | B | P9, P11 | 14,0 | 85,4 | 5,8 | de pie |
| D1 | 1N5817 | B | L8, M8 | 4,6 | 90,5 | 8,2 | de pie |
| D4 | P6KE15A | B | E9, F9 | -13,3 | 87,9 | 9,4 | de pie |
| D5 | 1N4148 | B | A5, A8 | -24,1 | 94,3 | 2,2 | tumbada |
| D6 | 1N4148 | B | A20, A23 | -24,1 | 56,2 | 2,2 | tumbada |
| D7 | P6KE18CA | B | D5, D4 | -16,5 | 98,8 | 9,4 | de pie |
| D8 | 1N4148 | B | A16, A19 | -24,1 | 66,3 | 2,2 | tumbada |
| D9 | 1N4148 | B | C3, F3 | -15,2 | 103,2 | 2,2 | tumbada |
| F1 | Rearmable 1,85 A | B | J8, H8 | -3,8 | 90,5 | 12,7 | de pie |
| F2 | Rearmable 0,5 A | B | N17, N19 | 8,9 | 65,1 | 8,6 | de pie |
| FB1 | Ferrita | B | O12, P12 | 11,9 | 80,3 | 9,4 | de pie |
| FB2 | Ferrita | B | E11, E10 | -14,0 | 83,3 | 9,4 | de pie |
| Q1 | IRF9540N | B | C24, D24, E24 | -16,5 | 59,0 | 5,2 | tumbado |
| Q2 | IRF9540N | B | P22, Q22, R22 | 16,5 | 64,1 | 5,2 | tumbado |
| Q3 | BC547B | B | E7, D7, C7 | -16,5 | 93,0 | 7,8 | de pie |
| Q4 | BC547B | B | J6, I6, H6 | -3,8 | 95,5 | 7,8 | de pie |
| R1 | 100 k | B | O14, O13 | 11,4 | 76,1 | 8,7 | de pie |
| R2 | 100 k | B | S4, S8 | 21,6 | 95,5 | 2,6 | tumbada |
| R3 | 1 k | B | N14, N13 | 8,9 | 76,1 | 8,7 | de pie |
| R5 | 100 k | B | O23, O24 | 11,4 | 51,5 | 8,7 | de pie |
| R6 | 100 k | B | F7, F8 | -11,4 | 92,2 | 8,7 | de pie |
| R10 | 10 k | B | D16, E16 | -15,7 | 70,1 | 8,7 | de pie |
| R11 | 4,7 k | B | P23, P24 | 14,0 | 51,5 | 8,7 | de pie |
| R12 | 47 k | B | F15, F16 | -11,4 | 71,8 | 8,7 | de pie |
| R13 | 10 k | B | Q23, Q24 | 16,5 | 51,5 | 8,7 | de pie |
| R14 | 4,7 k | B | N21, N20 | 8,9 | 58,3 | 8,7 | de pie |
| R15 | 47 k | B | P3, T3 | 19,1 | 103,2 | 2,6 | tumbada |
| R16 | 100 k | B | M3, I3 | 1,3 | 103,2 | 2,6 | tumbada |
| R17 | 22 k | B | R4, R8 | 19,1 | 95,5 | 2,6 | tumbada |
| R18 | 1 k | B | F13, F12 | -11,4 | 78,6 | 8,7 | de pie |
| R19 | 1 k | B | H4, L4 | -1,3 | 100,6 | 2,6 | tumbada |
| R20 | 1 k 0,1 % | B | P14, P13 | 14,0 | 76,1 | 8,7 | de pie |
| R21 | 4,7 k | B | Q5, Q4 | 16,5 | 98,9 | 8,7 | de pie |
| R22 | 10 k | B | B12, B16 | -21,6 | 75,2 | 2,6 | tumbada |
| R23 | 1 k 0,1 % | B | E13, E12 | -14,0 | 78,6 | 8,7 | de pie |
| R24 | 1 k 0,1 % | B | B7, B3 | -21,6 | 98,1 | 2,6 | tumbada |
| R25 | 1 k | B | N15, N16 | 8,9 | 71,8 | 8,7 | de pie |
| R26 | 1 k | B | F14, E14 | -12,3 | 75,2 | 8,7 | de pie |
| R32 | 100 k 0,1 % | B | D15, E15 | -15,7 | 72,7 | 8,7 | de pie |
| U2 | U3V16F5 | B | Q10, Q11, Q12 | 19,5 | 82,8 | 3,9 | plano |
| U3 | MT3608 a 12,0 V | B | G9, M9, G23, M23 | -1,3 | 70,2 | 14,8 | horizontal |

## 5. Conexiones que cambian

- Puentes que pasarían a ser cables entre placas: B05 (C12.1-D8.1), B08 (U7.8-C23.1), B16 (C12.2-D7.2), B22 (C3.2-U7.2), B27 (C24.1-U7.9), B34 (C19.1-C21.2), B35 (C21.2-C22.2).
- Cables entre placas que pasarían a ser puentes: W11 (U4.30-C12.1), W12 (U4.20-U7.4), W13 (U4.17-U7.3).

## 6. Qué queda sin resolver

- **Paso de los cables.** Hay que trazarlos de nuevo; entre las placas y la caja quedan décimas de milímetro.
- **Aislamiento dentro de la caja.** R30 y R31 quedan a 0,3 mm del generador y de su cinta de cobre, que va a GND. Hay que poner un aislante entre ellos o encapsularlos, y ensayarlo según el protocolo de alta tensión.
- **Contactos de la celda.** Se han contado 0,2 mm por contacto. Los de muelle son más altos: no caben sin subir la tapa o elegir contactos planos.
- **J1** sigue sin una pieza que lo sujete.
- **Las dos varillas M3 de acero** de la lista de materiales siguen sin sitio.
- **Tornillos M3:** faltan sus agujeros en las tapas, y el separador (3 mm) es demasiado fino para ellos.
- **Resistencia:** las guías de las placas ya no bastaban a 20 g de lado (`mecanica/resistencia.md`); esta propuesta no lo arregla.
