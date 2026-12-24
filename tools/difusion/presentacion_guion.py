# -*- coding: utf-8 -*-
"""Guion de la presentacion ante el jurado: texto, tiempos y documentos/guion-presentacion.md.

Uso: python tools/difusion/presentacion_guion.py
De aqui salen el .md y las notas del .pptx (presentacion_jurado.py). Si cambia una frase, se cambia aqui.

Cada parrafo es (marca, texto): "=" se dice siempre; "x" se quita en la version de 5 minutos.
Una lista de (etiqueta, texto) son versiones alternativas: se dice solo una. Cuenta la mas larga.
"""
import re
from collections import OrderedDict
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
RITMO = 2.3        # palabras por segundo
CAMBIO = 4         # s al pasar la palabra a otra persona
AVANCE = 2         # s al pasar de diapositiva sin cambiar de persona
BASES = "https://esero.es/wp-content/uploads/2026/09/bases-del-desafio-cansat-2026-2027.pdf"
SIMULACRO = "https://docs.google.com/document/d/1kX4swbGEGeTE_Lsk_QujaeoJbe9SFQgbvpLyyqMIRag/edit"
REPO = "https://github.com/ricardomodelarte-prog/CanSat/blob/master/"

SI, NO, AUN = "Si sale bien", "Si sale mal", "Si aún no está hecho"

