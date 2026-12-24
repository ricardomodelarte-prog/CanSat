"""Escribe las dos placas de KiCad (.kicad_pcb), su biblioteca de huellas y sus reglas. Se ejecuta con el Python de KiCad 10.

    "%LOCALAPPDATA%/Programs/KiCad/10.0/bin/python.exe" montar.py bib | A | B [grosor en mm]

Lee salida/placas.json (huellas y redes) y salida/pistas-A/B.json (pistas). No decide nada: solo dibuja.
"""
import json
import math
import sys

import numpy as np
import pcbnew as pn

import reglas as rg

mm = lambda x: pn.FromMM(float(x))
OX, OY = 100., 60.                  # esquina de arriba a la izquierda de la placa en la hoja
BIB = rg.PCB / "cansat_pcb.pretty"
ES = pn.PCB_IO_KICAD_SEXPR()
F, B = pn.F_SilkS, pn.B_SilkS
S = .1                              # rejilla para colocar los rótulos, mm
ESTRECHA = .85                      # ancho de las letras: 1 mm de alto y algo más estrechas, para que quepan entre las patillas
XY = lambda x, y: pn.VECTOR2I(mm(x), mm(y))


# ------------------------------------------------------------------ huellas
def linea(fp, capa, a, b, w=.15):
    s = pn.PCB_SHAPE(fp, pn.SHAPE_T_SEGMENT)
    s.SetStart(XY(*a)), s.SetEnd(XY(*b)), s.SetLayer(capa), s.SetWidth(mm(w))
    fp.Add(s)


def circulo(fp, capa, c, r, w=.15, lleno=False):
    s = pn.PCB_SHAPE(fp, pn.SHAPE_T_CIRCLE)
    s.SetCenter(XY(*c)), s.SetEnd(XY(c[0] + r, c[1])), s.SetLayer(capa), s.SetWidth(mm(w)), s.SetFilled(lleno)
    fp.Add(s)


def cuadro(fp, capa, x0, y0, x1, y1, w=.15):
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        linea(fp, capa, a, b, w)


def recorta(P, x0, y0, x1, y1, r):
    """Trozos de un segmento horizontal o vertical que quedan a más de r de las coronas."""
    L = math.hypot(x1 - x0, y1 - y0)
    n = max(2, int(L / .05))
    ok = [all(math.hypot(x0 + (x1 - x0) * i / n - a, y0 + (y1 - y0) * i / n - b) > r for a, b in P) for i in range(n + 1)]
    i, out = 0, []
    while i <= n:
        if ok[i]:
            j = i
            while j < n and ok[j + 1]:
                j += 1
            if (j - i) * L / n > .3:
                out.append(((x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n), (x0 + (x1 - x0) * j / n, y0 + (y1 - y0) * j / n)))
            i = j
        i += 1
    return out


