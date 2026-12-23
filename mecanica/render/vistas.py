# Las vistas. Lo ejecuta render.py (usa sus funciones); aquí solo se decide qué se ve y qué se rotula.
H4, V4 = (3840, 2160), (2160, 3840)


def v1():
    vista("01-exterior", -62, 14, (0, 0, 122), 285, V4, titulo="CanSat montado", etiquetas=[
        ("Cuerpo", (12, -30.7, 62), ()), ("Tapa superior", (26, -14, 113), ()), ("Interruptores S1 y S2", (-8, -21, 114), ()), ("LED D2, D3 y D10", (11, -20, 114), ()),
        ("Tapón de armado J1", (24.5, -17.6, 100), ()), ("Antena (165 mm)", (-6, 8, 145), ()), ("Mosquetón y giratorio", (0, 0, 137), ()), ("Cuerda del paracaídas", (0, 0, 215), ()),
        ("Entrada de aire del BME280", (32.5, 0, 51), ()), ("Salidas del laberinto", (28, -17, 19), ()), ("Tornillos M3", (0, -34, 41.5), ()), ("F1: no cabe", (-25.5, -26, 108), ()), ("Q1 y Q2: no caben", (3, -36, 88), ())], notas=[NOTA])


NOTA = "Lo que atraviesa la pared no es un error del dibujo: esas piezas no caben en el diseño actual (ver README)."


def translucido(nombres, c="dfe6ee", alfa=.05):
    for m, ob in OB:
        if m["nombre"] in nombres:
            ob.data.materials[0] = transparente(f"translúcido {c} {alfa}", c, alfa)


def e(texto, *refs, d=(0, 0, 0)):
    return texto, tuple(centro(*refs) + np.array(d)), refs


CASA = ("Cuerpo", "Tapa superior")
CAJA = ("Caja de alta tensión", "Tapa de la caja de alta tensión")


def v2():
    translucido(CASA, alfa=.015)
    translucido(CAJA, "8a86d8", .2)
    quita(lambda m: m["ref"] in ("Cuerda del paracaídas", "Giratorio"))
    vista("02-interior-transparente", -50, 10, (0, 0, 59), 150, H4, titulo="Interior con el cuerpo transparente", notas=[NOTA], etiquetas=[
        e("Interruptores S1 y S2", "S1", "S2"), e("LED D2, D3 y D10", "D3", d=(0, 0, 4)), e("Placa B", "Placa B", d=(12, -1, -13)), e("U3 MT3608 (12 V)", "U3", d=(0, -4, 0)), e("U7 ADS1115", "U7", d=(0, -3, 0)),
        e("Q1 y Q2 (IRF9540N)", "Q2", d=(0, -8, 0)), e("Batería 18650", "BT1", d=(7, -4, 27)), e("J1 Tapón de armado", "J1"), e("Placa separadora con ranuras de placas", "Placa separadora con ranuras de placas", d=(24, -20, -3)),
        e("Laberinto de salidas", "Laberinto de salidas", d=(-14, -25, -8)), e("Tapa inferior con rejilla", "Tapa inferior con rejilla", d=(-14, -28, 0)), e("Soporte del BME280", "Soporte del BME280", d=(0, -6, 0)),
        e("Soporte de la placa de protección U1", "Soporte de la placa de protección U1", d=(0, -5, 5)), e("F1 (fusible rearmable)", "F1", d=(-1, -7, 0)), e("Soporte del hilo", "Soporte del hilo", d=(14, -16, 0))])


def v2b():
    quita(lambda m: m["nombre"] in CASA or m["ref"] in ("Cuerda del paracaídas", "Giratorio"))
    for m, ob in OB:
        if m["nombre"].endswith("(corte)"):
            ob.hide_render = False
    vista("02b-corte", -25, 12, (0, 0, 59), 150, H4, titulo="Corte del cuerpo", etiquetas=[
        e("Tapa superior", "Tapa superior", d=(0, -26, -5)), e("Cuerpo", "Cuerpo", d=(-8, -31, -30)), e("Batería 18650", "BT1", d=(9, 0, 12)), e("Placa A", "Placa A", d=(27, 0, 10)), e("Placa B", "Placa B", d=(27, -1, -12)),
        e("U1 Protección de la batería", "U1", d=(2, 0, 4)), e("U6 BME280", "U6", d=(1, 0, 0)), e("U7 ADS1115", "U7", d=(8, -4, 0)), e("Mosquetón", "Mosquetón", d=(0, 0, 2)),
        e("Placa separadora con ranuras de placas", "Placa separadora con ranuras de placas", d=(29, -9, -3)), e("Laberinto de salidas", "Laberinto de salidas", d=(20, 22, 0)), e("Varillas de nailon", "Varillas de nailon", d=(17.5, 0, 8)),
        e("Tapa inferior con rejilla", "Tapa inferior con rejilla", d=(27, -15, 0)), e("Q1 y Q2 (IRF9540N)", "Q1", d=(4, -8, -4))])


