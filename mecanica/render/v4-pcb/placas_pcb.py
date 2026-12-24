"""Las dos PCB como sólidos: tablero con sus taladros de verdad, coronas y soldaduras.

Los taladros y las coronas se leen de los .kicad_pcb (hardware/pcb/programas/salida/cobre-*.json, que escribe extraer.py).
"""
import json

import componentes_v4 as cp
import numpy as np
from componentes_v4 import SOLD, m3
from piezas_v4 import cil, u_col, une, z_fila

import variante

PCB = variante.V4.parents[2] / "hardware/pcb/programas/salida"
SOLO_TALADROS = False         # datos_pcb.py lo pone a True: todavía no hay placa que leer
COBRE = .035                  # grueso del cobre, mm (1 onza por pie cuadrado)
_leido = {}


def cobre(k):
    if k not in _leido:
        f = PCB / f"cobre-{k}.json"
        if not f.exists():
            raise SystemExit("Faltan los datos de las PCB: ejecuta antes hardware/pcb/programas/hacer_pcb.py")
        _leido[k] = json.loads(f.read_text(encoding="utf-8"))
    return _leido[k]


def uv(p, P):
    """De mm desde la esquina de arriba a la izquierda a (u, v) del marco de la placa."""
    return p[0] - P.wPl / 2, P.zPl1 - p[1]


def pon(W, k, Mk, P, us):
    """Añade la placa k al modelo. us: agujeros (columna, fila) que usan las patillas y los cables."""
    if SOLO_TALADROS:
        return
    d = cobre(k)
    pads = [(*uv(p["p"], P), p["d"], p["t"], p["n"]) for p in d["pads"] if p["t"]]
    smd = [p for p in d["pads"] if not p["t"]]                  # las de la Ra-02: sin agujero y solo en la cara de componentes
    mios = np.array([(u_col(c, P), z_fila(f, P)) for c, f in us])
    suyos = np.array([p[:2] for p in pads])
    dis = np.linalg.norm(mios[:, None] - suyos[None], axis=2)
    assert dis.min(1).max() < .03 and dis.min(0).max() < .03, f"placa {k}: los agujeros de la PCB no son los del modelo; repite hacer_pcb.py"
    C = m3.CrossSection
    suma = lambda q: C.batch_boolean(q, m3.OpType.Add)
    ag = suma([C.circle(t / 2, 16).translate((u, v)) for u, v, _, t, _ in pads] + [C.circle(x["t"] / 2, 8).translate(uv(x["p"], P)) for x in d["vias"]])
    cor = suma([C.circle(D / 2, 24).translate((u, v)) for u, v, D, _, _ in pads])
    bor = C.square((P.wPl, P.zPl1 - P.zPl0), False).translate((-P.wPl / 2, P.zPl0))
    pla = lambda s, g, z: Mk.m(m3.Manifold.extrude(s, g).translate((0, 0, z)))
    W.add(f"Placa {k}", "fr4", pla(bor - ag, P.gPl, -P.gPl), f"Placa {k}")
    W.add(f"Placa {k}", "cobre", pla((cor - ag) ^ bor, COBRE, -P.gPl - COBRE) + pla((cor - ag + suma([larga(p) for p in smd]).mirror((0, 1)).translate((-P.wPl / 2, P.zPl1))) ^ bor if smd else (cor - ag) ^ bor, COBRE, 0), f"Placa {k}")
    W.add(f"Soldaduras {k}", "estano", Mk.m(une([cil((u, v, -P.gPl - COBRE), (u, v, -P.gPl - SOLD), D / 2, .35, 16) for u, v, D, _, _ in pads])), f"Placa {k}")


def larga(p):
    """Almohadilla alargada, en mm desde la esquina de arriba a la izquierda."""
    return m3.CrossSection.batch_hull([m3.CrossSection.circle(p["d"] / 2, 16).translate(p[e]) for e in "ab"])


