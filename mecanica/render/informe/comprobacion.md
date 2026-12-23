# Comprobación del modelo

Lo escribe `comprobar.py`; no lo edites a mano.

**19 comprobaciones bien, 0 fallos.**

- OK: volumen de «Cuerpo»: 26.46 cm3, tabla 26.46 (-0.01 %)
- OK: volumen de «Tapa superior»: 7.89 cm3, tabla 7.89 (-0.06 %)
- OK: volumen de «Tapa inferior con rejilla»: 6.11 cm3, tabla 6.11 (+0.03 %)
- OK: volumen de «Placa separadora con ranuras de placas»: 10.44 cm3, tabla 10.44 (-0.03 %)
- OK: volumen de «Laberinto de salidas»: 4.35 cm3, tabla 4.35 (-0.06 %)
- OK: volumen de «Soporte del hilo»: 2.47 cm3, tabla 2.47 (+0.18 %)
- OK: volumen de «Soporte del anillo»: 0.94 cm3, tabla 0.94 (-0.46 %)
- OK: volumen de «Alojamiento de la celda 18650»: 1.56 cm3, tabla 1.56 (+0.19 %)
- OK: volumen de «Caja de alta tensión»: 16.54 cm3, tabla 16.54 (-0.02 %)
- OK: volumen de «Tapa de la caja de alta tensión»: 3.42 cm3, tabla 3.42 (-0.06 %)
- OK: volumen de «Soporte del GPS»: 1.18 cm3, tabla 1.18 (-0.19 %)
- OK: volumen de «Soporte de la microSD»: 0.96 cm3, tabla 0.96 (+0.35 %)
- OK: volumen de «Soporte del BME280»: 0.49 cm3, tabla 0.49 (-0.04 %)
- OK: volumen de «Soporte de la placa de protección U1»: 0.60 cm3, tabla 0.60 (+0.80 %)
- OK: 14 piezas impresas en la tabla y en el modelo (14 y 14)
- OK: volumen total: 83.40 cm3, tabla 83.41
- OK: 49 de 49 cables de tabla-de-cables.csv presentes y con sus dos extremos en su patilla
- OK: 61 de 61 puentes de cableado.csv presentes y bien conectados
- OK: las 14 piezas impresas no chocan entre sí

## Lo que no cabe en el diseño (97 choques entre piezas)

