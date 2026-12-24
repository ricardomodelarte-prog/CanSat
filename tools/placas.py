"""Lee las dos PCB de KiCad (hardware/pcb/cansat_A.kicad_pcb y cansat_B.kicad_pcb) y dibuja dónde va cada pieza.

Uso:  .venv/Scripts/python.exe tools/placas.py            dibujos docs/img/placa-*.png y tablas del Apéndice A de la guía
      .venv/Scripts/python.exe tools/placas.py --comprobar  solo mira si las tablas del Apéndice A están al día

No hay ninguna posición escrita aquí: salen de los archivos de KiCad. Si cambian las placas, se vuelve a ejecutar.
Medidas en mm desde la esquina de arriba a la izquierda de la CARA DE COMPONENTES (x a la derecha, y hacia abajo).
"""
import math
import re
import sys
from functools import lru_cache
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "tools"))
from kicad_gen import leer_sexpr  # noqa: E402

PCB = RAIZ / "hardware" / "pcb"
GUIA = RAIZ / "docs" / "guia-de-montaje.md"
IMG = RAIZ / "docs" / "img"

COLOR_GRUPO = {"modulo": "#bbdefb", "alim": "#ffe0b2", "mando": "#e1bee7", "medida": "#c8e6c9", "otros": "#eceff1"}
NOMBRE_GRUPO = {"modulo": "Módulos", "alim": "Alimentación de 5 V y 12 V", "mando": "Vigilancia y mando del generador", "medida": "Medida (1,65 V, corriente y tensión)", "otros": "Condensadores y resistencias de los módulos"}
_ALIM = {"F1", "F2", "D1", "D4", "FB1", "C1", "C2", "C3", "C4", "C15", "C16", "C17"}
_MANDO = {"R1", "R2", "R3", "R5", "R6", "C5", "C6", "C18", "C24", "FB2", "Q1", "Q2", "Q3", "Q4", "R21", "R22"} | {f"R{i}" for i in range(10, 20)}
_MEDIDA = {"R20", "R23", "R24", "R25", "R26", "R32", "C12", "C19", "C20", "C21", "C22", "C23", "D5", "D6", "D7", "D8", "D9"}
ELECTROLITICOS = {"C1", "C3", "C7", "C9", "C13", "C15", "C16", "C19"}
NOMBRE_MODULO = {"U2": "Pololu 5 V", "U3": "Pololu 12 V", "U4": "ESP32", "U5": "Ra-02", "U7": "ADS1115"}


def _h(x, clave):
    return [h for h in x if isinstance(h, list) and h and h[0] == clave]


def _n(h):
    return [float(v) for v in h[1:] if re.fullmatch(r"-?[\d.]+(e-?\d+)?", str(v))]


def _s(v):
    return v.strip('"')


class Pieza:
    """Una pieza (o el agujero de un cable) de la placa. patillas = [(número, x, y, red, (ancho, alto) de la isla)]."""

    def __init__(self, ref, valor, huella, patillas, caja, lineas):
        self.ref, self.valor, self.huella, self.patillas, self.caja, self.lineas = ref, valor, huella, patillas, caja, lineas

    @property
    def es_cable(self):
        return self.huella.startswith("Cable")

    @property
    def grupo(self):
        r = self.ref
        return ("modulo" if r in NOMBRE_MODULO else "alim" if r in _ALIM else "mando" if r in _MANDO else "medida" if r in _MEDIDA else "otros")


@lru_cache(maxsize=None)
def leer(placa):
    """(ancho, alto, [Pieza]) de la placa 'A' o 'B'."""
    raiz = leer_sexpr((PCB / f"cansat_{placa}.kicad_pcb").read_text(encoding="utf-8"))
    raiz = raiz[0] if isinstance(raiz[0], list) else raiz
    bordes = [_n(_h(g, e)[0]) for g in _h(raiz, "gr_line") if _s(_h(g, "layer")[0][1]) == "Edge.Cuts" for e in ("start", "end")]
    x0, y0 = min(p[0] for p in bordes), min(p[1] for p in bordes)
    ancho, alto = max(p[0] for p in bordes) - x0, max(p[1] for p in bordes) - y0
    piezas = []
    for f in _h(raiz, "footprint"):
        at = _n(_h(f, "at")[0]) + [0.0]
        ang = math.radians(at[2])
        c, s = math.cos(ang), math.sin(ang)

        def g(x, y):
            return at[0] - x0 + x * c + y * s, at[1] - y0 - x * s + y * c

        prop = {_s(p[1]): _s(p[2]) for p in _h(f, "property")}
        pat = []
        for p in _h(f, "pad"):
            a, t = _n(_h(p, "at")[0]) + [0.0], _n(_h(p, "size")[0])
            red = _h(p, "net")
            if round((a[2] if len(a) > 3 else 0.0) / 90) % 2:
                t = t[::-1]
            pat.append((_s(p[1]), *g(a[0], a[1]), _s(red[0][-1]) if red else "", tuple(t)))
        borde, dib = [], []
        for cl in ("fp_line", "fp_rect", "fp_circle", "fp_arc", "fp_poly"):
            for d in _h(f, cl):
                capa = _s(_h(d, "layer")[0][1])
                pts = [_n(q) for k in ("start", "mid", "end", "center") for q in _h(d, k)]
                if cl == "fp_circle":
                    (ce,), (fi,) = [_n(q) for q in _h(d, "center")], [_n(q) for q in _h(d, "end")]
                    r = math.hypot(fi[0] - ce[0], fi[1] - ce[1])
                    pts = [(ce[0] - r, ce[1] - r), (ce[0] + r, ce[1] + r)]
                pts += [_n(q) for p in _h(d, "pts") for q in _h(p, "xy")]
                q = [g(*p[:2]) for p in pts]
                (borde if capa == "F.CrtYd" else dib if capa in ("F.SilkS", "F.Fab") else []).extend(q)
        pts = dib or borde or [(p[1], p[2]) for p in pat]
        caja = (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))
        piezas.append(Pieza(prop["Reference"], prop["Value"], _s(f[1]).split(":")[-1], pat, caja, (dib, borde)))
    return ancho, alto, piezas


