"""Pasa el circuito y las posiciones de la v4 con PCB a una lista de huellas con sus redes: salida/placas.json.

Las posiciones salen de mecanica/render/v4-pcb/posiciones-pcb.csv: el dibujo de la PCB y el modelo mecánico no pueden separarse.
"""
import json
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
sys.path[:0] = [str(AQUI), str(RAIZ / "mecanica/render/v4-pcb")]
import variante   # noqa: E402,F401
import componentes_v4 as cp   # noqa: E402
import placas_pcb   # noqa: E402
import rutas_v4 as ru   # noqa: E402
from colocar_pcb import ANT1, U4_U, co, lee   # noqa: E402,F401
from piezas_v4 import Cotas, G, u_col, z_fila   # noqa: E402

P = Cotas()
SAL = AQUI / "salida"
MEDIR = "[PENDIENTE: medir antes de pedir]"
# tipo de patilla: (taladro, corona) en mm y de dónde sale el diámetro de la patilla
TAL = dict(R=(.8, 1.6, "Yageo 0207: patilla de 0,6 mm"), D=(.8, 1.6, "DO-35: 0,56 mm"), D41=(1.1, 1.9, "DO-41: 0,86 mm"), D15=(1.1, 1.9, "DO-15: 0,86 mm como mucho"), FB=(1.0, 1.8, "axial, patilla supuesta de 0,8 mm como mucho"),
           CP=(.8, 1.6, "radial Ø5 y Ø6,3: 0,5 mm"), C=(.8, 1.6, "cerámico de paso 5,08: 0,5 mm"), F1=(1.0, 2.0, "Bourns MF-R185: 0,51 mm"), F2=(.8, 1.7, "Bourns MF-R050: 0,51 mm"), IPAK=(1.2, 1.75, "Infineon TO-251: 0,89 x 0,61 mm como mucho"),
           TO92=(.8, 1.6, "TO-92 con las patillas abiertas a 2,54 mm: 0,5 mm"), M=(1.0, 1.7, "tira de pines de 0,64 mm de lado"), M4=(1.1, 1.8, "tira de pines de 0,64 mm de lado; las filas valen de 25,1 a 25,4 mm"), S=(0., 1.2, "Ai-Thinker Ra-02: contactos de 1 mm cada 2 mm"), W30=(.8, 1.5, "cable de 30 AWG"), W22=(1.1, 2.0, "cable de 22 AWG"))
NOTA = dict(U4="distancia entre las dos filas (25,25 mm), largo y ancho", U5="16 x 17 mm y contactos cada 2,0 mm", U7="tamaño y orden de los 10 pines")


LARGO = 2.4              # almohadillas de la Ra-02: 0,8 mm por debajo del módulo y 1,6 mm por fuera, para apoyar el soldador


def tipo(ref):
    t, v = re.match(r"[A-Z]+", ref)[0], cp.VAL.get(ref, "")
    if t == "D":
        return "D15" if v.startswith("P6KE") else "D41" if v == "1N5817" else "D"
    if t == "C":
        return "CP" if "uF" in v and v != "1 uF" else "C"
    if ref == "U4" or cp.smd(ref):
        return "S" if cp.smd(ref) else "M4"
    return {"R": "R", "FB": "FB", "F": ref, "U": "M"}.get(t) or ("IPAK" if ref in ("Q1", "Q2") else "TO92")


def nombre_huella(ref, fo):
    t, v = tipo(ref), cp.VAL.get(ref, "")
    pie = cp.formas(ref)[fo][0]
    if t in ("M", "M4", "S"):
        return dict(U2="Pololu_U3V16Fx", U3="Pololu_U3V16Fx", U4="ESP32_SBC-NodeMCU-ESP32_Joy-it", U5="Ra-02_soldada_por_los_bordes", U7="ADS1115_1x10")[ref]
    if t == "CP":
        return f"Electrolitico_{'D6.3' if v.startswith('100') else 'D5.0'}_{pie.replace(' ', '_')}"
    b = dict(R="Resistencia_0207", D="Diodo_DO-35", D41="Diodo_DO-41", D15="Diodo_DO-15", FB="Ferrita_axial", C="Ceramico_P5.08", F1="Fusible_MF-R185", F2="Fusible_MF-R050", IPAK="IPAK_TO-251", TO92="TO-92_abierto")[t]
    return f"{b}{'_1uF' if v == '1 uF' else ''}_{pie.replace(' ', '_')}"


