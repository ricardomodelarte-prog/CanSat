# Las vistas de la v4. Lo ejecuta render_v4.py con las funciones de ../render.py; aquí solo se decide qué se ve y qué se rotula.
H4, V4 = (3840, 2160), (2160, 3840)
CASA = ("Cuerpo (funda)", "Tapa superior", "Tapita de la celda")
PROPUESTA = "Propuesta v4 dibujada con los mismos sólidos que se han comprobado. No hay nada impreso ni montado."


def translucido(nombres, c="dfe6ee", alfa=.05):
    for m, ob in OB:
        if m["ref"] in nombres and m["clase"] != "texto":
            ob.data.materials[0] = transparente(f"translúcido {c} {alfa}", c, alfa)


def e(texto, *refs, d=(0, 0, 0)):
    return texto, tuple(centro(*refs) + np.array(d)), refs


def corte(k):
    """Enseña la mitad que queda al cortar por y = 0 ('cy') o por x = 0 ('cx')."""
    for m, ob in OB:
        if m.get("de") == k:
            ob.hide_render = False
        elif m["clase"] != "texto" and m.get(k) != "entera":
            ob.hide_render = True


def sin_textos():
    quita(lambda m: m["clase"] == "texto")


def v1():
    sin_textos()
    vista("01-exterior", -58, 26, (0, 0, 76), 194, V4, titulo="CanSat v4 montado", notas=[PROPUESTA], etiquetas=[
        e("Cuerpo (funda): sale tirando hacia arriba", "Cuerpo (funda)", d=(16, -28, -5)), e("Tuercas de ojo M3 (acero)", "Tuerca de ojo -y", d=(3, -2, 2)), e("Brida del paracaídas", "Brida del paracaídas", d=(0, -12, 0)),
        e("Tapita de la celda", "Tapita de la celda", d=(8, 0, 2)), e("S1 Interruptor general", "S1"), e("S2 Interruptor de radio", "S2"), e("J1 Tapón de armado", "J1 puente"), e("Antena (W48)", "W48"),
        ("Aire del BME280", (32.9, -2.5, 79.7), ()), ("Salidas de aire del propulsor", (17.5, -28, 19), ()), e("LED D2 y D3", "D3")])


def v2():
    sin_textos()
    translucido(CASA, alfa=.015)
    translucido(("Núcleo", "Tapa de la caja de alta tensión"), "7fa6e0", .12)
    quita(lambda m: m["ref"] == "Brida del paracaídas")
    vista("02-interior-transparente", -48, 9, (0, 0, 68), 160, H4, titulo="Interior: lado de la placa B y la batería", notas=[PROPUESTA], etiquetas=[
        e("Varilla M3 de acero", "Varilla M3 -y", d=(0, -1, -2)), e("Placa B: alimentación y medida", "Placa B", d=(-20, -1, 20)), e("U3 Elevador de 12 V", "U3"), e("U7 ADS1115", "U7"), e("Q1 y Q2 (IPAK)", "Q1"), e("F1 Fusible rearmable", "F1"),
        e("Batería 18650", "BT1", d=(6, -5, 20)), e("U6 BME280", "U6"), e("U1 Protección", "U1"), e("Separador", "Separador", d=(18, -25, 0)), e("Base del conducto", "Base del conducto", d=(18, -25, -14)), e("Tuerca de ojo", "Tuerca de ojo -y"),
        e("J1 Tapón de armado", "J1", d=(0, 0, 2)), ("Núcleo (de una pieza)", (27, -19, 58), ())])


