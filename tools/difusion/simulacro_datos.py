# -*- coding: utf-8 -*-
"""Preguntas, respuestas y rubrica del simulacro de jurado (documentos/simulacro-jurado.md).

Cada pregunta: id, bloque de las bases (A, B, C o D), pregunta, respuesta ideal, error frecuente, donde repasarlo.
Los hechos salen de docs/especificacion.md (manda sobre el PDR), la guia de componentes, docs/montaje-y-pruebas.md,
mecanica/README.md y las bases oficiales (apartado 8.2). Lo que no esta medido va marcado como (est.) o [PENDIENTE: ...].
"""

BLOQUES = {
    "A": ("Logros técnicos", 35),
    "B": ("Valor científico", 30),
    "C": ("Competencias profesionales", 25),
    "D": ("Difusión y financiación", 10),
}

G = "Guía de componentes"
E = "Especificación"
P = "Montaje y pruebas"

# ---------------------------------------------------------------- comunes
COMUNES = [
    ("COM-01", "B",
     "En una frase: ¿qué hace vuestro CanSat y qué pregunta de investigación responde?",
     "Cae en paracaídas a unos 9 m/s, mide temperatura y presión y las envía por radio cada segundo (misión primaria). "
     "Además lleva un propulsor iónico que se enciende y se apaga cada 2 s, y mide su corriente y su tensión. "
     "La pregunta es: ¿cómo cambia el funcionamiento de un propulsor iónico atmosférico cuando el aire es menos denso?",
     "Decir que el propulsor «frena la caída» o «hace volar» al CanSat. No lo hace: empuja unas 2.600 veces menos que su peso.",
     f"{G}, «El CanSat en un minuto». PDR, apartado 3.3."),
    ("COM-02", "B",
     "¿Cuál es vuestra hipótesis y qué valor numérico predice?",
     "El empuje por unidad de corriente es T/I = d/μ (d = separación entre electrodos, μ = movilidad de los iones). "
     "Con menos densidad los iones chocan menos y μ aumenta, así que T/I debería bajar en la misma proporción que la densidad: "
     "un 9-10 % a 1.000 m, un 4,6-4,9 % a 500 m y un 14-16 % en la campana de vacío (de 930-950 a unos 800 hPa).",
     "Decir «el empuje sube con la altura». Es al revés. Otro error: hablar de «empuje» sin decir «por unidad de corriente».",
     f"{G}, «Propulsor iónico: la hipótesis». {E}, P6."),
    ("COM-03", "B",
     "DIFÍCIL. ¿Por qué el empuje es tan pequeño?",
     "Porque la corriente es de microamperios. T = I·d/μ. Con I = 20 µA, d = 12 mm = 0,012 m y μ = 2·10⁻⁴ m²/(V·s): "
     "T = 0,000020 · 0,012 / 0,0002 = 0,0012 N = 1,2 mN, el peso de unos 0,12 g (est.). "
     "La corriente es baja a propósito: el generador es comercial y de muy baja corriente por seguridad; uno más potente daría más empuje y más riesgo. "
     "El CanSat pesa unos 322 g (≈ 3,2 N, masa calculada: cambiará al pesar), así que el empuje es unas 2.600 veces menor. Es un experimento de medida, no de propulsión.",
     "Prometer que el propulsor frena la caída, o presentar los 1,2 mN como un dato medido. Es una estimación hasta medirlo con la balanza.",
     f"{G}, «Propulsor iónico: cuánta fuerza es». {E}, tabla «Propulsor»."),
    ("COM-04", "C",
     "DIFÍCIL. ¿Qué ha cambiado desde el PDR y por qué?",
     "(1) La tensión baja de 15-20 kV a 6-8 kV: con más tensión no caben las distancias de seguridad en una lata de 66 mm. "
     "(2) Además de la corriente se mide la tensión: un 1 % menos de tensión baja la corriente un 4 % (est.) y se confundiría con el efecto del aire. "
     "(3) El generador de 3,7 V (da pulsos) se sustituye por un ionizador de 12 V de tensión continua. "
     "(4) El propulsor va dentro de un conducto, para reducir el viento de la caída. "
     "(5) Se añade el ensayo de empuje a baja presión en campana de vacío. "
     "(6) La balanza pasa de 0,01 g a 0,001 g, porque el empuje es de solo 0,1-0,2 g. "
     "Además, la seguridad ya no depende solo del programa: hay un tapón de armado físico y dos transistores. Y el presupuesto real es mucho mayor que el del PDR (155 €).",
     "Decir que «no ha cambiado nada» o enumerar los cambios sin saber el porqué de cada uno.",
     f"{E}, «Cambios respecto al PDR». PDR, apartados 3.3 y 4.4."),
    ("COM-05", "B",
     "DIFÍCIL. ¿Por qué estimáis el empuje en vuelo en vez de medirlo?",
     "En vuelo no hay balanza: el CanSat cuelga de un paracaídas y se mueve, y el empuje (≈ 1 mN) es el 0,04 % de su peso (≈ 3 N). "
     "Ningún sensor que quepa en la lata lo mediría. En vuelo medimos lo que sí se puede (corriente, tensión, presión, temperatura, densidad). "
     "En tierra medimos T/I frente a la densidad (balanza y campana de vacío). Combinamos las dos: T estimado = I en vuelo × (T/I) medido en tierra a esa densidad. "
     "Límite: supone que el viento de la caída y la humedad no cambian esa relación; por eso se mide también el efecto del viento (P5) y se dice «estimado».",
     "Decir que el empuje «se mide en vuelo», o no admitir que la estimación depende del ensayo en tierra.",
     f"{E}, decisión D9 y «Resumen». PDR, apartado 3.3, objetivo 3."),
    ("COM-06", "B",
     "DIFÍCIL. ¿Cómo se sabe que la diferencia que medís no es ruido?",
     "(1) El propulsor se enciende 2 s y se apaga 2 s: se resta la media apagado de la media encendido, lo que quita gran parte del ruido y de la deriva lenta. "
     "(2) Se repite en 12-26 ciclos por vuelo y se calcula la media y su error: error ≈ desviación / √N. "
     "(3) Antes se mide el «cero» con todo apagado (se espera menos de 1 µA). "
     "(4) En tierra se repite al menos 10 veces y se dibuja con barras de error. "
     "(5) Se controla lo que puede imitar el efecto: tensión (estable a menos del 2 %), humedad, temperatura y viento. "
     "Solo se afirma un efecto si la diferencia es claramente mayor que su error (por ejemplo, más de 2-3 veces; el criterio exacto lo fija el equipo [PENDIENTE: fijarlo antes de analizar]). "
     "En un vuelo de 100 m, con un 1 % de cambio de densidad, no se podría distinguir.",
     "Decir «se ve que la gráfica baja» sin error ni repeticiones. O confundir la resolución del conversor (0,008 µA) con la exactitud real de la medida.",
     f"{G}, «Por qué se enciende y se apaga cada 2 segundos». {E}, «Ritmo de medida» y «Si el lanzamiento es bajo»."),
    ("COM-07", "A",
     "DIFÍCIL. ¿Qué pasa si no os dan permiso para volar con alta tensión?",
     "La consulta por escrito está en la especificación como P1 (fecha límite 15-01-2027) [PENDIENTE: confirmar que se envió y anotar la respuesta]. "
     "Si dicen que no, aplicamos el plan B ya decidido (D10): volar sin el tapón de armado. "
     "El CanSat vuela igual y la misión primaria queda completa, sin rediseñar nada. El propulsor se estudia solo en tierra (balanza, corriente, tensión y campana de vacío), "
     "que es donde se responde la hipótesis. Perdemos el dato de vuelo del propulsor. Sin permiso escrito no se arma nunca.",
     "Decir «lo volaríamos igual» o «no pasaría nada». Sí se pierde el dato en vuelo; lo que no se pierde es la respuesta a la hipótesis.",
     f"{E}, P1, D10 y «Seguridad». Lista de tareas, «Qué puede cambiar el plan»."),
    ("COM-08", "B",
     "¿Qué pasa si el lanzamiento es bajo, a 100-120 m con un dron?",
     "La densidad cambia solo un 0,9-1,0 % a 100 m y 1,1-1,2 % a 120 m, y la caída dura 11-13 s a 9 m/s. "
     "Un 1 % de densidad cambia la corriente un 2-3 % (est.), parecido a lo que causan la humedad o un 1 % de tensión. En ese vuelo no se podría comprobar la hipótesis. "
     "Elegimos el perfil bajo por USB (ciclos de 0,5 s encendido y 0,5 s apagado) y cambiamos el objetivo del vuelo: demostrar que funciona cayendo y que no estropea la radio ni los sensores. "
     "La hipótesis se responde en la campana de vacío.",
     "Defender que el vuelo bajo también sirve para comprobar la hipótesis.",
     f"{E}, «Si el lanzamiento es bajo» y P12."),
    ("COM-09", "A",
     "¿Cómo garantizáis que el propulsor no se enciende cuando no debe?",
     "Solo se enciende si se cumplen todas a la vez: tapón de armado puesto; dos transistores con órdenes separadas (y resistencias que los mantienen apagados al arrancar); "
     "estado DESCENSO, cayendo a más de 3 m/s y a más de 30 m; menos de 180 s desde el primer encendido; sensor de presión, batería (más de 3,3 V), corriente y tensión dentro de límites; "
     "y sin orden de apagar. Además: vigilante, «hombre muerto» de 200 ms, LED rojo de armado y programa de vuelo sin modo banco. "
     "Y en tierra, nada de alta tensión sin el mentor presente.",
     "Decir «lo controla el programa». El seguro principal es físico (el tapón) y no depende del programa.",
     f"{E}, «Seguridad». {P}, «Seguridad de alta tensión»."),
    ("COM-10", "A",
     "¿Qué dicen las bases de tamaño, masa, descenso y resistencia, y dónde estáis ahora?",
     "Lata de 115 × 66 mm (hasta 45 mm más de alto por arriba para antena, enganche y paracaídas plegado); 300-350 g con paracaídas; descenso de 8 a 12 m/s y vuelo de 120 s como máximo (recomendado); "
     "unión del paracaídas que aguante 50 N; estructura que aguante 20 g; 4 h encendido; 500 € como máximo en lo que vuela. "
     "Hoy todo es diseño y cálculo: 322 g calculados (probable 314-333 g; 369 g si todo saliese en su máximo; cambiará al pesar), 115 mm de alto en el modelo, 395,84 € de lo que vuela. "
     "[PENDIENTE: nada está pesado ni medido todavía].",
     "Dar los números como si estuvieran medidos, o no saber que el peor caso pasa de 350 g.",
     "Bases, apartado 4 (R1-R14). " + E + ", «Requisitos oficiales» y «Reparto de masa»."),
    ("COM-11", "C",
     "¿Cuánto cuesta el proyecto y cómo lo controláis?",
     "Lo que vuela cuesta 395,84 € (límite R14: 500 €, solo cuenta lo que vuela). Lo que hay que comprar, sin la balanza de 0,001 g, suma 548,26 € más los envíos; "
     "una parte son precios estimados y varias líneas son paquetes mayores de lo que se usa. Lo que ya tenemos y vuela cuenta con su precio de mercado. "
     "Anotamos cada gasto en la hoja de gastos con enlace o factura.",
     "Mezclar «lo que vuela» (395,84 €) con «lo que hay que comprar» (548,26 €), o olvidar que los envíos no están incluidos.",
     "Lista de la compra (hardware/lista-de-compra.md), «Resumen»."),
    ("COM-12", "A",
     "DIFÍCIL. ¿Qué ha fallado hasta ahora?",
     "A fecha de 24-12-2026 no hay nada comprado, montado ni ensayado, así que no hay fallos de pruebas. Sí hemos encontrado errores de diseño antes de construir: "
     "el PDR pedía 15-20 kV, que no caben; el generador de 3,7 V da pulsos; la balanza de 0,01 g no distingue el efecto; el presupuesto real es 2-3 veces el del PDR; "
     "la masa en el peor caso es 369 g (pasa de 350 g); y en el modelo 3D las placas de 57 mm no cabían: ahora son dos PCB a medida de 50,8 mm. "
     "[PENDIENTE: sustituir por los fallos reales de las pruebas de enero-marzo: qué falló, por qué y qué cambiamos].",
     "Decir «nada ha fallado» o esconder los problemas. Las bases piden analizar los fallos y proponer mejoras.",
     "Bases, 8.2 A (último párrafo). Mecánica (mecanica/README.md), «Problemas que ha encontrado el diseño». " + E + ", «Reparto de masa»."),
    ("COM-13", "A",
     "Si el día del vuelo no llegan datos por radio, ¿qué hacéis?",
     "Recuperamos el CanSat (GPS y zumbador), quitamos el tapón, apagamos y descargamos con la varilla. Copiamos la microSD antes de tocar nada: guarda 50 medidas por segundo, mucho más que la radio. "
     "Analizamos qué ha pasado: tramas perdidas, motivo de apagado del propulsor, batería. Lo comparamos con los ensayos en tierra. "
     "Y explicamos las causas probables y las mejoras. La hipótesis no depende del vuelo: se responde con los ensayos en tierra.",
     "Decir «sin datos de radio no hay nada que analizar».",
     f"{P}, «El día del lanzamiento». Bases, 8.2 A."),
    ("COM-14", "C",
     "¿Quién ha hecho qué? Explica lo que has hecho tú y una parte de otro compañero.",
     "Reparto: Ricardo, diseño 3D e integración; Jorge, paracaídas y apoyo en 3D; Mikel, software y datos; Agustín, física del propulsor; Pablo, misión primaria, presupuesto y documentación; "
     "Jaime, difusión, patrocinio y vídeo. Cada uno explica su parte y la de un compañero. El mentor, Andrés Cidoncha, orienta y supervisa la alta tensión, pero no responde por nosotros. "
     "[PENDIENTE: cada miembro añade con sus palabras qué ha hecho con sus manos].",
     "Contestar «eso lo hizo otro» o «eso lo hizo el profesor». El jurado valora que lo haya hecho el alumnado y que lo entienda.",
     "Bases, 8 y 8.2 C. PDR, apartado 2. Lista de tareas."),
    ("COM-15", "B",
     "¿Qué limitaciones tiene vuestro experimento y qué mejoraríais?",
     "El efecto buscado es pequeño (9-10 % a 1.000 m). Casi todas las cifras son estimaciones hasta medirlas. La tensión del hilo se da con ±1,5 % porque no hay sonda de alta tensión. "
     "El viento, la humedad y la temperatura pueden imitar el efecto. Y habrá un solo vuelo. "
     "Mejoras: una sonda de alta tensión, una balanza más sensible, y repetir en más vuelos y más ensayos en campana.",
     "Decir que no hay limitaciones. El jurado quiere que las conozcáis.",
     "Bases, 8.2 B (último párrafo). " + E + ", «Cambios de la versión 3», punto 4."),
]

