"""Genera el calendario del equipo: documentos/calendario-cansat.ics y documentos/calendario-cansat.pdf.

Uso (desde la carpeta del proyecto):
    python tools/calendario.py              crea el .ics y el .pdf
    python tools/calendario.py --comprobar  ademas relee el .ics con la biblioteca icalendar y lo valida

Necesita:  pip install icalendar tzdata matplotlib

De donde sale cada fecha:
  - documentos/lista-de-tareas.md (tareas, responsables y fechas PROPUESTAS por el equipo),
  - las bases oficiales de CanSat Spain 2026-2027 (fechas OFICIALES: PLR, final nacional, ESTEC).
Las tareas cuya fecha depende de una fecha oficial que aun no se conoce (CDR, lanzamiento de Madrid)
NO llevan fecha: van como tarea de preguntar (eventos PREGUNTAR).

Reglas de este calendario:
  - Hoy es 2026-12-24. Lo que tenia fecha anterior y no consta como hecho va a la primera semana de
    enero (4 a 8 de enero; el 6 es festivo) y se marca ATRASADA.
  - Cada evento lleva avisos 7 dias y 1 dia antes (a las 9:00). Los eventos semanales solo llevan el de 1 dia.
  - El titulo empieza por OFICIAL, propuesta, ATRASADA o PREGUNTAR, y termina con el nombre de pila del responsable.
  - No se crea nada en ningun calendario de nadie: es un archivo para importar.
"""
import argparse
import datetime as dt
import textwrap
from pathlib import Path
from zoneinfo import ZoneInfo

from icalendar import Alarm, Calendar, Event, vRecur

RAIZ = Path(__file__).resolve().parent.parent
ICS = RAIZ / "documentos/calendario-cansat.ics"
PDF = RAIZ / "documentos/calendario-cansat.pdf"
HOY = dt.date(2026, 12, 24)
MADRID = ZoneInfo("Europe/Madrid")
NOMBRE = "Calendario CanSat Newton_CanSat 2026-2027"
MENTOR = "Andrés (mentor)"
TODOS = "todo el equipo"

# kind: OFICIAL, propuesta, ATRASADA, PREGUNTAR, HITO (hito propuesto por el equipo)
D = dt.date


def e(clave, kind, titulo, corto, quien, fecha, criterio="", extra="", original=None, fin=None, hora=None, semanal=False):
    return dict(clave=clave, kind=kind, titulo=titulo, corto=corto, quien=quien, fecha=fecha, criterio=criterio,
                extra=extra, original=original, fin=fin, hora=hora, semanal=semanal)


