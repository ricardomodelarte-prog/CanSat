# -*- coding: utf-8 -*-
"""Ajusta un reel a la voz grabada y exporta el vídeo final. Todo se hace en este ordenador: el audio no sale de aquí.

    python tools/instagram/voz.py reel-1-motor toma1.m4a toma2.m4a toma3.m4a

 1. Transcribe cada toma con faster-whisper y se queda con la que más se parece al guion.
 2. Corrige la transcripción contra el guion: el subtítulo lleva siempre el texto del guion, con los tiempos de la voz.
 3. Recorta los silencios largos y ajusta a la voz la duración de cada escena.
 4. Normaliza el volumen a -14 LUFS (el nivel habitual en redes) y exporta en privado-instagram/salida.
"""
import argparse
import json
import re
import subprocess
import sys
import time
import unicodedata
import wave
from difflib import SequenceMatcher
from pathlib import Path

import numpy as np

from comun import FPS, PRIVADO, SALIDA, guion, plan
from exportar import FFMPEG, video
from preparar import comprobar_privado

HZ = 48000
ANTES, DESPUES = .12, .9      # s: la escena empieza un poco antes de su primera palabra; cola al final
SILENCIO, DEJA = .75, .45     # s: un silencio más largo que el primero se queda en el segundo

U = "cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis diecisiete dieciocho diecinueve veinte veintiuno veintidós veintitrés veinticuatro veinticinco veintiséis veintisiete veintiocho veintinueve".split()
D = "x x x treinta cuarenta cincuenta sesenta setenta ochenta noventa".split()
CI = "x ciento doscientos trescientos cuatrocientos quinientos seiscientos setecientos ochocientos novecientos".split()


