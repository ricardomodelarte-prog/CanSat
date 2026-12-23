"""Comprueba el modelo: volúmenes de las piezas, cables completos y choques.

FALLO  = el modelo no refleja los documentos (volumen distinto, cable que falta o mal conectado,
         piezas impresas que chocan entre sí). El programa sale con código 1.
CHOQUE = el modelo está bien, pero el diseño no cabe. Se listan todos en informe/choques.csv.
"""
import csv
import re
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

import manifold3d as m3
import numpy as np
from scipy.spatial import cKDTree

import cables as cb
import componentes as cp
import piezas as pz

INF = pz.AQUI / "informe"
MIN = 0.05   # mm3: menos que esto es contacto, no choque


def comprobar(m, P, imp, E, cs, hilos):
    INF.mkdir(exist_ok=True)
    ok, fallos = [], []
    pon = lambda bien, t: (ok if bien else fallos).append(t)

    # 1. volúmenes
    tabla, total = pz.leer_tabla()
    base = pz.crear(pz.leer_parametros())   # con los valores del .fs, sin los provisionales
    filas = []
    for (n, v), s in zip(tabla, base):
        c = s.volume() / 1000
        d = 100 * (c / v - 1)
        filas.append([n, f"{v:.2f}", f"{c:.2f}", f"{d:+.2f}"])
        pon(abs(d) <= 2, f"volumen de «{n}»: {c:.2f} cm3, tabla {v:.2f} ({d:+.2f} %)")
    t = sum(s.volume() for s in base) / 1000
    pon(len(tabla) == len(base) == 14, f"14 piezas impresas en la tabla y en el modelo ({len(tabla)} y {len(base)})")
    pon(abs(t / total - 1) <= .02, f"volumen total: {t:.2f} cm3, tabla {total:.2f}")
    filas.append(["Total", f"{total:.2f}", f"{t:.2f}", f"{100 * (t / total - 1):+.2f}"])
    with (INF / "volumenes.csv").open("w", encoding="utf-8", newline="") as f:
        csv.writer(f, delimiter=";").writerows([["pieza", "tabla_cm3", "modelo_cm3", "diferencia_%"]] + filas)

    # 2. cables: todos los de la tabla, con los dos extremos en su patilla
    por = {c["id"]: c for c in cs}
    enlaces = {(h["id"].split("·")[0], h["de"]): h for h in hilos if h["clase"] == "enlace"}
    malos = 0
    lista = []

    def en_patilla(c, pin, p):
        """True si el punto p está soldado a la patilla (directamente o por el agujero de al lado)."""
        for _, q, _, _, _ in cb.candidatos(pin, E, m, set(), 0):
            if np.linalg.norm(p - q) < .05:
                return True
        h = enlaces.get((c["id"], pin))
        if h is None:
            return False
        ref, i = pin.split(".")
        fr, gp = E.marcos[h["placa"]], m["grosorPlaca"]
        a = fr((*cp.uv(*h["agujero"], m), 0))
        b = fr((*cp.uv(*E.pos[ref][1][int(i) - 1], m), -gp - .6))
        return np.linalg.norm(p - a) < .05 and np.linalg.norm(h["pts"][0] - fr((*cp.uv(*h["agujero"], m), -gp - .6))) < .3 and np.linalg.norm(h["pts"][-1] - b) < .3

    for f in cb.leer_tabla_cables():
        c = por.get(f["id"])
        if c is None:
            malos += 1
            fallos.append(f"falta el cable {f['id']}")
            continue
        a, b = cb.pata(f["de"]), cb.pata(f["a"])
        if f["id"] == "W48":   # antena: un extremo soldado y el otro libre, a 165 mm
            L = np.linalg.norm(np.diff(c["pts"], axis=0), axis=1).sum()
            bien = en_patilla(c, b, c["pts"][0]) and abs(L - m["antena_largo"]) < .5
        else:
            L = np.linalg.norm(np.diff(c["pts"], axis=0), axis=1).sum()
            bien = en_patilla(c, a, c["pts"][0]) and en_patilla(c, b, c["pts"][-1])
        if not bien:
            malos += 1
            fallos.append(f"{f['id']}: un extremo no llega a su patilla ({a} -> {b})")
        lista.append([f["id"], a, b, f["red"], f["color"], f"{2 * c['r']:.1f}", f"{L:.0f}", f["longitud_mm_est"]])
    n = len(cb.leer_tabla_cables())
    pon(malos == 0 and len(cs) == n, f"{n - malos} de {n} cables de tabla-de-cables.csv presentes y con sus dos extremos en su patilla")
    pu = cb.leer_puentes()
    pid = {h["id"]: h for h in hilos if h["clase"] == "puente"}
    malp = 0
    for f in pu:
        h = pid.get(f["cable"])
        if h is None:
            malp += 1
        elif h["placa"] in "AB":
            fr, gp = E.marcos[h["placa"]], m["grosorPlaca"]
            for x, p in ((f["de"], h["pts"][0]), (f["a"], h["pts"][-1])):
                ref, i = x.split(".")
                malp += np.linalg.norm(p - fr((*cp.uv(*E.pos[ref][1][int(i) - 1], m), -gp - .6))) > .3
    pon(malp == 0, f"{len(pu) - malp} de {len(pu)} puentes de cableado.csv presentes y bien conectados")
    with (INF / "cables.csv").open("w", encoding="utf-8", newline="") as f:
        csv.writer(f, delimiter=";").writerows([["cable", "de", "a", "red", "color", "diametro_mm", "largo_modelo_mm", "largo_tabla_mm"]] + lista)

    # 3. choques
    ref = defaultdict(list)
    for p in E.partes:
        ref[p["ref"]].append(p["m"])
    cuerpos = [(n, "impresa", s) for n, s in imp] + [(k, "componente", m3.Manifold.batch_boolean(v, m3.OpType.Add)) for k, v in ref.items()]

    def normal(a, b):
        """Contactos previstos: piezas soldadas en su placa, tornillos en lo que sujetan, enganche."""
        s = {a, b}
        x = {k: v[0] for k, v in E.pos.items()}
        for p in "AB":
            if s & {f"Placa {p}", f"Soldaduras {p}"} and any(x.get(k) == p or k in (f"Placa {p}", f"Soldaduras {p}") for k in s - {f"Placa {p}"} or s):
                return True
        if "Tornillos M3" in s and any(k == "Cuerpo" or k.startswith(("Tapa", "Placa sep")) for k in s):
            return True
        if all(re.fullmatch(r"R3[0-5]", k) for k in s) or s == {"Giratorio", "Mosquetón"} or s == {"Giratorio", "Cuerda del paracaídas"}:
            return True
        return False

    def caja_toca(a, b):
        p, q = a.bounding_box(), b.bounding_box()
        return all(p[i] < q[i + 3] and q[i] < p[i + 3] for i in range(3))

    pares = [(a, b) for i, a in enumerate(cuerpos) for b in cuerpos[i + 1:] if caja_toca(a[2], b[2]) and not normal(a[0], b[0])]

    def corta(x):
        a, b = x
        s = a[2] ^ b[2]
        v = s.volume()
        if v < MIN:
            return None
        q = s.bounding_box()
        return a, b, v, [q[i + 3] - q[i] for i in range(3)], [(q[i + 3] + q[i]) / 2 for i in range(3)]

    ch = []
    with ThreadPoolExecutor(8) as ex:
        res = [r for r in ex.map(corta, pares) if r]
    for a, b, v, d, c in res:
        if a[1] == b[1] == "impresa":
            fallos.append(f"chocan dos piezas impresas: {a[0]} y {b[0]} ({v:.1f} mm3)")
        ch.append(["pieza", a[0], b[0], round(v, 2), " x ".join(f"{x:.1f}" for x in d), " ".join(f"{x:.0f}" for x in c)])
    pon(not any(a[1] == b[1] == "impresa" for a, b, *_ in res), "las 14 piezas impresas no chocan entre sí")

    # lo que se sale del cuerpo de 66 mm por los lados (R1)
    fuera = {}
    for n, cl, s in cuerpos:
        v = np.asarray(s.to_mesh().vert_properties)[:, :3]
        v = v[(v[:, 2] < P.altoTotal)]
        if len(v):
            r = float(np.hypot(v[:, 0], v[:, 1]).max())
            if r > P.diamExt / 2 + .02:
                fuera[n] = r - P.diamExt / 2
    alto = max(float(s.bounding_box()[5]) for n, cl, s in cuerpos if n in ("D2", "D3", "D10", "S1", "S2"))

    # cables contra piezas (sin los 2,6 mm soldados de cada punta) y entre cables
    def cable_choca(c):
        f = cb.curva(c["pts"], 3)
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(f, axis=0), axis=1))]
        t = 2.6 if c["clase"] == "cable" else 1.0
        f = f[(d > t) & (d < d[-1] - t)]
        if len(f) < 3:
            return []
        s = cp.barrido(f, c["r"], 10)
        out = []
        for n, cl, k in cuerpos:
            if n.startswith(("Cuerda", "Mosq", "Gira")) or (c["clase"] != "cable" and n in (f"Placa {c['placa']}", f"Soldaduras {c['placa']}")):
                continue
            if caja_toca(s, k):
                x = s ^ k
                v = x.volume()
                if v > .3:
                    q = x.bounding_box()
                    out.append([c["clase"], c["id"], n, round(v, 2), " x ".join(f"{q[i + 3] - q[i]:.1f}" for i in range(3)), " ".join(f"{(q[i + 3] + q[i]) / 2:.0f}" for i in range(3))])
        return out

    with ThreadPoolExecutor(8) as ex:
        cc = [x for l in ex.map(cable_choca, cs + hilos) for x in l]
    ch += cc
    entre = []
    arb = [(c, cKDTree(cp_pts), cp_pts) for c in cs for cp_pts in [cb.remuestrea(c["pts"], .3)[8:-8]]]
    for i, (a, ta, pa) in enumerate(arb):
        for b, tb, pb in arb[i + 1:]:
            d = tb.query(pa)[0]
            k = int(d.argmin())
            f = a["r"] + b["r"] - d[k]
            if f > .15:
                entre.append(["cable-cable", a["id"], b["id"], "", f"{f:.2f} mm", " ".join(f"{x:.0f}" for x in pa[k])])
    ch += sorted(entre, key=lambda x: -float(x[4].split()[0]))
    with (INF / "choques.csv").open("w", encoding="utf-8", newline="") as f:
        csv.writer(f, delimiter=";").writerows([["tipo", "a", "b", "volumen_mm3", "tamaño_mm", "centro_xyz_mm"]] + ch)

    # resumen
    L = ["# Comprobación del modelo", "", "Lo escribe `comprobar.py`; no lo edites a mano.", "", f"**{len(ok)} comprobaciones bien, {len(fallos)} fallos.**", ""]
    L += [f"- OK: {x}" for x in ok] + [f"- **FALLO**: {x}" for x in fallos]
    pz_ = [c for c in ch if c[0] == "pieza"]
    ca = [c for c in ch if c[0] == "cable"]
    L += ["", f"## Lo que no cabe en el diseño ({len(pz_)} choques entre piezas)", "", "| Pieza | Choca con | Volumen (mm³) | Tamaño del choque (mm) |", "|---|---|---:|---|"]
    L += [f"| {a} | {b} | {v:.1f} | {d} |".replace(".", ",") for _, a, b, v, d, _ in sorted(pz_, key=lambda x: -x[3])]
    L += ["", "## Lo que se sale del cuerpo por los lados (R1: nada puede pasar de Ø66 mm)", ""]
    L += [f"- {n}: {x:.1f} mm".replace(".", ",") for n, x in sorted(fuera.items(), key=lambda x: -x[1])] or ["- Nada."]
    L += ["", f"Por arriba, lo más alto de la tapa (sin antena ni enganche) llega a z = {alto:.1f} mm (límite 115).".replace(".", ",", 1)]
    L += ["", f"## Cables que tienen que atravesar algo ({len({c[1] for c in ca})} de {len(cs)})", "", "| Cable | Pieza | Volumen (mm³) | Tamaño (mm) |", "|---|---|---:|---|"]
    L += [f"| {a} | {b} | {v:.1f} | {d} |".replace(".", ",") for _, a, b, v, d, _ in sorted(ca, key=lambda x: -x[3])]
    pp = {c[1] for c in ch if c[0] in ("puente", "enlace") and "alta tensi" in c[2].lower()}
    L += ["", f"Puentes y enlaces de la cara de soldadura que tocan la caja de alta tensión o su tapa: {len(pp)} de {len(hilos)}.", f"Parejas de cables que se aprietan más de 0,15 mm: {len(entre)}.", ""]
    (INF / "comprobacion.md").write_text("\n".join(L), encoding="utf-8")
    print(f"  {len(ok)} OK, {len(fallos)} FALLO; choques del diseño: {len(pz_)} entre piezas, {len(ca)} de cables con piezas, {len(entre)} cable-cable; {len(pp)} puentes tocan la caja")
    for x in fallos:
        print("  FALLO:", x)
    return not fallos


if __name__ == "__main__":
    import pickle
    import escena
    sys.exit(0 if comprobar(*escena.cargar()) else 1)
