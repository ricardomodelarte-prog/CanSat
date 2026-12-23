# -*- coding: utf-8 -*-
"""Rutas, tiempos y subtítulos que comparten el exportador y el ajuste a la voz."""
import json
import re
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):       # tildes bien escritas también en la consola de Windows
    _s.reconfigure(encoding="utf-8")

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent
PRIVADO = RAIZ / "privado-instagram"      # fotos y vídeos: nunca va al repositorio
CACHE = PRIVADO / "cache"
SALIDA = PRIVADO / "salida"
FPS = 30
PALABRAS_S = 2.5                          # ritmo de lectura del guion
MAX_LINEA = 27                            # letras por línea de subtítulo
MIN_SUBTITULO = .7                        # s
MIN_LECTURA = 1.5                         # s; sin voz, lo mínimo que se ve un subtítulo
LETRAS_S = 15                             # y lo más deprisa que se le puede pedir a alguien que lea


def guion(nombre):
    return json.loads((AQUI / "guiones" / f"{nombre}.json").read_text(encoding="utf-8"))


# Palabras con las que no debe acabar una línea: piden la siguiente.
SUELTAS = set("y o de del en un una el la los las que con a al si no se lo su por para hacia este esta ese muy más menos ciento trescientos como".split())


def _parte(palabras, n, tope):
    """Divide en n grupos seguidos, parecidos de largo y sin dejar colgando un artículo o una preposición."""
    from itertools import combinations
    mejor = None
    for c in combinations(range(1, len(palabras)), n - 1):
        g = [palabras[i:j] for i, j in zip((0, *c), (*c, len(palabras)))]
        largos = [len(" ".join(x)) for x in g]
        coste = max(largos) + 100 * max(0, max(largos) - tope) + sum(22 for x in g[:-1] if x[-1].lower() in SUELTAS) + sum(6 for x in g[1:] if x[0] in ("de", "del")) - sum(6 for x in g[:-1] if x[-1][-1] in ",;:")
        if mejor is None or coste < mejor[0]:
            mejor = coste, g
    return mejor[1]


def trozos(palabras):
    """Reparte las palabras en subtítulos de dos líneas como mucho, sin mezclar frases."""
    r, frase = [], []
    for p in palabras:
        frase.append(p)
        if re.search(r"[.?!:]$", p):
            n = max(1, -(-len(" ".join(frase)) // (2 * MAX_LINEA - 4)))
            r += _parte(frase, n, 2 * MAX_LINEA - 4) if n > 1 else [frase]
            frase = []
    return r + ([frase] if frase else [])


def lineas(palabras):
    """Una línea si cabe; si no, dos lo más parecidas posible."""
    t = " ".join(palabras)
    return [t] if len(t) <= MAX_LINEA else [" ".join(x) for x in _parte(palabras, 2, MAX_LINEA)]


def plan_provisional(g):
    """Tiempos sin voz: 2,5 palabras por segundo, repartidas según las letras de cada palabra."""
    escenas, t = [], 0.
    for e in g["escenas"]:
        ps = e["voz"].split()
        d = max(len(ps) / PALABRAS_S, 1.4) + e.get("pausa", 0)
        habla = d - e.get("pausa", 0) - .12
        pesos = [len(p) + 2.5 for p in ps]
        x, tiempos = t, []
        for p, w in zip(ps, pesos):
            y = x + habla * w / sum(pesos)
            tiempos.append((p, x, y))
            x = y
        escenas.append(dict(id=e["id"], ini=t, fin=t + d, palabras=tiempos))
        t += d
    return plan(escenas, t)


def plan_subtitulos(g):
    """Tiempos para un reel sin voz: mandan los segundos que se tarda en leer cada subtítulo."""
    escenas, subs, t = [], [], 0.
    for e in g["escenas"]:
        ps = e["voz"].split()
        ts = []
        for tr in trozos(ps):                 # dos trozos muy cortos seguidos se juntan: «¿Empuja mucho? No.»
            corto = lambda x: len(" ".join(x)) < MIN_LECTURA * LETRAS_S
            if ts and corto(ts[-1]) and corto(tr):
                ts[-1] = ts[-1] + tr
            else:
                ts.append(tr)
        minimos = [max(MIN_LECTURA, len(" ".join(x)) / LETRAS_S) for x in ts]
        d = max(len(ps) / PALABRAS_S + e.get("pausa", 0), sum(minimos)) + e.get("extra_sin_voz", 0)
        d = -int(-d * FPS // 1) / FPS
        x = t
        for tr, m in zip(ts, minimos):
            y = x + d * m / sum(minimos)
            subs.append(dict(ini=x, fin=y, lineas=lineas(tr)))
            x = y
        escenas.append(dict(id=e["id"], ini=t, fin=t + d))
        t += d
    return dict(total=round(t * FPS) / FPS, escenas=escenas, subs=subs)


def plan(escenas, total):
    """De las palabras con su tiempo a escenas y subtítulos (en segundos)."""
    subs = []
    for e in escenas:
        k = 0
        for tr in trozos([p[0] for p in e["palabras"]]):
            w = e["palabras"][k:k + len(tr)]
            k += len(tr)
            subs.append(dict(ini=w[0][1], fin=w[-1][2], lineas=lineas(tr)))
    for a, b in zip(subs, subs[1:] + [None]):
        tope = b["ini"] if b else total
        a["fin"] = tope if tope - a["fin"] < .5 else min(tope, max(a["fin"] + .25, a["ini"] + MIN_SUBTITULO))
    return dict(total=round(total * FPS) / FPS, escenas=[dict(id=e["id"], ini=e["ini"], fin=e["fin"]) for e in escenas], subs=subs)


def srt(p):
    def h(t):
        ms = round(t * 1000)
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    return "\n".join(f"{i}\n{h(s['ini'])} --> {h(s['fin'])}\n" + "\n".join(s["lineas"]) + "\n" for i, s in enumerate(p["subs"], 1))
