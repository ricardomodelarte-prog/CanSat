# -*- coding: utf-8 -*-
"""El guion del vídeo de la presentación: tiempos, cámara, dónde está cada pieza y qué rótulos se ven.

Lo leen los otros programas de esta carpeta (render_video.py en Blender, montar_video.py y comprobar_video.py), así que cada cosa se
cambia en un solo sitio. Todo depende solo del tiempo t, en segundos. Las medidas van en milímetros, con los ejes del modelo.
"""
import math

import numpy as np

FPS, W, H = 30, 1920, 1080
FOCAL, SENSOR = 85.0, 24.0                 # como en ../render.py
# escena: principio y final, en segundos
ESC = dict(cerrado=(0.0, 6.0), dentro=(6.0, 17.0), despiece=(17.0, 34.6), camara=(34.6, 45.0), bajada=(45.0, 54.0), cierre=(54.0, 60.0))
TOTAL = ESC["cierre"][1]
N3D = round(ESC["cierre"][0] * FPS)        # los fotogramas con 3D son los de antes del cierre
CORTE = 37.0                               # aquí se pasa de las piezas enteras a las piezas cortadas por la mitad
MEZCLA = 0.5                               # lo que dura el fundido (al cortar y entre escenas)


# ---------------------------------------------------------------- movimiento
def lim(x, a=0., b=1.):
    return min(b, max(a, x))


def tramo(t, a, b):
    return lim((t - a) / (b - a))


def suave(k):
    k = lim(k)
    return k * k * k * (k * (6 * k - 15) + 10)


def paso(t, a, b):
    return suave(tramo(t, a, b))


def curva(t, puntos):
    """Valor en t entre fotogramas clave [(t, valor), ...], arrancando y parando despacio en cada uno."""
    if t <= puntos[0][0]:
        return np.array(puntos[0][1], float)
    for (a, p), (b, q) in zip(puntos, puntos[1:]):
        if t <= b:
            return np.array(p, float) + (np.array(q, float) - np.array(p, float)) * suave((t - a) / (b - a))
    return np.array(puntos[-1][1], float)


# ---------------------------------------------------------------- cámara: azimut, elevación, centro (x, y, z), alto que cabe en mm y mm que se corre la pieza hacia la derecha
CAM = [
    (0.0, (-170, 13, 0, 0, 66, 178, 38)),
    (6.0, (-52, 11, 0, 0, 66, 178, 38)),
    (9.2, (-46, 10, 0, 0, 66, 172, 0)),
    (12.8, (-40, 9, 0, 0, 66, 168, 0)),
    (14.4, (-186, 10, 0, 0, 66, 170, 24)),
    (17.0, (-196, 10, 0, 0, 66, 171, 24)),
    (19.5, (-94, 8, 0, 0, 158, 392, 36)),
    (21.3, (-82, 8, 0, 0, 158, 388, 36)),
    (22.2, (-87, 14, 0, 0, 312, 142, 8)),
    (25.4, (-84, 14, 0, 0, 312, 138, 8)),
    (26.4, (-89, 8, 8, 0, 188, 177, 4)),
    (30.9, (-91, 8, 8, 0, 188, 175, 4)),
    (31.9, (-64, 9, 0, 0, 52, 166, 17)),
    (34.6, (-67, 9, 0, 0, 52, 163, 17)),
    (36.6, (-90, 9, 0, 0, 22, 82, 23)),
    (37.7, (-90, 9, 0, 0, 22, 82, 23)),
    (45.0, (-90, 9, 0, 0, 20, 78, 22)),
]
CAM_BAJADA = [                              # la bajada es otra toma: el CanSat colgado del paracaídas
    (45.0, (-118, 4, 0, 0, 262, 690, 70)),
    (48.0, (-108, 4, 0, 0, 262, 676, 70)),
    (49.6, (-96, 6, 0, 0, 74, 262, 38)),
    (54.0, (-70, 6, 0, 0, 74, 256, 38)),
]