def orden(p):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", p.ref)]


def cargar():
    """{'A': [Pieza], 'B': [Pieza]} sin los agujeros de los cables."""
    return {k: sorted((p for p in leer(k)[2] if not p.es_cable), key=orden) for k in "AB"}


def cables(placa):
    """{'W09': (x, y, red)}: el agujero de cada cable en la placa."""
    return {p.ref: p.patillas[0][1:4] for p in leer(placa)[2] if p.es_cable}


def polaridad(p):
    r = p.ref
    if r in ELECTROLITICOS:
        return "Pata larga (+) en la patilla 1. Franja blanca = −"
    if r == "D7":
        return "No tiene sentido (bidireccional)"
    if re.fullmatch(r"D\d+", r):
        return "Banda (cátodo) en la patilla 1"
    if r in ("Q1", "Q2"):
        return "Letras de frente, patas abajo: G, D, S = 1, 2, 3"
    if r in ("Q3", "Q4", "Q5"):
        return "Cara plana de frente, patas abajo: C, B, E = 1, 2, 3"
    if r in ("U2", "U3"):
        return "Patilla 1 = VIN, 2 = GND, 3 = VOUT. Mirar el rótulo del módulo"
    if r == "U4":
        return "Antena hacia el borde de abajo; USB hacia los agujeros de cables"
    if r == "U5":
        return "Conector de antena hacia C8"
    if r == "U7":
        return "VDD en la patilla 1. Mirar el rótulo del módulo"
    return "No tiene"


def dibujar(ax, placa, cara="componentes", ox=0.0, oy=0.0, pt=5.0, resaltar=None, lw=0.6):
    """Dibuja la placa a tamaño real en un eje en mm con la y hacia abajo. cara='soldadura' la dibuja en espejo.
    resaltar = piezas y cables que van en color; el resto, en gris claro."""
    from matplotlib.patches import Circle, Rectangle
    import dibujos as D

    ancho, alto, piezas = leer(placa)
    espejo = cara == "soldadura"
    fx = (lambda x: ox + ancho - x) if espejo else (lambda x: ox + x)
    ax.add_patch(Rectangle((ox, oy), ancho, alto, fc="#fbfdf8", ec="#111111", lw=1.4 * lw, zorder=1))
    for p in piezas:
        vivo = resaltar is None or p.ref in resaltar
        if not p.es_cable:
            x0, y0, x1, y1 = p.caja
            a, b = sorted((fx(x0), fx(x1)))
            ax.add_patch(Rectangle((a, oy + y0), b - a, y1 - y0, fc=COLOR_GRUPO[p.grupo] if vivo else "#f4f4f4", ec="#333333" if vivo else "#cccccc", lw=lw,
                                   ls="--" if espejo else "-", alpha=0.55 if espejo else 1.0, zorder=2))
        for num, x, y, red, (tw, th) in p.patillas:
            col = D.color_red(red or None) if vivo else "#d0d0d0"
            if abs(tw - th) > 0.05:
                if espejo:
                    continue  # los contactos de la radio solo están en la cara de componentes
                ax.add_patch(Rectangle((fx(x) - tw / 2, oy + y - th / 2), tw, th, fc=col, ec="none", zorder=4))
            else:
                ax.add_patch(Circle((fx(x), oy + y), tw / 2, fc=col, ec="#222222" if vivo else "#cccccc", lw=0.5 * lw, zorder=4))
                ax.add_patch(Circle((fx(x), oy + y), tw / 4, fc="white", ec="none", zorder=5))
            if vivo and num == "1" and not p.es_cable:
                ax.add_patch(Circle((fx(x), oy + y), tw / 2 + 0.35, fc="none", ec="#d50000", lw=1.6 * lw, zorder=6))
        if p.es_cable:
            x, y = p.patillas[0][1:3]
            ax.text(fx(x), oy + y + (-1.0 if y > alto / 2 else 0.95), p.ref[1:], fontsize=0.8 * pt, ha="center", va="bottom" if y > alto / 2 else "top", color="#0d47a1" if vivo else "#bbbbbb", zorder=7,
                    fontweight="bold")
        else:
            x0, y0, x1, y1 = p.caja
            tx, ty = fx((x0 + x1) / 2), oy + (y0 + y1) / 2
            w, h = x1 - x0, y1 - y0
            nom = p.ref + (f"\n{NOMBRE_MODULO[p.ref]}" if p.ref in NOMBRE_MODULO else "")
            ax.text(tx, ty, nom, fontsize=pt * (1.35 if p.ref in ("U4", "U5", "U7") else 1.0), ha="center", va="center", rotation=90 if h > 1.4 * w and p.ref not in ("U4",) else 0,
                    color="#111111" if vivo else "#aaaaaa", zorder=8, fontweight="bold", linespacing=1.05,
                    bbox=dict(boxstyle="square,pad=0.08", fc="white", ec="none", alpha=0.72))
    return ancho, alto