def v2b():
    sin_textos()
    translucido(CASA, alfa=.015)
    translucido(("Núcleo", "Tapa de la caja de alta tensión"), "7fa6e0", .10)
    quita(lambda m: m["ref"] == "Brida del paracaídas")
    vista("03-interior-alta-tension", 166, 9, (0, 0, 68), 160, H4, titulo="Interior: lado de la caja de alta tensión", notas=[
        "Todo lo que lleva alta tensión está dentro de paredes de 3 mm de PLA o a más de 20 mm de lo demás. " + PROPUESTA], etiquetas=[
        e("R30 (1 GΩ)", "R30"), e("R31 (1 GΩ)", "R31"), e("U10 Generador", "U10", d=(-12, 0, -14)), e("Cinta de cobre (a GND por W47)", "Cinta de cobre", d=(-12, 0, 6)), e("R33 a R35 (330 kΩ)", "R34"), e("W44 (se enchufa)", "W44"),
        e("U8 Lector microSD", "U8"), e("U9 GPS BN-220", "U9"), e("Placa A: ESP32 y radio", "Placa A", d=(-20, 1, 0)), e("Placa B", "Placa B", d=(-24, -1, 0)), e("Hilo de nicrom", "Hilo X1"), e("Anillo de aluminio", "Anillo X1"),
        e("U4 ESP32", "U4"), e("Varilla M3 de acero", "Varilla M3 +y")])


def v3():
    sin_textos()
    corte("cy")
    quita(lambda m: m["ref"] == "Brida del paracaídas")
    vista("04-corte-por-el-eje", -90, 6, (0, 0, 68), 160, H4, titulo="Corte por el eje: caja de alta tensión y batería", notas=["Se ha quitado la mitad de delante de todas las piezas. " + PROPUESTA], etiquetas=[
        e("Cuerpo (funda)", "Cuerpo (funda)", d=(32, -14, -6)), ("Tapa superior", (-10, 0, 112), ()), e("Batería 18650", "BT1", d=(0, -4, 0)), e("Contacto +", "Contacto +"), e("Contacto - (tira de níquel)", "Contacto -"), e("U10 Generador", "U10", d=(0, -5, 0)),
        e("Canal de R30 y R31", "R30"), ("3 mm de PLA macizo", (-22.9, 0, 66), ()), e("R33 a R35", "R34"), e("W44 y su enchufe", "W44", d=(0, 0, -8)), ("Hilo de nicrom", (-8, 9, 21.9), ()), e("Anillo de aluminio", "Anillo X1", d=(20, 0, 0)),
        e("Base con laberinto", "Base del conducto", d=(-29, 0, -4)), e("U8 microSD y U9 GPS", "U9"), e("U6 BME280", "U6"), e("U1 Protección", "U1"), e("Separador", "Separador", d=(12, 0, 0))])


def v4():
    sin_textos()
    corte("cx")
    for m, ob in OB:
        if m["ref"] == "Brida del paracaídas":
            ob.hide_render = bool(m.get("de"))
    vista("05-corte-por-las-varillas", 0, 7, (0, 0, 86), 194, H4, titulo="Corte por las dos varillas: por dónde va el tirón del paracaídas", notas=[
        "El tirón va de la brida a las tuercas de ojo y baja por el acero hasta las tuercas de la base. El PLA queda apretado entre tuercas. La brida se dibuja plegada. " + PROPUESTA], etiquetas=[
        e("Brida del paracaídas", "Brida del paracaídas", d=(0, 8, 10)), e("Tuerca de ojo M3", "Tuerca de ojo +y"), e("Tuerca de ojo M3", "Tuerca de ojo -y"), e("Varilla M3 de acero (118,8 mm)", "Varilla M3 +y", d=(0, 0, 10)), e("Varilla M3 de acero (118,8 mm)", "Varilla M3 -y", d=(0, 0, 10)),
        ("Tuerca sobre el separador", (0, 31, 44.8), ()), ("Tuerca sobre el separador", (0, -31, 44.8), ()), ("Tuerca de abajo", (0, 31, 1.4), ()), ("Tuerca de abajo", (0, -31, 1.4), ()),
        ("Funda aislante de PLA", (0, 25, 24), ("Base del conducto",)), ("Funda aislante de PLA", (0, -25, 24), ("Base del conducto",)), e("Placa A", "Placa A", d=(0, 0, -16)), e("Placa B", "Placa B", d=(0, 0, -16)), e("Separador", "Separador", d=(0, 14, 0))])


