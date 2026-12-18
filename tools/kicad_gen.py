"""Pequeno generador de esquemas de KiCad 10.

Dibuja simbolos, cables, etiquetas y uniones, y guarda a que red debe ir cada pin.
Esa lista se compara despues con la que calcula KiCad (tools/comprobar.py).
Unidad de dibujo: u = 1,27 mm. El eje Y crece hacia abajo, como en KiCad.
"""
import os
import re
import uuid
from pathlib import Path

U = 1.27
ESPACIO = uuid.UUID("5d0c2f5e-0c0a-4c55-9a51-2f6d3a0c4e43")


def uid(*partes):
    """Identificador fijo: regenerar el esquema no cambia los que ya habia."""
    return str(uuid.uuid5(ESPACIO, "/".join(map(str, partes))))


def mm(v):
    return f"{v * U:.4f}".rstrip("0").rstrip(".")


# --- Lectura de las librerias de KiCad ---------------------------------------
def leer_sexpr(texto):
    pila, actual = [], []
    for m in re.finditer(r'"((?:[^"\\]|\\.)*)"|([()])|([^\s()"]+)', texto):
        if m.group(2) == "(":
            pila.append(actual)
            actual = []
        elif m.group(2) == ")":
            hijo, actual = actual, pila.pop()
            actual.append(hijo)
        elif m.group(1) is not None:
            actual.append('"' + m.group(1) + '"')
        else:
            actual.append(m.group(3))
    return actual[0]


def escribir_sexpr(x, n=0):
    if not isinstance(x, list):
        return x
    if all(not isinstance(h, list) for h in x):
        return "(" + " ".join(x) + ")"
    s = "(" + " ".join(h for h in x if not isinstance(h, list))
    # El orden entre atomos y listas solo importa al principio, y ahi los atomos van primero.
    for h in x:
        if isinstance(h, list):
            s += "\n" + "\t" * (n + 1) + escribir_sexpr(h, n + 1)
    return s + "\n" + "\t" * n + ")"


def carpeta_kicad():
    candidatos = [
        os.environ.get("KICAD_SYMBOLS", ""),
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs/KiCad/10.0/share/kicad/symbols"),
        "C:/Program Files/KiCad/10.0/share/kicad/symbols",
        "/usr/share/kicad/symbols",
        "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols",
    ]
    for c in candidatos:
        if c and Path(c, "Device.kicad_sym").exists():
            return Path(c)
    raise SystemExit("No encuentro los simbolos de KiCad 10. Indica la carpeta en KICAD_SYMBOLS.")


_cache = {}


def simbolo_kicad(lib, nombre):
    if lib not in _cache:
        _cache[lib] = {s[1].strip('"'): s for s in leer_sexpr((carpeta_kicad() / f"{lib}.kicad_sym").read_text(encoding="utf-8")) if isinstance(s, list) and s[0] == "symbol"}
    return _cache[lib][nombre]


def renombrar(sim, viejo, nuevo):
    """Copia un simbolo con otro nombre (tambien el de sus partes internas)."""
    sal = []
    for h in sim:
        if isinstance(h, list) and h[0] == "symbol":
            h = ["symbol", h[1].replace(f'"{viejo}_', f'"{nuevo}_')] + h[2:]
        sal.append(h)
    sal[1] = f'"{nuevo}"'
    return sal