# ---------------------------------------------------------------- Ricardo
RICARDO = [
    ("RIC-1", "A",
     "¿Qué límites de tamaño imponen las bases y cómo los cumplís?",
     "Lata de 115 mm de alto y 66 mm de diámetro. Antena, enganche y paracaídas plegado pueden sobresalir hasta 45 mm más, solo por arriba, nunca por los lados. "
     "El cuerpo mide 66 mm por fuera y 63,6 mm por dentro (pared de 1,2 mm). En el modelo de Onshape, cuerpo y tapas suman 115 mm: 40 mm de conducto, 3 de separador, 68 de electrónica y la tapa superior.",
     "Confundir el diámetro exterior (66 mm) con el interior (63,6 mm), o contar el enganche dentro de los 115 mm.",
     "Bases, R1. " + E + ", R1. mecanica/README.md, «Comprobaciones hechas»."),
    ("RIC-2", "A",
     "¿Por qué el propulsor va abajo y dentro de un conducto?",
     "Para medir con menos viento: el aire de la caída también empuja a los iones y falsearía la corriente. El conducto son los 40 mm inferiores del propio cuerpo, con rejilla abajo y salidas laterales en laberinto, "
     "porque un tubo abierto por los dos lados no frena el viento. Además ahorra unos 12 g. El anillo va a masa en el lado de la tapa inferior: lo más cercano a los dedos no tiene tensión.",
     "Decir que está abajo «para empujar hacia arriba». Su posición no tiene que ver con el empuje, sino con el viento y la seguridad.",
     f"{E}, «Propulsor», D4. {G}, «Conducto»."),
    ("RIC-3", "A",
     "¿Por qué 12 mm de separación y 20 mm libres sobre el hilo?",
     "Los 12 mm se fijarán en la prueba P3: se acerca el anillo hasta que salta la chispa y se aleja un 25 %. Es regulable de 8 a 12 mm. "
     "Los 20 mm libres sobre el hilo hacen que la corriente vaya al anillo y no a la electrónica. Con más de 12 mm no cabrían los 20 mm libres: habría que imprimir otra base, con el anillo a 6 mm.",
     "Presentar los 12 mm como definitivos. Son un valor de partida hasta P3.",
     f"{E}, «Propulsor», P3 y D20."),
    ("RIC-4", "A",
     "¿Cuánto pesa el CanSat y qué haréis si pasa de 350 g?",
     "Calculado: 322,0 g (probable 314-333 g; 369,4 g si todas las piezas saliesen en su máximo). Cambiará cuando se pesen las piezas. "
     "Se pesa cada pieza al recibirla (P9). Recortes previstos: usar una celda 18500 (unos 13 g menos) y hacer más finas las paredes altas de la caja del generador (unos 2 g). Las varillas de acero ya no se pueden quitar: sujetan el paracaídas.",
     "Decir «pesa 322 g» sin añadir que es una estimación y que el peor caso pasa de 350 g.",
     f"{E}, «Reparto de masa». hardware/masa.csv."),
    ("RIC-5", "A",
     "DIFÍCIL. ¿Qué problema encontró el diseño 3D y qué opciones había?",
     "Las placas perforadas de 57 mm no cabían entre la pared y la caja de alta tensión: a ±15 mm chocaban con el cuerpo (unos 0,9 mm por lado) y a ±13,3 mm, 1,3 mm con la caja. "
     "Se probaron placas de 55 mm, con márgenes de 0,1 mm, y paredes de la caja más finas, con menos aislamiento. Además, con las medidas reales de los módulos las placas perforadas no valen. "
     "Ahora son dos PCB a medida de 50,8 mm y 1,0 mm de grosor, en carriles, y en el modelo no choca nada. Falta medir las piezas reales antes de pedirlas (P13) [PENDIENTE: medidas].",
     "Decir que «cabe todo» porque el modelo no da choques: falta medir las piezas reales.",
     "mecanica/render/informe/solucion-pcb.md. " + E + ", P8."),
    ("RIC-6", "A",
     "¿Por qué PLA y qué cuidados hay que tener al imprimir?",
     "El PLA es barato, fácil de imprimir y aislante. Es más débil entre capas, así que hay que orientar cada pieza según el tirón (ejes en vertical para los 20 g). "
     "La caja de alta tensión se imprime maciza con paredes de 3 mm. Las holguras (0,2 mm en ajustes deslizantes, 0,3-0,4 mm en alojamientos) son estimadas: se comprueban con una pieza de prueba corta. "
     "El PLA se ablanda con el calor, así que no se deja al sol.",
     "Fiarse de las holguras del diseño sin imprimir antes una pieza de prueba.",
     "Guía de montaje, apartado 11 (reglas de diseño). Guía de componentes, «Recuperación y estructura»."),
    ("RIC-7", "A",
     "¿Cómo comprobáis que aguanta 20 g (R9)?",
     "Con placas en carriles y silicona, cables sujetos y tuercas de ojo con fijador. 20 g sobre 0,322 kg son unos 63 N (20 · 0,322 kg · 9,81 m/s²). El factor de seguridad más bajo calculado es 4,1. "
     "Se agita el CanSat cerrado y no debe sonar nada suelto, y se hace un ensayo con un método acordado con el mentor (10 de marzo) [PENDIENTE: método y resultado]. "
     "Queda documentado con informe y foto o vídeo.",
     "Decir «aguanta porque es de plástico» sin ensayo.",
     "Guía de montaje, comprobaciones finales (R9). Lista de tareas, «Pruebas que hay que guardar»."),
    ("RIC-8", "A",
     "¿Cómo separáis la alta tensión de la electrónica?",
     "El generador va de pie en una caja de PLA macizo de 3 mm, con cinta de cobre a masa como apantallado. El cable de alta tensión tiene doble aislamiento y pasa lejos de las placas. "
     "Una placa separadora divide el conducto de la electrónica y hay 20 mm de aire sobre el hilo. Tres resistencias de 330 kΩ en serie limitan la corriente si salta una chispa.",
     "Decir que «solo» el apantallado la protege: son varias barreras a la vez (distancia, aislante, masa y resistencias).",
     f"{G}, «Piezas que crean la alta tensión». {E}, «Medida de la corriente y la tensión»."),
    ("RIC-9", "C",
     "¿Cómo sabéis qué medidas del modelo 3D son reales y cuáles supuestas?",
     "Las etiquetas de Onshape lo dicen: sin etiqueta es medida de la especificación; [supuesto] es un valor razonable puesto por nosotros; [PENDIENTE DE MEDIR] es una medida real que falta "
     "(celda, generador de 42 × 25 × 21 mm, BME280, microSD, interruptores...). Las masas son calculadas con PLA macizo a 1,24 g/cm³, no pesadas. Las piezas no se han impreso.",
     "Presentar el modelo como definitivo. Las piezas no se han impreso ni se han medido los módulos reales.",
     "mecanica/README.md, «Parámetros pendientes de medir» y «Qué no se ha hecho»."),
]

