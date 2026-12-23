"""Monta el CanSat pieza a pieza en el ordenador y comprueba que cada una entra por su hueco.

Cada paso desplaza una pieza (o un conjunto ya montado) por su camino, de milímetro en milímetro, y mira si
en algún punto se mete en lo que ya está puesto. Después comprueba que la punta del soldador llega a cada
soldadura que se hace con las piezas ya colocadas.

  python montaje_v4.py            escribe informe/solucion-montaje.csv y solucion-soldador.csv
  python montaje_v4.py sabotaje   tres montajes imposibles: los tres tienen que dar «NO ENTRA»
"""
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numba as nb
import numpy as np

import mundo_v4 as mu
from comprobar_v4 import escribe
from piezas_v4 import caja, hexa, une

PASO = 1.0
VMAX = .05                      # mm3: por debajo es ruido
ELECT = {"S1", "S2", "D2", "D3", "D10", "BZ1", "J1", "U9", "U8", "Tarjeta microSD"}
MESA = [f"W{i:02d}" for i in (*range(5, 32), *range(36, 42), 48)]      # cables que se sueldan en la mesa: placas y tapa


def pasos(P):
    """(nombre, piezas que se mueven, camino desde fuera hasta su sitio, explicación). El camino es una lista de desplazamientos; acaba en 0."""
    z = lambda h: [(0, 0, h), (0, 0, 0)]
    x = lambda h: [(h, 0, 0), (0, 0, 0)]
    return [
        ("CONDUCTO", None, None, ""),
        ("Base del conducto", {"Base del conducto"}, None, "Es la primera pieza: boca arriba sobre la mesa."),
        ("Anillo", {"Anillo X1"}, "anillo", "Con W46 ya soldado. Entra inclinado 15 grados: primero el lado de +y, y luego se tumba. W46 se enhebra por su canal."),
        ("Varillas de nailon", {"Varillas de nailon"}, z(45), "Desde arriba, con una gota de pegamento."),
        ("Soporte del hilo con sus tuercas", {"Soporte del hilo", "Hilo X1", "Tuercas de nailon"}, z(45), "El hilo va ya tensado en sus seis clavijas y soldado a su enchufe; las tuercas de nailon dejan ajustar la altura."),
        ("Varillas de acero con su tuerca de abajo", {"Varilla M3 +y", "Varilla M3 -y"}, z(-60), "Desde abajo. La tuerca (con fijador de roscas) queda hundida en la base."),
        ("NÚCLEO", None, None, ""),
        ("Generador con su cinta de cobre", {"Núcleo", "U10", "Cinta de cobre", "W49"}, "U10,Cinta de cobre,W49:0,0,60", "Desde arriba. El cable de -HV sale por la ranura del suelo."),
        ("R30 y R31, ya soldadas entre sí", {"R30", "R31", "HV_DIV1"}, z(70), "Desde arriba, por su canal."),
        ("R33, R34 y R35", {"R33", "R34", "R35", "HV_S1", "HV_S2", "HV_OUT"}, z(-30), "Por debajo, con el núcleo boca abajo."),
        ("W44 y el nudo HILO", {"W44", "HILO"}, z(-40), "Por debajo. Última soldadura de alta tensión antes de cerrar."),
        ("U1 (protección de la celda)", {"U1"}, x(15), "De lado, entre sus pestañas."),
        ("Contacto negativo de níquel", {"Contacto -"}, z(-15), "Por debajo, en el fondo del hueco de la celda; la cola se suelda a U1."),
        ("Separador", {"Separador"}, z(-45), "Por debajo, con un cordón de silicona neutra en la ranura."),
        ("Tapa de la caja de alta tensión", {"Tapa de la caja de alta tensión"}, z(25), "Con silicona neutra. Los tres cables del generador salen por la muesca."),
        ("BME280", {"U6", "M01", "M02"}, x(15), "De lado, con sus dos puentes ya hechos."),
        ("UNIÓN", None, None, ""),
        ("Mitad de arriba sobre la base", "NUCLEO", z(85), "Baja guiada por las dos varillas de acero. El pin de W44 entra solo en el enchufe del hilo."),
        ("Tuercas de en medio y terminales de masa", {"Terminal de masa +y", "Terminal de masa -y", "TM"}, z(85), "Aprietan el separador contra las fundas de las varillas."),
        ("TAPA Y PLACAS, EN LA MESA", None, None, ""),
        ("Tapa superior", {"Tapa superior"}, None, "Boca abajo sobre la mesa."),
        ("Tuercas de la tapita", {"TT"}, z(-15), "En sus dos huecos hexagonales, con una gota de pegamento."),
        ("GPS", {"U9"}, x(-32), "De lado, por el lado abierto de su marco. Lleva ya sus cuatro cables."),
        ("Interruptores, LED y zumbador", {"S1", "S2", "D2", "D3", "D10", "BZ1"}, z(-20), "Por debajo de la tapa."),
        ("J1", {"J1"}, z(15), "Por arriba, en su pozo."),
        ("Placa A con sus componentes", {"Placa A"}, z(-15), "Se apoya en el tope de la tapa."),
        ("Placa B con sus componentes", {"Placa B"}, z(-15), "Se apoya en el tope de la tapa. Se sueldan los cables entre placas y tapa."),
        ("microSD con su tarjeta", {"U8", "Tarjeta microSD"}, x(-40), "De lado, por las ranuras de las cuatro patas."),
        ("CIERRE", None, None, ""),
        ("Tapa y placas sobre el núcleo", "ARRIBA", z(75), "Las placas entran a la vez por los carriles. Se sueldan los cables que quedan, desde fuera."),
        ("Funda", {"Cuerpo (funda)"}, z(125), "Desde arriba, como una camisa."),
        ("Celda 18650", {"BT1"}, z(75), "Por el agujero de la tapa, con el polo negativo hacia abajo."),
        ("Tapita con el contacto positivo", {"Tapita de la celda", "Contacto +"}, z(25), "Sin tornillos y con W01 pasado por su ranura."),
        ("Tornillos de la tapita", {"TO"}, z(20), "Dos M3 x 8 avellanados."),
        ("Tuercas de ojo", {"Tuerca de ojo +y", "Tuerca de ojo -y"}, z(25), "Cierran la funda y la tapa a la vez. Después, el paracaídas."),
        ("Conector USB (solo en tierra)", {"USB"}, z(35), "Funda del conector de 10,6 x 8 mm, supuesta. Se quita antes de volar."),
        ("Tapón de armado", {"J1 puente"}, z(15), "Lo último, justo antes del vuelo."),
    ]


