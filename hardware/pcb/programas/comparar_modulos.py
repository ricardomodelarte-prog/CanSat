"""Compara cada huella de las PCB y cada pieza del modelo mecánico con las medidas del componente REAL.

La v1.0 pasó todas las comprobaciones y estaba mal: la huella y el modelo salían del mismo sitio, y los dos tenían el mismo error.
Aquí la referencia no es el diseño, sino dos tablas aparte, con la fuente de cada dato:
  ../datos-reales.csv            contorno, altura, paso y grueso de las patas de cada componente
  ../datos-reales-patillas.csv   sitio de cada patilla, vista desde el lado de los componentes, y la red que le toca

La pieza real se gira y se mueve hasta que sus patillas caen lo mejor posible sobre los agujeros de la PCB, pero nunca se refleja:
una huella en espejo, como la de U2 y U3 en la v1.0, no puede encajar.

    python comparar_modulos.py            compara la versión actual y, después, la v1.0 (tiene que salir mal)
"""
import csv
import itertools
import json
import math
import sys

import numpy as np

import datos_pcb as dp

cp, P = dp.cp, dp.P
PCB = dp.AQUI.parent
TOL = .15            # lo que puede ser menor el diseño que la pieza real, mm: los bordes de una placa cortada varían eso
TOL_SUELTA = .2      # lo mismo en las piezas de patas flexibles, que se pueden inclinar un poco
AGUJERO = .08        # el fabricante puede hacer un agujero metalizado 0,08 mm más estrecho (JLCPCB: +0,13/-0,08 mm)
MIL = lambda s: float(s.replace(",", ".")) if s else None


# ------------------------------------------------------------------ los datos reales
def reales():
    R = {f["pieza"]: dict(f, pin={}, cara=None) for f in csv.DictReader((PCB / "datos-reales.csv").open(encoding="utf-8"), delimiter=";")}
    for r in R.values():
        for c in ("largo", "ancho", "alto"):
            r[c] = MIL(r[c + "_max_mm"])
        a = [q.strip() for q in r["contorno"].split("x")]
        r["borde"] = (r[a[0]], r[a[1]]) if len(a) == 2 else None
    for f in csv.DictReader((PCB / "datos-reales-patillas.csv").open(encoding="utf-8"), delimiter=";"):
        q = (MIL(f["x_mm"]), MIL(f["y_mm"]))
        if f["patilla_del_circuito"] == "cara":
            R[f["pieza"]]["cara"] = q
        else:
            R[f["pieza"]]["pin"][f["patilla_del_circuito"]] = (*q, f["red_que_le_toca"])
    return R, {x: n for n, r in R.items() for x in r["refs"].split()}


def red_real(texto, ref):
    """«U2: VBAT; U3: BAT_HV_L» -> la de esa pieza. Cadena vacía: la tabla no lo dice."""
    q = dict(x.split(": ") for x in texto.split("; ")) if ": " in texto else {ref: texto}
    return q.get(ref, "")


# ------------------------------------------------------------------ el diseño
def lados(ref, S):
    """Los sólidos que forman el contorno de la pieza: la placa de un módulo, o todo menos las patas."""
    q = [s for m, s in S if m.startswith("pcb_") and (ref != "U4" or m == "pcb_modulo")]
    return q if q else [s for m, s in S if ref[0] == "F" or m not in ("estano", "oro")]


def diseno(pos=None, cobre=True):
    """Todas las piezas de las dos placas, en mm desde la esquina de arriba a la izquierda y vistas desde el lado de los componentes."""
    C = {p["n"]: p for k in "AB" for p in json.loads((dp.SAL / f"cobre-{k}.json").read_text(encoding="utf-8"))["pads"]} if cobre else {}
    out = {}
    for r, (k, c, f, fo, g) in (pos or dp.lee()).items():
        n, pp, (a, b, c0, d0), h = cp.gira(cp.formas(r)[fo], g)
        X, Y = dp.u_col(c, P) + 25.4, P.zPl1 - dp.z_fila(f, P)
        S = [(m, s.rotate((0, 0, -90 * g)).translate((X, -Y, 0))) for m, s in cp.cuerpo(r, fo)]
        B = np.array([s.bounding_box() for s in lados(r, S)])
        lo, hi = B[:, :3].min(0), B[:, 3:].max(0)
        nom = [cp.pin(r, i).split(".")[1] for i in range(len(pp))]
        q = dict(placa=k, modelo={x: [X + dc * dp.G, Y + df * dp.G] for x, (dc, df) in zip(nom, pp)}, caja=[lo[0], -hi[1], hi[0], -lo[1]], reserva=[X + a, Y - d0, X + b, Y - c0],
                 alto=max(s.bounding_box()[5] for _, s in S), alto_reserva=h, cuerpo=sorted((hi - lo).tolist(), reverse=True), hueco=cp.HUECO.get(r, 0.), canto=dp.co.CANTO.get(r, h), cara=cara(r, S))
        if cobre:
            q.update(pads={x: C[f"{r}.{x}"]["p"] for x in nom}, taladro=min(C[f"{r}.{x}"]["t"] for x in nom), red={x: C[f"{r}.{x}"]["red"] or None for x in nom})
        else:
            q.update(pads=q["modelo"], taladro=dp.TAL[dp.tipo(r)][0], red={x: cp.red(f"{r}.{x}") for x in nom})
        out[r] = q
    return out