| Pieza | Choca con | Volumen (mm³) | Tamaño del choque (mm) |
|---|---|---:|---|
| Tapa de la caja de alta tensión | R30 | 570,3 | 26,8 x 10,3 x 2,6 |
| Tapa de la caja de alta tensión | R31 | 386,4 | 26,8 x 8,6 x 2,3 |
| Soporte de la microSD | R31 | 205,2 | 26,8 x 8,6 x 1,0 |
| Tapa de la caja de alta tensión | R33 | 103,7 | 15,9 x 6,6 x 4,0 |
| Tapa de la caja de alta tensión | R34 | 103,7 | 15,8 x 6,6 x 4,0 |
| Tapa de la caja de alta tensión | R35 | 101,9 | 14,2 x 4,0 x 4,0 |
| U5 | BZ1 | 90,0 | 9,3 x 4,4 x 5,7 |
| Soporte de la microSD | U8 | 89,8 | 25,4 x 21,0 x 1,6 |
| Placa separadora con ranuras de placas | U7 | 72,0 | 25,4 x 4,4 x 2,5 |
| Cuerpo | F1 | 43,7 | 8,8 x 10,3 x 3,0 |
| C3 | S2 | 36,6 | 5,7 x 4,0 x 5,0 |
| C1 | S1 | 36,2 | 5,7 x 4,0 x 5,0 |
| Cuerpo | U3 | 33,2 | 4,8 x 2,0 x 9,5 |
| Placa separadora con ranuras de placas | C9 | 25,0 | 5,0 x 4,4 x 4,2 |
| Tapa superior | BT1 | 24,0 | 10,0 x 10,0 x 0,4 |
| Placa B | J1 | 21,6 | 10,2 x 1,6 x 2,5 |
| Cuerpo | FB2 | 19,1 | 3,7 x 5,2 x 4,7 |
| Placa separadora con ranuras de placas | C13 | 18,9 | 3,6 x 4,4 x 4,2 |
| Cuerpo | U4 | 17,9 | 48,6 x 3,5 x 26,0 |
| C2 | D10 | 17,1 | 3,7 x 3,8 x 2,3 |
| Caja de alta tensión | R30 | 15,6 | 26,8 x 8,6 x 1,6 |
| Cuerpo | D7 | 14,0 | 3,0 x 4,8 x 4,3 |
| Cuerpo | Q1 | 10,8 | 10,5 x 2,5 x 1,2 |
| Cuerpo | Q2 | 10,8 | 10,5 x 2,5 x 1,2 |
| U2 | D2 | 10,6 | 5,7 x 2,8 x 5,0 |
| D4 | FB1 | 8,3 | 0,9 x 7,0 x 2,2 |
| Cuerpo | R23 | 7,4 | 2,2 x 4,2 x 4,0 |
| Cuerpo | R9 | 7,4 | 2,2 x 4,2 x 4,0 |
| Cuerpo | R28 | 7,4 | 2,2 x 4,2 x 4,0 |
| Cuerpo | R1 | 7,4 | 2,2 x 4,2 x 4,0 |
| Cuerpo | R3 | 7,4 | 2,2 x 4,2 x 4,0 |
| Cuerpo | R11 | 7,4 | 2,2 x 4,2 x 4,0 |
| Cuerpo | Q5 | 6,7 | 2,3 x 2,4 x 3,5 |
| Cuerpo | Q3 | 6,7 | 2,3 x 2,4 x 3,5 |
| Cuerpo | Q4 | 6,7 | 2,3 x 2,4 x 3,5 |
| Cuerpo | R24 | 6,5 | 2,2 x 3,4 x 4,0 |
| U2 | D3 | 6,4 | 4,7 x 2,0 x 4,4 |
| Cuerpo | R4 | 6,4 | 2,2 x 3,4 x 4,0 |
| Cuerpo | R10 | 6,4 | 2,2 x 3,4 x 4,0 |
| Cuerpo | D1 | 6,4 | 2,3 x 3,8 x 4,2 |
| Cuerpo | C21 | 6,1 | 3,3 x 3,4 x 2,2 |
| S2 | D2 | 6,0 | 0,9 x 2,8 x 6,6 |
| Soporte de la placa de protección U1 | U6 | 5,3 | 1,2 x 11,0 x 0,4 |
| Tapa superior | S1 | 4,8 | 10,0 x 4,0 x 2,0 |
| Cuerpo | C10 | 4,5 | 2,7 x 3,4 x 2,1 |
| Cuerpo | C17 | 4,5 | 2,7 x 3,4 x 2,1 |
| Cuerpo | C18 | 4,5 | 2,7 x 3,4 x 2,1 |
| Cuerpo | C20 | 4,5 | 2,7 x 3,4 x 2,1 |
| Cuerpo | C22 | 4,5 | 2,7 x 3,4 x 2,1 |
| Cuerpo | C23 | 4,5 | 2,7 x 3,4 x 2,1 |
| C4 | D10 | 4,3 | 4,0 x 3,4 x 2,3 |
| Caja de alta tensión | U4 | 4,1 | 21,0 x 0,6 x 26,0 |
| Cuerpo | D4 | 3,7 | 1,8 x 3,1 x 4,3 |
| Cuerpo | C1 | 3,6 | 1,9 x 1,3 x 5,2 |
| Tapa superior | S2 | 3,2 | 10,0 x 4,0 x 2,0 |
| Tapa superior | U5 | 3,0 | 10,0 x 2,0 x 0,9 |
| FB2 | R1 | 2,0 | 0,5 x 6,3 x 1,6 |
| FB2 | R17 | 2,0 | 0,5 x 6,3 x 1,6 |
| Caja de alta tensión | U7 | 1,1 | 10,8 x 0,6 x 0,6 |
| Cuerpo | D6 | 1,1 | 1,2 x 2,4 x 3,7 |
| Cuerpo | D9 | 1,1 | 1,2 x 2,4 x 3,7 |
| Cuerpo | C9 | 1,0 | 1,3 x 0,8 x 3,5 |
| Cuerpo | C19 | 1,0 | 1,3 x 0,8 x 3,5 |
| Cuerpo | R17 | 0,7 | 1,5 x 2,1 x 3,6 |
| Cuerpo | R20 | 0,7 | 1,5 x 2,1 x 3,6 |
| Placa separadora con ranuras de placas | R7 | 0,6 | 1,7 x 1,6 x 2,0 |
| Placa separadora con ranuras de placas | R8 | 0,6 | 1,7 x 1,6 x 2,0 |
| Placa separadora con ranuras de placas | R20 | 0,6 | 1,7 x 1,6 x 2,0 |
| Placa separadora con ranuras de placas | R24 | 0,6 | 1,7 x 1,6 x 2,0 |
| Placa separadora con ranuras de placas | R25 | 0,6 | 1,7 x 1,6 x 2,0 |
| Placa separadora con ranuras de placas | R26 | 0,6 | 1,7 x 1,6 x 2,0 |
| Placa separadora con ranuras de placas | R32 | 0,6 | 1,7 x 1,6 x 2,0 |
| Caja de alta tensión | U3 | 0,5 | 15,9 x 0,6 x 0,6 |
| Tapa de la caja de alta tensión | U5 | 0,5 | 3,2 x 0,6 x 0,6 |
| Caja de alta tensión | R7 | 0,2 | 0,5 x 0,6 x 3,1 |
| Caja de alta tensión | R8 | 0,2 | 0,5 x 0,6 x 3,1 |
| Caja de alta tensión | R9 | 0,2 | 0,5 x 0,6 x 3,1 |
| Caja de alta tensión | R15 | 0,2 | 0,5 x 0,6 x 3,1 |
| Caja de alta tensión | R18 | 0,2 | 0,5 x 0,6 x 3,1 |
| Caja de alta tensión | R20 | 0,2 | 0,5 x 0,6 x 3,1 |
| Caja de alta tensión | R23 | 0,2 | 0,5 x 0,6 x 3,1 |
| Caja de alta tensión | R24 | 0,2 | 0,5 x 0,6 x 3,1 |
| Caja de alta tensión | R25 | 0,2 | 0,5 x 0,6 x 3,1 |
| Caja de alta tensión | R26 | 0,2 | 0,5 x 0,6 x 3,1 |
| Caja de alta tensión | R32 | 0,2 | 0,5 x 0,6 x 3,1 |
| Caja de alta tensión | Q1 | 0,2 | 0,8 x 0,6 x 0,5 |
| Caja de alta tensión | Q2 | 0,2 | 0,8 x 0,6 x 0,5 |
| Caja de alta tensión | C19 | 0,2 | 3,0 x 0,6 x 0,5 |
| Caja de alta tensión | C11 | 0,2 | 5,6 x 0,6 x 0,5 |
| Caja de alta tensión | C12 | 0,2 | 5,6 x 0,6 x 0,5 |
| Caja de alta tensión | C20 | 0,2 | 5,6 x 0,6 x 0,5 |
| Caja de alta tensión | C21 | 0,2 | 5,6 x 0,6 x 0,5 |
| Caja de alta tensión | C22 | 0,2 | 5,6 x 0,6 x 0,5 |
| Caja de alta tensión | C23 | 0,2 | 5,6 x 0,6 x 0,5 |
| U2 | S2 | 0,2 | 2,2 x 0,2 x 0,3 |
| D4 | R10 | 0,1 | 0,2 x 5,9 x 1,0 |
| Caja de alta tensión | C6 | 0,1 | 0,5 x 0,6 x 0,5 |