def guardar_dibujos():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    rutas = []
    tit = {"A": "PLACA A (control y radio)", "B": "PLACA B (alimentación y medida)"}
    for k in "AB":
        for cara, suf in (("componentes", "componentes"), ("soldadura", "soldadura")):
            fig, ax = plt.subplots(figsize=(8.6, 11.0))
            w, h = dibujar(ax, k, cara, pt=9.5, lw=1.4)
            ax.set_xlim(-1.5, w + 1.5), ax.set_ylim(h + 8.6, -5.5)
            ax.set_aspect("equal"), ax.axis("off")
            ax.text(w / 2, -2.2, f"{tit[k]} · " + ("cara de componentes" if cara == "componentes" else "cara de SOLDADURA (en espejo)"), ha="center", fontsize=13, fontweight="bold")
            for i, (n, c) in enumerate([("GND", "GND"), ("+3V3", "+3V3"), ("+5V", "+5V"), ("12 V", "HV_IN"), ("batería", "VBAT"), ("1,65 V", "VBIAS"), ("señales", "SDA")]):
                import dibujos as D
                ax.plot([2 + i * 7], [h + 2.6], "o", color=D.color_red(c), ms=7)
                ax.text(3 + i * 7, h + 2.6, n, fontsize=8.5, va="center")
            ax.text(0, h + 5.2, "Círculo rojo: patilla 1. Número azul: el agujero de ese cable (09 = W09). Medida real: 50,8 × 60,96 mm.", fontsize=8.5, va="center")
            ax.text(0, h + 7.4, "Dibujado por tools/placas.py a partir de hardware/pcb/cansat_%s.kicad_pcb" % k, fontsize=7, va="center", color="#666666")
            r = IMG / f"placa-{k}-{suf}.png"
            fig.savefig(r, dpi=110, bbox_inches="tight", pad_inches=0.12)
            plt.close(fig)
            rutas.append(r)
    return rutas


def coma(v):
    return f"{v:.1f}".replace(".", ",")


def tabla_md(placa):
    f = ["| Pieza | Valor | Patilla 1 (mm) | Las demás patillas (mm) | Hacia dónde va |", "|---|---|---|---|---|"]
    for p in cargar()[placa]:
        q = sorted((q for q in p.patillas if q[0]), key=lambda q: int(q[0]) if q[0].isdigit() else 99)
        xy = [f"{coma(a[1])}; {coma(a[2])}" for a in q]
        if p.ref == "U4":
            resto = f"15 en {xy[14]}; 16 en {xy[15]}; 30 en {xy[29]}"
        elif len(xy) > 4:
            resto = f"{q[-1][0]} en {xy[-1]}"
        else:
            resto = " · ".join(xy[1:])
        f.append(f"| {p.ref} | {p.valor} | {xy[0]} | {resto} | {polaridad(p)} |")
    return "\n".join(f)


def al_dia(escribir=False):
    """Las tablas del Apéndice A de la guía, entre las marcas <!-- placa A --> y <!-- fin placa A -->."""
    t = GUIA.read_text(encoding="utf-8")
    n = t
    for k in "AB":
        a, b = f"<!-- placa {k} -->", f"<!-- fin placa {k} -->"
        assert a in n and b in n, f"faltan las marcas {a} en la guía"
        n = n.split(a)[0] + a + "\n" + tabla_md(k) + "\n" + b + n.split(b)[1]
    if escribir and n != t:
        GUIA.write_text(n, encoding="utf-8", newline="\n")
    return n == t


def main():
    if "--comprobar" in sys.argv:
        ok = al_dia()
        print("Apéndice A al día" if ok else "El Apéndice A no coincide con las placas: ejecuta python tools/placas.py")
        return 0 if ok else 1
    for r in guardar_dibujos():
        print("Escrito", r.relative_to(RAIZ).as_posix())
    al_dia(escribir=True)
    print("Apéndice A de la guía, al día")
    return 0


if __name__ == "__main__":
    sys.exit(main())