VARI = lambda m: m["grupo"] in ("Varillas", "Paracaídas")


def v5():
    sin_textos()
    quita(lambda m: not (VARI(m) or m["ref"] in ("Base del conducto", "Separador", "Tapa superior", "Cuerpo (funda)", "W50", "W51")))
    translucido(("Cuerpo (funda)",), alfa=.02)
    translucido(("Tapa superior", "Separador", "Base del conducto"), "f0b060", .16)
    vista("06-varillas-y-enganche", -28, 14, (0, 0, 79), 214, V4, titulo="Varillas y enganche", notas=[
        "Las dos varillas van unidas a GND con un terminal y un cable cada una (W50 y W51). La brida se dibuja plegada: abierta, cada rama mide 150 mm o más. " + PROPUESTA], etiquetas=[
        e("Brida del paracaídas (plegada)", "Brida del paracaídas", d=(0, -10, 0)), e("Tuerca de ojo", "Tuerca de ojo +y", d=(0, 3, 0)), ("Orejas del cuerpo", (7, -29, 115), ()), e("Varilla M3 de acero", "Varilla M3 -y", d=(0, 0, 18)), e("Varilla M3 de acero", "Varilla M3 +y", d=(0, 0, 25)),
        e("Terminal de masa", "Terminal de masa -y"), ("Tuerca de en medio", (0, 28.7, 44.8), ("Tuercas M3 +y",)), ("Tuerca de abajo", (0, -28.7, 1.4), ("Tuercas M3 -y",)), ("Separador", (22, -20, 41.5), ()),
        ("Columna aislante", (3, -32, 22), ()), ("Base del conducto", (26, -18, 3), ()), ("Tapa superior", (24, -16, 112), ())])


# ---------------------------------------------------------------- las dos caras de cada placa
def placa(k, delante):
    sin_textos()
    quita(lambda m: m["grupo"] != "Placa " + k)
    sue.hide_render = True
    s = 1 if k == "A" else -1
    n = {"A": "07" if delante else "08", "B": "09" if delante else "10"}[k]
    cara = "cara de los componentes" if delante else "cara de las soldaduras y los puentes"
    nombre = f"{n}-placa-{k}-{'componentes' if delante else 'soldaduras'}"
    vista(nombre, 90 * s * (1 if delante else -1), 0, (0, s * 17, 73.6), 72, (3400, 3840), orto=True, titulo=f"Placa {k}: {cara}", notas=[
        "20 × 24 agujeros (50,8 × 61 mm), paso de 2,54 mm. Columnas de 0 a 19 y filas de 0 a 23, como en solucion-puentes.csv. " +
        ("Los hilos que cuelgan de la placa no se dibujan." if delante else "Vista por detrás: las columnas van al revés. Azul: puentes de 0,5 mm. Negro: GND.")])
    # nombres de los componentes y números de columna y fila: los pinta rotular_v4.py
    pan = lambda x, z: (lambda q: (q.x, 1 - q.y))(world_to_camera_view(sc, cam, Vector((x, s * 17, z)) * U))
    mar = []
    for r in J["placas"]:
        if J["placas"][r] == k and delante:
            c = [centro_mat(r)[i] for i in (0, 2)]
            mar.append((r, *pan(*c), "ref"))
    for c in range(20):
        mar.append((str(c), *pan(-s * (c - 9.5) * 2.54, 43.1 + 24 * 2.54 + 1.4), "num"))
    for f_ in range(24):
        for lado in (-1, 1):
            mar.append((str(f_), *pan(lado * (25.4 + 1.6), 43.1 + (23.5 - f_) * 2.54), "num"))
    fj = AQUI / "salida/crudas" / f"{nombre}.json"
    d = json.load(fj.open(encoding="utf-8"))
    d["marcas"] = mar
    json.dump(d, fj.open("w", encoding="utf-8"), ensure_ascii=False)


