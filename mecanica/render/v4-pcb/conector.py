"""J2: el conector del generador (Molex PicoBlade de 2 polos, cable 2181130202 cortado por la mitad).

W42 (+12 V) y W43 (GND) dejan de ir de un tirón de la placa B al generador: cada uno se parte en dos mitades.
La hembra (J2H) va en el lado de la placa, que es el que da corriente, y el macho (J2M) en el del generador.
No cambia ninguna pieza impresa, ni las PCB: los cables salen de los mismos agujeros que en la v1.2.
"""
import copy

import numpy as np

SITIO = np.array([9.0, -25.75, 100.0])     # centro del conector enchufado: por fuera de la placa B, encima de U7 y debajo de los LED
GIRO = 10.0                               # grados alrededor del eje del CanSat: así sigue la curva de la funda y los hilos de la placa no se doblan tanto
LARGO = 9.0                               # enchufado, mm. Supuesto (catálogo de Misumi); [PENDIENTE: medirlo al recibirlo]
HEMBRA = (4.25, 4.25, 3.2)                # largo, ancho y alto del 51021-0200, plano de Molex SD-51021
MACHO = (8.0, 5.5, 4.2)                   # sobre del 51047-0200, con margen: los distribuidores dan 8,0 x 4,25 x 3,2 mm; [PENDIENTE: medirlo]
PASO = 1.25                               # entre los dos contactos
DENTRO = .8                               # lo que entra el cobre pelado en la carcasa
R28 = .45                                 # radio del cable de 28 AWG UL1061 con su funda; norma: de 0,5 a 1,0 mm de diámetro
MITADES = {"W42": "W42-gen", "W43": "W43-gen"}      # la mitad de la placa conserva su nombre, que es el del agujero de la PCB


def cajas():
    from piezas_v4 import caja
    x0, x1 = -LARGO / 2, LARGO / 2
    b = lambda a, c, an, al: caja(a, c, -an / 2, an / 2, -al / 2, al / 2)
    h = b(x0, x0 + HEMBRA[0], *HEMBRA[1:])
    m = b(x1 - MACHO[0], x1, *MACHO[1:]) - b(x0 - 1, x0 + HEMBRA[0] + .05, HEMBRA[1] + .1, HEMBRA[2] + .1)      # el hueco donde entra la hembra
    return [q.rotate((0, 0, GIRO)).translate(tuple(SITIO)) for q in (h, m)]


def eje():
    """Direcciones a lo largo del conector (de la hembra al macho) y a lo ancho (hacia la placa)."""
    a = np.radians(GIRO)
    return np.array([np.cos(a), np.sin(a), 0]), np.array([-np.sin(a), np.cos(a), 0])


def pon(W):
    """Añade las dos mitades y sus cuatro puntas. El contacto de dentro (el más cercano a la placa) es el de W42."""
    h, m = cajas()
    W.add("J2H", "conector", h, "J2")
    W.add("J2M", "conector", m, "J2")
    u, v = eje()
    for i, s in ((1, 1), (2, -1)):
        W.term[f"J2H.{i}"] = [(SITIO - u * (LARGO / 2 - DENTRO) + s * v * PASO / 2, -u)]
        W.term[f"J2M.{i}"] = [(SITIO + u * (LARGO / 2 - DENTRO) + s * v * PASO / 2, u)]


CURVA = {"W42": (4.0, 5.5), "W43": (5.5, 8.5)}      # lo que sale recto cada hilo de la placa y del conector, mm: W43 va por fuera de W42


def curvas(L):
    """Las dos mitades cortas, las de la placa, no se tensan: hacen una curva abierta, como un cable de verdad al que le sobra un poco."""
    F = [w for w in L if w["id"] in CURVA and w["b"].startswith("J2H")]
    t = np.linspace(0, 1, 41)[:, None]
    for w in F:
        (p, d, _), (q, e, _) = w["pun"]
        a, b = CURVA[w["id"]]
        w["pts"] = (1 - t) ** 3 * p + 3 * t * (1 - t) ** 2 * (p + d * a) + 3 * t ** 2 * (1 - t) * (q + e * b) + t ** 3 * q
        w["largo"], w["fijos"] = float(np.linalg.norm(np.diff(w["pts"], axis=0), axis=1).sum()), (2, 2)
    return F