def dibuja(fp, h):
    """Contorno del cuerpo, polaridad y patilla 1, sin pisar ninguna corona."""
    P = [(p["dx"], p["dy"]) for p in h["pads"]]
    if h["tipo"] == "S":                    # Ra-02: borde del módulo entre las dos filas y sitio de su conector de antena
        Q = [(x + e * l["l"], y) for (x, y), l in zip(P, h["pads"]) for e in np.linspace(-1, 1, 7)]
        r, a, b, c, d = h["corona"] / 2 + .29, .4, -1.5, 16.4, 15.5
        for q in ((a, b, c, b), (c, b, c, d), (c, d, a, d), (a, d, a, b)):
            for u, v in recorta(Q, *q, r):
                linea(fp, F, u, v)
        circulo(fp, F, (a + 2.7, b + 1.8), 1.1)
        return
    r = h["corona"] / 2 + .29              # al eje de la línea: 0,05 del barniz, 0,15 libres y medio trazo
    x0, y0, x1, y1 = h["caja"]
    t = h["tipo"]
    L = P[-1][0]
    if t.startswith("W"):
        return
    if t in ("R", "D", "D41", "D15", "FB") and h["forma"] == "tumbada":
        l, d = dict(R=(6.3, 2.0), D=(3.4, 1.7), D41=(4.6, 2.2), D15=(6.2, 2.6), FB=(6.4, 3.3))[t]
        a, b = (L - l) / 2, (L + l) / 2
        cuadro(fp, F, a, -d / 2, b, d / 2)
        for u, v in recorta(P, 0, 0, a, 0, r) + recorta(P, b, 0, L, 0, r):
            linea(fp, F, u, v)
        if t.startswith("D"):               # banda del cátodo, junto a la patilla 1 (K)
            for q in (.45, .6, .75):
                linea(fp, F, (a + q, -d / 2), (a + q, d / 2))
    elif t == "CP" and h["forma"] == "de pie":
        q = (x1 - x0) / 2 - .15
        for i in range(48):
            a, b = 2 * math.pi * i / 48, 2 * math.pi * (i + 1) / 48
            u, v = [(L / 2 + q * math.cos(z), q * math.sin(z)) for z in (a, b)]
            if all(math.hypot(w[0] - p[0], w[1] - p[1]) > r for w in (u, v) for p in P):
                linea(fp, F, u, v)
        c = (-.05, -1.52)                   # signo + junto a la patilla 1
        linea(fp, F, (c[0] - .4, c[1]), (c[0] + .4, c[1])), linea(fp, F, (c[0], c[1] - .4), (c[0], c[1] + .4))
    else:
        a, b, c, d = x0 + .12, y0 + .12, x1 - .12, y1 - .12
        lados = ((c, b, c, d), (c, d, a, d), (a, d, a, b), (a, b, c, b))
        if h["ref"] == "U4":                # arriba queda abierto: ahí están los números de los cables
            lados = ((c, b + 1.7, c, d), (c, d, a, d), (a, d, a, b + 1.7))
        for q in lados:
            for u, v in recorta(P, *q, r):
                linea(fp, F, u, v)
        if t == "CP":                       # tumbado: el + va al lado de la patilla 1
            c = (-.3, -1.6)
            linea(fp, F, (c[0] - .4, c[1]), (c[0] + .4, c[1])), linea(fp, F, (c[0], c[1] - .4), (c[0], c[1] + .4))
        if t.startswith("D"):               # diodo de pie: K en la patilla 1
            circulo(fp, F, (-h["corona"] / 2 - .36, 0), .1, .1, True)
        if t in ("TO92",):                  # cara plana
            for u, v in recorta(P, a, d - .35, c, d - .35, r):
                linea(fp, F, u, v)
        if t == "IPAK":                     # lengüeta metálica
            for u, v in recorta(P, a, b + .35, c, b + .35, r):
                linea(fp, F, u, v)
    if t in ("M", "M4", "TO92", "IPAK"):          # patilla 1: punto relleno
        i = 1 if len(P) > 1 else 0
        dx, dy = P[0][0] - P[i][0], P[0][1] - P[i][1]
        n = math.hypot(dx, dy)
        for q in ((dx / n, dy / n), (-dy / n, dx / n), (dy / n, -dx / n)):
            c = (P[0][0] + q[0] * (h["corona"] / 2 + .36), P[0][1] + q[1] * (h["corona"] / 2 + .36))
            if all(math.hypot(c[0] - a, c[1] - b) > r for a, b in P):
                circulo(fp, F, c, .1, .1, True)
                break


def huella(h):
    fp = pn.FOOTPRINT(None)
    fp.SetFPID(pn.LIB_ID("cansat_pcb", h["huella"]))
    smd = h["tipo"] == "S"
    fp.SetAttributes(pn.FP_SMD if smd else pn.FP_THROUGH_HOLE)
    fp.SetLibDescription((f"Almohadillas de {h['corona'] + 2 * h['pads'][0]['l']:.1f} x {h['corona']} mm, sin taladro. " if smd else f"Taladro {h['taladro']} mm, corona {h['corona']} mm. ") + f"{h['origen']}. {h['nota']}".strip())
    for p in h["pads"]:
        q = pn.PAD(fp)
        q.SetNumber(p["num"])
        q.SetShape(pn.F_Cu, pn.PAD_SHAPE_OVAL if smd else pn.PAD_SHAPE_CIRCLE)
        q.SetAttribute(pn.PAD_ATTRIB_SMD if smd else pn.PAD_ATTRIB_PTH)
        q.SetLayerSet(pn.PAD.SMDMask() if smd else pn.PAD.PTHMask())
        q.SetSize(pn.F_Cu, XY(h["corona"] + 2 * p["l"], h["corona"])), q.SetDrillSize(XY(h["taladro"], h["taladro"]))
        q.SetFPRelativePosition(XY(p["dx"], p["dy"]))
        fp.Add(q)
    x0, y0, x1, y1 = h["caja"]
    if not h["tipo"].startswith("W"):
        cuadro(fp, pn.F_Fab, x0, y0, x1, y1, .1)
    dibuja(fp, h)
    for t, capa, y in ((fp.Reference(), F, y0 - .9), (fp.Value(), pn.F_Fab, y1 + .9)):
        t.SetLayer(capa), t.SetTextSize(XY(ESTRECHA, rg.LETRA)), t.SetTextThickness(mm(rg.TRAZO)), t.SetFPRelativePosition(XY((x0 + x1) / 2, y))
    return fp