def camara(t):
    """(posición, base) de la cámara en mm: base = derecha, arriba y hacia atrás."""
    az, el, cx, cy, cz, alto, der = curva(t, CAM_BAJADA if t >= ESC["bajada"][0] - 1e-6 else CAM)
    a, e = math.radians(az), math.radians(el)
    d = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)])
    r = np.array([-math.sin(a), math.cos(a), 0])
    u = np.cross(d, r)
    c = np.array([cx, cy, cz]) - r * der
    return c + d * alto / 2 / (SENSOR / 2 / FOCAL), np.array([r, u, d]), az


def proyecta(p, t):
    """De un punto en mm a píxeles de 1920 x 1080."""
    o, B, _ = camara(t)
    x, y, z = B @ (np.asarray(p, float) - o)
    f = FOCAL / SENSOR * H
    return W / 2 + f * x / -z, H / 2 - f * y / -z


# ---------------------------------------------------------------- piezas: a qué grupo va cada malla
OCULTO = {"Brida del paracaídas"}           # se dibuja plegada: en la bajada se dibuja abierta
TAPA = {"Tapa superior", "S1", "D2", "D3", "D10", "BZ1", "J1", "Tuercas de la tapita"}
NUCLEO = {"Núcleo", "R30", "R31", "R33", "R34", "R35", "Contacto -"}
SOPORTE = {"Soporte del hilo", "Hilo X1", "Varillas de nailon", "Tuercas de nailon"}


def grupo(m, zmedio):
    r = m["ref"]
    if r in OCULTO:
        return "nada"
    if m["clase"] == "cable" or m["grupo"] == "Alta tensión":
        return "antena" if r == "W48" else "cables abajo" if r in ("W44", "W46") else "cables"
    if m["grupo"] in ("Placa A", "Placa B"):
        return m["grupo"]
    if r in ("J2H", "J2M"):
        return "Placa B"
    if r in TAPA:
        return "tapa"
    if r in NUCLEO:
        return "núcleo"
    if r in SOPORTE:
        return "soporte"
    if r in ("U10", "Cinta de cobre"):
        return "generador"
    if r in ("U8", "Tarjeta microSD"):
        return "microSD"
    if r in ("Tapita de la celda", "Contacto +"):
        return "tapita"
    if r.startswith("Tuerca de ojo"):
        return "ojo " + r[-2:]
    if r.startswith("Varilla M3"):
        return "varillas"
    if r.startswith("Tuercas M3"):
        return "varillas" if zmedio < 20 else "tuercas"      # la de abajo se queda en la base
    if r.startswith("Terminal"):
        return "tuercas"
    return {"S2": "interruptor", "U9": "GPS", "BT1": "batería", "U6": "BME280", "U1": "protección", "J1 puente": "tapón", "Tornillos de la tapita": "tornillos", "Anillo X1": "anillo", "Separador": "separador",
            "Base del conducto": "base", "Cuerpo (funda)": "funda", "Tapa de la caja de alta tensión": "tapa caja"}[r]


GRUPOS = ("antena", "cables abajo", "cables", "Placa A", "Placa B", "tapa", "núcleo", "soporte", "generador", "microSD", "tapita", "ojo +y", "ojo -y", "interruptor", "varillas", "tuercas", "GPS", "batería", "BME280", "protección",
          "tapón", "tornillos", "anillo", "separador", "base", "funda", "tapa caja")

