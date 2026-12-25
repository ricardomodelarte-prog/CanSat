# -*- coding: utf-8 -*-
"""Hace el vídeo de la presentación, de principio a fin:

    python hacer_video.py --borrador      480p, uno de cada 3 fotogramas y pocas muestras: salida/borrador.mp4 (unos 20 minutos)
    python hacer_video.py                 1080p: ../../../documentos/video-cansat.mp4 (algo más de una hora con una RTX 5070 de portátil)
    python hacer_video.py --solo-3d       solo los fotogramas
    python hacer_video.py --solo-montar   solo los rótulos y el MP4, con los fotogramas que ya hay

Se puede parar con Ctrl+C y seguir otro día: los fotogramas ya hechos están en salida/ y no se repiten. Si cambias una postura, un color o la
cámara en guion_video.py o render_video.py, borra antes los fotogramas de esa escena. Los rótulos se cambian sin volver a sacar el 3D.

Antes hace falta la escena: python ../v4-pcb/hacer_v4_pcb.py (deja salida/escena.npz). Necesita Blender 5.3, numpy, pillow e imageio-ffmpeg.
"""
import ctypes
import subprocess
import sys
import time
from pathlib import Path

import guion_video as g

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
sys.path.insert(0, str(AQUI.parent))
from hacer import blender  # noqa: E402

TROZO = 90                                 # fotogramas por cada vez que se abre Blender
BAJA = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)      # el ordenador se puede seguir usando


def tres_d(carpeta, paso, escala, muestras, hilos):
    """Reparte los fotogramas que faltan en trozos seguidos y los saca con «hilos» Blender a la vez."""
    carpeta.mkdir(parents=True, exist_ok=True)
    faltan = [n for n in range(0, g.N3D, paso) if not (carpeta / f"{n:05d}.png").exists()]
    trozos = [faltan[i:i + TROZO] for i in range(0, len(faltan), TROZO)]
    print(f"Faltan {len(faltan)} fotogramas, en {len(trozos)} trozos", flush=True)
    t0, vivos, total = time.time(), [], len(faltan)
    while trozos or vivos:
        while trozos and len(vivos) < hilos:
            q = trozos.pop(0)
            log = (carpeta / f"registro-{q[0]:05d}.txt").open("w", encoding="utf-8")
            vivos.append((subprocess.Popen([blender(), "-b", "--factory-startup", "--python-exit-code", "3", "-P", str(AQUI / "render_video.py"), "--", "--salida", str(carpeta),
                                            "--escala", str(escala), "--muestras", str(muestras), "--fotogramas", ",".join(map(str, q))], stdout=log, stderr=subprocess.STDOUT, creationflags=BAJA), log))
        time.sleep(2)
        for v in list(vivos):
            if v[0].poll() is not None:
                v[1].close()
                vivos.remove(v)
                hechos = total - sum(not (carpeta / f"{n:05d}.png").exists() for n in faltan)
                print(f"  {hechos} de {total}, {(time.time() - t0) / 60:.0f} min", flush=True)
                if v[0].returncode:
                    sys.exit(f"Blender ha fallado: mira {v[1].name}")


def despierto(si):
    """Windows: que el ordenador no se duerma mientras esto trabaja. Al acabar, todo sigue como estaba."""
    if hasattr(ctypes, "windll"):
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000001 if si else 0x80000000)


def main():
    a = set(sys.argv[1:])
    if a - {"--borrador", "--solo-3d", "--solo-montar"}:
        sys.exit(__doc__)
    bor = "--borrador" in a
    despierto(True)
    carpeta = AQUI / "salida" / ("borrador" if bor else "final")
    if "--solo-montar" not in a:
        tres_d(carpeta, *((3, 45, 12, 3) if bor else (1, 100, 48, 2)))
    if "--solo-3d" not in a:
        m = [sys.executable, str(AQUI / "montar_video.py"), str(carpeta), "--paso", "3" if bor else "1"]
        subprocess.run([*m, "--destino", str(AQUI / "salida/borrador.mp4" if bor else RAIZ / "documentos/video-cansat.mp4"), "--alto", "480" if bor else "1080"], check=True)
        sys.exit(subprocess.run([*m, "--comprobar"]).returncode)


if __name__ == "__main__":
    try:
        main()
    finally:
        despierto(False)