def unidos(P, pines, L):
    """Grupos de agujeros (placa, columna, fila) que une el cobre. Los calcula comprobar_pcb.py mirando la forma de las pistas y aquí se
    buscan por su posición: si en la PCB una patilla llevase el nombre de otra, la comprobación de redes lo descubriría."""
    nod = sorted({v for v in pines.values()} | {tuple(e) for w in L for e in w["ext"] if e})
    out = []
    for k, G_ in json.loads((PCB / "uniones.json").read_text(encoding="utf-8")).items():
        mios = [n for n in nod if n[0] == k]
        q = np.array([(u_col(c, P), z_fila(f, P)) for _, c, f in mios])
        sitio = {}
        for p in cobre(k)["pads"]:
            d = np.linalg.norm(q - uv(p["p"], P), axis=1)
            assert d.min() < .03, (k, p["n"])
            sitio[p["n"]] = mios[int(d.argmin())]
        out += [[sitio[n] for n in g] for g in G_]
    return out


def trozo(pol):
    """Contorno de fuera menos sus agujeros."""
    gira = lambda p, s: p if s * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]) > 0 else p[::-1]
    return m3.CrossSection([gira(np.array(c, float), 1 if i == 0 else -1) for i, c in enumerate(pol)])


def dibujo(P):
    """Solo para las imágenes: pistas y planos (verde claro, debajo del barniz), coronas estañadas y letras blancas de las dos caras."""
    from mundo_v4 import Solido
    C = m3.CrossSection
    suma = lambda q: C.batch_boolean(q, m3.OpType.Add)
    aqui = lambda s: s.mirror((0, 1)).translate((-P.wPl / 2, P.zPl1))          # de mm desde la esquina de arriba al marco de la placa
    S = []
    for k in "AB":
        d, Mk = cobre(k), cp.marco(k, P)
        nudos = [p for p in d["pads"] if p["t"]] + d["vias"]
        ag = suma([C.circle(x["t"] / 2, 16).translate(x["p"]) for x in nudos])
        cor_ = suma([C.circle(p["d"] / 2, 28).translate(p["p"]) for p in d["pads"] if p["t"]])
        smd = [larga(p) for p in d["pads"] if not p["t"]]
        for c, z in ((0, lambda a, g: a), (1, lambda a, g: -P.gPl - a - g)):
            cor = suma([cor_, *smd]) if c == 0 and smd else cor_
            pis = suma([trozo(q["pol"]) for q in d["zonas"] if q["c"] == c] + [C.circle(x["d"] / 2, 16).translate(x["p"]) for x in d["vias"]]
                       + [C.batch_hull([C.circle(t["w"] / 2, 12).translate(t[e]) for e in "ab"]) for t in d["pistas"] if t["c"] == c]) - ag - cor
            for mat, s, a, g in (("pcb_pista", pis, 0., .03), ("pcb_estano", cor - ag, .035, .02), ("pcb_letra", suma([trozo(q) for q in d["seri"][c]]), .03, .03)):
                S.append(Solido(f"Dibujo {k} {mat} {c}", "componente", f"Placa {k}", mat, Mk.m(m3.Manifold.extrude(aqui(s), g).translate((0, 0, z(a, g)))), f"Placa {k}"))
    return S


def pesa(P):
    """Gramos de cobre y de barniz con letras de las dos placas."""
    C = m3.CrossSection
    cu = bz = 0.
    for k in "AB":
        d = cobre(k)
        for c in (0, 1):
            q = [trozo(z["pol"]) for z in d["zonas"] if z["c"] == c]
            q += [C.batch_hull([C.circle(t["w"] / 2, 12).translate(t[e]) for e in "ab"]) for t in d["pistas"] if t["c"] == c]
            q += [C.circle(x["d"] / 2, 16).translate(x["p"]) for x in d["pads"] + d["vias"] if x["t"]] + [larga(x) for x in d["pads"] if not x["t"] and c == 0]
            cu += abs(C.batch_boolean(q, m3.OpType.Add).area()) * COBRE * 8.96e-3
        cu += sum(np.pi * x["t"] * P.gPl * .025 for x in d["pads"] + d["vias"]) * 8.96e-3        # el metal de dentro de los taladros
        bz += 2 * P.wPl * (P.zPl1 - P.zPl0) * .02 * 1.4e-3
    return cu, bz


def clave():
    """Todo lo que cambia el modelo y no está en la carpeta v4."""
    A = variante.AQUI
    return [f.read_bytes() for f in (A / "cambios.py", A / "cables_pcb.py", A / "placas_pcb.py", A / "conector.py", A / "posiciones-pcb.csv", PCB / "cobre-A.json", PCB / "cobre-B.json", variante.SALIDA / "hilos.pkl")] + [variante.GROSOR]
