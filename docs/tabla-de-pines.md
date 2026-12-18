# Tabla de pines y conexiones

Generada con `python tools/tablas.py` a partir del esquema y de `config.h`. No la editéis a mano.

Las patillas se cuentan desde la antena, con el conector USB hacia abajo y la chapa metálica a la vista. **Antes de soldar, comprobad que los nombres impresos en vuestra placa coinciden.**

## ESP32 del CanSat

| GPIO | Lado y posición | Red del esquema | Nombre en `config.h` | Para qué sirve |
|---|---|---|---|---|
| EN | izquierda, 1 | libre | | Reinicio, sin conectar |
| 36 | izquierda, 2 | `BAT_MED` | `PIN_BATERIA` | Mide la bateria (dividida entre 2) |
| 39 | izquierda, 3 | `TAPON_MED` | `PIN_TAPON` | Detecta el tapon de armado (dividido entre 2) |
| 34 | izquierda, 4 | `LORA_DIO0` | `PIN_LORA_DIO0` | Radio: aviso de trama |
| 35 | izquierda, 5 | `SD_MISO` | `PIN_SD_MISO` | microSD: datos hacia el ESP32 |
| 32 | izquierda, 6 | `ZUMBADOR` | `PIN_ZUMBADOR` | Zumbador (con Q5) |
| 33 | izquierda, 7 | `LED_ESTADO` | `PIN_LED` | LED verde de estado |
| 25 | izquierda, 8 | `HV_ARMAR` | `PIN_HV_ARMAR` | Propulsor, primera orden (Q1) |
| 26 | izquierda, 9 | `HV_DISPARO` | `PIN_HV_DISPARO` | Propulsor, segunda orden (Q2) |
| 27 | izquierda, 10 | `RADIO_ACTIVA` | `PIN_RADIO_ACTIVA` | Interruptor de la radio |
| 14 | izquierda, 11 | `SD_SCK` | `PIN_SD_SCK` | microSD: reloj |
| 12 | izquierda, 12 | libre | | **No conectar nada**: si recibe tensión al arrancar, la placa no arranca |
| 13 | izquierda, 13 | `SD_MOSI` | `PIN_SD_MOSI` | microSD: datos hacia la tarjeta |
| GND | izquierda, 14 | `GND` | | Alimentación |
| VIN | izquierda, 15 | `+5V` | | Alimentación |
| 23 | derecha, 1 | `LORA_MOSI` | `PIN_LORA_MOSI` | Radio: datos hacia la radio |
| 22 | derecha, 2 | `SCL` | `PIN_I2C_SCL` | Reloj del bus I2C |
| 1 | derecha, 3 | libre | | Lo usa el USB |
| 3 | derecha, 4 | libre | | Lo usa el USB |
| 21 | derecha, 5 | `SDA` | `PIN_I2C_SDA` | Datos del bus I2C (BME280 y ADS1115) |
| 19 | derecha, 6 | `LORA_MISO` | `PIN_LORA_MISO` | Radio: datos hacia el ESP32 |
| 18 | derecha, 7 | `LORA_SCK` | `PIN_LORA_SCK` | Radio: reloj |
| 5 | derecha, 8 | `LORA_NSS` | `PIN_LORA_NSS` | Radio: seleccion |
| 17 | derecha, 9 | `GPS_RX` | `PIN_GPS_TX` | Envia al RX del GPS |
| 16 | derecha, 10 | `GPS_TX` | `PIN_GPS_RX` | Recibe del TX del GPS |
| 4 | derecha, 11 | `LORA_RST` | `PIN_LORA_RST` | Radio: reinicio |
| 2 | derecha, 12 | libre | | LED azul de la propia placa |
| 15 | derecha, 13 | `SD_CS` | `PIN_SD_CS` | microSD: seleccion |
| GND | derecha, 14 | `GND` | | Alimentación |
| 3V3 | derecha, 15 | `+3V3` | | Alimentación |

La estación de tierra usa los mismos seis pines de la radio. El resto queda libre y se alimenta por USB.

## Todas las conexiones del CanSat, red a red

Cada fila es un mismo punto eléctrico. `R1.2` significa patilla 2 de R1.

