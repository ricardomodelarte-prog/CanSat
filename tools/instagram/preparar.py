# -*- coding: utf-8 -*-
"""Prepara lo que necesitan las piezas de Instagram: tipografía, three.js y el modelo 3D ligero.

    python tools/instagram/preparar.py            todo lo que falte
    python tools/instagram/preparar.py --modelo   rehace solo el modelo del primer diseño (mecanica/render), que usan los reels 1 y 3
    python tools/instagram/preparar.py --modelo-pcb   rehace solo el del diseño actual (mecanica/render/v4-pcb), que usa el reel 2

Todo se guarda en privado-instagram/cache, que NO va al repositorio.
"""
import json
import subprocess
import sys
import urllib.request

import numpy as np

from comun import CACHE, PRIVADO, RAIZ

ESCENA = RAIZ / "mecanica/render/salida/escena"
ESCENA_PCB = RAIZ / "mecanica/render/v4-pcb/salida/escena"
DESCARGAS = {
    # Archivo, de Omnibus-Type. Licencia SIL Open Font License 1.1.
    "Archivo.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/archivo/Archivo%5Bwdth%2Cwght%5D.ttf",
    "Archivo-OFL.txt": "https://raw.githubusercontent.com/google/fonts/main/ofl/archivo/OFL.txt",
    # three.js. Licencia MIT.
    "three.module.js": "https://unpkg.com/three@0.171.0/build/three.module.min.js",
    "three.core.min.js": "https://unpkg.com/three@0.171.0/build/three.core.min.js",
}


def comprobar_privado():
    """La carpeta con fotos no puede acabar en un repositorio público."""
    r = subprocess.run(["git", "check-ignore", "-q", str(PRIVADO / "x.jpg")], cwd=RAIZ)
    if r.returncode:
        sys.exit("privado-instagram/ no está ignorada por git. Añade «privado-instagram/» a .git/info/exclude y repite.")


def modelo(escena=ESCENA, nombre="modelo"):
    """Une las mallas por pieza y material y calcula normales suaves: de cientos de mallas a unas decenas de objetos."""
    j = json.loads(escena.with_suffix(".json").read_text(encoding="utf-8"))
    z = np.load(escena.with_suffix(".npz"))
    grupos = {}
    for m in j["mallas"]:
        if m["clase"] in ("puente", "enlace", "texto") or m["nombre"].endswith("(corte)") or m.get("de") or (m["ref"] or "").startswith("Soldaduras"):
            continue
        placa = m["ref"][-1] if m["ref"] in ("Placa A", "Placa B") else j["placas"].get(m["ref"])
        grupos.setdefault((m["ref"], m["grupo"], placa, m["clase"], m["mat"]), []).append(m["k"])
    datos, indice, pos = [], [], 0
    for (ref, grupo, placa, clase, mat), claves in grupos.items():
        V, N = [], []
        for k in claves:
            v, f = z[k + "v"].astype(np.float32), z[k + "f"]
            t = v[f]
            n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
            s = np.zeros_like(v)
            for i in range(3):
                np.add.at(s, f[:, i], n)
            n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
            s /= np.linalg.norm(s, axis=1, keepdims=True) + 1e-12
            e = s[f]
            plano = (e * n[:, None]).sum(2) < .82   # aristas vivas
            e[plano] = np.repeat(n[:, None], 3, 1)[plano]
            V.append(t.reshape(-1, 3))
            N.append(e.reshape(-1, 3))
        V, N = np.concatenate(V), np.concatenate(N)
        q = np.concatenate([np.round(V * 200), np.round(N * 60)], 1).astype(np.int16)
        clave = (q.astype(np.int64) * [1, 100003, 10000600009, 1000003, 97, 7919 * 100003]).sum(1)   # mucho más rápido que unique por filas
        _, primero, inv = np.unique(clave, return_index=True, return_inverse=True)
        u = q[primero]
        v = (u[:, :3] / 200).astype("<f4")
        n = (u[:, 3:] / 60).astype("<f4")
        i = inv.reshape(-1).astype("<u4")
        for a in (v, n, i):
            datos.append(a.tobytes())
        indice.append(dict(ref=ref, grupo=grupo, placa=placa, clase=clase, mat=mat, v=len(v), i=len(i), pos=pos,
                           min=v.min(0).tolist(), max=v.max(0).tolist()))
        pos += v.nbytes + n.nbytes + i.nbytes
    (CACHE / f"{nombre}.bin").write_bytes(b"".join(datos))
    (CACHE / f"{nombre}.json").write_text(json.dumps(indice, ensure_ascii=False), encoding="utf-8")
    print(f"{nombre}: {len(indice)} objetos, {pos / 1e6:.0f} MB")


if __name__ == "__main__":
    comprobar_privado()
    CACHE.mkdir(parents=True, exist_ok=True)
    if not {"--modelo", "--modelo-pcb"} & set(sys.argv):
        for n, url in DESCARGAS.items():
            if not (CACHE / n).exists():
                urllib.request.urlretrieve(url, CACHE / n)
                print("descargado", n)
    if "--modelo-pcb" not in sys.argv:
        if ESCENA.with_suffix(".npz").exists():
            modelo()
        else:
            print("No hay modelo 3D del primer diseño: ejecuta antes mecanica/render/hacer.py")
    if "--modelo" not in sys.argv:
        if ESCENA_PCB.with_suffix(".npz").exists():
            modelo(ESCENA_PCB, "modelo-pcb")
        else:
            print("No hay modelo 3D del diseño actual: ejecuta antes mecanica/render/v4-pcb/hacer_v4_pcb.py")