def centro_mat(r):
    """Centro del cuerpo de un componente, sin contar sus patillas."""
    lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    for m, ob in OB:
        if m["ref"] == r and m["clase"] == "componente" and m["mat"] != "estano":
            v = D[m["k"] + "v"]
            lo, hi = np.minimum(lo, v.min(0)), np.maximum(hi, v.max(0))
    return (lo + hi) / 2


VISTAS_PLACA = {"7": ("A", True), "8": ("A", False), "9": ("B", True), "10": ("B", False)}


# ---------------------------------------------------------------- despiece
def mueve(ob, de, a, dz, giro=0):
    """Lleva el punto (x, y) 'de' a 'a', sube dz y gira alrededor de la vertical."""
    ob.matrix_world = Matrix.Translation((a[0] * U, a[1] * U, dz * U)) @ Matrix.Rotation(math.radians(giro), 4, "Z") @ Matrix.Translation((-de[0] * U, -de[1] * U, 0)) @ BASE[ob.name]


def v6():
    X, C = 92, (0, 0)
    ARR = 178
    T = {"Base del conducto": (C, C, 0, 0), "Anillo X1": (C, C, 44, 0), "Soporte del hilo": (C, C, 50, 0), "Hilo X1": (C, C, 50, 0), "Varillas de nailon": (C, C, 50, 0), "Tuercas de nailon": (C, C, 50, 0), "Separador": (C, C, 56, 0),
         "R33": (C, C, 66, 0), "R34": (C, C, 66, 0), "R35": (C, C, 66, 0), "Núcleo": (C, C, 82, 0), "R30": (C, C, 150, 0), "R31": (C, C, 150, 0), "U10": (C, C, 152, 0), "Cinta de cobre": (C, C, 152, 0), "Tapa de la caja de alta tensión": (C, C, 158, 0),
         "U8": (C, C, 166, 0), "Tarjeta microSD": (C, C, 166, 0), "U9": (C, C, ARR - 4, 0), "Tapa superior": (C, C, 184, 0), "S1": (C, C, 196, 0), "S2": (C, C, 196, 0), "D2": (C, C, 196, 0), "D3": (C, C, 196, 0), "D10": (C, C, 196, 0), "BZ1": (C, C, 196, 0),
         "J1": (C, C, 196, 0), "J1 puente": (C, C, 202, 0), "Tuercas de la tapita": (C, C, 172, 0), "Tapita de la celda": (C, C, 206, 0), "Contacto +": (C, C, 200, 0), "Tornillos de la tapita": (C, C, 218, 0),
         "BT1": ((16.7, 0), (X, 0), -20, 0), "Contacto -": ((16.7, 0), (X, 0), -28, 0), "U1": ((29, 0), (X, 0), 66, -90), "U6": ((29, 0), (X, 0), 66, -90), "Cuerpo (funda)": (C, (-X, 0), 0, 0),
         "Varilla M3 +y": ((0, 28.7), (48, 0), 20, 0), "Tuercas M3 +y": ((0, 28.7), (48, 0), 20, 0), "Terminal de masa +y": ((0, 28.7), (48, 0), 24, 0), "Tuerca de ojo +y": ((0, 28.7), (48, 0), 28, 0),
         "Varilla M3 -y": ((0, -28.7), (-48, 0), 20, 0), "Tuercas M3 -y": ((0, -28.7), (-48, 0), 20, 0), "Terminal de masa -y": ((0, -28.7), (-48, 0), 24, 0), "Tuerca de ojo -y": ((0, -28.7), (-48, 0), 28, 0)}
    sin_textos()
    quita(lambda m: m["clase"] == "cable" or m["ref"] == "Brida del paracaídas" or m["grupo"] == "Alta tensión")
    for m, ob in OB:
        if m["grupo"] == "Placa A":
            mueve(ob, (0, 17), (X, 0), 150, 180)
        elif m["grupo"] == "Placa B":
            mueve(ob, (0, -17), (-X, 0), 150, 0)
        elif m["ref"] in T:
            mueve(ob, *T[m["ref"]])
    sue.hide_render = True
    nom = ["Base del conducto", "Soporte del hilo", "Separador", "Núcleo", "Tapa de la caja de alta tensión", "Tapa superior", "Tapita de la celda", "Cuerpo (funda)"]
    et = [(n, tuple(centro(n, clase="impresa")), (n,), "impresa") for n in nom]
    et += [e("Anillo de aluminio", "Anillo X1"), ("Hilo de nicrom", (0, 9, 73), ()), e("U10 Generador", "U10"), e("R33 a R35", "R34"), e("R30 y R31", "R30"), e("U8 Lector microSD", "U8"), e("U9 GPS BN-220", "U9"), e("BZ1 Zumbador", "BZ1"), e("S1", "S1"), e("S2", "S2"),
           e("J1 Tapón de armado", "J1 puente"), e("Batería 18650", "BT1"), e("U6 BME280", "U6"), e("U1 Protección", "U1"), e("Varillas M3 de acero", "Varilla M3 +y"), e("Varillas M3 de acero", "Varilla M3 -y"), e("Tuerca de ojo", "Tuerca de ojo +y"), e("Tuerca de ojo", "Tuerca de ojo -y"),
           e("Placa A: ESP32 y radio Ra-02", "Placa A"), e("Placa B", "Placa B"), e("Varillas de nailon", "Varillas de nailon", d=(0, 0, 6))]
    et = [("Tapa de la caja", *x[1:]) if x[0] == "Tapa de la caja de alta tensión" else x for x in et]
    vista("11-despiece", -90, 9, (0, 0, 168), 372, (3840, 3840), titulo="Despiece de la v4", etiquetas=et, focal=130, notas=["En negrita, las 8 piezas impresas. La placa A está girada para ver sus componentes. No se dibujan los cables ni la brida. " + PROPUESTA])


