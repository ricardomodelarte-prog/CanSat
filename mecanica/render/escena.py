"""Construye toda la geometría y la guarda en salida/escena.npz para Blender y para comprobar.py."""
import json
import pickle
import sys
import time

import numpy as np

import cables as cb
import componentes as cp
import piezas as pz

SAL = pz.AQUI / "salida"


def montar(vueltas=4, log=print):
    m = cp.leer_medidas()
    P = pz.leer_parametros({k: m[k] for k in ("separacionPlacas", "anchoPlaca", "altoPlaca")})
    nombres = [n for n, _ in pz.leer_tabla()[0]]
    imp = pz.crear(P)
    E = cp.construir(P, m)
    cs, hilos, campo = cb.trazar(P, m, E, imp, vueltas, log)
    ensanchar(m, E, cs)
    return m, P, list(zip(nombres, imp)), E, cs, hilos


def ensanchar(m, E, cs):
    """Taladra en las placas los agujeros por los que cruza un cable (radio del cable + 0,1 mm)."""
    pasos = [(c["id"], k, q, c["r"]) for c in cs for _, k, q, _, _ in c.get("pasos", []) if k]
    for i, k in enumerate("AB"):
        t = [pz.cil((*cp.uv(*q, m), -5), (*cp.uv(*q, m), 5), r + .1, seg=24) for _, kk, q, r in pasos if kk == k]
        if t:
            for p in E.partes:
                if p["ref"] == f"Placa {k}":
                    p["m"] = p["m"] - E.marcos[k].m(pz.une(t))
    E.pasos = pasos


def guardar(m, P, imp, E, cs, hilos):
    SAL.mkdir(exist_ok=True)
    mallas, datos = [], {}

    def pon(nombre, clase, ref, grupo, mat, solido):
        me = solido.to_mesh()
        k = f"m{len(mallas)}"
        datos[k + "v"] = np.asarray(me.vert_properties[:, :3], np.float32)
        datos[k + "f"] = np.asarray(me.tri_verts, np.int32)
        mallas.append(dict(k=k, nombre=nombre, clase=clase, ref=ref, grupo=grupo, mat=mat))

    for n, s in imp:
        pon(n, "impresa", n, n, "pla", s)
        if n in ("Cuerpo", "Tapa superior"):   # versión con un sector quitado, para la vista en corte
            cu = pz.m3.Manifold.extrude(pz.m3.CrossSection([[(0, 0)] + [pz.pol(60, a) for a in range(-105, 56, 5)]]), 200).translate((0, 0, -20))
            pon(n + " (corte)", "impresa", n, n, "pla", s - cu)
    for i, p in enumerate(E.partes):
        pon(f"{p['ref']} {p['mat']} {i}", "componente", p["ref"], p["grupo"], p["mat"], p["m"])
    for c in cs + hilos:
        q = c["pts"]
        if c["clase"] == "cable":
            f = cb.curva(q, 3)
            d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(f, axis=0), axis=1))]
            pel0 = 1.0
            pel1 = 0.0 if c["id"] == "W48" else 1.0
            pon(c["id"], "cable", c["id"], c["id"], c["color"], cp.barrido(f[(d >= pel0) & (d <= d[-1] - pel1)], c["r"], 14))
            pon(c["id"] + " cobre", "cable", c["id"], c["id"], "estano", cp.barrido(f, min(.32, c["r"] * .45), 8))
            c["largo"] = float(d[-1])
        else:
            pon(c["id"], c["clase"], c["id"], "Placa " + c["placa"] if c["placa"] in "AB" else "U6", c["color"], cp.barrido(q, c["r"], 8))
    np.savez(SAL / "escena.npz", **datos)
    g = pz.derivadas(P)
    json.dump(dict(mallas=mallas, placas={k: v[0] for k, v in E.pos.items()}, textos=E.textos, medidas=m, g={k: v for k, v in vars(g).items()}), (SAL / "escena.json").open("w", encoding="utf-8"), ensure_ascii=False, default=float)


def principal(vueltas=4):
    t = time.time()
    r = montar(vueltas)
    print(f"  cables trazados en {time.time() - t:.0f} s")
    guardar(*r)
    m, P, imp, E, cs, hilos = r
    quita = lambda l: [{k: v for k, v in c.items() if k != "bruta"} for c in l]
    pickle.dump(dict(m=m, cs=quita(cs), hilos=quita(hilos)), (SAL / "cables.pkl").open("wb"))
    print(f"  geometría lista en {time.time() - t:.0f} s")
    return r


def cargar():
    """Rehace las piezas (rápido) y recupera los cables ya trazados."""
    d = pickle.load((SAL / "cables.pkl").open("rb"))
    m = cp.leer_medidas()
    assert m == d["m"], "han cambiado las medidas: ejecuta antes escena.py"
    P = pz.leer_parametros({k: m[k] for k in ("separacionPlacas", "anchoPlaca", "altoPlaca")})
    E = cp.construir(P, m)
    ensanchar(m, E, d["cs"])
    return m, P, list(zip([n for n, _ in pz.leer_tabla()[0]], pz.crear(P))), E, d["cs"], d["hilos"]


if __name__ == "__main__":
    if "--sin-trazar" in sys.argv:
        guardar(*cargar())
        sys.exit()
    principal(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
