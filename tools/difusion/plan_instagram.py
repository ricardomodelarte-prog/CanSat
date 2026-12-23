# -*- coding: utf-8 -*-
"""Genera documentos/difusion/plan-instagram.md: calendario de un reel por semana (20-40 s).

Uso: python -I tools/difusion/plan_instagram.py
Cada reel: (semana, lunes, publicar, tarea ligada, titulo, gancho, guion, grabar, animacion, pie, huecos)
Nada de resultados inventados: lo que depende de una prueba lleva [PENDIENTE: ...].
"""
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent.parent

ETIQ = "#CanSat #CanSatSpain #ESERO #ESAEducation #STEM #Newton_CanSat"

REELS = [
    dict(n=1, lunes="11 ene", publica="jueves 14 ene",
         tarea="Enseñar la especificación al equipo; diseño en Onshape (15 ene)",
         titulo="¿Puede un motor sin hélices mover una lata?",
         gancho="Plano de una lata de refresco en la mano. Texto grande: «¿Un motor sin hélices?»",
         guion=["0-3 s: gancho.", "3-15 s: «Somos Newton_CanSat. Vamos a lanzar una lata con paracaídas que mide el aire.»",
                "15-30 s: «Y lleva un motor que mueve el aire con electricidad. Es tan flojo que no frena la caída (empuja como el peso de 0,12 g, estimado). Queremos saber si funciona peor con menos aire.»",
                "30-35 s: «Os lo contamos cada semana.»"],
         grabar=["La lata de refresco real junto a una regla (115 mm).", "Un compañero dibujando en la pizarra T = I·d/μ (sin explicarla aún).",
                 "Plano corto de las manos con el portátil abierto en Onshape."],
         animacion="Zoom lento sobre `docs/img/corte-lateral.png` con rótulos que aparecen: «66 mm», «113 mm», «propulsor abajo».",
         pie="Empieza la cuenta atrás: un CanSat con propulsor iónico, hecho por 6 alumnos de 1.º de Bachillerato. Cada semana, un vídeo.",
         huecos="Ninguno. Todo son datos del diseño (estimados)."),
    dict(n=2, lunes="18 ene", publica="jueves 21 ene",
         tarea="Compras del 8 de enero y pesar cada pieza al recibirla (P9)",
         titulo="Llegó el material: lo pesamos todo",
         gancho="Báscula con una pieza pequeña. Texto: «Esto pesa [PENDIENTE: g] y tiene que caber en una lata»",
         guion=["0-3 s: gancho con el peso real de una pieza.", "3-20 s: tres piezas en la báscula, con su peso en pantalla.",
                "20-35 s: «El CanSat tiene que pesar entre 300 y 350 g con paracaídas. Estimamos unos 312 g, pero hay que pesarlo todo.»"],
         grabar=["Báscula de 0,1 g con 3 piezas (BME280, radio, batería).", "Plano de la hoja de gastos abierta (sin datos personales).",
                 "El paquete llegando (solo manos, sin direcciones ni etiquetas)."],
         animacion="Barra que se llena hasta 312 g con el reparto de `hardware/masa.csv` (batería 50 g, electrónica 85 g, alta tensión 65 g, estructura 90 g, resto 22 g).",
         pie="Cada gramo cuenta: la lata debe pesar entre 300 y 350 g. [PENDIENTE: peso real de la pieza]",
         huecos="[PENDIENTE: peso real de las piezas y qué ha llegado]. Si no ha llegado nada, usar la animación."),
    dict(n=3, lunes="25 ene", publica="jueves 28 ene",
         tarea="Probar el BME280, la microSD y el GPS (15-18 ene)",
         titulo="¿Mide bien nuestro sensor?",
         gancho="Un termómetro junto al sensor. Texto: «¿Quién tiene razón?»",
         guion=["0-3 s: gancho.", "3-15 s: sensor y termómetro en la misma mesa, lecturas en pantalla.",
                "15-30 s: «Diferencia: [PENDIENTE: °C y hPa]. Antes de volar hay que saber cuánto se equivoca.»"],
         grabar=["Primer plano de las dos lecturas a la vez.", "El sensor subiendo 2 m: la altura calculada sube unos 2 m (±1 m).",
                 "GPS en la ventana o en el patio buscando satélites (tiempo en pantalla)."],
         animacion="Gráfica dibujada a mano de presión frente a altura (baja unos 1 hPa cada 8 m), sin datos medidos.",
         pie="Primera prueba de sensores. Diferencia con el termómetro: [PENDIENTE]. Un sensor sin comparar no es un dato.",
         huecos="[PENDIENTE: diferencia en °C y en hPa; tiempo del GPS]."),
    dict(n=4, lunes="1 feb", publica="jueves 4 feb",
         tarea="Medir el ionizador de 12 V con el mentor (20 ene) y fijar la separación del hilo (31 ene)",
         titulo="Alta tensión: así trabajamos con seguridad",
         gancho="Cartel «ALTA TENSIÓN – PRUEBA EN CURSO». Texto: «Miles de voltios… ¿y cómo no pasa nada?»",
         guion=["0-3 s: gancho.", "3-20 s: tapón fuera, varilla de descarga, 30 s de espera, mentor presente.",
                "20-35 s: «El generador da [PENDIENTE: kV medidos] con una corriente muy pequeña. Nadie lo toca sin el profesor.»"],
         grabar=["El cartel en la mesa y el tapón de armado en la mano.", "La varilla de descarga conectada a masa (sin encender nada).",
                 "Solo si el mentor lo aprueba: la prueba vista desde más de 30 cm. Nunca con las manos cerca."],
         animacion="Animar `docs/img/propulsor-detalle.png`: el hilo se ilumina y los iones viajan al anillo. Sin vídeo de alta tensión real.",
         pie="Seguridad primero: tapón, varilla, 30 s de espera y mentor presente. Resultado del ionizador: [PENDIENTE].",
         huecos="[PENDIENTE: tensión alcanzada y variación en 5 min; si no llega a 6 kV, decir que se cambia de módulo]. Sin permiso del mentor no se graba la prueba."),
    dict(n=5, lunes="8 feb", publica="jueves 11 feb",
         tarea="Radio entre dos ESP32 (22 ene) y antena Yagi de tierra (31 ene)",
         titulo="Construimos una antena con tubo de aluminio",
         gancho="Una varilla de aluminio y una cinta métrica. Texto: «Una antena hecha con tubo de aluminio»",
         guion=["0-3 s: gancho.", "3-20 s: se cortan los tres elementos y se montan en el brazo.",
                "20-35 s: «Con la antena corta llegan [PENDIENTE] tramas de cada 10; con la Yagi, [PENDIENTE].»"],
         grabar=["Corte y medida de las varillas (reflector, radiador y director).", "Pantalla del portátil con las tramas llegando cada segundo.",
                 "Apuntar la antena al CanSat."],
         animacion="Dibujo animado de una Yagi con tres varillas y flechas de la señal; la cifra 433 MHz → 69 cm de onda.",
         pie="La Yagi recibe mejor en una dirección, pero hay que apuntarla. Mejora medida: [PENDIENTE].",
         huecos="[PENDIENTE: tramas recibidas con cada antena]. No decir cuánto cuesta la antena hasta sumarlo en la hoja de gastos."),
    dict(n=6, lunes="15 feb", publica="jueves 18 feb",
         tarea="Soldar la electrónica (10 feb), programa de vuelo (14 feb), imprimir y montar (17 feb)",
         titulo="¿Cabe todo en una lata?",
         gancho="Las placas sueltas sobre la lata. Texto: «¿Cabe todo esto aquí dentro?»",
         guion=["0-3 s: gancho.", "3-20 s: soldando, comprobando con el polímetro y cargando el programa.",
                "20-35 s: «Medidas: [PENDIENTE: altura y masa]. El límite son 115 mm y 350 g.»"],
         grabar=["Soldadura en primer plano (con gafas) y polímetro midiendo continuidad.", "El LED verde de estado parpadeando.",
                 "El CanSat cerrado en la báscula y junto a una regla."],
         animacion="El modelo 3D de Onshape girando, o el corte de `docs/img/planta.png` con las piezas entrando una a una.",
         pie="De los planos a la lata. Masa y altura reales: [PENDIENTE].",
         huecos="[PENDIENTE: masa total y altura medidas]. Si pasa de 350 g, contar qué se aligera."),
    dict(n=7, lunes="22 feb", publica="jueves 25 feb",
         tarea="Prueba de caída con peso igual al CanSat y 5,1 kg colgados (20 feb)",
         titulo="Probamos el paracaídas desde una ventana",
         gancho="Plano del peso cayendo desde arriba. Texto: «¿Caerá a 9 m/s?»",
         guion=["0-3 s: gancho.", "3-20 s: la caída en cámara lenta y el cálculo de la velocidad (altura / tiempo).",
                "20-35 s: «Velocidad medida: [PENDIENTE: m/s]. Las bases piden entre 8 y 12.» Y los 5,1 kg colgados: 50 N."],
         grabar=["Caída desde una ventana segura, con el mentor, grabada en cámara lenta con una cinta métrica visible.", "El peso de 5,1 kg colgado del enganche.",
                 "Nadie debajo ni asomado."],
         animacion="Dibujo del paracaídas de 34 cm y la cuenta animada v = √(2·m·g / (ρ·Cd·A)).",
         pie="Paracaídas de 34 cm calculado para unos 9 m/s. Resultado medido: [PENDIENTE]. Resiste 50 N: [PENDIENTE].",
         huecos="[PENDIENTE: velocidad medida y si aguantó los 5,1 kg]. No decir «funciona» sin el dato."),
    dict(n=8, lunes="1 mar", publica="jueves 4 mar",
         tarea="Charla a 1.º y 2.º de ESO y noticia en la web (febrero; fecha por confirmar)",
         titulo="Explicamos el CanSat en 1.º de ESO",
         gancho="Un paracaídas de bolsa de basura cayendo. Texto: «¿Cuál llega antes?»",
         guion=["0-3 s: gancho.", "3-20 s: tres paracaídas de distinto tamaño caen a la vez (de espaldas o solo manos).",
                "20-35 s: «Más superficie, más aire frenando. Así dimensionamos el nuestro.»"],
         grabar=["Manos soltando los tres paracaídas, sin caras de menores.", "La pizarra con la tabla de tiempos (sin nombres).",
                 "Los ponentes de espaldas o solo la presentación."],
         animacion="Los tres paracaídas del experimento dibujados y cayendo a distinta velocidad.",
         pie="Charla en el centro: ¿cuál cae más despacio? Asistentes: [PENDIENTE]. Gracias a los alumnos de 1.º y 2.º de ESO.",
         huecos="[PENDIENTE: nº de asistentes, fecha y resultados de la encuesta]. Imágenes de menores solo con autorización."),
    dict(n=9, lunes="8 mar", publica="jueves 11 mar",
         tarea="Medir empuje, corriente y tensión a presión normal, con el mentor (20 feb)",
         titulo="¿Cuánto empuja? Menos que un clip",
         gancho="Una balanza con un clip encima. Texto: «Este motor empuja menos»",
         guion=["0-3 s: gancho (solo si el empuje medido es menor que el peso de un clip, 1 g aprox.).",
                "3-20 s: la lectura de la balanza al encender y apagar.", "20-35 s: «Empuje medido: [PENDIENTE: mN] con error de [PENDIENTE]. Diez repeticiones.»"],
         grabar=["La balanza de 0,001 g con la cabeza del propulsor y la caja de cartón.", "La pantalla de la balanza en el momento de apagar y encender (vista desde lejos).",
                 "La gráfica con las barras de error."],
         animacion="Animar el gramo: 0,12 g (est.) frente a 312 g del CanSat completo, en una balanza dibujada.",
         pie="Empuje previsto: 0,12 g (estimado). Medido: [PENDIENTE]. Lo importante no es empujar mucho, sino saber cuánto.",
         huecos="[PENDIENTE: empuje en mN con su error]. Si la balanza no es de 0,001 g, no publicar cifras."),
    dict(n=10, lunes="15 mar", publica="jueves 18 mar",
         tarea="Repetir la medida en la campana de vacío con el mentor (28 feb) y efecto del viento (28 feb)",
         titulo="¿Y con menos aire? La campana de vacío",
         gancho="Una campana de vacío con un globo o un malvavisco inflándose. Texto: «Quitamos el aire»",
         guion=["0-3 s: gancho (si el instituto tiene campana; si no, ver alternativa).", "3-20 s: la presión baja y se repite la medida.",
                "20-35 s: «T/I baja un [PENDIENTE: %]. La hipótesis predecía [PENDIENTE: %].»"],
         grabar=["La campana, el manómetro y el CanSat dentro (plano seguro, sin alta tensión encendida en cámara salvo permiso del mentor).",
                 "La gráfica de empuje frente a densidad."],
         animacion="Dibujo del aire con menos moléculas: los iones viajan más sin chocar. Es la explicación de la hipótesis.",
         pie="Hipótesis: con menos aire, T/I baja en la misma proporción que la densidad. Resultado: [PENDIENTE].",
         huecos="[PENDIENTE: confirmar que hay campana; T/I frente a densidad; diga si coincide o no con la predicción]. Si no coincide, publicarlo igual y explicar."),
    dict(n=11, lunes="22 mar", publica="jueves 25 mar (semana posible de vacaciones: dejar grabado antes)",
         tarea="CanSat encendido 4 horas (5 mar) y comprobar 20 g (10 mar)",
         titulo="Cuatro horas encendido y una sacudida de 20 g",
         gancho="Un reloj y el CanSat con el LED verde parpadeando. Texto: «¿Aguanta 4 horas?»",
         guion=["0-3 s: gancho.", "3-20 s: el reloj avanza (time-lapse) y las tramas siguen llegando.",
                "20-35 s: «Tensión final de la batería: [PENDIENTE: V]. Y la prueba de 20 g: [PENDIENTE].»"],
         grabar=["Time-lapse del reloj y del monitor de la estación de tierra.", "El ensayo de 20 g con el método acordado con el mentor (sin exponer a nadie)."],
         animacion="La batería dibujada con una barra que baja: previsto 13 h (estimado) frente a las 4 h exigidas.",
         pie="4 horas encendido: [PENDIENTE]. 20 g: [PENDIENTE].",
         huecos="[PENDIENTE: tensión final y resultado de 20 g]. Revisar el calendario escolar (Semana Santa)."),
    dict(n=12, lunes="29 mar", publica="jueves 1 abr (posible Semana Santa)",
         tarea="Alcance de la radio en campo abierto (7 mar)",
         titulo="¿Hasta dónde llega la radio?",
         gancho="Un mapa y un compañero alejándose con una antena. Texto: «¿Hasta dónde llegamos?»",
         guion=["0-3 s: gancho.", "3-20 s: la estación de tierra con la Yagi y el CanSat a 200 m, 500 m...", "20-35 s: «Alcance: [PENDIENTE: m]. Tramas perdidas: [PENDIENTE]. »"],
         grabar=["El mapa con las distancias (captura del GPS).", "La pantalla con el RSSI y el SNR a cada distancia."],
         animacion="Mapa dibujado con círculos de 200, 500 y 1.000 m alrededor de la estación (sin datos hasta tenerlos).",
         pie="Prueba de alcance con la Yagi. Resultado: [PENDIENTE].",
         huecos="[PENDIENTE: distancia máxima y tramas perdidas]. Sin ubicación exacta del instituto ni de los alumnos."),
    dict(n=13, lunes="5 abr", publica="jueves 8 abr",
         tarea="Escribir el CDR (fecha oficial por confirmar) y responder a las recomendaciones del PDR",
         titulo="4 meses de trabajo en 20 páginas",
         gancho="Una pila de papeles y un contador. Texto: «20 páginas, ni una más»",
         guion=["0-3 s: gancho.", "3-20 s: pasar las páginas del borrador (portada y gráficas, sin datos personales).",
                "20-35 s: «Qué hemos aprendido: [PENDIENTE]. Qué ha fallado: [PENDIENTE].»"],
         grabar=["Pantalla del documento con gráficas y títulos.", "El equipo repartiendo capítulos (manos y pizarra)."],
         animacion="Una barra que cuenta páginas hasta 20 y los títulos del CDR que van apareciendo.",
         pie="CDR: máximo 20 páginas. Lo contamos todo, también lo que ha fallado.",
         huecos="[PENDIENTE: fecha del CDR; lo aprendido y lo que ha fallado]."),
    dict(n=14, lunes="12 abr", publica="jueves 15 abr",
         tarea="Ensayo general: encender, armar, soltar, recibir, recuperar y analizar (una semana antes del vuelo)",
         titulo="Ensayo general con la lista de comprobación",
         gancho="La lista de comprobación con casillas. Texto: «Si falla una, no volamos»",
         guion=["0-3 s: gancho.", "3-20 s: encender, armar con el mentor, soltar, recibir tramas y recuperar.",
                "20-35 s: «Dos ensayos seguidos sin fallos: [PENDIENTE: sí/no].»"],
         grabar=["La lista de comprobación con casillas marcadas.", "El tapón de armado puesto «en la rampa» por el mentor y el alumno."],
         animacion="La lista de comprobación con casillas que se marcan una a una y el reloj.",
         pie="Ensayo general: encender, armar, soltar, recibir, recuperar y analizar. Resultado: [PENDIENTE].",
         huecos="[PENDIENTE: resultado de los dos ensayos]. Mover a la semana anterior al lanzamiento real."),
    dict(n=15, lunes="19 abr", publica="jueves 22 abr",
         tarea="Caja del día e inspección: medidas, masa, interruptores, paracaídas y radio",
         titulo="Lo que llevamos el día del lanzamiento",
         gancho="Una caja abierta. Texto: «Si olvidamos algo, no hay tienda en la rampa»",
         guion=["0-3 s: gancho.", "3-20 s: sacar de la caja 2 baterías cargadas, microSD, herramientas, portátil y báscula.",
                "20-35 s: «Pesa [PENDIENTE: g]. Frecuencia asignada: [PENDIENTE].»"],
         grabar=["Plano cenital de la caja con todos los objetos.", "El CanSat en la báscula."],
         animacion="La lista de la caja con iconos que aparecen uno a uno.",
         pie="La caja del día. Masa final: [PENDIENTE].",
         huecos="[PENDIENTE: masa final y frecuencia asignada]. No publicar la frecuencia hasta que la organización lo permita."),
    dict(n=16, lunes="26 abr", publica="jueves 29 abr (o el día del lanzamiento)",
         tarea="Lanzamiento autonómico y análisis de datos (fecha de Madrid por confirmar)",
         titulo="Día de lanzamiento",
         gancho="El CanSat colgado del paracaídas antes de soltarlo. Texto: «Hoy volamos»",
         guion=["0-3 s: gancho.", "3-20 s: preparación, armado con el mentor (solo si hay permiso escrito), suelta y recuperación.",
                "20-35 s: «¿Funcionó? [PENDIENTE: lo que ha pasado, también lo que ha fallado.]»"],
         grabar=["Preparación y suelta (solo si la organización permite grabar).", "La estación de tierra con los datos entrando.", "El CanSat recuperado."],
         animacion="Animación de la caída con el paracaídas y las gráficas rellenándose.",
         pie="Día de lanzamiento. Resultado: [PENDIENTE]. Datos y análisis, en las próximas semanas.",
         huecos="[PENDIENTE: fecha, permiso de alta tensión y resultados]. Después del lanzamiento: un reel con los datos reales, aunque salgan peor de lo esperado."),
]