def v2c():
    translucido(CASA, alfa=.015)
    translucido(CAJA, "8a86d8", .12)
    quita(lambda m: m["ref"] in ("Cuerda del paracaídas", "Giratorio"))
    vista("02c-interior-alta-tension", 168, 10, (0, 0, 59), 150, H4, titulo="Interior: lado de la caja de alta tensión", notas=[
        "R30-R35 no caben junto al generador: se dibujan donde ahora está la tapa de la caja. El cable de alta tensión W44 no tiene paso: atraviesa la pared.", NOTA], etiquetas=[
        e("U9 GPS BN-220", "U9", d=(-11, 0, 0)), e("Soporte del GPS", "Soporte del GPS", d=(-12, -9, -3)), e("U8 Lector microSD", "U8", d=(-13, 3, 0)), e("Soporte de la microSD", "Soporte de la microSD", d=(-13, -9, -2)),
        e("R33, R34 y R35 (330 k)", "R34", d=(-4, 0, 0)), e("R30 y R31 (1 G)", "R31", d=(-12, 0, 0)), e("Caja de alta tensión", "Caja de alta tensión", d=(-15, 9, -18))[:2] + ((),), e("U10 Generador", "U10", d=(-12, 0, -16)),
        e("Cinta de cobre", "U10", d=(-12, -4, 4)), e("Placa A", "Placa A", d=(-27, 0, 12)), e("Placa B", "Placa B", d=(-27, 0, 5)), e("U4 ESP32 (USB)", "U4", d=(-24, 4, 0)), e("Cable de alta tensión W44", "W44", d=(-9, 0, -27)),
        e("Hilo", "Hilo", d=(-20, -1, 0)), e("Anillo", "Anillo", d=(-22, 5, 0))])


FUERA4 = lambda m: m["nombre"] in CASA + ("Laberinto de salidas",) or m["ref"] in EXT + ("Tornillos M3",)


def v4():
    quita(FUERA4)
    vista("04-electronica-placa-B", -74, 10, (0, 0, 81), 106, H4, titulo="Sin el cuerpo: lado de la placa B", etiquetas=[
        e("S1 Interruptor general", "S1"), e("S2 Interruptor de radio", "S2", d=(1, 0, 0)), e("D2 LED rojo", "D2", d=(0, 0, 4)), e("D3 LED ámbar", "D3", d=(0, 0, 5)), e("D10 LED verde", "D10", d=(0, 0, 5)),
        e("F1 Fusible 1,85 A", "F1", d=(-3, -5, 0)), e("U3 Elevador MT3608", "U3", d=(-5, -4, 5)), e("U7 ADS1115", "U7", d=(6, -3, 0)), e("Q1 y Q2 (IRF9540N)", "Q1", d=(-4, -7, 0)), e("C15 y C16", "C16", d=(0, -6, 0)),
        e("J1 Tapón de armado", "J1", d=(3, -2, 0)), e("F2 Fusible 0,5 A", "F2", d=(3, -6, 0)), e("Resistencias", "R10", d=(1, -5, 0)), e("D5 a D9", "D7", d=(0, -4, 0)), e("Cable del anillo W46", "W46", d=(4, -2, 13)),
        e("C20 a C23", "C22", d=(-1, -2, 0)), e("W12 (SDA) y W13 (SCL)", "W12", d=(-2, -2, -9))])


def v4b():
    quita(FUERA4)
    vista("04b-electronica-placa-A", 74, 10, (0, 0, 81), 106, H4, titulo="Sin el cuerpo: lado de la placa A", etiquetas=[
        e("U5 Radio LoRa Ra-02", "U5", d=(6, 4, -2)), e("U4 ESP32 DevKit", "U4", d=(13, 5, -4)), e("Antena del ESP32", "U4", d=(23, 4, 3)), e("Conector USB del ESP32", "U4", d=(-22, 4, 0)), e("BZ1 Zumbador", "BZ1", d=(0, 5, 0)),
        e("AE1 Antena (W48)", "W48", d=(0, 0, 0)), e("C7", "C7", d=(0, 4, 0)), e("Q5 (BC547B)", "Q5", d=(0, 3, 0)), e("C9 y C13", "C9", d=(0, 5, 0)), e("Soporte del GPS", "Soporte del GPS", d=(-10, 9, 0)),
        e("Soporte de la placa de protección U1", "Soporte de la placa de protección U1", d=(0, 5, 4)), e("Soporte del BME280", "Soporte del BME280", d=(0, 6, -3)), e("Placa A", "Placa A", d=(-25, 0, 18)), e("Batería 18650", "BT1", d=(0, 0, 32))])