# ------------------------------------------------------------------ rótulos
class Rotulos:
    """Busca sitio libre para cada texto: ni en una corona, ni encima de otra línea; mejor si no lo tapa ninguna pieza."""

    def __init__(s, D, cara):
        s.D, s.cara = D, cara
        s.n = (round(D["ancho"] / S), round(D["alto"] / S))
        s.no = np.zeros(s.n, bool)
        s.tapa = np.zeros(s.n, bool)
        s.vecino = np.zeros(s.n, bool)          # medio milímetro alrededor de cada texto: dos nombres pegados se leen como uno
        s.no[:5], s.no[-5:], s.no[:, :5], s.no[:, -5:] = True, True, True, True

    def mascara(s, x, y, r):
        X, Y = [(np.arange(n) + .5) * S for n in s.n]
        return (X[:, None] - x) ** 2 + (Y[None, :] - y) ** 2 < r * r

    def disco(s, x, y, r):
        s.no |= s.mascara(x, y, r)

    def caja(s, m, x0, y0, x1, y1):
        m[max(0, int(x0 / S)):max(0, int(math.ceil(x1 / S))), max(0, int(y0 / S)):max(0, int(math.ceil(y1 / S)))] = True

    def rotulo(s, x0, y0, x1, y1):
        s.caja(s.no, x0 - .08, y0 - .08, x1 + .08, y1 + .08)
        s.caja(s.vecino, x0 - .5, y0 - .5, x1 + .5, y1 + .5)

    def suma(s, m):
        return np.pad(np.cumsum(np.cumsum(m, 0), 1), ((1, 0), (1, 0)))

    def busca(s, w, h, caja, giros=(0, 90), lejos=5., cuenta=False):
        """Centro (x, y), giro, cuánto queda tapado y a qué distancia de la caja; None si no cabe."""
        i0, j0 = [max(0, int((caja[e] - lejos - max(w, h)) / S)) for e in (0, 1)]
        i1, j1 = [min(s.n[e], int((caja[e + 2] + lejos + max(w, h)) / S) + 2) for e in (0, 1)]
        no, tapa, vec = [s.suma(m[i0:i1, j0:j1]) for m in (s.no, s.tapa, s.vecino)]
        mejor, sitios = None, 0
        for g in giros:
            a, b = (w, h) if g == 0 else (h, w)
            na, nb = int(math.ceil(a / S)), int(math.ceil(b / S))
            I, J = np.meshgrid(np.arange(max(0, i1 - i0 - na)), np.arange(max(0, j1 - j0 - nb)), indexing="ij")
            if not I.size:
                continue
            q = lambda m: m[I + na, J + nb] - m[I, J + nb] - m[I + na, J] + m[I, J]
            x, y = (i0 + I + na / 2) * S, (j0 + J + nb / 2) * S
            dx = np.maximum(np.maximum(caja[0] - x - a / 2, x - a / 2 - caja[2]), 0)
            dy = np.maximum(np.maximum(caja[1] - y - b / 2, y - b / 2 - caja[3]), 0)
            d = np.hypot(dx, dy)
            c = d + .08 * np.hypot(x - (caja[0] + caja[2]) / 2, y - (caja[1] + caja[3]) / 2) + 3.5 * q(tapa) / (na * nb) + 1.5 * (q(vec) > 0) + (.3 if g else 0)
            c = np.where((q(no) > 0) | (d > lejos), 1e9, c)
            sitios += int((c < 1e8).sum())
            i = np.unravel_index(np.argmin(c), c.shape)
            if c[i] < 1e8 and (mejor is None or c[i] < mejor[0]):
                mejor = (c[i], x[i], y[i], g, q(tapa)[i] / (na * nb), d[i], a, b)
        if cuenta:
            return sitios
        if mejor:
            _, x, y, g, t, d, a, b = mejor
            s.rotulo(x - a / 2, y - b / 2, x + a / 2, y + b / 2)
            return x, y, g, t, d


