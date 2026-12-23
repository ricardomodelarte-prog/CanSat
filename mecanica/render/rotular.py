"""Pone el título, los rótulos y las notas sobre las imágenes crudas de Blender."""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).resolve().parent


def letra(tam, negrita=False):
    for f in (("segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf") if negrita else ("segoeui.ttf", "arial.ttf", "DejaVuSans.ttf")):
        try:
            return ImageFont.truetype(f, tam)
        except OSError:
            pass
    return ImageFont.load_default(tam)


def partir(d, t, f, ancho):
    out, l = [], ""
    for p in t.split():
        if l and d.textlength(l + " " + p, font=f) > ancho:
            out.append(l)
            l = p
        else:
            l = (l + " " + p).strip()
    return out + [l]


def rotular(j):
    im = Image.open(j.with_suffix(".png")).convert("RGB")
    D = json.load(j.open(encoding="utf-8"))
    W, H = im.size
    e = max(W, H) / 3840
    capa = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    m = int(70 * e)
    y0, y1 = m, H - m
    if D["titulo"]:
        f = letra(int(76 * e), True)
        d.text((m, int(50 * e)), D["titulo"], font=f, fill=(28, 34, 44, 255))
        y0 = int(190 * e)
    f = letra(int(38 * e))
    lin = [x for n in D["notas"] for x in partir(d, n, f, W - 2 * m)]
    for i, l in enumerate(lin):
        d.text((m, H - int((50 + 52 * (len(lin) - i)) * e)), l, font=f, fill=(60, 66, 78, 255))
    if lin:
        y1 = H - int((90 + 52 * len(lin)) * e)
    tam = int(44 * e)
    px, alto = int(16 * e), int(66 * e)
    mixto = any(x["negrita"] for x in D["etiquetas"])
    derecha = lambda x: x["negrita"] if mixto and abs(x["x"] - .5) < .06 else x["x"] >= .5   # despiece: en el centro, impresas a la derecha
    for lado in (0, 1):
        l = sorted((x for x in D["etiquetas"] if derecha(x) == bool(lado)), key=lambda x: x["y"])
        if not l:
            continue
        paso = min(int(88 * e), (y1 - y0) / len(l))
        ys = [x["y"] * H for x in l]
        for _ in range(400):   # separar los que se pisan
            for i in range(len(ys) - 1):
                g = paso - (ys[i + 1] - ys[i])
                if g > 0:
                    ys[i] -= g / 2
                    ys[i + 1] += g / 2
            ys = [min(max(y, y0 + alto / 2 + (i * paso)), y1 - alto / 2 - (len(ys) - 1 - i) * paso) for i, y in enumerate(ys)]
        for x, y in zip(l, ys):
            fu = letra(tam, x.get("negrita"))
            w = d.textlength(x["t"], font=fu) + 2 * px
            a = m if not lado else W - m - w
            b = (a + w, y) if not lado else (a, y)
            p = (x["x"] * W, x["y"] * H)
            codo = (b[0] + (30 * e if not lado else -30 * e), y)
            for g, c in ((int(9 * e) + 1, (255, 255, 255, 190)), (max(1, int(3.4 * e)), (30, 38, 52, 255))):
                d.line([b, codo, p], fill=c, width=g, joint="curve")
            r = 9 * e
            d.ellipse([p[0] - r - 3 * e, p[1] - r - 3 * e, p[0] + r + 3 * e, p[1] + r + 3 * e], fill=(255, 255, 255, 255))
            d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=(214, 60, 30, 255))
            d.rounded_rectangle([a, y - alto / 2, a + w, y + alto / 2], 14 * e, fill=(255, 255, 255, 238), outline=(30, 38, 52, 255), width=max(1, int(2 * e)))
            d.text((a + px, y), x["t"], font=fu, fill=(24, 30, 40, 255), anchor="lm")
    im = Image.alpha_composite(im.convert("RGBA"), capa).convert("RGB")
    im.save(D["destino"], compress_level=6)
    print("  ", Path(D["destino"]).relative_to(AQUI), im.size)


if __name__ == "__main__":
    for j in sorted((AQUI / "salida/crudas").glob("*.json")):
        if j.with_suffix(".png").exists():
            rotular(j)
