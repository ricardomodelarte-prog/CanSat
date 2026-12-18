# **CanSat 2026-2027: lista de tareas**

Actualizada el 17 de diciembre de 2026\. El PDR ya está entregado. El diseño está aprobado. Lo siguiente es resolver las dudas que podrían cambiarlo y probar el generador de alta tensión antes de construir nada más.

Los responsables salen del reparto del PDR. Las fechas son una propuesta, salvo las que se indican como oficiales. Cuando terminéis una tarea, cambiad ☐ por ☑.

## **Lo primero: cinco tareas antes de Navidad**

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
| 20 de enero de 2027 | Sabemos si el ionizador sirve | Propuesta |
| 31 de enero de 2027 | Todos los módulos funcionan por separado | Propuesta |
| 28 de febrero de 2027 | CanSat completo montado y empuje medido en tierra | Propuesta |
| Marzo-abril de 2027 | CDR y lanzamiento autonómico; falta la fecha exacta de Madrid | Oficial |
| 30 de abril de 2027, 23:59 | Informe previo al lanzamiento (PLR), solo si pasamos a la fase nacional | Oficial |

## **Compras y preparación: hasta el 8 de enero**

|  | Tarea | Quién | Fecha | Está terminada cuando |
| :---- | :---- | :---- | :---- | :---- |
| ☐ | Revisar la lista de materiales que salga con los esquemas | Pablo y Ricardo | Al recibirla | Cada pieza tiene modelo, precio, enlace y medidas |
| ☐ | Pedir primero 2 ionizadores de 12 V, el elevador a 12 V, el ADS1115 y las resistencias de alta tensión | Pablo | 21 dic | Están pedidos. Son las piezas que pueden obligar a cambiar el diseño |
| ☐ | Pedir el resto: BME280, 2 radios Ra-02, segundo ESP32, GPS BN-220, microSD, batería, protección, conectores y placa perforada | Pablo | 8 ene | Están en el presupuesto y, al llegar, se ha pesado cada pieza |
| ☐ | Conseguir una balanza de 0,001 g, comprada o prestada | Agustín | 8 ene | Está disponible. El empuje previsto es de solo 0,1-0,2 g |
| ☐ | Comprar la tela ripstop, el cordino y el mosquetón giratorio | Jorge | 8 ene | El material está en el taller |
| ☐ | Diseñar en Onshape el cuerpo, el hueco del propulsor y los soportes, usando las medidas reales de las piezas | Ricardo y Jorge | 15 ene | Todo cabe en 115 × 66 mm dentro del montaje virtual |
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
| ☐ | Soldar la electrónica en placa perforada siguiendo el esquema | Ricardo y Mikel | 10 feb | Se han revisado todas las conexiones con el polímetro antes de poner la batería |
| ☐ | Cargar el programa de vuelo y ensayar cada estado | Mikel | 14 feb | Espera, ascenso, descenso y aterrizaje cambian cuando deben |
| ☐ | Comprobar los seguros del propulsor sin conectar el generador, con una bombilla o un LED en su lugar | Agustín y Mikel | 14 feb | Cada seguro, por separado, impide el encendido |
| ☐ | Imprimir la estructura y montar todo | Ricardo y Jorge | 17 feb | Cabe y pesa entre 300 y 350 g con paracaídas |
| ☐ | Probar la caída desde un lugar alto y seguro, con un peso igual al CanSat | Jorge y mentor | 20 feb | La velocidad medida está entre 8 y 12 m/s |
| ☐ | Colgar 5,1 kg de la unión del paracaídas | Jorge | 20 feb | Aguanta los 50 N que piden las bases y hay foto o vídeo |
| ☐ | Medir empuje, corriente y tensión a presión normal, siempre con el mentor | Agustín y mentor | 20 feb | Hay al menos 10 repeticiones y una gráfica con su error |
| ☐ | Repetir la medida en la campana de vacío entre 1.013 y 860 hPa, siempre con el mentor | Agustín y mentor | 28 feb | Tenemos empuje frente a densidad para comparar con la teoría |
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
| El CanSat pesa más de 350 g | Aligeramos primero la estructura impresa |

Fuentes: [bases oficiales de CanSat Spain 2026-2027](https://esero.es/wp-content/uploads/2026/09/bases-del-desafio-cansat-2026-2027.pdf), el PDR del equipo y la especificación del diseño (versión 3, aprobada el 17 de diciembre y corregida el 18).