def ancho_texto(b, txt):
    t = pn.PCB_TEXT(b)
    t.SetText(txt), t.SetTextSize(XY(ESTRECHA, rg.LETRA)), t.SetTextThickness(mm(rg.TRAZO)), t.SetLayer(F)
    return pn.ToMM(letras(t).GetWidth()) + .04


def letras(t):
    """Caja del dibujo real de un texto."""
    s = pn.SHAPE_POLY_SET()
    t.TransformTextToPolySet(s, 0, pn.FromMM(.01), pn.ERROR_INSIDE)
    return s.BBox()


def centra(t, x, y):
    c = letras(t).GetCenter()
    t.Move(pn.VECTOR2I(mm(OX + x) - c.x, mm(OY + y) - c.y))


def texto(b, txt, x, y, capa, g=0, tam=rg.LETRA):
    t = pn.PCB_TEXT(b)
    t.SetText(txt), t.SetPosition(XY(OX + x, OY + y)), t.SetLayer(capa), t.SetTextSize(XY(tam * ESTRECHA, tam)), t.SetTextThickness(mm(rg.TRAZO if tam < 1.3 else .2))
    t.SetTextAngleDegrees(g), t.SetMirrored(capa == B)
    centra(t, x, y)
    b.Add(t)
    return t


# ------------------------------------------------------------------ placa
def reglas(k, grosor):
    """Proyecto con las reglas y reglas propias de las redes ANILLO y VDIV."""
    sev = dict(silk_over_copper="error", silk_overlap="error", silk_edge_clearance="error", text_height="error", text_thickness="error", courtyards_overlap="ignore", missing_courtyard="ignore",
               lib_footprint_issues="error", lib_footprint_mismatch="error", starved_thermal="error", isolated_copper="error", track_dangling="error", via_dangling="error", solder_mask_bridge="error")
    pro = {"board": {"design_settings": {
        "rules": dict(min_clearance=rg.SEPARA_MIN, min_track_width=rg.PISTA_MIN, min_via_diameter=rg.VIA, min_via_annular_width=.17, min_through_hole_diameter=rg.TALADRO_MIN, min_hole_to_hole=.45, min_hole_clearance=.28,
                      min_copper_edge_clearance=rg.BORDE_MIN, min_silk_clearance=0.0, min_text_height=rg.LETRA, min_text_thickness=rg.TRAZO, min_resolved_spokes=1, min_connection=.20),
        "rule_severities": sev, "track_widths": [0.0], "via_dimensions": [{"diameter": 0.0, "drill": 0.0}], "zones_allow_external_fillets": False}},
        "net_settings": {"classes": [dict(name="Default", clearance=rg.SEPARA_MIN, track_width=.25, via_diameter=rg.VIA, via_drill=rg.VIA_TALADRO, priority=2147483647)]
                         + [dict(name=f"Pista {w:.1f} mm".replace(".", ","), clearance=rg.SEPARA_MIN, track_width=w, via_diameter=rg.VIA, via_drill=rg.VIA_TALADRO, priority=i) for i, w in enumerate(sorted({v[2] for v in rg.REDES.values()}, reverse=True))],
                         "netclass_patterns": [dict(netclass=f"Pista {v[2]:.1f} mm".replace(".", ","), pattern=n) for n, v in rg.REDES.items()], "meta": {"version": 5}},
        "meta": {"filename": f"cansat_{k}.kicad_pro", "version": 3}}
    (rg.PCB / f"cansat_{k}.kicad_pro").write_text(json.dumps(pro, indent=2, ensure_ascii=False), encoding="utf-8")
    r = "(version 1)\n" + "".join(f'(rule "{n}: viene de la zona de alta tension"\n  (condition "A.NetName == \'{n}\'")\n  (constraint clearance (min {c}mm)))\n' for n, c in rg.SEPARA_RED.items())
    r += f'(rule "corona de las patillas"\n  (condition "A.Type == \'Pad\'")\n  (constraint annular_width (min {rg.CORONA_MIN}mm)))\n'
    (rg.PCB / f"cansat_{k}.kicad_dru").write_text(r, encoding="utf-8")