def v12():
    sin_textos()
    quita(lambda m: not (m["ref"] in ("Base del conducto", "Soporte del hilo", "Anillo X1", "Hilo X1", "Varillas de nailon", "Tuercas de nailon", "W44", "W46", "Separador") or m["grupo"] == "Varillas"))
    translucido(("Separador",), "a8d060", .10)
    vista("12-propulsor", -128, 32, (0, 0, 27), 88, H4, titulo="Propulsor: hilo, anillo y enchufe", notas=["El hilo de nicrom mide 0,05 mm y está dibujado a su tamaño. El separador se ve transparente. " + PROPUESTA], etiquetas=[
        e("W44: cable de alta tensión", "W44", d=(0, 0, 6)), ("Enchufe torneado en su columna", (-23.2, 0, 23), ("Hilo X1", "Soporte del hilo")), e("Hilo de nicrom", "Hilo X1", d=(4, -18, -2)), e("Anillo de aluminio", "Anillo X1", d=(-10, -20, 0)), e("Soporte del hilo", "Soporte del hilo", d=(-18, -10, -4)),
        e("Funda aislante de la varilla", "Base del conducto", d=(0, -29, 10)), e("W46: cable del anillo, por su canal", "W46", d=(0, 0, 8)), e("Varilla M3 de acero a GND", "Varilla M3 -y", d=(0, 0, -10)), e("Base del conducto", "Base del conducto", d=(-29, -12, -12)), ("Separador", (-24, 8, 43), ())])


VISTAS = {"1": v1, "2": v2, "2b": v2b, "3": v3, "4": v4, "5": v5, **{k: (lambda a=a: placa(*a)) for k, a in VISTAS_PLACA.items()}, "6": v6, "12": v12}
