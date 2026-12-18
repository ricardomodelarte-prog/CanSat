"""Prepara el ordenador para compilar y probar el proyecto (Windows, macOS y Linux).

Uso (desde la carpeta del proyecto):
    python tools/preparar.py            ensena lo que va a hacer y pide permiso
    python tools/preparar.py --si       sin preguntar
    python tools/preparar.py --solo-python   solo el entorno de Python

Todo se instala DENTRO de la carpeta del proyecto, en carpetas que git ignora:
    .venv/                    Python con los paquetes de requirements.txt
    tools/descargas/          arduino-cli, la plataforma ESP32 y su cache
    firmware/libraries/...    bibliotecas de Arduino de otros autores
No necesita permisos de administrador ni cambia nada fuera de la carpeta.
Las versiones salen de tools/versiones.json y requirements.txt.
Solo descarga de fuentes oficiales: GitHub de Arduino, PyPI y los indices
oficiales de Arduino y Espressif.

KiCad NO se instala aqui: solo hace falta para modificar el circuito
(ver docs/instalacion.md).
"""
import argparse
import hashlib
import json
import platform
import shutil
import subprocess
import sys
import tarfile
import urllib.request
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
VERSIONES = json.loads((RAIZ / "tools/versiones.json").read_text(encoding="utf-8"))
DESCARGAS = RAIZ / "tools/descargas"
CLI_DIR = DESCARGAS / "arduino-cli"
CONFIG = RAIZ / "tools/arduino-cli.yaml"

# En Windows, el compilador del ESP32 (GCC) no admite rutas de mas de 259 caracteres y
# abre sus cabeceras con rutas como .../esp-x32/2512/bin/../lib/gcc/xtensa-esp-elf/15.2.0/
# ../../../../xtensa-esp-elf/include/c++/... La mas larga medida (18-12-2026, con -H) tiene
# 205 caracteres mas que la carpeta del proyecto: con mas de unos 54 caracteres falla con
# "bits/c++config.h: No such file or directory". Activar LongPathsEnabled no lo arregla.
RUTA_MAX_WINDOWS = 50  # con margen


def ruta_demasiado_larga():
    """Devuelve el aviso si la carpeta del proyecto es demasiado larga para compilar en Windows."""
    if sys.platform != "win32" or len(str(RAIZ)) <= RUTA_MAX_WINDOWS:
        return None
    return (f"La carpeta del proyecto tiene {len(str(RAIZ))} caracteres ({RAIZ}). En Windows el compilador "
            f"del ESP32 falla si pasa de unos {RUTA_MAX_WINDOWS}. Clona el proyecto en una carpeta corta, "
            "por ejemplo C:\\CanSat o C:\\Users\\TU_NOMBRE\\CanSat, y vuelve a ejecutar tools/preparar.py.")


def python_venv():
    return RAIZ / (".venv/Scripts/python.exe" if sys.platform == "win32" else ".venv/bin/python")


def arduino_cli():
    return CLI_DIR / ("arduino-cli.exe" if sys.platform == "win32" else "arduino-cli")


def nombre_paquete_cli():
    v = VERSIONES["arduino_cli"]
    maquina = platform.machine().lower()
    arm = maquina in ("arm64", "aarch64")
    if sys.platform == "win32":
        return f"arduino-cli_{v}_Windows_64bit.zip"
    if sys.platform == "darwin":
        return f"arduino-cli_{v}_macOS_{'ARM64' if arm else '64bit'}.tar.gz"
    return f"arduino-cli_{v}_Linux_{'ARM64' if arm else '64bit'}.tar.gz"


def ejecutar(cmd, **kw):
    print("  $", " ".join(str(c) for c in cmd))
    subprocess.run([str(c) for c in cmd], check=True, cwd=RAIZ, **kw)


def cli(*args):
    ejecutar([arduino_cli(), "--config-file", CONFIG, *args])