def piezas(S):
    """nombre -> sólidos. Las tuercas de las varillas y las de la tapita se separan por alturas."""
    D = {}
    for s in S:
        if s.nombre in ("Tornillos de la tapita", "Tuercas de la tapita"):
            D.setdefault("TO" if s.nombre[1] == "o" else "TT", []).append(s.m)
        elif s.nombre.startswith("Tuercas M3"):
            for m in s.m.decompose():
                b = m.bounding_box()
                n = "Varilla M3 " + s.nombre[-2:] if b[5] < 5 else "TM"
                D.setdefault(n, []).append(m)
        elif s.nombre == "Brida del paracaídas":
            continue
        elif s.grupo in ("Placa A", "Placa B"):
            D.setdefault(s.grupo, []).append(s.m)
        elif s.tipo in ("cable", "conductor") and s.nombre not in ("W44", "W49", "W46", "M01", "M02"):
            D.setdefault("cables " + s.nombre, []).append(s.m)
        else:
            D.setdefault(s.nombre, []).append(s.m)
    return {k: une(v) for k, v in D.items()}


def posturas(camino, P):
    """Lista de matrices 3 x 4: de fuera a dentro. La última es su sitio."""
    I = np.eye(3)
    if isinstance(camino, str):          # el anillo: baja inclinado y se tumba con el lado de +y metido en su rebaje
        out, r = [], P.rAnillo
        dentro = P.rAnillo + .43
        for a in np.r_[np.full(46, 15.), np.arange(15, -.1, -.5)]:
            t = np.radians(a)
            R = np.array([[1, 0, 0], [0, np.cos(t), np.sin(t)], [0, -np.sin(t), np.cos(t)]])      # +y abajo
            c = np.array([0, 0, P.zAnillo])
            d = np.array([0, dentro - r * np.cos(t), .55 + r * np.sin(t)])
            out.append((R, c - R @ c + d))
        y1 = dentro - r * np.cos(np.radians(15))
        for i in range(46):                      # baja recto y centrado (40 pasos) y al final se corre hacia +y (6 pasos)
            R, d = out[i]
            out[i] = (R, d + np.array([0, -y1 * min(1., (45 - i) / 5), 45. * max(0, (40 - i) / 40)]))
        return out + [(I, np.array([0, .43, .55]) * f) for f in (.75, .5, .25, 0)]
    p = [np.array(camino[-1], float)]
    for a, b in zip(camino[::-1], camino[::-1][1:]):
        a, b = np.array(a, float), np.array(b, float)
        n = max(1, int(np.ceil(np.linalg.norm(b - a) / PASO)))
        p += [a + (b - a) * i / n for i in range(1, n + 1)]
    p.insert(1, p[0] + (p[1] - p[0]) * .3)
    return [(I, d) for d in p[::-1]]


