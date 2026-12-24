# Solución v4: interior sin choques y con las dos varillas de acero

> **⛔ Las placas perforadas de este informe NO caben (24-12-2026).** Se colocaron con medidas equivocadas de U2, U3, U4 y U5. Con las reales, el ESP32 y la radio con su adaptador necesitan **48,6 mm** de ancho y hay **46,8**; uno encima del otro, 71,7 mm de alto y hay 61,0. La mejor de 8 búsquedas deja 6 piezas pisándose. Lo comprueba [`no_cabe.py`](../v4/no_cabe.py). **No sueldes nada con estas posiciones y no uses esta versión como plan B.**
>
> **La versión que vale es la de las dos PCB: [solucion-pcb.md](solucion-pcb.md).** Usa la misma estructura que se explica aquí.
>
> | De este informe | ¿Sigue valiendo? |
> |---|---|
> | Piezas impresas, varillas, enganche, caja de alta tensión, aire y orden de montaje | **Sí.** Cambian dos piezas: la tapa superior (hueco de la microSD girado e interruptores de 2,5 mm de ancho) y el núcleo (ranura de 1,4 mm para las PCB de 1,0 mm) |
> | Placas perforadas, puentes, posiciones, largos de los cables, masa, coste y número de choques | **No.** Los buenos están en el informe de la PCB |
> | [`posiciones-v4.csv`](../v4/posiciones-v4.csv), los `solucion-*.csv` sin «pcb» y las imágenes de `imagenes-v4` | **No**, si se mira la electrónica o la tapa superior. Se guardan como historia: no se han vuelto a hacer, porque el programa se para al ver que no cabe |

