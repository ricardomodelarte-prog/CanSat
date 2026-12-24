"""Usa los programas de ../v4 con los cambios de la versión con PCB, sin copiarlos ni tocarlos.

Cada programa de la v4 se lee, se le cambian solo las líneas de la tabla CAMBIOS y se ejecuta. Si una línea
ya no está igual en la v4, el programa se para: así no se usa por error una versión vieja.
Los resultados van a salida/ (de esta carpeta) y a ../informe/solucion-pcb-*.csv. Los de la v4 no se tocan.

    python variante.py comprobar_v4 choques       lo mismo que «python ../v4/comprobar_v4.py choques», pero con las PCB
    python variante.py --v4 comprobar_v4 choques  la v4 tal cual, escribiendo en salida/control-v4/ para comparar
"""
import ast
import importlib.abc
import importlib.util
import os
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
V4 = AQUI.parent / "v4"
CONTROL = "--v4" in sys.argv or os.environ.get("CANSAT_CONTROL_V4") == "1"      # la v4 sin cambios
GROSOR = float(os.environ.get("CANSAT_GROSOR", "1.6"))                            # grosor de la PCB, mm
SALIDA = AQUI / "salida" / ("control-v4" if CONTROL else "" if GROSOR == 1.6 else f"grosor-{GROSOR:.1f}")
if CONTROL:
    os.environ["CANSAT_CONTROL_V4"] = "1"       # lo heredan los procesos que se lancen desde aquí
SALIDA.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("NUMBA_CACHE_DIR", str(AQUI / "salida/numba"))
sys.path[:0] = [str(AQUI), str(V4), str(V4.parent)]

COMUNES = [('AQUI / "salida', 'SALIDA_V / "salida'), ("(AQUI / 'salida", "(SALIDA_V / 'salida"),
           ('[(AQUI / f).read_bytes() for f in ("piezas_v4.py"', '[(SALIDA_V / f if f.startswith("salida") else AQUI / f).read_bytes() for f in ("piezas_v4.py"')]        # se aplica en todos los programas, las veces que aparezca


def cambios():
    if CONTROL:
        return {}
    from cambios import CAMBIOS
    return CAMBIOS


class Cargador(importlib.abc.MetaPathFinder, importlib.abc.InspectLoader):
    """Entrega los programas de la v4 con sus cambios."""

    def find_spec(s, nombre, ruta=None, destino=None):
        if nombre.endswith("_v4") and (V4 / f"{nombre}.py").exists():
            return importlib.util.spec_from_file_location(nombre, V4 / f"{nombre}.py", loader=s)

    def get_filename(s, nombre):
        return str(V4 / f"{nombre}.py")

    def get_source(s, nombre):
        t = (V4 / f"{nombre}.py").read_text(encoding="utf-8")
        for viejo, nuevo in cambios().get(nombre, []):
            assert t.count(viejo) == 1, f"{nombre}: aparece {t.count(viejo)} veces y no 1: {viejo}"
            t = t.replace(viejo, nuevo)
        for viejo, nuevo in COMUNES:
            t = t.replace(viejo, nuevo)
        return t

    def exec_module(s, mod):
        s.prepara(mod)
        exec(compile(s.get_source(mod.__name__), s.get_filename(mod.__name__), "exec"), mod.__dict__)
        s.remata(mod)

    def create_module(s, spec):
        return None

    def prepara(s, mod):
        mod.SALIDA_V = _Salida()

    def remata(s, mod):
        if mod.__name__ == "comprobar_v4":          # todos los CSV pasan por aquí
            viejo = mod.escribe

            def escribe(nombre, cab, filas):
                if "puentes" in nombre and not CONTROL:      # en la PCB no hay
                    return
                if CONTROL or GROSOR != 1.6:
                    mod.INF = SALIDA
                    viejo(nombre, cab, filas)
                else:
                    viejo(nombre.replace("solucion-", "solucion-pcb-"), cab, filas)
            mod.escribe = escribe
        if mod.__name__ == "colocar_v4" and not CONTROL:
            mod.lee = lambda: importlib.import_module("colocar_pcb").lee()
        if mod.__name__ == "rutas_v4" and not CONTROL:
            from cables_pcb import reparte
            cables = mod.cables
            mod.cables = lambda P, pos, W: reparte(P, pos, W, cables(P, pos, W))
            mod.etapa_puentes = lambda P, pos: []          # en la PCB no hay puentes: las uniones son pistas


class _Salida:
    """«AQUI / "salida/x"» de la v4 pasa a ser la carpeta de salida de esta variante."""

    def __truediv__(s, x):
        return SALIDA / x[len("salida"):].lstrip("/")


sys.meta_path.insert(0, Cargador())


def principal(nombre):
    """Ejecuta el bloque «if __name__ == "__main__"» de un programa de la v4 dentro de su módulo ya cambiado."""
    mod = importlib.import_module(nombre)
    arbol = ast.parse(next(f for f in sys.meta_path if isinstance(f, Cargador)).get_source(nombre))
    bloque = [n for n in arbol.body if isinstance(n, ast.If) and ast.unparse(n.test) == "__name__ == '__main__'"]
    assert len(bloque) == 1, nombre
    exec(compile(ast.Module(bloque[0].body, []), str(V4 / f"{nombre}.py"), "exec"), mod.__dict__)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    a = [x for x in sys.argv[1:] if x != "--v4"]
    sys.argv = a
    principal(a[0])
