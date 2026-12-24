"""Compara las PCB con el circuito de la v4 y comprueba lo que el DRC no mira. Sale con error si algo falla.

Las conexiones se sacan de la forma del cobre, sin mirar los nombres de red: dos cobres de la misma cara que se tocan son
la misma red, y las patillas y las vías unen las dos caras. Así un nombre mal puesto en KiCad también se descubre.

    python comprobar_pcb.py            escribe ../comprobacion-pcb.csv y salida/uniones.json
"""
import copy
import csv
import json
import math
import re
import sys
import zipfile

import numba as nb
import numpy as np

import comparar_modulos
import datos_pcb as dp
import reglas as rg
from colocar_pcb import distancias, lee
from trazar import _ps, ohmios

cp = dp.cp


# ------------------------------------------------------------------ geometría
@nb.njit(cache=True)
def _d(a, b):
    """Distancia entre dos segmentos (x0, y0, x1, y1). Cero si se cruzan."""
    m = min(_ps(a[0], a[1], b[0], b[1], b[2], b[3])[0], _ps(a[2], a[3], b[0], b[1], b[2], b[3])[0], _ps(b[0], b[1], a[0], a[1], a[2], a[3])[0], _ps(b[2], b[3], a[0], a[1], a[2], a[3])[0])
    den = (a[2] - a[0]) * (b[3] - b[1]) - (a[3] - a[1]) * (b[2] - b[0])
    if abs(den) > 1e-12:
        t = ((b[0] - a[0]) * (b[3] - b[1]) - (b[1] - a[1]) * (b[2] - b[0])) / den
        u = ((b[0] - a[0]) * (a[3] - a[1]) - (b[1] - a[1]) * (a[2] - a[0])) / den
        if 0 <= t <= 1 and 0 <= u <= 1:
            return 0.
    return m


@nb.njit(cache=True)
def _cerca(s, S, tope):
    """Distancia de un segmento al más cercano de S; deja de mirar los que están a más de tope."""
    m = tope
    x0, x1, y0, y1 = min(s[0], s[2]), max(s[0], s[2]), min(s[1], s[3]), max(s[1], s[3])
    for k in range(len(S)):
        q = S[k]
        if min(q[0], q[2]) - m < x1 and max(q[0], q[2]) + m > x0 and min(q[1], q[3]) - m < y1 and max(q[1], q[3]) + m > y0:
            m = min(m, _d(s, q))
    return m


@nb.njit(cache=True)
def _dentro(x, y, S):
    """¿Está el punto dentro del polígono de lados S? Cuenta cortes hacia la derecha."""
    n = 0
    for k in range(len(S)):
        a, b, c, d = S[k]
        if (b > y) != (d > y) and a + (y - b) / (d - b) * (c - a) > x:
            n += 1
    return n % 2 == 1


@nb.njit(cache=True)
def _grupos(seg, rad, cara, Z, zi, zc):
    """Une los cobres que se tocan. Devuelve la raíz de cada uno."""
    n, nz = len(seg), len(zc)
    pad = np.arange(n + nz)
    for i in range(n):
        for j in range(i + 1, n + nz):
            a, b = i, j
            while pad[a] != a:
                a = pad[a]
            while pad[b] != b:
                b = pad[b]
            if a == b:
                continue
            if j < n:
                toca = ((cara[i, 0] and cara[j, 0]) or (cara[i, 1] and cara[j, 1])) and _d(seg[i], seg[j]) < rad[i] + rad[j] - 1e-4
            else:
                S = Z[zi[j - n]:zi[j - n + 1]]
                toca = cara[i, zc[j - n]] and (_cerca(seg[i], S, rad[i] + .01) < rad[i] - 1e-4 or _dentro(seg[i, 0], seg[i, 1], S) or _dentro(seg[i, 2], seg[i, 3], S))
            if toca:
                pad[a] = b
    for i in range(n):
        a = i
        while pad[a] != a:
            a = pad[a]
        pad[i] = a
    return pad[:n]


def lados(pol):
    """Lados de un polígono con agujeros."""
    return np.vstack([np.column_stack([np.array(c, float), np.roll(np.array(c, float), -1, 0)]) for c in pol])