def comprueba(P, S, cambia=None, solo=None):
    D = piezas(S)
    x, y = P.usb
    D["USB"] = caja(x - 5.3, x + 5.3, y - 4, y + 4, P.zPl1 + 1.2, P.zPl1 + 26)
    lista = pasos(P)
    if cambia:
        lista = cambia(D, lista)
    puestas, bloques, tareas, bloque, titulo = [], {}, [], "", ""
    nuc = ["Núcleo", "U10", "Cinta de cobre", "W49", "R30", "R31", "HV_DIV1", "R33", "R34", "R35", "HV_S1", "HV_S2", "HV_OUT", "W44", "HILO", "Contacto -", "Separador", "Tapa de la caja de alta tensión", "U1", "U6", "M01", "M02"]
    arr = ["Tapa superior", "TT", "U9", "S1", "S2", "D2", "D3", "D10", "BZ1", "J1", "Placa A", "Placa B", "U8", "Tarjeta microSD"] + ["cables " + w for w in MESA]
    n = 0
    for nombre, que, camino, nota in lista:
        if que is None:
            titulo = nombre
            if titulo in ("CONDUCTO", "NÚCLEO", "TAPA Y PLACAS, EN LA MESA"):
                bloques[titulo] = puestas = []
            elif titulo == "UNIÓN":
                puestas = bloques["CONDUCTO"]
            else:
                puestas = bloques["CONDUCTO"]
            continue
        n += 1
        if isinstance(que, str):
            que = nuc if que == "NUCLEO" else arr
        elif isinstance(camino, str) and ":" in camino:
            q, d = camino.split(":")
            puestas.append("Núcleo")
            que, camino = q.split(","), [tuple(float(a) for a in d.split(",")), (0, 0, 0)]
        que = sorted(k for k in que if k in D)
        fijo = list(puestas)
        if nombre.startswith("microSD"):
            fijo += ["cables " + w for w in MESA if w not in ("W36", "W37", "W38", "W39", "W40", "W41")]
        if camino:
            tareas.append((n, titulo, nombre, nota, que, fijo, camino))
        else:
            tareas.append((n, titulo, nombre, nota, que, [], None))
        puestas += que
        assert all(k in D for k in que), nombre
    faltan = {k for k in D if not k.startswith("cables")} - {k for t in tareas for k in t[4]} - {"W46", "Núcleo"}
    assert not faltan, faltan

    # todas las posturas de todos los pasos van a una misma cola: así ningún hilo se queda esperando
    cola, U = [], {}
    for t in tareas:
        n, ti, nombre, nota, que, fijo, camino = t
        if camino is None or not [q for q in fijo if q not in que] or solo and solo not in nombre:
            continue
        mov, fij = une([D[q] for q in que]), une([D[q] for q in fijo if q not in que])
        ps = posturas(camino, P)
        b = mov.bounding_box()
        esq = np.array([(b[i], b[1 + j], b[2 + k]) for i in (0, 3) for j in (0, 3) for k in (0, 3)])
        pts = np.vstack([esq @ R.T + d for R, d in ps])
        lo, hi = pts.min(0) - .1, pts.max(0) + .1
        fij = fij ^ caja(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])       # lo que queda lejos del recorrido no hace falta
        mov.num_tri(), fij.num_tri()
        U[n] = (mov, fij)
        cola += [(n, i, R, d) for i, (R, d) in enumerate(ps)]

    def uno(c):
        n, i, R, d = c
        mov, fij = U[n]
        v = mov.transform(np.column_stack([R, d])) ^ fij
        return n, i, d, v.volume(), v.bounding_box()
    with ThreadPoolExecutor(12) as ex:
        res = list(ex.map(uno, cola))
    out = []
    for n, ti, nombre, nota, que, fijo, camino in tareas:
        r = [x for x in res if x[0] == n]
        fin = r[-1][3] if r else 0.                            # contacto previsto en su sitio (soldaduras)
        p = max(r, key=lambda x: x[3]) if r else None
        v = max(0., p[3] - fin) if r else 0.
        out.append([n, ti, nombre, nota, len(r), round(v, 3), (np.round(p[2], 1).tolist(), np.round(p[4], 1).tolist()) if v > VMAX else None])
    return out, D


