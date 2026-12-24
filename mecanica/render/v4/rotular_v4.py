"""Pone los rótulos con el programa de siempre (../rotular.py) sobre las imágenes crudas de la v4 y, en las placas, los nombres de los componentes y los números de columna y fila."""
import json
import sys

from PIL import Image, ImageDraw

from piezas_v4 import AQUI
import rotular


def rotular_uno(j):
    """En las imágenes apaisadas, la nota va debajo del título y en una columna estrecha: así no pisa el dibujo."""
    D = json.load(j.open(encoding="utf-8"))
    im = Image.open(j.with_suffix(".png"))
    if im.width <= im.height:
        rotular.rotular(j)
        return marcas(j)
    k = j.with_name("_" + j.name)
    im.save(k.with_suffix(".png"), compress_level=1)
    k.write_text(json.dumps(dict(D, notas=[]), ensure_ascii=False), encoding="utf-8")
    rotular.rotular(k)
    k.unlink()
    k.with_suffix(".png").unlink()
    im = Image.open(D["destino"]).convert("RGB")
    d = ImageDraw.Draw(im)
    e = im.width / 3840
    f = rotular.letra(int(38 * e))
    for i, l in enumerate(x for n in D["notas"] for x in rotular.partir(d, n, f, 1250 * e)):
        d.text((70 * e, (168 + 50 * i) * e), l, font=f, fill=(60, 66, 78))
    im.save(D["destino"], compress_level=6)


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
    for j in sorted((AQUI / "salida/crudas").glob("[0-9]*.json")):
        if j.with_suffix(".png").exists() and (len(sys.argv) < 2 or any(j.stem.startswith(a) for a in sys.argv[1:])):
            rotular_uno(j)