def grupos(C, fino=0.):
    """Patillas unidas por el cobre. fino: no cuenta las pistas más estrechas que esto."""
    nodos = [(p["n"], (1, int(p["t"] > 0)), [*p["a"], *p["b"]], p["d"] / 2) for p in C["pads"]] + [("", (1, 1), [*v["p"], *v["p"]], v["d"] / 2) for v in C["vias"]]
    nodos += [("", (t["c"] == 0, t["c"] == 1), [*t["a"], *t["b"]], t["w"] / 2) for t in C["pistas"] if t["w"] > fino - 1e-6]
    Z = [lados(z["pol"]) for z in C["zonas"]]
    R = _grupos(np.array([q[2] for q in nodos], float), np.array([q[3] for q in nodos], float), np.array([q[1] for q in nodos], bool), np.vstack(Z) if Z else np.zeros((0, 4)),
                np.r_[0, np.cumsum([len(z) for z in Z])].astype(np.int64), np.array([z["c"] for z in C["zonas"]], np.int64))
    G = {}
    for q, i in zip(nodos, R):
        if q[0]:
            G.setdefault(int(i), set()).add(q[0])
    return [sorted(g) for g in G.values()]


# ------------------------------------------------------------------ circuito
def previsto(k, D):
    """Patilla o cable de la placa k -> red, según el circuito de la v4 y la tabla de cables (sin mirar la PCB)."""
    out = {cp.pin(r, i): cp.red(cp.pin(r, i)) for r, q in cp.PLACA.items() if q == k for i in range(len(cp.formas(r)[0][1]))}
    W, L, _ = dp.ru.monta(dp.P, lee())
    red = {f["id"]: f["red"] for f in csv.DictReader((cp.RAIZ / "hardware/tabla-de-cables.csv").open(encoding="utf-8-sig"), delimiter=";")}
    for w in L:
        for e in w["ext"]:
            if e and e[0] == k:
                out[w["id"] + ".1"] = red.get(w["id"], "GND")        # W50 y W51: las masas nuevas de la v4
    return out


def compara(G, prev):
    """Diferencias entre los grupos de patillas que une el cobre y las redes del circuito. Vacío = idénticas."""
    out, de = [], {p: i for i, g in enumerate(G) for p in g}
    for p in sorted(set(prev) ^ set(de)):
        out.append(f"{p}: {'falta en la PCB' if p in prev else 'sobra en la PCB'}")
    por = {}
    for p, r in prev.items():
        if p in de:
            por.setdefault(r or f"libre {p}", {}).setdefault(de[p], []).append(p)
    for r, q in por.items():
        if len(q) > 1:
            out.append(f"red {r} partida en {len(q)} trozos: " + " / ".join(" ".join(x[:3]) for x in q.values()))
    dueño = {}
    for r, q in por.items():
        for i in q:
            dueño.setdefault(i, []).append(r)
    out += [f"corto entre {' y '.join(r)}" for r in dueño.values() if len(r) > 1]
    return out


def sabotajes(C, prev):
    """Cinco fallos metidos a propósito en la placa B."""
    R = []

    def prueba(n, f):
        X = copy.deepcopy(C)
        f(X)
        d = compara(grupos(X), prev)
        R.append((n, len(d), d[0] if d else ""))
    larga = max((t for t in C["pistas"] if t["red"] == "VBAT"), key=lambda t: math.dist(t["a"], t["b"]))
    via = next(v for v in C["vias"] if v["red"] != "GND")
    P = {p["n"]: p for p in C["pads"]}
    prueba("Se borra el tramo más largo de la pista VBAT", lambda X: X["pistas"].remove(larga))
    prueba(f"Falta una vía de {via['red']}", lambda X: X["vias"].remove(via))
    prueba("Pista de más entre las patillas 1 y 2 de U2", lambda X: X["pistas"].append(dict(c=0, a=P["U2.1"]["p"], b=P["U2.2"]["p"], w=.25, red="VBAT")))

    def cruza(X):
        q = {p["n"]: p for p in X["pads"]}
        q["Q1.1"]["n"], q["Q1.3"]["n"] = "Q1.3", "Q1.1"
    prueba("Q1 con la puerta y la fuente cambiadas en su huella", cruza)
    prueba("Sin el plano de masa", lambda X: X.update(zonas=[]))
    return R


