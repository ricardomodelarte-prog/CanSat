"""Pasa el DRC de KiCad a las dos placas y resume lo que sale.   python drc.py [A|B]"""
import collections
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import reglas as rg

CLI = Path(os.environ["LOCALAPPDATA"]) / "Programs/KiCad/10.0/bin/kicad-cli.exe"


def drc(pcb, sal):
    # primero se rellena el plano de masa con todas las reglas y se guarda; luego se comprueba el archivo tal como queda
    subprocess.run([CLI, "pcb", "drc", "--refill-zones", "--save-board", "--format", "json", "-o", sal, pcb], capture_output=True, check=True)
    r = subprocess.run([CLI, "pcb", "drc", "--severity-all", "--format", "json", "-o", sal, pcb], capture_output=True)
    assert Path(sal).exists(), r.stderr
    d = json.loads(Path(sal).read_text(encoding="utf-8"))
    return d["violations"], d["unconnected_items"]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    KK = sys.argv[1] if len(sys.argv) > 1 else "AB"
    with ThreadPoolExecutor(2) as ex:
        R = list(ex.map(lambda k: drc(rg.PCB / f"cansat_{k}.kicad_pcb", rg.AQUI / f"salida/drc-{k}.json"), KK))
    mal = 0
    for k, (v, u) in zip(KK, R):
        print(f"  placa {k}: {len(v)} avisos o errores del DRC {dict(collections.Counter(x['type'] for x in v))}; {len(u)} uniones sin hacer")
        mal += len(v) + len(u)
        vistos = collections.Counter()
        for x in v + u:
            vistos[x["type"]] += 1
            if vistos[x["type"]] <= 5:
                print(f"      {x['type']}: {x['description'].split('(')[-1][:110]}", [(i["description"][:48], round(i["pos"]["x"] - 100, 2), round(i["pos"]["y"] - 60, 2)) for i in x["items"]])
    sys.exit(bool(mal))