def preparar_python():
    print("\n[1] Entorno de Python en .venv")
    if sys.version_info < (3, 10):
        sys.exit(f"Hace falta Python 3.10 o mas nuevo (este es {platform.python_version()}).")
    if not python_venv().exists():
        ejecutar([sys.executable, "-m", "venv", RAIZ / ".venv"])
    ejecutar([python_venv(), "-m", "pip", "install", "--disable-pip-version-check", "-r", RAIZ / "requirements.txt"])


def preparar_arduino_cli():
    print(f"\n[2] arduino-cli {VERSIONES['arduino_cli']}")
    if arduino_cli().exists():
        salida = subprocess.run([arduino_cli(), "version"], capture_output=True, text=True).stdout
        if VERSIONES["arduino_cli"] in salida:
            print("  ya esta instalado")
            return
    v = VERSIONES["arduino_cli"]
    base = f"https://github.com/arduino/arduino-cli/releases/download/v{v}/"
    paquete = nombre_paquete_cli()
    CLI_DIR.mkdir(parents=True, exist_ok=True)
    destino = DESCARGAS / paquete
    print(f"  descargando {base}{paquete}")
    urllib.request.urlretrieve(base + paquete, destino)
    sumas = urllib.request.urlopen(base + f"{v}-checksums.txt").read().decode()
    esperada = next((l.split()[0] for l in sumas.splitlines() if l.endswith(paquete)), None)
    real = hashlib.sha256(destino.read_bytes()).hexdigest()
    if esperada != real:
        destino.unlink()
        sys.exit(f"La suma SHA-256 de {paquete} no coincide con la oficial. No se instala.")
    print("  suma SHA-256 correcta")
    if paquete.endswith(".zip"):
        with zipfile.ZipFile(destino) as z:
            z.extractall(CLI_DIR)
    else:
        with tarfile.open(destino) as t:
            t.extractall(CLI_DIR, filter="data") if sys.version_info >= (3, 12) else t.extractall(CLI_DIR)
        arduino_cli().chmod(0o755)
    destino.unlink()


def preparar_plataforma_y_bibliotecas():
    print("\n[3] Plataforma ESP32 y bibliotecas (versiones exactas)")
    cli("core", "update-index")
    for nucleo, version in VERSIONES["plataforma"].items():
        cli("core", "install", f"{nucleo}@{version}")
    cli("lib", "update-index")
    for nombre, version in VERSIONES["bibliotecas"].items():
        # --no-deps: las dependencias tambien estan en la lista, con su version exacta
        cli("lib", "install", "--no-deps", f"{nombre}@{version}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--si", action="store_true", help="no preguntar")
    p.add_argument("--solo-python", action="store_true", help="instalar solo el entorno de Python")
    p.add_argument("--borrar-cache", action="store_true", help="al terminar, borrar los 2,3 GB de archivos descargados")
    a = p.parse_args()

    aviso = ruta_demasiado_larga()
    if aviso and not a.solo_python:
        print("ALTO:", aviso)
        return 1

    print("Se va a instalar, todo dentro de", RAIZ)
    print(f"  - .venv: paquetes de requirements.txt desde PyPI (unos 200 MB)")
    if not a.solo_python:
        print(f"  - arduino-cli {VERSIONES['arduino_cli']} desde github.com/arduino (unos 40 MB, se comprueba su SHA-256)")
        print(f"  - plataforma ESP32 {VERSIONES['plataforma']['esp32:esp32']} de Espressif: descarga de unos 2,3 GB y")
        print("    unos 8 GB en disco (trae compiladores para todos los chips ESP32)")
        print("  - bibliotecas:", ", ".join(f"{n} {v}" for n, v in VERSIONES["bibliotecas"].items()))
    print("No hacen falta permisos de administrador. Se puede borrar todo borrando .venv y tools/descargas.")
    if not a.si and input("Seguir? [s/N] ").strip().lower() not in ("s", "si", "y", "yes"):
        print("No se ha instalado nada.")
        return 1

    preparar_python()
    if not a.solo_python:
        preparar_arduino_cli()
        preparar_plataforma_y_bibliotecas()
        if a.borrar_cache:
            shutil.rmtree(DESCARGAS / "arduino-datos/staging", ignore_errors=True)
    print("\nListo. Ahora: python tools/comprobar.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