# ------------------------------------------------------------------ lo demás
def main():
    D = json.loads((dp.SAL / "placas.json").read_text(encoding="utf-8"))
    F, uni, mal = [], {}, []
    ap = lambda n, k, v, lim, ok: (F.append([n, k, v, lim, "sí" if ok else "NO"]), ok or mal.append(n))
    C = {k: json.loads((dp.SAL / f"cobre-{k}.json").read_text(encoding="utf-8")) for k in "AB"}
    prev = {k: previsto(k, D) for k in "AB"}
    for k in "AB":
        G = grupos(C[k])
        uni[k] = G
        d = compara(G, prev[k])
        for x in d:
            print("    ", x)
        ap("patillas y cables comparados con el circuito v4", k, len(prev[k]), "", True)
        ap("diferencias de conexión con el circuito v4", k, len(d), 0, not d)
        nom = [p["n"] for p in C[k]["pads"] if p["red"] != (prev[k].get(p["n"]) or "")]
        ap("nombres de red distintos de los del circuito", k, len(nom), 0, not nom)
        # anchos: sin las pistas más finas que el cuello, cada red ancha tiene que seguir unida (menos los ramales a resistencias de 1 kohm o más)
        fina = {f"{h['ref']}.{p['n']}" for h in D[k]["huellas"] for p in h["pads"] if h["ref"][0] == "R" and ohmios(h["valor"]) >= 1000}
        flojas = []
        for r in rg.REDES:
            q = [p for p, x in prev[k].items() if x == r and p not in fina]
            if len(q) > 1 and rg.ancho(r) > .3:
                g = grupos(dict(C[k], pistas=[t for t in C[k]["pistas"] if t["red"] == r], pads=[p for p in C[k]["pads"] if p["red"] == r], vias=[v for v in C[k]["vias"] if v["red"] == r], zonas=[]), rg.cuello(r))
                if not any(set(q) <= set(x) for x in g):
                    flojas.append(r)
                T = [t for t in C[k]["pistas"] if t["red"] == r]
                L = lambda f: sum(math.dist(t["a"], t["b"]) for t in T if f(t["w"]))
                tot = L(lambda w: True)
                print(f"    placa {k} {r}: {tot:.0f} mm de pista; {L(lambda w: w >= rg.ancho(r) - 1e-3) / tot:.0%} a {rg.ancho(r)} mm, cuello de {rg.cuello(r)} mm; mínimo por IPC-2221 {rg.ipc2221(rg.REDES[r][0]):.2f}")
        ap("redes de potencia que pasan por una pista más fina que su cuello", k, " ".join(flojas) or 0, 0, not flojas)
        # corona de cobre alrededor del taladro
        co = min((p["d"] - p["t"]) / 2 for p in C[k]["pads"] if p["t"])
        ap("corona mínima de las patillas, mm", k, round(co, 3), rg.CORONA_MIN, co >= rg.CORONA_MIN - 1e-6)
        # separación de ANILLO y VDIV con todo lo demás
        for r, lim in rg.SEPARA_RED.items():
            m = separacion(C[k], r)
            if m is not None:
                ap(f"separación de la red {r} con cualquier otra, mm", k, round(m, 3), lim, m >= lim - 2e-3)
        for z in D[k]["sin_cobre"]:
            n = cobre_en(C[k], z)
            ap(f"cobres dentro de la zona de la {z['que']}", k, n, 0, n == 0)
        for z in D[k]["sin_pistas"]:
            n = cobre_en(dict(pads=[], vias=C[k]["vias"], pistas=[t for t in C[k]["pistas"] if t["c"] == 0], zonas=[]), z)
            ap(f"pistas y vías debajo de la {z['que']}", k, n, 0, n == 0)
        # serigrafía y coronas
        s = min((seri_corona(C[k], c) for c in (0, 1)))
        ap("separación mínima entre la serigrafía y las coronas, mm", k, round(s, 3), .15, s >= .15 - 2e-3)
        a = [sum(area(z["pol"]) for z in C[k]["zonas"] if z["c"] == c) for c in (0, 1)]
        ap("plano de masa en la cara de componentes, % de la placa", k, round(100 * a[0] / (50.8 * 60.96)), "", True)
        ap("plano de masa en la cara de soldadura, % de la placa", k, round(100 * a[1] / (50.8 * 60.96)), "", True)
        nz = [sum(z["c"] == c for z in C[k]["zonas"]) for c in (0, 1)]
        t = (rg.PCB / f"cansat_{k}.kicad_pcb").read_text(encoding="utf-8")
        g = float(re.search(r"\(general\s+\(thickness ([\d.]+)\)", t)[1])
        ap("grosor de la placa en KiCad, mm", k, g, rg.GROSOR, abs(g - rg.GROSOR) < 1e-6 and abs(D[k]["grosor"] - rg.GROSOR) < 1e-6)
        n = t.count(f'"CanSat PCB-{k} {rg.VERSION} {rg.GROSOR:.1f} mm"')
        ap(f"caras con el texto «{rg.VERSION} {rg.GROSOR:.1f} mm» en la serigrafía", k, n, 2, n == 2)
        ap("vías", k, len(C[k]["vias"]), "", True)
        f = rg.PCB / f"fabricacion/cansat_{k}_{rg.VERSION}.zip"
        if f.exists():
            z = zipfile.ZipFile(f)
            dr = sum(sum(1 for l in z.read(n).decode().splitlines() if l.startswith("X") and "Y" in l) for n in z.namelist() if n.endswith(".drl"))
            esp = sum(p["t"] > 0 for p in C[k]["pads"]) + len(C[k]["vias"])
            ap("taladros en el zip de fabricación", k, dr, esp, dr == esp)
            job = json.loads(z.read(f"cansat_{k}-job.gbrjob"))["GeneralSpecs"]["BoardThickness"]
            ap("grosor escrito en el archivo .gbrjob del zip, mm", k, job, rg.GROSOR, abs(job - rg.GROSOR) < 1e-6)
            ap("archivos en el zip de fabricación", k, len(z.namelist()), 9, len(z.namelist()) >= 9)
        v = json.loads((dp.SAL / f"drc-{k}.json").read_text(encoding="utf-8"))
        ap("errores y avisos del DRC de KiCad", k, len(v["violations"]), 0, not v["violations"])
        ap("redes sin unir según KiCad", k, len(v["unconnected_items"]), 0, not v["unconnected_items"])
    di = distancias(lee())
    ap("condensador más lejos de la patilla que alimenta, mm", "A y B", max(di.values()), 15, max(di.values()) <= 15)
    for n, v, que in sabotajes(C["B"], prev["B"]):
        print(f"    {'DETECTADO' if v else 'NO DETECTADO'}  {n}: {que}")
        ap("sabotaje detectado: " + n, "B", v, "más de 0", v > 0)
    q, m = comparar_modulos.revisa()          # huellas y modelo frente a las medidas reales de cada pieza
    F += q
    mal += [f"{x[0]}: {x[1]}" for x in m]
    with (rg.PCB / "comprobacion-pcb.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["comprobacion", "placa", "resultado", "limite", "bien"])
        w.writerows([[str(x).replace(".", ",") if isinstance(x, float) else x for x in r] for r in F])
    (dp.SAL / "uniones.json").write_text(json.dumps(uni), encoding="utf-8")
    print(f"  {'MAL: ' + ', '.join(mal) if mal else 'BIEN'}: {len(F)} comprobaciones de las PCB")
    return mal


def area(pol):
    a = lambda p: abs(.5 * float(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])))
    return a(np.array(pol[0])) - sum(a(np.array(h)) for h in pol[1:])