EVENTOS = [
    # ---- Atrasadas: fecha anterior a hoy y sin confirmar (primera semana de enero)
    e("preg-hv", "ATRASADA", "Preguntar por escrito a la organización si se puede volar con un generador de 6-8 kV de muy baja corriente",
      "Preguntar a la organización por la alta tensión en vuelo", f"{MENTOR}, Agustín", D(2027, 1, 4),
      "La consulta está enviada y guardada. La respuesta decide si el propulsor se enciende en vuelo", original=D(2026, 12, 21)),
    e("preg-lanz", "ATRASADA", "Preguntar cómo será el lanzamiento de Madrid: dron, cohete o globo, altura de suelta, velocidad de bajada, fecha y plazo del CDR",
      "Preguntar cómo será el lanzamiento de Madrid", f"{MENTOR}, Pablo", D(2027, 1, 4),
      "Tenemos la altura y las dos fechas, o sabemos cuándo las dirán", original=D(2026, 12, 21)),
    e("pedir-1", "ATRASADA", "Pedir los 2 ionizadores de 12 V y el elevador ajustable MT3608, que solo se usa en el taller",
      "Pedir 2 ionizadores y el MT3608 del taller", "Pablo", D(2027, 1, 4),
      "Están pedidos. El ionizador puede obligar a cambiar el diseño", original=D(2026, 12, 21),
      extra="El ADS1115 y las resistencias de alta tensión van en la primera compra."),
    e("campana", "ATRASADA", "Comprobar si el instituto tiene campana de vacío y medir su interior",
      "Campana de vacío: ¿hay? ¿medidas?", "Agustín", D(2027, 1, 5),
      "Sabemos si funciona, sus medidas y si caben la balanza y el propulsor", original=D(2026, 12, 22)),
    e("inventario", "ATRASADA", "Hacer inventario de lo que ya hay: placas, sensores, herramientas, cables y filamento",
      "Inventario de lo que ya hay", "Pablo", D(2027, 1, 5),
      "La lista está escrita y sabemos qué no hay que comprar", original=D(2026, 12, 22)),
    e("espec", "ATRASADA", "Enseñar la especificación aprobada a todo el equipo y al mentor",
      "Enseñar la especificación al equipo y al mentor", f"Ricardo, {TODOS}", D(2027, 1, 7),
      "Todos la han leído y han dicho si ven algún problema", original=D(2026, 12, 18)),
    # ---- Las dos placas a medida (PCB). La fecha es la de «como muy tarde»
    e("compra-1", "propuesta", "Hacer la primera compra, con todo lo de DigiKey en un solo pedido (docs/primera-compra.md)",
      "Primera compra (paga un adulto)", "Pablo, Ricardo", D(2026, 12, 27),
      "Los cuatro pedidos están hechos y la fecha de llegada, apuntada", extra="Pablo la prepara, Ricardo la revisa y paga un adulto."),
    e("esp32", "propuesta", "Mirar qué placa ESP32 hay en casa: marca, modelo y conector USB", "¿Qué ESP32 hay en casa?", "Ricardo", D(2027, 1, 8),
      "Sabemos si es la Joy-it de 30 pines"),
    e("recibir", "propuesta", "Recibir las piezas: comprobar el modelo, marcar U2 y U3 y pesar cada una", "Recibir, marcar y pesar las piezas",
      "Pablo", D(2027, 1, 11), "Están todas y su masa está apuntada"),
    e("medir", "propuesta", "Medir las piezas con la hoja de medidas, tres veces cada una (como muy tarde)", "Medir las piezas (hoja de medidas)",
      "Ricardo, Mikel", D(2027, 1, 12), "La hoja está rellena y firmada por los dos"),
    e("papel", "propuesta", "Corregir los archivos de las placas si algo no cuadra y hacer la prueba de papel a escala 1:1 (como muy tarde)",
      "Corregir la PCB y prueba de papel 1:1", "Ricardo, Jorge", D(2027, 1, 13),
      "El programa acaba en «BIEN», todas las piezas entran sin forzar y hay fotos"),
    e("carril", "propuesta", "Imprimir la prueba de carril y probarla con el mango de dos brocas, antes de imprimir el núcleo (como muy tarde)",
      "Prueba de carril impresa", "Ricardo, Jorge", D(2027, 1, 22), "Entra el mango de 1,2 mm y no entra el de 1,6"),
    e("pedir-pcb", "propuesta", "Decidir si se piden las placas y, si todo cuadra, pedirlas con envío rápido (último día)",
      "Último día para pedir las placas", f"Ricardo, Pablo, {MENTOR}", D(2027, 1, 14),
      "La decisión está escrita. Si se piden, hay número de pedido y fecha de entrega",
      extra="Paga un adulto, con permiso del mentor. Si falta una medida, no se piden. Se pide la versión 1.2, no la 1.0 ni la 1.1 (decisión D8 de docs/especificacion.md)."),
    e("revisar-pcb", "propuesta", "Revisar las placas al llegar, antes de soldar: grosor, masa, que entren en el carril y que no haya cortos",
      "Revisar las placas antes de soldar", "Ricardo, Mikel", D(2027, 1, 22),
      "El polímetro no pita entre GND y la batería, 5 V, 3,3 V y 12 V"),
    e("placa-prueba", "propuesta", "Soldar una placa de prueba y encender los módulos sin el generador de alta tensión",
      "Placa de prueba, sin alta tensión", "Ricardo, Mikel", D(2027, 1, 27), "Salen 5 V, 3,3 V y 12 V, y cada módulo responde"),
    e("plan-b", "propuesta", "Plan B de las placas: si solo falla una pista, puentearla con un cable; si falla más, pedir la segunda tanda (último día)",
      "Plan B: puentear o segunda tanda", f"Ricardo, {MENTOR}", D(2027, 1, 28), "Está decidido y, si hace falta, pedido",
      extra="Después, en China es fiesta por el Año Nuevo. Las placas perforadas no son un plan B: no caben. Solo sirven para probar en la mesa."),
    # ---- Preguntar fechas oficiales desconocidas
    e("preg-fechas", "PREGUNTAR", "PREGUNTAR las fechas oficiales que aún no sabemos: plazo del CDR y día del lanzamiento de Madrid",
      "Preguntar fecha del CDR y del lanzamiento de Madrid", f"Pablo, {MENTOR}", D(2027, 1, 5),
      "Tenemos las dos fechas por escrito, o sabemos cuándo las dirán",
      extra=("FECHAS OFICIALES DESCONOCIDAS: no se ponen en el calendario hasta que las confirme la organización. "
             "Según las bases (apartados 5.2 y 6.2), el plazo del CDR lo fija la comunidad o, si no hay fase propia, ESERO Spain. "
             "El lanzamiento autonómico es entre marzo y abril, en fecha variable según cada comunidad. [PENDIENTE: las dos fechas]. "
             "Cuando las sepáis, añadid al calendario: escribir el CDR (una semana antes del plazo; Pablo coordina), "
             "reunir las recomendaciones del PDR y responderlas (Pablo), ensayo general (una semana antes del vuelo; todos), "
             "preparar la presentación y las preguntas del jurado (una semana antes del vuelo; Jaime coordina), "
             "preparar la caja del día (la víspera; Jorge y Jaime), poner la frecuencia que asigne la organización (antes de la inspección; Mikel), "
             "inspección (Ricardo y Pablo), tapón de armado solo si se autoriza la alta tensión (Agustín y el mentor), "
             "copiar la microSD al recuperar el CanSat (Mikel), calcular altitud, velocidad, densidad, corriente y empuje con sus errores "
             "(Agustín, Mikel y Pablo) y comparar con la hipótesis (Agustín).")),
    e("resp-org", "propuesta", "Mirar si la organización ha respondido (alta tensión y fechas) o cuándo lo hará",
      "¿Ha respondido la organización?", f"Pablo, {MENTOR}", D(2027, 1, 15),
      "Hay respuesta escrita, o una fecha en que la darán. Si no, volver a preguntar",
      extra="Hito del manual del equipo (15 de enero). Si la respuesta es que no se puede volar con alta tensión, el CanSat vuela sin tapón de armado."),
    # ---- Compras y preparación
    e("rev-lista", "propuesta", "Revisar la lista de materiales nueva, la de las placas a medida", "Revisar la lista de materiales",
      "Pablo, Ricardo", D(2027, 1, 5), "Cada pieza tiene modelo, precio y enlace. Está decidido qué se hace con las que no tienen tienda"),
    e("pedir-resto", "propuesta", "Pedir el resto con la lista de la compra: BME280, radios con adaptador para tierra, GPS BN-220, microSD, batería, protección, contactos, cable de 30 AWG, tuercas de ojo y silicona neutra",
      "Pedir el resto de piezas", "Pablo", D(2027, 1, 8), "Están en el presupuesto y, al llegar, se ha pesado cada pieza"),
    e("balanza", "propuesta", "Conseguir una balanza de 0,001 g, comprada o prestada", "Conseguir una balanza de 0,001 g",
      "Agustín", D(2027, 1, 8), "Está disponible. El empuje previsto es de solo 0,1-0,2 g"),
    e("tela", "propuesta", "Comprar la tela ripstop, el cordino y el mosquetón giratorio", "Comprar tela, cordino y mosquetón",
      "Jorge", D(2027, 1, 8), "El material está en el taller"),
    e("guia", "propuesta", "Estudiar la guía de componentes y contestar a sus preguntas", "Estudiar la guía de componentes",
      TODOS, D(2027, 1, 8), "Cada uno sabe explicar su parte y la de otro compañero"),
    e("sponsor", "propuesta", "Pedir patrocinio a la AMPA y a las empresas previstas (último día antes del 15 de enero)",
      "Pedir patrocinio (AMPA y empresas)", "Jaime", D(2027, 1, 14), "Cartas enviadas y respuestas guardadas, también los «no»"),
    e("onshape", "propuesta", "Repasar el modelo de Onshape con las medidas reales de las piezas. La primera, el generador",
      "Repasar Onshape con medidas reales", "Ricardo, Jorge", D(2027, 1, 31), "Todo cabe en 115 × 66 mm dentro del montaje virtual",
      extra="Se hace según llegan las piezas. Si el generador es mayor de lo previsto, hay que rehacer el núcleo."),
    # ---- Enero
    e("bme", "propuesta", "Probar el BME280 y comparar con un termómetro y con la presión de una estación meteorológica",
      "Probar el BME280", "Pablo, Mikel", D(2027, 1, 15), "Da datos estables y la diferencia está anotada"),
    e("proto-at", "propuesta", "Acordar con el mentor el protocolo de alta tensión (antes de la primera prueba)",
      "Acordar el protocolo de alta tensión", f"Agustín, {MENTOR}", D(2027, 1, 15), "Está escrito, firmado y colgado en el taller",
      extra="La lista de tareas dice «Antes de la primera prueba». La primera prueba con alta tensión es el 20 de enero: se propone cerrarlo el 15. Nada se enciende sin el mentor presente."),
    e("sd", "propuesta", "Probar la microSD escribiendo 50 medidas por segundo", "Probar la microSD a 50 medidas/s", "Mikel", D(2027, 1, 18),
      "Graba 10 minutos sin perder líneas"),
    e("gps", "propuesta", "Probar el GPS al aire libre", "Probar el GPS al aire libre", "Mikel", D(2027, 1, 18),
      "Da la posición y se ha medido cuánto tarda en encontrarla"),
    e("ioniz", "propuesta", "Medir el ionizador a 9, 10, 11 y 12 V durante 5 minutos, siempre con el mentor",
      "Medir el ionizador a 9-12 V (con el mentor)", f"Agustín, Ricardo, {MENTOR}", D(2027, 1, 20),
      "Llega a 6 kV con carga y varía menos del 2 %. Si no, se cambia de módulo"),
    e("polar", "propuesta", "Comprobar la polaridad y por dónde vuelve la corriente de alta tensión",
      "Polaridad y retorno de la corriente de AT", f"Agustín, {MENTOR}", D(2027, 1, 20),
      "Se ha confirmado que los dos transistores cortan siempre el generador"),
    e("hito-ioniz", "HITO", "HITO: sabemos si el ionizador sirve", "Hito: ¿sirve el ionizador?", TODOS, D(2027, 1, 20)),
    e("radio", "propuesta", "Enviar datos por radio de un ESP32 a otro", "Radio de un ESP32 a otro", "Mikel, Pablo", D(2027, 1, 22),
      "Llega una trama por segundo con el identificador del equipo"),
    e("yagi", "propuesta", "Construir la antena Yagi de tierra", "Construir la antena Yagi de tierra", "Jaime, Jorge", D(2027, 1, 31),
      "Recibe mejor que la antena corta en la misma prueba"),
    e("propulsor", "propuesta", "Montar el propulsor en el soporte de pruebas y fijar la separación entre hilo y anillo, siempre con el mentor",
      "Montar el propulsor en el soporte (con el mentor)", f"Ricardo, Agustín, {MENTOR}", D(2027, 1, 31),
      "Funciona sin chispas y con un 25 % de margen"),
    e("paracaidas", "propuesta", "Calcular, cortar y coser el primer paracaídas", "Primer paracaídas", "Jorge", D(2027, 1, 31),
      "Está terminado y listo para la prueba de caída"),
    e("hito-modulos", "HITO", "HITO: todos los módulos funcionan por separado", "Hito: módulos por separado", TODOS, D(2027, 1, 31)),
    # ---- Febrero
    e("charla", "propuesta", "Dar la charla a 1.º y 2.º de ESO y publicar la noticia en la web del instituto (durante febrero)",
      "Charla a 1.º y 2.º de ESO (todo febrero)", f"Jaime, {TODOS}", D(2027, 2, 1), "La charla está dada y la noticia, publicada",
      extra="La lista de tareas solo dice «Febrero». [PENDIENTE: fijar el día exacto con el instituto.] La charla del viento iónico se hace siempre con el mentor y con el protocolo de alta tensión.",
      fin=D(2027, 2, 28)),
    e("soldar", "propuesta", "Soldar la electrónica en las dos placas a medida, siguiendo la guía de montaje", "Soldar la electrónica", "Ricardo, Mikel", D(2027, 2, 10),
      "Se han revisado las conexiones y los cortos con el polímetro antes de poner la batería"),
    e("programa", "propuesta", "Cargar el programa de vuelo y ensayar cada estado", "Cargar el programa y ensayar estados", "Mikel", D(2027, 2, 14),
      "Espera, ascenso, descenso y aterrizaje cambian cuando deben"),
    e("seguros", "propuesta", "Comprobar los seguros del propulsor sin conectar el generador, con una bombilla o un LED en su lugar",
      "Seguros del propulsor (con un LED)", "Agustín, Mikel", D(2027, 2, 14), "Cada seguro, por separado, impide el encendido"),
    e("imprimir", "propuesta", "Imprimir la estructura y montar todo", "Imprimir la estructura y montar", "Ricardo, Jorge", D(2027, 2, 17),
      "Cabe y pesa entre 300 y 350 g con paracaídas"),
    e("caida", "propuesta", "Probar la caída desde un lugar alto y seguro, con un peso igual al CanSat", "Prueba de caída",
      f"Jorge, {MENTOR}", D(2027, 2, 20), "La velocidad medida está entre 8 y 12 m/s"),
    e("colgar", "propuesta", "Colgar 5,1 kg de la unión del paracaídas", "Colgar 5,1 kg del paracaídas", "Jorge", D(2027, 2, 20),
      "Aguanta los 50 N que piden las bases y hay foto o vídeo"),
    e("empuje", "propuesta", "Medir empuje, corriente y tensión a presión normal, siempre con el mentor", "Medir empuje (con el mentor)",
      f"Agustín, {MENTOR}", D(2027, 2, 20), "Hay al menos 10 repeticiones y una gráfica con su error"),
    e("vacio", "propuesta", "Repetir la medida en la campana de vacío, desde la presión del día hasta unos 800 hPa, siempre con el mentor",
      "Medida en la campana de vacío (con el mentor)", f"Agustín, {MENTOR}", D(2027, 2, 28), "Tenemos empuje frente a densidad para comparar con la teoría"),
    e("viento", "propuesta", "Medir el efecto del viento con un ventilador a 9 m/s, con y sin conducto", "Efecto del viento (ventilador)",
      "Agustín, Ricardo", D(2027, 2, 28), "Sabemos cuánto cambia la corriente por el viento"),
    e("radio-hv", "propuesta", "Comparar la radio y los sensores con el propulsor encendido y apagado", "Radio y sensores con el propulsor on/off",
      "Mikel", D(2027, 2, 28), "No hay reinicios y las tramas perdidas están contadas"),
    e("hito-completo", "HITO", "HITO: CanSat completo montado y empuje medido en tierra", "Hito: CanSat completo y empuje medido", TODOS, D(2027, 2, 28)),
    # ---- Marzo
    e("cuatro-h", "propuesta", "Tener el CanSat encendido 4 horas seguidas", "CanSat encendido 4 horas", "Mikel, Pablo", D(2027, 3, 5),
      "Sigue enviando datos y está anotado el voltaje final"),
    e("alcance", "propuesta", "Probar el alcance de la radio en campo abierto", "Alcance de la radio en campo abierto", "Mikel, Jaime", D(2027, 3, 7),
      "Recibe a la distancia prevista y se han contado las tramas perdidas"),
    e("veinte-g", "propuesta", "Comprobar que la estructura aguanta 20 g con un método acordado con el mentor", "Estructura aguanta 20 g (con el mentor)",
      f"Ricardo, {MENTOR}", D(2027, 3, 10), "Nada se suelta, sigue funcionando y la prueba está documentada"),
    # ---- Oficiales
    e("plr", "OFICIAL", "OFICIAL: límite del informe previo al lanzamiento (PLR), solo si pasamos a la fase nacional",
      "PLR (límite 23:59, solo si pasamos)", "Pablo", D(2027, 4, 30),
      extra="Fecha oficial de las bases (apartado 6.3): 30 de abril de 2027 a las 23:59. Solo lo entrega el equipo seleccionado de cada comunidad. Responsable: [PENDIENTE: confirmar; propuesta, Pablo, que coordina la documentación].",
      hora=(dt.time(23, 0), dt.time(23, 59))),
    e("nacional", "OFICIAL", "OFICIAL: final nacional de CanSat Spain en Granada (12 y 13 de mayo), solo si pasamos",
      "Final nacional en Granada (12-13 mayo)", TODOS, D(2027, 5, 12),
      extra="Fecha oficial de las bases (apartado 5.4). Solo el equipo seleccionado de cada comunidad o ciudad autónoma.", fin=D(2027, 5, 13)),
    e("estec", "OFICIAL", "OFICIAL: cumbre de ingeniería espacial CanSat en ESTEC (30 de junio a 2 de julio), solo el equipo ganador",
      "ESTEC (30 jun - 2 jul), solo ganador", TODOS, D(2027, 6, 30),
      extra="Fecha oficial de las bases (apartado 5.5), para el equipo ganador de la fase nacional.", fin=D(2027, 7, 2)),
    # ---- Semanales
    e("reunion", "propuesta", "Hacer una reunión corta para revisar la lista de tareas (cada lunes)", "Reunión semanal (lunes)", TODOS, D(2027, 1, 11),
      "Se ha revisado la lista de tareas y se ha escrito un acta de tres líneas",
      extra=("El día es una propuesta nuestra: la lista solo dice «Cada semana». Normas que valen siempre: anotar cada gasto y el valor de lo prestado o donado "
             "que vuele (Pablo, con cada compra); escribir el diario de pruebas el mismo día (quien haga la prueba)."),
      semanal=True),
    e("insta", "propuesta", "Publicar en Instagram el avance de la semana (cada viernes)", "Instagram: avance de la semana (viernes)", "Jaime", D(2027, 1, 8),
      "Publicado, con algo aprendido y sin datos personales ni caras sin permiso", extra="El día es una propuesta nuestra: la lista solo dice «Cada semana».",
      semanal=True),
]

