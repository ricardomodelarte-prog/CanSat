# Primera compra: módulos para medir antes de pedir las PCB

Hoja corta del 24 de diciembre de 2026. **No hay nada comprado ni medido.** Los precios, las existencias y los plazos están leídos hoy en cada tienda, salvo donde se dice otra cosa.

> **⛔ La PCB v1.0 no se puede pedir.** Las huellas de U2, U3 y U5 no coinciden con las piezas reales. Se prepara la **v1.1**. Estas piezas se compran para medirlas y comprobar la v1.1 **antes** de encargarla.
>
> **⛔ U5 (radio Ra-02): NO COMPRAR TODAVÍA.** Falta decidir entre el módulo con placa adaptadora y la Ra-02 soldada directamente a la PCB.

**Fecha límite de esta compra: domingo 27 de diciembre de 2026.** Mejor, hoy. El porqué está en [Las fechas](#las-fechas).

## Qué hay que pedir

Hace falta la cuenta y la tarjeta de un adulto. Prepara el pedido Pablo y lo revisa Ricardo.

| ✔ | Pieza | Modelo exacto | Uds. | Tienda y enlace | Precio con IVA | Existencias | Plazo que da la tienda |
|:--:|---|---|---:|---|---:|---|---|
| ☐ | **U2**, elevador de 5 V | Pololu **U3V16F5** (n.º 4941) | 1 | [Opencircuit](https://opencircuit.shop/product/5v-step-up-voltage-regulator-u3v16f5) (Países Bajos) | 14,25 € | 432, en almacén externo | «5 to 7 days» |
| ☐ | **U3**, elevador de 12 V | Pololu **U3V16F12** (n.º 4945) | 1 | [Opencircuit](https://opencircuit.shop/product/12v-step-up-voltage-regulator-u3v16f12) | 14,25 € | 409, en almacén externo | «5 to 7 days» |
| ☐ | **U4**, placa ESP32 | Joy-it **SBC-NodeMCU-ESP32**, 30 pines, **microUSB** (no la variante USB-C) | 1 (ver la nota) | [Reichelt](https://www.reichelt.com/es/es/shop/producto/modulo_wifi_y_bluetooth_nodemcu_esp32-219897) (Alemania) | 7,42 € | Disponible | 4-5 días laborables |
| ⛔ | **U5**, radio | **NO COMPRAR TODAVÍA** | – | – | – | – | – |
| ☐ | **U7**, conversor | Módulo **ADS1115** de 28 × 17 mm (SATKIT) | 1 | [Amazon.es](https://www.amazon.es/dp/B07DSXDS4C) | 5,27 € | En stock | Pedido hoy, 31 de diciembre |
| ☐ | **Q1 y Q2**, transistores | Infineon **IRFU9024NPBF** (encapsulado IPAK, de patas) | 2 | [DigiKey](https://www.digikey.es/es/products/detail/infineon-technologies/IRFU9024NPBF/812405) (EE. UU.) | 2,47 € cada uno | 5.153 | 48 h de viaje, más la aduana |
| ☐ | **F1**, fusible de 1,85 A | Bourns **MF-R185** | 1 | [DigiKey](https://www.digikey.es/es/products/detail/bourns-inc/MF-R185/259973) | 0,62 € | 3.965 | Igual |
| ☐ | **F2**, fusible de 0,5 A | Bourns **MF-R050** | 1 | [DigiKey](https://www.digikey.es/es/products/detail/bourns-inc/MF-R050/259965) | 0,52 € | 13.496 | Igual |

**Repuestos, si queréis:** un transistor, un F1 y un F2 más cuestan 3,61 € y van en el mismo envío.

**La nota de U4.** Ricardo ya tiene una placa ESP32. No sabemos si es la Joy-it: hay que mirarlo. La que se compra aquí es la segunda, la de la estación de tierra. Se miden las dos y **vuela la que coincida con la PCB**; la otra se queda en tierra, donde vale cualquiera de 30 pines.

### Cuánto cuesta

| Tienda | Piezas | Envío | Total |
|---|---:|---:|---:|
| Opencircuit | 28,50 € | [12,50 €](https://opencircuit.shop/orderinginformation) | 41,00 € |
| DigiKey | 6,08 € | [25,00 €](https://www.digikey.es/es/help-support/delivery-information/delivery-time-and-cost), gratis desde 75 € | 31,08 € |
| Reichelt | 7,42 € | [9,95 €](https://www.reichelt.com/es/es/shop/servicio/-12_28) | 17,37 € |
| Amazon.es | 5,27 € | 4,01 € | 9,28 € |
| **Total** | **47,27 €** | **51,46 €** | **98,73 €** |

El envío cuesta más que las piezas. Hay dos formas de ahorrar:

1. **Pedir a la vez lo demás de DigiKey** de la [lista de la compra](../hardware/lista-de-compra.md): R20, R23, R24, R30-R35 y D7. Hacen falta con cualquier versión de la placa, y así solo se paga un envío.
2. **Que compre el instituto en [Botland](https://botland.store/converters-step-up/22475-step-up-voltage-regulator-u3v16f5-5v-2a-pololu-4941.html)** (Polonia). Cada Pololu cuesta allí 7,13 €, hay existencias, sale en 24 horas y tarda 2-5 días; el envío, desde unos 8 €. Pero la página de envíos dice que solo atiende a empresas registradas. [PENDIENTE: preguntar al mentor si el instituto puede]

### Lo que no se ha podido comprobar

- **Opencircuit:** no dice si sus 5-7 días valen para España. Contamos uno o dos más. [PENDIENTE: preguntarlo o verlo al pagar]
- **DigiKey:** no dice cuánto tarda la aduana, ni si los 25 € llevan IVA. [PENDIENTE: verlo en el carrito]. También anuncia los Pololu, pero no los vende en euros.
- **RS**, que era la tienda anterior de Q1 y Q2, no deja abrir su página (error 503): su precio de 0,74 € está sin comprobar hoy.
- **TME** tiene Q1/Q2 y F2, pero no F1, y del U3V16F5 tiene 0 unidades.
- **RobotShop** solo tenía hoy 1 unidad del U3V16F12 y ninguna del U3V16F5.

## Las fechas

Se cuentan solo días laborables. En Madrid son fiesta el **25 de diciembre, el 1 de enero y el 6 de enero**. Vamos hacia atrás desde el pedido de las PCB:

| Paso | Fecha buena | Como muy tarde |
|---|---|---|
| Pedir las PCB (primera tanda) | **Lunes 11 de enero** | **Jueves 14 de enero** |
| Corregir lo que no cuadre, repetir las comprobaciones y hacer la prueba 1:1 | 9 y 10 de enero | Miércoles 13 |
| Medir las piezas | Viernes 8 | Martes 12 |
| Tener **todas** las piezas en la mano | Jueves 7 o viernes 8 | Lunes 11 |
| **Pedirlas** | **Hoy, 24 de diciembre** | **Domingo 27 de diciembre** |

**De dónde sale el 27.** Lo que se pide en fin de semana sale el lunes 28. Desde ahí se cuenta así: 29 (1), 30 (2), 31 (3), 4 (4), 5 (5), 7 (6), 8 (7) y 11 de enero (8 días).

| Tienda | Días laborables que contamos | Llegaría |
|---|---|---|
| Opencircuit | 5-7, más 1 de margen para España (**supuesto**) | Del 5 al 11 de enero |
| Reichelt | [4-6 para España](https://www.reichelt.com/es/es/shop/servicio/-12_27) | Del 4 al 7 de enero |
| DigiKey | 2 de viaje, más 1-3 de aduana (**supuesto**) | Del 31 de diciembre al 5 de enero |
| Amazon.es (SATKIT) | 4: es lo que da hoy | Hacia el 4 de enero |

**Los que mandan son los Pololu.** Con el 28 ya no queda ni un día libre. Si no llegan a tiempo, son las únicas piezas de las que hay [plano con cotas del fabricante](https://www.pololu.com/file/0J1921/step-up-voltage-regulator-u3v16fx-dimensions.pdf): el equipo y el mentor deciden si basta con él o si se usan las placas perforadas.

- **U5** hay que decidirla pronto. La radio con adaptador que está en la lista tardaba hoy 3 días laborables en Amazon. Para medirla el 8 de enero hay que pedirla **como muy tarde el domingo 3 de enero**.
- **Segunda tanda de PCB,** si la primera sale mal: como muy tarde, el **28 de enero**. Las cuentas están en el [informe de la PCB](../mecanica/render/informe/solucion-pcb.md#6-precio-y-plazo).
- Con envío económico, la primera tanda habría que pedirla el 4 de enero. Con estas fechas **no llega**: hay que contar con el envío rápido.

## Hoja de medidas

**Para imprimir:** [`hoja-de-medidas-pcb.pdf`](../documentos/imprimir/hoja-de-medidas-pcb.pdf), A4, al 100 %. Lleva cada pieza dibujada a tamaño real.

**Por qué se mide.** El programa que comprueba la PCB la compara con el circuito, no con la pieza de verdad. Si el dibujo de una pieza está mal, el programa no se entera. Así se coló el error de la v1.0.

**Cómo.** Con calibre. Cada medida, tres veces y entre dos personas. Se apuntan las tres y cuenta la que más se aleje del valor esperado. Para la distancia entre dos patas, mide de borde izquierdo a borde izquierdo: sale lo mismo que entre centros y es más fácil. La separación total se mide de la primera pata a la última, porque así el error se reparte.

<!-- medidas: esta parte la escribe tools/imprimir_primera_compra.py -->

**U2 y U3.** Pololu U3V16F5 (n.º 4941) y U3V16F12 (n.º 4945). Se miden los dos.

| Qué medir | Valor esperado | Dibujado en la PCB v1.0 | Se acepta | Medido |
|---|---|---|---|---|
| Orden de los pines, con los componentes hacia ti y los pines abajo, de izquierda a derecha | VOUT, GND, VIN (plano de Pololu) | VIN, GND, VOUT. Mal en la v1.0; lo corrige la v1.1 | Exacto | |
| Del primer pin al tercero | 5,08 mm (plano) | 5,08 mm | ±0,1 mm | |
| Lado corto, el de los pines | 8,1 mm (plano) | 13,0 mm. Mal en la v1.0; lo corrige la v1.1 | ±0,3 mm | |
| Lado largo | 13,1 mm (plano) | 8,0 mm. Mal en la v1.0; lo corrige la v1.1 | ±0,3 mm | |
| Del centro de los pines al borde más cercano | 1,27 mm (plano) | 1,0 mm | ±0,3 mm | |
| Grosor del pin (lado del cuadrado) | 0,64 mm (típico) | Agujero de 1,0 mm | 0,67 mm o menos | |

**U4.** Joy-it SBC-NodeMCU-ESP32, 30 pines. Mide también la placa que ya tiene Ricardo.

| Qué medir | Valor esperado | Dibujado en la PCB v1.0 | Se acepta | Medido |
|---|---|---|---|---|
| Orden de los pines, con el USB arriba y los componentes hacia ti | El del dibujo (hoja de Joy-it) | El mismo | Exacto, los 30 | |
| Separación entre las dos filas | [PENDIENTE: el fabricante no la da] | 22,86 mm | ±0,3 mm. Si sale 25,4, no vale | |
| Del primer pin al 15, en una fila | 35,56 mm (14 pasos de 2,54) | 35,56 mm | ±0,2 mm | |
| Ancho y largo de la placa | 26 × 48 mm (hoja de Joy-it) | 26 × 48 mm | ±0,3 mm | |
| Del pin de arriba al borde del USB | [PENDIENTE: el fabricante no la da] | 6,2 mm | ±0,5 mm | |
| Grosor del pin | 0,64 mm (típico) | Agujero de 1,0 mm | 0,67 mm o menos | |

**U7.** Módulo ADS1115 de SATKIT.

| Qué medir | Valor esperado | Dibujado en la PCB v1.0 | Se acepta | Medido |
|---|---|---|---|---|
| Que ponga ADS1115, no ADS1015 | ADS1115 | – | Exacto | |
| Orden de los pines, con los componentes hacia ti y los pines abajo | VDD, GND, SCL, SDA, ADDR, ALRT, A0, A1, A2, A3 (foto del anuncio) | El mismo | Exacto | |
| Del primer pin al décimo | 22,86 mm (9 pasos de 2,54) | 22,86 mm | ±0,2 mm | |
| Largo y ancho | 28 × 17 mm, aproximado (anuncio) | 28,0 × 16,5 mm | ±1,0 mm | |
| Del centro de los pines al borde más cercano | [PENDIENTE: no la dan] | 1,35 mm | ±0,5 mm | |
| Del pin VDD al borde de su lado | [PENDIENTE: no la dan] | 2,6 mm | ±1,0 mm | |
| Grosor del pin | 0,64 mm (típico) | Agujero de 1,0 mm | 0,67 mm o menos | |

**Q1 y Q2.** Infineon IRFU9024NPBF (IPAK).

| Qué medir | Valor esperado | Dibujado en la PCB v1.0 | Se acepta | Medido |
|---|---|---|---|---|
| Orden de las patas, con las letras hacia ti y las patas abajo | G, D, S (hoja de Infineon) | G, D, S | Exacto | |
| De la primera pata a la tercera | 4,57 mm (hoja) | 4,57 mm | ±0,2 mm | |
| Pata: ancho × grueso, cerca de la punta | De 0,64 a 0,89 × de 0,46 a 0,61 mm (hoja) | Agujero de 1,2 mm | 0,90 × 0,65 mm o menos | |
| Cuerpo: ancho × grueso | 6,73 × 2,39 mm como máximo (hoja) | 7,0 × 2,6 mm | Lo dibujado o menos | |

**F1.** Bourns MF-R185, 1,85 A.

| Qué medir | Valor esperado | Dibujado en la PCB v1.0 | Se acepta | Medido |
|---|---|---|---|---|
| Diámetro de la pata | 0,51 mm (hoja de Bourns) | Agujero de 1,1 mm | 0,95 mm o menos | |
| Separación de las patas | 5,1 mm, ±0,7 (hoja) | 5,08 mm | ±0,7 mm: se abren a mano | |
| Disco: diámetro × grueso | 12,0 × 3,0 mm como máximo (hoja) | 12,2 mm, y 3,5 de alto sobre la placa | Lo dibujado o menos | |
| Del doblez de las patas a lo alto del disco | 18,4 mm como máximo (hoja) | 14,4 mm, tumbado | 14,4 mm. Si es más, avisa | |

**F2.** Bourns MF-R050, 0,5 A.

| Qué medir | Valor esperado | Dibujado en la PCB v1.0 | Se acepta | Medido |
|---|---|---|---|---|
| Diámetro de la pata | 0,51 mm (hoja de Bourns) | Agujero de 0,8 mm | 0,70 mm o menos | |
| Separación de las patas | 5,1 mm, ±0,7 (hoja) | 5,08 mm | ±0,7 mm: se abren a mano | |
| Disco: diámetro × grueso | 7,9 × 3,1 mm como máximo (hoja) | 8,1 × 3,2 mm | Lo dibujado o menos | |
| Del doblez de las patas a lo alto del disco | 13,7 mm como máximo (hoja) | 9,7 mm, de pie | 9,7 mm. Si es más, avisa | |

<!-- fin medidas -->

**Si algo no cuadra,** no se fuerza ni se lima. Se apunta, se avisa a Ricardo, se corrige la huella y se repite `hardware/pcb/programas/hacer_pcb.py`, que tiene que acabar en «BIEN».

## La prueba con la placa de papel, a escala 1:1

Se hace con la **v1.1**, cuando todas las piezas estén medidas.

1. Imprimir las placas A y B, cara de componentes, **al 100 %**, sin «ajustar a la página».
2. Medir el borde en el papel: **50,8 × 61,0 mm, con ±0,3 mm**. Si no sale, la impresora ha cambiado la escala y la prueba no vale.
3. Pegar el papel en un cartón y hacer los agujeros con una aguja.
4. Pinchar U2, U3, U4 y U7, y las patas de Q1, Q2, F1 y F2. U5, cuando se decida.
5. Comprobar cuatro cosas: entran **sin forzar**; ninguna pieza monta sobre otra; ninguna se sale del borde; y **el nombre de cada pin del módulo es el mismo que el del plano**.
6. Hacer una foto de cada placa y firmar la hoja dos personas.

Solo si todo está bien se piden las PCB. **Los agujeros del papel no dicen si la pata cabe en el agujero de verdad:** de eso se ocupa el grosor de la hoja de medidas.