# Despiece. u va de 0 a 1. Para cada grupo: subidas [(u0, u1, mm)], hacia los lados [(u0, u1, x, y)] y giro (u0, u1, grados, eje x, eje y)
SUBE_TAPA = (.04, .56, 205)
DESPIECE = {
    "tapa": ([SUBE_TAPA], [], None), "tapita": ([SUBE_TAPA, (.4, .7, 16)], [], None), "tapón": ([SUBE_TAPA, (.4, .7, 9)], [], None), "tornillos": ([SUBE_TAPA, (.4, .7, 27)], [], None),
    # el interruptor de la radio baja primero: si no, el GPS no puede salir de lado (en el montaje es igual)
    "interruptor": ([SUBE_TAPA, (.52, .66, -22)], [], None), "GPS": ([SUBE_TAPA, (.86, 1, 5)], [(.64, .88, -48, 0)], None), "microSD": ([SUBE_TAPA, (.82, 1, -21)], [(.56, .84, -48, 0)], None),
    "tapa caja": ([(.05, .55, 160)], [], None), "generador": ([(.08, .58, 152)], [], None),
    "Placa A": ([(.04, .5, 150)], [(.5, .74, 62, 0), (.74, 1, 0, -17)], (.74, 1, 180, 0, 17)), "Placa B": ([(.04, .5, 150)], [(.5, .74, -62, 0), (.74, 1, 0, 17)], None),
    "batería": ([(.12, .52, 146), (.66, .8, -64)], [(.52, .67, 34, 0)], None),
    "BME280": ([(.62, .95, 74)], [(.1, .5, 52, 0)], (.3, .6, -90, 28.5, 0)), "protección": ([(.62, .95, 74)], [(.1, .5, 52, 0)], (.3, .6, -90, 28.4, 0)),
    "núcleo": ([(.48, .84, 82)], [], None), "tuercas": ([(.45, .85, 59)], [], None), "separador": ([(.53, .9, 56)], [], None),
    "soporte": ([(.55, .92, 50)], [], None), "anillo": ([(.55, .92, 38)], [], None), "base": ([], [], None), "varillas": ([], [], None),
}
T_DESP = (17.3, 20.9)                       # las piezas se separan
T_ARMA = (34.8, 36.6)                       # el propulsor se vuelve a cerrar y lo demás sale por arriba


def postura(g, t):
    """(dx, dy, dz, giro en grados, eje x, eje y, se ve) del grupo g en el instante t."""
    if t >= ESC["bajada"][0] - 1e-6:        # cerrado, colgando
        return 0, 0, 0, 0, 0, 0, True
    if t >= CORTE - 1e-6:                   # el CanSat montado, cortado por la mitad
        return 0, 0, 0, 0, 0, 0, True
    x = y = z = giro = ex = ey = 0.
    ve = True
    if g.startswith("ojo "):                         # primero se desenroscan
        k = tramo(t, 6.0, 7.5)
        z = 5 * k + 150 * paso(t, 7.3, 8.5)
        return 0, 0, z, 360 * 5 * suave(k), 0, 28.7 if g == "ojo +y" else -28.7, t < 8.5
    if g == "funda":
        if t < T_DESP[0]:
            return 0, 0, 190 * paso(t, 7.9, 10.1), 0, 0, 0, t < 10.1
        u = tramo(t, *T_DESP)
        x = -430 + 352 * paso(u, .42, 1) - 260 * paso(t, *T_ARMA)
        return x, 0, -20, 0, 0, 0, .42 < u and t < T_ARMA[1]
    if g == "cables":
        return 0, 0, 0, 0, 0, 0, t < T_DESP[0]
    if g == "antena":
        return 0, 0, 0, 0, 0, 0, t < T_DESP[0]
    if g == "cables abajo":
        return 0, 0, 0, 0, 0, 0, t < T_DESP[0]
    if t > T_DESP[0]:
        u = tramo(t, *T_DESP)
        vuelve = 1.
        if g in ("base", "varillas", "soporte", "anillo", "separador", "tuercas"):
            vuelve = 1 - paso(t, T_ARMA[0], T_ARMA[1] - .1)
        sube, lados, gi = DESPIECE[g]
        z = sum(q * paso(u, a, b) for a, b, q in sube) * vuelve
        x = sum(q * paso(u, a, b) for a, b, q, _ in lados)
        y = sum(q * paso(u, a, b) for a, b, _, q in lados)
        if gi:
            giro, ex, ey = gi[2] * paso(u, gi[0], gi[1]), gi[3], gi[4]
        if g not in ("base", "varillas", "soporte", "anillo", "separador", "tuercas"):
            z += 170 * paso(t, *T_ARMA)
            ve = t < T_ARMA[1]
    return x, y, z, giro, ex, ey, ve


def donde(p, g, t):
    """Dónde está en t un punto de la pieza montada."""
    dx, dy, dz, giro, ex, ey, _ = postura(g, t)
    a = math.radians(giro)
    x, y = p[0] - ex, p[1] - ey
    return np.array([ex + x * math.cos(a) - y * math.sin(a) + dx, ey + x * math.sin(a) + y * math.cos(a) + dy, p[2] + dz])