# ---------------------------------------------------------------- Jorge
JORGE = [
    ("JOR-1", "A",
     "¿Cómo calculasteis el tamaño del paracaídas?",
     "Con v = √(2·m·g / (ρ·Cd·A)). Con m = 0,35 kg, v = 9 m/s, ρ = 1,2 kg/m³ y Cd = 0,8 sale A ≈ 0,09 m², un círculo de unos 34 cm de diámetro. "
     "Si el CanSat pesa 0,322 kg, la misma fórmula da unos 8,6 m/s (cálculo con el mismo paracaídas). El patrón que vamos a coser es para 325 g: 32,6 cm ya acabado. Cd = 0,8 es una estimación: lo corregirá la prueba de caída.",
     "Presentar Cd como un dato medido. También: olvidar que se calculó con 0,35 kg, que es más que la masa estimada.",
     f"{G}, «Tamaño del paracaídas». PDR, apartado 3.5."),
    ("JOR-2", "A",
     "¿Por qué la velocidad de caída acaba siendo constante?",
     "La resistencia del aire crece con la velocidad (con v²). Cuando iguala al peso, la fuerza total es cero y el CanSat deja de acelerar: es la velocidad límite.",
     "Decir que «no hay gravedad» o que la resistencia es constante.",
     f"{G}, «Recuperación y estructura», pregunta 2."),
    ("JOR-3", "A",
     "Si cae a 12 m/s y la base pide 8-12 m/s, ¿qué cambiáis? ¿Y si cae a 7 m/s?",
     "v es proporcional a 1/√A. Si va demasiado rápido, hay que hacer el paracaídas mayor; si va demasiado lento, menor. "
     "Ejemplo: para bajar de 9 a 8 m/s, el área sube (9/8)² = 1,27 veces y el diámetro (9/8) = 1,125 veces: de 34 cm a unos 38 cm. "
     "Un descenso muy lento tarda más: 1.000 m a 7 m/s son 143 s, más de los 120 s recomendados.",
     "Cambiar el diámetro en la misma proporción que la velocidad. Es el área la que va con 1/v².",
     f"{G}, «Recuperación», pregunta 1. Bases, R8."),
    ("JOR-4", "A",
     "¿Para qué sirven la abertura central y el mosquetón giratorio?",
     "La abertura deja salir parte del aire por el centro y reduce el balanceo. El giratorio permite que el CanSat gire sin retorcer el cordino ni enredar las cuerdas.",
     "Pensar que la abertura hace caer más rápido: quita muy poco área y gana estabilidad.",
     f"{G}, «Recuperación y estructura»."),
    ("JOR-5", "A",
     "¿Cómo haréis la prueba de caída y cómo medís la velocidad?",
     "Desde un lugar alto y seguro (una ventana del piso superior), con el mentor y con un peso igual al CanSat (unos 322 g). La velocidad es altura / tiempo, medida con vídeo y una cinta métrica. "
     "Ojo: desde pocos metros el paracaídas no llega a la velocidad límite, así que se mide el último tramo de la caída. El objetivo es entre 8 y 12 m/s [PENDIENTE: altura disponible y resultado].",
     "Medir el tiempo total de una caída corta con cronómetro a mano: el error es de décimas y la caída dura un segundo o poco más.",
     "Lista de tareas, «Febrero». PDR, apartado 4.3."),
    ("JOR-6", "A",
     "¿Cómo comprobáis que la unión del paracaídas aguanta 50 N (R7)?",
     "Se cuelga un peso de 5,1 kg del paracaídas sujeto al enganche: 5,1 kg · 9,81 m/s² = 50,0 N. No se debe soltar ni romper nada, y se graba el ensayo (20 de febrero) [PENDIENTE: resultado]. "
     "Datos de los vendedores (no medidos): el giratorio de talla 8 aguanta unos 107 N, el mosquetón 25 kg y el paracord 90 kg. El eslabón más débil que conocemos es el giratorio, con un margen de poco más del doble. "
     "El tirón no pasa por el PLA: va a dos tuercas de ojo y a dos varillas M3 de acero (factor de seguridad 5,4, calculado).",
     "Dar por buena la unión porque «el paracord aguanta 90 kg»: manda el eslabón más débil de toda la cadena.",
     "Guía de montaje, apartado 12. " + E + ", R7."),
    ("JOR-7", "A",
     "¿Por qué tela ripstop de nailon y de qué color?",
     "Es ligera (48 g/m²; la tela de un paracaídas de 0,09 m² pesa unos 4 g) y su trama se refuerza para que un desgarro no se extienda. "
     "Se elige de colores vistosos para localizarlo después del aterrizaje. Con las cuerdas, el giratorio y el mosquetón, el conjunto se estima en 15 g.",
     "Olvidar que la masa del paracaídas cuenta en los 300-350 g.",
     "PDR, apartado 3.5. hardware/masa.csv, «Recuperacion»."),
    ("JOR-8", "A",
     "¿Cómo se sujetan el hilo y el anillo del propulsor?",
     "El hilo de nicrom de 0,05 mm forma un hexágono de 126 mm de perímetro (lado de 21 mm) sujeto a 6 varillas de nailon M3, que es aislante. "
     "El anillo es un tubo de aluminio de 4 mm doblado a 45 mm de diámetro, sin aristas, unido a masa. El soporte del hilo y el del anillo son piezas impresas. "
     "La separación se regula moviendo las varillas con tuercas.",
     "Poner las varillas de acero junto al hilo: un conductor cerca del hilo favorece las chispas.",
     "Especificación, «Propulsor». docs/img/propulsor-detalle.png."),
    ("JOR-9", "A",
     "¿Cuánto dura la caída y cuántos ciclos del propulsor caben?",
     "A 9 m/s, 500 m son 56 s y 1.000 m son 111 s (menos de los 120 s recomendados). Con ciclos de 4 s (2 s encendido y 2 s apagado) y descontando la detección de la caída y los últimos 30 m, "
     "quedan 12 ciclos útiles a 500 m y 26 a 1.000 m. A 120 m son 13 s y solo cabe 1 ciclo de 4 s.",
     "Contar toda la caída como tiempo útil: el propulsor no se enciende en los últimos 30 m.",
     f"{E}, tabla de «Si el lanzamiento es bajo»."),
]

