"""La ranura del núcleo con lo peor de cada parte: placa de 0,9 a 1,1 mm y ranura impresa 0,2 mm más estrecha o más ancha.
También hace el STL de la prueba de carril: una rebanada de 6 mm del núcleo de verdad, con sus cuatro ranuras.

    python carril.py      escribe ../informe/solucion-pcb-carril.csv y prueba-de-carril.stl. Falla si algo toca
"""
import struct
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

import variante
from cambios import APOYO, JUEGO, RANURA, Y_OUT
from comprobar_v4 import caja, escribe, mu
from piezas_v4 import Cotas, crear

IMPRESORA = .2                    # cuánto puede salir la ranura más estrecha o más ancha: SUPUESTO, lo mide la prueba de carril
FABRICA = .10                     # tolerancia del grosor en JLCPCB: ±10 %
USB = (2.4 + 1.35, 4.0)           # del FR4 al centro del conector del ESP32, y medio alto de la clavija: supuesta de 8 mm
Z0, ALTO = 60., 6.               # de dónde sale la rebanada
STL = variante.AQUI / "prueba-de-carril.stl"


def grupos(P, S, pos):
    """Lo que va con cada placa, partido por la mitad del FR4, y todo lo demás que no es un cable (los cables son blandos)."""
    ym = (P.yIn + P.yOut) / 2
    fuera, dentro = [], []
    for s in S:
        k = pos[s.ref][0] if s.ref in pos else s.ref[-1] if s.ref.startswith("Soldaduras") else None
        if k:
            sg = 1 if k == "A" else -1
            corta = lambda a, b: mu.Solido(s.nombre, s.tipo, s.ref, s.mat, s.m ^ caja(-50, 50, *sorted((sg * a, sg * b)), 0, 130), s.grupo)
            for lista, q in ((fuera, corta(ym, 50)), (dentro, corta(0, ym))):
                if not q.m.is_empty():
                    lista.append((sg, q))
    resto = [s for s in S if s.tipo not in ("cable", "conductor", "puente", "cobre", "soldadura") and s.ref not in pos and not s.ref.startswith(("Soldaduras", "Placa ")) and s.grupo != "Paracaídas"]
    return fuera, dentro, resto


def vecinos(lista, resto, cerca=2.):
    """Parejas con las cajas a menos de 2 mm: son las únicas que pueden llegar a tocarse, porque nada se mueve más de 1 mm."""
    lo, hi = np.array([s.lo for s in resto]) - cerca, np.array([s.hi for s in resto]) + cerca
    return [(sg, a, resto[i]) for sg, a in lista for i in np.nonzero((lo < a.hi).all(1) & (hi > a.lo).all(1))[0]]


def hueco(pares, d, tope=1.):
    """Hueco más pequeño, hasta 1 mm, con las piezas de las placas corridas d mm hacia fuera."""
    def uno(p):
        sg, a, b = p
        m = a.m.translate((0, sg * d, 0))
        c = np.array(m.bounding_box())
        c = caja(*(x for i in range(3) for x in (c[i] - tope - .01, c[i + 3] + tope + .01)))
        q = b.m ^ c
        return tope if q.is_empty() else m.min_gap(q, tope)
    with ThreadPoolExecutor(8) as ex:
        R = list(ex.map(uno, pares))
    i = int(np.argmin(R))
    return R[i], *((pares[i][1].nombre, pares[i][2].nombre) if R[i] < tope else ("más de 1 mm", ""))


def casos(g, ancho):
    """Cara de fuera y cara de soldadura de una placa de grueso g en una ranura de ese ancho, apoyada fuera y apoyada dentro."""
    c = (RANURA[0] + RANURA[1]) / 2
    return (("apoyada en el labio de fuera", c + ancho / 2, c + ancho / 2 - g), ("apoyada en el labio de dentro", c - ancho / 2 + g, c - ancho / 2))