| Red | Pines unidos |
|---|---|
| `+12V_HV` | C16.1, C17.1, D4.1, Q1.3, R10.1, U3.3 |
| `+3V3` | C7.1, C8.1, C9.1, C10.1, C11.1, C12.1, D8.1, R4.1, R7.1, R8.1, R9.1, R23.1, U4.30, U5.1, U6.1, U6.5, U7.1, U8.1 |
| `+5V` | BZ1.1, C3.1, C4.1, C13.1, C14.1, D1.1, U4.15, U9.1 |
| `5V_ELEV` | D1.2, U2.3 |
| `AIN0` | C21.1, R25.2, U7.7 |
| `AIN1` | C23.1, R26.2, U7.8 |
| `ANILLO` | D5.2, D6.1, D7.1, R20.1, R25.1, X1.2 |
| `ANT` | AE1.1, U5.9 |
| `BAT+` | BT1.1, U1.1 |
| `BAT-` | BT1.2, U1.2 |
| `BAT_FUS` | F1.2, S1.1 |
| `BAT_HV` | F2.1, J1.2, R3.1, R5.1 |
| `BAT_HV_F` | F2.2, FB1.1 |
| `BAT_HV_L` | C15.1, FB1.2, U3.1 |
| `BAT_MED` | C5.1, R1.2, R2.1, U4.2 |
| `BAT_PROT` | F1.1, U1.3 |
| `BZ_B` | Q5.2, R29.2 |
| `BZ_C` | BZ1.2, Q5.1 |
| `GND` | C1.2, C2.2, C3.2, C4.2, C5.2, C6.2, C7.2, C8.2, C9.2, C10.2, C11.2, C12.2, C13.2, C14.2, C15.2, C16.2, C17.2, C18.2, C19.2, C20.2, C24.2, D2.1, D3.1, D4.2, D7.2, D9.2, D10.1, Q3.3, Q4.3, Q5.3, R2.2, R6.2, R12.2, R15.2, R17.2, R22.2, R24.2, S2.2, U1.4, U2.2, U3.2, U3.4, U4.14, U4.29, U5.2, U6.2, U6.6, U7.2, U7.5, U8.2, U9.2, U10.2 |
| `GPS_RX` | U4.24, U9.4 |
| `GPS_TX` | U4.25, U9.3 |
| `HILO` | R30.1, R35.2, X1.1 |
| `HV_ARMAR` | R11.1, R12.1, U4.8 |
| `HV_DISPARO` | R14.1, R15.1, U4.9 |
| `HV_DIV1` | R30.2, R31.1 |
| `HV_IN` | C18.1, FB2.1, Q2.2, R16.1, R21.1, R22.1 |
| `HV_IN_F` | FB2.2, U10.1 |
| `HV_IN_MED` | C24.1, R16.2, R17.1, U7.9 |
| `HV_MEDIO` | Q1.2, Q2.3, R13.1 |
| `HV_OUT` | R33.1, U10.3 |
| `HV_S1` | R33.2, R34.1 |
| `HV_S2` | R34.2, R35.1 |
| `LED_A` | D10.2, R28.2 |
| `LED_ARM` | D2.2, R3.2 |
| `LED_ESTADO` | R28.1, U4.7 |
| `LED_HV` | D3.2, R21.2 |
| `LORA_DIO0` | U4.4, U5.8 |
| `LORA_MISO` | U4.21, U5.4 |
| `LORA_MOSI` | U4.16, U5.5 |
| `LORA_NSS` | U4.23, U5.6 |
| `LORA_RST` | U4.26, U5.7 |
| `LORA_SCK` | U4.22, U5.3 |
| `Q1_G` | Q1.1, R10.2, R18.1 |
| `Q2_G` | Q2.1, R13.2, R19.1 |
| `Q3_B` | Q3.2, R11.2 |
| `Q3_C` | Q3.1, R18.2 |
| `Q4_B` | Q4.2, R14.2 |
| `Q4_C` | Q4.1, R19.2 |
| `RADIO_ACTIVA` | R4.2, S2.1, U4.10 |
| `SCL` | R8.2, U4.17, U6.3, U7.3 |
| `SDA` | R7.2, U4.20, U6.4, U7.4 |
| `SD_CS` | U4.28, U8.6 |
| `SD_MISO` | R9.2, U4.5, U8.4 |
| `SD_MOSI` | U4.13, U8.5 |
| `SD_SCK` | U4.11, U8.3 |
| `TAPON_MED` | C6.1, R5.2, R6.1, U4.3 |
| `VBAT` | C1.1, C2.1, J1.1, R1.1, S1.2, U2.1 |
| `VBIAS` | C19.1, C20.1, C21.2, C22.2, C23.2, D5.1, D6.2, R20.2, R23.2, R24.1, R32.2, U7.10 |
| `VDIV` | C22.1, D8.2, D9.1, R26.1, R31.2, R32.1 |
| `ZUMBADOR` | R29.1, U4.6 |