def v4c():
    quita(lambda m: not (m["ref"] in ("Placa A", "Placa B", "Soldaduras A", "Soldaduras B") or m["clase"] in ("puente", "enlace") or J["placas"].get(m["ref"])) or m["clase"] == "texto" or m["ref"] == "U6" or m["grupo"] == "U6")
    for m, ob in OB:   # las dos placas de espaldas a la cámara, una al lado de la otra
        k = lado_placa(m)
        if k == "A":
            mueve(ob, (0, 15), (-32, 0), 0, 0)
        elif k == "B":
            mueve(ob, (0, -15), (32, 0), 0, 180)
    vista("04c-placas-cara-de-soldadura", -90, 0, (0, 0, 76.5), 47, H4, titulo="Placas A y B por la cara de soldadura: puentes y enlaces", orto=True, notas=[
        "Hilos azules: puentes de cableado.csv y enlaces entre el agujero de cada cable y su patilla. Hilos negros: GND.", "Agujeros grandes: ensanchados para que un cable cruce la placa (propuesta: el diseño no deja otro paso)."],
        etiquetas=[("Placa A", (-55, 0, 107), ()), ("Placa B", (55, 0, 107), ())])


SEPARADOR = ("Placa separadora con ranuras de placas",)


def v5():
    quita(lambda m: m["nombre"] in ("Cuerpo", "Laberinto de salidas", "Tapa superior") or m["ref"] in EXT or m["clase"] in ("puente", "enlace", "texto") or (m["clase"] == "cable" and m["ref"] not in ("W44", "W46"))
          or m["ref"] in J["placas"] or m["ref"].startswith(("Placa A", "Placa B", "Soldaduras", "Soporte del GPS", "Soporte de la", "Soporte del BME", "Alojamiento", "Caja", "Tapa de la caja", "U", "R3", "S", "D", "BT", "BZ", "J1", "Tornillos")) and m["ref"] not in ("Soporte del hilo", "Soporte del anillo"))
    translucido(SEPARADOR, "d9c23a", .12)
    vista("05-propulsor", -118, 24, (0, 0, 19), 66, H4, titulo="Propulsor: hilo y anillo", notas=["El hilo de nicrom mide 0,05 mm de grueso y está dibujado a su tamaño real. Se han quitado el cuerpo y el laberinto; la placa separadora se ve transparente y los cables siguen por encima hacia las placas."], etiquetas=[
        ("Hilo de nicrom (hexágono de 126 mm)", (0, -18.2 - 1.3, 20), ()), e("Anillo de aluminio (Ø45 mm)", "Anillo", d=(12, -19, 1)), e("Soporte del hilo", "Soporte del hilo", d=(9, -17, 0)), e("Soporte del anillo", "Soporte del anillo"),
        e("Varillas y tuercas de nailon", "Varillas de nailon"), e("Cable de alta tensión W44", "W44"), ("Unión del hilo y el cable (sin decidir)", (-23.3, 0, 21.5), ()), e("Cable del anillo W46", "W46"), e("Tapa inferior con rejilla", "Tapa inferior con rejilla", d=(14, -27.5, 0)),
        ("Placa separadora", (25, -18, 42), ())])


# ---------------------------------------------------------------- despiece
def lado_placa(m):
    """'A' o 'B' si la malla va montada en esa placa."""
    r = m["ref"] or ""
    if r[-1:] in "AB" and r[:-2] in ("Placa", "Soldaduras"):
        return r[-1]
    if r in J["placas"]:
        return J["placas"][r]
    if m["clase"] in ("puente", "enlace") and m["grupo"] in ("Placa A", "Placa B"):
        return m["grupo"][-1]
    return None


def mueve(ob, de, a, dz, giro=0):
    """Lleva el punto (x, y) 'de' a 'a', sube dz y gira alrededor de la vertical."""
    ob.matrix_world = Matrix.Translation((a[0] * U, a[1] * U, dz * U)) @ Matrix.Rotation(math.radians(giro), 4, "Z") @ Matrix.Translation((-de[0] * U, -de[1] * U, 0)) @ BASE[ob.name]