def rebanada(P):
    n = dict(crear(P))["Núcleo"] ^ caja(-50, 50, -50, 50, Z0, Z0 + ALTO)
    assert len(n.decompose()) == 1, "la rebanada no sale de una pieza"
    m = n.translate((0, 0, -Z0)).to_mesh64()
    T = np.asarray(m.vert_properties)[:, :3][np.asarray(m.tri_verts)].astype("<f4")
    N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    d = np.zeros(len(T), dtype=[("n", "<f4", 3), ("t", "<f4", (3, 3)), ("a", "<u2")])
    d["n"], d["t"] = N, T
    STL.write_bytes(b"CanSat: prueba de carril, ranura de 1,4 mm para PCB de 1,0 mm".ljust(80) + struct.pack("<I", len(T)) + d.tobytes())
    # se vuelve a leer lo escrito
    q = np.frombuffer(STL.read_bytes(), dtype=d.dtype, offset=84)["t"].astype(float)
    v = float(np.einsum("ij,ij->i", q[:, 0], np.cross(q[:, 1], q[:, 2])).sum() / 6)
    ar = {}
    for t in q:
        p = [tuple(np.round(x, 4)) for x in t]
        for a, b in zip(p, p[1:] + p[:1]):
            if a != b:
                ar[(a, b)] = ar.get((a, b), 0) + 1
    abiertas = sum(ar.get((b, a), 0) != n_ for (a, b), n_ in ar.items())
    # ancho de la ranura, medido en el propio archivo: caras planas verticales junto al borde de la placa
    e = P.wPl / 2
    y = sorted({round(float(abs(t[0, 1])), 3) for t in q if np.ptp(t[:, 1]) < 1e-4 and (np.abs(t[:, 0]) > e - 1).all() and (np.abs(t[:, 0]) < e + .3).all() and 15 < abs(t[0, 1]) < 18.5})
    return n.volume(), v, abiertas, np.ptp(q.reshape(-1, 3), 0), len(q), y


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    P, W, L, H, pines, S = mu.carga()
    pos = __import__("pickle").load((variante.SALIDA / "hilos.pkl").open("rb"))["pos"]
    G, F, mal = P.gPl, [], []
    ancho = RANURA[1] - RANURA[0]
    fuera, dentro, resto = grupos(P, S, pos)
    for g in (G * (1 - FABRICA), G, G * (1 + FABRICA)):
        for a in (ancho - IMPRESORA, ancho, ancho + IMPRESORA):
            for n, yo, yi in casos(g, a):
                m = min(yo + USB[0] - USB[1] - (P.usb[1] - P.usbA[1] / 2), P.usb[1] + P.usbA[1] / 2 - yo - USB[0] - USB[1])
                F.append([round(g, 2), round(a, 2), round(a - g, 2), n, round(yo - Y_OUT, 2), round(yi - (Y_OUT - G), 2), "", "", "", "", round(m, 2)])
    # hueco de cada mitad con todo lo demás, en cada posición distinta
    vf, vd = vecinos(fuera, resto), vecinos(dentro, resto)
    A = {d: hueco(vf, d) for d in sorted({f[4] for f in F})}
    B = {d: hueco(vd, d) for d in sorted({f[5] for f in F})}
    for f in F:
        f[6:10] = [round(A[f[4]][0], 2), " / ".join(A[f[4]][1:]), round(B[f[5]][0], 2), " / ".join(B[f[5]][1:])]
        ok = f[2] >= .1 - 1e-6 and f[6] > 0 and f[8] > 0 and (f[10] > 0 or "dentro" in f[3])
        f.append("sí" if ok else "NO")
        ok or mal.append(str(f[:4]))
        print("  ", *f)
    cab = ["grosor_de_la_placa_mm", "ranura_impresa_mm", "juego_total_mm", "posicion", "componentes_corridos_hacia_fuera_mm", "soldaduras_corridas_hacia_fuera_mm", "hueco_de_los_componentes_mm", "entre",
           "hueco_de_las_soldaduras_mm", "entre_", "margen_de_la_clavija_USB_mm", "bien"]
    escribe("solucion-carril.csv", cab, F)
    # sabotajes: una placa de 1,6 mm no debe entrar, y los componentes 1 mm más afuera deben tocar algo
    s1 = ancho - 1.6 * (1 - FABRICA)
    s2 = hueco(vf, 1.0)
    print(f"  {'DETECTADO' if s1 < .1 else 'NO DETECTADO'}  placa de 1,6 mm en esta ranura: juego de {s1:.2f} mm\n  {'DETECTADO' if s2[0] <= 0 else 'NO DETECTADO'}  componentes 1 mm más afuera: hueco de {s2[0]:.2f} mm, {s2[1]} / {s2[2]}")
    if s1 >= .1 or s2[0] > 0:
        mal.append("sabotaje no detectado")
    v0, v, ab, dim, nt, y = rebanada(P)
    print(f"  {STL.name}: {dim[0]:.1f} x {dim[1]:.1f} x {dim[2]:.1f} mm, {v:.0f} mm3 ({v * 1.24e-3:.1f} g macizo), {nt} triángulos, {ab} aristas abiertas; caras de la ranura a {y} mm del eje")
    if ab or abs(v - v0) > 1 or abs(y[-1] - y[0] - ancho) > 1e-3 or abs(ancho - G - JUEGO) > 1e-6 or abs(RANURA[1] - Y_OUT - APOYO) > 1e-6:
        mal.append("el STL no es correcto")
    print("  MAL: " + "; ".join(mal) if mal else f"  BIEN: {len(F)} casos, juego de {min(f[2] for f in F)} a {max(f[2] for f in F)} mm y 2 fallos a propósito detectados")
    sys.exit(bool(mal))