## Lo que se sale del cuerpo por los lados (R1: nada puede pasar de Ø66 mm)

- F1: 6,9 mm
- Q1: 3,9 mm
- Q2: 3,9 mm
- D7: 3,7 mm
- R9: 3,2 mm
- R28: 3,2 mm
- R1: 3,2 mm
- R3: 3,2 mm
- R11: 3,2 mm
- R23: 3,2 mm
- FB2: 2,1 mm
- Tornillos M3: 1,7 mm
- R4: 1,3 mm
- R10: 1,3 mm
- R24: 1,3 mm
- D1: 0,6 mm
- C21: 0,5 mm
- U3: 0,4 mm
- Q5: 0,4 mm
- Q3: 0,4 mm
- Q4: 0,4 mm
- D4: 0,1 mm
- C10: 0,1 mm
- C17: 0,1 mm
- C18: 0,1 mm
- C20: 0,1 mm
- C22: 0,1 mm
- C23: 0,1 mm

Por arriba, lo más alto de la tapa (sin antena ni enganche) llega a z = 114,9 mm (límite 115).

## Cables que tienen que atravesar algo (13 de 49)

| Cable | Pieza | Volumen (mm³) | Tamaño (mm) |
|---|---|---:|---|
| W44 | Caja de alta tensión | 586,6 | 14,1 x 9,9 x 47,1 |
| W44 | Tapa de la caja de alta tensión | 61,2 | 7,2 x 7,3 x 4,2 |
| W48 | Tapa superior | 15,2 | 6,5 x 1,7 x 7,0 |
| W44 | U10 | 11,8 | 9,9 x 7,4 x 42,0 |
| W48 | BZ1 | 11,7 | 5,8 x 2,7 x 3,5 |
| W44 | Placa separadora con ranuras de placas | 6,5 | 10,5 x 7,2 x 1,0 |
| W32 | Soporte de la placa de protección U1 | 3,3 | 2,7 x 6,1 x 3,5 |
| W30 | Placa A | 2,5 | 1,6 x 1,6 x 1,9 |
| W34 | Soporte del BME280 | 2,0 | 1,9 x 1,2 x 1,5 |
| W35 | Soporte del BME280 | 2,0 | 1,7 x 1,2 x 1,5 |
| W17 | Soporte del BME280 | 0,9 | 4,0 x 14,0 x 1,1 |
| W17 | Soporte de la placa de protección U1 | 0,8 | 2,0 x 11,0 x 1,1 |
| W27 | Tapa de la caja de alta tensión | 0,7 | 1,6 x 1,3 x 0,9 |
| W40 | Tapa de la caja de alta tensión | 0,6 | 1,6 x 1,1 x 0,8 |
| W29 | Placa A | 0,5 | 2,1 x 1,5 x 0,4 |
| W28 | Placa A | 0,4 | 2,7 x 1,5 x 0,5 |
| W33 | Soporte de la placa de protección U1 | 0,4 | 1,5 x 0,9 x 0,9 |
| W31 | Placa A | 0,4 | 1,8 x 1,5 x 0,5 |

Puentes y enlaces de la cara de soldadura que tocan la caja de alta tensión o su tapa: 12 de 83.
Parejas de cables que se aprietan más de 0,15 mm: 27.