PREFIJO = {"OFICIAL": "OFICIAL", "propuesta": "propuesta", "ATRASADA": "ATRASADA (propuesta)", "PREGUNTAR": "PREGUNTAR (oficial sin fecha)",
           "HITO": "propuesta (hito)"}


def titulo(ev):
    pref = PREFIJO[ev["kind"]]
    t = ev["titulo"]
    if t.startswith(("OFICIAL: ", "HITO: ")):
        t = t.split(": ", 1)[1]
    if ev["kind"] == "PREGUNTAR":
        t = t.replace("PREGUNTAR ", "", 1)
    return f"{pref} · {t} — {ev['quien']}"


def descripcion(ev):
    partes = []
    if ev["kind"] == "ATRASADA":
        partes.append(f"ATRASADA: la lista de tareas la tenía para el {ev['original'].day} de {MESES[ev['original'].month]} de {ev['original'].year} "
                      "y no consta como hecha. Se ha puesto en la primera semana de enero. Si ya está hecha, borra este evento.")
    elif ev["kind"] == "OFICIAL":
        partes.append("FECHA OFICIAL (de las bases).")
    elif ev["kind"] == "PREGUNTAR":
        partes.append("TAREA DE PREGUNTAR: la fecha oficial todavía no se conoce, así que no es una fecha del calendario.")
    elif ev["kind"] == "HITO":
        partes.append("PROPUESTA del equipo (hito del plan), no una fecha oficial.")
    else:
        partes.append("PROPUESTA del equipo (la lista de tareas dice que sus fechas son propuestas, salvo las oficiales).")
    partes.append(f"Responsable: {ev['quien']}.")
    if ev["criterio"]:
        partes.append(f"Está terminada cuando: {ev['criterio']}.")
    if ev["extra"]:
        partes.append(ev["extra"])
    partes.append("Fuente: documentos/lista-de-tareas.md" if ev["kind"] != "OFICIAL" else "Fuente: bases oficiales de CanSat Spain 2026-2027.")
    partes.append("Alta tensión: nada se enciende sin el mentor presente, y en vuelo solo con permiso escrito de la organización.")
    return "\n".join(partes)