def opacidad(g, t):
    """1 = opaco. Los cables se desvanecen antes del despiece, y la caja de alta tensión se vuelve transparente para ver el generador."""
    if g in ("cables", "antena", "cables abajo") and t < T_DESP[0]:
        return 1 - paso(t, T_DESP[0] - .45, T_DESP[0])
    if g in ("núcleo", "tapa caja"):
        return 1 - .86 * (paso(t, 13.6, 14.6) - paso(t, 16.6, 17.6))
    return 1.


def cortado(t):
    return CORTE - 1e-6 <= t < ESC["bajada"][0] - 1e-6


# ---------------------------------------------------------------- paracaídas (esquema: no hay plano; solo es real el diámetro de la tela)
TELA = 326.0                                # diámetro acabado de la tela extendida, mm
MEDIO = math.radians(72)                    # supuesto: la tela abierta se dibuja como un casquete de esfera que abarca 144 grados
RADIO = TELA / 2 / MEDIO                    # con la misma tela de borde a borde
Z_NUDO, Z_BORDE = 268.0, 470.0              # supuesto: brida abierta con ramas de unos 150 mm y cuerdas de unos 230 mm


def balanceo(t):
    """Grados que se inclina el conjunto. Es un adorno: no sale de ningún cálculo."""
    return 3.0 * math.sin(2 * math.pi * (t - ESC["bajada"][0]) / 3.6)


PIVOTE = np.array([0, 0, Z_BORDE + 60])


def colgado(p, t):
    """Punto del CanSat con el balanceo, que gira alrededor de un punto del paracaídas (en el plano xz)."""
    a = math.radians(balanceo(t))
    x, y, z = np.asarray(p, float) - PIVOTE
    return PIVOTE + np.array([x * math.cos(a) + z * math.sin(a), y, -x * math.sin(a) + z * math.cos(a)])


# ---------------------------------------------------------------- propulsor encendido en la bajada: 2 s sí y 2 s no
def encendido(t):
    t0 = 49.8
    return t >= t0 and (t - t0) % 4 < 2


