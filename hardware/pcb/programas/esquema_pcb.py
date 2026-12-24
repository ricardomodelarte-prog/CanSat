"""Escribe el esquema de KiCad de la versión con PCB, con los cambios de la v4 y la huella de cada pieza, y lo comprueba.

No copia ni toca tools/esquemas.py: lo lee, le cambia las líneas de CAMBIOS y lo ejecuta para escribir en hardware/pcb/.
Si una línea ya no está igual, se para. Las conexiones son las mismas: solo desaparece U3.4, porque el elevador nuevo tiene tres patillas.

    python esquema_pcb.py       escribe ../cansat_pcb*.kicad_sch y ../comprobacion-esquema.csv
"""
import csv
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import reglas as rg

RAIZ = rg.PCB.parents[1]
sys.path.insert(0, str(RAIZ / "tools"))
import kicad_gen   # noqa: E402
import kicad   # noqa: E402

CAMBIOS = [
    ('HW = RAIZ / "hardware"', 'HW = RAIZ / "hardware/pcb"'),
    ('modulo("Elevador_12V_MT3608", [("1", "VIN+", PI), None, ("2", "VIN-", PI)], [("3", "VOUT+", PO), None, ("4", "VOUT-", P)], ancho=14)',
     'modulo("Elevador_12V_U3V16F12", [("1", "VIN", PI), None, ("2", "GND", PI)], [("3", "VOUT", PO)], ancho=14)'),
    ('h.c("U3", "cansat:Elevador_12V_MT3608", "MT3608 a 12,0 V", 120, y + 2, redes={"1": "BAT_HV_L*", "2": "GND", "3": "+12V_HV*", "4": "GND"}, largo=2)',
     'h.c("U3", "cansat:Elevador_12V_U3V16F12", "U3V16F12", 120, y + 2, redes={"1": "BAT_HV_L*", "2": "GND", "3": "+12V_HV*"}, largo=2)'),
    ('"Ajustar U3 a 12,0 V con el generador desconectado y fijar el tornillo con barniz."', '"U3 da 12 V fijos: no tiene tornillo de ajuste. W50 y W51 unen las dos varillas de acero a GND."'),
    ('"Transistor_FET:IRF9540N", "IRF9540N"', '"Transistor_FET:IRF9540N", "IRFU9024N"'),
    ('Proyecto("cansat", "CanSat con propulsor ionico"', 'Proyecto("cansat_pcb", "CanSat con propulsor ionico, version con PCB"'),
    ('r = Hoja(pr, "cansat", "CanSat con propulsor ionico: indice")', 'r = Hoja(pr, "cansat_pcb", "CanSat con propulsor ionico, version con PCB: indice")'),
    ('"CANSAT CON PROPULSOR IONICO (EHD)"', '"CANSAT CON PROPULSOR IONICO (EHD), VERSION CON PCB"'),
    *((f'"cansat_{n}"', f'"cansat_pcb_{n}"') for n in ("alimentacion", "control", "mando", "alta_tension")),
    ("proyectos = [cansat(), tierra()]\n    simbolos = {**proyectos[0].propios, **proyectos[1].propios}", "proyectos = [cansat()]\n    simbolos = proyectos[0].propios"),
    ('(HW / "redes_previstas.json")', '(HW / "programas/salida/redes_esquema.json")'),
]


def genera():
    D = json.loads((rg.AQUI / "salida/placas.json").read_text(encoding="utf-8"))
    huella = {h["ref"]: "cansat_pcb:" + h["huella"] for k in "AB" for h in D[k]["huellas"] if not h["tipo"].startswith("W")}
    # la huella se escribe al colocar cada símbolo
    t = (RAIZ / "tools/kicad_gen.py").read_text(encoding="utf-8")
    viejo = 's += prop("Footprint", "", 0, 0, True) + prop("Datasheet"'
    assert t.count(viejo) == 1
    kicad_gen.HUELLA = huella
    t = t.replace(viejo, 's += prop("Footprint", HUELLA.get(ref, ""), 0, 0, True) + prop("Datasheet"')
    for a, b in (('(date "2026-12-17")', '(date "2026-12-24")'), ('(rev "1")', f'(rev "{rg.VERSION[1:]}")'), ("Generado con tools/esquemas.py - los pines coinciden", "Generado con esquema_pcb.py - los pines coinciden")):
        assert t.count(a) == 1, a
        t = t.replace(a, b)
    exec(compile(t, "kicad_gen.py", "exec"), kicad_gen.__dict__)
    t = (RAIZ / "tools/esquemas.py").read_text(encoding="utf-8")
    for a, b in CAMBIOS:
        assert t.count(a) == 1, f"esquemas.py: aparece {t.count(a)} veces y no 1: {a}"
        t = t.replace(a, b)
    mod = dict(__name__="esquemas_pcb", __file__=str(RAIZ / "tools/esquemas.py"))
    exec(compile(t, "esquemas.py", "exec"), mod)
    mod["main"]()
    return huella


def comprueba(huella):
    F, mal = [], []
    ap = lambda n, v, lim, ok: (F.append([n, v, lim, "sí" if ok else "NO"]), ok or mal.append(n))
    cli, sch = kicad.buscar_kicad(), rg.PCB / "cansat_pcb.kicad_sch"
    with tempfile.TemporaryDirectory() as tmp:
        inf, net = Path(tmp, "erc.json"), Path(tmp, "x.net")
        subprocess.run([cli, "sch", "erc", "--severity-all", "--format", "json", "-o", inf, sch], check=True, capture_output=True)
        fallos = [f"{v['type']}: {v['description']} {[i['description'] for i in v['items']]}" for h in json.loads(inf.read_text(encoding="utf-8"))["sheets"] for v in h["violations"]]
        subprocess.run([cli, "sch", "export", "netlist", "-o", net, sch], check=True, capture_output=True)
        subprocess.run([cli, "sch", "export", "pdf", "-o", rg.PCB / "cansat_pcb.pdf", sch], check=True, capture_output=True)
        real = kicad.redes_de_kicad(net)
    ap("avisos y errores del ERC de KiCad", len(fallos), 0, not fallos)
    v4 = json.loads((RAIZ / "hardware/redes_previstas.json").read_text(encoding="utf-8"))["cansat"]
    v4 = {k: v for k, v in v4["redes"].items() if k != "U3.4"}
    dif = kicad.comparar(v4, real)
    ap("patillas del esquema comparadas con el circuito v4", len(v4), "", True)
    ap("diferencias de conexión entre el esquema y el circuito v4", len(dif), 0, not dif)
    f = rg.AQUI / "salida/uniones.json"
    ap("piezas de las placas con su huella puesta en el esquema", len(huella), 74, len(huella) == 74)
    # sabotaje: una patilla cambiada de red en la lista del esquema
    x = dict(real)
    x["R4.1"], x["R4.2"] = x["R4.2"], x["R4.1"]
    n = len(kicad.comparar(v4, x))
    ap("sabotaje detectado: R4 con sus dos redes cambiadas", n, "más de 0", n > 0)
    for q in fallos + dif:
        print("    ", q)
    with (rg.PCB / "comprobacion-esquema.csv").open("w", newline="", encoding="utf-8") as g:
        w = csv.writer(g, delimiter=";")
        w.writerow(["comprobacion", "resultado", "limite", "bien"])
        w.writerows(F)
    print(f"  esquema: ERC con {len(fallos)} avisos; {len(dif)} diferencias con el circuito v4 en {len(v4)} patillas; sabotaje: {n} avisos")
    return mal


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(bool(comprueba(genera())))