def separacion(C, red):
    """Lo más cerca que pasa cualquier otro cobre (pistas, coronas, vías y plano) de una red."""
    m = None
    for c in (0, 1):
        q = [([*p.get("a", p["p"]), *p.get("b", p["p"])], p["d"] / 2, p["red"]) for p in C["pads"] + C["vias"] if c == 0 or p["t"]] + [([*t["a"], *t["b"]], t["w"] / 2, t["red"]) for t in C["pistas"] if t["c"] == c]
        Z = [lados(z["pol"]) for z in C["zonas"] if z["c"] == c]
        for s, r, n in q:
            if n == red:
                s = np.array(s, float)
                d = min([_d(s, np.array(s2, float)) - r - r2 for s2, r2, n2 in q if n2 != red] + [_cerca(s, z, 4.) - r for z in Z])
                m = d if m is None else min(m, d)
    return m


def cobre_en(C, z):
    dn = lambda p, r: z["x0"] - r + 1e-3 < p[0] < z["x1"] + r - 1e-3 and z["y0"] - r + 1e-3 < p[1] < z["y1"] + r - 1e-3
    n = sum(dn(p["p"], p["d"] / 2) for p in C["pads"] + C["vias"])
    n += sum(any(dn([t["a"][i] + (t["b"][i] - t["a"][i]) * f for i in (0, 1)], t["w"] / 2) for f in np.linspace(0, 1, 60)) for t in C["pistas"])
    return n + sum(dn(p, 0) for q in C["zonas"] for c in q["pol"] for p in c)


def seri_corona(C, c):
    """De la serigrafía al agujero de la máscara (corona + 0,05 mm)."""
    S = np.vstack([lados(p) for p in C["seri"][c]])
    return min(_cerca(np.array([*p["a"], *p["b"]], float), S, 4.) - p["d"] / 2 - .05 for p in C["pads"] if c == 0 or p["t"])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(bool(main()))
