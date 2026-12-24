# Las vistas de la versión con PCB. Lo ejecuta render_pcb.py. Son las de ../v4/vistas_v4.py, con el mismo encuadre y el mismo número,
# para poder poner una imagen al lado de la otra. Solo cambian los textos de las placas.
q = (AQUI.parent / "v4/vistas_v4.py").read_text(encoding="utf-8")
for a, b in (("Propuesta v4 dibujada con los mismos sólidos que se han comprobado. No hay nada impreso ni montado.", "Versión con PCB, dibujada con los mismos sólidos que se han comprobado. No hay nada pedido, impreso ni montado."),
             ('titulo="Interior: lado de la placa B y la batería"', 'titulo="Versión con PCB. Interior: lado de la placa B y la batería"'),
             ('titulo="Interior: lado de la caja de alta tensión"', 'titulo="Versión con PCB. Interior: lado de la caja de alta tensión"'),
             ('titulo="Corte por las dos varillas: por dónde va el tirón del paracaídas"', 'titulo="Versión con PCB. Corte por las dos varillas"'),
             ('titulo="Despiece de la v4"', 'titulo="Despiece de la versión con PCB"'),
             ("cara de las soldaduras y los puentes", "cara de las soldaduras"),
             ('titulo=f"Placa {k}: {cara}"', 'titulo=f"PCB {k}: {cara}"'),
             ("20 × 24 agujeros (50,8 × 61 mm), paso de 2,54 mm. Columnas de 0 a 19 y filas de 0 a 23, como en solucion-puentes.csv. ", "PCB de 2 caras, 50,8 × 61 mm y 1,0 mm de grueso. Verde claro: cobre bajo el barniz (pistas y plano de masa). "),
             ("Vista por detrás: las columnas van al revés. Azul: puentes de 0,5 mm. Negro: GND.", "Plateado: soldaduras. No hay ningún puente hecho a mano."),
             # J2, el conector del generador: se rotula en el interior y, en el despiece, va con la placa B
             ('e("U7 ADS1115", "U7"), ', 'e("U7 ADS1115", "U7"), e("J2 Conector del generador", "J2H", "J2M"), '),
             ('elif m["grupo"] == "Placa B":', 'elif m["grupo"] == "Placa B" or m["ref"] in ("J2H", "J2M"):'),
             ('e("Placa B", "Placa B"), e("Varillas de nailon"', 'e("Placa B", "Placa B"), e("J2 Conector del generador", "J2H", "J2M"), e("Varillas de nailon"'),
             ("for c in range(20):", "for c in ():"), ("for f_ in range(24):", "for f_ in ():")):
    assert q.count(a) == 1, a
    q = q.replace(a, b)
exec(compile(q, "vistas_v4.py", "exec"))
VISTAS = {k: VISTAS[k] for k in ("2", "2b", "4", "7", "8", "9", "10", "6")}      # el exterior, el propulsor y las varillas son iguales que en la v4