def tabla_calendario():
    f = ["| Sem. | Semana del | Publicar | Reel | Tarea de la lista | Depende de un resultado |", "|---:|---|---|---|---|:--:|"]
    for r in REELS:
        dep = "sí" if "[PENDIENTE" in r["huecos"] and not r["huecos"].startswith("Ninguno") else "no"
        f.append(f"| {r['n']} | {r['lunes']} | {r['publica']} | {r['titulo']} | {r['tarea']} | {dep} |")
    return "\n".join(f)


def ficha(r):
    L = [f"### Semana {r['n']} · {r['titulo']}", ""]
    L.append(f"- **Semana del:** lunes {r['lunes']} de 2027 · **Publicar:** {r['publica']}")
    L.append(f"- **Tarea de la lista a la que va ligado:** {r['tarea']}")
    L.append(f"- **Gancho (3 primeros segundos):** {r['gancho']}")
    L.append("- **Guion breve (20-40 s):**")
    for g in r["guion"]:
        L.append(f"  - {g}")
    L.append("- **Qué hay que grabar:**")
    for g in r["grabar"]:
        L.append(f"  - {g}")
    L.append(f"- **Alternativa con animación (si esta semana no hay material):** {r['animacion']}")
    L.append(f"- **Pie de foto:** {r['pie']}")
    L.append(f"- **Etiquetas:** {ETIQ}")
    L.append(f"- **Huecos de resultado:** {r['huecos']}")
    L.append("")
    return "\n".join(L)


