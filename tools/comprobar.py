"""Comprueba todo lo que se puede comprobar SIN placa (Windows, macOS y Linux).

Uso (desde la carpeta del proyecto, despues de tools/preparar.py):
    python tools/comprobar.py             todo (la primera compilacion tarda)
    python tools/comprobar.py --rapido    compila solo el programa de vuelo y el de tierra
    python tools/comprobar.py --sin-compilar

Que comprueba:
  1. Herramientas y versiones (tools/versiones.json)
  2. Tests de la logica en C++ (firmware/tests_pc)
  3. Tests del programa del portatil (ground-station/tests)
  4. Que pines, esquema, tabla de pines y lista de materiales coinciden
  5. Que los enlaces entre documentos del repositorio funcionan
  6. Que compilan los programas de la placa
  7. OPCIONAL: ERC de KiCad, solo si KiCad esta instalado

IMPORTANTE: que todo salga OK aqui NO significa que funcione en la placa.
Eso se prueba modulo a modulo con docs/montaje-y-pruebas.md.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "tools"))
VERSIONES = json.loads((RAIZ / "tools/versiones.json").read_text(encoding="utf-8"))
CONFIG_CLI = RAIZ / "tools/arduino-cli.yaml"
VENV_PY = RAIZ / (".venv/Scripts/python.exe" if sys.platform == "win32" else ".venv/bin/python")
CLI = RAIZ / "tools/descargas/arduino-cli" / ("arduino-cli.exe" if sys.platform == "win32" else "arduino-cli")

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

resultados = []  # (estado, que, detalle)


def anotar(estado, que, detalle=""):
    resultados.append((estado, que, detalle))
    print(f"  [{estado}] {que}" + (f": {detalle}" if detalle else ""))


def correr(cmd, timeout=1800):
    r = subprocess.run([str(c) for c in cmd], cwd=RAIZ, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=timeout)
    return r.returncode, r.stdout + r.stderr


# 1 -------------------------------------------------------------------------
def herramientas():
    print("\n1. Herramientas")
    if not VENV_PY.exists():
        anotar("FALLO", "entorno de Python", "no existe .venv: ejecuta python tools/preparar.py")
    else:
        anotar("OK", "entorno de Python", correr([VENV_PY, "--version"])[1].strip())
    if not CLI.exists():
        anotar("FALLO", "arduino-cli", "no esta: ejecuta python tools/preparar.py")
        return False
    _, v = correr([CLI, "version"])
    anotar("OK" if VERSIONES["arduino_cli"] in v else "AVISO", "arduino-cli", v.strip())
    _, nucleos = correr([CLI, "--config-file", CONFIG_CLI, "core", "list", "--json"])
    try:
        instalados = {p["id"]: p.get("installed_version") for p in json.loads(nucleos).get("platforms", [])}
    except json.JSONDecodeError:
        instalados = {}
    for n, ver in VERSIONES["plataforma"].items():
        tiene = instalados.get(n)
        anotar("OK" if tiene == ver else "FALLO", f"plataforma {n}", f"instalada {tiene}, prevista {ver}")
    _, libs = correr([CLI, "--config-file", CONFIG_CLI, "lib", "list", "--json"])
    try:
        hay = {x["library"]["name"]: x["library"]["version"] for x in json.loads(libs).get("installed_libraries", [])}
    except json.JSONDecodeError:
        hay = {}
    for n, ver in VERSIONES["bibliotecas"].items():
        anotar("OK" if hay.get(n) == ver else "FALLO", f"biblioteca {n}", f"instalada {hay.get(n)}, prevista {ver}")
    return True


# 2 -------------------------------------------------------------------------
def tests_cpp():
    print("\n2. Tests de la logica en C++ (en el ordenador)")
    salida = RAIZ / "firmware/build/test_logica" / ("test_logica.exe" if sys.platform == "win32" else "test_logica")
    salida.parent.mkdir(parents=True, exist_ok=True)
    c, txt = correr([VENV_PY, "-m", "ziglang", "c++", "-std=c++17", "-O1", "-Wall", "-Wextra", "-Werror",
                     "-I", "firmware/libraries/CansatComun/src", "firmware/tests_pc/test_logica.cpp", "-o", salida])
    if c != 0:
        return anotar("FALLO", "compilar test_logica.cpp", txt[-2000:])
    c, txt = correr([salida])
    ultima = txt.strip().splitlines()[-1] if txt.strip() else "sin salida"
    anotar("OK" if c == 0 and " 0 fallos" in ultima else "FALLO", "tests de C++", ultima)
    if c != 0:
        print(txt[-3000:])


# 3 -------------------------------------------------------------------------
def tests_python():
    print("\n3. Tests del programa del portatil")
    c, txt = correr([VENV_PY, "-m", "pytest", "-q", "ground-station/tests"])
    ultima = [l for l in txt.strip().splitlines() if "passed" in l or "failed" in l or "error" in l]
    anotar("OK" if c == 0 else "FALLO", "pytest", ultima[-1] if ultima else txt[-500:])


# 4 -------------------------------------------------------------------------
# Que red del esquema debe llegar a cada pin de config.h
RED_DE = {
    "PIN_I2C_SDA": "SDA", "PIN_I2C_SCL": "SCL",
    "PIN_LORA_SCK": "LORA_SCK", "PIN_LORA_MISO": "LORA_MISO", "PIN_LORA_MOSI": "LORA_MOSI",
    "PIN_LORA_NSS": "LORA_NSS", "PIN_LORA_RST": "LORA_RST", "PIN_LORA_DIO0": "LORA_DIO0",
    "PIN_SD_SCK": "SD_SCK", "PIN_SD_MISO": "SD_MISO", "PIN_SD_MOSI": "SD_MOSI", "PIN_SD_CS": "SD_CS",
    "PIN_GPS_RX": "GPS_TX", "PIN_GPS_TX": "GPS_RX",  # se cruzan: el RX del ESP32 va al TX del GPS
    "PIN_HV_ARMAR": "HV_ARMAR", "PIN_HV_DISPARO": "HV_DISPARO",
    "PIN_BATERIA": "BAT_MED", "PIN_TAPON": "TAPON_MED", "PIN_RADIO_ACTIVA": "RADIO_ACTIVA",
    "PIN_ZUMBADOR": "ZUMBADOR", "PIN_LED": "LED_ESTADO",
}


def coherencia():
    print("\n4. Pines, esquema, tabla de pines y lista de materiales")
    import tablas
    from esquemas import ESP_PINES

    config = (RAIZ / "firmware/libraries/CansatComun/src/config.h").read_text(encoding="utf-8")
    pin = {n: int(v) for n, v in re.findall(r"constexpr int (PIN_\w+) = (\d+);", config)}
    datos = json.loads((RAIZ / "hardware/redes_previstas.json").read_text(encoding="utf-8"))
    patilla = {}  # GPIO -> numero de patilla del ESP32 en el esquema
    for lista in ESP_PINES:
        for num, nombre, _ in lista:
            if nombre.startswith("GPIO"):
                patilla[int(nombre[4:])] = num
    errores = []
    usados = {}
    for nombre, gpio in pin.items():
        if nombre == "PIN_LED_TIERRA":
            continue  # LED de la propia placa de tierra, no se dibuja
        if gpio in usados:
            errores.append(f"{nombre} y {usados[gpio]} usan el mismo GPIO {gpio}")
        usados[gpio] = nombre
        if nombre not in RED_DE:
            errores.append(f"{nombre} no esta en la lista de comprobar.py")
            continue
        red = datos["cansat"]["redes"].get(f"U4.{patilla.get(gpio)}")
        if red != RED_DE[nombre]:
            errores.append(f"{nombre} = GPIO {gpio}: en el esquema del CanSat ese pin es '{red}', deberia ser '{RED_DE[nombre]}'")
        if nombre.startswith("PIN_LORA"):
            red_t = datos["tierra"]["redes"].get(f"U1.{patilla.get(gpio)}")
            if red_t != RED_DE[nombre]:
                errores.append(f"{nombre} = GPIO {gpio}: en el esquema de tierra ese pin es '{red_t}'")
    for nombre in RED_DE:
        if nombre not in pin:
            errores.append(f"{nombre} falta en config.h")
    anotar("OK" if not errores else "FALLO", "pines de config.h = esquemas", "; ".join(errores) or f"{len(RED_DE)} pines")

    try:
        tabla_ok = (RAIZ / "docs/tabla-de-pines.md").read_text(encoding="utf-8") == tablas.generar()
        anotar("OK" if tabla_ok else "FALLO", "docs/tabla-de-pines.md al dia",
               "" if tabla_ok else "ejecuta python tools/tablas.py")
    except Exception as e:  # noqa: BLE001
        anotar("FALLO", "docs/tabla-de-pines.md", repr(e))

    try:
        import lista_de_compra
        compra_ok = lista_de_compra.SALIDA.read_text(encoding="utf-8") == lista_de_compra.generar()
        anotar("OK" if compra_ok else "FALLO", "hardware/lista-de-compra.md al dia",
               "" if compra_ok else "ejecuta python tools/lista_de_compra.py")
    except Exception as e:  # noqa: BLE001
        anotar("FALLO", "hardware/lista-de-compra.md", repr(e))

    # En la lista, las piezas de la estacion de tierra llevan delante "T-"
    previstas = set(datos["cansat"]["valores"]) | {f"T-{r}" for r in datos["tierra"]["valores"]}
    en_lista = set()
    lm = RAIZ / "hardware/lista-de-materiales.csv"
    import csv
    with lm.open(encoding="utf-8") as f:
        for fila in csv.DictReader(f, delimiter=";"):
            for ref in re.split(r"[,\s]+", fila.get("referencias") or ""):
                if not ref or ref == "-":
                    continue
                en_lista.add(ref)
    faltan = sorted(previstas - en_lista)
    sobran = sorted(r for r in en_lista - previstas if re.fullmatch(r"(T-)?[A-Z]+\d+", r))
    if sobran:
        faltan.append("sobran " + ", ".join(sobran))
    anotar("OK" if not faltan else "FALLO", "lista de materiales tiene todas las piezas de los esquemas",
           ", ".join(faltan) if faltan else f"{len(previstas)} referencias")

    c, txt = correr([sys.executable, "tools/masa.py"])
    linea = next((l for l in txt.splitlines() if "nominal" in l.lower()), txt.strip().splitlines()[-1] if txt.strip() else "")
    anotar("OK" if c == 0 else "FALLO", "masa (tools/masa.py)", linea.strip())


# 5 -------------------------------------------------------------------------
def anclas(md):
    """Anclas de un .md como las calcula GitHub, mas las <a id="..."> explicitas."""
    texto = md.read_text(encoding="utf-8", errors="replace")
    sal = set(re.findall(r'<a (?:id|name)="([^"]+)"', texto))
    vistas = {}
    for t in re.findall(r"^#{1,6}\s+(.+?)\s*$", re.sub(r"```.*?```", "", texto, flags=re.S), flags=re.M):
        a = re.sub(r"[^\w\- ]", "", t.lower().replace("`", "")).replace(" ", "-")
        n = vistas.get(a, 0)
        vistas[a] = n + 1
        sal.add(a if n == 0 else f"{a}-{n}")
    return sal


def enlaces():
    print("\n5. Enlaces entre documentos")
    rotos = []
    total = 0
    for md in RAIZ.rglob("*.md"):
        rel = md.relative_to(RAIZ).as_posix()
        if rel.startswith((".venv/", "tools/descargas/", "firmware/libraries/Adafruit", "firmware/libraries/RadioLib",
                           "firmware/libraries/TinyGPS", "firmware/build/", "docs/manual/")):
            continue
        texto = md.read_text(encoding="utf-8", errors="replace")
        texto = re.sub(r"```.*?```", "", texto, flags=re.S)  # sin bloques de codigo
        for destino in re.findall(r"\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", texto):
            if re.match(r"^[a-z]+:", destino):
                continue
            total += 1
            archivo, _, ancla = destino.partition("#")
            ruta = (md.parent / archivo).resolve() if archivo else md
            if not ruta.exists():
                rotos.append(f"{rel} -> {destino}")
            elif ancla and ruta.suffix == ".md" and ancla not in anclas(ruta):
                rotos.append(f"{rel} -> {destino} (no existe esa seccion)")
    anotar("OK" if not rotos else "FALLO", "enlaces internos", "; ".join(rotos) or f"{total} enlaces")


# 6 -------------------------------------------------------------------------
def compilar(rapido):
    print("\n6. Compilacion para el ESP32 (la primera vez tarda varios minutos por programa)")
    aviso = ruta_demasiado_larga()
    if aviso:
        anotar("FALLO", "ruta del proyecto", aviso)
        return
    programas = [RAIZ / "firmware/cansat", RAIZ / "firmware/ground"]
    if not rapido:
        programas += sorted(p for p in (RAIZ / "firmware/tests").iterdir() if p.is_dir())
    for p in programas:
        build = RAIZ / "firmware/build" / p.name
        c, txt = correr([CLI, "--config-file", CONFIG_CLI, "compile", "--fqbn", VERSIONES["placa_fqbn"], "--warnings", "all",
                         "--build-path", build, p])
        uso = re.search(r"(\d+) bytes \((\d+)%\)", txt)
        propios = [l for l in txt.splitlines() if ("warning" in l or "error" in l) and str(p.name) in l]
        if c != 0:
            anotar("FALLO", f"compilar {p.relative_to(RAIZ).as_posix()}", "\n" + txt[-3000:])
        else:
            anotar("OK" if not propios else "AVISO", f"compilar {p.relative_to(RAIZ).as_posix()}",
                   (f"{uso.group(2)} % de la memoria" if uso else "") + (f"; {len(propios)} avisos" if propios else ""))


# 7 -------------------------------------------------------------------------
def kicad():
    print("\n7. KiCad (opcional: solo para quien modifique el circuito)")
    import kicad as k
    if not k.buscar_kicad():
        return anotar("OPCIONAL", "ERC de KiCad", "KiCad no esta instalado; no hace falta para montar ni programar")
    bien = k.main(exportar=False)
    anotar("OK" if bien else "FALLO", "ERC de KiCad y conexiones = redes_previstas.json")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--rapido", action="store_true", help="compilar solo el programa de vuelo y el de tierra")
    p.add_argument("--sin-compilar", action="store_true")
    a = p.parse_args()
    for f in (herramientas, tests_cpp, tests_python, coherencia, enlaces):
        try:
            hay_cli = f()
        except Exception as e:  # noqa: BLE001
            anotar("FALLO", f.__name__, repr(e))
            hay_cli = None
        if f is herramientas and hay_cli is False:
            a.sin_compilar = True
    if not a.sin_compilar:
        compilar(a.rapido)
    try:
        kicad()
    except Exception as e:  # noqa: BLE001
        anotar("FALLO", "KiCad", repr(e))

    fallos = [r for r in resultados if r[0] == "FALLO"]
    print("\n" + "=" * 70)
    print(f"Resumen: {sum(r[0] == 'OK' for r in resultados)} OK, {len(fallos)} FALLO, "
          f"{sum(r[0] == 'AVISO' for r in resultados)} AVISO, {sum(r[0] == 'OPCIONAL' for r in resultados)} OPCIONAL")
    for r in fallos:
        print("  FALLO:", r[1])
    print("Recuerda: esto se comprueba en el ordenador. NO sustituye a probar en la placa.")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