**Estado: la mecánica se usa; las placas perforadas, no.** Ricardo ha elegido la versión con PCB. No hay nada comprado, impreso ni ensayado. Las piezas están en [`cansat_piezas_v4.fs`](../../cansat_piezas_v4.fs), que ya es la versión con las **PCB de 1,0 mm**. [PENDIENTE: compilarla en Onshape]. La anterior, con placas perforadas, compiló sin errores ni avisos ([resultados](../../README.md#qué-se-ha-comprobado-en-onshape)).

Etiquetas: **calculado** (sale de un programa o de una cuenta), **supuesto** (lo hemos puesto nosotros), **[PENDIENTE: …]** (falta medirlo o decidirlo). No hay ningún dato medido.

![Interior de la v4](../imagenes-v4/02-interior-transparente.png)

## 1. El resultado en pocas líneas

**Ojo:** los números de choques, puentes, masa y coste son los que salieron con las medidas equivocadas. Los buenos están en [solucion-pcb.md](solucion-pcb.md).

- **0 choques** entre 892 sólidos, **pero con cuatro módulos mal dibujados**: piezas impresas, componentes con sus patillas y soldaduras, 185 puentes, 50 cables, tornillos, varillas, contactos, antena y enganche.
- **Cabe todo en Ø66 × 115 mm.** Por encima solo asoman la antena, las tuercas de ojo y el paracaídas (hasta z = 159,5 mm; el límite es 160).
- **Las dos varillas M3 de acero van de abajo a arriba** y el paracaídas tira de ellas, no del PLA.
- **Alta tensión:** siempre hay 3 mm de PLA macizo o 20 mm de aire. No se ha rebajado la regla de la guía.
- **Resistencia:** el factor de seguridad más bajo es **4,1**. Pedíamos 4.
- **Se puede montar:** los 32 pasos entran y el soldador llega a las 93 soldaduras de los cables.
- **Masa: 327 g** (calculada). Si todo saliera en su máximo serían **377 g, y eso sigue pasando de 350 g**: hay que pesar cada pieza.
- **Coste de lo que vuela: 389,71 €** (hoy 332,48 €; límite, 500 €).
- **Con las medidas reales no funciona con placas perforadas.** Hace falta la placa a medida.

Lo más delicado: el interior va muy justo. **Hay que medir las piezas reales antes de imprimir** (apartado 10).

## 2. Qué cambia y por qué

### La idea: un esqueleto y una funda

En el diseño actual cada pieza cuelga del cuerpo con tornillos, y para montarlo hay que meter la mano en un tubo cerrado. En la v4 todo se monta sobre un **esqueleto** abierto. Al final se baja la **funda**, como una camisa, y se cierra con las dos tuercas del enganche.

Las 14 piezas impresas pasan a ser **8**:

| Pieza | Qué junta | Masa (g, calculada, maciza) |
|---|---|---:|
| Cuerpo (funda) | El tubo de 1,2 mm, con un labio arriba que sujeta la tapa | 33,8 |
| Tapa superior | S1, S2, los LED, el zumbador, J1, el paso del USB, el GPS y la microSD | 8,0 (antes, 7,7) |
| Tapita de la celda | El contacto positivo. Se quita con dos tornillos para cambiar la batería | 1,6 |
| Base del conducto | Rejilla, laberinto, soporte del anillo y dos columnas que aíslan las varillas | 21,6 |
| Soporte del hilo | Marco hexagonal y columnita con un enchufe | 3,4 |
| Separador | El suelo de la electrónica, 3 mm macizo | 12,1 |
| Núcleo | Caja de alta tensión, cuna de la celda, carriles de las placas y soporte de U1 y BME280 | 38,7 |
| Tapa de la caja de alta tensión | Cierra la caja por arriba, 3 mm macizo | 2,2 |
| **Total** | | **121** |

### Los demás cambios

| Cambio | Motivo |
|---|---|
| Desaparecen los 9 tornillos M3 que atravesaban el cuerpo | Sus cabezas sobresalían 1,7 mm y no había dónde hacer la rosca |
| Placas de 20 × 24 agujeros (50,8 × 61 mm), con la cara interior a ±16,1 mm del eje | Las de 57 mm no caben a ninguna distancia. Así queda sitio para las soldaduras y para los 3 mm de PLA |
| Todos los componentes se recolocan | **Sustituida por la de la [PCB](../v4-pcb/posiciones-pcb.csv).** La lista vieja está en [`posiciones-v4.csv`](../v4/posiciones-v4.csv) y se ve en las [imágenes de las placas](#13-imágenes) |
| R30-R35 van dentro de la caja, en dos huecos propios | Antes no tenían sitio |
| El cable W44 baja recto y **se enchufa** al hilo | Con la electrónica puesta, el soldador no llegaba |
| El anillo se mete inclinado 15° | Recto no pasa entre las columnas: hay un rebaje para él |

### Componentes que cambian

La función eléctrica es la misma y **los pines del ESP32 no cambian**.

| Ahora | En la v4 | Por qué | Diferencia que hay que saber |
|---|---|---|---|
| U3: MT3608, ajustable | [Pololu U3V16F12](https://www.pololu.com/product/4945), 12 V fijos, 13,1 × 8,1 mm | El MT3608 no cabe | Tiene 3 patillas: **desaparece U3.4**. Ya no se ajusta. Para el ensayo P2 (9 a 12 V) se usa el MT3608 en el taller |
| Q1 y Q2: IRF9540N (TO-220) | [IRFU9024N](https://es.rs-online.com/web/p/mosfet/5411657) (IPAK), canal P, −55 V, 11 A | Ocupan menos de la mitad | Mismo orden de patillas (G, D, S). Aguanta 55 V en vez de 100 V; aquí trabaja a 12 V |
| Contactos de muelle de la celda | Positivo: [Keystone 209](https://www.digikey.fr/en/products/detail/keystone-electronics/209/151583). Negativo: [tira de níquel de 0,15 mm](https://www.ebay.de/itm/226892171404) | Los de muelle no caben en altura | La tira de níquel es también el cable W02 |
| Cable de 26 AWG | [30 AWG de silicona, Ø0,8 mm](https://www.adafruit.com/product/2051), salvo la batería (W01 y W03-W07), que sigue en 22 AWG | Con 26 AWG no pasan todos los cables | Aguanta unos 0,8 A y por ellos pasa menos. Son tramos de 4 a 37 mm |
| Puentes de las placas | [Hilo Kynar de 30 AWG, Ø0,5 mm](https://www.digikey.com/en/products/detail/R30W-0100/K397-ND/221682) | Es el único grosor que cabe junto a la caja | |
| Ojal impreso | 2 [tuercas de ojo M3 de acero inoxidable](https://gsproducts.co.uk/stainless-steel-lifting-eye-nuts-din-582-a4-marine-grade) | El tirón pasa al acero | |
| 3 varillas de nailon | 4 varillas de nailon | Dejan libre el sitio de las varillas de acero | |

También hay dos conexiones nuevas a masa, **W50 y W51**, que unen las varillas a GND. Y en J1 se intercambian los dos pines para que su cable no cruce. Eso no cambia nada: es un puente.

## 3. Problema, solución, comprobación y número

| N.º | Problema | Solución | Cómo se comprueba | Número |
|---:|---|---|---|---|
| 1 | Choques | Esqueleto y funda, y piezas recolocadas | `comprobar_v4.py choques`: 11.008 parejas de sólidos | **0 choques**; 0 piezas fuera de Ø66 × 115 mm |
| 2 | Cables y puentes sin trazar | 185 puentes y 50 cables con su grosor | Lo mismo, más conexiones y curvas | 60 de 60 redes bien; ninguna curva por debajo de 1 diámetro |
| 2 | No se sabía si se puede montar | 32 pasos en orden | `montaje_v4.py`: mueve cada pieza por su camino | 32 de 32 entran; el soldador llega a 93 de 93 |
| 3 | Las varillas no estaban | 2 varillas M3 de 118,8 mm en (0, ±28,7) mm, a GND | Resistencia y distancia a la alta tensión | FS 5,4 a 50 N; 3,0 mm de PLA o más hasta cualquier parte en alta tensión |
| 4 | Tornillos sin rosca y cabezas fuera | Solo quedan los 2 de la tapita, con tuerca metida en la tapa | Choques y contorno | Cabeza avellanada, a ras |
| 5 | Los contactos no cabían | Lámina arriba y tira de níquel abajo | Modelo con las cotas de Keystone | Libre 0,6 mm en altura |
| 6 | J1 sin soporte | Pozo en la tapa superior; el tapón se saca desde arriba | `montaje_v4.py`, paso 32 | Entra y sale sin tocar nada |
| 7 | R30 y R31 a 0,3 mm del generador | Canal propio con pared de 3 mm | `comprobar_v4.py tension`: 400 parejas a menos de 20 mm | Mínimo, **3,0 mm de PLA** |
| 8 | FS de 0,56 y 0,08 a 20 g | Carriles y cuna forman parte del núcleo, de una pieza | `elementos_v4.py` y `resistencia_v4.py` | Mínimo, **4,1** |
| 9 | Holguras de 0 mm | Hueco mínimo por zonas | `comprobar_v4.py holguras` | Apartado 9 |
| – | El aire del propulsor | Rejilla con 7 ranuras y más hueco en el laberinto | `aire_v4.py` | Entrada +21 %, salida +34 % respecto al diseño actual |

**¿Las comprobaciones fallan cuando deben?** Sí. Hemos metido **16 fallos a propósito y se detectan los 16**: 10 en el modelo ([lista](solucion-sabotaje.csv)), 3 en el montaje ([lista](solucion-sabotaje-montaje.csv)) y 3 en el archivo de Onshape.

## 4. Coordenadas

Ejes: z sube desde la cara de abajo. +x va hacia la batería. La placa A está en +y y la placa B en −y. Todo en mm.

| Altura z | Qué hay |
|---|---|
| 0 a 2 | Suelo con la rejilla (nervios hasta 2,5) |
| 8 | Centro del anillo |
| 20 | Hilo |
| 40 a 43 | Separador |
| 43,5 a 108,5 | Celda |
| 43,1 a 104,1 | Placas A y B |
| 50,6 a 93,2 | Hueco del generador |
| 93,2 a 96,2 | Tapa de la caja de alta tensión |
| 111 a 113 | Tapa superior |
| 113 a 115 | Labio de la funda y tapita de la celda |

| Pieza | x | y | z |
|---|---|---|---|
| Varillas de acero | −1,5 a 1,5 | ±27,2 a ±30,2 | 0,2 a 119,0 |
| Tuercas de ojo | −6,5 a 6,5 | ±24,9 a ±32,5 | 115,0 a 130,7 |
| Celda 18650 | 7,5 a 25,9 | −9,2 a 9,2 | 43,5 a 108,5 |
| U10 Generador | −21,1 a 3,9 | −10,5 a 10,5 | 50,9 a 92,9 |
| Cinta de cobre | −21,2 a 4,0 | −10,6 a 10,6 | 71,9 a 91,9 |
| R33, R34 y R35 | −15,6 a −1,6 | centros en 7,2, 0 y −7,2 | 43,4 a 47,4 |
| R30 | −27,5 a −24,9 | −5,0 a 5,0 | 43,5 a 70,9 |
| R31 | −27,5 a −24,9 | −5,0 a 5,0 | 71,3 a 98,7 |
| W44, bajada | centro en −23,2 | centro en 0 | 20 a 45 |
| U1 Protección | 27,2 a 29,6 | −4,0 a 4,0 | 45,5 a 67,5 |
| U6 BME280 | 27,2 a 29,8 | −5,8 a 5,8 | 72,0 a 87,4 |
| U8 Lector microSD | −21,0 a 1,9 | −12,7 a 12,7 | 96,7 a 100,9 |
| U9 GPS | −23,5 a −1,5 | −10,0 a 10,0 | 104,8 a 110,9 |
| J1 Tapón de armado | 20,0 a 25,0 | −20,4 a −14,8 | 104,4 a 114,9 |
| S1 | −17,0 a −7,0 | −24,9 a −22,3 | 103,8 a 114,9 |
| S2 | −29,7 a −27,1 | −5,0 a 5,0 | 103,8 a 114,9 |
| BZ1 Zumbador | 5,9 a 17,9 | 16,2 a 28,2 | 102,6 a 114,5 |
| D2, D3 y D10 (centros) | 8,8; 15,4; −20,2 | −25,0; −21,4; 20,2 | 103,6 a 114,7 |

Las posiciones de U8, S1 y S2 ya están corregidas (24-12-2026). **Lo que sigue es de la versión perforada y no se usa.** Los componentes de las placas van por agujeros (columna y fila) en [`posiciones-v4.csv`](../v4/posiciones-v4.csv). Los puentes, en [`solucion-puentes.csv`](solucion-puentes.csv), y los cables, en [`solucion-cables.csv`](solucion-cables.csv).

## 5. Las varillas y el enganche

![Corte por las dos varillas](../imagenes-v4/05-corte-por-las-varillas.png)

**Por dónde va el tirón.** Paracaídas → brida en V → dos tuercas de ojo → dos varillas de acero → dos tuercas hundidas en la base. El PLA queda apretado entre tuercas y no cuelga de una capa impresa.

**La brida.** Son dos ramas de **150 mm como mínimo** cada una. Con ramas cortas la cuerda tira de lado y dobla las varillas. Con 150 mm el factor de seguridad es 5,4. Va plegada dentro de los 45 mm permitidos.

### ¿A GND o aisladas? A GND

Un metal suelto cerca de la alta tensión se carga y puede soltar una chispa cuando menos lo esperas. Si está unido a GND, su tensión siempre es 0 V. Cada varilla lleva un terminal y un cable corto: W50 a la placa B y W51 a la placa A.

### ¿Están lo bastante lejos del hilo?

- **A través del PLA.** Cada varilla va dentro de una columna de PLA de 3,05 mm de pared; contando el hueco de la varilla hay 3,25 mm hasta el metal. Con un valor prudente de 10 kV/mm, 3 mm aguantan 10 × 3 = 30 kV. El generador da 8 kV como máximo, así que aguantan 3,75 veces lo necesario. En [un ensayo publicado](https://www.vde-verlag.de/proceedings-en/455978028.html), el PLA impreso aguantó unos 32 kV/mm.
- **Rodeando la columna por el aire.** El camino más corto sube del hilo a la junta con el separador (17,9 mm) y entra por ella hasta el metal (3,3 mm). Son **21,2 mm**, más de los 20 que pide la guía. Además, esa junta se sella con silicona.
- **El anillo está mucho más cerca** (12 mm). Si salta una chispa, irá al anillo, como está previsto.
- **Si aun así llegara a la varilla,** R33-R35 limitan la corriente: 8.000 V / 990.000 Ω = 8 mA.

El 10 kV/mm es **supuesto**: una pieza mal impresa, con huecos, aguanta menos. Por eso esas paredes van macizas y se miden con el calibre. No es un permiso para encender: **la alta tensión solo se prueba con el mentor delante, y en vuelo solo con permiso escrito de la organización.**

**Dos precauciones.** Las varillas a GND pasan a 1 mm de algunas patillas de la placa B: se cubren con termorretráctil fino por encima del separador. Y son metal cerca de la antena: hay que medir el alcance de la radio con las varillas puestas. [PENDIENTE: ensayo de alcance]

## 6. Resistencia

Límites del PLA (los de [`resistencia.md`](../../resistencia.md)): 45 MPa en el plano de las capas, 14 MPa al despegar capas y 10 MPa a cortante. A 20 g, cada pieza pesa 20 veces más.

| Caso | Pieza | Tensión | Límite | FS |
|---|---|---:|---:|---:|
| 50 N, todo en una tuerca | Tuerca de ojo M3 | 50 N | 392 N | 7,8 |
| 50 N, tirón oblicuo | Varilla M3 | 38,5 MPa | 210 MPa | 5,4 |
| 50 N, todo en una tuerca | Base, apoyo de la tuerca | 2,9 MPa | 45 MPa | 15,4 |
| 20 g de pie | Base con separador (despegue de capas) | 3,1 MPa | 14 MPa | 4,5 |
| 20 g boca abajo | Separador (despegue de capas) | 3,4 MPa | 14 MPa | **4,1** |
| 20 g boca abajo | Tapa superior y funda (despegue de capas) | 3,4 MPa | 14 MPa | **4,1** |
| 20 g boca abajo | Junta de silicona del núcleo | 0,056 MPa | 0,3 MPa | 5,4 |
| 20 g de lado | Junta de silicona del núcleo | 0,064 MPa | 0,3 MPa | 4,7 |
| 20 g de lado | Núcleo: carriles y cuna de la celda | 1,5 MPa | 14 MPa | 9,4 |
| 20 g de lado | Varillas de nailon del hilo | 3,8 MPa | 50 MPa | 13,1 |

Todas las filas están en [`solucion-resistencia.csv`](solucion-resistencia.csv) (cuentas a mano) y [`solucion-tensiones.csv`](solucion-tensiones.csv) (elementos finitos: se parte la pieza en cubitos y se calcula cuánto empuja cada uno a sus vecinos). Ese programa se ha probado con una viga de resultado conocido: falla un 3 %.

**Lo que no sabemos:**
- La silicona. No hemos encontrado cuánto se pega al PLA; **0,3 MPa es supuesto**. **Ensayo antes de volar:** con el núcleo ya pegado y seco, se cuelgan de él **3 kg** durante un minuto. Es 1,5 veces la carga a 20 g. Si se suelta, se pega con epoxi, aunque entonces ya no se desmonta.
- El cálculo no sustituye al ensayo de R7 (peso de 5,1 kg) ni a una prueba de caída.

## 7. El aire del propulsor

Para no perder empuje, el aire no debe encontrar más estrecheces que ahora. Hemos buscado el **estrechamiento mínimo**: la menor superficie que habría que tapar para cortar el paso.

| Tramo | Diseño actual | v4 | Cambio |
|---|---:|---:|---:|
| De la rejilla al interior | 974 mm² | 1.177 mm² | +21 % |
| Del interior a las seis ventanas | 380 mm² | 508 mm² | +34 % |

La primera versión de la v4 dejaba pasar **menos** aire (−27 %). La comprobación lo encontró y cambiamos la rejilla y el laberinto. Son áreas calculadas con cubitos de 1 mm: sirven para comparar, no dan el caudal. El hilo, el anillo, los 12 mm entre ellos y los 20 mm libres por encima no cambian.

## 8. Orden de montaje

Los 32 pasos están en [`solucion-montaje.csv`](solucion-montaje.csv). Resumidos por bloques:

1. **Conducto (pasos 1-5).** Base boca arriba. Entra el anillo, con W46 ya soldado: inclinado 15° y luego se tumba. Después, las varillas de nailon, el marco con el hilo ya tenso y las dos varillas de acero, desde abajo.
2. **Núcleo (6-14).** Entran por arriba el generador, con su cinta de cobre, y R30-R31. Se da la vuelta y entran R33-R35 y W44. Se sueldan U1 y el contacto negativo. Se pega el separador con silicona neutra. Se cierra la caja y se coloca el BME280.
3. **Unión (15-16).** El núcleo baja guiado por las dos varillas. **El pin de W44 entra solo en su enchufe.** Se aprietan las tuercas y los terminales de masa.
4. **Placas y tapa, en la mesa (17-24).** Se unen entre sí las dos placas **abiertas como un libro**, con las caras de soldadura a la vista y los bordes de arriba juntos. Luego se unen a la tapa superior y entra la microSD de lado.
5. **Cierre (25-32).** Las placas bajan por sus carriles. Se sueldan los últimos 14 extremos desde fuera. Baja la funda. Entran la celda, la tapita y sus dos tornillos. Se aprietan las tuercas de ojo. El tapón de armado, lo último.

**Para cambiar la batería** se quitan los dos tornillos de la tapita; el paracaídas no se toca. **Para sacar la microSD** se aflojan las dos tuercas de ojo y se sube la funda.

Cuándo se suelda cada extremo de cable está en [`solucion-soldador.csv`](solucion-soldador.csv): 33 en la mesa, 6 en la mesa con la microSD puesta, 36 con las placas abiertas, 4 antes de montar y 14 con todo montado y sin funda.

**Ojo con el largo de los cables.** Los largos de `solucion-cables.csv` son exactos. Corta 5 mm de más para las dos puntas peladas. Los 20 mm de sobra que dice la guía actual **no caben**.

## 9. Holguras: qué va justo y de qué depende

**Estas dos tablas son de la versión perforada.** Las que valen están en [solucion-pcb.md](solucion-pcb.md#lo-que-va-más-justo). S1 y S2 ya no son una duda: su plano dice 2,5 mm de ancho.

| Zona | Hueco mínimo (mm) | De qué depende |
|---|---:|---|
| Esqueleto con la funda | 0,20 | De la impresora: una pieza de Ø63,2 en un tubo de Ø63,6 |
| Componentes y tuercas con la funda | 0,31 | Alto de cada componente |
| Componentes con las varillas | 1,01 | Alto de los de la columna central |
| Componentes vecinos | 0,06 | R4 y R9, de Ø2,4 cada 2,54 mm. Se pueden tocar: van barnizadas |
| Soldaduras con la caja de alta tensión | 0,25 | **Supuesto:** soldaduras de 1,0 mm de alto |
| Placa en su carril | 0,10 | Grosor de la placa: 1,5 mm |
| Celda en su cuna | 0,30 | Celda de 18,4 mm como máximo (Samsung) |
| Generador en su hueco | 0,30 | **Supuesto:** 42 × 25 × 21 mm, del vendedor |
| R30-R31 / R33-R35 | 0,46 / 0,25 | Hojas de datos, medidas máximas |
| GPS / microSD | 0,10 / 0,10 | Medidas de tiendas / ficha de Adafruit |
| BME280 y U1 entre pestañas | 0,05 | **Supuesto** en U1 |
| Interruptores, J1 y zumbador en la tapa | 0,10 | **Supuesto:** interruptores de 4 mm de ancho |
| Varillas en sus agujeros | 0,20 | Varilla M3 normalizada |

Los huecos de 0,05 y 0,10 mm son topes que sujetan la pieza, no sitio libre. La tabla completa está en [`solucion-holguras.csv`](solucion-holguras.csv).

### Si una pieza real sale mayor, ¿qué deja de caber primero?

Hemos hecho crecer cada pieza hasta que toca. Lo peligroso es que lo que **puede crecer** sea menos que lo que **dudamos** de su medida:

| Orden | Pieza | Puede crecer (mm) | Duda (mm) | Qué hacer si no cabe |
|---:|---|---:|---:|---|
| 1 | **U1 Protección** | 0,4 | 2,0 | Separar sus pestañas: `u1W` |
| 2 | **U10 Generador** | 0,4 | 1,0 | Agrandar la caja: **obliga a recalcular todo**, porque la celda y las placas van al lado |
| 3 | BZ1 Zumbador | 0,4 | 1,0 | Agrandar su agujero: `rBz` |
| 4 | S1 y S2 | 0,4 | 1,0 | Agrandar su hueco: `swL`, `swA` |
| 5 | U9 GPS | 0,3 | 0,5 | Agrandar su marco: `gpsL`, `gpsW` |
| 6 | U8 microSD | 0,2 | 0,3 | Mover las ranuras: `zSd` |
| 7 | U7 ADS1115 | 2,25 | 3,0 | Hay anuncios con dos tamaños: comprar el de 28 × 17 mm |
| 8 | U6 BME280 | 0,4 | 0,5 | Separar sus pestañas: `bmeW` |

Todas las demás tienen más sitio que duda. La lista entera está en [`solucion-que-deja-de-caber.csv`](solucion-que-deja-de-caber.csv).

## 10. Qué hay que medir antes de imprimir

Con calibre, tres veces cada medida, y apuntando la mayor:

1. **Generador (U10):** los tres lados, y por qué cara sale cada cable. Es lo primero: si mide más de 25,4 × 21,4 × 42,6 mm hay que rehacer el núcleo.
2. **U1:** largo, ancho y grosor con sus componentes.
3. **Interruptores y zumbador:** el cuerpo entero, no solo la palanca.
4. **GPS, microSD, BME280 y ADS1115:** los tres lados y la posición de los pines.
5. **Radio Ra-02:** ya no lleva adaptador. Se mide como dice el [informe de la PCB](solucion-pcb.md#9-qué-hay-que-medir-antes-de-pedir).
6. **Cables:** grosor con funda del de alta tensión (modelo: 4,0 mm), del de 30 AWG (0,8 mm; otra marca lo vende de 1,0) y del Kynar (0,5 mm).

Y antes de la pieza buena, **imprimir tres pruebas pequeñas**: un anillo de funda con un disco dentro (¿entra con 0,2 mm?), un trozo de carril con un trozo de placa, y una pared de 3 mm maciza para medirla y cortarla. Si se ven huecos en el corte, no vale para la alta tensión.

**Cómo imprimir.** La funda, la tapa superior y el separador, boca abajo: así sus refuerzos quedan hacia arriba. La base y el núcleo, de pie; el núcleo necesita soportes en el hueco de R33-R35. Base, núcleo, separador y tapa de la caja: **macizos al 100 %**.

## 11. Masa y coste

| Masa (g) | Mínimo | Nominal | Máximo |
|---|---:|---:|---:|
| Suma de todo | 293 | **327** | **377** |

- El nominal cumple los 300-350 g. No hace falta lastre.
- **El peor caso sigue pasando: 377 g, 27 más del límite.** Supone que todas las piezas salen a la vez en su máximo. Lo razonable es sumar los márgenes como errores independientes (la raíz de la suma de sus cuadrados): da **338 g**.
- Si al pesar sobra masa: adelgazar a 1,2 mm las paredes de la caja por encima de z = 71, donde solo está la cinta a GND (unos 2 g; hay que repetir la comprobación de tensión), o usar una celda 18500 (unos 13 g).
- El desglose está en [`solucion-masa.csv`](solucion-masa.csv).

| Coste de lo que vuela | € |
|---|---:|
| Hoy | 332,48 |
| Hilo Kynar para los puentes (carrete de 30 m; se usan 2,6 m) | +30,08 |
| Tira de níquel, quitando los contactos de muelle | +1,21 |
| Elevador de 12 V, quitando el MT3608 | +6,30 |
| Tuercas de ojo | +5,55 |
| Cable de 30 AWG, seis colores | +5,45 |
| Silicona neutra | +5,39 |
| Enchufe torneado del hilo (**estimado**) | +3,00 |
| Contacto Keystone y transistores | +0,25 |
| **Total** | **389,71** |

Precios leídos el 23 de diciembre de 2026, sin envíos ni aduanas. Los que están en dólares se cuentan como en la lista actual. [PENDIENTE: tienda del enchufe torneado; buscar un carrete corto de Kynar]. Los enlaces están en [`solucion-coste.csv`](solucion-coste.csv).

**Autonomía.** La celda, la radio y el ESP32 son los mismos, así que siguen valiendo las unas 13 h estimadas en la especificación (piden 4). El elevador nuevo solo consume con el tapón puesto, igual que el anterior.

**Las dos misiones** se conservan: BME280 con sus agujeros de aire en la funda, y propulsor con la medida de corriente (anillo y W46) y de tensión (R30-R32).

## 12. ¿Y una placa a medida?

**Sí hace falta.** Este informe decía que no, y estaba equivocado: con las medidas reales de los módulos, las placas perforadas no caben.

- **Por qué la PCB sí cabe:** la radio va sin adaptador, soldada por sus bordes. Sus contactos van cada 2 mm y no coinciden con los agujeros de una placa perforada, que van cada 2,54.
- **Además,** las pistas sustituyen a los 185 puentes hechos a mano, que eran 185 ocasiones de equivocarse.
- **Para qué sirven aún las perforadas:** para probar los módulos en la mesa, fuera del CanSat.

La especificación ya lo recoge: la decisión D8 son dos PCB a medida. Comparación, precio y plazo: [solucion-pcb.md](solucion-pcb.md).

## 13. Imágenes

Son de la versión perforada. **Las placas y los módulos que se ven tienen medidas equivocadas.** Para la electrónica, mira las [imágenes de la versión con PCB](solucion-pcb.md#12-imágenes).

| Imagen | Qué enseña |
|---|---|
| [01](../imagenes-v4/01-exterior.png) | El CanSat montado |
| [02](../imagenes-v4/02-interior-transparente.png) y [03](../imagenes-v4/03-interior-alta-tension.png) | Interior transparente, por los dos lados |
| [04](../imagenes-v4/04-corte-por-el-eje.png) | Corte por el eje: caja de alta tensión y batería |
| [05](../imagenes-v4/05-corte-por-las-varillas.png) y [06](../imagenes-v4/06-varillas-y-enganche.png) | Las varillas con el enganche |
| [07](../imagenes-v4/07-placa-A-componentes.png) y [08](../imagenes-v4/08-placa-A-soldaduras.png) | Placa A por sus dos caras, con filas y columnas numeradas |
| [09](../imagenes-v4/09-placa-B-componentes.png) y [10](../imagenes-v4/10-placa-B-soldaduras.png) | Placa B por sus dos caras |
| [11](../imagenes-v4/11-despiece.png) | Despiece |
| [12](../imagenes-v4/12-propulsor.png) | Propulsor y enchufe de alta tensión |

## 14. Repetirlo

```
python mecanica/render/v4/hacer_v4.py --solo-comprobar
```

**Ahora se para al empezar**, porque `no_cabe.py` ve que las placas no caben. Las comprobaciones que valen se repiten con [`hacer_v4_pcb.py`](../v4-pcb/hacer_v4_pcb.py), que usa estos mismos programas. Sin `--solo-comprobar` hacía también las imágenes. Usa el mismo entorno de Python que `hacer.py`, con un paquete más, **`pyamg`**, para el cálculo de resistencia: se instala solo. También necesita Node.

| Programa | Qué hace |
|---|---|
| `piezas_v4.py`, `componentes_v4.py` | Las piezas impresas y las compradas, con sus medidas |
| `colocar_v4.py`, `rutas_v4.py` | Buscan sitio a cada componente y trazan puentes y cables |
| `no_cabe.py` | Demuestra que, con las medidas reales, las placas perforadas no caben |
| `comprobar_v4.py` | Choques, conexiones, curvas, alta tensión, holguras y fallos a propósito |
| `montaje_v4.py`, `aire_v4.py` | Orden de montaje, acceso del soldador y paso del aire |
| `elementos_v4.py`, `resistencia_v4.py`, `masa_v4.py` | Resistencia, masa y coste |
| `fs_v4.py` | Escribe los parámetros del `.fs`, lo ejecuta aquí y lo compara con el modelo |
| `escena_v4.py`, `render_v4.py`, `vistas_v4.py`, `rotular_v4.py` | Las imágenes |

**Sobre el archivo de Onshape.** Lo hemos ejecutado en el ordenador con una imitación de Onshape: las 8 piezas salen iguales que las del modelo, con menos de 0,2 mm³ de diferencia. La versión de las placas perforadas la hemos compilado en Onshape (24-12-2026): sin errores ni avisos, 8 piezas de un solo sólido, ningún choque y los 9 contactos previstos. La mayor diferencia de volumen es de 0,05 mm³. Solo hubo que quitar una función que no se usaba. Está en el [Feature Studio «CanSat piezas v4 (perforada)»](https://cad.onshape.com/documents/6d1e92f70ba0df8f1b39c078/w/e435904da991fb2ff7f6d9b0/e/684da21c4a01fab02cc77170). **La versión con las PCB está sin compilar todavía** ([PENDIENTE]); lo que tiene que salir está en [`onshape-v4-esperado.csv`](../../onshape-v4-esperado.csv). La tabla y los pasos para ver la anterior están en el [README de mecánica](../../README.md#propuesta-v4-con-placas-perforadas).

## 15. Qué habría que actualizar si se aprueba

Esta lista era para la versión perforada. Lo que queda por actualizar con la PCB está en [solucion-pcb.md](solucion-pcb.md#14-qué-queda-por-actualizar).

| Archivo | Qué cambia |
|---|---|
| `mecanica/cansat_piezas.fs` | Lo sustituye la v4, una vez compilada |
| `mecanica/README.md` | 8 piezas en vez de 14, volúmenes y masas, comprobaciones, «problemas a decidir» (se resuelven del 1 al 7) y parámetros por medir |
| `mecanica/resistencia.md` y `resistencia.py` | Tabla de factores de seguridad; ya no hay ojal ni guías sueltas |
| `mecanica/render/` | `README.md`, `piezas.py`, `componentes.py`, `medidas.csv`, imágenes e informes de la v3 |
| `hardware/lista-de-materiales.csv` y `.md`, `lista-de-compra.md` | U3, Q1, Q2, contactos, cables, Kynar, tuercas de ojo, silicona, enchufe, placas de 20 × 24, tornillería y total (389,71 €) |
| `hardware/tabla-de-cables.csv` | Grosor y largo de todos los cables; W02 es níquel; W44 se enchufa; nuevos W50 y W51; J1.1 y J1.2 intercambiados |
| `hardware/cableado.csv` | Todos los puentes de las placas (185) |
| `hardware/masa.csv` | Las filas de [`solucion-masa.csv`](solucion-masa.csv) |
| `hardware/medidas-componentes.csv` | U3, Q1, Q2, contactos y placas |
| `hardware/redes_previstas.json`, `cansat.kicad_sym`, `cansat_alimentacion.kicad_sch`, `cansat_mando.kicad_sch`, `cansat.pdf` | U3 sin la patilla 4, y los nombres nuevos de U3, Q1 y Q2 |
| `docs/especificacion.md` | R1, R2 (327 y 377 g), R9 (las placas van en carriles, no atornilladas), R14 (389,71 €), transistores, elevador, reparto de masa y decisiones nuevas |
| `docs/guia-de-montaje.md` | Apartados 1 y 2.3 (materiales y transistores), 2.5 (ajustar U3: desaparece), 2.6 (cable y los 20 mm de sobra), 3 (placas de 20 × 24), 4 (orden de soldadura), 5 (tabla de cables), 6 (comprobación 4), 7 (contactos y J1), 9 (cuatro varillas de nailon y enchufe del hilo), 10 (caja nueva y varillas a GND), 11 (piezas y montaje), 12 (enganche y brida), 14 (masa), 16 y apéndices A y B |
| `docs/montaje-y-pruebas.md`, `docs/tabla-de-pines.md` | U3, Q1, Q2 y masa; P2 se hace con el MT3608 en el taller |
| `docs/img/` | Placas A y B, planta, corte lateral, detalle del propulsor y cableado (salen de `tools/dibujos.py` y `tools/cableado.py`) |
| `docs/manual/` | Capítulos 1, 2, 5, 7, 13, 15 y 16, y `cuentas.py` |
| `documentos/` | `borrador-cdr.md`, `manual-completo.md`, `guia-mvp.md`, `guion-presentacion.md`, `simulacro-jurado.md`, `imprimir/` y los PDF que salen de ellos |
| `tools/` | `cableado.py`, `dibujos.py`, `esquemas.py`, `masa.py`, `lista_de_compra.py`, `imprimir_*.py` y `difusion/` (`presentacion_*.py`, `simulacro_datos.py`) |

El programa del ESP32 (`firmware`) no cambia.

## 16. Contradicciones encontradas

No las hemos resuelto. Hay que decidirlas:

1. **Separación de 14 mm.** La especificación dice que el hilo se regula de 8 a 14 mm conservando 20 mm libres por encima. Con el anillo fijo a z = 8, a 14 mm el hilo queda en z = 22 y solo hay **18 mm**. Ya pasa en el diseño actual. Si P3 pide 14 mm, hay que imprimir la base con el anillo 2 mm más abajo (`zAnillo` = 6). El largo del pin de W44 se corta después de P3. **Con la base actual, el máximo que cumple son 12 mm** ([cuenta](solucion-pcb.md#11-otras-cosas-que-hay-que-saber)).
2. **Masa máxima.** La decisión D18 habla de 348 g en el peor caso; la propia especificación da 376 g, y la v4, 377 g.
3. **R9** dice que las placas van atornilladas. En la v4 van en carriles, con topes en la tapa.
4. **Tamaño del ADS1115.** Unos vendedores dan 28 × 17 mm y otros 30 × 20 mm.

## 17. Lo que falta

- [PENDIENTE: medir las piezas del apartado 10]
- [PENDIENTE: imprimir las pruebas, después de medir]
- [PENDIENTE: ensayo de la silicona con 3 kg, tirón de 50 N, caída y alcance de la radio]
- [PENDIENTE: pesar cada pieza]
