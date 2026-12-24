"""Qué cambia respecto a la v4 perforada: (línea de la v4, línea nueva). variante.py comprueba que cada una aparece una sola vez."""
from variante import GROSOR

# La ranura, en mm desde el eje. La v1.1 (1,6 mm) usaba la de la v4, de 15,95 a 17,75: solo 0,1 mm libres por cada lado.
# Con 1,0 mm la ranura es 0,4 mm más ancha que la placa:
#   - la placa puede venir de 0,9 a 1,1 mm (±10 %) y la ranura puede salir hasta 0,2 mm más estrecha: en el peor caso quedan 0,1 mm;
#   - la placa se apoya en el labio de FUERA. Así los componentes se quedan en el sitio de la v1.1 (Y_OUT = 17,65) y no cambian
#     sus huecos con la funda, las varillas y la ventana del USB; lo que se gana de sitio queda por dentro, del lado de las soldaduras.
# En el modelo se dejan 0,05 mm hasta el labio de fuera, para que «apoyada» no cuente como choque.
Y_OUT, JUEGO, APOYO = 17.65, .4, .05
Y_IN = round(Y_OUT - GROSOR, 3)
RANURA = (15.95, 17.75) if abs(GROSOR - 1.6) < .01 else (round(Y_OUT + APOYO - GROSOR - JUEGO, 3), round(Y_OUT + APOYO, 3))
LABIO = max(16.1, RANURA[0] + .15)      # hasta dónde se vacía el labio de dentro, para que quepan las soldaduras

