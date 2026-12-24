"""Saca las imágenes de la versión con PCB. Se ejecuta DENTRO de Blender, después de «python variante.py escena_v4»:
   blender -b --factory-startup -P render_pcb.py -- [--vistas 2,7] [--escala 25] [--muestras 64]

Usa ../v4/render_v4.py cambiando solo las carpetas, la lista de vistas y los colores de la placa.
Con --escala 100 guarda en ../imagenes-v4-pcb/; con otra escala, en salida/pruebas/.
"""
from pathlib import Path

ESTA = Path(__file__).resolve().parent
q = (ESTA.parent / "v4/render_v4.py").read_text(encoding="utf-8")
for a, b in (("V4 = Path(__file__).resolve().parent", f"V4 = Path({str(ESTA)!r})"),
             ('"../imagenes-v4" if', '"../imagenes-v4-pcb" if'),
             ("""'(AQUI / "vistas_v4.py")')""", """'(AQUI / "vistas_pcb.py")'),
             ('"fr4": ("2f6b3c", .4, 0, 0, .3)', '"fr4": ("14532f", .35, 0, 0, .4), "pcb_pista": ("2f8a50", .35, 0, 0, .4), "pcb_estano": ("d3d5d8", .28, 1), "pcb_letra": ("f6f6f2", .6)')""")):
    assert q.count(a) == 1, a
    q = q.replace(a, b)
exec(compile(q, "render_v4.py", "exec"))
