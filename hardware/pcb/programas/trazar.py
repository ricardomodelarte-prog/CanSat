"""Traza las pistas de las dos PCB. Cada red busca el camino más corto; las que se pisan se repiten pagando cada vez más.

Trabaja en una rejilla de 0,127 mm. El plano de masa no se traza: ocupa todo lo que queda libre (lo rellena KiCad) y aquí
solo se añaden las pistas y vías que hacen falta para que no quede ningún trozo suelto.

    python trazar.py A|B [semilla | x6]     lee salida/placas.json y escribe salida/pistas-A.json o pistas-B.json (x6: prueba 6 semillas a la vez y se queda con la mejor)
"""
import heapq
import json
import math
import re
import sys
import time

import numba as nb
import numpy as np
from scipy.ndimage import distance_transform_edt, label

import reglas as rg

S = .127                # rejilla, mm (20 pasos entre dos patillas)
MARGEN = .03            # por el redondeo a la rejilla
CAPA_B = 1.7            # la cara de soldadura cuesta más: así el plano de masa queda entero ahí
PRISA = 1.25            # la búsqueda mira antes lo que se acerca al destino; el repaso final lo compensa
VIA_COSTE = 20.         # en pasos de rejilla
ALIVIO = .30             # hueco entre una patilla de masa y el plano: la unen cuatro radios de 0,5 mm (igual que en montar.py)
ENTRE_TALADROS = .50    # mm entre los bordes de dos taladros
V8 = np.array([(1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (-1, 1), (-1, -1), (1, -1)])


@nb.njit(cache=True, nogil=True)
def _disco(m, x, y, r, v):
    """Suma v a las casillas a menos de r (mm) de (x, y)."""
    n0, n1 = m.shape
    for i in range(max(0, int((x - r) / S)), min(n0, int((x + r) / S) + 2)):
        for j in range(max(0, int((y - r) / S)), min(n1, int((y + r) / S) + 2)):
            if (i * S - x) ** 2 + (j * S - y) ** 2 < r * r:
                m[i, j] += v


@nb.njit(cache=True, nogil=True)
def _tramo(m, a, b, c, d, r, v):
    n0, n1 = m.shape
    L2 = (c - a) ** 2 + (d - b) ** 2
    for i in range(max(0, int((min(a, c) - r) / S)), min(n0, int((max(a, c) + r) / S) + 2)):
        for j in range(max(0, int((min(b, d) - r) / S)), min(n1, int((max(b, d) + r) / S) + 2)):
            x, y = i * S, j * S
            t = 0. if L2 == 0 else max(0., min(1., ((x - a) * (c - a) + (y - b) * (d - b)) / L2))
            if (a + t * (c - a) - x) ** 2 + (b + t * (d - b) - y) ** 2 < r * r:
                m[i, j] += v


@nb.njit(cache=True, nogil=True)
def _ocupa(m, T, V, sep, r, yo):
    """Suma 1 a las casillas donde una pista de radio r de la red yo quedaría demasiado cerca de otra. T: capa, x0, y0, x1, y1, radio, red."""
    for q in range(len(T)):
        n = int(T[q, 6])
        if n != yo:
            _tramo(m[int(T[q, 0])], T[q, 1], T[q, 2], T[q, 3], T[q, 4], T[q, 5] + r + sep[n], 1)
    for q in range(len(V)):
        n = int(V[q, 2])
        if n != yo:
            _disco(m[0], V[q, 0], V[q, 1], .35 + r + sep[n], 1)
            _disco(m[1], V[q, 0], V[q, 1], .35 + r + sep[n], 1)


@nb.njit(cache=True, nogil=True)
def _ps(px, py, a, b, c, d):
    """Punto de un segmento más cercano a otro punto: distancia, x, y."""
    L2 = (c - a) ** 2 + (d - b) ** 2
    t = 0. if L2 == 0 else max(0., min(1., ((px - a) * (c - a) + (py - b) * (d - b)) / L2))
    x, y = a + t * (c - a), b + t * (d - b)
    return math.sqrt((px - x) ** 2 + (py - y) ** 2), x, y


@nb.njit(cache=True, nogil=True)
def _choques(T, sep, yo, hist, suma):
    """Tramos de la red yo que quedan demasiado cerca de otra, con la distancia exacta. Donde pasa, el sitio se encarece."""
    n = 0
    for i in range(len(T)):
        if int(T[i, 6]) != yo:
            continue
        for j in range(len(T)):
            q = int(T[j, 6])
            if q == yo or T[i, 0] != T[j, 0]:
                continue
            lim = T[i, 5] + T[j, 5] + sep[q]
            a, b, c, d = T[i, 1], T[i, 2], T[i, 3], T[i, 4]
            e, f, g, h = T[j, 1], T[j, 2], T[j, 3], T[j, 4]
            if min(a, c) - lim > max(e, g) or max(a, c) + lim < min(e, g) or min(b, d) - lim > max(f, h) or max(b, d) + lim < min(f, h):
                continue
            m, x, y = _ps(a, b, e, f, g, h)
            for k in range(3):
                z = _ps(c, d, e, f, g, h) if k == 0 else _ps(e, f, a, b, c, d) if k == 1 else _ps(g, h, a, b, c, d)
                if z[0] < m:
                    m, x, y = z
            den = (c - a) * (h - f) - (d - b) * (g - e)
            if abs(den) > 1e-12:
                t = ((e - a) * (h - f) - (f - b) * (g - e)) / den
                u = ((e - a) * (d - b) - (f - b) * (c - a)) / den
                if 0 <= t <= 1 and 0 <= u <= 1:
                    m, x, y = 0., a + t * (c - a), b + t * (d - b)
            if m < lim:
                n += 1
                _disco(hist[int(T[i, 0])], x, y, .45, suma)
    return n


@nb.njit(cache=True, nogil=True)
def _astar(cos, via, ini, fin, lej):
    """cos: 2 x n x m (>= 1e6 prohibido); via: n x m. ini y fin: máscaras 2 x n x m. lej: pasos en línea recta al destino más cercano."""
    _, n, m = cos.shape
    N = n * m
    g = np.full(2 * N, np.float32(1e30))
    pre = np.full(2 * N, np.int32(-1))
    h = [(np.float32(0.), np.float32(0.), 0)]
    h.pop()
    for k in range(2):
        for i in range(n):
            for j in range(m):
                if ini[k, i, j]:
                    q = (k * n + i) * m + j
                    g[q] = 0.
                    heapq.heappush(h, (np.float32(PRISA * lej[i, j]), np.float32(0.), q))
    while h:
        f, gg, q = heapq.heappop(h)
        if gg > g[q]:
            continue
        j = q % m
        i = q // m
        k = i // n
        i -= k * n
        if fin[k, i, j]:
            out = [(k, i, j)]
            while pre[q] >= 0:
                q = pre[q]
                j = q % m
                i = q // m
                k = i // n
                out.append((k, i - k * n, j))
            return out, gg
        for d in range(9):
            if d == 8:
                kk, ii, jj, c = 1 - k, i, j, via[i, j]
            else:
                kk, ii, jj = k, i + V8[d, 0], j + V8[d, 1]
                if ii < 0 or jj < 0 or ii >= n or jj >= m:
                    continue
                c = cos[k, ii, jj] * (1. if d < 4 else 1.41421)
            if c >= 1e6:
                continue
            q2 = (kk * n + ii) * m + jj
            ng = np.float32(gg + c)
            if ng < g[q2]:
                g[q2] = ng
                pre[q2] = q
                heapq.heappush(h, (np.float32(ng + PRISA * lej[ii, jj]), ng, q2))
    return [(-1, -1, -1)], np.float32(1e30)


def ohmios(v):
    m = re.match(r"([\d,.]+) ?([kM]?)", v)
    return float(m[1].replace(",", ".")) * dict(k=1e3, M=1e6).get(m[2], 1) if m else 0


class Placa:
    def __init__(s, k, D, semilla=0):
        s.k, s.D, s.semilla = k, D, semilla
        s.n = (round(D["ancho"] / S) + 1, round(D["alto"] / S) + 1)
        s.pads, s.taladro = [], {}
        for h in D["huellas"]:
            a = math.radians(h["giro"])
            for p in h["pads"]:
                s.taladro[f"{h['ref']}.{p['n']}"] = h["taladro"]
                x = h["x"] + p["dx"] * math.cos(a) + p["dy"] * math.sin(a)
                y = h["y"] - p["dx"] * math.sin(a) + p["dy"] * math.cos(a)
                l = (p["l"] * math.cos(a), -p["l"] * math.sin(a))              # las almohadillas de la Ra-02 son alargadas y están en una sola cara
                s.pads.append((x, y, h["corona"] / 2, p["red"] or f"libre {h['ref']}.{p['n']}", f"{h['ref']}.{p['n']}", h["ref"][0] == "R" and ohmios(h["valor"]) >= 1000, l, (0, 1) if h["taladro"] else (0,)))
        s.redes = {}
        for p in s.pads:
            s.redes.setdefault(p[3], []).append(p)
        s.x = np.arange(s.n[0]) * S
        s.y = np.arange(s.n[1]) * S
        s.masa_antes = []                               # masas encerradas entre cables: se trazan a la vez que las señales
        s.ori = {}                                      # red -> lista de tramos (capa, x0, y0, x1, y1) y vías (x, y)
        s.hist = np.zeros((2, *s.n), np.float32)

    def borde(s, r):
        """Casillas donde un cobre de radio r quedaría a menos de BORDE_MIN del canto o dentro de una zona sin cobre."""
        X, Y = s.x[:, None], s.y[None, :]
        e = r + rg.BORDE_MIN
        m = (X < e) | (X > s.D["ancho"] - e) | (Y < e) | (Y > s.D["alto"] - e)
        for z in s.D["sin_cobre"]:
            m = m | ((X > z["x0"] - r - .05) & (X < z["x1"] + r + .05) & (Y > z["y0"] - r - .05) & (Y < z["y1"] + r + .05))
        return m

    def duro(s, red, r):
        """Casillas prohibidas para una pista de radio r de esa red: coronas ajenas y bordes."""
        m = np.zeros((2, *s.n), np.int16)
        for x, y, rp, q, _, _, l, caras in s.pads:
            for k in caras:
                if q != red:
                    _tramo(m[k], x - l[0], y - l[1], x + l[0], y + l[1], rp + r + max(rg.separa(red), rg.separa(q)) + MARGEN, 1)
        m = (m > 0) | s.borde(r)
        X, Y = s.x[:, None], s.y[None, :]
        for z in s.D["sin_pistas"]:
            m[0] |= (X > z["x0"] - r) & (X < z["x1"] + r) & (Y > z["y0"] - r) & (Y < z["y1"] + r)
        return m

    def duro_via(s, red, mas=0.):
        """Lo mismo para una vía, que pasa por las dos caras. Tampoco puede caer en una almohadilla: se tragaría el estaño."""
        r = rg.VIA / 2 + mas
        m = s.duro(red, r).any(0).astype(np.int16)
        if red != "GND":                    # entre la vía y el canto cabe una tira de masa o no cabe; con 0,25 mm justos queda un hilo roto
            X, Y = s.x[:, None], s.y[None, :]
            d = np.minimum(np.minimum(X, s.D["ancho"] - X), np.minimum(Y, s.D["alto"] - Y)) - rg.VIA / 2 - max(rg.SEPARA_MASA, rg.separa(red)) - rg.BORDE_MIN
            m[(d > .15) & (d < .32)] = 1
        for x, y, rp, q, n, _, l, caras in s.pads:
            if len(caras) == 1:
                _tramo(m, x - l[0], y - l[1], x + l[0], y + l[1], rp + r + .1, 1)
            elif q == red:                  # entre dos taladros tiene que quedar material, aunque sean de la misma red
                _disco(m, x, y, s.taladro[n] / 2 + rg.VIA_TALADRO / 2 + ENTRE_TALADROS + mas, 1)
        return m > 0

    def junta(s):
        """Todas las pistas en dos tablas, para mirarlas de una vez."""
        s.num = {q: i for i, q in enumerate(s.redes)}
        s.TT = np.array([(*t[:5], t[5] / 2, s.num[q]) for q, (T, _) in s.ori.items() for t in T], float).reshape(-1, 7)
        s.VV = np.array([(x, y, s.num[q]) for q, (_, V) in s.ori.items() for x, y in V], float).reshape(-1, 3)

    def blando(s, red, r):
        """Cuántas pistas ajenas quedarían demasiado cerca, por capas."""
        s.junta()
        m = np.zeros((2, *s.n), np.int16)
        _ocupa(m, s.TT, s.VV, np.array([max(rg.separa(red), rg.separa(q)) + MARGEN for q in s.redes]), r, s.num[red])
        return m

    def traza(s, red, pf, estricto=False):
        if red == "GND":                    # cada masa encerrada, por su cuenta, hasta la patilla de masa de una pieza
            T, V = [], []
            for P in s.masa_antes:
                t, v = [], []
                if not s._une(red, P, t, v, {0}, {0, 1}, rg.ancho(red) / 2, rg.cuello(red) / 2, pf, estricto):
                    return None
                T, V = T + t, V + v
            return T, V
        P = s.redes[red]
        # a una resistencia de 1 kohm o más le bastan pocos mA: su ramal va con pista de señal
        finas = {i for i, p in enumerate(P) if p[5]} if rg.ancho(red) > .3 else set()
        if len(finas) == len(P):
            finas = set()
        T, V, juntas = [], [], {min(set(range(len(P))) - finas)}
        for grupo, w, wc in ((set(range(len(P))) - finas, rg.ancho(red), rg.cuello(red)), (finas, .3, .25)):
            if grupo - juntas and not s._une(red, P, T, V, juntas, grupo, w / 2, wc / 2, pf, estricto):
                return None
        return T, V

    def _une(s, red, P, T, V, juntas, grupo, r, rc, pf, estricto):
        lleno, dp, dv = s.duro(red, r), s.duro(red, rc), s.duro_via(red)       # donde no cabe la pista entera, va con su cuello
        bp, bv = s.blando(red, r), s.blando(red, rg.VIA / 2)
        if rc < r:
            b2 = s.blando(red, rc)
            bp[lleno] = b2[lleno]
        cos = np.empty((2, *s.n), np.float32)
        for k in (0, 1):
            cos[k] = (1. if k == 0 else CAPA_B) * (1 + pf * bp[k] + s.hist[k])
            cos[k][lleno[k]] *= 3
            cos[k][dp[k]] = 1e9
            if estricto:
                cos[k][bp[k] > 0] = 1e9
        bv = bv.sum(0)
        via = (VIA_COSTE * (12 if rg.ancho(red) > 1 else 1) * (1 + pf * bv + s.hist.sum(0))).astype(np.float32)      # la corriente de la batería, mejor sin vías
        via[dv | ((bv > 0) & estricto)] = 1e9
        while grupo - juntas:              # siempre la patilla que salga más barata
            via[s.cerca_de(V)] = 1e9
            ini = np.zeros((2, *s.n), np.uint8)
            fin = np.zeros((2, *s.n), np.uint8)
            for i, (x, y, rp, *_, caras) in enumerate(P):
                if i not in juntas and i not in grupo:
                    continue
                m = ini if i in juntas else fin
                for k in caras:
                    _disco(m[k], x, y, min(.12, rp), 1)
            for k, a, b, c, d, _ in T:
                _tramo(ini[k], a, b, c, d, .08, 1)
            fin[ini > 0] = 0
            q, coste = _astar(cos, via, ini, fin, distance_transform_edt(fin.max(0) == 0).astype(np.float32))
            if coste >= 1e9:
                return False
            q = q[::-1]
            pts = [(k, i * S, j * S) for k, i, j in q]
            j = min((i for i in grupo if i not in juntas), key=lambda i: math.hypot(P[i][0] - pts[-1][1], P[i][1] - pts[-1][2]))
            t, v = s.limpia(q, cos)
            # los extremos, al centro exacto de la corona
            x, y = P[j][:2]
            t[-1][3:] = [x, y]
            i0 = [i for i in juntas if math.hypot(P[i][0] - pts[0][1], P[i][1] - pts[0][2]) < .2]
            if i0:
                t[0][1:3] = P[i0[0]][:2]
            for a in t:
                T += s.anchos(a, lleno, 2 * r, 2 * rc)
            V += v
            juntas.add(j)
        return True

    def anchos(s, t, lleno, w, wc):
        """Parte un tramo donde la pista tiene que estrecharse."""
        k, a, b, c, d = t
        lleno = lleno[k]
        L = math.hypot(c - a, d - b)
        if L < 1e-6:
            return []
        if w == wc:
            return [(k, a, b, c, d, w)]
        n = max(1, int(L / S))
        f = (np.arange(n) + .5) / n
        e = lleno[np.clip(np.rint((a + f * (c - a)) / S).astype(int), 0, s.n[0] - 1), np.clip(np.rint((b + f * (d - b)) / S).astype(int), 0, s.n[1] - 1)]
        for _ in range(2):                  # el extremo redondo de la parte ancha tampoco puede entrar en la zona estrecha
            e = e | np.r_[e[1:], e[-1:]] | np.r_[e[:1], e[:-1]]
        for q in ((a, b), (c, d)):
            if lleno[int(np.rint(q[0] / S)), int(np.rint(q[1] / S))]:
                e[:2 if q == (a, b) else 0] = e[-2 if q == (c, d) else n:] = True
        out, i = [], 0
        for j in range(1, n + 1):
            if j == n or e[j] != e[i]:
                p, q = i / n, j / n
                out.append((k, a + p * (c - a), b + p * (d - b), a + q * (c - a), b + q * (d - b), wc if e[i] else w))
                i = j
        return out

    def limpia(s, q, cos):
        """Quita escalones: une puntos lejanos con dos tramos (recto y a 45 grados) si no cuestan más."""
        partes, act = [], [q[0]]
        for a, b in zip(q, q[1:]):
            if a[0] != b[0]:
                partes.append(act)
                act = [b]
            else:
                act.append(b)
        partes.append(act)
        T, V = [], []
        for n, p in enumerate(partes):
            k = p[0][0]
            xy = [(i, j) for _, i, j in p]
            if n:
                V.append((xy[0][0] * S, xy[0][1] * S))
            ac = np.r_[0., np.cumsum([cos[k][b] * math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(xy, xy[1:])])]
            i, sal = 0, [xy[0]]
            while i < len(xy) - 1:
                for j in (len(xy) - 1, *range(len(xy) - 2, i, -max(1, (len(xy) - i) // 24)), i + 1):
                    r = _codo(cos[k], xy[i], xy[j], ac[j] - ac[i] + 1e-3) if j > i + 1 else [xy[j]]
                    if r:
                        break
                sal += r
                i = j
            pu = [sal[0]]
            for a in sal[1:]:
                if a != pu[-1]:
                    if len(pu) > 1 and (pu[-1][0] - pu[-2][0]) * (a[1] - pu[-1][1]) == (pu[-1][1] - pu[-2][1]) * (a[0] - pu[-1][0]):
                        pu[-1] = a
                    else:
                        pu.append(a)
            m = [(a * S, b * S) for a, b in pu]
            if len(m) == 1:
                m = m * 2
            T += [[k, *a, *b] for a, b in zip(m, m[1:])]
        return T, V

    def cerca_de(s, V):
        """Sitios donde otra vía quedaría demasiado cerca de estas."""
        m = np.zeros(s.n, np.int16)
        for x, y in V:
            _disco(m, x, y, rg.VIA_TALADRO + ENTRE_TALADROS, 1)
        return m > 0

    def choca(s, red, suma=.5):
        """¿Cuántos tramos de esta red quedan demasiado cerca de otra?"""
        s.junta()
        V = [(k, x, y, x, y, rg.VIA / 2, q) for x, y, q in s.VV for k in (0, 1)]       # una vía es un tramo de largo cero en las dos caras
        return _choques(np.vstack([s.TT, np.array(V, float).reshape(-1, 7)]), np.array([max(rg.separa(red), rg.separa(q)) + .004 for q in s.redes]), s.num[red], s.hist, suma)

    def libera(s, n):
        """La patilla de masa n se ha quedado encerrada: entra en el reparto con la patilla de masa de una pieza cercana."""
        G = s.redes["GND"]
        a = next(p for p in G if p[4] == n)
        juntas = {n}                                    # las que ya están unidas a ella por una pista no sirven: estarían igual de encerradas
        for _ in s.masa_antes:
            for x, y in s.masa_antes:
                if {x[4], y[4]} & juntas:
                    juntas |= {x[4], y[4]}
        s.masa_antes.append((a, min((p for p in G if p[4][0] != "W" and p[4] not in juntas), key=lambda p: math.hypot(p[0] - a[0], p[1] - a[1]))))
        s.ori.pop("GND", None)

    def resuelve(s, vueltas=90, lim=150):
        t = time.time()
        orden = sorted((r for r, p in s.redes.items() if len(p) > 1 and (r != "GND" or s.masa_antes)), key=lambda r: (rg.separa(r) == rg.SEPARA_MIN, -rg.ancho(r), sum(math.hypot(a[0] - b[0], a[1] - b[1]) for a, b in zip(s.redes[r], s.redes[r][1:]))))
        pf, azar = 1.5, np.random.default_rng(s.semilla)
        for r in [r for r in orden if r not in s.ori]:
            v = s.traza(r, pf)
            assert v, f"sin camino: {r}"
            s.ori[r] = v
        print(f"  placa {s.k}: primera vuelta, {time.time() - t:.0f} s", flush=True)
        for n in range(vueltas):
            M = []
            for r in orden:
                if s.choca(r):
                    M.append(r)
            if not M or time.time() - t > lim:
                break
            pf = min(pf * 1.3, 30)
            if n > 8:
                azar.shuffle(M)
            for r in M:
                s.ori[r] = s.traza(r, pf)
        print(f"  placa {s.k}: {len(orden)} redes, {n} vueltas, {len(M)} se pisan {M}, {time.time() - t:.0f} s", flush=True)
        # repaso: cada red otra vez, ya sin poder tocar a nadie, por si ahora hay un camino más corto
        if not M:
            for r in sorted(orden, key=lambda r: -s.largo(r)):
                v = s.ori.pop(r)
                w = s.traza(r, 0, True)
                s.ori[r] = w if w and s.largo_de(w) < s.largo_de(v) else v
                if s.choca(r, 0.):
                    s.ori[r] = v
            M = [r for r in orden if s.choca(r, 0.)]
        return M

    def sobras(s, red, corta=.8):
        """Quita los trocitos de pista que no hacen falta: la red sigue unida sin ellos."""
        T, V = s.ori[red]
        toca = lambda a, b: a[0] == b[0] and (min(_ps(*a[i:i + 2], *b[1:5])[0] for i in (1, 3)) < .48 * b[5] or min(_ps(*b[i:i + 2], *a[1:5])[0] for i in (1, 3)) < .48 * a[5])

        def trozos(T):
            pad = list(range(len(T) + len(V) + len(s.redes[red])))

            def raiz(a):
                while pad[a] != a:
                    a = pad[a]
                return a
            for i, a in enumerate(T):
                for j in range(i):
                    if toca(a, T[j]):
                        pad[raiz(i)] = raiz(j)
                for j, (x, y) in enumerate(V):
                    if _ps(x, y, *a[1:5])[0] < rg.VIA / 2 * .9:
                        pad[raiz(i)] = raiz(len(T) + j)
                for j, p in enumerate(s.redes[red]):
                    if a[0] in p[7] and _ps(p[0], p[1], *a[1:5])[0] < p[2] * .9:
                        pad[raiz(i)] = raiz(len(T) + len(V) + j)
            return len({raiz(i) for i in range(len(pad))})
        n = trozos(T)
        for t in sorted((t for t in T if math.dist(t[1:3], t[3:5]) < corta), key=lambda t: math.dist(t[1:3], t[3:5])):
            U = [x for x in T if x is not t]
            if trozos(U) <= n:
                T = U
        s.ori[red] = (T, V)

    def largo_de(s, tv):
        return sum(math.hypot(a[1] - a[3], a[2] - a[4]) * (1 if a[0] == 0 else CAPA_B) for a in tv[0]) + 2.5 * len(tv[1])

    def largo(s, r):
        return s.largo_de(s.ori[r])

    # -------------------------------------------------------------- masa
    def plano(s):
        """Dónde llega el plano de masa en cada capa (con el ancho mínimo) y a qué trozo pertenece cada corona de GND."""
        r = .13
        L = np.zeros((2, *s.n), bool)
        base = np.zeros((2, *s.n), np.int16)
        for x, y, rp, q, _, _, l, caras in s.pads:
            for k in caras:
                # alrededor de las patillas de masa el plano también se corta (alivio térmico): solo llega por cuatro radios
                _tramo(base[k], x - l[0], y - l[1], x + l[0], y + l[1], rp + (ALIVIO if q == "GND" else max(rg.SEPARA_MASA, rg.separa(q))) + r, 1)
        base = (base > 0) | s.borde(r + .15)
        for k in (0, 1):
            m = np.zeros(s.n, np.int16)
            for q, (T, V) in s.ori.items():
                if q == "GND":
                    continue
                sep = max(rg.SEPARA_MASA, rg.separa(q)) + r
                for kk, a, b, c, d, w in T:
                    if kk == k:
                        _tramo(m, a, b, c, d, w / 2 + sep, 1)
                for a, b in V:
                    _disco(m, a, b, rg.VIA / 2 + sep, 1)
            L[k] = ~((m > 0) | base[k])
        return L

    def masa(s):
        """Une los trozos del plano: con vías si se tapan uno a otro y, si no, con una pista."""
        s.ori.setdefault("GND", ([], []))
        for vuelta in range(40):
            L = s.plano()
            la = [label(L[k], np.ones((3, 3)))[0] for k in (0, 1)]
            pad = {}

            def raiz(a):
                pad.setdefault(a, a)
                while pad[a] != a:
                    a = pad[a]
                return a
            T, V = s.ori["GND"]
            nudos = [(p[0], p[1], p[2] + .3, p[4], p[7], p[6]) for p in s.redes["GND"]] + [(x, y, rg.VIA / 2 + .05, f"via {i}", (0, 1), None) for i, (x, y) in enumerate(V)]
            for x, y, r, n, caras, l in nudos:
                for k in caras:
                    m = np.zeros(s.n, np.uint8)
                    if l is None:
                        _disco(m, x, y, r, 1)
                    else:                       # KiCad une cada patilla al plano con cuatro radios: tiene que haber plano al final de uno
                        q = r - .3 + ALIVIO + .2
                        g = .7071              # en las coronas redondas KiCad los pone en diagonal; en las almohadillas de la Ra-02, rectos
                        for dx, dy in ((g, g), (-g, g), (g, -g), (-g, -g)) if len(caras) == 2 else ((1, 0), (-1, 0), (0, 1), (0, -1)):
                            _disco(m, x + dx * (q + abs(l[0])), y + dy * (q + abs(l[1])), .06, 1)
                    for z in np.unique(la[k][m > 0]):
                        if z:
                            pad[raiz((k, int(z)))] = raiz(n)
            for i, (k, a, b, c, d, _) in enumerate(T):
                m = np.zeros(s.n, np.uint8)
                _tramo(m, a, b, c, d, .3, 1)
                for z in np.unique(la[k][m > 0]):
                    if z:
                        pad[raiz((k, int(z)))] = raiz(f"pista {i}")
                for x, y, r, n, caras, _ in nudos:
                    if k in caras and min(math.hypot(x - a, y - b), math.hypot(x - c, y - d)) < r:
                        pad[raiz(n)] = raiz(f"pista {i}")
            G = {}
            for p in s.redes["GND"]:
                G.setdefault(raiz(p[4]), []).append(p)
            if len(G) == 1:
                break
            g = min(G.values(), key=len)              # el trozo más pequeño se une al resto
            otros = [p for q in G.values() if q is not g for p in q]
            r = rg.PISTA_GND / 2
            cos = np.empty((2, *s.n), np.float32)
            dp, dv = s.duro("GND", r), s.duro_via("GND") | s.cerca_de(V)
            bp, bv = s.blando("GND", r), s.blando("GND", rg.VIA / 2).sum(0)
            for k in (0, 1):
                cos[k] = 1 if k == 0 else 1.2
                cos[k][dp[k] | (bp[k] > 0)] = 1e9
            via = np.full(s.n, 12, np.float32)
            via[dv | (bv > 0)] = 1e9
            ini, fin = np.zeros((2, *s.n), np.uint8), np.zeros((2, *s.n), np.uint8)
            z0, z1 = {raiz(p[4]) for p in g}, {raiz(p[4]) for p in otros}
            for k in (0, 1):
                for x, y, *_, caras in g:
                    if k in caras:
                        _disco(ini[k], x, y, .12, 1)
                for x, y, *_, caras in otros:
                    if k in caras:
                        _disco(fin[k], x, y, .12, 1)
                for z in range(1, la[k].max() + 1):      # también vale llegar al plano, lejos de su canto
                    if (la[k] == z).sum() > 150:
                        if raiz((k, z)) in z1:
                            fin[k][la[k] == z] = 1
                        elif raiz((k, z)) in z0:
                            ini[k][la[k] == z] = 1
            fin[ini > 0] = 0
            q, c = _astar(cos, via, ini, fin, distance_transform_edt(fin.max(0) == 0).astype(np.float32))
            if c >= 1e9:
                return g[0][4]
            t, v = s.limpia(q[::-1], cos)
            for e, i, ex in ((t[0], 1, 0), (t[-1], 3, -1)):
                for x, y, rp, *_ in s.redes["GND"]:
                    if math.hypot(e[i] - x, e[i + 1] - y) < .2:
                        e[i:i + 2] = [x, y]
            T += [(*a, rg.PISTA_GND) for a in t if math.hypot(a[1] - a[3], a[2] - a[4]) > 1e-6]
            V += v
        # vías de cosido: cada 6 mm como mucho donde las dos capas están libres
        L = s.plano()
        la = [label(L[k], np.ones((3, 3)))[0] for k in (0, 1)]
        buena = raiz(s.redes["GND"][0][4])              # al menos una de las dos caras tiene que ser del plano grande, no de una isla suelta
        unida = [np.isin(la[k], [z for z in range(1, la[k].max() + 1) if raiz((k, z)) == buena]) for k in (0, 1)]
        libre = (unida[0] | unida[1]) & L[0] & L[1] & ~s.duro_via("GND", .1) & (s.blando("GND", rg.VIA / 2 + .1).sum(0) == 0)
        puestas = [(p[0], p[1]) for p in s.redes["GND"]] + list(V)
        for i in range(10, s.n[0], 10):
            for j in range(10, s.n[1], 10):
                x, y = i * S, j * S
                if libre[i, j] and all(math.hypot(x - a, y - b) > 6. for a, b in puestas):
                    puestas.append((x, y))
                    V.append((x, y))
        print(f"  placa {s.k}: masa unida en {vuelta} pasos, {len(T)} tramos y {len(V)} vías de masa; plano libre: componentes {L[0].mean():.0%}, soldadura {L[1].mean():.0%}")


@nb.njit(cache=True, nogil=True)
def _recta(cos, a0, a1, b0, b1):
    n = max(abs(b0 - a0), abs(b1 - a1))
    c = 0.
    for t in range(1, n + 1):
        i, j = a0 + (b0 - a0) * t // n, a1 + (b1 - a1) * t // n
        if cos[i, j] >= 1e6:
            return 1e30
        c += cos[i, j]
    return c * (1.41421 if b0 != a0 and b1 != a1 else 1.)


def _codo(cos, a, b, tope):
    d0, d1 = b[0] - a[0], b[1] - a[1]
    m = min(abs(d0), abs(d1))
    s0, s1 = int(np.sign(d0)), int(np.sign(d1))
    mejor = None
    for c in ((a[0] + s0 * m, a[1] + s1 * m), (b[0] - s0 * m, b[1] - s1 * m)):
        v = (_recta(cos, *a, *c) if c != a else 0) + (_recta(cos, *c, *b) if c != b else 0)
        if v <= tope and (mejor is None or v < mejor[0]):
            mejor = (v, [c, b])
    return mejor and mejor[1]


def hazlo(k, D, semilla=0, nombre=""):
    p = Placa(k, D, semilla)
    M = p.resuelve()
    for _ in range(12):
        p.masa_falta = n = not M and p.masa()
        if not n:
            break
        print(f"  placa {k}: {n} (masa) está encerrada; se vuelve a repartir", flush=True)
        p.libera(n)
        M = p.resuelve()
    for r in p.ori:
        if r != "GND":
            p.sobras(r)
    if M or p.masa_falta:
        print(f"  placa {k}, semilla {semilla}: no sale")
        return False
    tr = [dict(red=r, capa=t[0], ancho=round(t[5], 3), p=[round(float(x), 4) for x in t[1:5]]) for r, (T, V) in p.ori.items() for t in T]
    vi = [dict(red=r, x=round(float(x), 4), y=round(float(y), 4)) for r, (T, V) in p.ori.items() for x, y in V]
    (rg.AQUI / f"salida/pistas-{k}{nombre}.json").write_text(json.dumps(dict(pistas=tr, vias=vi), ensure_ascii=False), encoding="utf-8")
    L = [sum(math.hypot(t["p"][0] - t["p"][2], t["p"][1] - t["p"][3]) for t in tr if t["capa"] == c) for c in (0, 1)]
    print(f"  placa {k}: {len(tr)} tramos ({L[0]:.0f} mm en la cara de componentes y {L[1]:.0f} en la de soldadura), {len(vi)} vías")
    return True


def uno(a):
    """Una semilla, en su propio proceso. Devuelve lo que ha escrito y su nota: longitud más 2,5 mm por vía."""
    import contextlib
    import io
    k, D, s = a
    b = io.StringIO()
    with contextlib.redirect_stdout(b):
        ok = hazlo(k, D, s, f"-{s}")
    f = rg.AQUI / f"salida/pistas-{k}-{s}.json"
    if not ok:
        return 1e9, s, b.getvalue(), None
    t = f.read_text(encoding="utf-8")
    f.unlink()
    d = json.loads(t)
    return sum(math.dist(p["p"][:2], p["p"][2:]) for p in d["pistas"]) + 2.5 * len(d["vias"]), s, b.getvalue(), t


def varias(k, D, semillas):
    """Prueba varias semillas a la vez y guarda las que salen, de mejor a peor: pistas-B.json, pistas-B-otra1.json..."""
    from concurrent.futures import ProcessPoolExecutor
    for f in (rg.AQUI / "salida").glob(f"pistas-{k}-otra*.json"):
        f.unlink()
    with ProcessPoolExecutor(len(semillas)) as ex:
        R = sorted(ex.map(uno, [(k, D, s) for s in semillas]), key=lambda r: r[0])
    R = [r for r in R if r[3]]
    for i, (n, s, b, t) in enumerate(R):
        (rg.AQUI / f"salida/pistas-{k}{f'-otra{i}' if i else ''}.json").write_text(t, encoding="utf-8")
    print(f"  placa {k}: salen {len(R)} de {len(semillas)} semillas; la mejor, la {R[0][1] if R else '-'}")
    if R:
        print(R[0][2].rstrip().splitlines()[-1])
    return bool(R)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    D = json.loads((rg.AQUI / "salida/placas.json").read_text(encoding="utf-8"))
    k = sys.argv[1]
    q = sys.argv[2] if len(sys.argv) > 2 else "0"
    import trazar                      # con su nombre: si no, numba guarda las funciones compiladas a nombre de __mp_main__ y los demás programas no pueden leerlas
    sys.exit(not (trazar.varias(k, D[k], range(int(q[1:]))) if q[0] == "x" else trazar.hazlo(k, D[k], int(q))))
