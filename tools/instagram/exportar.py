# -*- coding: utf-8 -*-
"""Exporta las piezas de Instagram a vídeo o imagen, en privado-instagram/salida.

    python tools/instagram/exportar.py reel-1-motor               vídeo provisional con subtítulos, sin voz
    python tools/instagram/exportar.py reel-1-motor --solo-subtitulos   versión definitiva sin voz (…-final.mp4)
    python tools/instagram/exportar.py reel-1-motor --hoja        solo una hoja con fotogramas para revisar
    python tools/instagram/exportar.py carrusel-1-newton          todas las imágenes de la pieza
"""
import argparse
import functools
import http.server
import io
import json
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw

from comun import AQUI, FPS, PRIVADO, RAIZ, SALIDA, guion, plan_provisional, plan_subtitulos, srt
from preparar import comprobar_privado

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
CHROME = [Path(x) for x in ("C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
                            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/usr/bin/google-chrome", "/usr/bin/chromium")]


class Servidor(http.server.SimpleHTTPRequestHandler):
    """Sirve el repositorio solo a este ordenador, reparte el trabajo a la página y recibe los fotogramas."""
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript"}
    trabajo = None

    def log_message(self, *a):
        pass

    def responde(self, d=b"{}"):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(d)))
        self.end_headers()
        self.wfile.write(d)

    def do_GET(self):
        if self.path.startswith("/trabajo/"):
            i = int(self.path.rsplit("/", 1)[1])
            return self.responde(json.dumps(dict(tiempos=self.trabajo["listas"][i], plan=self.trabajo["plan"], tipo=self.trabajo["tipo"])).encode())
        super().do_GET()

    def do_POST(self):
        d = self.rfile.read(int(self.headers["Content-Length"]))
        _, que, i, t = self.path.split("/")
        w, i = self.trabajo, int(i)
        try:
            if que == "fotograma":
                if (i, t) not in w["vistos"]:
                    w["vistos"].add((i, t))
                    w["recibir"][i](float(t), d)
            else:                       # "fin" o "fallo"
                w["avisos"].update(json.loads(d) if que == "fin" else [])
                w["fallo"] = w["fallo"] or (d.decode() if que == "fallo" else None)
                w["fin"][i].set()
        except Exception as e:  # noqa: BLE001
            w["fallo"] = repr(e)
            w["fin"][i].set()
        self.responde()