def numero(n):
    """Whisper escribe «66» donde el guion dice «sesenta y seis»."""
    if n >= 1000:
        return ([] if n < 2000 else numero(n // 1000)) + ["mil"] + (numero(n % 1000) if n % 1000 else [])
    if n >= 100:
        return ["cien"] if n == 100 else [CI[n // 100]] + (numero(n % 100) if n % 100 else [])
    return [U[n]] if n < 30 else [D[n // 10]] + (["y", U[n % 10]] if n % 10 else [])


def limpia(p):
    p = unicodedata.normalize("NFD", p.lower())
    return re.sub(r"[^a-z0-9ñ]", "", "".join(c for c in p if not unicodedata.combining(c)))


def leer(f, hz=HZ):
    r = subprocess.run([FFMPEG, "-nostdin", "-loglevel", "error", "-i", str(f), "-ac", "1", "-ar", str(hz), "-f", "f32le", "-"], capture_output=True)
    if r.returncode or not r.stdout:
        sys.exit(f"No puedo leer {f}: {r.stderr.decode(errors='replace')[:300]}")
    return np.frombuffer(r.stdout, np.float32)


def oir(modelo, f):
    """Palabras oídas con sus tiempos: [(palabra limpia, inicio, fin)]."""
    seg, _ = modelo.transcribe(leer(f, 16000), language="es", word_timestamps=True, beam_size=1, temperature=0, condition_on_previous_text=False, vad_filter=True)
    r = []
    for s in seg:
        for w in s.words:
            for trozo in w.word.split("-"):
                t = limpia(trozo)
                ps = [limpia(x) for x in numero(int(t))] if t.isdigit() and int(t) < 1000000 else [t] if t else []
                for i, p in enumerate(ps):
                    d = (w.end - w.start) / len(ps)
                    r.append((p, w.start + i * d, w.start + (i + 1) * d))
    return r


def alinear(g, oidas):
    """Da tiempo a cada palabra del guion. Devuelve escenas, parecido (0-1) y diferencias."""
    dichas = [(i, p) for i, e in enumerate(g["escenas"]) for p in e["voz"].split()]
    a, b = [limpia(p) for _, p in dichas], [o[0] for o in oidas]
    t, dif = [None] * len(a), []
    for op, i1, i2, j1, j2 in SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            for k in range(i2 - i1):
                t[i1 + k] = oidas[j1 + k][1:]
            continue
        dif.append((" ".join(p for _, p in dichas[i1:i2]), " ".join(b[j1:j2])))
        if op == "replace":     # se ha dicho otra cosa o se ha entendido mal: se reparte el mismo rato
            x, y = oidas[j1][1], oidas[j2 - 1][2]
            for k in range(i2 - i1):
                t[i1 + k] = (x + (y - x) * k / (i2 - i1), x + (y - x) * (k + 1) / (i2 - i1))
    bien = sum(x is not None for x in t)
    parecido = SequenceMatcher(None, a, b, autojunk=False).ratio()
    if not bien:
        return [], 0, dif
    # palabras del guion que no se oyen: un instante pegado a la anterior
    ult = next(x for x in t if x)[0]
    for k in range(len(t)):
        t[k] = t[k] or (ult, ult)
        t[k] = (max(t[k][0], ult), max(t[k][1], t[k][0], ult))
        ult = t[k][1]
    esc = [dict(id=e["id"], palabras=[]) for e in g["escenas"]]
    for (i, p), (x, y) in zip(dichas, t):
        esc[i]["palabras"].append((p, x, y))
    return esc, parecido, dif


def recortar(x, esc):
    """Quita el principio, el final y los silencios largos. Mueve los tiempos igual que el audio."""
    ws = [w for e in esc for w in e["palabras"]]
    cortes = [(max(0, ws[0][1] - ANTES), None)]
    for a, b in zip(ws, ws[1:]):
        if b[1] - a[2] > SILENCIO:
            cortes[-1] = (cortes[-1][0], a[2] + DEJA * .6)
            cortes.append((b[1] - DEJA * .4, None))
    cortes[-1] = (cortes[-1][0], min(len(x) / HZ, ws[-1][2] + .35))
    trozos, mapa, t = [], [], 0.
    f = int(.008 * HZ)
    for a, b in cortes:
        y = x[int(a * HZ):int(b * HZ)].copy()
        y[:f] *= np.linspace(0, 1, f)
        y[-f:] *= np.linspace(1, 0, f)
        trozos.append(y)
        mapa.append((a, b, t))
        t += len(y) / HZ

    def m(v):
        for a, b, t0 in mapa:
            if v <= b:
                return t0 + max(0, v - a)
        return t
    for e in esc:
        e["palabras"] = [(p, m(a), m(b)) for p, a, b in e["palabras"]]
    return np.concatenate(trozos), sum(b - a > 0 for a, b in cortes) - 1


def escenas_con_tiempo(esc):
    for i, e in enumerate(esc):
        ini = e["palabras"][0][1]
        e["ini"] = 0. if i == 0 else round(max(ini - ANTES, (esc[i - 1]["palabras"][-1][2] + ini) / 2) * FPS) / FPS
        if i:
            esc[i - 1]["fin"] = e["ini"]
    esc[-1]["fin"] = round((esc[-1]["palabras"][-1][2] + DESPUES) * FPS) / FPS
    return esc


def sonoridad(f):
    r = subprocess.run([FFMPEG, "-nostdin", "-hide_banner", "-i", str(f), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True, errors="replace").stderr
    return json.loads(r[r.rindex("{"):r.rindex("}") + 1])


def normalizar(x, total, destino):
    x = np.pad(x, (0, max(0, round(total * HZ) - len(x))))[:round(total * HZ)]
    x = x / max(1, np.abs(x).max())       # un audio de WhatsApp puede pasar de 1: se baja entero, sin cortar los picos
    crudo = destino.with_name("voz-cruda.wav")
    with wave.open(str(crudo), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(HZ)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
    m = sonoridad(crudo)
    # dos pasadas: la primera mide y la segunda aplica la ganancia exacta
    filtro = (f"highpass=f=80,loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
              f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}")
    subprocess.run([FFMPEG, "-nostdin", "-y", "-loglevel", "error", "-i", str(crudo), "-af", filtro, "-ar", str(HZ), "-ac", "2", str(destino)], check=True)
    crudo.unlink()
    return float(m["input_i"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pieza", help="nombre del guion, por ejemplo reel-1-motor")
    ap.add_argument("audios", nargs="+", type=Path)
    ap.add_argument("--modelo", default="small", help="tiny, base, small o medium")
    ap.add_argument("--solo-tiempos", action="store_true", help="no exporta: solo dice cómo queda")
    ap.add_argument("--sufijo", default="final")
    ar = ap.parse_args()
    comprobar_privado()
    t0 = time.time()
    g = guion(ar.pieza)
    from faster_whisper import WhisperModel
    mod = WhisperModel(ar.modelo, device="cpu", compute_type="int8", cpu_threads=4, download_root=str(PRIVADO / "modelos"))
    tomas = []
    for f in ar.audios:
        esc, par, dif = alinear(g, oir(mod, f))
        tomas.append((par, f, esc, dif))
        print(f"{f.name}: coincide con el guion al {par:.0%} ({time.time() - t0:.0f} s)", flush=True)
    par, f, esc, dif = max(tomas, key=lambda t: t[0])
    if par < .6:
        sys.exit("Ninguna toma se parece lo bastante al guion. ¿Es el audio de este reel? Si un archivo lleva varias tomas seguidas, sepáralas: una por archivo.")
    print(f"Toma elegida: {f.name}")
    for a, b in dif:
        print(f"  REVISAR  guion: «{a}»  se oye: «{b}»")
    x, cortes = recortar(leer(f), esc)
    pl = plan(escenas_con_tiempo(esc), esc[-1]["fin"])
    print(f"Silencios largos recortados: {cortes}. Duración: {pl['total']:.1f} s" + ("" if 15 <= pl["total"] <= 25 else "  AVISO: el reel debe durar entre 15 y 25 s"))
    for e in pl["escenas"]:
        print(f"  {e['id']:<12}{e['ini']:6.2f} - {e['fin']:5.2f} s")
    tmp = SALIDA / "tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    (tmp / f"{ar.pieza}-plan.json").write_text(json.dumps(pl, ensure_ascii=False, indent=1), encoding="utf-8")
    if not ar.solo_tiempos:
        wav = tmp / f"{ar.pieza}-voz.wav"
        antes = normalizar(x, pl["total"], wav)
        sal = SALIDA / f"{ar.pieza}-{ar.sufijo}.mp4"
        av = video(ar.pieza, pl, sal, wav)
        wav.unlink()
        print(f"Volumen: {antes:.1f} -> {float(sonoridad(sal)['input_i']):.1f} LUFS")
        print(sal, "· AVISOS:", av or "ninguno")
    print(f"{time.time() - t0:.0f} s")