D = [
    dict(t="¿Funciona igual un propulsor iónico cuando hay menos aire?", q="Jaime",
         ve="La pregunta y el nombre del equipo.",
         s="Nada. Mira al jurado y deja un segundo de silencio después de la pregunta.",
         p=[("=", "Buenos días. Somos Newton_CanSat, seis alumnos de primero de Bachillerato del Isaac Newton, en Madrid."),
            ("=", "Venimos con una pregunta: ¿un motor que empuja el aire funciona igual cuando hay menos aire?"),
            ("x", "Parece fácil. Menos aire, menos empuje, ¿no? Pues no basta con decirlo. Hay que medirlo. Y nosotros queremos hacerlo con algo que cabe en una lata."),
            ("x", "Yo soy Jaime y llevo la difusión. Vamos a hablar los seis, cada uno de su parte.")],
         f="Pablo, ¿qué hace nuestra lata?"),
    dict(t="Una caída, dos misiones", q="Pablo",
         ve="El CanSat cayendo y las dos misiones.",
         s="El dibujo del CanSat; después, la tarjeta de cada misión.",
         p=[("=", "El CanSat baja en paracaídas a unos nueve metros por segundo. En esa caída hace dos trabajos."),
            ("=", "El primero es la misión primaria: medir la temperatura y la presión, y mandarlas por radio cada segundo."),
            ("x", "Con la presión sacamos la altura. Cuanto más arriba estás, menos aire tienes encima. Por eso medimos la presión del suelo justo antes de volar: es nuestro cero."),
            ("=", "El segundo es la misión secundaria: encender y apagar un propulsor iónico mientras cae, y ver qué le pasa."),
            ("x", "Si falla la segunda, la primera sigue. Las separamos a propósito.")],
         f="Agustín, ¿cómo empuja algo que no tiene hélices?"),
    dict(t="Empuja el aire sin piezas móviles", q="Agustín",
         ve="El propulsor en 3D: hilo arriba, anillo abajo.",
         s="Primero el soporte verde, donde va el hilo. Luego el anillo de aluminio. Baja la mano del hilo al anillo.",
         p=[("=", "Aquí no gira nada. Arriba va un hilo tan fino como un pelo, a miles de voltios. Debajo, un anillo de aluminio."),
            ("=", "El hilo carga el aire que tiene al lado. Esas partículas cargadas, los iones, van hacia el anillo y empujan el aire por el camino."),
            ("x", "El aire baja y el propulsor recibe un empuje hacia arriba. Es la tercera ley de Newton."),
            ("x", "¿Cuánto empuja? Calculamos entre uno y dos milinewtons, el peso de una o dos décimas de gramo. No frena la caída.")],
         f=None),
    dict(t="Hipótesis: T/I baja igual que la densidad", q="Agustín",
         ve="Barras con la bajada que predice el cálculo. Pone «Cálculo, no resultado».",
         s="La barra de 1.000 m y la de la campana. Di que T/I es el empuje por cada unidad de corriente y que las barras son cálculos.",
         p=[("=", "Nuestra hipótesis: con menos densidad, los iones chocan menos y avanzan mejor. Entonces, con la misma corriente, empujan menos. Y debería bajar en la misma proporción que la densidad."),
            ("x", "Desde mil metros esperamos un nueve o diez por ciento menos. En la campana de vacío, entre un catorce y un dieciséis. Son cálculos, no medidas."),
            ("x", "En vuelo el empuje es más de mil veces menor que el peso: ahí no se puede medir."),
            ("=", "La hipótesis se comprueba en tierra, con una balanza y una campana de vacío.")],
         f="Ricardo, ¿y todo esto cabe en una lata?"),
    dict(t="Todo dentro de una lata", q="Ricardo",
         ve="El corte del CanSat en 3D, con el nombre de las piezas.",
         s="De abajo arriba: conducto verde, placa amarilla, batería rosa y las dos placas de circuitos.",
         p=[("=", "Cabe, pero muy justo. El límite es sesenta y seis milímetros de ancho y ciento quince de alto."),
            ("=", "Abajo va el propulsor, dentro de un conducto para que el viento de la caída le moleste menos. Encima va la electrónica: la batería de pie, la caja de alta tensión y dos placas de circuitos."),
            ("x", "La radio va en una placa y el convertidor de doce voltios en la otra, para que no le meta ruido."),
            ("x", "En masa también vamos justos: calculamos unos trescientos veintidós gramos, y cambiará cuando pesemos. El máximo son trescientos cincuenta.")],
         f=None),
    dict(t="El problema: las placas no cabían", q="Ricardo",
         ve="El CanSat por fuera, con piezas que atraviesan la pared. A la derecha, 57 mm frente a 55 mm.",
         s="Las piezas que salen por la pared: F1, Q1 y Q2. Después, los números 57 y 55.",
         p=[("=", "Y aquí viene nuestro mayor problema: las placas no cabían."),
            ("=", "Medían cincuenta y siete milímetros y en su sitio solo hay cincuenta y cinco. Probamos a acercarlas al centro. Entonces chocaban con la caja de alta tensión."),
            ("x", "Lo que veis atravesando la pared no es un fallo del dibujo. Es que no cabía. Lo vimos en el modelo, antes de imprimir y de soldar."),
            ("=", "Así que cambiamos de idea: dos placas de circuito hechas a medida, de cincuenta coma ocho milímetros."),
            ("x", [(SI, "Con las piezas reales, la nueva colocación cabe."),
                   (NO, "Con las piezas reales aún choca [PENDIENTE: qué pieza], y lo hemos arreglado con [PENDIENTE: qué cambio]."),
                   (AUN, "En el modelo ya no choca nada. Falta fabricar las placas y medir las piezas reales.")])],
         f="Jorge se encarga de que llegue entero al suelo."),
    dict(t="El paracaídas: que baje a 9 m/s", q="Jorge",
         ve="Un paracaídas con dos flechas iguales: el freno del aire y el peso.",
         s="Las dos flechas, una con cada mano. Después, el diámetro.",
         p=[("=", "Cuanto más rápido cae, más lo frena el aire. Llega un momento en que el freno iguala al peso, y la velocidad ya no cambia."),
            ("=", "Queremos que sea de unos nueve metros por segundo. Nos sale un paracaídas de treinta y dos coma seis centímetros, ya cosido."),
            ("x", "¿Por qué nueve? Porque las bases recomiendan entre ocho y doce."),
            ("x", "En la cuenta hay un número supuesto: cuánto frena esa tela. Por eso planeamos diez caídas grabadas en vídeo."),
            ("x", [(SI, "En las pruebas bajó a [PENDIENTE: velocidad] metros por segundo. Está en el margen, así que el cálculo servía."),
                   (NO, "En las pruebas bajó a [PENDIENTE: velocidad] metros por segundo, fuera del margen. El supuesto no era bueno y corregimos el tamaño."),
                   (AUN, "Esas caídas aún no están hechas, así que los nueve metros por segundo son un cálculo.")])],
         f=None),
    dict(t="El punto débil era la tapa", q="Jorge",
         ve="Barras: cuánto aguantaba la tapa, cuánto aguantan las varillas y nuestro objetivo.",
         s="La barra naranja de 1,5 y después la de 5,4.",
         p=[("=", "La unión del paracaídas tiene que aguantar cincuenta newtons, como colgarle cinco kilos."),
            ("=", "Calculamos pieza por pieza y el punto débil era la tapa de arriba: se doblaba junto al enganche. Solo aguantaba una vez y media lo que le pedimos, y queríamos cuatro."),
            ("x", "Por eso el tirón ya no pasa por el plástico: va a dos tuercas de ojo y a dos varillas de acero. El cálculo da cinco coma cuatro."),
            ("x", [(SI, "Después colgamos cinco coma un kilos durante un minuto, tres veces, y aguantó."),
                   (NO, "Colgamos cinco coma un kilos y se rompió por [PENDIENTE: dónde]. Reforzamos esa zona y repetimos la prueba."),
                   (AUN, "Falta la prueba de verdad: colgarle cinco coma un kilos.")])],
         f="Mikel, ¿cómo sabe el CanSat que está cayendo?"),
    dict(t="El programa sabe en qué fase está", q="Mikel",
         ve="Las cuatro fases en fila. Solo «Descenso» está en naranja.",
         s="Las fases de izquierda a derecha y párate en «Descenso».",
         p=[("=", "Lo sabe por la presión."),
            ("x", "Si la presión baja, estamos subiendo. Si sube rápido, estamos cayendo. Para no confundirse, espera a que la caída dure un segundo."),
            ("=", "Hay cuatro fases: espera, ascenso, descenso y aterrizado. El propulsor solo puede funcionar en el descenso."),
            ("x", "Y no nos fiamos solo del programa. Hay un tapón que se pone a mano: sin él, al generador no le llega corriente. Por radio podemos apagar el propulsor, pero nunca encenderlo."),
            ("=", "Los datos van por dos caminos: un resumen por radio cada segundo y cincuenta medidas por segundo en una tarjeta."),
            ("x", "Si falla la radio, queda la tarjeta. Y cada mensaje lleva nuestro identificador y un número de orden, así sabemos si se ha perdido alguno."),
            ("x", "En el ordenador, el programa pasa todas sus pruebas. Eso nos dice que la lógica está bien. Que funcione en la placa hay que probarlo aparte.")],
         f=None),
    dict(t="Resultados del vuelo", q="Mikel",
         ve="Hueco para dos gráficas: altura y tiempo; temperatura y altura.",
         s="Los ejes primero y la línea después. Si están vacías, dilo tú antes de que lo pregunten.",
         p=[("=", [(SI, "Esto es lo que midió nuestro CanSat. Aquí, la altura. Aquí, la temperatura. Llegó por radio el [PENDIENTE: porcentaje] de los datos, bajó a [PENDIENTE: velocidad] metros por segundo y lo recuperamos entero."),
                   (NO, "El vuelo no salió como esperábamos. Falló [PENDIENTE: qué], y lo sabemos por [PENDIENTE: qué dato]. De la tarjeta salvamos [PENDIENTE: qué datos]. La próxima vez cambiaríamos [PENDIENTE: mejora]."),
                   (AUN, "Todavía no hemos volado. Las gráficas están vacías a propósito: no vamos a poner una predicción como si fuera un dato. El programa que las dibuja sí está probado, pero con datos simulados.")])],
         f="Agustín, ¿qué ha pasado con la hipótesis?"),
    dict(t="¿Se cumple la hipótesis?", q="Agustín",
         ve="Hueco para la gráfica del empuje por corriente frente a la densidad, y cómo decidimos.",
         s="La recta que esperábamos; después, los puntos medidos y sus barras de error.",
         p=[("=", [(SI, "En la campana, la densidad bajó un [PENDIENTE: dato] por ciento y el empuje por corriente, un [PENDIENTE: dato]. Los puntos siguen la recta dentro del error. Los datos son compatibles con la hipótesis. No la demuestran para siempre, pero la apoyan."),
                   (NO, "En la campana, la densidad bajó un [PENDIENTE: dato] por ciento y el empuje por corriente cambió un [PENDIENTE: dato]. Los puntos no siguen la recta, ni contando el error. Nuestra hipótesis no se cumple. Pensamos que puede ser por [PENDIENTE: causa]."),
                   (AUN, "Este ensayo aún no está hecho. Si los puntos siguen la recta, la hipótesis aguanta. Si no, la descartamos y buscamos por qué. Lo decidimos antes de medir, para no hacernos trampas.")])],
         f="Pablo, ¿y cuánto cuesta responder a esto?"),
    dict(t="Lo que vuela cuesta 395,84 €", q="Pablo",
         ve="El precio y una barra hasta el límite de 500 €.",
         s="La parte naranja de la barra y el hueco que queda hasta 500.",
         p=[("=", "Lo que vuela cuesta trescientos noventa y cinco euros con ochenta y cuatro. El límite son quinientos."),
            ("x", "En el primer informe pusimos ciento cincuenta y cinco. Nos quedamos cortos: faltaban piezas, y muchas se venden en paquetes. Usamos un puñado de tornillos y la caja trae doscientos ochenta."),
            ("x", "Lo más caro ni siquiera vuela. Es la balanza para medir el empuje: trescientos noventa euros. Así que lo primero es pedirla prestada."),
            ("x", "Para organizarnos, cada tarea tiene un responsable y una forma clara de saber si está terminada."),
            ("x", "Y tenemos plan B: sin permiso para la alta tensión, volamos con el propulsor desconectado y lo estudiamos en tierra.")],
         f="Jaime, cierras tú."),
    dict(t="Un cálculo no es un resultado hasta que se mide", q="Jaime",
         ve="La frase del título, los seis nombres y «¿Preguntas?».",
         s="A los compañeros al decir sus nombres. Los seis dais un paso al frente.",
         p=[("x", "Hacer un experimento y no contarlo es dejarlo a medias. Por eso hemos preparado una charla para la ESO, con paracaídas hechos de bolsas de basura, y un plan de vídeos cortos para Instagram."),
            ("x", [("Si ya está hecho", "Ya hemos hecho [PENDIENTE: qué y cuándo] y hemos llegado a [PENDIENTE: número] personas."),
                   (AUN, "De momento está preparado, no hecho. Empezamos con [PENDIENTE: acción y fecha].")]),
            ("=", "¿Qué nos llevamos nosotros?"),
            ("x", "Que una pregunta pequeña da muchísimo trabajo. Que es mejor discutir con el modelo en la pantalla que con la lata ya montada."),
            ("x", "Que decir «no lo sabemos todavía» también es hacer ciencia."),
            ("x", "Que un error en el ordenador sale mucho más barato que en el aire."),
            ("=", "Que un cálculo no es un resultado hasta que se mide."),
            ("=", "Somos Pablo, Agustín, Ricardo, Jorge, Mikel y Jaime. Muchas gracias. ¿Qué nos queréis preguntar?")],
         f=None),
]