CAMBIOS = {
    # ---------------------------------------------------------------- piezas impresas: con 1,0 mm solo cambia el núcleo
    "piezas_v4": [
        ("yIn=16.1, gPl=1.5, wPl=50.8", f"yIn={Y_IN}, gPl={GROSOR}, yRan0={RANURA[0]}, yRan1={RANURA[1]}, wPl=50.8"),
        ("*y(P.yIn - 2.9, 20.6)", "*y(16.1 - 2.9, 20.6)"),
        ("*y(P.yIn - .15, P.yOut + .15)", "*y(P.yRan0, P.yRan1)"),
        ("*y(0, P.yIn), z0 - 1, z1 + 1))                       # deja sitio", f"*y(0, {LABIO}), z0 - 1, z1 + 1))                       # deja sitio"),
        ("(sy * (P.yIn + .1), sy * (P.yOut + 1.2))", "(sy * 16.2, sy * 18.8)"),
    ],
    # ---------------------------------------------------------------- componentes: grueso de la PCB, taladros de verdad e IPAK con su paso real
    "componentes_v4": [
        ("HUECO = dict(U2=2.54, U3=2.54, U4=1.5, U5=2.54, U7=2.54)", "GP = Cotas().gPl\nHUECO = dict(U2=2.54, U3=2.54, U4=.8, U5=0., U7=2.54)"),
        ("SUELTA = False      #", "SUELTA = True       #"),            # la Ra-02 se suelda sin adaptador: con él no cabe al lado del ESP32
        ("FILAS4 = 10         #", "FILAS4 = 25.25 / G  #"),            # la distancia que da Joy-it
        # C5 y C6 filtran lo que lee el ESP32 (batería y tapón): en la PCB van junto a él, y la placa B se queda más despejada
        ('A="C7 C8 C9', 'A="C5 C6 C7 C8 C9'),
        ('B="C1 C2 C3 C4 C5 C6 C12', 'B="C1 C2 C3 C4 C12'),
        ("def patilla(u, h1, gp=1.5, r=.3):", "def patilla(u, h1, gp=GP, r=.3):"),
        ('VAL.get(ref, ""), 1.5', 'VAL.get(ref, ""), GP'),
        # IPAK con su paso real (2,286 mm): en la placa perforada había que abrir las patillas a 2,54 mm
        ('return [("de pie", [(0, 0), (1, 0), (2, 0)], (G - 3.5, G + 3.5, -1.3, 1.45), 9.0), ("tumbado", [(0, 0), (1, 0), (2, 0)]',
         'return [("de pie", [(.1, 0), (1, 0), (1.9, 0)], (G - 3.5, G + 3.5, -1.3, 1.45), 9.0), ("tumbado", [(.1, 0), (1, 0), (1.9, 0)]'),
        ("-gp - SOLD, 2.0) for x in (0, G, 2 * G)]", "-gp - SOLD, 2.0) for x in (.1 * G, G, 1.9 * G)]"),
        ("-.25, 2.4, 1.3, 1.8) for x in (0, G, 2 * G)]", "-.25, 2.4, 1.3, 1.8) for x in (.1 * G, G, 1.9 * G)]"),
        ("        pun = [(u_col(c, P), z_fila(f, P)) for c in range(P.cols) for f in range(P.filas)]",
         "        import placas_pcb\n        placas_pcb.pon(W, k, Mk, P, us)\n        continue\n        pun = []"),
    ],
    # ---------------------------------------------------------------- colocación: las reglas nuevas están en colocar_pcb.py
    "colocar_v4": [
        ("    rp = np.cumsum([0] + [len(redes[r]) for r in nom])", "    nom += extra(redes, ix)\n    rp = np.cumsum([0] + [len(redes[r]) for r in nom])"),
        ('.7 if r in ("+3V3", "VBIAS", "+5V") else 1. for r in nom]', '.7 if r in ("+3V3", "VBIAS", "+5V") else PESO.get(r, 1.) for r in nom]'),
        ('top = np.array([P.zPl1 - G if r in fuera and r != "GND" else 0. for r in nom])', 'top = np.array([P.zPl1 - G if r in fuera and r != "GND" or r in SUBE else 0. for r in nom])'),
        ("np.random.randint(2, cols - 2), np.random.randint(3, filas - 2)", "np.random.randint(8, cols - 8), np.random.randint(16, filas - 8)"),
        ("REJILLA = 1 ", "REJILLA = 4 "),
    ],
    # ---------------------------------------------------------------- la copia del modelo que se guarda en disco: se rehace si cambia algo de aquí
    "mundo_v4": [
        ("(AQUI.parent / \"componentes.py\").read_bytes())", "(AQUI.parent / \"componentes.py\").read_bytes(), __import__(\"placas_pcb\").clave())"),
    ],
    # ---------------------------------------------------------------- comprobaciones: las uniones son pistas, no puentes
    "comprobar_v4": [
        ("""    for h in H:
        une_((h["placa"], *h["a"]), (h["placa"], *h["b"]))
""", """    for g in H or __import__("placas_pcb").unidos(P, pines, L):       # agujeros que une el cobre de la PCB
        for a, b in zip(g, g[1:]):
            une_(a, b)
"""),
        ('("Placa en su carril", "fr4", "nucleo", .1, "grueso de la placa: 1,5 mm (Reichelt)")',
         '("Placa en su carril", "fr4", "nucleo", .04, "va apoyada en el labio de fuera, dibujada a 0,05 mm; por dentro quedan 0,35 mm. Placas de 0,9 a 1,1 mm y ranuras más estrechas: solucion-pcb-carril.csv")'),
        ('U5=("adaptador de 27,7 x 20,4 mm, de otro vendedor", 1.0)', 'U5=("16 x 17 x 3,2 mm, hoja de datos de Ai-Thinker", .3)'),
        ('"Soldaduras y puentes con la caja de alta tensión"', '"Soldaduras con la caja de alta tensión"'),
        # J2, el conector del generador: sus dos mitades unen W42 con W42-gen y W43 con W43-gen
        ('une_("BT1.2", "U1.2"), une_("U10.4", "U10.2")', 'une_("BT1.2", "U1.2"), une_("U10.4", "U10.2"), une_("J2H.1", "J2M.1"), une_("J2H.2", "J2M.2")'),
        ('                 ("J1", "J1 puente")):', '                 ("J1", "J1 puente"), ("J2H", "J2M")):'),
        ('ZONAS = [       #', 'ZONAS = [\n    ("Conector del generador (J2) con todo lo demás", "J2", "no J2", .5, "macho dibujado con 5,5 x 4,2 mm, más de lo que dan los distribuidores; hay que medirlo"),       #'),
        ('        "tapa": es("S1",', '        "J2": es("J2H", "J2M"), "no J2": [s for s in S if s.ref not in ("J2H", "J2M") and s.tipo != "conductor"],\n        "tapa": es("S1",'),
        ('DUDA = dict(', 'DUDA = dict(J2M=("sobre de 9,0 x 5,5 x 4,2 mm, supuesto", .5), '),
        ('JUNTAS = dict(', 'JUNTAS = dict(J2M=("J2M", "J2H"), '),
        ("(s.hi > lo).all() and frozenset((s.ref, r)) not in U", "(s.hi > lo).all() and not any(frozenset((s.ref, q)) in U for q in JUNTAS.get(r, (r,)))"),
        ("""    f = contorno([s for s in movida("S2",""", """    c("El conector J2, 2,5 mm movido hacia la funda", movida("J2M", (1.0, -2.3, 0)), {"J2M"})
    c("El conector J2, 5 mm movido hacia la placa B", movida("J2M", (0, 5., 0)), {"J2M"})
    L2 = [dict(w, a={"J2M.1": "J2M.2", "J2M.2": "J2M.1"}.get(w["a"], w["a"])) for w in L]
    f = redes(P, pos, pines, L2, __import__("placas_pcb").unidos(P, pines, L))[0]
    pr.append(("El conector J2 con sus dos hilos cambiados", "redes", (len(f), f"{f[0][0]} {f[0][1]}" if f else "")))
    f = contorno([s for s in movida("S2","""),
        ("""    f = [x for x in alta_tension(S2, P, zmax=60.) if x[3] < LIM_AT]""", """    q, r = [next((s.lo + s.hi) / 2 for s in S if s.ref == n) for n in ("J2H", "HV_S1")]
    f = [x for x in alta_tension(movida("J2H", tuple(r - q + (0, 0, 8.))), P, zmax=70.) if x[3] < LIM_AT and "J2H" in x[:2]]
    pr.append(("El conector J2, metido en la caja de alta tensión", "alta tensión", (len(f), f"{f[0][0]} a {f[0][1]}: {f[0][3]} mm de PLA" if f else "")))
    f = [x for x in alta_tension(S2, P, zmax=60.) if x[3] < LIM_AT]"""),
        ("""    c("Un puente (PA010) corrido 1 mm", movida("PA010", (1.0, 0, 0)), {"PA010"})""",
         """    c("La placa A, 0,5 mm movida hacia fuera", movida("Placa A", (0, .5, 0)), {"Placa A"})
    c("Un componente (C1) 1,5 mm más alto", movida("C1", (0, -1.5, 0)), {"C1"})"""),
        ("""    H2 = [h for h in H if h is not H[20]]""", """    H = __import__("placas_pcb").unidos(P, pines, L)
    g, o = [i for i, x in enumerate(H) if len(x) > 2][:2]
    H2 = [x[1:] if i == g else x for i, x in enumerate(H)]"""),
        ("""f"Falta un puente ({H[20]['id']})\"""", """f"Falta una pista (agujero {H[g][0]})\""""),
        ("""    H2 = copy.copy(H)
    H2[20] = dict(H[20], b=next(h for h in H if h["placa"] == H[20]["placa"] and h["red"] != H[20]["red"])["a"])""", """    H2 = H + [[H[g][0], H[o][0]]]"""),
        ("""f"Un puente soldado en el agujero de otra red ({H[20]['id']})\"""", """f"Dos pistas de redes distintas que se tocan ({H[g][0]} y {H[o][0]})\""""),
    ],
    # ---------------------------------------------------------------- resistencia, masa y coste
    "resistencia_v4": [
        ('"Placa perforada: flexión entre carriles (FR4: 300 MPa)", flexion(plc * 47.0 / 8, 61.0, 1.5)', '"PCB: flexión entre carriles (FR4: 300 MPa)", flexion(plc * 49.9 / 8, 61.0, P.gPl)'),
    ],
    "masa_v4": [
        ("""    fr = vol(lambda s: s.mat == "fr4") * FR4 + vol(lambda s: s.ref in ("Placa A", "Placa B") and s.mat == "cobre") * COBRE
    ad("Electronica", "Dos placas perforadas de 50,8 x 61 mm", fr * .93, fr, fr * 1.1, "Modelo: FR4 de 1,5 mm con sus agujeros")""",
         """    fr, cu, bz = vol(lambda s: s.mat == "fr4") * FR4, *__import__("placas_pcb").pesa(P)
    ad("Electronica", f"Dos PCB de 50,8 x 61 x {P.gPl:.1f} mm".replace(".", ","), fr * .9 + cu * .85 + bz * .7, fr + cu + bz, fr * 1.1 + cu * 1.15 + bz * 1.5, f"Modelo: FR4 {fr:.1f} g (±10 % de grueso), cobre de 35 µm {cu:.1f} g, barniz y letras {bz:.1f} g")"""),
        ('"Soldaduras, puentes, cables y antena"', '"Soldaduras, cables y antena"'),
        ('soldadura {so:.1f} g, puentes {pu:.1f} g, cables', 'soldadura {so:.1f} g, cables'),
        # la radio va sin adaptador y con su latiguillo, que en la v4 no se contaba
        ('VIEJO = {"Placa', 'VIEJO = {"Radio Ra-02 con adaptador", "Placa'),
        ("""    ac = vol(lambda s: s.ref.startswith(("Tuercas M3",""", """    ad("Electronica", "Radio Ra-02, sin adaptador", .4, .5, .6, "Hoja de datos de Ai-Thinker: 0,45 g")
    ad("Electronica", "Latiguillo IPEX de la radio", .2, .3, .6, "Supuesto: 50 mm de cable coaxial de 1,1 a 1,4 mm y su clavija; [PENDIENTE: pesarlo]")
    ac = vol(lambda s: s.ref.startswith(("Tuercas M3","""),
        ("CABLE = {.85: 6.0e-3,", "CABLE = {.45: 1.35e-3, .85: 6.0e-3,"),       # 28 AWG: sale de la masa que da RS para el conjunto de 425 mm
        ("""    ci = vol(lambda s: s.ref == "Cinta de cobre") * COBRE""", """    ad("Electronica", "J2, conector del generador", .1, .2, .4, "Hoja de Molex: 0,05 g el macho sin contactos; el resto, calculado con el conjunto de 425 mm de RS; [PENDIENTE: pesarlo]")
    ci = vol(lambda s: s.ref == "Cinta de cobre") * COBRE"""),
        # el coste sale entero de la lista de materiales: así hay una sola cifra
        ("""    antes = 332.48
    c = antes + sum(a + b for _, a, b, *_ in COSTE)
    print(f"  coste de lo que vuela: {antes:.2f} -> {c:.2f} €")""", """    G_, c = __import__("precio_pcb").lista()
    print(f"  coste de lo que vuela, sumado de hardware/lista-de-materiales.csv: {c:.2f} €")"""),
        ('["pieza", "se_suma_eur", "se_quita_eur", "nota", "enlace"], [["Lo que vuela hoy (lista de materiales)", antes, 0., "", ""], *[[a, round(b, 2), round(float(d), 2), n, e] for a, b, d, n, e in COSTE], ["TOTAL", round(c, 2), "", "límite: 500 €; sin envíos ni aduanas", ""]]',
         '["grupo", "piezas", "coste_eur", "nota"], [*G_, ["TOTAL", "", round(c, 2), "límite: 500 €; sin envíos ni aduanas. Es la suma de las líneas con vuela = si de hardware/lista-de-materiales.csv"]]'),
    ],
    # ---------------------------------------------------------------- cables: que dejen libre el paso por el que entra la microSD
    "rutas_v4": [
        # los dos puentes del BME280 se hacen con el mismo cable de silicona que los demás: así no hay que comprar el carrete de hilo Kynar
        ('RP if w["id"] in ("M01", "M02") else R30', 'R30'),
        ('b="U6.1", red="+3V3", color="puente")', 'b="U6.1", red="+3V3", color="cable_rojo")'),
        ('b="U6.2", red="GND", color="puente")', 'b="U6.2", red="GND", color="cable_negro")'),
        # el puente M01 del BME280 sale un poco más hacia dentro: así no pasa por delante de la soldadura de W34
        ("np.asarray(d, float) / np.linalg.norm(d), .8))\n\n\nVOX", "np.asarray(d, float) / np.linalg.norm(d), 1.4 if w[\"id\"] == \"M01\" else .8))\n\n\nVOX"),
        # los cables se quedan 0,2 mm más lejos de la funda: sin esto W33 pasaba a 0,16 mm de ella
        ("vol[np.hypot(X, Y) > 31.75] = True", "vol[np.hypot(X, Y) > 31.55] = True"),
        ("for m in solidos], VOX, DIM)", "for m in solidos], VOX, DIM, 31.55)"),
        # J2: las dos mitades de la placa ya tienen su curva; los demás cables las esquivan
        ("    return traza_cables(P, L, sol, vueltas)", '''    F = __import__("conector").curvas(L)
    sol += [barrido(w["pts"][2:-2], w["r"], 8) for w in F]
    return traza_cables(P, [w for w in L if "pts" not in w], sol, vueltas) + F'''),
        # y las del generador salen 1,3 mm rectas del conector, y se tensan menos que las demás: les sobra cable y su funda es más rígida
        ("p + d * pel * .7, p + d * (pel + .7)])", 'p + d * pel * .7, p + d * (pel + (1.3 if w["id"].endswith("-gen") and d[0] > .9 else .7))])'),
        ("        F[k] += tension * (", "        F[k] += np.where(np.abs(R[k] - .45) < 1e-6, .05, tension)[:, None] * ("),
        ("lambda R: np.where(R > .5, 3.3, 2.6) * R, .4,", "lambda R: np.where(R > .5, 3.3, np.where(np.abs(R - .45) < 1e-6, 5., 2.6)) * R, .4,"),
        ('    sol += [barrido(h["pts"][::2]', '    sol.append(pz.caja(-32, -21.3, -11.7, 11.7, 97.1, 101.1))\n    sol += [barrido(h["pts"][::2]'),
    ],
    # ---------------------------------------------------------------- imágenes: se añaden las pistas y las letras
    "escena_v4": [
        ("    P, W, L, H, pines, S = mu.carga()", "    P, W, L, H, pines, S = mu.carga()\n    S = S + __import__(\"placas_pcb\").dibujo(P)"),
    ],
    # ---------------------------------------------------------------- montaje: el soldador se prueba cada 7,5 grados y no cada 15
    "montaje_v4": [
        ("np.radians((-75, -55, -40, -25, -10, 0, 10, 25, 40, 55, 75)) for a in np.radians(np.arange(0, 360, 15))]", "np.radians((-75, -65, -55, -47.5, -40, -32.5, -25, -17.5, -10, 0, 10, 17.5, 25, 32.5, 40, 47.5, 55, 65, 75)) for a in np.radians(np.arange(0, 360, 7.5))]"),
        # J2: la hembra se suelda en la mesa, con la placa B; el macho se enchufa al final del paso 25, antes de la funda
        ("(*range(5, 32), *range(36, 42), 48)", "(*range(5, 32), *range(36, 44), 48)"),
        ('"W35", "W42", "W43", "W45"', '"W35", "W42-gen", "W43-gen", "W45"'),
        ('or e in ("BT1.1", "X1.2"):', 'or e in ("BT1.1", "X1.2") or e.startswith("J2"):'),
        ('"BZ1", "J1", "Placa A", "Placa B", "U8", "Tarjeta microSD"] +', '"BZ1", "J1", "Placa A", "Placa B", "J2H", "U8", "Tarjeta microSD"] +'),
        ('{"Placa B"}, z(-15)', '{"Placa B", "J2H"}, z(-15)'),
        ('"J1 puente", "W46") and not', '"J1 puente", "W46", "J2H", "J2M") and not'),        # mientras se suelda, J2 está abierto y se aparta con el dedo
        ('        ("Funda", {"Cuerpo (funda)"}', '        ("Enchufar el generador (J2)", {"J2M"}, [tuple(__import__("conector").eje()[0] * 6 - __import__("conector").eje()[1] * 14), tuple(__import__("conector").eje()[0] * 6), (0, 0, 0)], "La última conexión, con el mentor: sin celda, sin USB y con el tapón quitado. El macho entra de lado en la hembra."),\n        ("Funda", {"Cuerpo (funda)"}'),
        ("        n += 1\n        if isinstance(que, str):", "        n = n + .5 if nombre.startswith(\"Enchufar\") else int(n) + 1        # el 25,5 es el final del paso 25\n        if isinstance(que, str):"),
        ("{r[0]:2d} {r[1][:12]", "{r[0]!s:>4} {r[1][:12]"),
        ("Se apoya en el tope de la tapa. Se sueldan", "Se apoya en el tope de la tapa. Los nueve cables entre placas salen rectos y en orden. Se sueldan"),
    ],
}