MESES = ["", "enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


def aviso(trigger, texto):
    a = Alarm()
    a.add("action", "DISPLAY")
    a.add("description", texto)
    a.add("trigger", trigger)
    return a


def crear_ics():
    cal = Calendar()
    cal.add("prodid", "-//Newton_CanSat//Calendario CanSat 2026-2027//ES")
    cal.add("version", "2.0")
    cal.add("calscale", "GREGORIAN")
    cal.add("x-wr-calname", NOMBRE)
    cal.add("x-wr-timezone", "Europe/Madrid")
    sello = dt.datetime(2026, 12, 24, 12, 0, tzinfo=dt.timezone.utc)
    for n, ev in enumerate(sorted(EVENTOS, key=lambda x: (x["fecha"], x["clave"])), 1):
        v = Event()
        v.add("uid", f"{ev['clave']}-{ev['fecha'].isoformat()}@newton-cansat")
        v.add("dtstamp", sello)
        v.add("summary", titulo(ev))
        v.add("description", descripcion(ev))
        v.add("categories", [ev["kind"] if ev["kind"] != "propuesta" else "propuesta"])
        v.add("transp", "TRANSPARENT")
        if ev["hora"]:
            ini, fin = ev["hora"]
            v.add("dtstart", dt.datetime.combine(ev["fecha"], ini, tzinfo=MADRID))
            v.add("dtend", dt.datetime.combine(ev["fecha"], fin, tzinfo=MADRID))
            # Con hora: avisos exactos 7 dias y 1 dia antes
            v.add_component(aviso(-dt.timedelta(days=7), "Faltan 7 días: " + ev["corto"]))
            v.add_component(aviso(-dt.timedelta(days=1), "Falta 1 día: " + ev["corto"]))
        else:
            v.add("dtstart", ev["fecha"])
            v.add("dtend", (ev["fin"] or ev["fecha"]) + dt.timedelta(days=1))
            if not ev["semanal"]:
                # Todo el dia: el inicio es a las 0:00, asi que se avisa a las 9:00 (7 dias antes = -6 d 15 h; 1 dia antes = -15 h)
                v.add_component(aviso(-dt.timedelta(days=6, hours=15), "Faltan 7 días: " + ev["corto"]))
            v.add_component(aviso(-dt.timedelta(hours=15), "Falta 1 día: " + ev["corto"]))
        if ev["semanal"]:
            v.add("rrule", vRecur({"FREQ": "WEEKLY", "UNTIL": dt.date(2027, 4, 30)}))
        cal.add_component(v)
    cal.add_missing_timezones()
    return cal


# ---------------------------------------------------------------------------
# PDF de una pagina (A4 apaisado) de enero a abril de 2027
# ---------------------------------------------------------------------------
COLOR = {"OFICIAL": "#b00020", "propuesta": "#0d47a1", "ATRASADA": "#e65100", "PREGUNTAR": "#6a1b9a", "HITO": "#1b5e20"}
ETIQUETA = {"OFICIAL": "OFICIAL (bases)", "propuesta": "propuesta del equipo", "ATRASADA": "ATRASADA (pasó sin confirmarse)",
            "PREGUNTAR": "PREGUNTAR (fecha oficial desconocida)", "HITO": "hito propuesto"}
DIAS = ["L", "M", "X", "J", "V", "S", "D"]
FESTIVOS = {D(2027, 1, 1): "Año Nuevo", D(2027, 1, 6): "Reyes"}


def crear_pdf(ruta):
    import calendar
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    from matplotlib.patches import Rectangle

    plt.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42})
    W, H = 297.0, 210.0
    fig = plt.figure(figsize=(W / 25.4, H / 25.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.axis("off")
    pt = 25.4 / 72.0

    def txt(x, y, s, size=7, color="#111", weight="normal", ha="left", va="top", **kw):
        return ax.text(x, y, s, fontsize=size, color=color, fontweight=weight, ha=ha, va=va, **kw)

    ev_en_rango = [x for x in EVENTOS if x["fecha"] <= D(2027, 4, 30) and not x["semanal"]]
    orden = sorted(ev_en_rango, key=lambda x: (x["fecha"], x["clave"]))
    numero = {x["clave"]: i + 1 for i, x in enumerate(orden)}
    por_dia = {}
    for x in orden:
        d = x["fecha"]
        fin = x["fin"] or d
        if x["kind"] != "OFICIAL" and x["fin"]:   # evento largo (febrero): solo se marca el primer dia
            fin = d
        while d <= min(fin, D(2027, 4, 30)):
            por_dia.setdefault(d, []).append(x)
            d += dt.timedelta(days=1)

    txt(10, 6, "Calendario del CanSat: enero a abril de 2027", 15, weight="bold")
    txt(10, 14.5, "Equipo Newton_CanSat · IES Isaac Newton · CanSat Spain 2026-2027 · hecho el 24 de diciembre de 2026. "
        "Las fechas son PROPUESTAS del equipo salvo las marcadas OFICIAL.", 7.5, color="#444")
    # leyenda de colores
    x0 = 10
    for k in ("OFICIAL", "propuesta", "ATRASADA", "PREGUNTAR", "HITO"):
        ax.add_patch(Rectangle((x0, 19.2), 3, 3, color=COLOR[k]))
        txt(x0 + 4, 18.8, ETIQUETA[k], 7, color=COLOR[k], weight="bold")
        x0 += 4 + len(ETIQUETA[k]) * 1.75 + 5

    # cuatro meses en fila
    mx, my, mw = 10, 27, 66.0
    cw, ch = mw / 7, 9.3
    for i, mes in enumerate((1, 2, 3, 4)):
        x = mx + i * (mw + 4.2)
        txt(x + mw / 2, my, f"{MESES[mes].capitalize()} 2027", 10, weight="bold", ha="center")
        for j, nom in enumerate(DIAS):
            txt(x + j * cw + cw / 2, my + 6.2, nom, 6.5, color="#666", ha="center")
        semanas = calendar.Calendar(0).monthdayscalendar(2027, mes)
        for fila, sem in enumerate(semanas):
            for col, dia in enumerate(sem):
                if not dia:
                    continue
                f = D(2027, mes, dia)
                cx, cy = x + col * cw, my + 10 + fila * ch
                fondo = "#eeeeee" if col >= 5 or f in FESTIVOS else "white"
                ax.add_patch(Rectangle((cx, cy), cw, ch, facecolor=fondo, edgecolor="#999", linewidth=0.4))
                txt(cx + 0.7, cy + 0.4, str(dia), 6.5, color="#333" if col < 5 else "#888", weight="bold")
                if f in FESTIVOS:
                    txt(cx + cw - 0.6, cy + 0.6, "fest.", 4.5, color="#888", ha="right")
                marcas = por_dia.get(f, [])
                por_fila, letra = (2, 7.4) if len(marcas) <= 4 else (3, 5.0)   # con 5 o mas, tres por fila
                for k, ev in enumerate(marcas):
                    txt(cx + 0.7 + (k % por_fila) * (9.2 / por_fila if por_fila == 2 else 2.95), cy + 3.0 + (k // por_fila) * 2.9,
                        str(numero[ev["clave"]]), letra,
                        color=COLOR[ev["kind"]], weight="bold")
    # leyenda numerada en tres columnas
    ly = my + 10 + 5 * ch + 4
    txt(10, ly - 1.0, "Qué es cada número (el color dice si es oficial, propuesta, atrasada, para preguntar o hito)", 8, weight="bold")
    ly += 4.5
    lineas = []
    for x in orden:
        d = x["fecha"]
        fecha = f"{d.day} {MESES[d.month][:3]}"
        if x["fin"]:
            fecha = f"{d.day}-{x['fin'].day} {MESES[x['fin'].month][:3]}"
        base = f"{numero[x['clave']]:>2} · {fecha} · {x['corto']} · {x['quien'].replace(MENTOR, 'Andrés').replace(TODOS, 'todos')}"
        wrap = textwrap.wrap(base, 64, subsequent_indent="      ")
        lineas.append((x, wrap))
    total = sum(len(w) for _, w in lineas)
    por_col = -(-total // 3)
    col, usadas = 0, 0
    cx0, paso = 10, 93.5
    yy = ly
    for x, wrap in lineas:
        if usadas + len(wrap) > por_col * (col + 1) and col < 2:
            col += 1
            yy = ly
        for l in wrap:
            txt(cx0 + col * paso, yy, l, 7.0, color=COLOR[x["kind"]])
            yy += 3.45
        usadas += len(wrap)
    fin_leyenda = ly + por_col * 3.45
    txt(10, max(fin_leyenda + 2.5, H - 24),
        "Además, cada semana (fechas propuestas por nosotros): reunión corta de revisión, los lunes (todos), e Instagram con el avance, los viernes (Jaime).",
        6.8, weight="bold")
    txt(10, max(fin_leyenda + 6.5, H - 20),
        "SIN FECHA todavía (oficial desconocida): plazo del CDR y día del lanzamiento de Madrid (marzo-abril). Se preguntan en el número "
        + str(numero["preg-fechas"]) + "; cuando se sepan, se añaden escribir el CDR, ensayo general,", 6.8)
    txt(10, max(fin_leyenda + 9.7, H - 16.8),
        "presentación, caja del día, inspección y análisis (ver el archivo .ics). Fuera de este mes: PLR el 30 de abril a las 23:59 y final nacional en Granada el 12 y 13 de mayo, solo si pasamos.",
        6.8)
    txt(10, max(fin_leyenda + 12.9, H - 13.6),
        "Ojo: el 31 ene, el 14 y 20 feb, el 28 feb y el 7 mar caen en fin de semana (así vienen en la lista de tareas). Los números en naranja son tareas que ya pasaron sin confirmarse.",
        6.8)
    txt(10, H - 7, "Alta tensión: nada se enciende sin el mentor presente, y en vuelo solo con permiso escrito de la organización. "
        "Archivo para importar en cualquier calendario: documentos/calendario-cansat.ics", 6.5, color="#444")
    with PdfPages(ruta) as pdf:
        pdf.savefig(fig)
    plt.close(fig)
    return numero


def comprobar():
    """Relee el .ics con icalendar y comprueba lo que se pidio."""
    cal = Calendar.from_ical(ICS.read_bytes())
    eventos = [c for c in cal.walk("VEVENT")]
    zonas = [c for c in cal.walk("VTIMEZONE")]
    assert any(str(z.get("tzid")) == "Europe/Madrid" for z in zonas), "falta el VTIMEZONE de Europe/Madrid"
    ok = True
    for v in eventos:
        t = str(v.get("summary"))
        alarmas = [a for a in v.walk("VALARM")]
        sem = v.get("rrule") is not None
        esperadas = 1 if sem else 2
        if len(alarmas) != esperadas:
            print("  Avisos incorrectos en:", t)
            ok = False
        if not t.startswith(("OFICIAL", "propuesta", "ATRASADA", "PREGUNTAR")):
            print("  Título sin etiqueta:", t)
            ok = False
        ini = v.decoded("dtstart")
        if isinstance(ini, dt.datetime):
            assert ini.tzinfo is not None and str(ini.tzinfo) in ("Europe/Madrid",), (t, ini.tzinfo)
        else:
            if ini < HOY and not sem:
                print("  Evento en el pasado:", t)
                ok = False
        if v.get("uid") is None or v.get("dtstamp") is None:
            ok = False
    uids = [str(v.get("uid")) for v in eventos]
    assert len(uids) == len(set(uids)), "UID repetidos"
    atras = [v for v in eventos if str(v.get("summary")).startswith("ATRASADA")]
    for v in atras:
        d = v.decoded("dtstart")
        assert D(2027, 1, 4) <= d <= D(2027, 1, 8) and d != D(2027, 1, 6), ("atrasada fuera de la primera semana", d)
    print(f"  {len(eventos)} eventos, {len(zonas)} zona(s) horaria(s), {len(atras)} atrasadas, "
          f"{sum(1 for v in eventos if v.get('rrule') is not None)} semanales")
    # nada del Google Calendar de nadie: el archivo no contiene ATTENDEE ni ORGANIZER
    assert not any(v.get("attendee") or v.get("organizer") for v in eventos)
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--comprobar", action="store_true")
    a = ap.parse_args()
    cal = crear_ics()
    ICS.parent.mkdir(parents=True, exist_ok=True)
    ICS.write_bytes(cal.to_ical())
    print("Escrito", ICS)
    crear_pdf(PDF)
    print("Escrito", PDF)
    if a.comprobar:
        ok = comprobar()
        print("Comprobación del .ics:", "OK" if ok else "CON AVISOS")
        return 0 if ok else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
