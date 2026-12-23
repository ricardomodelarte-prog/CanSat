"""Rehace todo con un solo comando:  python mecanica/render/hacer.py

  (sin opciones)     geometría, cables, comprobación, las imágenes en 4K y cansat.blend
  --prueba           lo mismo, con imágenes pequeñas y rápidas en salida/pruebas/
  --vistas 1,3       solo esas vistas (1, 2, 2b, 2c, 3, 4, 4b, 4c, 5)
  --sin-trazar       aprovecha los cables ya trazados (si no han cambiado las medidas)
  --solo-comprobar   sin imágenes
"""
import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
VENV = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "cansat-venv"   # fuera de OneDrive y del repositorio
PY = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def blender():
    for p in [os.environ.get("BLENDER"), shutil.which("blender"), *sorted(Path("C:/Program Files/Blender Foundation").glob("*/blender.exe"), reverse=True)]:
        if p and Path(p).exists():
            return str(p)
    sys.exit("No encuentro Blender. Instálalo con:  winget install BlenderFoundation.Blender")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--prueba", action="store_true")
    a.add_argument("--vistas", default="")
    a.add_argument("--sin-trazar", action="store_true")
    a.add_argument("--solo-comprobar", action="store_true")
    a = a.parse_args()
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    if not PY.exists():
        print("Preparando el entorno de Python...")
        subprocess.run([sys.executable, "-m", "venv", str(VENV)], check=True)
    if subprocess.run([str(PY), "-c", "import manifold3d, numba, scipy, PIL"], capture_output=True).returncode:
        subprocess.run([str(PY), "-m", "pip", "install", "-q", "-r", str(AQUI / "requisitos.txt")], check=True)
    py = lambda *x: subprocess.run([str(PY), "-u", *x], cwd=AQUI, env=env).returncode
    print("1. Geometría y cables")
    if py("escena.py", *(["--sin-trazar"] if a.sin_trazar else [])):
        sys.exit("No se ha podido construir la escena.")
    print("2. Comprobación (detalle en informe/)")
    mal = py("comprobar.py")
    if not a.solo_comprobar:
        print("3. Imágenes")
        cr = AQUI / "salida" / "crudas"
        shutil.rmtree(cr, ignore_errors=True)
        op = ["--escala", "30", "--muestras", "32"] if a.prueba else ["--escala", "100", "--muestras", "96"]
        op += ["--vistas", a.vistas] if a.vistas else []
        op += ["--blend"] if not a.prueba and not a.vistas else []
        r = subprocess.run([blender(), "-b", "--factory-startup", "--python-exit-code", "3", "-P", str(AQUI / "render.py"), "--", *op], cwd=AQUI, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
        print("\n".join("   " + l for l in r.stdout.splitlines() if l.startswith(("HECHA", "GPU", "BLEND", "Error", "Traceback"))))
        if r.returncode:
            sys.exit(r.stdout[-3000:])
        py("rotular.py")
    return mal


if __name__ == "__main__":
    sys.exit(main())