def generar():
    return f"""# Instagram: un vídeo corto cada semana (borrador)

Equipo Newton_CanSat · IES Isaac Newton (Madrid) · Borrador del 23 de diciembre de 2026. **No se ha publicado nada.** Es una propuesta para que Jaime y el equipo la revisen.

## Reglas del plan

1. **Un reel de 20-40 s cada semana**, desde la semana del 11 de enero de 2027 hasta el lanzamiento. La fecha del lanzamiento de Madrid está por confirmar: cuando se sepa, se corta el calendario en esa semana y se añade un reel con los datos reales.
2. **Estructura de cada reel:** gancho de 3 s (texto grande y una imagen que llame la atención), 15-30 s de guion con una sola idea, y un cierre de 3-5 s («cada semana, un vídeo»). Formato vertical 9:16, con subtítulos (mucha gente lo ve sin sonido) y música sin derechos.
3. **Nada de resultados inventados.** Lo que depende de una prueba lleva el hueco **[PENDIENTE: …]**. No se publica ese reel hasta tener el dato. Si no hay dato, se usa la alternativa con animación y se cuenta el proceso.
4. **Medido, calculado o supuesto.** En el pie de foto se dice cuál es. Todas las cifras que hoy tenemos de empuje, corriente o masa son estimaciones (*est.*).
5. **No decir que el propulsor frena el CanSat**: empuja unas 2.500 veces menos que su peso.
6. **Alta tensión:** no se graba ninguna prueba sin el mentor presente, y el mentor decide qué se puede publicar. En vuelo solo con permiso escrito de la organización.
7. **Sin datos personales:** nada de teléfonos, correos, direcciones, matrículas ni paquetes con etiquetas. Nada de la ubicación exacta en directo.
8. Cuenta del equipo: [PENDIENTE: nombre de la cuenta]. Cuentas que etiquetar (ESERO Spain, el instituto, patrocinadores): [PENDIENTE: confirmar el nombre exacto de cada cuenta y que quieren ser etiquetadas].

## Permiso de imagen

**Si en una foto o un vídeo sale alguien menor de 18 años, hace falta la autorización por escrito de su familia o tutores y la conformidad del centro antes de publicar.** Los seis miembros del equipo cursan 1.º de Bachillerato: algunos pueden ser menores. Los alumnos de ESO de la charla lo son seguro.

- [PENDIENTE: modelo de autorización del centro y quién la recoge y guarda.]
- Sin autorización, se graban solo manos, pantallas, piezas y personas de espaldas.
- En la charla de ESO no se muestran caras de alumnos.
- Confirmar con la dirección del centro el procedimiento antes de publicar el primer vídeo.

## Calendario resumido

{tabla_calendario()}

Posibles vacaciones de Semana Santa: semanas 11 y 12 (22 mar-4 abr). [PENDIENTE: revisar el calendario escolar de Madrid y grabar antes.]

**Reel extra (solo si ocurre):** agradecimiento a quien nos apoye, si acepta aparecer: [PENDIENTE: patrocinios conseguidos y permiso para nombrarlos]. El dinero conseguido no puntúa por sí mismo; sí cuenta cómo lo hemos buscado y gestionado.

## Reels, semana a semana

{chr(10).join(ficha(r) for r in REELS)}
## Datos que guardar para demostrar la difusión en el CDR

El apartado D de las bases (Difusión y financiación, 10 %) valora la **calidad y el alcance** de las acciones y la **estrategia** para conseguir recursos. El dinero conseguido no puntúa por sí mismo. El CDR debe incluir las acciones de difusión y de búsqueda de financiación. Por eso hay que guardar pruebas con fecha, cada semana, en una carpeta compartida.

| Qué | Qué se guarda | Cuándo | Quién |
|---|---|---|---|
| Alcance de cada reel | Captura de las estadísticas de Instagram: cuentas alcanzadas, reproducciones, «me gusta», comentarios, compartidos, guardados y seguidores nuevos. La captura debe mostrar la fecha | A los 7 días de publicar | Jaime |
| Crecimiento de la cuenta | Nº de seguidores el lunes de cada semana | Cada lunes | Jaime |
| Charla a ESO | Fecha, cursos, nº de asistentes, hoja de asistencia por grupo (sin datos personales), fotos sin caras, guion y diapositivas usados | El mismo día | Jaime y el equipo |
| Encuesta de la charla | 3 preguntas antes y 3 después, anónimas (por ejemplo: ¿qué es un CanSat?, ¿qué frena la caída?, ¿cuánto te ha gustado?, de 1 a 5). Nº de respuestas y tabla de resultados. Sin nombres ni datos personales | En la charla | Jaime |
| Web y prensa del centro | Enlace y captura de la noticia, con fecha. Si hay prensa, el recorte o el enlace | Al publicarse | Jaime |
| Otras actividades | Otras charlas o demostraciones (por ejemplo, a las familias): fecha, asistentes y foto o enlace | Cada vez | Jaime |
| Búsqueda de recursos | Lista de entidades contactadas (AMPA y empresas): fecha, qué se pidió, respuesta, y qué se hace después. Valen también las respuestas negativas. Sin correos ni teléfonos en el documento público | Cada contacto | Jaime y Pablo |
| Gestión del presupuesto | Hoja de gastos con enlace o factura, presupuesto de compra actualizado y lo prestado o donado con su valor de mercado | Con cada compra | Pablo |
| Permisos | Autorizaciones de imagen guardadas (en lugar privado, no en la carpeta pública) | Antes de publicar | Jaime y el centro |

**Registro único (una hoja):** columnas fecha · acción · canal · enlace · alcance o asistentes · captura (archivo) · quién · notas. Se rellena la misma semana. En el CDR se resume en una tabla de una página y se enlazan las capturas.

**Para que cuente:** que las cifras sean verdaderas (nada de comprar seguidores), que cada captura tenga fecha y que el CDR explique qué mide cada número (alcance no es lo mismo que seguidores).

Fuentes: bases oficiales de CanSat Spain 2026-2027 (apartados 6.2 y 8.2 D), `documentos/lista-de-tareas.md` y `docs/especificacion.md`.
"""


if __name__ == "__main__":
    destino = RAIZ / "documentos" / "difusion" / "plan-instagram.md"
    destino.write_text(generar(), encoding="utf-8", newline="\n")
    print(destino, "escrito")