def palabras(t):
    """Cada [PENDIENTE: ...] cuenta como dos palabras: el dato que ira ahi."""
    t = re.sub(r"\[PENDIENTE:[^\]]*\]", " dato dato ", t)
    return len(re.findall(r"[\wáéíóúüñÁÉÍÓÚÜÑ]+", t))


def n_palabras(d, corta=False):
    n = palabras(d["f"]) if d["f"] else 0
    for m, t in d["p"]:
        if corta and m == "x":
            continue
        n += palabras(t) if isinstance(t, str) else max(palabras(v) for _, v in t)
    return n


def seg(d, corta=False):
    return round(n_palabras(d, corta) / RITMO)


def pausas():
    return sum(CAMBIO if a["q"] != b["q"] else AVANCE for a, b in zip(D, D[1:]))


def por_persona(corta=False):
    r = OrderedDict()
    for d in D:
        r[d["q"]] = r.get(d["q"], 0) + seg(d, corta)
    return r


def total(corta=False):
    return sum(seg(d, corta) for d in D) + pausas()


def mmss(s):
    return "%d:%02d" % divmod(s, 60)


def parrafos(d):
    """Lineas de texto plano para las notas del .pptx."""
    for m, t in d["p"]:
        c = "[QUITAR EN 5 MIN] " if m == "x" else ""
        if isinstance(t, str):
            yield c + t
        else:
            yield c + "ELEGID UNA VERSIÓN:"
            for e, v in t:
                yield f"   · {e}: {v}"


