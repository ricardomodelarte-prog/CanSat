"""Hace las dos PCB de principio a fin y las comprueba. Tarda unos tres minutos.

    python hacer_pcb.py            todo
    python hacer_pcb.py sin-pistas usa las pistas ya trazadas (salida/pistas-*.json)

Necesita KiCad 10 y el Python con numpy, scipy, numba y manifold3d que usan los programas de mecanica/render/v4.
"""
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import reglas as rg

KIPY = os.path.join(os.environ["LOCALAPPDATA"], "Programs/KiCad/10.0/bin/python.exe")


def corre(*a, py=sys.executable):
    t = time.time()
    r = subprocess.run([py, *a], cwd=rg.AQUI, capture_output=True, text=True, encoding="utf-8", errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    print(f"[{' '.join(a)}] {time.time() - t:.0f} s\n{r.stdout.rstrip()}", flush=True)
    if r.returncode:
        print(r.stderr[-3000:])
        raise SystemExit(f"ha fallado: {' '.join(a)}")


def a_la_vez(*tareas):
    with ThreadPoolExecutor(len(tareas)) as ex:
        list(ex.map(lambda t: t(), tareas))


def monta(k):
    """Monta la placa. Si el DRC le encuentra algo, prueba con el siguiente trazado que haya guardado trazar.py."""
    S = rg.AQUI / "salida"
    while True:
        corre("montar.py", k, py=KIPY)
        r = subprocess.run([sys.executable, "drc.py", k], cwd=rg.AQUI, capture_output=True, text=True, encoding="utf-8", errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        otras = sorted(S.glob(f"pistas-{k}-otra*.json"))
        if r.returncode == 0 or not otras:
            return
        print(f"  placa {k}: este trazado no pasa el DRC; se prueba el siguiente\n{r.stdout.rstrip()}", flush=True)
        otras[0].replace(S / f"pistas-{k}.json")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    pasos = sys.argv[1:]
    a_la_vez(lambda: corre("reglas.py"), lambda: corre("datos_pcb.py"))
    if "sin-pistas" not in pasos:
        a_la_vez(lambda: corre("trazar.py", "A", "x4"), lambda: corre("trazar.py", "B", "x4"))
    corre("montar.py", "bib", py=KIPY)
    a_la_vez(lambda: monta("A"), lambda: monta("B"), lambda: corre("esquema_pcb.py"))
    corre("drc.py")
    corre("extraer.py", py=KIPY)
    corre("fabricar.py")
    corre("comprobar_pcb.py")