def v3():
    X = 82
    C = (0, 0)
    AT = (-12.5, 0)
    T = {  # pieza: (eje propio, sitio nuevo, subida, giro)
        "Tapa inferior con rejilla": (C, C, 0, 0), "Soporte del anillo": (C, C, 14, 0), "Anillo": (C, C, 29, 0), "Varillas de nailon": (C, C, 46, 0), "Soporte del hilo": (C, C, 66, 0), "Hilo": (C, C, 76, 0),
        "Laberinto de salidas": (C, C, 98, 0), "Placa separadora con ranuras de placas": (C, C, 98, 0),
        "Caja de alta tensión": (AT, C, 116, 0), "U10": (AT, C, 166, 0), "R30": (AT, C, 175, 0), "R31": (AT, C, 178, 0), "R33": (AT, C, 176, 0), "R34": (AT, C, 176, 0), "R35": (AT, C, 176, 0),
        "Tapa de la caja de alta tensión": (AT, C, 188, 0), "Soporte de la microSD": (AT, C, 197, 0), "U8": (AT, C, 206, 0), "Soporte del GPS": ((-15, 0), C, 213, 0), "U9": ((-15, 0), C, 224, 0),
        "BZ1": (C, (0, -14), 240, 0), "S1": (C, C, 247, 0), "S2": (C, C, 247, 0), "D2": (C, C, 247, 0), "D3": (C, C, 247, 0), "D10": (C, C, 247, 0), "Tapa superior": (C, C, 268, 0), "Mosquetón": (C, C, 274, 0), "Giratorio": (C, C, 280, 0),
        "Cuerpo": (C, (-X, 0), 4, 0), "Tornillos M3": (C, (-X, 0), 4, 0), "J1": ((22, -16), (-X, 0), 142, 0),
        "Alojamiento de la celda 18650": ((14.3, 0), (X, 0), -42, 0), "BT1": ((14.3, 0), (X, 0), 6, 0), "Soporte del BME280": ((28.3, 0), (X, 0), 87, -90), "U6": ((28.3, 0), (X, 0), 107, -90),
        "Soporte de la placa de protección U1": ((28.3, 0), (X, 0), 128, -90), "U1": ((28.3, 0), (X, 0), 154, -90)}
    quita(lambda m: m["clase"] == "cable" or m["ref"] == "Cuerda del paracaídas")
    for m, ob in OB:
        k = lado_placa(m)
        if k == "A":
            mueve(ob, (0, 15), (X, 0), 206, 180)
        elif k == "B":
            mueve(ob, (0, -15), (-X, 0), 120, 0)
        else:
            t = T.get(m["ref"]) or T.get(m["grupo"])
            if t:
                mueve(ob, *t)
    sue.hide_render = True
    nom = ["Tapa inferior con rejilla", "Soporte del anillo", "Soporte del hilo", "Laberinto de salidas", "Placa separadora con ranuras de placas", "Caja de alta tensión", "Tapa de la caja de alta tensión", "Soporte de la microSD",
           "Soporte del GPS", "Tapa superior", "Cuerpo", "Alojamiento de la celda 18650", "Soporte del BME280", "Soporte de la placa de protección U1"]
    et = [(n, tuple(centro(n)), (n,), "impresa") for n in nom]
    et += [e("Anillo de aluminio", "Anillo"), e("Varillas de nailon", "Varillas de nailon"), e("Hilo de nicrom", "Hilo"), e("U10 Generador con cinta de cobre", "U10"), e("Resistencias R30-R35", "R34"), e("U8 Lector microSD", "U8"), e("U9 GPS BN-220", "U9"),
           e("BZ1 Zumbador", "BZ1"), e("S1, S2 y LED", "D3"), e("Mosquetón y giratorio", "Mosquetón"), e("J1 Tapón de armado", "J1"), e("Batería 18650", "BT1"), e("U6 BME280", "U6"), e("U1 Protección", "U1"), e("Tornillos M3", "Tornillos M3", d=(33, 0, 0)),
           e("Placa A: ESP32 y radio Ra-02", "Placa A"), e("Placa B: alimentación y medida", "Placa B")]
    vista("03-despiece", -90, 9, (0, 0, 212), 468, (3840, 3840), titulo="Despiece del CanSat", etiquetas=et, focal=130, notas=["En negrita, las 14 piezas impresas; el resto son componentes comprados. La placa A está girada para ver sus componentes. No se dibujan los cables."])


VISTAS = {"1": v1, "2": v2, "2b": v2b, "2c": v2c, "3": v3, "4": v4, "4b": v4b, "4c": v4c, "5": v5}