def md():
    L = []
    a = L.append
    pt, pc = por_persona(), por_persona(True)
    a("# CanSat: guion de la presentación\n")
    a("Equipo Newton_CanSat · IES Isaac Newton (Madrid) · CanSat Spain 2026-2027 · Borrador del 24 de diciembre de 2026\n")
    a(f"> **Esto es un borrador hecho con ayuda de una IA.** Cada uno tiene que pasar su parte a sus palabras: el jurado valora que lo hayáis hecho y lo entendáis vosotros. Si una frase cuenta algo que no habéis hecho, cambiadla. Va con [`presentacion-cansat.pptx`]({REPO}documentos/presentacion-cansat.pptx), que lleva este guion en las notas.\n")
    a("## 1. Qué piden las bases\n")
    a(f"Leído en las [bases 2026-2027]({BASES}), apartados 5.3, 5.4, 8 y 9.\n")
    a("| Pregunta | Qué dicen |\n|---|---|")
    a("| ¿Cuánto dura? | **No lo dicen.** Los 10 minutos de este guion son un supuesto nuestro. [PENDIENTE: duración oficial; Pablo y el mentor; preguntar a la organización] |")
    a("| ¿En qué idioma? | No lo dicen. Suponemos castellano |")
    a("| ¿Cuándo es? | En la fase autonómica: tras el lanzamiento o, si no lo hay, como defensa del proyecto y de la CDR. En la final (Granada, 13 de mayo de 2027), después del vuelo. Si Madrid no organiza fase propia, la selección es en línea |")
    a("| ¿Quién habla? | No obligan a que hablen todos, pero piden participación «activa y equilibrada». Aquí hablan los seis |")
    a("| ¿Quién responde? | Vosotros. El mentor puede estar, pero no responde salvo que se lo pidan |")
    a("| ¿Qué se cuenta? | El trabajo, los resultados y las conclusiones. Si algo falló: causas y mejoras |")
    a("| ¿Qué puntúa? | Técnica 35 %, ciencia 30 %, competencias profesionales 25 % (aquí entra la defensa) y difusión y financiación 10 % |\n")
    a("## 2. Orden, persona y tiempo\n")
    a(f"Contamos {str(RITMO).replace('.', ',')} palabras por segundo, {CAMBIO} s para cambiar de persona y {AVANCE} s para cambiar de diapositiva. Donde hay varias versiones cuenta la más larga.\n")
    a("| N.º | Diapositiva | Habla | 10 min | 5 min |\n|---:|---|---|---:|---:|")
    for i, d in enumerate(D, 1):
        a(f"| {i} | {d['t']} | {d['q']} | {seg(d)} s | {seg(d, True)} s |")
    a(f"| | Cambios de persona y de diapositiva | | {pausas()} s | {pausas()} s |")
    a(f"| | **Total** | | **{mmss(total())}** | **{mmss(total(True))}** |\n")
    a("| Persona | " + " | ".join(pt) + " |\n|---|" + "---:|" * len(pt))
    a("| Versión de 10 min | " + " | ".join(f"{v} s" for v in pt.values()) + " |")
    a("| Versión de 5 min | " + " | ".join(f"{v} s" for v in pc.values()) + " |\n")
    a("**Para quedarse en 5 minutos:** quitad todos los párrafos marcados con ✂. No se quita ninguna diapositiva y siguen hablando los seis. Es un tiempo calculado: cronometradlo en voz alta.\n")
    a("## 3. El guion\n")
    a("**Cómo leerlo.** ✂ = fuera en la versión de 5 minutos. **[PENDIENTE: …]** = un dato que todavía no existe. Donde hay varias versiones, decid solo la que sea verdad ese día. Los números van en letra porque así se dicen.\n")
    for i, d in enumerate(D, 1):
        a(f"### {i}. {d['t']}\n")
        a(f"**{d['q']} · {seg(d)} s** (5 min: {seg(d, True)} s)\n")
        a(f"*En pantalla:* {d['ve']}\n")
        a(f"*Señala:* {d['s']}\n")
        for m, t in d["p"]:
            c = "✂ " if m == "x" else ""
            if isinstance(t, str):
                a(f"{c}{t}\n")
            else:
                a(f"{c}**Elegid una versión:**\n")
                for e, v in t:
                    a(f"- **{e}:** {v}")
                a("")
        if d["f"]:
            a(f"**Paso:** «{d['f']}»\n")
        elif i < len(D):
            a(f"**Sigue {d['q']}** con la diapositiva {i + 1}.\n")
    a("## 4. Transiciones\n")
    a("- El paso es siempre una pregunta corta o una frase con el nombre. Quien va después ya está de pie a su lado.")
    a("- Quien termina se queda con el mando y pasa la diapositiva **mientras** dice la última frase. Después da el mando.")
    a("- No digáis «y ahora mi compañero os va a hablar de…». Contestad directamente a la pregunta.")
    a("- Colocaos en este orden: " + ", ".join(pt) + ". Agustín, Pablo y Jaime vuelven a hablar.\n")
    a("## 5. Si algo va mal\n")
    a("| Qué pasa | Qué hacéis |\n|---|---|")
    a("| Alguien se queda en blanco | Respira y mira la diapositiva. Si pasan 3 segundos, quien le dio paso le hace una pregunta fácil: «¿Y eso para qué sirve?». Si no sale, el siguiente sigue. Nadie pide perdón |")
    a("| Vais tarde | Jaime lleva el reloj. Si al acabar la diapositiva 6 pasáis de " + "5:00" + ", desde ahí se quita todo lo marcado con ✂ |")
    a("| Falla el proyector | Seguid sin él. Llevad las diapositivas impresas en A4 y la presentación en PDF en dos memorias USB. Ricardo enseña las piezas o la imagen del corte. Agustín hace el propulsor con las manos: una arriba, el hilo; otra abajo, el anillo |")
    a("| Todavía no hay resultados | Decid la versión «Si aún no está hecho» y dejad la gráfica vacía. No enseñéis datos simulados sin decir que lo son. Contad qué se mediría, cuándo y cómo decidiríais |")
    a("| El vuelo ha fallado | Versión «Si sale mal»: qué falló, qué dato lo demuestra y qué cambiaríais. Las bases lo valoran |")
    a("| No sabéis una respuesta | «No lo sabemos todavía. Lo comprobaríamos así…». No inventéis un número |\n")
    a("## 6. Cinco preguntas probables\n")
    a(f"Jaime repite la pregunta y da la palabra. Responde una persona y otra puede añadir una frase. Las respuestas están en el [simulacro de jurado]({SIMULACRO}); buscad el código.\n")
    a("| Pregunta | Responde | Apoya | Código |\n|---|---|---|---|")
    a("| ¿Por qué no medís el empuje durante el vuelo? | Agustín | Mikel | COM-05 |")
    a("| ¿Qué problema encontró el diseño 3D y qué opciones había? | Ricardo | Jorge | RIC-5 |")
    a("| ¿Cómo sabéis que el propulsor no se enciende cuando no debe? | Mikel | Agustín | COM-09 |")
    a("| ¿Cómo comprobáis que la unión aguanta 50 N? | Jorge | Ricardo | JOR-6 |")
    a("| ¿Quién ha hecho qué y qué ayuda habéis tenido? | Pablo empieza; cada uno dice lo suyo | Jaime | COM-14 |\n")
    a("En la última, decid también que habéis usado herramientas de IA y para qué. [PENDIENTE: qué ha hecho cada uno y para qué se ha usado la IA; los seis; con el diario de trabajo]\n")
    a("## 7. De dónde sale cada número\n")
    a("Hoy (24-12-2026) no hay nada medido. La masa es calculada y cambiará al pesar.\n")
    a("| Dato | Valor | Tipo | Fuente |\n|---|---|---|---|")
    f = lambda t, r: f"[{t}]({REPO}{r})"
    a(f"| Velocidad y paracaídas | 9 m/s; 34 cm (con 350 g y Cd = 0,8). El patrón, para 325 g: 32,6 cm acabado | Calculado; Cd supuesto | {f('CDR, 3.8', 'documentos/borrador-cdr.md')} |")
    a(f"| Empuje | 1,2-1,8 mN, según se suponga una corriente de 20 o 30 µA | Calculado | {f('CDR, 2.2', 'documentos/borrador-cdr.md')} y simulacro, COM-03 |")
    a(f"| Bajada de densidad | 1 % (100 m), 5 % (500 m), 9-10 % (1.000 m), 14-16 % (campana) | Calculado | {f('Especificación', 'docs/especificacion.md')} y CDR, 2.3 y 6.5 |")
    a(f"| Masa | 322 g; 369 g si todo sale en su máximo | Calculado | CDR, 3.3, y {f('especificación', 'docs/especificacion.md')} |")
    a(f"| Placas | Antes, 57 mm en un hueco de 55,2 mm; ahora, PCB de 50,8 mm | Medida del diseño | {f('Mecánica', 'mecanica/README.md')} y {f('PCB', 'mecanica/render/informe/solucion-pcb.md')} |")
    a(f"| Unión a 50 N | Factor 5,4; objetivo, 4 (el tirón va a las varillas; la tapa sola daba 1,5) | Calculado | {f('Especificación', 'docs/especificacion.md')} y {f('resistencia', 'mecanica/resistencia.md')} |")
    a(f"| Coste de lo que vuela | 395,84 €, sin envíos | Precio de tienda; una parte, estimada | {f('Lista de la compra', 'hardware/lista-de-compra.md')} |\n")
    a("**Antes de presentar, comprobad:** que hay campana de vacío y balanza, que la colocación interior ya es definitiva, y que las imágenes 3D son las del CanSat que lleváis.")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    sal = RAIZ / "documentos" / "guion-presentacion.md"
    sal.write_text(md(), encoding="utf-8", newline="\n")
    for c in (False, True):
        print("5 min " if c else "10 min", mmss(total(c)), "palabras", sum(n_palabras(d, c) for d in D), dict(por_persona(c)))