def placa(k, D, T, grosor):
    b = pn.CreateEmptyBoard()
    ds = b.GetDesignSettings()
    ds.SetBoardThickness(mm(grosor))
    ds.SetCopperLayerCount(2)
    ds.m_SolderMaskExpansion = mm(.05)
    ds.SetAuxOrigin(XY(OX, OY + D["alto"]))
    tb = b.GetTitleBlock()
    tb.SetTitle(f"CanSat v4 con PCB, placa {k}"), tb.SetDate(rg.FECHA), tb.SetRevision(rg.VERSION)
    tb.SetComment(0, "Antes de pedir: medir los modulos marcados [PENDIENTE]")
    tb.SetComment(1, f"Grosor de la placa: {grosor:.1f} mm. Hay que elegirlo a mano en el pedido")
    redes = {}
    for r in sorted({p["red"] for h in D["huellas"] for p in h["pads"] if p["red"]}):
        redes[r] = pn.NETINFO_ITEM(b, r)
        b.Add(redes[r])
    rf, rb = Rotulos(D, F), Rotulos(D, B)
    for a, c in (((0, 0), (1, 0)), ((1, 0), (1, 1)), ((1, 1), (0, 1)), ((0, 1), (0, 0))):
        s = pn.PCB_SHAPE(b, pn.SHAPE_T_SEGMENT)
        s.SetStart(XY(OX + a[0] * D["ancho"], OY + a[1] * D["alto"])), s.SetEnd(XY(OX + c[0] * D["ancho"], OY + c[1] * D["alto"]))
        s.SetLayer(pn.Edge_Cuts), s.SetWidth(mm(.1))
        b.Add(s)
    fps = {}
    for h in D["huellas"]:
        fp = ES.FootprintLoad(str(BIB), h["huella"])
        fp.SetFPID(pn.LIB_ID("cansat_pcb", h["huella"]))
        fp.SetReference(h["ref"]), fp.SetValue(h["valor"])
        b.Add(fp)
        fp.SetPosition(XY(OX + h["x"], OY + h["y"]))
        fp.SetOrientationDegrees(h["giro"])
        for q in fp.Pads():                 # KiCad las ordena a su manera: cada una se busca por su sitio
            c = q.GetFPRelativePosition()
            p = min(h["pads"], key=lambda p: math.hypot(pn.ToMM(c.x) - p["dx"], pn.ToMM(c.y) - p["dy"]))
            assert q.GetNumber() == p["num"] and math.hypot(pn.ToMM(c.x) - p["dx"], pn.ToMM(c.y) - p["dy"]) < .001, (h["ref"], p["n"])
            if p["red"]:
                q.SetNet(redes[p["red"]])
                if p["red"] == "GND" and h["corona"] >= 2:      # cables de batería: radios anchos
                    q.SetLocalThermalSpokeWidthOverride(mm(1.0))
            c = q.GetPosition()
            a = math.radians(h["giro"])
            for R in (rf, rb) if h["taladro"] else (rf,):
                for e in np.linspace(-1, 1, 7) if p["l"] else (0,):
                    R.disco(pn.ToMM(c.x) - OX + e * p["l"] * math.cos(a), pn.ToMM(c.y) - OY - e * p["l"] * math.sin(a), h["corona"] / 2 + .05 + .15 + .07)
        fps[h["ref"]] = fp
        for s in fp.GraphicalItems():
            if s.GetLayer() == F:
                c = s.GetBoundingBox()
                e = [pn.ToMM(v) for v in (c.GetLeft(), c.GetTop(), c.GetRight(), c.GetBottom())]
                rf.caja(rf.no, e[0] - OX - .1, e[1] - OY - .1, e[2] - OX + .1, e[3] - OY + .1)
        if h["alto"]:
            c = [q for s in fp.GraphicalItems() if s.GetLayer() == pn.F_Fab for q in (s.GetStart(), s.GetEnd())]
            x, y = [pn.ToMM(q.x) - OX for q in c], [pn.ToMM(q.y) - OY for q in c]
            h["mundo"] = (min(x), min(y), max(x), max(y))
            rf.caja(rf.tapa, *h["mundo"])
    for t in T["pistas"]:
        s = pn.PCB_TRACK(b)
        x0, y0, x1, y1 = t["p"]
        s.SetStart(XY(OX + x0, OY + y0)), s.SetEnd(XY(OX + x1, OY + y1)), s.SetWidth(mm(t["ancho"])), s.SetLayer(pn.B_Cu if t["capa"] else pn.F_Cu), s.SetNet(redes[t["red"]])
        b.Add(s)
    for v in T["vias"]:
        s = pn.PCB_VIA(b)
        s.SetPosition(XY(OX + v["x"], OY + v["y"])), s.SetWidth(mm(rg.VIA)), s.SetDrill(mm(rg.VIA_TALADRO)), s.SetNet(redes[v["red"]])
        b.Add(s)
    for z in D["sin_cobre"]:
        a = pn.ZONE(b)
        a.SetIsRuleArea(True), a.SetDoNotAllowTracks(True), a.SetDoNotAllowVias(True), a.SetDoNotAllowZoneFills(True), a.SetDoNotAllowPads(False), a.SetDoNotAllowFootprints(False)
        a.SetLayerSet(pn.LSET.AllCuMask(2)), a.SetZoneName("sin cobre: " + z["que"])
        o = a.Outline()
        o.NewOutline()
        for x, y in ((z["x0"], z["y0"]), (z["x1"], z["y0"]), (z["x1"], z["y1"]), (z["x0"], z["y1"])):
            o.Append(mm(OX + x), mm(OY + y))
        b.Add(a)
    for capa in (pn.F_Cu, pn.B_Cu):
        z = pn.ZONE(b)
        z.SetLayer(capa), z.SetNet(redes["GND"]), z.SetZoneName("masa"), z.SetLocalClearance(mm(rg.SEPARA_MASA)), z.SetMinThickness(mm(.25))
        z.SetPadConnection(pn.ZONE_CONNECTION_THERMAL), z.SetThermalReliefGap(mm(.30)), z.SetThermalReliefSpokeWidth(mm(.50)), z.SetIslandRemovalMode(pn.ISLAND_REMOVAL_MODE_ALWAYS)
        o = z.Outline()
        o.NewOutline()
        for x, y in ((0, 0), (1, 0), (1, 1), (0, 1)):
            o.Append(mm(OX + x * D["ancho"]), mm(OY + y * D["alto"]))
        b.Add(z)
    malos, tapados = [], []
    # cables: solo el número, debajo de su agujero; la W se explica en el título
    W = [h for h in D["huellas"] if h["tipo"].startswith("W")]
    for h in W:
        fps[h["ref"]].Reference().SetVisible(False)
    for R, capa in ((rf, F), (rb, B)):
        for h in W:
            r = h["corona"] / 2
            n = h["ref"] if h["y"] > 20 else h["ref"].strip("W")
            w = ancho_texto(b, n)
            if h["y"] > 20:
                q = R.busca(w, 1.2, (h["x"] - r, h["y"] - r, h["x"] + r, h["y"] + r))
                texto(b, n, q[0], q[1], capa, q[2])
            else:
                q = texto(b, n, h["x"], h["y"], capa)
                c = letras(q)
                y = h["y"] + r + .05 + .155                 # a 0,15 mm del agujero del barniz
                q.Move(XY(0, OY + y - pn.ToMM(c.GetTop())))
                R.rotulo(h["x"] - w / 2, y - .05, h["x"] + w / 2, y + pn.ToMM(c.GetHeight()) + .05)
    # título y versión
    def titulo(R, capa):
        cara = "componentes" if capa == F else "soldadura"
        for n in (f"CanSat PCB-{k} {rg.VERSION} {rg.GROSOR:.1f} mm", f"cara de {cara}", "10 = cable W10"):
            q = R.busca(ancho_texto(b, n) + .4, 1.5, (4, 5.9, D["ancho"] - 4, D["alto"]), lejos=0.)
            texto(b, n, q[0], q[1], capa, q[2]) if q else malos.append((capa == F, n))
    P = [h for h in D["huellas"] if not h["tipo"].startswith("W")]
    for R, capa in ((rf, F), (rb, B)):
        def pide(h, cuenta=False):
            c = h["mundo"]
            if capa == B:                  # por detrás, junto a la patilla 1
                q = fps[h["ref"]].Pads()[0].GetPosition()
                q, r = (pn.ToMM(q.x) - OX, pn.ToMM(q.y) - OY), h["corona"] / 2 + .1
                c = (q[0] - r, q[1] - r, q[0] + r, q[1] + r)
                if (True, h["ref"]) in malos:      # si por delante no cabe, vale junto a cualquiera de sus patillas
                    q = [(pn.ToMM(p.GetPosition().x) - OX, pn.ToMM(p.GetPosition().y) - OY) for p in fps[h["ref"]].Pads()]
                    c = (min(x for x, _ in q) - r, min(y for _, y in q) - r, max(x for x, _ in q) + r, max(y for _, y in q) + r)
            return R.busca(ancho_texto(b, h["ref"]), 1.2, c, lejos=1.2 if capa == F else 1.5 if (True, h["ref"]) not in malos else 2.6, cuenta=cuenta)      # más lejos confundiría: mejor no ponerla
        quedan = list(P)
        faltan = {n for q, n in malos if q} if capa == B else set()       # las que no cupieron por delante eligen antes que el título
        if not faltan:
            titulo(R, capa)
        while quedan:                      # primero, la que tiene menos sitios donde elegir
            n = {h["ref"]: pide(h, True) for h in (quedan if len(quedan) == len(P) or len(quedan) % 6 == 0 else quedan[:1])}
            if len(n) > 1:
                quedan.sort(key=lambda h: (capa == F or (True, h["ref"]) not in malos, n[h["ref"]]))
            h = quedan.pop(0)
            if faltan and h["ref"] not in faltan:
                titulo(R, capa)
                faltan = set()
            q = pide(h)
            if not q:
                malos.append((capa == F, h["ref"]))
                if capa == F:
                    fps[h["ref"]].Reference().SetVisible(False)
            elif capa == F:
                t = fps[h["ref"]].Reference()
                t.SetPosition(XY(OX + q[0], OY + q[1])), t.SetKeepUpright(False), t.SetTextAngleDegrees(q[2])
                centra(t, q[0], q[1])
                if q[3] > .1:
                    tapados.append(h["ref"])
            else:
                texto(b, h["ref"], q[0], q[1], B, q[2])
    fd, fs = [{n for q, n in malos if q == e} for e in (True, False)]
    for ref in sorted(fd & fs):            # sin sitio en ninguna cara: por detrás, algo más lejos
        q = fps[ref].Pads()[0].GetPosition()
        q = (pn.ToMM(q.x) - OX, pn.ToMM(q.y) - OY)
        q = rb.busca(ancho_texto(b, ref), 1.2, (*q, *q), lejos=6.)
        if q:
            texto(b, ref, q[0], q[1], B, q[2])
            fs.discard(ref)
        else:                              # rodeada de coronas: se dice con palabras entre qué piezas está
            c = lambda h: ((h["mundo"][0] + h["mundo"][2]) / 2, (h["mundo"][1] + h["mundo"][3]) / 2)
            yo = c(next(h for h in P if h["ref"] == ref))
            v = sorted((h for h in P if h["ref"] != ref), key=lambda h: math.dist(c(h), yo))
            otro = next(h for h in v[1:] if (c(h)[0] - yo[0]) * (c(v[0])[0] - yo[0]) < 0)          # la vecina del otro lado
            for R, capa in ((rb, B), (rf, F)):
                n = f"{ref}: entre {v[0]['ref']} y {otro['ref']}"
                q = R.busca(ancho_texto(b, n) + .3, 1.3, (4, 5.9, D["ancho"] - 4, D["alto"]), lejos=0.)
                if q:
                    texto(b, n, q[0], q[1], capa, q[2])
                    fs.discard(ref)
                    print(f"  placa {k}: rótulo «{n}»")
                    break
    print(f"  placa {k}: referencias sin sitio junto a su pieza: por delante {len(fd)} ({' '.join(sorted(fd))}), por detrás {len(fs)} ({' '.join(sorted(fs))}); en ninguna cara: {' '.join(sorted(fd & fs)) or 'ninguna'}; {len(tapados)} quedan debajo de otra pieza por delante")
    f = rg.PCB / f"cansat_{k}.kicad_pcb"
    reglas(k, grosor)
    b.BuildConnectivity()
    pn.ZONE_FILLER(b).Fill(b.Zones())
    n = quita_sueltos(b)
    if n:
        pn.ZONE_FILLER(b).Fill(b.Zones())
        print(f"  placa {k}: {n} trozos del plano sin unir a masa, quitados")
    b.BuildConnectivity()
    pn.SaveBoard(str(f), b, True)
    print(f"  placa {k}: {len(D['huellas'])} huellas, {b.GetConnectivity().GetUnconnectedCount(False)} uniones sin hacer")