def numero(ref, i):
    """Número de la patilla en KiCad. Las cuatro de masa de la Ra-02 llevan el mismo; las que no se usan, ninguno."""
    n = cp.pin(ref, i).split(".")[1]
    return "" if n.startswith("DIO") else n.rstrip("bcd")


def main():
    pos = lee()
    placas_pcb.SOLO_TALADROS = True          # aquí solo hacen falta las patillas y los cables: la placa aún no existe
    W, L, pines = ru.monta(P, pos)
    out = {}
    for k in "AB":
        H = []
        for ref, (kk, c, f, fo, g) in pos.items():
            if kk != k:
                continue
            t = tipo(ref)
            d, p, de = TAL[t]
            n, pp, (a, b, c0, d0), h = cp.formas(ref)[fo]
            H.append(dict(ref=ref, valor=cp.VAL.get(ref, ""), tipo=t, huella=nombre_huella(ref, fo), x=round(u_col(c, P) + 25.4, 4), y=round(P.zPl1 - z_fila(f, P), 4), giro=-90 * g % 360, taladro=d, corona=p, origen=de,
                          pads=[dict(n=cp.pin(ref, i).split(".")[1], num=numero(ref, i), dx=round(dc * G, 4), dy=round(df * G, 4), l=round((LARGO - p) / 2, 3) if t == "S" else 0., red=cp.red(cp.pin(ref, i))) for i, (dc, df) in enumerate(pp)],
                          caja=[round(v, 3) for v in (a, -d0, b, -c0)], alto=h, forma=n, nota=f"{MEDIR} {NOTA[ref]}" if ref in NOTA else ""))
        for w in L:
            for i in (0, 1):
                e = w["ext"][i]
                if e and e[0] == k:
                    t = "W22" if w["r"] > .5 else "W30"
                    d, p, de = TAL[t]
                    H.append(dict(ref=w["id"], valor=(w["b"] if i == 0 else w["a"]), tipo=t, huella="Cable_22AWG" if t == "W22" else "Cable_30AWG", x=round(u_col(e[1], P) + 25.4, 4), y=round(P.zPl1 - z_fila(e[2], P), 4), giro=0, taladro=d, corona=p, origen=de,
                                  pads=[dict(n="1", num="1", dx=0., dy=0., l=0., red=w["red"])], caja=[-p / 2, -p / 2, p / 2, p / 2], alto=0, forma="", nota=""))
        out[k] = dict(huellas=H, ancho=P.wPl, alto=round(P.zPl1 - P.zPl0, 3), grosor=P.gPl, sin_cobre=[], sin_pistas=[])
    # sin cobre, la antena del ESP32 (hasta el borde de la placa); sin pistas ni vías debajo, la Ra-02 (el plano de masa sí pasa)
    out["A"]["sin_cobre"].append(dict(que="antena del ESP32", x0=round(U4_U - 9 + 25.4, 3), x1=round(U4_U + 9 + 25.4, 3), y0=round(P.zPl1 - ANT1, 3), y1=out["A"]["alto"]))
    h = next(h for h in out["A"]["huellas"] if h["ref"] == "U5")
    assert h["giro"] == 0
    out["A"]["sin_pistas"].append(dict(que="Ra-02", x0=round(h["x"] + 1.25, 3), x1=round(h["x"] + 16.8 - 1.25, 3), y0=round(h["y"] - 1.5, 3), y1=round(h["y"] + 15.5, 3)))
    SAL.mkdir(exist_ok=True)
    (SAL / "placas.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for k in "AB":
        q = out[k]["huellas"]
        print(f"  placa {k}: {len(q)} huellas, {sum(len(h['pads']) for h in q)} agujeros, {len({p['red'] for h in q for p in h['pads'] if p['red']})} redes")
        P2 = [(h, h["x"], h["y"], h["corona"]) for h in q if h["tipo"].startswith("W")]
        print("    cables:", " ".join(f"{h['ref']}({h['x'] - 25.4:.1f};{h['y']:.2f})" for h, *_ in P2))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
