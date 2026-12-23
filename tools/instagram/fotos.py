# -*- coding: utf-8 -*-
"""Convierte a JPG las fotos de privado-instagram/fotos/original y les quita todos los metadatos (también la ubicación).

    python tools/instagram/fotos.py

Las deja en privado-instagram/fotos/trabajo y crea una hoja para mirarlas. Antes de usar una foto hay que
ampliarla y comprobar que no se ve ninguna cara, tampoco al fondo, en reflejos o en pantallas.
"""
import pillow_heif
from PIL import Image, ImageOps

from comun import PRIVADO
from preparar import comprobar_privado

if __name__ == "__main__":
    comprobar_privado()
    pillow_heif.register_heif_opener()
    sal = PRIVADO / "fotos/trabajo"
    sal.mkdir(parents=True, exist_ok=True)
    minis = []
    for f in sorted((PRIVADO / "fotos/original").iterdir()):
        im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
        limpia = Image.new("RGB", im.size)      # imagen nueva: solo se copian los píxeles
        limpia.paste(im)
        limpia.save(sal / f"{f.stem}.jpg", quality=94)
        limpia.thumbnail((600, 600))
        minis.append(limpia)
        print(f.name, "->", f"{f.stem}.jpg", im.size)
    hoja = Image.new("RGB", (2400, 600 * -(-len(minis) // 4)))
    for i, m in enumerate(minis):
        hoja.paste(m, ((i % 4) * 600, i // 4 * 600))
    hoja.save(PRIVADO / "fotos/hoja.jpg")