def modulo(nombre, izq, der, ancho=20, ref="U"):
    """Rectangulo con pines a los lados. Cada pin: (numero, nombre, tipo) o None para dejar hueco."""
    filas = max(len(izq), len(der))
    alto = filas * 2 + 2
    arriba = filas - 1 + filas % 2  # centrado y siempre en la rejilla de 2u
    y0 = arriba + 2

    def texto(t, oculto=False):
        e = ["effects", ["font", ["size", "1.27", "1.27"]]]
        return e + [["hide", "yes"]] if oculto else e

    def prop(k, v, x, y, oculto=False):
        p = ["property", f'"{k}"', f'"{v}"', ["at", mm(x), mm(y), "0"]]
        if oculto:
            p.append(["hide", "yes"])
        return p + [texto("")]

    pines = []
    for lado, lista in ((-1, izq), (1, der)):
        for i, p in enumerate(lista):
            if p is None:
                continue
            num, nom, tipo = p
            pines.append(["pin", tipo, "line", ["at", mm(lado * (ancho / 2 + 2)), mm(arriba - 2 * i), "0" if lado < 0 else "180"], ["length", "2.54"],
                          ["name", f'"{nom}"', texto("")], ["number", f'"{num}"', texto("")]])
    rect = ["rectangle", ["start", mm(-ancho / 2), mm(y0)], ["end", mm(ancho / 2), mm(y0 - alto)],
            ["stroke", ["width", "0.254"], ["type", "default"]], ["fill", ["type", "background"]]]
    return ["symbol", f'"{nombre}"', ["pin_names", ["offset", "1.016"]], ["exclude_from_sim", "no"], ["in_bom", "yes"], ["on_board", "yes"],
            prop("Reference", ref, 0, y0 + 2), prop("Value", nombre, 0, y0 - alto - 2), prop("Footprint", "", 0, 0, True), prop("Datasheet", "", 0, 0, True), prop("Description", "", 0, 0, True),
            ["symbol", f'"{nombre}_0_1"', rect], ["symbol", f'"{nombre}_1_1"'] + pines]


def pines_de(sim):
    """{numero: (x, y, angulo)} en unidades u y con Y hacia arriba."""
    sal = {}
    for parte in sim:
        if isinstance(parte, list) and parte[0] == "symbol":
            for p in parte:
                if isinstance(p, list) and p[0] == "pin":
                    at = next(h for h in p if isinstance(h, list) and h[0] == "at")
                    num = next(h for h in p if isinstance(h, list) and h[0] == "number")[1].strip('"')
                    sal[num] = (float(at[1]) / U, float(at[2]) / U, int(float(at[3])))
    return sal


ENERGIA = {"GND": ("GND", 1), "+3V3": ("+3V3", -1), "+5V": ("+5V", -1)}


class Proyecto:
    def __init__(self, nombre, titulo, propios):
        self.nombre, self.titulo = nombre, titulo
        self.propios = {s[1].strip('"'): s for s in propios}
        self.hojas = []
        self.redes = {}  # "R1.2" -> red
        self.valores = {}
        self.raiz = uid(nombre, "raiz")
        self.n_pwr = 0

    def simbolo(self, lib_id):
        """Busca el simbolo y lo apunta en la libreria del proyecto, para que los
        esquemas se abran igual en un ordenador sin las librerias de KiCad."""
        lib, n = lib_id.split(":")
        if n not in self.propios:
            self.propios[n] = simbolo_kicad(lib, n)
        return self.propios[n]