def cara(r, S):
    """Hacia dónde mira la pieza de pie: centro de la lengüeta del IPAK o de la cara plana del TO-92."""
    if r in ("Q1", "Q2"):
        b = next(s for m, s in S if m == "metal").bounding_box()
        return [(b[0] + b[3]) / 2, -(b[1] + b[4]) / 2]
    if r[0] == "Q":                    # la cara plana es la más cercana a la fila de patas
        b, e = (next(s for m, s in S if m == x).bounding_box() for x in ("epoxi_negro", "estano"))
        x, y = (e[0] + e[3]) / 2, (e[1] + e[4]) / 2
        q = min(((b[0], y), (b[3], y), (x, b[1]), (x, b[4])), key=lambda q: math.dist(q, (x, y)))
        return [q[0], -q[1]]


# ------------------------------------------------------------------ la comparación
def encaja(A, B):
    """Giro y traslación (sin espejo) que llevan los puntos A sobre los B. Devuelve la función y la mayor distancia que queda."""
    A, B = np.array(A, float), np.array(B, float)
    a, b = A.mean(0), B.mean(0)
    H = (A - a).T @ (B - b)
    t = math.atan2(H[0, 1] - H[1, 0], H[0, 0] + H[1, 1])
    M = np.array([[math.cos(t), math.sin(t)], [-math.sin(t), math.cos(t)]])
    f = lambda q: (np.array(q, float) - a) @ M + b
    return f, float(np.linalg.norm(f(A) - B, axis=1).max())


caja_de = lambda q: [*np.min(q, 0), *np.max(q, 0)]
sobra = lambda D, R: (min(R[0] - D[0], R[1] - D[1], D[2] - R[2], D[3] - R[3]), max(R[0] - D[0], R[1] - D[1], D[2] - R[2], D[3] - R[3]))


