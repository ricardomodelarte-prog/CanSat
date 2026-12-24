"""Saca las imágenes de la v4. Se ejecuta DENTRO de Blender:
   blender -b --factory-startup -P render_v4.py -- [--vistas 1,2] [--escala 25] [--muestras 64]

Reutiliza ../render.py (materiales, luces, cámara y rótulos) sin modificarlo: solo cambia de dónde lee la escena y dónde guarda.
Con --escala 100 guarda en ../imagenes-v4/; con otra escala, en salida/pruebas/.
"""
from pathlib import Path

V4 = Path(__file__).resolve().parent
t = (V4.parent / "render.py").read_text(encoding="utf-8")
for a, b in (("AQUI = Path(__file__).resolve().parent", f"AQUI = Path({str(V4)!r})"),
             ('(AQUI.parent / "cansat_piezas.fs")', '(AQUI.parent.parent / "cansat_piezas_v4.fs")'),
             ('"imagenes" if ar.escala == 100', '"../imagenes-v4" if ar.escala == 100'),
             ('sc.cycles.denoiser = "OPENIMAGEDENOISE"', 'sc.cycles.denoiser = "OPENIMAGEDENOISE"\nsc.cycles.denoising_use_gpu = True'),   # en el procesador tardaba 4 minutos por imagen
             ('(AQUI / "vistas.py")', '(AQUI / "vistas_v4.py")'),
             ('if m["clase"] == "impresa" and not m["nombre"].endswith("(corte)")', 'if m["clase"] == "impresa" and not m.get("de")'),
             ('i = PIEZAS.index(nombre.replace(" (corte)", ""))', 'i = PIEZAS.index(nombre.split(" [")[0])'),
             ('ob.hide_render = m["nombre"].endswith("(corte)")', 'ob.hide_render = bool(m.get("de"))'),
             ('not m["nombre"].endswith("(corte)")', 'not m.get("de")')):
    assert t.count(a) == 1, a
    t = t.replace(a, b)
exec(compile(t, "render.py", "exec"))