# ---------------------------------------------------------------- Mikel
MIKEL = [
    ("MIK-1", "A",
     "Explica los cuatro estados del programa de vuelo y cuándo se cambia de uno a otro.",
     "ESPERA: al encender, propulsor apagado. ASCENSO: más de 50 m sobre el punto de salida durante 1 s. "
     "DESCENSO: ha bajado 10 m desde el máximo y cae a más de 5 m/s durante 1 s; aquí hay ciclos si se cumplen todos los seguros. "
     "ATERRIZADO: altura estable 10 s, o 300 s de descenso; el propulsor queda apagado para siempre. El perfil bajo usa 25 m, 5 m y 0,5 s.",
     "Creer que el propulsor se enciende en cuanto se suelta. Hacen falta todas las condiciones de seguridad.",
     f"{E}, «Estados del vuelo»."),
    ("MIK-2", "A",
     "¿Por qué el umbral de caída es 5 m/s y qué problema tendríais con un dron?",
     "Para no confundir la bajada lenta de un dron con la suelta del CanSat. Si el dron baja a más de 5 m/s, el programa podría tomarlo por una caída. "
     "Por eso hay que preguntar a la organización a qué velocidad baja (P12). Con la suelta a 100-120 m se usa el perfil bajo.",
     "No saber que el umbral existe porque el dron puede bajar deprisa.",
     f"{E}, «Estados del vuelo» y P12."),
    ("MIK-3", "A",
     "¿Qué guarda la microSD, qué envía la radio y por qué no basta con la radio?",
     "La microSD guarda 50 medidas por segundo de corriente y tensión y 25 de presión. La radio envía una trama por segundo con un resumen. "
     "El propulsor cambia cada 2 s: con una medida por segundo solo habría una o dos por cada medio ciclo, muy poco para restar encendido y apagado. "
     "La copia completa de la tarjeta se recupera después del aterrizaje.",
     "Pensar que la radio da los datos suficientes para el análisis del propulsor.",
     f"{G}, «MicroSD», pregunta 2 de «Sensores y datos». {E}, «Ritmo de medida»."),
    ("MIK-4", "A",
     "¿Qué lleva cada trama de radio y cuánto tarda en el aire?",
     "Unos 40 bytes: identificador del equipo, número de orden, los datos y un código de control. Así sabemos que es nuestra, si se ha perdido alguna y si ha llegado bien. "
     "A SF7 y 125 kHz tarda unos 82 ms; una por segundo es un 8,2 % del tiempo, por debajo del 10 % habitual en la banda.",
     "Decir que el identificador evita las interferencias: solo sirve para reconocer la trama.",
     f"{G}, «Radio LoRa». {E}, «Radio»."),
    ("MIK-5", "B",
     "¿Cómo se calculan la altitud y la velocidad de descenso?",
     "Con la presión: h = 44.330 · [1 − (p/p₀)^0,1903], donde p₀ es la presión medida en el punto de salida. Ejemplo: p₀ = 1.013 hPa y p = 954 hPa dan h ≈ 503 m. "
     "La velocidad es la derivada de la altura respecto al tiempo (la variación entre medidas). Cerca del suelo la presión baja alrededor de 1 hPa cada 8 m. "
     "Se mide p₀ en la rampa porque cambia con el tiempo atmosférico.",
     "Usar 1.013 hPa siempre: en Madrid el suelo está a 930-950 hPa.",
     f"{G}, «BME280», «De la presión a la altitud»."),
    ("MIK-6", "A",
     "¿Qué hacen el vigilante y el «hombre muerto»?",
     "El vigilante (watchdog) reinicia la placa si el programa se bloquea; los transistores quedan abiertos y no se vuelve a encender el propulsor en ese vuelo. "
     "Tarda 1,5 s, demasiado con el propulsor encendido. Por eso hay un temporizador aparte: si la tarea de control no da señales en 200 ms, apaga los dos transistores y lo bloquea (motivo M_VIGILANTE).",
     "Pensar que con el vigilante basta. Con el propulsor encendido 1,5 s es demasiado.",
     f"{E}, «Cambios de la versión 3», punto 1, y D19."),
    ("MIK-7", "A",
     "¿En qué frecuencia y con qué potencia emitís y qué dicen las normas?",
     "433,5 MHz por defecto, modificable por USB entre 433,175 y 434,665 MHz (R10), pero la frecuencia la asigna la organización (P10). 8 dBm son 6,3 mW; con la ganancia de las antenas se queda por debajo de 10 mW p.r.a. "
     "y la emisión es del 8 % del tiempo, menos del 10 % permitido. El Ra-02 solo funciona de 410 a 525 MHz: si asignasen 868 MHz habría que cambiar de módulo. "
     "El texto vigente del límite legal está pendiente de leer (P11).",
     "Dar el límite legal como confirmado. Mientras no se lea la nota UN-30, se diseña con el más estricto.",
     f"{E}, «Radio», P10 y P11."),
    ("MIK-8", "B",
     "¿Cómo procesáis los datos para ver el efecto del propulsor?",
     "Python en el portátil guarda las tramas en CSV y dibuja las gráficas en directo; después se analiza la tarjeta con analisis.py. "
     "Se separan los tramos encendido y apagado, se restan sus medias, se promedian los ciclos y se calcula el error. Se calibra la corriente con una resistencia conocida (el factor debe salir entre 0,95 y 1,05; si no, hay un fallo que no se tapa con la calibración).",
     "Promediar todos los datos juntos sin separar encendido de apagado.",
     f"{P}, «Calibración». {E}, «Estación de tierra»."),
    ("MIK-9", "A",
     "Todavía no habéis volado ni probado nada en placa. ¿Por qué decís que el software funcionará?",
     "No lo decimos aún. Compilar y pasar los tests en el ordenador no significa que funcione en la placa. Cada módulo se da por bueno solo cuando su prueba (01 a 09) sale bien con el hardware real, "
     "una a una y siempre con el generador desenchufado (conector J2) salvo el programa 09 con el mentor. Además se puede ensayar los estados con el perfil bajo subiendo el CanSat en un edificio alto [PENDIENTE: resultados de cada prueba].",
     "Decir «ya está probado» cuando solo está probado en el ordenador.",
     f"{P}, introducción y «Pruebas módulo a módulo»."),
    ("MIK-10", "A",
     "¿Cómo hablan el ESP32 y los módulos? ¿Por qué dos núcleos?",
     "I2C (dos cables compartidos, cada pieza con su dirección: BME280 0x76, ADS1115 0x48), SPI (más rápida: radio y microSD, con un cable para elegir con quién habla) y UART (GPS). "
     "Con dos núcleos uno puede medir a ritmo constante mientras el otro espera a la tarjeta. Los pines del ESP32 no aguantan 5 V.",
     "Conectar un módulo de 5 V a un pin del ESP32.",
     f"{G}, «Cerebro: ESP32»."),
]