def compara(D, R, de):
    """D: el diseño; R: los datos reales; de: pieza -> fila de la tabla. Devuelve [(pieza, qué se mira, valor, límite, ¿bien?)] y los contornos reales ya colocados."""
    F, sitio = [], {}
    ap = lambda r, q, v, lim, ok: F.append((r, q, round(v, 2) if isinstance(v, float) else v, lim, bool(ok)))
    for r, d in D.items():
        x = R[de[r]]
        if "modelo" in d:
            m = max(math.dist(d["modelo"][n], d["pads"][n]) for n in d["pads"])
            ap(r, "patillas del modelo mecánico y de la PCB, distancia mayor (mm)", m, "0,02 o menos", m <= .02)
        if MIL(x["pata_max_mm"]):
            v = d["taladro"] - AGUJERO - MIL(x["pata_max_mm"])
            ap(r, "agujero más estrecho posible menos pata más gruesa (mm)", v, "0 o más", v >= -1e-6)
        if not x["pin"]:               # patas flexibles, sin orden: basta con el paso y el tamaño del cuerpo
            if MIL(x["paso_mm"]):
                v = abs(math.dist(*d["pads"].values()) - MIL(x["paso_mm"]))
                ap(r, "paso de la huella frente al de la pieza (mm)", v, f"{x['juego_mm']} o menos", v <= MIL(x["juego_mm"]) + 1e-6)
            v = min(a - b for a, b in zip(d["cuerpo"], sorted((x["largo"], x["ancho"], x["alto"]), reverse=True)))
            ap(r, "cuerpo del modelo menos cuerpo real, en la peor de sus tres medidas (mm)", v, f"-{TOL_SUELTA} o más", v >= -TOL_SUELTA - 1e-6)
            sitio[r] = d["reserva"]
            continue
        falta, mas = sorted(set(x["pin"]) - set(d["pads"])), sorted(set(d["pads"]) - set(x["pin"]))
        ap(r, "patillas reales sin agujero o agujeros sin patilla", len(falta) + len(mas), 0, not falta and not mas)
        com = [n for n in x["pin"] if n in d["pads"]]
        f, v = encaja([x["pin"][n][:2] for n in com], [d["pads"][n] for n in com])
        ap(r, "de cada patilla real a su agujero, la que más (mm)", v, f"{x['juego_mm']} o menos", v <= MIL(x["juego_mm"]) + 1e-6)
        mal = [n for n in com if (q := red_real(x["pin"][n][2], r)) and (None if q == "sin conectar" else q) != d["red"][n]]
        ap(r, "patillas con una red que no es la suya", len(mal), 0, not mal)
        w, l = x["borde"]
        real = caja_de(f([(0, 0), (w, 0), (w, l), (0, l)]))
        sitio[r] = real
        for n, c, lim in (("contorno del modelo", d["caja"], .5), ("sitio reservado", d["reserva"], 2.)):
            a, b = sobra(c, real)
            ap(r, f"{n}: lo que sobra alrededor de la pieza real, de menos a más (mm)", f"{a:.2f} a {b:.2f}".replace(".", ","), f"de -{TOL} a {lim}".replace(".", ","), a >= -TOL - 1e-6 and b <= lim + 1e-6)
        if x["cara"] and d.get("cara"):
            o = f([np.mean([q[:2] for q in x["pin"].values()], 0)])[0]
            v = float(np.dot(f([x["cara"]])[0] - o, np.array(d["cara"]) - o))
            ap(r, "la lengüeta o la cara plana mira hacia su lado", "sí" if v > 0 else "NO", "sí", v > 0)
        if x["patas"] in ("rígidas", "contactos") and r[0] == "U":
            v = d["alto"] - d["hueco"] - x["alto"]
            ap(r, "altura del modelo menos altura real (mm)", v, f"-{TOL} o más", v >= -TOL - 1e-6)
    # con los contornos de verdad: nada se pisa ni se sale
    for (a, p), (b, q) in itertools.combinations(sitio.items(), 2):
        if D[a]["placa"] == D[b]["placa"]:
            v = max(max(p[0], q[0]) - min(p[2], q[2]), max(p[1], q[1]) - min(p[3], q[3]))
            if v < -.02:
                ap(f"{a} y {b}", "se pisan con sus medidas reales (mm)", -v, "0", False)
    for r, q in sitio.items():
        u = max(abs(q[0] - 25.4), abs(q[2] - 25.4))
        v = max(u - 25.4, -q[1], q[3] - (P.zPl1 - P.zPl0))
        if v > .02 and r != "U4":
            ap(r, "se sale de la placa (mm)", v, "0", False)
        v = math.hypot(u, P.yOut + D[r]["canto"]) - 31.75
        if v > 0 and r[0] == "U":
            ap(r, "toca la funda (mm)", v, "0", False)
    return F, sitio


def fuera(R, de):
    """Lo que no va en las placas (celda, sensores, interruptores...): tamaño de cada pieza y distancias entre sus patillas."""
    F = []
    W, _, _ = dp.ru.monta(P, dp.lee())
    S = {}
    for q in W.partes:
        if q["mat"] not in ("estano", "oro") and (q["ref"] not in ("S1", "S2") or q["mat"] == "metal"):
            S.setdefault(q["ref"], []).append(q["m"].bounding_box())
    for r, n in de.items():
        if r in cp.PLACA:
            continue
        x = R[n]
        B = np.array(S[r])
        t = sorted((B[:, 3:].max(0) - B[:, :3].min(0)).tolist(), reverse=True)
        real = sorted((x["largo"], x["ancho"] if r[0] != "S" else 6.0, x["alto"]), reverse=True)
        v = [a - b for a, b in zip(t, real)]
        F.append((r, "tamaño del modelo menos el real, de menos a más (mm)", f"{min(v):.2f} a {max(v):.2f}".replace(".", ","), f"de -{TOL} a 1,0".replace(".", ","), min(v) >= -TOL - 1e-6 and max(v) <= 1.))
        T = {p: W.term[f"{r}.{p}"][0][0] for p in x["pin"] if f"{r}.{p}" in W.term}
        if len(T) > 1:
            v = max(abs(math.dist(T[a], T[b]) - math.dist(x["pin"][a][:2], x["pin"][b][:2])) for a, b in itertools.combinations(T, 2))
            F.append((r, "distancias entre patillas, la que más se aparta (mm)", round(v, 2), f"{x['juego_mm']} o menos", v <= MIL(x["juego_mm"]) + 1e-6))
    return F


