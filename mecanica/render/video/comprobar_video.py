# -*- coding: utf-8 -*-
"""Comprueba que ninguna pieza atraviesa otra mientras se mueven en el vídeo: corta los sólidos entre sí cada pocos fotogramas.

    python comprobar_video.py      con el Python de ../hacer.py (necesita manifold3d)

Se compara con el CanSat montado: lo que ya se toca ahí (roscas, contactos) no cuenta. Falla si dos piezas se meten más de 2 mm3 una en otra.
No se miran los cables, que se desvanecen antes del despiece, ni el fundido al corte, que cambia de una imagen a otra.
"""
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import manifold3d as mf
import numpy as np

import guion_video as g

SAL = Path(__file__).resolve().parent.parent / "v4-pcb/salida"
TOPE = 2.0
# el anillo entra en la base inclinado, y en el vídeo sube recto: roza su rebaje de 0,4 mm
ADREDE = {("base", "anillo"): 4}


def solidos():
    J, D = json.load((SAL / "escena.json").open(encoding="utf-8")), np.load(SAL / "escena.npz")
    P = {}
    for m in J["mallas"]:
        if m.get("de") or m["clase"] in ("texto", "cable") and m["ref"] != "W48":
            continue
        if m["mat"].startswith("pcb_") and m["ref"].startswith("Placa") or m["mat"].startswith("banda_"):      # el dibujo de las placas y las rayas de las resistencias: van pegados a la superficie
            continue
        q = mf.Mesh(D[m["k"] + "v"], D[m["k"] + "f"].astype(np.uint32))
        q.merge()
        s = mf.Manifold(q)
        assert s.status() == mf.Error.NoError, m["nombre"]
        for x in s.decompose() if m["ref"].startswith("Tuercas M3") else [s]:
            b = x.bounding_box()
            P.setdefault(g.grupo(m, (b[2] + b[5]) / 2), []).append(x)
    P.pop("nada", 0)
    P.pop("cables", 0)
    return {k: mf.Manifold.batch_boolean(v, mf.OpType.Add) for k, v in P.items()}


P = {}


def cortes(t):
    """Volumen común de cada par de grupos en el instante t."""
    P.update(P or solidos())
    q = {}
    for k in P:
        dx, dy, dz, gi, ex, ey, ve = g.postura(k, t)
        if ve:
            q[k] = P[k].translate((-ex, -ey, 0)).rotate((0, 0, gi)).translate((ex + dx, ey + dy, dz))
    r, L = {}, list(q)
    for i, a in enumerate(L):
        A = q[a].bounding_box()
        for b in L[i + 1:]:
            B = q[b].bounding_box()
            if all(A[j] < B[j + 3] and B[j] < A[j + 3] for j in range(3)):
                v = (q[a] ^ q[b]).volume()
                if v > .01:
                    r[a, b] = v
    return t, r


def main():
    ts = [n / g.FPS for a, b in ((6, 10.2), (g.T_DESP[0], g.T_DESP[1] + .1), (g.T_ARMA[0], g.T_ARMA[1] + .1)) for n in range(math.ceil(a * g.FPS), int(b * g.FPS), 3)]
    peor = {}
    with ProcessPoolExecutor(6) as ex:
        (_, base), *todos = ex.map(cortes, [0, *ts])
        for t, r in todos:
            for k, v in r.items():
                v -= base.get(k, 0)
                if v > peor.get(k, (0, 0))[0]:
                    peor[k] = v, t
    mal = {k: v for k, v in peor.items() if v[0] > ADREDE.get(k, TOPE)}
    for k, (v, t) in sorted(peor.items(), key=lambda x: -x[1][0])[:14]:
        print(f"  {'MAL ' if k in mal else 'vale'} {k[0]} / {k[1]}: {v:.2f} mm3 a los {t:.2f} s")
    print(f"{len(ts)} posturas de {len(g.GRUPOS) - 2} grupos.", "ATRAVIESAN: " + str(len(mal)) if mal else "Ninguna pieza atraviesa a otra")
    sys.exit(bool(mal))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
