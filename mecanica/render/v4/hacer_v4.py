"""Repite TODO lo de la v4: piezas, cables, comprobaciones e imágenes. Lo que no depende entre sí va a la vez.

    python hacer_v4.py                   todo, con las imágenes en 4K (unos 25 minutos con tarjeta gráfica)
    python hacer_v4.py --prueba          todo, con imágenes pequeñas en salida/pruebas/
    python hacer_v4.py --solo-comprobar  sin imágenes (unos 10 minutos)

OJO (24-12-2026): con las medidas reales de los módulos, la electrónica NO cabe en las placas perforadas. Este programa lo comprueba
primero y se para. La versión que se usa es la de las PCB: ../v4-pcb/hacer_v4_pcb.py.

Hacen falta Node y, para las imágenes, Blender 5.3. Los paquetes de Python se instalan solos en el mismo entorno que usa ../hacer.py.
Termina con error si falla cualquier comprobación.
"""
import os
import subprocess
import sys
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
from hacer import PY, VENV, blender   # noqa: E402


def entorno():
    if not PY.exists():
        print("Preparando el entorno de Python...")
        subprocess.run([sys.executable, "-m", "venv", str(VENV)], check=True)
    if subprocess.run([str(PY), "-c", "import manifold3d, numba, scipy, PIL, pyamg"], capture_output=True).returncode:
        subprocess.run([str(PY), "-m", "pip", "install", "-q", "-r", str(AQUI / "requisitos.txt")], check=True, cwd=AQUI)


def tanda(titulo, *ordenes, hilos=3):
    """Lanza varias órdenes a la vez y espera a todas. Devuelve las que han fallado."""
    print(f"\n== {titulo}", flush=True)
    t = time.time()
    (AQUI / "salida").mkdir(exist_ok=True)
    env = dict(os.environ, NUMBA_NUM_THREADS=str(hilos), PYTHONIOENCODING="utf-8")
    p = []
    for o in ordenes:
        f = AQUI / "salida" / ("registro-" + "-".join(o).replace(".py", "").replace("/", "_") + ".txt")
        p.append((o, f, subprocess.Popen([str(PY), "-u", *o], cwd=AQUI, stdout=f.open("w", encoding="utf-8"), stderr=subprocess.STDOUT, env=env)))
    mal = []
    for o, f, q in p:
        ok = q.wait() == 0
        lineas = [x for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
        print(f"  {'BIEN' if ok else 'MAL '} {' '.join(o):32s} {lineas[-1].strip() if lineas else ''}", flush=True)
        if not ok:
            mal.append(" ".join(o))
            print("\n".join("      " + x for x in lineas[-12:]))
    print(f"  {time.time() - t:.0f} s", flush=True)
    return mal


def main():
    entorno()
    if tanda("¿Caben los módulos en las placas perforadas?", ["no_cabe.py"], hilos=8):
        print("\nLa v4 perforada no se puede montar. Lo demás no se comprueba: usa ../v4-pcb/hacer_v4_pcb.py.")
        sys.exit(1)
    mal = tanda("Piezas y cables", ["rutas_v4.py", "9"], hilos=8)
    mal += tanda("Choques, redes y curvas", ["comprobar_v4.py", "choques"], ["fs_v4.py", "comprobar"], ["resistencia_v4.py"], ["aire_v4.py"])
    mal += tanda("Alta tensión, holguras y montaje", ["comprobar_v4.py", "tension"], ["comprobar_v4.py", "holguras"], ["montaje_v4.py"])
    mal += tanda("Fallos a propósito y masa", ["comprobar_v4.py", "sabotaje"], ["montaje_v4.py", "sabotaje"], ["masa_v4.py"])
    mal += tanda("Tensiones a 20 g (unos 5 minutos)", ["elementos_v4.py"], hilos=4)
    if "--solo-comprobar" not in sys.argv:
        mal += tanda("Escena", ["escena_v4.py"])
        (AQUI.parent / "imagenes-v4").mkdir(exist_ok=True)
        for f in (AQUI / "salida/crudas").glob("*.*"):       # las crea render_v4.py: son intermedias
            f.unlink()
        a = ["--escala", "25", "--muestras", "24"] if "--prueba" in sys.argv else ["--escala", "100", "--muestras", "64"]
        r = subprocess.run([blender(), "-b", "--factory-startup", "--python-exit-code", "3", "-P", "render_v4.py", "--", *a], cwd=AQUI, capture_output=True, text=True, encoding="utf-8", errors="replace")
        print("\n".join(x for x in r.stdout.splitlines() if x.startswith(("HECHA", "AVISO"))))
        mal += [] if r.returncode == 0 else ["render_v4.py"]
        mal += tanda("Rótulos", ["rotular_v4.py"])
    print("\nTODO BIEN" if not mal else "\nHA FALLADO: " + "; ".join(mal))
    sys.exit(bool(mal))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
