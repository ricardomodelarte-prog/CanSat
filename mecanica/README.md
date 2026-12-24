# Piezas impresas en 3D (Onshape)

Diseño en Onshape de las piezas impresas del CanSat, hecho con una operación personalizada de FeatureScript. Corresponde a la [lista de piezas 11.1 de la guía de montaje](../docs/guia-de-montaje.md#111-lista-de-piezas-a-diseñar).

- **Documento de Onshape «cansat»**: [Feature Studio «CanSat piezas»](https://cad.onshape.com/documents/6d1e92f70ba0df8f1b39c078/w/e435904da991fb2ff7f6d9b0/e/b9499614f5441cb81a2b4a39)
- **Copia en el repositorio**: [`cansat_piezas.fs`](cansat_piezas.fs) (la misma lógica, con comentarios; la copia de Onshape lleva solo una cabecera corta)
- **Versión de FeatureScript**: 3149
- **Etiquetas sin tildes**: Onshape solo admite ASCII imprimible en las anotaciones (nombres de parámetros y de grupos). Con una tilde o una «ñ» la operación no compila («precondition analysis failed») y no aparece en las Part Studios. Los comentarios y el texto del informe sí pueden llevarlas.
- **Nombres, colores y material**: la operación pone a cada cuerpo su nombre, un color distinto por pieza (gris translúcido los «REF …») y material PLA a las piezas. Un nombre o color puesto a mano en la Part Studio tapa el de la operación.
- **Valores por defecto**: la ventana de Onshape toma el valor por defecto de cada parámetro de su intervalo `[mínimo, por defecto, máximo]` (y de `"Default"` en las casillas), no del mapa `DEFECTOS`. Los dos tienen que coincidir; si no, la operación sale con 1 mm en todo y falla. Si cambias un valor por defecto, cámbialo en los dos sitios.

## Cómo se usa

1. En el documento «cansat», crea una Part Studio nueva (por ejemplo «CanSat 3D»). No se ha creado desde aquí: las herramientas usadas no permiten crear Part Studios.
2. En la barra de operaciones, pulsa **Insertar operación personalizada** (el icono del final) y elige **«CanSat piezas» → «CanSatPiezas»**.
3. Salen 14 cuerpos con su nombre y material PLA. Todas las medidas son parámetros, en cinco grupos desplegables.
4. Para ver los componentes de referencia y comprobar interferencias, activa **«Mostrar componentes de referencia»** (grupo «Comprobacion»). Crea cuerpos «REF …» (placas, celda, generador, módulos, anillo, varillas) que **no se imprimen**. El informe con volúmenes, masas, interferencias y avisos sale en el mensaje de la operación.
5. Para imprimir, exporta cada cuerpo por separado (clic derecho en el cuerpo → Exportar).

Etiquetas de los parámetros: sin etiqueta = medida de la especificación o de la guía; **[supuesto]** = valor razonable puesto por nosotros, sin dato en los documentos; **[PENDIENTE DE MEDIR]** = medida real que falta.

Ejes: z va de la cara inferior del cuerpo (z = 0) hacia arriba. Placa A en y = +15 mm, placa B en y = −15 mm, celda 18650 en x = +14,3 mm, caja de alta tensión en x = −12,5 mm.

## Pieza de prueba de holguras (imprimir antes que el cuerpo)

[Feature Studio «CanSat prueba de holguras»](https://cad.onshape.com/documents/6d1e92f70ba0df8f1b39c078/w/e435904da991fb2ff7f6d9b0/e/44339a4fae874308ba6143cb), operación **«CanSatPrueba»**. Copia: [`cansat_prueba.fs`](cansat_prueba.fs). Se inserta igual que la otra, en una Part Studio nueva. Son **8,03 cm³ y 9,95 g** (PLA macizo) y ocupan unos 134 × 66 mm. Tiempo de impresión: alrededor de 1 hora (**estimación**, sin laminar).

Prueba cuatro holguras: **0,1 / 0,2 / 0,3 / 0,4 mm**, marcadas con **1, 2, 3 o 4** muescas, ranuras o puntos.

| Pieza | Qué se hace | El diseño usa |
|---|---|---|
| 1. Anillo del cuerpo (Ø66, pared de 1,2 mm, 10 mm de alto) | Medir la pared con el calibre y pasar un M3 por los 4 agujeros: Ø3,1 / 3,2 / 3,3 / 3,4 | Ø3,2 (2 marcas) |
| 2. Tapón escalonado de la tapa | Meterlo en el anillo por el lado de 4 ranuras. Vale el último escalón que entra con la mano, sin forzar | 0,2 mm (2 marcas) |
| 3. Ranuras de la placa (1,8 / 2,0 / 2,2 / 2,4 mm) | Meter la placa perforada; debe entrar y no bailar | 0,2 mm (2 marcas) |
| 4. Alojamientos de la celda (Ø18,2 / 18,4 / 18,6 / 18,8) | Meter la celda **con su funda, sin cables y sin forzar** | 0,3 mm (3 marcas) |

La holgura es **por lado**, igual que en «CanSatPiezas»; en los agujeros M3 se suma al diámetro. Imprimidla tal como sale, sin soportes y con el mismo perfil que usaréis en el CanSat. Meted el tapón por la cara de **arriba** del anillo (la de las muescas): la de abajo puede salir más estrecha por la primera capa. Con el resultado, cambiad en «CanSatPiezas» «Holgura de ajuste deslizante», «Holgura de alojamientos de piezas» y «Diametro de los agujeros M3».

## Piezas, volumen y masa

Masa **calculada** con PLA macizo a 1,24 g/cm³ (la misma densidad que `tools/masa.py`). La masa real depende del relleno que pongáis al imprimir.

| Pieza | Volumen (cm³) | Masa (g) |
|---|---:|---:|
| Cuerpo (Ø66 × 113 mm, con 3 × 3 agujeros M3, ventanas USB, J1 y microSD, agujeros de aire del BME280 y 6 salidas) | 26,46 | 32,81 |
| Tapa superior (S1, S2, 3 LED, antena, cuerda, enganche, zumbador, tope de la celda) | 7,89 | 9,78 |
| Tapa inferior con rejilla (50 % de abertura) | 6,11 | 7,58 |
| Placa separadora con ranuras de placas | 10,44 | 12,94 |
| Laberinto de salidas | 4,35 | 5,39 |
| Soporte del hilo (hexágono de lado 21 mm, varillas M3 de nailon) | 2,47 | 3,07 |
| Soporte del anillo (Ø45, tubo de 4 mm) | 0,94 | 1,16 |
| Alojamiento de la celda 18650 | 1,56 | 1,94 |
| Caja de alta tensión (paredes de 3 mm macizas) | 16,54 | 20,51 |
| Tapa de la caja de alta tensión | 3,42 | 4,24 |
| Soporte del GPS | 1,18 | 1,46 |
| Soporte de la microSD | 0,96 | 1,19 |
| Soporte del BME280 (con entrada de aire) | 0,49 | 0,61 |
| Soporte de la placa de protección U1 | 0,60 | 0,75 |
| **Total** | **83,41** | **103,43** |

**Comparación con los ~90 g de estructura de `hardware/masa.csv`:** salen unos **13 g más** (+15 %), con PLA macizo. Por grupos de `masa.csv`: cuerpo 32,8 g (34 en el CSV); tapas + separador + laberinto 35,7 g (25); soportes interiores 10,2 g (14); caja del generador con su tapa 24,8 g (16, rango 12-19). Las diferencias grandes son dos: la placa separadora (12,9 g con 3 mm y guías de placa, frente a los 2,4 mm de `masa.py`) y la caja de alta tensión (paredes de 3 mm macizas y holgura de 0,3 mm). Imprimiendo con relleno bajo en las piezas gruesas baja, pero la caja de alta tensión debe quedar maciza. Con la masa nominal actual de `tools/masa.py` (311,8 g) y estos +13 g, el CanSat saldría en unos 325 g (cálculo aproximado). Hay que actualizar `masa.csv` con el valor definitivo cuando se impriman las piezas y se pesen.

## Comprobaciones hechas (calculadas en Onshape con los valores por defecto)

- **Diámetro máximo:** semiancho máximo 33,0 mm en x e y, es decir Ø66 mm. No pasa de 66 mm.
- **Altura:** cuerpo + tapas = 113 mm (límite 115 mm). El **ojal del enganche** (supuesto, 10 mm) llega a z = 123 mm; la guía lo trata como enganche exterior (R1 permite hasta 45 mm por encima) y **no cuenta para los 115 mm**; si se prefiere que cuente, bajad `Enganche (ojal): altura` a 2 mm.
- **Interferencias entre las 14 piezas impresas:** ninguna.
- **Interferencias con los componentes de referencia** (placas, celda, generador, GPS, microSD, BME280, U1, zumbador, anillo, varillas): ninguna, salvo la de abajo.

## Problemas que ha encontrado el diseño (a decidir)

1. **Las placas de 57 mm no caben, a ninguna distancia.** Tienen que caber entre la pared del cuerpo y la caja de alta tensión, y no hay sitio para las dos cosas:
   - A ±15 mm (valor actual), la cuerda interior a la altura de la cara exterior de la placa mide 55,2 mm: la placa choca con el cuerpo, unos 0,9 mm por lado (20 contactos).
   - A ±13,3 mm libra el cuerpo (sin holgura), pero su cara interior queda en y = 12,5 mm y la caja de alta tensión llega a y = 13,8 mm: choca 1,3 mm con la caja y con su tapa. Comprobado en Onshape (24 contactos). **Acercar las placas no es una solución.**
   - Para librar la caja hacen falta al menos ±14,6 mm; para librar el cuerpo con 57 mm, como mucho ±13,3 mm.

   Está **sin decidir**; hasta entonces todo sigue a ±15 mm y con 57 mm. Dos combinaciones probadas en Onshape con 0 interferencias: placas de 55 mm de ancho a ±14,7 mm (márgenes de 0,1 y unos 0,3 mm, muy justos), o placas de 57 mm a ±13,3 mm con las paredes de la caja de 1,6 mm en vez de 3 mm (menos aislamiento de alta tensión, y márgenes casi nulos). Antes de decidir hay que medir el generador y las placas reales.
2. **Poco margen vertical:** hay 68 mm entre el separador y la tapa superior para una placa de 67 mm (1 mm de margen), y solo **1,5 mm** entre la celda 18650 y la tapa superior para los contactos (la guía contaba ~5,6 mm).
3. **Grosor del separador:** el esquema dice 3 mm y `masa.py` 2,4 mm. Se ha usado 3 mm (parámetro).
4. **Interior muy lleno:** el zumbador cuelga de la tapa superior detrás de la placa A, y los soportes del BME280 y de U1 van apilados en el hueco de la derecha. Hay que comprobarlo con las placas reales.
5. **Resistencia del enganche (R7, 50 N) y a 20 g (R9):** calculada en [`resistencia.md`](resistencia.md). A 50 N lo más débil es la tapa superior, que se dobla junto al ojal (factor de seguridad 1,5). A 20 g de lado, las guías de las placas y el alojamiento de la celda no bastan solos. No sustituye a los ensayos.
6. **El separador no se puede atornillar:** mide 3 mm de grueso y los agujeros del cuerpo son de 3,2 mm.
7. **Faltan los agujeros de los M3 en las pestañas y en el aro de las tapas**, y las dos varillas M3 de acero del manual no están en el diseño.

## Parámetros pendientes de medir

Todos llevan la etiqueta **[PENDIENTE DE MEDIR]** en Onshape. Los valores por defecto son suposiciones razonables.

| Parámetro | Valor supuesto | Qué hay que medir |
|---|---|---|
| Diámetro de la celda 18650 | 18 mm | Celda real sin protección |
| Generador: largo, ancho, fondo | 42 × 25 × 21 mm | La ficha del generador no se ha abierto; es la medida de la lista de materiales |
| Paso del cable de alta tensión | 6 mm | Diámetro del cable (suelo de la caja y separador) |
| Paso del cable del anillo | 5 mm | Diámetro del cable |
| BME280: largo, ancho, grosor | 15 × 11 × 3 mm | Módulo real |
| Placa U1: largo, ancho, grosor con componentes | 22 × 8 × 3 mm | Placa real |
| Lector microSD: largo, ancho, alto con tarjeta | 25 × 18 × 4 mm | Módulo real |
| Ventana USB del ESP32: ancho, alto | 12 × 7 mm | Conector real (tipo y posición) |
| Ventana del tapón J1: ancho, alto | 12 × 8 mm | Puente y cabecera de 2 pines |
| Zumbador: alto | 9,5 mm | Zumbador real |
| Interruptores S1/S2: ancho, alto del cuerpo | 9 × 4 mm | Interruptores reales |
| Paso de la antena: diámetro | 3 mm | Cable de la antena |

Los parámetros **[supuesto]** (posiciones de módulos, ventanas, rejilla, laberinto, enganche, pestañas, etc.) son decisiones de diseño sin dato en los documentos; hay que revisarlos al imprimir una pieza de prueba. Las holguras (0,2 mm deslizante, 0,3 mm en alojamientos) también son estimadas, como dice la guía.

## Qué no se ha hecho

- **No hay Part Studio creada.** Las herramientas disponibles solo crean y editan Feature Studios. La geometría se ha comprobado en un documento temporal. Hay que insertar la operación a mano (pasos de arriba).
- **No hay sujeción de lastre** (no hace falta con la masa nominal).
- Las piezas no se han impreso: todo es diseño y cálculo. Los ajustes reales (holguras, encaje de las tapas, rosca de los tornillos) hay que probarlos con una pieza corta.

<a id="propuesta-v4-con-placas-perforadas"></a>

## Mecánica v4

> **La versión buena es «CanSat piezas v4 (PCB 1,0 mm)»**, con las dos PCB a medida v1.2 ([D8](../docs/especificacion.md#decisions-log)). La «(perforada)» **ya no vale**: con las medidas reales, las placas perforadas no caben ([cuentas](render/informe/solucion-pcb.md#8-y-las-placas-perforadas)). Sigue en Onshape solo como historia.

**No se imprime nada hasta medir las piezas reales** ([lista de medidas](render/informe/solucion.md#10-qué-hay-que-medir-antes-de-imprimir)). Lo primero que se imprime es la [prueba de carril](render/informe/solucion-pcb.md#la-prueba-de-carril-antes-de-imprimir-el-núcleo), no el núcleo.

- **Explicación completa:** [`solucion-pcb.md`](render/informe/solucion-pcb.md) (placas y ranura) y [`solucion.md`](render/informe/solucion.md) (piezas, varillas y montaje)
- **Operación:** [`cansat_piezas_v4.fs`](cansat_piezas_v4.fs), llamada «CanSatPiezasV4»
- **En Onshape:** [Feature Studio «CanSat piezas v4 (PCB 1,0 mm)»](https://cad.onshape.com/documents/6d1e92f70ba0df8f1b39c078/w/e435904da991fb2ff7f6d9b0/e/f05ecd68f04b21cedfcc986d), en el documento «cansat». Es el mismo código, sin los comentarios
- **Para verla ya montada:** [Part Studio temporal con las 8 piezas y las 112 REF](https://cad.onshape.com/documents/7533e7ed91ecb02439078e6d/w/a71560acf1264085e717da27/e/ad67b21d9bd4b0452356d7f3). Es solo para mirar: ahí no se cambian los parámetros. Está en el documento de pruebas de la herramienta, no en «cansat», y hay que iniciar sesión. Puede desaparecer: la copia buena es el Feature Studio
- **Compilación:** sin errores ni avisos (24-12-2026). [Resultados](#qué-se-ha-comprobado-en-onshape)

### Cómo verla

1. En el documento «cansat», crea una Part Studio nueva.
2. Pulsa **Insertar operación personalizada** y elige «CanSat piezas v4 (PCB 1,0 mm)» → «CanSatPiezasV4». **No elijas la «(perforada)».** Son los nombres que tienen el Feature Studio y la operación; [PENDIENTE: ver en pantalla cómo los muestra el menú].
3. Acepta con los valores que trae. Salen las 8 piezas impresas, cada una con su nombre y su color.
4. Marca **«Mostrar componentes de referencia y comprobar interferencias»** para ver lo demás. Aparecen dos casillas más:
   - **«Con los componentes de las placas»**, encendida: los componentes, con formas sencillas.
   - **«Con los agujeros de las PCB (mas lento)»**, apagada: los agujeros de cada placa, en su sitio.

Los cuerpos «REF …» **no se imprimen**. No están las patillas, las soldaduras, las vías, los cables (salvo el de alta tensión W44), los contactos de la celda ni el hilo caliente. Por eso los componentes parecen flotar un poco sobre la placa.

### Qué se ha comprobado en el ordenador (calculado)

- Con una imitación de Onshape, las 8 piezas salen iguales que las del modelo: menos de 0,2 mm³ de diferencia.
- No hay **ningún choque** entre los 120 cuerpos (8 piezas y 112 REF), y los contactos son los 9 previstos.

### Qué se ha comprobado en Onshape

Son medidas del modelo dentro de Onshape, no de piezas reales.

| Pieza | Volumen esperado (mm³) | Volumen en Onshape (mm³) |
|---|---|---|
| Cuerpo (funda) | 27264,33 | 27264,28 |
| Tapa superior | 6438,03 | 6438,03 |
| Tapita de la celda | 1251,82 | 1251,82 |
| Base del conducto | 17442,03 | 17442,03 |
| Soporte del hilo | 2775,45 | 2775,45 |
| Separador | 9796,24 | 9796,24 |
| Núcleo | 31299,44 | 31299,44 |
| Tapa de la caja de alta tensión | 1752,42 | 1752,42 |
| **Total** | **98019,76** | **98019,72** |

- **Piezas:** salen 8 y cada una es un solo sólido. En total, 98,02 cm³ y 121,54 g de PLA macizo.
- **Referencias:** salen las 112. Los 120 cuerpos coinciden con lo esperado, con menos de 0,05 mm³ de diferencia en volumen y unos 0,005 mm en tamaño.
- **Tamaño:** las piezas impresas caben en Ø66 × 115 mm. Por arriba solo sobresalen las varillas de acero (119 mm) y las tuercas de ojo (130,7 mm). La antena también saldrá, pero no está dibujada.
- **Choques:** ninguno, ni con las REF ni entre ellas. Los contactos son los 9 previstos.
- **Con los agujeros de las PCB:** ningún choque. La placa A mide 3036,59 mm³ y la B 3005,95, lo esperado.
- **Al cambiar parámetros** (U1 de 9 mm, placas de 0,9 o 1,1 mm, o generador de 41 × 24 × 20 mm): ningún choque y los volúmenes esperados. Con las placas de 0,9 y 1,1 mm salen 11 contactos en vez de 9, porque se han puesto apoyadas en el núcleo.
- **Choques a propósito:** Onshape los encuentra. Con un generador de 22 mm de fondo sale 1, en el núcleo y con 420 mm³. Con placas de 1,6 mm en la ranura de 1,4 salen 2, uno por placa.
- **Correcciones:** ninguna. El código ha compilado tal como estaba.
- **Sin comprobar:** los parámetros se han cambiado desde el código, no desde la ventana de Onshape. Tampoco se ha insertado aún la operación en «cansat».

**Esto no demuestra que las piezas encajen de verdad:** faltan las medidas reales y una pieza de prueba. Los valores esperados los escribe `python mecanica/render/v4/fs_v4.py esperado`:

| Archivo | Qué contiene |
|---|---|
| [`onshape-v4-esperado.csv`](onshape-v4-esperado.csv) | Volumen y caja envolvente de cada pieza y de cada REF |
| [`onshape-v4-contactos.csv`](onshape-v4-contactos.csv) | Las 9 parejas que se tocan sin chocar |
| [`onshape-v4-variantes.csv`](onshape-v4-variantes.csv) | Volúmenes y choques al cambiar parámetros |
