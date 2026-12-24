"""Pone los rótulos con el programa de siempre (../rotular.py) sobre las imágenes crudas de la v4 y, en las placas, los nombres de los componentes y los números de columna y fila."""
import json
import sys

from PIL import Image, ImageDraw

from piezas_v4 import AQUI
import rotular


def marcas(j):
    D = json.load(j.open(encoding="utf-8"))
    if not D.get("marcas"):
        return
    im = Image.open(D["destino"]).convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    W, H = im.size
    e = max(W, H) / 3840
    for t, x, y, tipo in D["marcas"]:
        x, y = x * W, y * H
        if tipo == "num":
            d.text((x, y), t, font=rotular.letra(int(52 * e), True), fill=(28, 34, 44, 255), anchor="mm")
        else:
            f = rotular.letra(int(50 * e), True)
            w, h = d.textlength(t, font=f) / 2 + 9 * e, 31 * e
            d.rounded_rectangle([x - w, y - h, x + w, y + h], 9 * e, fill=(255, 255, 255, 225), outline=(30, 38, 52, 255), width=max(1, int(2 * e)))
            d.text((x, y), t, font=f, fill=(24, 30, 40, 255), anchor="mm")
    im.save(D["destino"], compress_level=6)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    rotular.AQUI = AQUI.parents[2]
    for j in sorted((AQUI / "salida/crudas").glob("*.json")):
        if j.with_suffix(".png").exists() and (len(sys.argv) < 2 or any(j.stem.startswith(a) for a in sys.argv[1:])):
            rotular.rotular(j)
            marcas(j)