@nb.njit(cache=True, nogil=True, fastmath=True)
def _via_libre(X, p, c, Q):
    """Primera dirección de Q por la que cabe el soldador hasta p, o -1. Punta fina: cono de 1,2 a 5 mm de diámetro
    en 14 mm, y mango de 6 mm hasta 45 mm. Los puntos a menos de 1,25 mm de c son la propia soldadura: se tocan."""
    for i in range(len(Q)):
        libre = True
        for j in range(len(X)):
            x, y, z = X[j, 0] - p[0], X[j, 1] - p[1], X[j, 2] - p[2]
            t = x * Q[i, 0] + y * Q[i, 1] + z * Q[i, 2]
            if t < .55 or t > 45.:
                continue
            r = 3.0 if t > 14. else .6 + 1.9 * (t - .55) / 13.45
            if x * x + y * y + z * z - t * t < r * r and (X[j, 0] - c[0]) ** 2 + (X[j, 1] - c[1]) ** 2 + (X[j, 2] - c[2]) ** 2 > 1.5625:
                libre = False
                break
        if libre:
            return i
    return -1


def soldaduras(P, L, D):
    """Para cada soldadura que se hace con piezas alrededor, busca una dirección por la que llegue el soldador."""
    import componentes_v4 as cp
    W = cp.Mundo()
    cp.resto(W, P)
    dirs = [np.array([np.cos(a) * np.cos(b), np.sin(a) * np.cos(b), np.sin(b)]) for b in np.radians((-75, -55, -40, -25, -10, 0, 10, 25, 40, 55, 75)) for a in np.radians(np.arange(0, 360, 15))]
    en_mesa = ["Tapa superior", "TT", "U9", "S1", "S2", "D2", "D3", "D10", "BZ1", "J1", "Placa A", "Placa B"]
    fin = [k for k in D if k not in ("Cuerpo (funda)", "BT1", "Tapita de la celda", "Contacto +", "TO", "Tuerca de ojo +y", "Tuerca de ojo -y", "J1 puente", "W46") and not k.startswith("cables")]
    def puntos(k):         # puntos repartidos por la superficie, tres por milímetro cuadrado
        m = D[k].to_mesh()
        v, f = np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts)
        a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
        ar = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
        al = np.random.default_rng(7)
        i = np.repeat(np.arange(len(f)), np.ceil(ar * 3).astype(int))
        r, t = np.sqrt(al.random(len(i)))[:, None], al.random(len(i))[:, None]
        return np.vstack([v, (1 - r) * a[i] + r * (1 - t) * b[i] + r * t * c[i]]).astype(np.float32)
    with ThreadPoolExecutor(8) as ex:
        nub = dict(zip(fin, ex.map(puntos, fin)))
    junta = lambda q: np.vstack([nub[k] for k in q])
    esc = {"mesa": junta(en_mesa), "mesa con microSD": junta(en_mesa + ["U8", "Tarjeta microSD"]), "todo montado, sin funda": junta(fin)}
    T = []
    for w in L:
        for i, e in enumerate((w["a"], w["b"])):
            otro = e.split(".")[0]
            if w["id"] in ("W48", "M01", "M02") or e in ("BT1.1", "X1.2"):       # antena y puentes del BME: antes de montar; W01 se suelda al contacto con la tapita en la mano
                continue
            ultimo = w["id"] in ("W01", "W03", "W04", "W32", "W33", "W34", "W35", "W42", "W43", "W45", "W47", "W50", "W51", "W46")
            en_placa, dentro = bool(w["ext"][i]), w["pun"][i][1][1] * (1 if w["pun"][i][0][1] > 0 else -1) < 0
            if en_placa and dentro:
                donde = "placas abiertas como un libro"
            elif not ultimo or w["id"] in ("W46", "W50", "W51") and en_placa:
                donde = "mesa con microSD" if otro == "U8" else "mesa"
            elif otro in ("U10", "R31"):
                donde = "antes de montar"
            else:
                donde = "todo montado, sin funda"
            T.append((w["id"], e, "placa " + w["ext"][i][0] if en_placa else otro, donde, np.asarray(w["pun"][i][0], float), w["pun"][i][1]))
    T.append(("W46", "empalme", "junto a la varilla de -y", "todo montado, sin funda", np.array([P.xW46, -P.rv, P.zSep1 + 3.]), np.array([.3, -1., .2])))

    def uno(t):
        w, e, en, donde, p, d = t
        if donde in ("antes de montar", "placas abiertas como un libro"):
            return [w, e, en, donde, "sí", ""]
        Q = np.array(sorted(dirs, key=lambda q: -float(q @ d)))
        i = _via_libre(esc[donde], p + d * .3, p + d * .2, Q)
        if i >= 0:
            return [w, e, en, donde, "sí", " ".join(f"{x:.1f}" for x in Q[i])]
        return [w, e, en, donde, "NO", ""]
    with ThreadPoolExecutor(8) as ex:
        return list(ex.map(uno, T))