def dentro(V, x, y):
    """¿Está el punto dentro del polígono de vértices V? Cuenta cortes hacia la derecha."""
    U = np.roll(V, -1, 0)
    c = (V[:, 1] > y) != (U[:, 1] > y)
    return bool(((V[c, 0] + (y - V[c, 1]) / (U[c, 1] - V[c, 1]) * (U[c, 0] - V[c, 0])) > x).sum() % 2)


def quita_sueltos(b):
    """Trozos pequeños del plano que solo rozan una patilla de masa (el radio que los une está cortado a lo largo): KiCad no los da por unidos. Se pone encima una zona sin relleno."""
    n = 0
    for z in [z for z in b.Zones() if not z.GetIsRuleArea()]:
        capa = z.GetLayer()
        Q = []
        for q in (q for fp in b.GetFootprints() for q in fp.Pads() if q.GetNetname() == "GND" and q.IsOnLayer(capa)):
            c, w = q.GetPosition(), q.GetBoundingBox()                  # el eje de cada uno de sus cuatro radios, justo dentro de la corona
            e, f = w.GetWidth() // 2 - mm(.12), w.GetHeight() // 2 - mm(.12)
            g = round(e * .7071)                                        # en las redondas los radios salen en diagonal; en las de la Ra-02, rectos
            D = ((g, g), (-g, g), (g, -g), (-g, -g)) if q.GetAttribute() == pn.PAD_ATTRIB_PTH else ((e, 0), (-e, 0), (0, f), (0, -f))
            Q += [c, *(c + pn.VECTOR2I(*d) for d in D)]
        for t in b.GetTracks():
            if t.GetNetname() == "GND" and t.IsOnLayer(capa):
                Q += [t.GetStart(), t.GetEnd()]
        L = z.GetFilledPolysList(capa)
        for i in range(L.OutlineCount()):
            o = L.Outline(i)
            V = np.array([(o.CPoint(j).x, o.CPoint(j).y) for j in range(o.PointCount())], float)
            if any(dentro(V, q.x, q.y) for q in Q):
                continue
            a = pn.ZONE(b)
            a.SetIsRuleArea(True), a.SetDoNotAllowTracks(False), a.SetDoNotAllowVias(False), a.SetDoNotAllowPads(False), a.SetDoNotAllowFootprints(False), a.SetDoNotAllowZoneFills(True)
            a.SetLayer(capa), a.SetZoneName("sin plano: trozo suelto")
            p = a.Outline()
            p.NewOutline()
            for j in range(o.PointCount()):
                p.Append(o.CPoint(j))
            p.Inflate(mm(.05), pn.CORNER_STRATEGY_CHAMFER_ALL_CORNERS, mm(.01))
            b.Add(a)
            n += 1
    return n


