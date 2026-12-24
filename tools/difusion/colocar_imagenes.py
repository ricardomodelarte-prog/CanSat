# -*- coding: utf-8 -*-
"""Coloca (o actualiza) las imagenes 3D de mecanica/render/imagenes/ en documentos/presentacion-cansat.pptx.

Uso: python tools/difusion/colocar_imagenes.py [archivo.pptx]
Busca los objetos llamados "IMAGEN <archivo>.png": un hueco o una imagen ya puesta. No toca nada mas, asi que
sirve aunque el equipo haya cambiado textos a mano. Si la imagen falta o esta danada, deja lo que hubiera.
"""
import io
import sys
from pathlib import Path

from PIL import Image
from pptx import Presentation

RAIZ = Path(__file__).resolve().parents[2]
CARPETA = RAIZ / "mecanica" / "render" / "imagenes"
# Parte de la imagen que se usa: izquierda, arriba, derecha, abajo (de 0 a 1)
# Imagenes que ya no salen de CARPETA: el interior es el de la version con PCB.
OTRA_RUTA = {"02b-corte.png": RAIZ / "mecanica" / "render" / "imagenes-v4-pcb" / "02-interior-transparente.png"}
RECORTE = {"01-exterior.png": (0.0, 0.485, 1.0, 0.955), "05-propulsor.png": (0.0, 0.0, 1.0, 1.0), "02b-corte.png": (0.0, 0.0, 1.0, 1.0)}


def colocar(prs):
    avisos = []
    for n, sl in enumerate(prs.slides, 1):
        for sh in list(sl.shapes):
            if not sh.name.startswith("IMAGEN "):
                continue
            nombre = sh.name[7:]
            try:
                im = Image.open(OTRA_RUTA.get(nombre, CARPETA / nombre)).convert("RGB")
            except (OSError, SyntaxError) as e:
                avisos.append(f"diapositiva {n}: {nombre} no se puede usar ({type(e).__name__}); se deja como estaba")
                continue
            a, b, c, d = RECORTE.get(nombre, (0, 0, 1, 1))
            im = im.crop((int(a * im.width), int(b * im.height), int(c * im.width), int(d * im.height)))
            im.thumbnail((2000, 2000))
            buf = io.BytesIO()
            im.save(buf, "JPEG", quality=88)
            buf.seek(0)
            # Encaja la imagen en el rectangulo del hueco, centrada y sin deformarla
            esc = min(sh.width / im.width, sh.height / im.height)
            w, h = int(im.width * esc), int(im.height * esc)
            alt = sh._element._nvXxPr.cNvPr.get("descr") or nombre
            pic = sl.shapes.add_picture(buf, sh.left + (sh.width - w) // 2, sh.top + (sh.height - h) // 2, w, h)
            pic.name = sh.name
            pic._element._nvXxPr.cNvPr.set("descr", alt)
            sh._element.addprevious(pic._element)
            sh._element.getparent().remove(sh._element)
            avisos.append(f"diapositiva {n}: {nombre} colocada")
    return avisos


if __name__ == "__main__":
    f = Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "documentos" / "presentacion-cansat.pptx"
    p = Presentation(f)
    print("\n".join(colocar(p)))
    p.save(f)