def parte(L):
    """Cambia W42 y W43 por sus dos mitades. Se hace después del reparto: los agujeros de la PCB no se mueven."""
    import placas_pcb
    if placas_pcb.SOLO_TALADROS:          # datos_pcb.py: a la PCB le da igual que haya un conector
        return L
    out = []
    for w in L:
        if w["id"] not in MITADES:
            out.append(w)
            continue
        assert w["ext"][0] and w["b"].startswith("U10."), w["id"]
        i = {"W42": 1, "W43": 2}[w["id"]]
        for n, a, b, e in ((w["id"], w["a"], f"J2H.{i}", w["ext"][0]), (MITADES[w["id"]], f"J2M.{i}", w["b"], None)):
            q = copy.copy(w)
            q.update(id=n, a=a, b=b, r=R28, ext=[e, None])
            out.append(q)
    return out


# ------------------------------------------------------------------ comprobación: que se pueda enchufar, desenchufar y sacar
CORTE = dict(placa=22.0, generador=45.0)          # largo al que se corta cada mitad, mm
PELADO = 3.0                                      # de ese largo, lo que se pela para soldar
ENTRA = 4.3                                       # lo que hay que separar las dos mitades para que se suelten: el largo de la hembra
FUERZA = 1.8                                      # N, mínimo para separarlas tras 30 usos con 2 contactos (Molex PS-51021-009, rev. J)
CIERRE_FUERA = {"Cuerpo (funda)", "BT1", "Tapita de la celda", "Contacto +", "Tornillos de la tapita", "Tuercas de la tapita", "Tuerca de ojo +y", "Tuerca de ojo -y", "J1 puente", "Brida del paracaídas"}


def recorta(S):
    """Solo lo que hay cerca del conector: así cada prueba es rápida."""
    from mundo_v4 import Solido
    from piezas_v4 import caja
    lo, hi = np.array([-12., -36., 84.]), np.array([28., 0., 116.])
    c = caja(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])
    q = [(s, s.m ^ c) for s in S if (s.lo < hi).all() and (s.hi > lo).all() and s.nombre not in CIERRE_FUERA and s.grupo != "Paracaídas" and s.ref not in ("J2H", "J2M")]
    return [Solido(s.nombre, s.tipo, s.ref, s.mat, m, s.grupo) for s, m in q if not m.is_empty() and s.tipo not in ("cable", "conductor")]      # los cables se apartan con las pinzas


def choca(m, S, tol=.02):
    """Primera pieza que toca el sólido m, o None."""
    b = np.array(m.bounding_box())
    for s in S:
        if (s.lo < b[3:]).all() and (s.hi > b[:3]).all() and (s.m ^ m).volume() > tol:
            return s.nombre
    return None


def util(ancho, lejos, z0, r=None):
    """Dos puntas a los lados (arriba y abajo) de una carcasa, que llegan desde fuera (-v). Pinzas: planas de 1 mm; dedos: cilindros de radio r."""
    from piezas_v4 import caja, cil, une
    if r:
        return une([cil((0, -50, k * (z0 + r)), (0, lejos - r, k * (z0 + r)), r, seg=32) for k in (1, -1)] + [cil((0, lejos - r, k * (z0 + r)), (0, lejos, k * (z0 + r)), r, r * .5, seg=32) for k in (1, -1)])
    return une([caja(-ancho / 2, ancho / 2, -20, lejos, *sorted((k * z0, k * (z0 + 1.0)))) for k in (1, -1)] + [caja(-4, 4, -60, -20, -6, 6)])


VOX, ORI, FIN = .2, np.array([-12., -36., 88.]), np.array([28., 0., 114.])


def rejilla(duro):
    """Cubitos ocupados de la zona (sin cables)."""
    from PIL import Image, ImageDraw
    n = np.round((FIN - ORI) / VOX).astype(int)
    vol = np.zeros(n, bool)
    for s in duro:
        for k in range(max(0, int((s.lo[2] - ORI[2]) / VOX)), min(n[2], int((s.hi[2] - ORI[2]) / VOX) + 1)):
            pol = s.m.slice(ORI[2] + (k + .5) * VOX).to_polygons()
            if pol:
                im = Image.new("1", (int(n[0]), int(n[1])))
                d = ImageDraw.Draw(im)
                ar = [.5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]) for p in pol]
                for i in np.argsort([-abs(a) for a in ar]):
                    d.polygon([tuple(x) for x in (pol[i] - ORI[:2]) / VOX - .5], fill=1 if ar[i] > 0 else 0)
                vol[:, :, k] |= np.array(im, bool).T
    return vol


LIMITE = (8.0, 5.1, 3.9)                          # el macho más grande que sale por encima de la placa B; el de los distribuidores (8,0 x 4,25 x 3,2) pasa con holgura


