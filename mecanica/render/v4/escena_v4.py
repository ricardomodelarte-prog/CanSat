"""Guarda la geometría de la v4 en salida/escena.npz y escena.json para Blender (render_v4.py).

Son los MISMOS sólidos que se comprueban en comprobar_v4.py. Para las vistas en corte se guardan además cortados por y = 0 y por x = 0.
"""
import json
import sys
import time

import numpy as np

import mundo_v4 as mu
from piezas_v4 import AQUI, caja

CLASE = dict(impresa="impresa", componente="componente", soldadura="componente", cable="cable", conductor="cable", puente="puente", cobre="puente")
CORTES = dict(cy=caja(-90, 90, -90, 0, -20, 260), cx=caja(0, 90, -90, 90, -20, 260))      # lo que se quita


def main():
    t0 = time.time()
    P, W, L, H, pines, S = mu.carga()
    mallas, datos = [], {}

    def pon(nombre, s, m, **k):
        me = m.to_mesh()
        c = f"m{len(mallas)}"
        datos[c + "v"], datos[c + "f"] = np.asarray(me.vert_properties[:, :3], np.float32), np.asarray(me.tri_verts, np.int32)
        mallas.append(dict(k=c, nombre=nombre, clase=CLASE[s.tipo], ref=s.ref, grupo=s.grupo, mat=s.mat, **k))

    for i, s in enumerate(S):
        n = s.nombre if s.tipo == "impresa" else f"{s.ref} {s.mat} {i}"
        est = {}
        for k, c in CORTES.items():
            q = 1 if k == "cy" else 0
            fuera, dentro = (s.hi[q] <= 0, s.lo[q] >= 0) if k == "cy" else (s.lo[q] >= 0, s.hi[q] <= 0)
            est[k] = "fuera" if fuera else "entera" if dentro else "cortada"
        pon(n, s, s.m, **est)
        for k, c in CORTES.items():
            if est[k] == "cortada":
                m = s.m - c
                if not m.is_empty():
                    pon(f"{n} [{k}]", s, m, de=k)
    placas = {s.ref: s.grupo[-1] for s in S if s.grupo in ("Placa A", "Placa B") and s.tipo == "componente" and not s.ref.startswith("Placa")}
    np.savez(AQUI / "salida/escena.npz", **datos)
    json.dump(dict(mallas=mallas, placas=placas, textos=[], g=dict(H=P.zTot)), (AQUI / "salida/escena.json").open("w", encoding="utf-8"), ensure_ascii=False, default=float)
    print(f"  {len(S)} sólidos, {len(mallas)} mallas, {time.time() - t0:.0f} s, {(AQUI / 'salida/escena.npz').stat().st_size / 1e6:.0f} MB")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