class Hoja:
    def __init__(self, pr, archivo, titulo, papel="A4"):
        self.pr, self.archivo, self.titulo, self.papel = pr, archivo, titulo, papel
        self.uuid = pr.raiz if not pr.hojas else uid(pr.nombre, archivo, "hoja")
        self.sub = uid(pr.nombre, archivo, "sub")
        self.es_raiz = not pr.hojas
        self.items, self.usados, self.segmentos, self.puntos, self.pin = [], {}, [], [], {}
        self.n = 0
        pr.hojas.append(self)

    def _id(self, *p):
        self.n += 1
        return uid(self.pr.nombre, self.archivo, self.n, *p)

    @property
    def ruta(self):
        return f"/{self.pr.raiz}" if self.es_raiz else f"/{self.pr.raiz}/{self.sub}"

    # --- componentes ---
    def c(self, ref, lib_id, valor, x, y, rot=0, espejo="", redes=None, largo=4, pos_ref=None, pos_val=None, ocultar_valor=False):
        """Coloca un componente. redes = {pin: red}. Un '*' al final de la red significa
        'ya lo cableo yo': no se dibuja etiqueta, pero se comprueba igual."""
        sim = self.pr.simbolo(lib_id)
        es_modulo = lib_id.startswith("cansat:")
        lib_id = "cansat:" + lib_id.split(":")[1]
        self.usados[lib_id] = sim
        pines = pines_de(sim)
        es_pwr = ref.startswith("#")
        ang = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}[rot]
        for num, (px, py, pa) in pines.items():
            qx, qy = px * ang[0] - py * ang[1], px * ang[1] + py * ang[0]
            dx, dy = [(-1, 0), (0, -1), (1, 0), (0, 1)][pa // 90]  # hacia fuera
            ox, oy = dx * ang[0] - dy * ang[1], dx * ang[1] + dy * ang[0]
            if espejo == "y":
                qx, ox = -qx, -ox
            elif espejo == "x":
                qy, oy = -qy, -oy
            self.pin[f"{ref}.{num}"] = (round(x + qx, 3), round(y - qy, 3), ox, -oy)
            self.puntos.append((round(x + qx, 3), round(y - qy, 3)))
        vertical = rot in (90, 270)
        if pos_ref is None:
            if len(pines) == 2 and not es_pwr and not es_modulo:
                largo_txt = max(len(ref), len(valor)) * 0.45 + 2.2
                horizontal = abs(self.pin[f"{ref}.1"][1] - self.pin[f"{ref}.2"][1]) < 0.1
                pos_ref, pos_val = ((0, -3.2), (0, 3.2)) if horizontal else ((largo_txt, -1), (largo_txt, 1))
            else:
                pr = {p[1].strip('"'): p for p in sim if isinstance(p, list) and p[0] == "property"}
                at = lambda k: next(h for h in pr[k] if isinstance(h, list) and h[0] == "at")
                pos_ref = (float(at("Reference")[1]) / U, -float(at("Reference")[2]) / U)
                pos_val = (float(at("Value")[1]) / U, -float(at("Value")[2]) / U)
        pos_val = pos_val or (pos_ref[0], pos_ref[1] + 2)
        a_txt = 90 if vertical else 0

        def prop(k, v, dx, dy, oculto):
            h = "\n\t\t\t(hide yes)" if oculto else ""
            return f'\t\t(property "{k}" "{v}"\n\t\t\t(at {mm(x + dx)} {mm(y + dy)} {a_txt}){h}\n\t\t\t(effects (font (size 1.27 1.27)))\n\t\t)\n'

        s = f'\t(symbol\n\t\t(lib_id "{lib_id}")\n\t\t(at {mm(x)} {mm(y)} {rot})\n'
        if espejo:
            s += f"\t\t(mirror {espejo})\n"
        bom = "no" if es_pwr else "yes"
        s += f'\t\t(unit 1)\n\t\t(exclude_from_sim no)\n\t\t(in_bom {bom})\n\t\t(on_board yes)\n\t\t(dnp no)\n\t\t(uuid "{uid(self.pr.nombre, ref)}")\n'
        s += prop("Reference", ref, *pos_ref, es_pwr) + prop("Value", valor, *pos_val, ocultar_valor)
        s += prop("Footprint", "", 0, 0, True) + prop("Datasheet", "", 0, 0, True) + prop("Description", "", 0, 0, True)
        for num in pines:
            s += f'\t\t(pin "{num}" (uuid "{uid(self.pr.nombre, ref, "pin", num)}"))\n'
        s += f'\t\t(instances (project "{self.pr.nombre}" (path "{self.ruta}" (reference "{ref}") (unit 1))))\n\t)\n'
        self.items.append(s)

        if es_pwr:
            return
        self.pr.valores[ref] = valor
        for num in pines:
            red = (redes or {}).get(num)
            if red is None:
                raise ValueError(f"{ref}: falta decir a donde va el pin {num}")
            px, py, ox, oy = self.pin[f"{ref}.{num}"]
            if red == "NC":
                self.items.append(f'\t(no_connect (at {mm(px)} {mm(py)}) (uuid "{self._id("nc")}"))\n')
                self.pr.redes[f"{ref}.{num}"] = None
                continue
            manual = red.endswith("*")
            red = red.rstrip("*")
            self.pr.redes[f"{ref}.{num}"] = red
            if not manual:
                fin = (px + ox * largo, py + oy * largo)
                self.w((px, py), fin)
                self.e(red, fin, ox, oy)

    # --- cables ---
    def _p(self, p):
        return self.pin[p][:2] if isinstance(p, str) else p

    def w(self, *puntos, vh=False):
        """Cable por varios puntos. Si dos no estan alineados, hace una esquina."""
        ps = [self._p(p) for p in puntos]
        for a, b in zip(ps, ps[1:]):
            if a[0] != b[0] and a[1] != b[1]:
                esquina = (a[0], b[1]) if vh else (b[0], a[1])
                self._seg(a, esquina)
                self._seg(esquina, b)
            else:
                self._seg(a, b)

    def _seg(self, a, b):
        if a != b:
            self.segmentos.append((a, b))

    # --- etiquetas: energia con su simbolo, el resto con etiqueta global ---
    def e(self, red, p, ox=0, oy=-1):
        x, y = self._p(p)
        if red in ENERGIA:
            nombre, sentido = ENERGIA[red]
            self.pr.n_pwr += 1
            rot, pos = 0, (0, 3.2 * sentido)
            if round(ox):  # sale de lado: se tumba para no pisar las etiquetas vecinas
                rot = (90 if ox > 0 else 270) if nombre == "GND" else (270 if ox > 0 else 90)
                pos = (4.2 * round(ox), 0)
            self.c(f"#PWR{self.pr.n_pwr:03d}", f"power:{nombre}", nombre, x, y, rot, pos_ref=(0, 0), pos_val=pos)
            return
        ang = {(1, 0): 0, (0, -1): 90, (-1, 0): 180, (0, 1): 270}[(round(ox), round(oy))]
        just = "left" if ang in (0, 90) else "right"
        self.items.append(f'\t(global_label "{red}"\n\t\t(shape passive)\n\t\t(at {mm(x)} {mm(y)} {ang})\n\t\t(effects (font (size 1.27 1.27)) (justify {just}))\n\t\t(uuid "{self._id("gl")}")\n\t)\n')
        self.puntos.append((x, y))

    def flag(self, p):
        x, y = self._p(p)
        self.pr.n_pwr += 1
        self.c(f"#FLG{self.pr.n_pwr:03d}", "power:PWR_FLAG", "PWR_FLAG", x, y, 0, pos_ref=(0, 0), pos_val=(0, -4))

    # --- texto y zonas ---
    def t(self, texto, x, y, tam=1.5, negrita=False, color=None):
        texto = texto.replace('"', "'").replace("\n", "\\n")
        col = f" (color {color} 1)" if color else ""
        b = " (bold yes)" if negrita else ""
        self.items.append(f'\t(text "{texto}"\n\t\t(exclude_from_sim no)\n\t\t(at {mm(x)} {mm(y)} 0)\n\t\t(effects (font (size {tam} {tam}){b}{col}) (justify left top))\n\t\t(uuid "{self._id("txt")}")\n\t)\n')

    def zona(self, x1, y1, x2, y2, color="160 160 160", tipo="dash", ancho=0.2):
        self.items.append(f'\t(rectangle (start {mm(x1)} {mm(y1)}) (end {mm(x2)} {mm(y2)})\n\t\t(stroke (width {ancho}) (type {tipo}) (color {color} 1))\n\t\t(fill (type none))\n\t\t(uuid "{self._id("rect")}")\n\t)\n')

    def subhoja(self, hoja, x, y, w, h, pagina):
        self.items.append(
            f'\t(sheet (at {mm(x)} {mm(y)}) (size {mm(w)} {mm(h)})\n\t\t(exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)\n\t\t(stroke (width 0.2) (type solid)) (fill (color 255 255 255 0))\n\t\t(uuid "{hoja.sub}")\n'
            f'\t\t(property "Sheetname" "{hoja.titulo}" (at {mm(x)} {mm(y - 1)} 0) (effects (font (size 1.8 1.8) (bold yes)) (justify left bottom)))\n'
            f'\t\t(property "Sheetfile" "{hoja.archivo}.kicad_sch" (at {mm(x)} {mm(y + h + 1)} 0) (effects (font (size 1.27 1.27)) (justify left top)))\n'
            f'\t\t(instances (project "{self.pr.nombre}" (path "/{self.pr.raiz}" (page "{pagina}"))))\n\t)\n')

    # --- uniones: donde se juntan tres o mas extremos, o un extremo toca un cable ---
    def _cables(self):
        puntos = set(self.puntos) | {p for s in self.segmentos for p in s}
        # Parte los cables en todos los puntos intermedios: KiCad lo prefiere asi.
        cortes = []
        for a, b in self.segmentos:
            medio = [p for p in puntos if p not in (a, b) and (
                (a[0] == b[0] == p[0] and min(a[1], b[1]) < p[1] < max(a[1], b[1])) or
                (a[1] == b[1] == p[1] and min(a[0], b[0]) < p[0] < max(a[0], b[0])))]
            orden = [a] + sorted(medio, key=lambda p: abs(p[0] - a[0]) + abs(p[1] - a[1])) + [b]
            cortes += [tuple(sorted(par)) for par in zip(orden, orden[1:])]
        cortes = sorted(set(cortes))
        cuenta = {}
        for s in cortes:
            for p in s:
                cuenta[p] = cuenta.get(p, 0) + 1
        for p in self.puntos:
            cuenta[p] = cuenta.get(p, 0) + 1
        uniones = sorted(p for p, n in cuenta.items() if n >= 3)
        return cortes, uniones

    def guardar(self, carpeta, pagina):
        cortes, uniones = self._cables()
        s = f'(kicad_sch\n\t(version 20260306)\n\t(generator "cansat_gen")\n\t(generator_version "10.0")\n\t(uuid "{self.uuid}")\n\t(paper "{self.papel}")\n'
        s += f'\t(title_block\n\t\t(title "{self.titulo}")\n\t\t(date "2026-12-17")\n\t\t(rev "1")\n\t\t(company "{self.pr.titulo}")\n\t\t(comment 1 "Generado con tools/esquemas.py - los pines coinciden con config.h")\n\t)\n\t(lib_symbols\n'
        for lib_id, sim in sorted(self.usados.items()):
            copia = list(sim)
            copia[1] = f'"{lib_id}"'
            s += "\t\t" + escribir_sexpr(copia, 2) + "\n"
        s += "\t)\n"
        for x, y in uniones:
            s += f'\t(junction (at {mm(x)} {mm(y)}) (diameter 0) (color 0 0 0 0) (uuid "{uid(self.pr.nombre, self.archivo, "j", x, y)}"))\n'
        for a, b in cortes:
            s += f'\t(wire (pts (xy {mm(a[0])} {mm(a[1])}) (xy {mm(b[0])} {mm(b[1])})) (stroke (width 0) (type default)) (uuid "{uid(self.pr.nombre, self.archivo, "w", a, b)}"))\n'
        s += "".join(self.items)
        if self.es_raiz:
            s += f'\t(sheet_instances (path "/" (page "{pagina}")))\n'
        s += "\t(embedded_fonts no)\n)\n"
        Path(carpeta, self.archivo + ".kicad_sch").write_text(s, encoding="utf-8", newline="\n")
