# Consumo eléctrico y autonomía (est.)

Son cálculos con datos típicos de las hojas de datos y de los vendedores, **no medidas**. La medida real es el pendiente P9 de [la especificación](especificacion.md#pendiente-de-medir-o-consultar): 4 h encendido con la batería cargada, apuntando la tensión cada 30 min.

## Rama de la electrónica (siempre encendida)

La batería alimenta el elevador U2 (5 V), que alimenta la placa ESP32. El regulador de la placa da 3,3 V a todos los módulos. Ese regulador es lineal: la corriente a 5 V es la misma que a 3,3 V.

| Consumidor (a 3,3 V) | Corriente media (est.) | De dónde sale |
|---|---|---|
| ESP32 a 240 MHz, sin WiFi ni Bluetooth, dos núcleos trabajando | 50 mA | Hoja de datos del ESP32 (30-68 mA con la CPU activa y la radio apagada) |
| GPS BN-220 buscando o siguiendo satélites | 30 mA | Ficha del vendedor (u-blox M8030) |
| Radio Ra-02: escucha el 92 % del tiempo (~11 mA) y emite el 8 % a 10 dBm (~45 mA) | 15 mA | Hoja de datos del SX1278 |
| microSD escribiendo 50 filas por segundo | 15 mA de media, picos de 100 mA | Valores típicos de tarjetas SD en modo SPI |
| BME280, ADS1115, divisores | 1 mA | Hojas de datos |
| LED verde de estado (330 Ω, parpadeo al 50 %) | 2 mA | Cálculo |
| **Total a 3,3 V (y a 5 V)** | **113 mA** | |

Potencia a 5 V: 5 V × 0,113 A = 0,57 W. Con el elevador U2 al 85 % de rendimiento (est.), de la batería (3,7 V de media) salen 0,57 ÷ 0,85 ÷ 3,7 = **0,18 A**.

## Rama del propulsor (solo con el tapón puesto)

El tapón de armado J1 corta la batería del elevador de 12 V (U3), así que en la mesa y en la rampa, hasta el último momento, esta rama no gasta nada.

| Consumidor | Corriente de la batería (est.) |
|---|---|
| LED rojo de armado (R3, 1 kΩ) y divisor del tapón | 3 mA |
| Elevador U3 sin carga | 2 mA |
| Generador encendido (solo durante el descenso, como mucho 180 s, la mitad del tiempo) | Desconocida: sin ficha del módulo. Ver abajo |

**Límite del fusible F2 (0,5 A):** con el elevador al 85 % (est.) y la batería a 3,7 V, el generador puede gastar como mucho 3,7 × 0,5 × 0,85 ÷ 12 ≈ **0,13 A a 12 V** (1,6 W) antes de que salte F2. Las fichas de módulos parecidos dan entre 0,03 y 0,2 A, así que **hay que medirlo en P2** con el polímetro en serie (escala de 10 A) en la entrada del generador. Si pasa de 0,1 A, hay que replantear F2 y el elevador antes de seguir.

## Total y autonomía

| Situación | Corriente de la batería (est.) |
|---|---|
| Esperando en la rampa, sin tapón | 0,18 A |
| Con el tapón puesto, propulsor apagado | 0,19 A |
| **Cifra de diseño** (con margen para la SD y el GPS) | **0,21 A** |

Una 18650 de 3,0 Ah: 3,0 ÷ 0,21 = 14 h. Contando que no se aprovecha toda la carga (se para en 3,3 V), quedan unas **12-13 h** (est.). Las bases piden al menos 4 h (R4), así que hay margen de sobra aunque el consumo real fuese el doble.

El vuelo con el propulsor encendido 90 s de 180 s, aunque el generador gastase 0,13 A a 12 V (0,5 A de la batería), solo resta unos 0,5 A × 90 s = 12 mAh.