# ---------------------------------------------------------------- Agustin
AGUSTIN = [
    ("AGU-1", "B",
     "Explica cómo funciona el propulsor iónico.",
     "Un hilo muy fino a −6 000 a −8 000 V frente a un anillo de aluminio a masa crea un campo eléctrico tan intenso junto al hilo que ioniza el aire (efecto corona). "
     "Los iones van hacia el anillo y, por el camino, chocan con moléculas neutras y las arrastran: es el viento iónico. El aire sale hacia abajo y el propulsor recibe una fuerza hacia arriba (tercera ley de Newton).",
     "Decir que «el hilo atrae el aire». Son los iones, al chocar, quienes arrastran las moléculas neutras.",
     f"{G}, «Propulsor iónico: la idea»."),
    ("AGU-2", "B",
     "Demuestra con unidades que T = I·d/μ da newtons.",
     "I en A, d en m, μ en m²/(V·s): A·m / (m²/(V·s)) = A·V·s/m = (W·s)/m = J/m = N. "
     "Con I = 20 µA, d = 0,012 m y μ = 2·10⁻⁴ m²/(V·s) sale 1,2 mN (est.), que equivale al peso de 0,12 g (0,0012 N / 9,81 m/s²).",
     "Dejar el resultado en mN sin convertir a gramos o al revés, o mezclar mm con m.",
     f"{G}, «Cuánta fuerza es»."),
    ("AGU-3", "B",
     "¿Por qué debería bajar T/I cuando baja la densidad? ¿Qué pasa si baja un 5 %?",
     "Con menos moléculas, los iones recorren más camino entre choques y se mueven con más facilidad: μ aumenta en proporción inversa a la densidad. Como T/I = d/μ, baja en la misma proporción. "
     "Si la densidad baja un 5 %, T/I debería bajar alrededor de un 5 %. Es la predicción que se compara con la medida.",
     "Responder que T/I sube, o dar la hipótesis para T en vez de para T/I.",
     f"{G}, «La hipótesis». {G}, pregunta 3 de «Propulsor»."),
    ("AGU-4", "B",
     "¿Por qué el hilo es de 0,05 mm y el anillo es redondeado?",
     "Cuanto más fino es un conductor, más intenso es el campo a su alrededor. Con 0,1 mm la corona empezaría hacia 6 kV (est.) y quizá no arrancase con nuestro generador. "
     "En el anillo, una arista concentraría el campo y favorecería las chispas, por eso es un tubo liso y sin aristas.",
     "Decir que el hilo es fino «para que pese menos».",
     f"{E}, tabla «Propulsor». {G}, pregunta 1 de «Propulsor»."),
    ("AGU-5", "B",
     "¿Por qué medís la tensión y no solo la corriente? ¿Cómo la medís?",
     "Un 1 % menos de tensión baja la corriente un 4 % (est.), y eso se confundiría con el efecto de la densidad (un 1 % de densidad cambia la corriente un 2-3 %). "
     "La medida se hace con un divisor de 2 GΩ y 100 kΩ: a 8.000 V circulan 4 µA y en la resistencia de 100 kΩ quedan 0,4 V. Sin sonda de alta tensión no se puede calibrar: la tensión se da con ±1,5 %.",
     "Medir la alta tensión con un polímetro normal: no está preparado y es peligroso.",
     f"{E}, «Medida de la corriente y la tensión» y D3."),
    ("AGU-6", "B",
     "¿Cómo mediréis un empuje de 0,12 g? ¿Por qué hace falta una balanza de 0,001 g?",
     "Se pesa solo la cabeza del propulsor (anillo, hilo y soporte) sobre un soporte aislante alto, para que el chorro no empuje el plato, y se protege la balanza del aire. "
     "Se alterna 10 s apagado, 10 s encendido y 10 s apagado, cinco veces: el empuje es la diferencia entre medias (mN = gramos · 9,807). "
     "La hipótesis predice un cambio de un 9-10 % de 0,12 g, es decir, unos 0,012 g: con 0,01 g sería un solo paso de la pantalla. Con 0,001 g son unos 12 pasos. [PENDIENTE: conseguir la balanza].",
     "Usar la balanza del CanSat entero (500 g con 0,1 g): no ve ni un empuje de 0,12 g.",
     f"{P}, «Calibración del empuje». Lista de la compra, «Antes de comprar»."),
    ("AGU-7", "B",
     "¿Cómo es el ensayo en la campana de vacío y por qué no se parte de 1.013 hPa?",
     "Se baja la presión por escalones desde la presión del día (930-950 hPa en Madrid) hasta unos 800 hPa, y en cada escalón se hace `pulso 10` tres veces. La densidad es ρ = p / (287·T): "
     "con la temperatura casi igual, baja lo mismo que la presión, un 14-16 %, más que en un vuelo de 1.000 m (9,0-9,6 %). "
     "No se parte de 1.013 hPa porque es la presión a nivel del mar y no se puede reproducir sin compresor. A baja presión salta la chispa con más facilidad: si salta, no se baja más. "
     "Antes hay que confirmar que el instituto tiene campana y que caben el propulsor y la electrónica [PENDIENTE].",
     "Usar 1.013-860 hPa, que aparece todavía en la lista de tareas y en la guía de componentes. Manda la especificación.",
     f"{E}, P6 y D22. {P}, «P6».")
    ,
    ("AGU-8", "B",
     "¿Cómo medís el efecto del viento y del conducto?",
     "Con un ventilador a 9 m/s (la velocidad de descenso, medida con anemómetro), sin conducto y con conducto, con el aire de frente y de lado, comparando la corriente (P5, fecha límite 28-02-2027). "
     "Así sabemos si el viento de la caída cambia la medida en vuelo y si el conducto lo evita. Es la comprobación que apoya la estimación del empuje en vuelo.",
     "Suponer que el conducto elimina el viento sin comprobarlo.",
     f"{P}, «P5. Viento y conducto»."),
    ("AGU-9", "A",
     "¿Qué se hace antes y después de cada encendido en el taller?",
     "Antes: mentor presente, tapón quitado, revisar cables y distancias, conectar la varilla de descarga a masa, comprobar el «cero», todos a más de 30 cm y escribir MENTOR PRESENTE; solo entonces se pone el tapón. "
     "Después: quitar el tapón, esperar 30 s (el divisor de 2 GΩ descarga el generador poco a poco) y tocar con la varilla primero el anillo y luego el hilo. "
     "Nadie con marcapasos en la sala, lugar ventilado por el ozono, gafas de seguridad y nada inflamable cerca.",
     "Tocar el hilo sin descargarlo porque «ya está apagado». Los condensadores pueden guardar carga.",
     f"{P}, «Seguridad de alta tensión»."),
    ("AGU-10", "B",
     "¿Cómo decidís la separación entre hilo y anillo?",
     "En la prueba P3: se empieza en 12 mm, se acerca el anillo 1 mm cada vez hasta que salta la chispa (el programa se apaga solo), y la separación definitiva es esa distancia más un 25 %. "
     "Si el resultado pasa de 12 mm, hay que imprimir otra base, con el anillo a 6 mm, para mantener 20 mm libres sobre el hilo.",
     "Fijar la separación mirando las fórmulas, sin probar la chispa con el generador real.",
     f"{P}, «P3». {E}, P3."),
]

