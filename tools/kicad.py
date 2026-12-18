"""Pasa la comprobacion electrica de KiCad, compara las conexiones y exporta los PDF.

Uso:  python tools/kicad.py
Necesita KiCad 10. Solo hace falta si se modifica el circuito.
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
import json

sys.path.insert(0, str(Path(__file__).parent))
from kicad_gen import leer_sexpr  # noqa: E402

HW = Path(__file__).resolve().parent.parent / "hardware"


def buscar_kicad():
    candidatos = [
        shutil.which("kicad-cli"),
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs/KiCad/10.0/bin/kicad-cli.exe"),
        "C:/Program Files/KiCad/10.0/bin/kicad-cli.exe",
        "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli",
    ]
    return next((c for c in candidatos if c and Path(c).exists()), None)


def redes_de_kicad(archivo):
    """{"R1.2": nombre de red} segun la lista de conexiones que calcula KiCad."""
    sal = {}
    raiz = leer_sexpr(Path(archivo).read_text(encoding="utf-8"))
    nets = next(x for x in raiz if isinstance(x, list) and x[0] == "nets")
    for net in nets[1:]:
        campo = {x[0]: x[1].strip('"') for x in net if isinstance(x, list) and len(x) > 1 and isinstance(x[1], str)}
        for n in net:
            if isinstance(n, list) and n[0] == "node":
                d = {x[0]: x[1].strip('"') for x in n if isinstance(x, list)}
                sal[f"{d['ref']}.{d['pin']}"] = campo["name"]
    return sal


def comparar(previstas, reales):
    """Dos pines van a la misma red en KiCad si y solo si van a la misma red prevista."""
    errores = []
    a_real, a_prev = {}, {}
    for pin, red in previstas.items():
        real = reales.get(pin)
        if real is None:
            errores.append(f"{pin}: no aparece en KiCad")
        elif red is None:
            if not real.startswith("unconnected-"):
                errores.append(f"{pin}: deberia estar libre y esta en {real}")
        else:
            if a_real.setdefault(red, real) != real:
                errores.append(f"{pin}: la red {red} esta partida ({a_real[red]} y {real})")
            if a_prev.setdefault(real, red) != red:
                errores.append(f"{pin}: cortocircuito entre {a_prev[real]} y {red}")
    errores += [f"{p}: sobra en KiCad" for p in reales if p not in previstas]
    return errores


def main(exportar=True):
    cli = buscar_kicad()
    if not cli:
        print("OPCIONAL: KiCad 10 no esta instalado. Solo hace falta para modificar el circuito.")
        return None
    previsto = json.loads((HW / "redes_previstas.json").read_text(encoding="utf-8"))
    bien = True
    for nombre in ("cansat", "tierra"):
        sch = HW / f"{nombre}.kicad_sch"
        with tempfile.TemporaryDirectory() as tmp:
            inf, net = Path(tmp, "erc.json"), Path(tmp, "x.net")
            subprocess.run([cli, "sch", "erc", "--severity-all", "--format", "json", "-o", inf, sch], check=True, capture_output=True)
            fallos = [f"{v['severity']}: {v['description']} {[i['description'] for i in v['items']]}" for h in json.loads(inf.read_text(encoding="utf-8"))["sheets"] for v in h["violations"]]
            subprocess.run([cli, "sch", "export", "netlist", "-o", net, sch], check=True, capture_output=True)
            dif = comparar(previsto[nombre]["redes"], redes_de_kicad(net))
        print(f"{nombre}: ERC con {len(fallos)} avisos o errores; {len(dif)} diferencias de conexion en {len(previsto[nombre]['redes'])} pines")
        for f in fallos + dif:
            print("   ", f)
        bien = bien and not fallos and not dif
        if exportar:
            subprocess.run([cli, "sch", "export", "pdf", "-o", HW / f"{nombre}.pdf", sch], check=True, capture_output=True)
    return bien


if __name__ == "__main__":
    sys.exit(0 if main() in (True, None) else 1)