def biblioteca(D):
    """Una huella por cada tipo y forma."""
    BIB.mkdir(exist_ok=True)
    hechas = {}
    for h in (h for k in "AB" for h in D[k]["huellas"]):
        q = (h["corona"], h["taladro"], h["caja"], [(p["dx"], p["dy"]) for p in h["pads"]])
        if h["huella"] in hechas:
            assert hechas[h["huella"]] == q, f"dos huellas distintas con el nombre {h['huella']}"
            continue
        hechas[h["huella"]] = q
        ES.FootprintSave(str(BIB), huella(h))
    (rg.PCB / "fp-lib-table").write_text('(fp_lib_table\n  (version 7)\n  (lib (name "cansat_pcb")(type "KiCad")(uri "${KIPRJMOD}/cansat_pcb.pretty")(options "")(descr "Huellas de las PCB del CanSat"))\n)\n', encoding="utf-8")
    print(f"  biblioteca: {len(hechas)} huellas")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    cuales = sys.argv[1] if len(sys.argv) > 1 else "AB"
    D = json.loads((rg.AQUI / "salida/placas.json").read_text(encoding="utf-8"))
    grosor = float(sys.argv[2]) if len(sys.argv) > 2 else D["A"]["grosor"]
    if cuales == "bib":                 # la biblioteca se escribe antes y una sola vez; las dos placas se montan a la vez
        biblioteca(D)
        sys.exit()
    for k in cuales:
        placa(k, D[k], json.loads((rg.AQUI / f"salida/pistas-{k}.json").read_text(encoding="utf-8")), grosor)