def sabotaje(P, S):
    def recto(D, l):
        return [(n, q, [(0, 0, 45), (0, 0, 0)] if n == "Anillo" else c, x) for n, q, c, x in l]

    def tuercas(D, l):
        D["TX"] = une([hexa(0, y, P.afT, P.zTapa0 - P.hT, P.zTapa0, 30) for y in (P.rv, -P.rv)])
        i = [n for n, *_ in l].index("Tuercas de en medio y terminales de masa")
        return l[:i + 1] + [("Tuercas de más, debajo de la tapa", {"TX"}, [(0, 0, 20), (0, 0, 0)], "")] + l[i + 1:]

    def cruzada(D, l):
        i = [n for n, *_ in l].index("Celda 18650")
        return l[:i] + [l[i + 1], l[i]] + l[i + 2:]
    out = []
    for n, f, solo in (("Meter el anillo recto, sin inclinarlo", recto, "Anillo"), ("Poner dos tuercas debajo de la tapa antes de bajar las placas", tuercas, "Tapa y placas sobre"), ("Cerrar la tapita antes de meter la celda", cruzada, "Celda 18650")):
        r = next(r for r in comprueba(P, S, f, solo)[0] if solo in r[2])
        out.append([n, "montaje", "sí" if r[5] > VMAX else "NO", f"roza {r[5]:.1f} mm3"])
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    t = time.time()
    P, W, L, H, pines, S = mu.carga()
    print(f"  modelo listo en {time.time() - t:.0f} s", flush=True)
    if "sabotaje" in sys.argv:
        R = sabotaje(P, S)
        for r in R:
            print("   ", "DETECTADO" if r[2] == "sí" else "NO DETECTADO", *r)
        escribe("solucion-sabotaje-montaje.csv", ["fallo_metido_a_proposito", "comprobacion", "detectado", "que_dice"], R)
        print(f"  {time.time() - t:.0f} s")
        sys.exit(any(r[2] != "sí" for r in R))
    R, D = comprueba(P, S)
    mal = [r for r in R if r[5] > VMAX]
    for r in R:
        print(f"  {r[0]:2d} {r[1][:12]:12s} {r[2]:45s} {r[4]:3d} posiciones  {'ENTRA' if r[5] <= VMAX else 'NO ENTRA'} {r[5]:.2f} {r[6] if r[5] > VMAX else ''}")
    print(f"  {time.time() - t:.0f} s", flush=True)
    F = soldaduras(P, L, D)
    no = [f for f in F if f[4] == "NO"]
    print(f"  soldador: {len(F)} soldaduras, {len(no)} sin acceso; {time.time() - t:.0f} s")
    for f in no:
        print("    no llega:", *f)
    escribe("solucion-montaje.csv", ["paso", "bloque", "pieza", "como", "posiciones_comprobadas", "volumen_que_roza_mm3", "resultado"], [[*r[:5], r[5], "entra" if r[5] <= VMAX else "NO ENTRA"] for r in R])
    escribe("solucion-soldador.csv", ["cable", "extremo", "donde_se_suelda", "cuando", "llega_el_soldador", "direccion"], F)
    sys.exit(bool(mal or no))