def capturar(pieza, listas, plan, tipo, recibir, espera=280):
    """Un Chrome sin ventana por lista de instantes; cada uno entrega sus imágenes en orden a recibir[i]."""
    w = dict(listas=listas, plan=plan, tipo=tipo, recibir=recibir, avisos=set(), vistos=set(), fallo=None, fin=[threading.Event() for _ in listas])
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(type("S", (Servidor,), dict(trabajo=w)), directory=str(RAIZ)))
    s.daemon_threads = True
    threading.Thread(target=s.serve_forever, daemon=True).start()
    perfil = tempfile.mkdtemp(prefix="cansat-ig-")
    chrome = next(c for c in CHROME if c.exists())
    # estos Chrome son nuestros y con perfil propio: al acabar se cierran ellos, nunca el del usuario
    prs = [subprocess.Popen([str(chrome), "--headless=new", f"--user-data-dir={perfil}/{i}", "--no-first-run", "--no-default-browser-check", "--disable-extensions", "--disable-sync",
                             "--disable-background-networking", "--use-angle=d3d11", "--ignore-gpu-blocklist", "--remote-debugging-port=0",
                             f"http://127.0.0.1:{s.server_port}/tools/instagram/pagina.html?pieza={pieza}&trabajo={i}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for i in range(len(listas))]
    limite = time.time() + espera
    try:
        for f in w["fin"]:
            if not f.wait(max(.1, limite - time.time())):
                w["fallo"] = w["fallo"] or "Chrome no ha terminado a tiempo"
    finally:
        for p in prs:
            p.kill()          # sus procesos hijos se cierran solos al perder al padre
        s.shutdown()
        threading.Timer(1, shutil.rmtree, (perfil,), dict(ignore_errors=True)).start()
    if w["fallo"]:
        sys.exit(f"ERROR en {pieza}: {w['fallo']}")
    return sorted(w["avisos"])


def video(pieza, plan, destino, audio=None, pestanas=3):
    """Reparte los fotogramas entre varios Chrome y une los trozos."""
    n = round(plan["total"] * FPS)
    tmp = SALIDA / "tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    cortes = [round(n * i / pestanas) for i in range(pestanas + 1)]
    trozos = [tmp / f"{destino.stem}-{i}.mp4" for i in range(pestanas)]
    ffs = [subprocess.Popen([FFMPEG, "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-r", str(FPS), "-i", "-",
                             "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                             "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-threads", "2", str(f)], stdin=subprocess.PIPE) for f in trozos]
    avisos = capturar(pieza, [[k / FPS for k in range(cortes[i], cortes[i + 1])] for i in range(pestanas)], plan, "image/jpeg",
                      [lambda t, d, f=f: f.stdin.write(d) for f in ffs])
    for f in ffs:
        f.stdin.close()
    if any([f.wait() for f in ffs]):
        raise RuntimeError("ffmpeg ha fallado")
    lista = tmp / f"{destino.stem}.txt"
    lista.write_text("".join(f"file '{f.name}'\n" for f in trozos), encoding="utf-8")
    orden = [FFMPEG, "-nostdin", "-y", "-loglevel", "error", "-f", "concat", "-i", str(lista)]
    if audio:
        orden += ["-i", str(audio), "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k", "-ar", "48000"]
    subprocess.run(orden + ["-c:v", "copy", "-map_metadata", "-1", "-movflags", "+faststart", str(destino)], check=True)
    destino.with_suffix(".srt").write_text(srt(plan), encoding="utf-8")
    for f in trozos:
        f.unlink()
    lista.unlink()
    return avisos


def hoja(pieza, plan, destino, zonas=True):
    """Fotogramas clave (principio, medio y final de cada escena) a tamaño de móvil, con las zonas que tapa Instagram."""
    ts = []
    for e in plan["escenas"]:
        d = e["fin"] - e["ini"]
        ts += [e["ini"] + (0 if e["ini"] == 0 else .1), e["ini"] + d * .5, e["fin"] - .1]
    ims = []
    a = capturar(pieza, [ts], plan, "image/jpeg", [lambda t, d: ims.append(Image.open(io.BytesIO(d)).convert("RGB"))])
    w, h = 270, 480
    W = Image.new("RGB", (w * 7 + 60, (h + 10) * -(-len(ims) // 7)), "#777")
    for i, im in enumerate(ims):
        im = im.resize((w, h), 1)
        if zonas:   # reels: 250 px arriba, 420 abajo y 120 a la derecha en la mitad de abajo
            v = Image.new("RGBA", (w, h))
            q = ImageDraw.Draw(v)
            for c in ((0, 0, w, 62), (0, 375, w, h), (240, 240, w, 375)):
                q.rectangle(c, fill=(0, 120, 255, 60))
            im = Image.alpha_composite(im.convert("RGBA"), v).convert("RGB")
        W.paste(im, ((i % 7) * (w + 10), (i // 7) * (h + 10)))
    W.save(destino)
    return a


def imagenes(pieza):
    n = []

    def guarda(t, d):
        im = Image.open(io.BytesIO(d)).convert("RGB")
        n.append(SALIDA / f"{pieza}-{int(t) + 1}.jpg")
        im.save(n[-1], quality=95, subsampling=0)
    a = capturar(pieza, [None], None, "image/png", [guarda])
    return n, a


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pieza")
    ap.add_argument("--hoja", action="store_true")
    ap.add_argument("--plan", help="tiempos ajustados a una voz (los crea voz.py)")
    ap.add_argument("--solo-subtitulos", action="store_true", help="reel definitivo sin voz, con tiempos para leer")
    ar = ap.parse_args()
    comprobar_privado()
    SALIDA.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    if (AQUI / "guiones" / f"{ar.pieza}.json").exists():
        pl = json.loads(open(ar.plan, encoding="utf-8").read()) if ar.plan else (plan_subtitulos if ar.solo_subtitulos else plan_provisional)(guion(ar.pieza))
        if ar.hoja:
            sal = PRIVADO / "tmp" / f"hoja-{ar.pieza}.jpg"
            sal.parent.mkdir(exist_ok=True)
            av = hoja(ar.pieza, pl, sal)
        else:
            sal = SALIDA / f"{ar.pieza}-{'final' if ar.solo_subtitulos else 'provisional'}.mp4"
            av = video(ar.pieza, pl, sal)
            if ar.solo_subtitulos:      # portada para Instagram: un fotograma del propio vídeo (guion: "portada", en segundos)
                subprocess.run([FFMPEG, "-nostdin", "-y", "-loglevel", "error", "-ss", str(guion(ar.pieza).get("portada", 0)), "-i", str(sal),
                                "-frames:v", "1", "-q:v", "2", "-map_metadata", "-1", str(SALIDA / f"{ar.pieza}-portada.jpg")], check=True)
        print(sal, f"{pl['total']:.1f} s de vídeo")
    else:
        sal, av = imagenes(ar.pieza)
        print(*sal, sep="\n")
    print("AVISOS:", av or "ninguno", f"· {time.time() - t0:.0f} s")