def version_1_0():
    """La v1.0 tal como se iba a pedir (commit c150fa6), sacada de sus propios archivos."""
    return json.loads((dp.AQUI / "version-1.0.json").read_text(encoding="utf-8"))


def sabotajes(D, R, de):
    """[(qué se ha estropeado, pieza que tiene que fallar, fallos que da)]. Los tres primeros son los errores que tenía la v1.0."""
    V, out = version_1_0(), []
    F, _ = compara(V, R, dict(de, U5="Ra-02 con adaptador"))
    mal = lambda r: [f"{q}: {v}" if p == r else f"{p} {q}: {v}" for p, q, v, _, ok in F if not ok and r in p.split(" y ")]
    out += [(f"v1.0 (commit c150fa6): {n}", r, mal(r)) for r, n in (("U2", "patillas en el lado largo y en espejo"), ("U3", "patillas en el lado largo y en espejo"), ("U5", "una sola fila de 8"), ("U4", "placa de 26 x 48 mm y filas a 22,86 mm"))]

    def prueba(n, r, f):
        X = json.loads(json.dumps(D))
        f(X[r])
        G, _ = compara(X, R, de)
        out.append((n, r, [f"{q}: {v}" for p, q, v, _, ok in G if not ok and r in p.split(" y ")]))

    def espejo(d):
        x0 = d["caja"][0] + d["caja"][2]
        for c in ("pads", "modelo"):
            d[c] = {n: [x0 - q[0], q[1]] for n, q in d[c].items()}

    def cambia(d, a, b):
        d["red"][a], d["red"][b] = d["red"][b], d["red"][a]
    prueba("U7 en espejo, en la PCB y en el modelo a la vez", "U7", espejo)
    prueba("La Ra-02 con SCK y MISO cambiados", "U5", lambda d: cambia(d, "3", "4"))
    prueba("Q1 con la lengüeta hacia el otro lado", "Q1", lambda d: d.update(cara=[2 * np.mean([q[i] for q in d["pads"].values()]) - d["cara"][i] for i in (0, 1)]))
    prueba("Agujeros de 0,8 mm en el ESP32", "U4", lambda d: d.update(taladro=.8))
    return out


def revisa(ver=print):
    """Todo a la vez. Devuelve las filas para comprobacion-pcb.csv y la lista de fallos."""
    R, de = reales()
    faltan = sorted(set(cp.PLACA) - set(de))
    D = diseno()
    F, _ = compara(D, R, de)
    F += fuera(R, de)
    malos = [f for f in F if not f[4]] + [(r, "no está en datos-reales.csv", "", "", False) for r in faltan]
    for f in malos:
        ver("    MAL", *f[:4])
    out, tipos = [], {}
    for r, q, v, lim, ok in F:
        tipos.setdefault(q, []).append((r, v, lim, ok))
    for q, L in tipos.items():
        n = [r for r, _, _, ok in L if not ok]
        num = [v for _, v, _, _ in L if isinstance(v, float)]
        peor = f"{len(L)} piezas" + (f"; de {min(num)} a {max(num)}".replace(".", ",") if num else "")
        out.append(["real: " + q, "A y B", " ".join(n) or peor, L[0][2] if len({x[2] for x in L}) == 1 else "según la pieza", "NO" if n else "sí"])
    for n, r, m in sabotajes(D, R, de):
        ver(f"    {'DETECTADO' if m else 'NO DETECTADO'}  {n} ({r}): {'; '.join(m[:4])}")
        out.append([f"sabotaje detectado: {n} ({r})", "A y B", len(m), "más de 0", "sí" if m else "NO"])
        if not m:
            malos.append((r, "sabotaje no detectado: " + n, 0, "más de 0", False))
    ver(f"  {'MAL' if malos else 'BIEN'}: {len(F)} comparaciones de {len(de)} piezas con sus medidas reales")
    return out, malos


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "todo" in sys.argv:
        R, de = reales()
        for f in compara(diseno(), R, de)[0] + fuera(R, de):
            print("  ", "bien" if f[4] else "MAL ", *f[:4], sep=" | ")
    sys.exit(bool(revisa()[1]))