def pasa(duro, medidas=LIMITE):
    """Busca un camino para sacar el macho, girándolo, desde dentro (encima de la caja de alta tensión) hasta delante de la placa B.
    Prueba cada sitio de una rejilla de 0,4 mm con el macho girado de 15 en 15 grados hacia los lados y hacia abajo, y mira si se puede
    pasar de uno a otro. Redondea en contra: si dice que pasa, pasa. Devuelve True o False."""
    from scipy.ndimage import label
    from scipy.signal import fftconvolve
    v = rejilla(duro)
    v = v[:v.shape[0] // 2 * 2, :v.shape[1] // 2 * 2, :v.shape[2] // 2 * 2]
    v = v.reshape(v.shape[0] // 2, 2, v.shape[1] // 2, 2, v.shape[2] // 2, 2).any((1, 3, 5))
    v[:, :, 0] = v[:, :, -1] = v[0] = v[-1] = True                              # no vale salirse de la zona por arriba, por abajo ni por los lados
    h = 2 * VOX
    la, an, al = medidas
    for a, b in ((an, al), (al, an)):                                          # tumbado y de canto
        g = np.stack(np.meshgrid(*[np.linspace(-x / 2, x / 2, int(np.ceil(x / .2)) + 1) for x in (a, la, b)], indexing="ij"), -1).reshape(-1, 3)
        libre = []
        for cab in np.radians(np.arange(0, 76, 15)):                          # la punta hacia abajo
            fila = []
            for gi in np.radians(np.arange(-90, 91, 15)):                     # a los lados
                c, s, C, S = np.cos(cab), np.sin(cab), np.cos(gi), np.sin(gi)
                M = np.array([[C, -S, 0], [S, C, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
                q = np.round(g @ M.T / h).astype(int)
                m = np.zeros((37, 37, 37), np.float32)
                m[tuple((q + 18).T)] = 1
                fila.append(fftconvolve(v.astype(np.float32), m, "same") < .5)
            libre.append(fila)
        et, _ = label(np.array(libre))
        k = lambda x, y, z: tuple(int(q) for q in (np.array([x, y, z]) - ORI) / h)
        zona = lambda p, q: set(np.unique(et[(slice(None), slice(None), *(slice(i, j) for i, j in zip(k(*p), k(*q))))])) - {0}
        if zona((0, -13, 99), (16, -7, 110)) & zona((3, -30, 97), (15, -24, 102)):
            return True
    return False


def prueba(duro, L, corte=CORTE, mueve=(0, 0, 0)):
    """Filas [qué, resultado, límite, bien]."""
    from piezas_v4 import caja
    u, v = eje()
    h, m = [q.translate(mueve) for q in cajas()]
    pon_ = lambda q, a=0., b=0.: q.rotate((0, 0, GIRO)).translate(tuple(SITIO + mueve + u * a + v * b))
    F = []
    ad = lambda n, val, lim, ok: F.append([n, val, lim, "sí" if ok else "NO"])
    # 1. el macho se separa a lo largo y luego sale hacia fuera
    malo = None
    for a, b in [(x, 0.) for x in np.arange(0, ENTRA + 1.01, .5)] + [(ENTRA + 1, -y) for y in np.arange(.5, 15.1, .5)]:
        malo = malo or choca(m.translate(tuple(u * a + v * b)), duro)
    ad("El macho se separa 5,3 mm y sale 15 mm hacia fuera, sin la funda", malo or "camino libre", "camino libre", not malo)
    # 2. pinzas en las dos mitades, con el conector en su sitio
    for n, q in (("el macho", pon_(util(2.0, 1.0, MACHO[2] / 2), .5)), ("la hembra y sus dos hilos", pon_(util(2.0, 1.0, HEMBRA[2] / 2), -LARGO / 2 - .2))):
        malo = choca(q, duro)
        ad(f"Unas pinzas de 2 mm cogen {n} desde fuera", malo or "caben", "caben", not malo)
    # 3. cuánto se puede sacar sin forzar las soldaduras, y si ahí caben los dedos
    por = {w["id"]: w for w in L}
    sale = 99.
    for i, k in (("W42", 1), ("W43", -1)):
        p = np.asarray(por[i]["pun"][0][0], float)
        q0 = SITIO + mueve - u * (LARGO / 2 - DENTRO) + k * v * PASO / 2
        d = [x for x in np.arange(0, 40, .1) if np.linalg.norm(q0 - v * x - p) <= corte["placa"] - PELADO]
        g = por[i + "-gen"]["pts"]
        j = int(np.argmax(g[:, 2]))                                   # el punto más alto: donde salta por encima de la placa B
        dentro = float(np.linalg.norm(np.diff(g[j:], axis=0), axis=1).sum())
        q1 = SITIO + mueve + u * (LARGO / 2 - DENTRO + ENTRA) + k * v * PASO / 2          # ya separado
        e = [x for x in np.arange(0, 60, .1) if dentro + np.linalg.norm(q1 - v * x - g[j]) <= corte["generador"] - PELADO]
        sale = min(sale, max(d, default=0), max(e, default=0))
    borde = min(-np.sqrt(31.6 ** 2 - x ** 2) for x in np.linspace(*sorted((SITIO[0] - u[0] * LARGO / 2, SITIO[0] + u[0] * LARGO / 2)), 9))
    falta = float(max(0, (SITIO + mueve)[1] + MACHO[1] / 2 - borde))
    ad("Con el cable que sobra, el conector se saca hacia fuera (mm)", round(float(sale), 1), f"al menos {falta:.1f}: pasa el borde de la tapa".replace(".", ","), sale >= falta)
    malo = choca(pon_(util(0, 0., MACHO[2] / 2, r=7.0), .5, -float(sale)), duro)
    ad("Ahí se coge con dos dedos (de 14 mm de ancho)", malo or "caben", "caben", not malo)
    return F


def fuerzas(S, L):
    from comprobar_v4 import HV, muestras
    F, J = [], np.vstack([muestras(q, 1.0) for q in cajas()])
    d, n = min((float(np.sqrt(((J[:, None] - muestras(s.m, 1.5)[None]) ** 2).sum(2).min())), s.nombre) for s in S if s.ref in HV | {"Hilo X1"} and s.mat != "pla")
    F.append([f"Distancia en línea recta del conector a la alta tensión ({n}), mm", round(d, 1), "20 de aire", "sí" if d >= 20 else "NO"])
    masa = .2e-3 + 2 * (CORTE["placa"] + CORTE["generador"]) * 1.35e-6
    f = masa * 20 * 9.81
    F.append(["Tirón del conector y de todo su cable a 20 g (N)", round(f, 3), f"{FUERZA} N: lo que aguanta el cierre tras 30 usos".replace(".", ","), "sí" if f * 5 < FUERZA else "NO"])
    for i, k in (("W42", "placa"), ("W43", "placa"), ("W42-gen", "generador"), ("W43-gen", "generador")):
        l = next(w["largo"] for w in L if w["id"] == i)
        F.append([f"{i}: largo en el modelo (mm)", round(l, 1), f"se corta a {CORTE[k]:.0f}, con {PELADO:.0f} para pelar", "sí" if l + PELADO <= CORTE[k] else "NO"])
    return F


if __name__ == "__main__":
    import sys
    from concurrent.futures import ThreadPoolExecutor
    sys.stdout.reconfigure(encoding="utf-8")
    import variante  # noqa: F401  (cambia los programas de la v4)
    import mundo_v4 as mu
    from comprobar_v4 import escribe
    P, W, L, H, pines, S = mu.carga()
    D = recorta(S)
    texto = lambda m: " x ".join(f"{x:.1f}" for x in m).replace(".", ",") + " mm"
    with ThreadPoolExecutor(2) as ex:          # al bajar las placas, el macho sale de dentro afuera por encima de la placa B
        cabe, grande = ex.map(lambda m: pasa(D, m), (LIMITE, MACHO))
    F = prueba(D, L) + [[f"Un macho de {texto(LIMITE)} sale por encima de la placa B, girándolo", "pasa" if cabe else "no pasa", "pasa", "sí" if cabe else "NO"]] + fuerzas(S, L)
    for f in F:
        print("  ", *f)
    sab = [("El conector, 5 mm más adentro: el macho no sale o las pinzas no llegan", prueba(D, L, mueve=(0, 5.0, 0))),
           ("La mitad de la placa cortada a 14 mm: no se puede sacar", prueba(D, L, corte=dict(CORTE, placa=14.0))),
           (f"Un macho de {texto(MACHO)}: demasiado grande para pasar por encima de la placa B", [["paso", "no pasa", "", "NO" if not grande else "sí"]])]
    Q = [[n, "conector", "sí" if any(f[3] == "NO" for f in R) else "NO", "; ".join(f"{f[0]}: {f[1]}" for f in R if f[3] == "NO")] for n, R in sab]
    for q in Q:
        print("  ", "DETECTADO" if q[2] == "sí" else "NO DETECTADO", *q)
    escribe("solucion-conector.csv", ["que_se_comprueba", "resultado", "limite", "bien"], F + [["Fallo a propósito. " + q[0], q[3], "se tiene que detectar", q[2]] for q in Q])
    mal = [f for f in F if f[3] == "NO"] + [q for q in Q if q[2] == "NO"]
    print("  MAL" if mal else "  BIEN: conector")
    sys.exit(bool(mal))
