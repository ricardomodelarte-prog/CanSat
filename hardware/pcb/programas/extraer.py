"""Saca de cada .kicad_pcb el cobre, los taladros y la serigrafía como listas de números. Se ejecuta con el Python de KiCad 10.

    python extraer.py [A|B]     escribe salida/cobre-A.json y cobre-B.json  (mm desde la esquina de arriba a la izquierda)

Lo usan comprobar_pcb.py (que mira qué se toca con qué) y el modelo mecánico (que dibuja las pistas y los agujeros de verdad).
"""
import json
import sys

import pcbnew as pn

import reglas as rg

mm = pn.ToMM
p2 = lambda v: [round(mm(v.x) - 100, 4), round(mm(v.y) - 60, 4)]


def poligonos(q):
    out = []
    for k in range(q.OutlineCount()):
        c = [q.Outline(k)] + [q.Hole(k, h) for h in range(q.HoleCount(k))]
        out.append([[p2(l.CPoint(i)) for i in range(l.PointCount())] for l in c])
    return out


def extrae(k):
    b = pn.LoadBoard(str(rg.PCB / f"cansat_{k}.kicad_pcb"))
    d = dict(pads=[], pistas=[], vias=[], zonas=[], seri=[[], []])
    for f in b.Footprints():
        for p in f.Pads():
            d["pads"].append(dict(n=f"{f.GetReference()}.{p.GetNumber()}", p=p2(p.GetPosition()), d=round(mm(p.GetSize(pn.F_Cu).x), 3), t=round(mm(p.GetDrillSize().x), 3), red=p.GetNetname()))
    for t in b.GetTracks():
        if t.Type() == pn.PCB_VIA_T:
            d["vias"].append(dict(p=p2(t.GetPosition()), d=round(mm(t.GetWidth(pn.F_Cu)), 3), t=round(mm(t.GetDrillValue()), 3), red=t.GetNetname()))
        else:
            d["pistas"].append(dict(c=int(t.GetLayer() == pn.B_Cu), a=p2(t.GetStart()), b=p2(t.GetEnd()), w=round(mm(t.GetWidth()), 3), red=t.GetNetname()))
    for z in b.Zones():
        if not z.GetIsRuleArea():
            for c in poligonos(z.GetFilledPolysList(z.GetLayer())):
                d["zonas"].append(dict(c=int(z.GetLayer() == pn.B_Cu), red=z.GetNetname(), pol=c))
    q = [*b.Drawings()] + [g for f in b.Footprints() for g in (*f.GraphicalItems(), f.Reference())]
    for i, capa in enumerate((pn.F_SilkS, pn.B_SilkS)):
        s = pn.SHAPE_POLY_SET()
        for g in q:
            if g.GetLayer() == capa and (not hasattr(g, "IsVisible") or g.IsVisible()):
                if hasattr(g, "TransformTextToPolySet"):        # las letras, trazo a trazo; con la otra función sale un rectángulo
                    g.TransformTextToPolySet(s, 0, pn.FromMM(.01), pn.ERROR_INSIDE)
                else:
                    g.TransformShapeToPolygon(s, capa, 0, pn.FromMM(.01), pn.ERROR_INSIDE)
        s.Simplify()
        d["seri"][i] = poligonos(s)
    (rg.AQUI / f"salida/cobre-{k}.json").write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"  placa {k}: {len(d['pads'])} coronas, {len(d['pistas'])} tramos, {len(d['vias'])} vías, {len(d['zonas'])} trozos de plano, {[len(s) for s in d['seri']]} trazos de serigrafía")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for k in (sys.argv[1] if len(sys.argv) > 1 else "AB"):
        extrae(k)
