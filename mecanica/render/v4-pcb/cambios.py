"""Qué cambia respecto a la v4 perforada: (línea de la v4, línea nueva). variante.py comprueba que cada una aparece una sola vez."""
from variante import GROSOR

# La ranura de la v4 va de 15,95 a 17,75 mm del eje (1,8 mm, para la placa perforada de 1,5 mm). La PCB de 1,6 mm entra en
# la misma ranura, centrada: 0,1 mm libres por cada lado. Con otro grosor, la ranura se rehace con el hueco de la v4 (0,15 mm).
MISMA = abs(GROSOR - 1.6) < .01
Y_IN = 16.05 if MISMA else 16.1
RANURA = (15.95, 17.75) if MISMA else (15.95, round(Y_IN + GROSOR + .15, 3))

CAMBIOS = {
    # ---------------------------------------------------------------- piezas impresas: con 1,6 mm, ninguna cambia
    "piezas_v4": [
        ("yIn=16.1, gPl=1.5, wPl=50.8", f"yIn={Y_IN}, gPl={GROSOR}, wPl=50.8"),
        ("*y(P.yIn - 2.9, 20.6)", "*y(16.1 - 2.9, 20.6)"),
        ("*y(P.yIn - .15, P.yOut + .15)", f"*y({RANURA[0]}, {RANURA[1]})"),
        ("*y(0, P.yIn), z0 - 1, z1 + 1))                       # deja sitio", "*y(0, 16.1), z0 - 1, z1 + 1))                       # deja sitio"),
        ("(sy * (P.yIn + .1), sy * (P.yOut + 1.2))", "(sy * 16.2, sy * 18.8)"),
    ],
    # ---------------------------------------------------------------- componentes: grueso de la PCB, taladros de verdad e IPAK con su paso real
    "componentes_v4": [
        ("MH = 1.5            # hueco", "GP = Cotas().gPl\nMH = 1.5            # hueco"),
        ("def patilla(u, h1, gp=1.5, r=.3):", "def patilla(u, h1, gp=GP, r=.3):"),
        ('VAL.get(ref, ""), 1.5', 'VAL.get(ref, ""), GP'),
        # IPAK con su paso real (2,286 mm): en la placa perforada había que abrir las patillas a 2,54 mm
        ('return [("de pie", [(0, 0), (1, 0), (2, 0)], (G - 3.5, G + 3.5, -1.3, 1.3), 9.0), ("tumbado", [(0, 0), (1, 0), (2, 0)]',
         'return [("de pie", [(.1, 0), (1, 0), (1.9, 0)], (G - 3.5, G + 3.5, -1.3, 1.3), 9.0), ("tumbado", [(.1, 0), (1, 0), (1.9, 0)]'),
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
        ("np.random.randint(3, filas - 2)", "np.random.randint(4, filas - 2)"),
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
        ('"grueso de la placa: 1,5 mm (Reichelt)"', '"grueso de la PCB: 1,6 mm; el fabricante admite ±10 %, y con 1,76 mm quedan 0,02 mm por lado"'),
        ('"Soldaduras y puentes con la caja de alta tensión"', '"Soldaduras con la caja de alta tensión"'),
        ("""    c("Un puente (PA010) corrido 1 mm", movida("PA010", (1.0, 0, 0)), {"PA010"})""",
         """    c("La placa A, 0,5 mm movida hacia fuera", movida("Placa A", (0, .5, 0)), {"Placa A"})
    c("Un componente (C16) 1 mm más alto", movida("C16", (0, -1., 0)), {"C16"})"""),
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
        ('"Placa perforada: flexión entre carriles (FR4: 300 MPa)", flexion(plc * 47.0 / 8, 61.0, 1.5)', '"PCB: flexión entre carriles (FR4: 300 MPa)", flexion(plc * 47.0 / 8, 61.0, P.gPl)'),
    ],
    "masa_v4": [
        ("""    fr = vol(lambda s: s.mat == "fr4") * FR4 + vol(lambda s: s.ref in ("Placa A", "Placa B") and s.mat == "cobre") * COBRE
    ad("Electronica", "Dos placas perforadas de 50,8 x 61 mm", fr * .93, fr, fr * 1.1, "Modelo: FR4 de 1,5 mm con sus agujeros")""",
         """    fr, cu, bz = vol(lambda s: s.mat == "fr4") * FR4, *__import__("placas_pcb").pesa(P)
    ad("Electronica", f"Dos PCB de 50,8 x 61 x {P.gPl:.1f} mm".replace(".", ","), fr * .9 + cu * .85 + bz * .7, fr + cu + bz, fr * 1.1 + cu * 1.15 + bz * 1.5, f"Modelo: FR4 {fr:.1f} g (±10 % de grueso), cobre de 35 µm {cu:.1f} g, barniz y letras {bz:.1f} g")"""),
        ('"Soldaduras, puentes, cables y antena"', '"Soldaduras, cables y antena"'),
        ('soldadura {so:.1f} g, puentes {pu:.1f} g, cables', 'soldadura {so:.1f} g, cables'),
        ("""    ("Hilo Kynar de 30 AWG (Ø0,5 mm) para los puentes, 30 m", 24.86 * 1.21, 0, "24,86 USD el carrete (DigiKey); se usan 2,6 m", "https://www.digikey.com/en/products/detail/R30W-0100/K397-ND/221682"),
""", """    *__import__("precio_pcb").LINEAS,
"""),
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
        ('    sol += [barrido(h["pts"][::2]', '    sol.append(pz.caja(-32, -21.3, -11.7, 11.7, 97.1, 101.1))\n    sol += [barrido(h["pts"][::2]'),
    ],
    # ---------------------------------------------------------------- imágenes: se añaden las pistas y las letras
    "escena_v4": [
        ("    P, W, L, H, pines, S = mu.carga()", "    P, W, L, H, pines, S = mu.carga()\n    S = S + __import__(\"placas_pcb\").dibujo(P)"),
    ],
    # ---------------------------------------------------------------- montaje: el soldador se prueba cada 7,5 grados y no cada 15
    "montaje_v4": [
        ("np.radians((-75, -55, -40, -25, -10, 0, 10, 25, 40, 55, 75)) for a in np.radians(np.arange(0, 360, 15))]", "np.radians((-75, -65, -55, -47.5, -40, -32.5, -25, -17.5, -10, 0, 10, 17.5, 25, 32.5, 40, 47.5, 55, 65, 75)) for a in np.radians(np.arange(0, 360, 7.5))]"),
        ("Se apoya en el tope de la tapa. Se sueldan", "Se apoya en el tope de la tapa. Los nueve cables entre placas salen rectos y en orden. Se sueldan"),
    ],
}
