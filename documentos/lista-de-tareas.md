# **CanSat 2026-2027: lista de tareas**

Actualizada el 24 de diciembre de 2026\. El PDR ya está entregado. El diseño está aprobado. Ricardo ha decidido que el CanSat lleve **dos placas a medida (PCB)**. Lo siguiente es comprar y medir las piezas que hacen falta para encargarlas, resolver las dudas que podrían cambiar el diseño y probar el generador de alta tensión.

**Esta copia del repositorio va por delante** del documento de Drive, que es del 18 de diciembre y no tiene las tareas de las placas.

Los responsables salen del reparto del PDR. Las fechas son una propuesta, salvo las que se indican como oficiales. Cuando terminéis una tarea, cambiad ☐ por ☑.

## **Lo urgente: las dos placas a medida**

Una placa a medida es barata, pero si un agujero está mal hay que encargarla otra vez: unos 38 € y una semana. Por eso **primero se miden las piezas y después se pide**. **No se piden ni la versión 1.0 ni la 1.1**: Ricardo ha elegido placas más finas, que pesan menos. **La buena es la 1.2** ([decisión D8](../docs/especificacion.md#decisions-log)). Los modelos, precios y pasos están en la [primera compra](../docs/primera-compra.md).

|  | Tarea | Quién | Fecha buena | Como muy tarde | Está terminada cuando |
| :---- | :---- | :---- | :---- | :---- | :---- |
| ☐ | Hacer la primera compra, con todo lo de DigiKey en un solo pedido | Pablo la prepara, Ricardo la revisa y paga un adulto | 24 dic | **27 dic** | Los cuatro pedidos están hechos y la fecha de llegada, apuntada |
| ☐ | Mirar qué placa ESP32 hay en casa: marca, modelo y conector USB | Ricardo | 27 dic | 8 ene | Sabemos si es la Joy-it de 30 pines |
| ☐ | Recibir las piezas: comprobar el modelo, marcar U2 y U3 y pesar cada una | Pablo | 8 ene | 11 ene | Están todas y su masa está apuntada |
| ☐ | Medir las piezas con la [hoja de medidas](imprimir/hoja-de-medidas-pcb.pdf), tres veces cada una | Ricardo y Mikel | 8 ene | **12 ene** | La hoja está rellena y firmada por los dos |
| ☐ | Corregir la versión 1.2 si algo no cuadra y repetir las comprobaciones | Ricardo | 9 ene | 13 ene | El programa acaba en «BIEN» |
| ☐ | Hacer la prueba de papel a escala 1:1: pinchar las piezas en las placas impresas | Ricardo y Jorge | 10 ene | **13 ene** | Todas las piezas entran sin forzar y coinciden los nombres de los pines. Hay fotos |
| ☐ | Imprimir la [prueba de carril](../mecanica/render/v4-pcb/prueba-de-carril.stl) (media hora) y probarla con el mango de dos brocas. Se hace antes de imprimir el núcleo | Ricardo y Jorge | 13 ene | 22 ene | Entra el mango de 1,2 mm y no entra el de 1,6 |
| ☐ | Decidir si se piden las placas | Ricardo y mentor | 11 ene | **14 ene** | La decisión está escrita. Si falta una medida, no se pide |
| ☐ | Pedir las placas con envío rápido (unos 38 €) | Ricardo prepara el pedido y Pablo lo apunta en el presupuesto; paga un adulto, con permiso del mentor | 11 ene | **14 ene** | Hay número de pedido y fecha de entrega |
| ☐ | Revisar las placas al llegar, **antes de soldar**: grosor, masa, que entren en el carril y que no haya cortos | Ricardo y Mikel | 20 ene | 22 ene | El polímetro no pita entre GND y la batería, 5 V, 3,3 V y 12 V. El grosor es el de la especificación, con un 10 % de margen |
| ☐ | Soldar una placa de prueba y encender los módulos **sin el generador de alta tensión** | Ricardo y Mikel | 25 ene | 27 ene | Salen 5 V, 3,3 V y 12 V, y cada módulo responde |
| ☐ | **Plan B.** Si solo falla una pista, cortarla y puentearla con un cable. Si falla más, pedir la segunda tanda | Ricardo y mentor | 27 ene | **28 ene** | Está decidido y, si hace falta, pedido. Después, en China es fiesta por el Año Nuevo |

**Si una fecha límite no se cumple,** no se piden las placas a ciegas: es mejor soldar más tarde. Las placas perforadas no son un plan B: con las medidas reales no caben. Solo sirven para probar en la mesa.

## **También pendiente: las cinco tareas de antes de Navidad**

No nos consta si están hechas. Si alguna lo está, marcadla.

|  | Tarea | Quién | Fecha | Está terminada cuando |
| :---- | :---- | :---- | :---- | :---- |
| ☐ | Enseñar la especificación aprobada a todo el equipo y al mentor | Ricardo, con todo el equipo | 18 dic | Todos la han leído y han dicho si ven algún problema |
| ☐ | Preguntar por escrito a la organización si se puede volar con un generador de 6-8 kV de muy baja corriente | Mentor, con Agustín | 21 dic | La consulta está enviada y guardada. La respuesta decide si el propulsor se enciende en vuelo |
| ☐ | Preguntar cómo será el lanzamiento de Madrid: dron, cohete o globo, altura de suelta, velocidad de bajada si es un dron, fecha y plazo del CDR | Mentor, con Pablo | 21 dic | Tenemos la altura y las dos fechas, o sabemos cuándo las dirán |
| ☐ | Comprobar si el instituto tiene campana de vacío y medir su interior | Agustín | 22 dic | Sabemos si funciona, sus medidas y si caben la balanza y el propulsor |
| ☐ | Hacer inventario de lo que ya hay: placas, sensores, herramientas, cables y filamento | Pablo | 22 dic | La lista está escrita y sabemos qué no hay que comprar |

**Por qué importa la altura.** La organización decide el medio en las fases autonómicas. Con una suelta a 1.000 m, la densidad del aire cambia alrededor de un 9 %. Con una suelta a 120 m cambia alrededor de un 1 % y la caída dura unos 13 segundos. En ese caso, la hipótesis habría que comprobarla sobre todo en la campana de vacío.

## **Fechas del proyecto**

| Fecha | Qué ocurre | Tipo |
| :---- | :---- | :---- |
| 18 de diciembre de 2026 | Límite del PDR (ya entregado) | Oficial |
| 14 de enero de 2027 | Último día para pedir las placas a medida | Propuesta |
| 20 de enero de 2027 | Sabemos si el ionizador sirve | Propuesta |
| 22 de enero de 2027 | Llegan las placas (con envío rápido) | Propuesta |
| 28 de enero de 2027 | Último día para pedir una segunda tanda | Propuesta |
| 31 de enero de 2027 | Todos los módulos funcionan por separado | Propuesta |
| 28 de febrero de 2027 | CanSat completo montado y empuje medido en tierra | Propuesta |
| Marzo-abril de 2027 | CDR y lanzamiento autonómico; falta la fecha exacta de Madrid | Oficial |
| 30 de abril de 2027, 23:59 | Informe previo al lanzamiento (PLR), solo si pasamos a la fase nacional | Oficial |

## **Compras y preparación: hasta el 8 de enero**

|  | Tarea | Quién | Fecha | Está terminada cuando |
| :---- | :---- | :---- | :---- | :---- |
| ☐ | Revisar la [lista de materiales](../hardware/lista-de-materiales.md) nueva, la de las placas a medida | Pablo y Ricardo | 5 ene | Cada pieza tiene modelo, precio y enlace. Está decidido qué se hace con las que no tienen tienda |
| ☐ | Pedir los 2 ionizadores de 12 V y el elevador ajustable MT3608, que solo se usa en el taller | Pablo | 4 ene (era el 21 dic) | Están pedidos. El ionizador puede obligar a cambiar el diseño. El ADS1115 y las resistencias de alta tensión van en la primera compra |
| ☐ | Pedir el resto con la [lista de la compra](../hardware/lista-de-compra.md): BME280, radios con adaptador para tierra, GPS BN-220, tarjeta microSD, batería, protección, contactos, cable de 30 AWG, tuercas de ojo y silicona neutra | Pablo | 8 ene | Están en el presupuesto y, al llegar, se ha pesado cada pieza |
| ☐ | Conseguir una balanza de 0,001 g, comprada o prestada | Agustín | 8 ene | Está disponible. El empuje previsto es de solo 0,1-0,2 g |
| ☐ | Comprar la tela ripstop, el cordino y el mosquetón giratorio | Jorge | 8 ene | El material está en el taller |
| ☐ | Repasar el modelo de Onshape con las medidas reales de las piezas. El primero, el generador: si es mayor de lo previsto, hay que rehacer el núcleo | Ricardo y Jorge | Según lleguen; todas, el 31 ene (era el 15) | Todo cabe en 115 × 66 mm dentro del montaje virtual |
| ☐ | Estudiar la guía de componentes y contestar a sus preguntas | Todos | 8 ene | Cada uno sabe explicar su parte y la de otro compañero |

## **Enero: cada módulo por separado**

|  | Tarea | Quién | Fecha | Está terminada cuando |
| :---- | :---- | :---- | :---- | :---- |
| ☐ | Probar el BME280 y comparar con un termómetro y con la presión de una estación meteorológica | Pablo y Mikel | 15 ene | Da datos estables y la diferencia está anotada |
| ☐ | Probar la microSD escribiendo 50 medidas por segundo | Mikel | 18 ene | Graba 10 minutos sin perder líneas |
| ☐ | Probar el GPS al aire libre | Mikel | 18 ene | Da la posición y se ha medido cuánto tarda en encontrarla |
| ☐ | Enviar datos por radio de un ESP32 a otro | Mikel y Pablo | 22 ene | Llega una trama por segundo con el identificador del equipo |
| ☐ | Construir la antena Yagi de tierra | Jaime y Jorge | 31 ene | Recibe mejor que la antena corta en la misma prueba |
| ☐ | Acordar con el mentor el protocolo de alta tensión | Agustín y mentor | Antes de la primera prueba | Está escrito, firmado y colgado en el taller |
| ☐ | Medir el ionizador a 9, 10, 11 y 12 V durante 5 minutos, siempre con el mentor | Agustín, Ricardo y mentor | 20 ene | Llega a 6 kV con carga y varía menos del 2 %. Si no, se cambia de módulo |
| ☐ | Comprobar la polaridad y por dónde vuelve la corriente de alta tensión | Agustín y mentor | 20 ene | Se ha confirmado que los dos transistores cortan siempre el generador |
| ☐ | Montar el propulsor en el soporte de pruebas y fijar la separación entre hilo y anillo, siempre con el mentor | Ricardo, Agustín y mentor | 31 ene | Funciona sin chispas y con un 25 % de margen |
| ☐ | Calcular, cortar y coser el primer paracaídas | Jorge | 31 ene | Está terminado y listo para la prueba de caída |

## **Febrero: montaje completo y ensayos**

|  | Tarea | Quién | Fecha | Está terminada cuando |
| :---- | :---- | :---- | :---- | :---- |
| ☐ | Soldar la electrónica en las dos placas a medida, siguiendo la [guía de montaje](../docs/guia-de-montaje.md) | Ricardo y Mikel | 10 feb | Se han revisado las conexiones y los cortos con el polímetro antes de poner la batería |
| ☐ | Cargar el programa de vuelo y ensayar cada estado | Mikel | 14 feb | Espera, ascenso, descenso y aterrizaje cambian cuando deben |
| ☐ | Comprobar los seguros del propulsor sin conectar el generador, con una bombilla o un LED en su lugar | Agustín y Mikel | 14 feb | Cada seguro, por separado, impide el encendido |
| ☐ | Imprimir la estructura y montar todo | Ricardo y Jorge | 17 feb | Cabe y pesa entre 300 y 350 g con paracaídas |
| ☐ | Probar la caída desde un lugar alto y seguro, con un peso igual al CanSat | Jorge y mentor | 20 feb | La velocidad medida está entre 8 y 12 m/s |
| ☐ | Colgar 5,1 kg de la unión del paracaídas | Jorge | 20 feb | Aguanta los 50 N que piden las bases y hay foto o vídeo |
| ☐ | Medir empuje, corriente y tensión a presión normal, siempre con el mentor | Agustín y mentor | 20 feb | Hay al menos 10 repeticiones y una gráfica con su error |
| ☐ | Repetir la medida en la campana de vacío, desde la presión del día (930-950 hPa en Madrid) hasta unos 800 hPa, siempre con el mentor | Agustín y mentor | 28 feb | Tenemos empuje frente a densidad para comparar con la teoría |
| ☐ | Medir el efecto del viento con un ventilador a 9 m/s, con y sin conducto | Agustín y Ricardo | 28 feb | Sabemos cuánto cambia la corriente por el viento |
| ☐ | Comparar la radio y los sensores con el propulsor encendido y apagado | Mikel | 28 feb | No hay reinicios y las tramas perdidas están contadas |

## **Marzo: CDR y ensayo general**

|  | Tarea | Quién | Fecha | Está terminada cuando |
| :---- | :---- | :---- | :---- | :---- |
| ☐ | Tener el CanSat encendido 4 horas seguidas | Mikel y Pablo | 5 mar | Sigue enviando datos y está anotado el voltaje final |
| ☐ | Probar el alcance de la radio en campo abierto | Mikel y Jaime | 7 mar | Recibe a la distancia prevista y se han contado las tramas perdidas |
| ☐ | Comprobar que la estructura aguanta 20 g con un método acordado con el mentor | Ricardo y mentor | 10 mar | Nada se suelta, sigue funcionando y la prueba está documentada |
| ☐ | Reunir las recomendaciones que nos hagan sobre el PDR y responder a cada una | Pablo | Al recibirlas | El CDR explica qué se ha cambiado |
| ☐ | Escribir el CDR: diseño, pruebas, resultados, presupuesto y reparto del trabajo | Pablo coordina; escriben todos | Una semana antes del plazo oficial | Tiene 20 páginas como máximo e incluye todo lo que piden las bases |
| ☐ | Hacer un ensayo general: encender, armar, soltar, recibir, recuperar y analizar | Todos | Una semana antes del vuelo | Sale bien dos veces seguidas con la lista de comprobación |
| ☐ | Preparar la presentación y las preguntas del jurado | Jaime coordina; todos | Una semana antes del vuelo | Todos contestan sin ayuda a las preguntas de la guía de componentes |

## **Lanzamiento y resultados**

|  | Tarea | Quién | Cuándo |
| :---- | :---- | :---- | :---- |
| ☐ | Preparar la caja del día: 2 baterías cargadas, microSD de repuesto, cables, herramientas, portátil, antena y báscula | Jorge y Jaime | La víspera |
| ☐ | Poner la frecuencia que asigne la organización y comprobar la recepción | Mikel | Antes de la inspección |
| ☐ | Pasar la inspección: medidas, masa, interruptores, paracaídas y radio | Ricardo y Pablo | Día del lanzamiento |
| ☐ | Poner el tapón de armado solo si la organización ha autorizado la alta tensión | Agustín y mentor | Justo antes de entregarlo |
| ☐ | Guardar una copia de la microSD y de los datos recibidos por radio antes de tocar nada | Mikel | Al recuperar el CanSat |
| ☐ | Calcular altitud, velocidad, densidad, corriente y empuje estimado, con sus errores | Agustín, Mikel y Pablo | Después del vuelo |
| ☐ | Comparar los datos con la hipótesis y explicar también lo que no haya salido | Agustín | Antes de la defensa |

## **Todo el curso: difusión, dinero y documentación**

|  | Tarea | Quién | Cuándo |
| :---- | :---- | :---- | :---- |
| ☐ | Publicar en Instagram el avance de la semana | Jaime | Cada semana |
| ☐ | Pedir patrocinio a la AMPA y a las empresas previstas | Jaime | Antes del 15 de enero |
| ☐ | Dar la charla a 1.º y 2.º de ESO y publicar la noticia en la web del instituto | Jaime y todos | Febrero |
| ☐ | Anotar cada gasto y el valor de lo prestado o donado que vuele en el CanSat | Pablo | Con cada compra |
| ☐ | Escribir el diario de pruebas: fecha, qué se probó, resultado, foto y qué cambiamos | Quien haga la prueba | El mismo día |
| ☐ | Hacer una reunión corta para revisar esta lista | Todos | Cada semana |

## **Pruebas que hay que guardar para la inspección**

La organización puede pedir evidencias de los requisitos. Guardad la foto, el vídeo o la tabla de datos de cada uno.

|  | Requisito de las bases | Evidencia |
| :---- | :---- | :---- |
| ☐ | Como máximo 115 mm de alto y 66 mm de diámetro; lo que sobresalga, hasta 45 mm en altura | Foto con calibre o plantilla |
| ☐ | Entre 300 y 350 g con paracaídas | Foto en la báscula |
| ☐ | Sin baterías LiPo ni materiales peligrosos | Ficha de la batería y respuesta sobre la alta tensión |
| ☐ | 4 horas encendido y batería fácil de cambiar | Registro de la prueba y vídeo del cambio |
| ☐ | Interruptor general y control de la radio accesibles | Foto y vídeo de los dos interruptores |
| ☐ | La unión del paracaídas aguanta 50 N | Vídeo con los 5,1 kg colgados |
| ☐ | Descenso recomendado entre 8 y 12 m/s | Vídeo y cálculo de la prueba de caída |
| ☐ | La estructura aguanta 20 g | Informe del ensayo |
| ☐ | Frecuencia modificable y tramas identificadas | Captura con dos frecuencias y el identificador del equipo |
| ☐ | Coste de lo que vuela inferior a 500 € | Hoja de gastos con enlaces o facturas |

## **Qué puede cambiar el plan**

| Si ocurre esto | Hacemos esto |
| :---- | :---- |
| La organización no autoriza la alta tensión en vuelo | Volamos sin el tapón de armado y medimos el propulsor solo en tierra |
| El ionizador no llega a 6 kV o su tensión varía demasiado | Probamos otro módulo comercial de tensión continua antes de seguir con la estructura |
| La suelta es a unos 100 m | Usamos ciclos de 1 segundo. El vuelo demuestra que el propulsor funciona y la campana de vacío comprueba la hipótesis |
| No hay campana de vacío | Preguntamos a una universidad o a otro instituto |
| El CanSat pesa más de 350 g (calculamos 322 g, y 369 si todo sale en su máximo) | Batería 18500, que quita unos 13 g. No basta para el peor caso: por eso se pesa cada pieza al llegar |
| Las piezas no están medidas el 12 de enero | No pedimos a ciegas: esperamos y soldamos más tarde |
| Las placas llegan mal | Una pista se puentea con un cable. Si hay más fallos, segunda tanda, como muy tarde el 28 de enero: unos 38 € y una semana |

Fuentes: [bases oficiales de CanSat Spain 2026-2027](https://esero.es/wp-content/uploads/2026/09/bases-del-desafio-cansat-2026-2027.pdf), el PDR del equipo y la especificación del diseño (versión 4, del 24 de diciembre: aprobada el 17 y cambiada para llevar placas a medida).