## Componentes

| Ref. | Valor |
|---|---|
| AE1 | Hilo 165 mm |
| BT1 | 18650 3 Ah |
| BZ1 | Activo 5 V |
| C1 | 100 uF 16 V |
| C2 | 100 nF |
| C3 | 100 uF 16 V |
| C4 | 100 nF |
| C5 | 100 nF |
| C6 | 100 nF |
| C7 | 47 uF 16 V |
| C8 | 100 nF |
| C9 | 47 uF 16 V |
| C10 | 100 nF |
| C11 | 100 nF |
| C12 | 100 nF |
| C13 | 47 uF 16 V |
| C14 | 100 nF |
| C15 | 100 uF 16 V |
| C16 | 100 uF 25 V |
| C17 | 100 nF 50 V |
| C18 | 100 nF 50 V |
| C19 | 10 uF 16 V |
| C20 | 100 nF |
| C21 | 1 uF |
| C22 | 10 nF |
| C23 | 100 nF |
| C24 | 100 nF |
| D1 | 1N5817 |
| D2 | Rojo ARMADO |
| D3 | Ambar GENERADOR |
| D4 | P6KE15A |
| D5 | 1N4148 |
| D6 | 1N4148 |
| D7 | P6KE18CA |
| D8 | 1N4148 |
| D9 | 1N4148 |
| D10 | Verde estado |
| F1 | Rearmable 1,85 A |
| F2 | Rearmable 0,5 A |
| FB1 | Ferrita |
| FB2 | Ferrita |
| J1 | Tapon de armado |
| Q1 | IRF9540N |
| Q2 | IRF9540N |
| Q3 | BC547B |
| Q4 | BC547B |
| Q5 | BC547B |
| R1 | 100 k |
| R2 | 100 k |
| R3 | 1 k |
| R4 | 10 k |
| R5 | 100 k |
| R6 | 100 k |
| R7 | 4,7 k |
| R8 | 4,7 k |
| R9 | 10 k |
| R10 | 10 k |
| R11 | 4,7 k |
| R12 | 47 k |
| R13 | 10 k |
| R14 | 4,7 k |
| R15 | 47 k |
| R16 | 100 k |
| R17 | 22 k |
| R18 | 1 k |
| R19 | 1 k |
| R20 | 1 k 0,1 % |
| R21 | 4,7 k |
| R22 | 10 k |
| R23 | 1 k 0,1 % |
| R24 | 1 k 0,1 % |
| R25 | 1 k |
| R26 | 1 k |
| R28 | 330 |
| R29 | 4,7 k |
| R30 | 1 G 10 kV |
| R31 | 1 G 10 kV |
| R32 | 100 k 0,1 % |
| R33 | 330 k VR37 |
| R34 | 330 k VR37 |
| R35 | 330 k VR37 |
| S1 | General |
| S2 | Radio ON/OFF |
| U1 | Proteccion 1S 3 A |
| U2 | U3V16F5 |
| U3 | MT3608 a 12,0 V |
| U4 | ESP32 DevKit 30 pines |
| U5 | Ra-02 (SX1278) |
| U6 | GY-BME280 3,3 V |
| U7 | ADS1115 (0x48) |
| U8 | Lector microSD 3,3 V |
| U9 | BN-220 |
| U10 | Ionizador 12 V / -6 a -8 kV |
| X1 | Hilo 0,05 mm / anillo 45 mm |