# ---------------------------------------------------------------- Pablo
PABLO = [
    ("PAB-1", "A",
     "¿Cuál es la misión primaria y con qué la cumplís?",
     "Medir temperatura y presión durante el ascenso y el descenso, enviarlas por radio al menos una vez por segundo y guardar una copia. Con el BME280 (también mide humedad), "
     "la radio LoRa Ra-02 a 433 MHz y la microSD. De la presión se calcula la altitud y, derivando, la velocidad de descenso. La recibimos con una estación de tierra y una antena Yagi.",
     "Confundir la misión primaria con la secundaria: la primaria es obligatoria y no depende del propulsor.",
     "Bases, apartado 3. PDR, apartado 3.2. " + G + ", «Sensores y datos»."),
    ("PAB-2", "A",
     "¿Cómo sabréis que el BME280 mide bien?",
     "Se comparará con un termómetro y con la presión de una estación meteorológica (tarea del 15 de enero), y se anotará la diferencia [PENDIENTE: resultado]. "
     "Debe estar en contacto con el aire de fuera y lejos del ESP32, que se calienta. Hay que comprobar que es un BME280 y no un BMP280, que no mide humedad. "
     "La presión no se calibra: la altura se calcula respecto a la presión del suelo, así que un error fijo se cancela.",
     "Fiarse de un sensor sin compararlo con otro instrumento.",
     f"{G}, «BME280». Lista de tareas, «Enero». {P}, «Presión»."),
    ("PAB-3", "B",
     "Calcula la densidad del aire en Madrid un día con 940 hPa y 20 °C.",
     "ρ = p / (287 · T), con p en pascales y T en kelvin: p = 94.000 Pa y T = 293,15 K, así que ρ = 94.000 / (287 · 293,15) ≈ 1,12 kg/m³. "
     "Es menos que los 1,22 kg/m³ de 1.013 hPa y 15 °C, porque Madrid está a unos 650 m de altitud. Es aire seco: la humedad da una corrección pequeña.",
     "Poner la temperatura en °C o la presión en hPa en la fórmula.",
     f"{G}, «De la presión a la densidad»."),
    ("PAB-4", "C",
     "¿Cuánto cuesta lo que vuela y qué parte es estimada?",
     "395,84 € según la lista de materiales (precios de tienda del 23 y el 24-12-2026, sin envíos), frente al máximo de 500 € (R14). Una parte son precios estimados, marcados «est.». "
     "Lo que ya tenemos y vuela cuenta con su precio de mercado (la placa ESP32, 7,42 €). La balanza, la estación de tierra y el taller no cuentan para R14.",
     "Decir «sobran 104 €» sin avisar de que los envíos no están incluidos y que algunos precios son estimados.",
     "hardware/lista-de-materiales.md. " + E + ", R14."),
    ("PAB-5", "C",
     "En el PDR presupuestasteis 155 €. ¿Por qué ahora son 395,84 € y 548,26 €?",
     "Porque el PDR usaba precios aproximados y ahora son los de tienda, y porque varias piezas se venden en paquetes mayores de lo que se usa: tornillería de 280 piezas, celdas de 2 en 2, 14 telas, 50 giratorios, bolsa de 5 placas de protección. "
     "Además hay piezas nuevas (resistencias de alta tensión, ADS1115, elevadores, las dos PCB, cinta de cobre) y la estación de tierra. 395,84 € es lo que vuela; 548,26 € es lo que hay que comprar sin la balanza y sin envíos.",
     "Quitar importancia a la diferencia. El jurado valora que sepamos explicar cómo hemos gestionado el presupuesto.",
     "PDR, apartado 4.4. " + E + ", «Cambios de la versión 3», punto 10. Lista de la compra."),
    ("PAB-6", "A",
     "¿Cuánto dura la batería y cómo lo comprobáis?",
     "El consumo previsto es 0,21 A (est.). Una 18650 de 3 Ah da 3 Ah / 0,21 A ≈ 14 h; contando con margen, unas 13 h. Las bases piden 4 h (R4) y que la batería sea fácil de cambiar. "
     "Se comprobará con 4 h encendido, apuntando la tensión cada 30 min (5 de marzo) [PENDIENTE: resultado].",
     "Dar las 13 h como medidas. Es un cálculo con datos de hojas de datos y de vendedores.",
     "docs/consumo.md. " + G + ", «Alimentación»."),
    ("PAB-7", "C",
     "¿Qué documentos hay que entregar y cuándo?",
     "PDR: entregado (límite 18-12-2026). CDR: informe técnico de 20 páginas como máximo, con misiones, diseño, estación de tierra, evidencias de requisitos, pruebas y resultados, operaciones, presupuesto actualizado, reparto del trabajo, difusión, financiación y respuesta a las recomendaciones del PDR. "
     "La fecha la fija la comunidad [PENDIENTE: fecha del CDR de Madrid]. PLR: solo los equipos que pasan a la fase nacional (Granada, 12-13 de mayo de 2027), antes del 30-04-2027 a las 23:59.",
     "Creer que el PLR lo entregan todos los equipos.",
     "Bases, apartado 6. Lista de tareas, «Fechas del proyecto»."),
    ("PAB-8", "C",
     "¿Qué evidencias guardáis de que cumplís los requisitos?",
     "Una por requisito: foto con calibre o plantilla (tamaño), foto en la báscula (masa), ficha de la batería y respuesta sobre la alta tensión (R3), registro y vídeo del cambio de batería (R4), foto y vídeo de los dos interruptores (R5, R11), "
     "vídeo con los 5,1 kg (R7), vídeo y cálculo de la caída (R8), informe del ensayo de 20 g (R9), captura con dos frecuencias y el identificador (R10 y R12) y hoja de gastos (R14).",
     "Decir «lo comprobaremos» sin saber qué evidencia se guarda.",
     "Lista de tareas, «Pruebas que hay que guardar para la inspección»."),
    ("PAB-9", "C",
     "¿Cómo organizáis el trabajo y qué hacéis si algo se retrasa?",
     "Lista de tareas con responsable, fecha y «terminada cuando», reunión corta cada semana para revisarla y diario de pruebas (fecha, qué se probó, resultado, foto y qué cambiamos), escrito el mismo día. "
     "Hay un plan de cambios: sin permiso de alta tensión se vuela sin tapón; si el ionizador no sirve se cambia de módulo; si pesa más de 350 g se aligera la estructura. "
     "[PENDIENTE: actualizar con los retrasos reales].",
     "Decir que no hay un plan para los retrasos.",
     "Lista de tareas, «Todo el curso» y «Qué puede cambiar el plan». Bases, 8.2 C."),
]

