"""Saca lo que se manda a fabricar (gerbers y taladros, en un zip por placa) y un PDF para el taller con las dos caras y el plano de montaje.

    python fabricar.py     escribe ../fabricacion/ y ../cansat_A.pdf, cansat_B.pdf
"""
import json
import subprocess
import sys
import tempfile
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import reglas as rg
from drc import CLI

CAPAS = "F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts"


def corre(*a):
    r = subprocess.run([CLI, *map(str, a)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert r.returncode == 0, r.stderr + r.stdout


def hazlo(k):
    pcb = rg.PCB / f"cansat_{k}.kicad_pcb"
    sal = rg.PCB / "fabricacion"
    sal.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        corre("pcb", "export", "gerbers", "-l", CAPAS, "--subtract-soldermask", "-o", t + "/", pcb)
        corre("pcb", "export", "drill", "--excellon-separate-th", "-o", t + "/", pcb)
        z = sal / f"cansat_{k}_{rg.VERSION}.zip"
        with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as q:
            for f in sorted(Path(t).iterdir()):
                i = zipfile.ZipInfo(f.name, (2026, 12, 24, 0, 0, 0))        # misma fecha siempre: el zip sale igual si nada cambia
                i.compress_type = zipfile.ZIP_DEFLATED
                q.writestr(i, f.read_bytes())
            n = [x.filename for x in q.filelist]
    print(f"  placa {k}: {z.name} con {len(n)} archivos: {' '.join(n)}")


def laminas(k):
    """PDF de tres hojas A4 a escala 3:1. La cara de soldadura se ve desde detrás, como la verá quien suelda."""
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib.backends.backend_pdf import PdfPages
    from matplotlib.collections import LineCollection, PatchCollection
    from matplotlib.patches import Circle, PathPatch, Rectangle
    from matplotlib.path import Path as Camino
    import matplotlib.pyplot as plt
    import numpy as np
    C = json.loads((rg.AQUI / f"salida/cobre-{k}.json").read_text(encoding="utf-8"))
    D = json.loads((rg.AQUI / "salida/placas.json").read_text(encoding="utf-8"))[k]
    W, H, E = D["ancho"], D["alto"], 3.
    camino = lambda pol: Camino.make_compound_path(*[Camino(np.vstack([c, c[:1]]), closed=True) for c in pol])
    with PdfPages(rg.PCB / f"cansat_{k}.pdf", metadata=dict(Title=f"PCB {k} del CanSat {rg.VERSION}", CreationDate=None)) as pdf:
        for hoja, titulo in enumerate(("cara de componentes", "cara de soldadura, vista desde detrás", "plano de montaje, cara de componentes")):
            fig = plt.figure(figsize=(210 / 25.4, 297 / 25.4))
            ax = fig.add_axes([(210 - W * E) / 2 / 210, (297 - H * E) / 2 / 297, W * E / 210, H * E / 297])
            ax.set_xlim(*((W, 0) if hoja == 1 else (0, W))), ax.set_ylim(H, 0), ax.axis("off")
            pt = E * 72 / 25.4                       # puntos por milímetro de placa
            ax.add_patch(Rectangle((0, 0), W, H, fc="white", ec="black", lw=1, clip_on=False))
            c = int(hoja == 1)
            if hoja < 2:
                ax.add_collection(PatchCollection([PathPatch(camino(z["pol"])) for z in C["zonas"] if z["c"] == c], fc="#d9e6dc", ec="none"))
                for w in sorted({t["w"] for t in C["pistas"]}):
                    q = [(t["a"], t["b"]) for t in C["pistas"] if t["c"] == c and t["w"] == w and t["red"] != "GND"]
                    ax.add_collection(LineCollection(q, colors="#c98a3c", linewidths=w * pt, capstyle="round"))
                ax.add_collection(PatchCollection([Circle(v["p"], v["d"] / 2) for v in C["vias"]], fc="#c98a3c", ec="none"))
                ax.add_collection(PatchCollection([Circle(v["p"], v["t"] / 2) for v in C["vias"]], fc="white", ec="none"))
            ax.add_collection(PatchCollection([Circle(p["p"], p["d"] / 2) for p in C["pads"] if p["t"]], fc="#e3b341" if hoja < 2 else "#e8e8e8", ec="#777777", lw=.3))
            if not c:                                # almohadillas sin agujero, solo en la cara de componentes
                ax.add_collection(LineCollection([(p["a"], p["b"]) for p in C["pads"] if not p["t"]], colors="#e3b341" if hoja < 2 else "#cccccc", linewidths=1.2 * pt, capstyle="round"))
            ax.add_collection(PatchCollection([Circle(p["p"], p["t"] / 2) for p in C["pads"] if p["t"]], fc="white", ec="#777777", lw=.3))
            if hoja < 2:
                ax.add_collection(PatchCollection([PathPatch(camino(s)) for s in C["seri"][c]], fc="black", ec="none", zorder=5))
            else:
                import math
                for h in D["huellas"]:
                    a = math.radians(h["giro"])
                    g = lambda x, y: (h["x"] + x * math.cos(a) + y * math.sin(a), h["y"] - x * math.sin(a) + y * math.cos(a))
                    if h["tipo"].startswith("W"):
                        ax.text(h["x"] + (0 if h["y"] < 20 else 2.4), h["y"] + (1.7 if h["y"] < 20 else 0), h["ref"].strip("W") if h["y"] < 20 else h["ref"], fontsize=6.5, ha="center", va="center", color="#1f5fa8")
                        continue
                    p = [g(x, y) for x, y in ((h["caja"][0], h["caja"][1]), (h["caja"][2], h["caja"][3]))]
                    x0, x1, y0, y1 = min(p[0][0], p[1][0]), max(p[0][0], p[1][0]), min(p[0][1], p[1][1]), max(p[0][1], p[1][1])
                    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="none", ec="black", lw=.6))
                    q = g(0, 0)
                    ax.add_patch(Circle(q, h["corona"] / 2, fc="none", ec="#c0392b", lw=1.2))
                    alto = y1 - y0 > 1.3 * (x1 - x0)
                    mod = h["ref"][0] == "U"
                    ax.text((x0 + x1) / 2, (y0 + y1) / 2, h["ref"] + ("\n" + h["valor"].split(" (")[0] if mod else ""), fontsize=9 if mod else 7.5, weight="bold", ha="center", va="center", rotation=90 if alto and not mod else 0, zorder=9,
                            bbox=dict(fc="white", ec="none", alpha=.75, pad=.4))
            fig.text(.5, .965, f"PCB {k} del CanSat, {rg.VERSION}, {rg.GROSOR:.1f} mm".replace(".0 mm", ",0 mm") + f": {titulo}", ha="center", fontsize=12, weight="bold")
            fig.text(.5, .945, f"Escala 3:1. Medida real: {W} x {H} mm.".replace(".8", ",8").replace("0.9", "0,9"), ha="center", fontsize=10)
            pie = {0: "Naranja: pistas. Verde: plano de masa (GND). Negro: serigrafía. El número de cada agujero de arriba es su cable: 10 = W10.",
                   1: "Es la cara por la que se suelda. Está dibujada como se ve al darle la vuelta a la placa.",
                   2: "Círculo rojo: patilla 1 (en los condensadores electrolíticos, el +; en los diodos, la banda). Azul: número de cable."}[hoja]
            fig.text(.5, .055, pie, ha="center", fontsize=9)
            if hoja == 2:
                n = [f"{h['ref']}: {h['nota']}" for h in D["huellas"] if h["nota"]]
                fig.text(.5, .016, "\n".join(n), ha="center", va="bottom", fontsize=7, color="#c0392b")
            pdf.savefig(fig), fig.savefig(rg.AQUI / f"salida/lamina-{k}{hoja + 1}.png", dpi=110), plt.close(fig)
    print(f"  cansat_{k}.pdf: 3 hojas")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    with ThreadPoolExecutor(2) as ex:
        list(ex.map(hazlo, "AB"))
    for k in "AB":
        laminas(k)