# ---------------------------------------------------------------- rótulos
# título: (desde, hasta, líneas)
TITULOS = [
    (6.4, 9.9, "La funda sube"),
    (10.2, 13.2, "Dentro: placas y batería"),
    (14.2, 16.9, "Y la alta tensión, en su caja"),
    (18.6, 21.4, "Despiece"),
    (22.0, 25.5, "Arriba: tapa, GPS y tarjeta"),
    (26.2, 31.0, "En medio: la electrónica"),
    (31.7, 34.6, "Abajo: funda y propulsor"),
    (36.0, 40.3, "Cámara del propulsor"),
    (40.7, 44.9, "Empuja el aire sin hélices"),
    (45.4, 48.6, "Baja en paracaídas"),
    (49.4, 54.0, "Mide mientras cae"),
]
# rótulo: desde, hasta, nombre, para qué sirve, grupo y punto de la pieza montada que señala (mm), x e y del texto (px) y lado del texto (izq o der)
ROTULOS = [
    (10.4, 13.2, "Placa B", "alimentación y medida", "Placa B", (13, -23, 62), 90, 660, "izq"),
    (10.4, 13.2, "Conector J2", "el generador se enchufa\nlo último", "Placa B", (6.5, -29, 100), 90, 330, "izq"),
    (10.4, 13.2, "Batería 18650", "da energía a todo", "batería", (24.5, -4, 98), 1830, 330, "der"),
    (10.4, 13.2, "Sensor BME280", "presión, temperatura\ny humedad", "BME280", (29.8, -2, 80), 1830, 600, "der"),
    (14.4, 16.9, "Generador", "de 12 V a miles de voltios", "generador", (-21, 3, 62), 90, 520, "izq"),
    (14.4, 16.9, "Núcleo", "3 mm de plástico alrededor\nde la alta tensión", "núcleo", (-24, -14, 50), 1830, 640, "der"),

    (22.2, 25.5, "Tapa superior", "interruptores y luces", "tapa", (-14, -28.5, 111.5), 90, 300, "izq"),
    (22.2, 25.5, "GPS", "para encontrarlo\nen el suelo", "GPS", (-22, -10, 107), 90, 520, "izq"),
    (22.2, 25.5, "Tarjeta microSD", "guarda 50 medidas\npor segundo", "microSD", (-19, -12.6, 99), 90, 770, "izq"),
    (22.2, 25.5, "Tapón de armado", "sin él, el propulsor\nno tiene corriente", "tapón", (25, -17, 113), 1830, 330, "der"),

    (26.4, 28.7, "Placa B", "alimentación\ny medida", "Placa B", (-22, -17.7, 75), 90, 300, "izq"),
    (26.4, 28.7, "Placa A", "ordenador (ESP32)\ny radio", "Placa A", (-22, 17.7, 75), 1830, 300, "der"),
    (26.4, 28.7, "Generador", "da la alta tensión", "generador", (-19, -10.5, 57), 90, 620, "izq"),
    (28.8, 31.1, "Núcleo", "sujeta las placas\ny aísla la alta tensión", "núcleo", (-29, -14, 68), 90, 620, "izq"),
    (28.8, 31.1, "Batería 18650", "da energía a todo", "batería", (18, -9.2, 95), 1830, 560, "der"),
    (28.8, 31.1, "Sensor BME280", "presión, temperatura\ny humedad", "BME280", (29.8, 3, 78), 1830, 760, "der"),

    (31.9, 34.6, "Funda", "66 mm de ancho", "funda", (-10, -31.4, 100), 90, 300, "izq"),
    (31.9, 34.6, "Varillas de acero", "aguantan el tirón\ndel paracaídas", "varillas", (0, -30.2, 104), 1830, 150, "der"),
    (31.9, 34.6, "Separador", "aleja la electrónica\ndel hilo", "separador", (26, -18, 40), 1830, 340, "der"),
    (31.9, 34.6, "Hilo y anillo", "el propulsor", "anillo", (18, -13.5, 8), 1830, 545, "der"),
    (31.9, 34.6, "Base", "conducto y laberinto", "base", (22, -24.6, 6), 1830, 750, "der"),

    (37.7, 40.4, "Hilo", "de −6 a −8 kV:\ncarga el aire", "soporte", (-16.5, 13, 22.2), 90, 300, "izq"),
    (37.7, 40.4, "Laberinto", "frena el viento\nde la caída", "base", (-29.6, 0, 20), 90, 530, "izq"),
    (37.7, 40.4, "Anillo", "a masa:\natrae los iones", "anillo", (-22.5, 0, 8), 90, 760, "izq"),
]
# frases grandes: desde, hasta, texto grande, texto pequeño, x, y (px), color
FRASES = [
    (1.2, 5.9, "66 × 115 mm", "tamaño máximo", 90, 470, "AZUL"),
    (2.0, 5.9, "322 g", "masa calculada, sin pesar", 90, 640, "AZUL"),
    (40.7, 44.9, "Los iones", "van del hilo al anillo y\nempujan el aire al pasar", 90, 330, "VERDE"),
    (42.4, 44.9, "Empuje: 1-2 mN", "calculado, hacia arriba.\nNo frena la caída", 90, 610, "AZUL"),
    (45.5, 48.7, "32,6 cm", "tela del paracaídas, extendida", 90, 330, "AZUL"),
    (45.9, 48.7, "9 m/s", "velocidad buscada.\nEs un cálculo", 90, 520, "AZUL"),
    (49.4, 54.0, "1 vez por segundo", "envía los datos por radio", 90, 250, "VERDE"),
    (49.8, 54.0, "Propulsor", "solo se enciende bajando:\n2 s sí y 2 s no", 90, 440, "AZUL"),
]
PERMISO = (50.6, 54.0, "Volar con alta tensión: solo con permiso escrito de la organización")
AVISO = "Modelo 3D. Aún sin montar ni ensayar"
ESQUEMAS = [(40.7, 45.0, "Esquema: iones y aire dibujados, sin escala"), (45.0, 54.0, "Esquema: paracaídas, cuerdas y ondas dibujados")]
# el cierre: textos y desde cuándo se ve cada uno
CIERRE = dict(titulo=54.4, formula=55.0, grafica=55.4, recta=55.8, nota=56.8)