# ---------------------------------------------------------------- Jaime
JAIME = [
    ("JAI-1", "D",
     "¿Qué valora el jurado en difusión y financiación?",
     "Es el 10 % de la nota. En difusión, la calidad y el alcance de las acciones (redes, web, medios, actividades en el centro, presentaciones, talleres). "
     "En financiación, la iniciativa, la planificación y la estrategia para identificar necesidades, hacer y gestionar un presupuesto y buscar recursos. "
     "El dinero conseguido no puntúa por sí mismo.",
     "Presumir de cuánto dinero se ha conseguido como si diera puntos.",
     "Bases, 8.2 D."),
    ("JAI-2", "D",
     "¿Qué acciones de difusión tenéis previstas y cuáles habéis hecho?",
     "Previstas: Instagram con un vídeo corto cada semana, charla a 1.º y 2.º de ESO con un experimento, noticia en la web del instituto y petición de apoyo a la AMPA y a empresas. "
     "Hechas: [PENDIENTE: lista real con fecha, canal y enlace; hoy no hay ninguna publicada].",
     "Contar como hechas acciones que son solo planes.",
     "PDR, apartado 4.5. Lista de tareas, «Todo el curso». documentos/difusion/."),
    ("JAI-3", "D",
     "¿Qué pedís a la AMPA, por qué esa cantidad y qué ofrecéis a cambio?",
     "Hay que comprar material por 548,26 € sin envíos ni balanza (388,42 € vuelan en el CanSat; el resto es estación de tierra, taller y repuestos). "
     "Pedimos una aportación para ese presupuesto [PENDIENTE: importe que decide el equipo]. A cambio ofrecemos el logo en el CanSat, en el informe y en las redes (como dijo el PDR), "
     "información de los avances y una charla para las familias [PENDIENTE: confirmar que la AMPA lo quiere].",
     "Pedir una cifra sin poder justificarla con el presupuesto real.",
     "Lista de la compra, «Resumen». documentos/difusion/carta-patrocinio-ampa.md."),
    ("JAI-4", "D",
     "¿Cómo demostráis el alcance de lo que hacéis?",
     "Guardamos datos con fecha: alcance, visualizaciones, guardados y compartidos de cada vídeo (capturas de las estadísticas de Instagram), asistentes y cursos de la charla, resultados de una encuesta corta antes y después, "
     "enlace a la noticia de la web y copias de las respuestas de entidades contactadas. Todo va a una hoja de registro para el CDR.",
     "Enseñar capturas sin fecha o sin explicar qué mide cada cifra.",
     "documentos/difusion/plan-instagram.md, «Datos que guardar para el CDR»."),
    ("JAI-5", "D",
     "¿Por qué el experimento de la charla de ESO no usa alta tensión?",
     "Porque el público es de 12-14 años y la alta tensión solo se maneja con el mentor presente y en el taller. El experimento es la caída con paracaídas de distintos tamaños: barato, seguro y relacionado con el CanSat. "
     "Se ve que a más área el aire frena más y la caída es más lenta, que es lo que dimensiona nuestro paracaídas. El propulsor se explica con dibujos y sin encenderlo.",
     "Querer enseñar el propulsor encendido en el aula.",
     "documentos/difusion/charla-eso.pptx (notas del ponente)."),
    ("JAI-6", "D",
     "¿Qué permiso hace falta para publicar fotos y vídeos del equipo y de otros alumnos?",
     "Si sale alguien menor de 18 años, hace falta autorización de su familia o tutores para publicar su imagen, y el visto bueno del centro. Con los alumnos de ESO de la charla, lo más seguro es no mostrar sus caras. "
     "Los miembros del equipo cursan 1.º de Bachillerato: pueden ser menores. [PENDIENTE: modelo de autorización del centro y quién lo recoge].",
     "Publicar primero y pedir permiso después.",
     "documentos/difusion/plan-instagram.md, «Permiso de imagen»."),
    ("JAI-7", "B",
     "¿Cómo contáis en redes algo que todavía no ha salido o no se ha medido?",
     "Sin inventar. Distinguimos medido, calculado y supuesto, y no damos como resultado lo que es estimación. Los vídeos con resultados llevan el dato solo cuando está medido; antes se publica el proceso. "
     "No decimos que el propulsor frene el CanSat, porque no lo hace.",
     "Publicar una predicción como si fuera un resultado.",
     "documentos/difusion/plan-instagram.md. " + E + ", «Resumen»."),
    ("JAI-8", "C",
     "¿Qué vídeos y fotos grabáis y para qué los usáis además de las redes?",
     "Las pruebas de requisitos (5,1 kg colgados, interruptores, cambio de batería, caída), el montaje y los ensayos. Sirven como evidencia para la inspección y el CDR, que admite enlaces a vídeos breves. "
     "El diario de pruebas recoge fecha, qué se probó y el resultado. Nada de alta tensión se graba sin el mentor presente.",
     "Grabar sin guardar los originales con fecha: luego no sirven como evidencia.",
     "Bases, 6.2. Lista de tareas, «Pruebas que hay que guardar»."),
    ("JAI-9", "D",
     "Si nadie patrocina, ¿qué pasa con el proyecto?",
     "Lo que vuela cuesta 395,84 € y el límite es 500 €. La balanza de 0,001 g (390 € en la lista) se puede pedir prestada en el laboratorio, y el cargador y la báscula quizá ya existan en el centro. "
     "La estrategia es una lista de entidades a las que pedir apoyo, con fechas y seguimiento, y alternativas (material prestado). El patrocinio no puntúa por sí mismo, pero sí la iniciativa y la planificación.",
     "Decir «sin patrocinio no podemos hacerlo» o no tener alternativa.",
     "Lista de la compra, «Antes de comprar: preguntar en el instituto». Bases, 8.2 D."),
    ("JAI-10", "C",
     "Explícaselo en 30 segundos a un alumno de 1.º de ESO.",
     "«Es una lata de refresco con electrónica que cae con paracaídas y manda por radio la temperatura y la presión. Además lleva un motor sin piezas que mueve el aire con electricidad: "
     "queremos saber si funciona peor cuando hay menos aire, como a más altura. Es tan flojo que no frena la caída: lo medimos con una balanza muy sensible.»",
     "Usar palabras técnicas sin explicarlas, o prometer que «vuela».",
     "documentos/difusion/charla-eso.pptx."),
]

MIEMBROS = [
    ("Ricardo Junquera", "diseño 3D e integración", RICARDO),
    ("Jorge Lozano", "paracaídas y apoyo en 3D", JORGE),
    ("Mikel Piñón", "software y datos", MIKEL),
    ("Agustín Ramos", "física del propulsor", AGUSTIN),
    ("Pablo Esteban", "misión primaria, presupuesto y documentación", PABLO),
    ("Jaime Cebrián", "difusión, patrocinio y vídeo", JAIME),
]
