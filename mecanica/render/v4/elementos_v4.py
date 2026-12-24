"""Elementos finitos con cubitos: calcula la tensión de cada pieza impresa a 20 g y con 50 N.

La pieza se parte en cubos de medio milímetro (o algo más), se le ponen los apoyos y las fuerzas de lo que
lleva encima y se resuelve K·u = F. La tensión se promedia en cubos de unos 1,5 mm: en una esquina viva la
cuenta exacta sale infinita y no significa nada.

  python elementos_v4.py            todas las piezas y casos (escribe informe/solucion-tensiones.csv; falla si algún factor baja de 4)
  python elementos_v4.py --prueba   una viga y una placa con solución conocida, para fiarnos del programa
"""
import math
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numba as nb
import numpy as np
import scipy.sparse as sp
from PIL import Image, ImageDraw

from piezas_v4 import cilz

E, NU = 3000., .35               # PLA macizo, MPa (supuesto habitual)
PLANO, CAPAS, CORTE = 45., 14., 10.      # límites de mecanica/resistencia.md, MPa


def voxeles(m, h):
    """Cubos llenos de la pieza y esquina de la rejilla."""
    b = m.bounding_box()
    o = np.array(b[:3]) - .001
    n = np.maximum(1, np.round((np.array(b[3:]) - o) / h - .05).astype(int)) + (0, 0, 0)
    n = n + 1
    vol = np.zeros(n, bool)

    def corte(k):
        z = o[2] + (k + .5) * h
        if z >= b[5]:
            return
        pol = m.slice(z).to_polygons()
        if not pol:
            return
        im = Image.new("L", (int(n[0]) * 4, int(n[1]) * 4))
        d = ImageDraw.Draw(im)
        ar = [.5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]) for p in pol]
        for i in np.argsort([-abs(a) for a in ar]):
            d.polygon([tuple(x) for x in (pol[i] - o[:2]) / h * 4 - .5], fill=1 if ar[i] > 0 else 0)
        a = np.asarray(im).T.reshape(n[0], 4, n[1], 4).mean((1, 3))
        vol[:, :, k] = a >= .5
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(corte, range(n[2])))
    return vol, o


def rigidez():
    """Matriz de un cubo de lado 1 y las B en sus ocho puntos de Gauss."""
    D = np.zeros((6, 6))
    la, mu = E * NU / ((1 + NU) * (1 - 2 * NU)), E / (2 * (1 + NU))
    D[:3, :3] = la
    D[range(3), range(3)] += 2 * mu
    D[range(3, 6), range(3, 6)] = mu
    X = np.array([(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)])
    K, Bs = np.zeros((24, 24)), []
    g = .5 / math.sqrt(3)
    # deformación de corte asumida (evita que las placas finas salgan demasiado rígidas): la distorsión se toma en el centro del cubo
    def deriv(q):
        d = np.zeros((8, 3))
        for a, x in enumerate(X):
            f = [q[e] if x[e] else 1 - q[e] for e in range(3)]
            s = [1 if x[e] else -1 for e in range(3)]
            d[a] = s[0] * f[1] * f[2], f[0] * s[1] * f[2], f[0] * f[1] * s[2]
        return d
    c = deriv((.5, .5, .5))
    for q in ((.5 + a * g, .5 + b * g, .5 + e * g) for a in (-1, 1) for b in (-1, 1) for e in (-1, 1)):
        d = deriv(q)
        B = np.zeros((6, 24))
        for a in range(8):
            B[0, 3 * a], B[1, 3 * a + 1], B[2, 3 * a + 2] = d[a]
            m = .85 * c[a] + .15 * d[a]
            B[3, 3 * a + 1], B[3, 3 * a + 2] = m[2], m[1]          # yz
            B[4, 3 * a], B[4, 3 * a + 2] = m[2], m[0]              # xz
            B[5, 3 * a], B[5, 3 * a + 1] = m[1], m[0]              # xy
        K += B.T @ D @ B / 8
        Bs.append(D @ B)
    return K, np.array(Bs)


@nb.njit(cache=True)
def _bloques(el, K, vec27, n):
    """Suma las matrices de los cubos en bloques de 3 x 3, un bloque por pareja de nudos vecinos."""
    out = np.zeros((n, 27, 3, 3))
    of = np.array([(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)])
    for e in range(len(el)):
        for a in range(8):
            i = el[e, a]
            for b in range(8):
                q = ((of[b, 0] - of[a, 0] + 1) * 3 + of[b, 1] - of[a, 1] + 1) * 3 + of[b, 2] - of[a, 2] + 1
                vec27[i, q] = el[e, b]
                for r in range(3):
                    for s in range(3):
                        out[i, q, r, s] += K[3 * a + r, 3 * b + s]
    return out


@nb.njit(cache=True, nogil=True, parallel=True, fastmath=True)
def _por(ptr, ind, dat, x):
    out = np.empty(len(x))
    for i in nb.prange(len(ptr) - 1):
        a = b = c = 0.
        for q in range(ptr[i], ptr[i + 1]):
            j = 3 * ind[q]
            x0, x1, x2, m = x[j], x[j + 1], x[j + 2], dat[q]
            a += m[0, 0] * x0 + m[0, 1] * x1 + m[0, 2] * x2
            b += m[1, 0] * x0 + m[1, 1] * x1 + m[1, 2] * x2
            c += m[2, 0] * x0 + m[2, 1] * x1 + m[2, 2] * x2
        out[3 * i], out[3 * i + 1], out[3 * i + 2] = a, b, c
    return out


def resuelve(vol, h, fijo, Fs, tol=2e-5):
    """fijo: nudos x 3; Fs: lista de cargas (cada una, nudos x 3). Devuelve una solución por carga."""
    import pyamg
    K, Bs = rigidez()
    n = np.array(vol.shape)
    idn = -np.ones(n + 1, np.int64)
    c = np.argwhere(vol)
    of = np.array([(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)])
    for q in of:
        idn[tuple((c + q).T)] = 0
    nud = np.argwhere(idn == 0)
    N = len(nud)
    idn[tuple(nud.T)] = np.arange(N)
    el = np.stack([idn[tuple((c + q).T)] for q in of], 1)
    v27 = -np.ones((N, 27), np.int64)
    B = _bloques(el, K * h, v27, N)
    fi = fijo[tuple(nud.T)]
    libre = ~fi
    B *= libre[:, None, :, None]
    ok = v27 >= 0
    B *= np.where(ok[:, :, None], libre[np.maximum(v27, 0)], True)[:, :, None, :]
    B[:, 13][:, range(3), range(3)] += fi * K[0, 0] * h
    ptr = np.r_[0, np.cumsum(ok.sum(1))]
    ii, qq = np.nonzero(ok)
    A = sp.bsr_matrix((B[ii, qq], v27[ii, qq].astype(np.int32), ptr.astype(np.int32)), (3 * N, 3 * N))
    A.sort_indices()
    # los seis movimientos de sólido rígido ayudan al método multimalla
    x, y, z = ((nud - nud.mean(0)) / n.max()).T
    M = np.zeros((N, 3, 6))
    M[:, 0, 0] = M[:, 1, 1] = M[:, 2, 2] = 1
    M[:, 0, 4], M[:, 0, 5], M[:, 1, 3], M[:, 1, 5], M[:, 2, 3], M[:, 2, 4] = z, -y, -z, x, y, -x
    M *= libre[:, :, None]
    ml = pyamg.smoothed_aggregation_solver(A, M.reshape(3 * N, 6), strength=("symmetric", dict(theta=0.)), max_coarse=300, presmoother=None, postsmoother=None)
    for l in ml.levels[1:-1]:
        pyamg.relaxation.smoothing.change_smoothers(ml, ("chebyshev", dict(degree=3)), ("chebyshev", dict(degree=3)))
        break
    fino = ml.levels[0]
    grueso = pyamg.multilevel.MultilevelSolver(ml.levels[1:], coarse_solver="splu").aspreconditioner(cycle="V")
    ap, aj, ad = A.indptr, A.indices, np.ascontiguousarray(A.data)
    por = lambda v: _por(ap, aj, ad, v)
    dg = 1 / A.diagonal()
    v = np.random.default_rng(1).random(3 * N)
    for _ in range(12):
        v = dg * por(v)
        la = np.linalg.norm(v)
        v /= la
    la *= 1.08
    th, de = .5 * (la + la / 12), .5 * (la - la / 12)

    def suaviza(x, r):
        """Tres pasos de Chebyshev: borra el error que cambia de cubo a cubo."""
        si = th / de
        ro = 1 / si
        d = dg * r / th
        for q in range(3):
            x = x + d
            if q == 2:
                return x
            r = r - por(d)
            rn = 1 / (2 * si - ro)
            d = rn * ro * d + 2 * rn / de * dg * r
            ro = rn

    def pre(r):
        x = suaviza(np.zeros_like(r), r)
        x = x + fino.P @ grueso.matvec(fino.R @ (r - por(x)))
        return suaviza(x, r - por(x))
    sal = []
    for F in Fs:
        r = np.where(fi, 0, F[tuple(nud.T)]).ravel()
        u, z = np.zeros(3 * N), pre(r)
        p, rz, n0 = z, r @ z, np.linalg.norm(r)
        for it in range(300):
            q = por(p)
            al = rz / (p @ q)
            u, r = u + al * p, r - al * q
            if np.linalg.norm(r) < tol * n0:
                break
            z = pre(r)
            rn = r @ z
            p, rz = z + rn / rz * p, rn
        else:
            raise RuntimeError("no converge")
        res, u = [n0] * (it + 1) + [np.linalg.norm(r)], u.reshape(-1, 3)
        sg = np.einsum("gij,ej->egi", Bs, u[el].reshape(len(el), 24)) / h
        rea = np.zeros((N, 3))                    # fuerza de los apoyos: K·u menos la carga
        fe = np.einsum("ab,eb->ea", K * h, u[el].reshape(len(el), 24)).reshape(len(el), 8, 3)
        for a in range(8):
            for e in range(3):
                rea[:, e] += np.bincount(el[:, a], fe[:, a, e], N)
        rea -= F[tuple(nud.T)]
        sal.append(dict(u=u, nud=nud, el=c, sg=sg, it=len(res), res=float(res[-1] / res[0]), rea=rea))
    return sal


def peor(sol, vol, h, media=1.5, fuera=None):
    """Tensiones mayores tras promediar en cubos de `media` mm: en el plano de las capas, entre capas (tirón) y cortante entre capas."""
    s = sol["sg"]
    c = sol["el"]
    k = max(1, int(round(media / h)))
    # el promedio respeta la flexión: se promedia cada cara (máximo de los ocho puntos por cubo) solo en el plano de las capas y a lo largo
    sx, sy, sz, yz, xz, xy = [s[:, :, i] for i in range(6)]
    pl = (sx + sy) / 2 + np.sqrt(((sx - sy) / 2) ** 2 + xy ** 2)
    pm = np.abs((sx + sy) / 2) + np.sqrt(((sx - sy) / 2) ** 2 + xy ** 2)
    ca, co = sz, np.hypot(yz, xz)
    out = []
    from scipy.ndimage import uniform_filter
    lle = uniform_filter(vol.astype(np.float32), k, mode="constant")
    for v, lim, n in ((pm, PLANO, "en el plano de las capas"), (ca, CAPAS, "despegue entre capas"), (co, CORTE, "cortante entre capas")):
        g = np.zeros(vol.shape, np.float32)
        g[tuple(c.T)] = np.maximum(v.max(1), 0)
        m = np.where(vol, uniform_filter(g, k, mode="constant") / np.maximum(lle, 1e-6), 0)
        if fuera is not None:
            m = np.where(fuera, 0, m)
        i = np.unravel_index(np.argmax(m), m.shape)
        out.append((n, float(m[i]), lim, i, float(g.max())))
    return out


def prueba():
    """Voladizo de 40 x 10 x 3 mm con 5 N en la punta: sigma = 6FL/(b t^2) = 13,3 MPa en el empotramiento; flecha = 4FL^3/(E b t^3)."""
    h = .5
    vol = np.ones((80, 20, 6), bool)
    fijo, F = np.zeros((81, 21, 7, 3), bool), np.zeros((81, 21, 7, 3))
    fijo[0] = True
    F[80, :, :, 2] = -5 / (21 * 7)
    t = time.time()
    s = resuelve(vol, h, fijo, [F])[0]
    fl = -s["u"][s["nud"][:, 0] == 80, 2].mean()
    x = 20                                           # a 10 mm del empotramiento: M = 5 x 30
    m = s["sg"][s["el"][:, 0] == x][:, :, 0].max()
    teo = 5 * (40 - (x + .5) * h) * 6 / (10 * 9) * (1 - 2 * (.5 - .5 / math.sqrt(3)) * h / 3)
    print(f"  voladizo: flecha {fl:.3f} mm (teoría {4*5*40**3/(E*10*27):.3f}); tensión a 10 mm {m:.2f} MPa (teoría {teo:.2f}); {s['it']} vueltas, {time.time()-t:.1f} s")
    return abs(fl / (4 * 5 * 40**3 / (E * 270)) - 1) < .06 and abs(m / teo - 1) < .06


# ------------------------------------------------------------------ casos de carga
G20 = 20 * 9.81e-3               # newton por gramo a 20 g
RHO = 1.24e-3                    # g/mm3
MASA = dict(celda=48., generador=44., cadena=3.5, placa=36., gps=7., sd=5., u1=2., bme=3., tapa_piezas=11., cables=3.)      # valores altos de masa.csv


class Caso:
    """Una pieza en cubitos con sus apoyos y fuerzas."""

    def __init__(s, m, h):
        s.h = h
        s.vol, s.o = voxeles(m, h)
        s.n = np.array(s.vol.shape) + 1
        s.c = [s.o[i] + (np.arange(s.vol.shape[i]) + .5) * h for i in range(3)]
        s.fijo = np.zeros((*s.n, 3), bool)
        s.F, s.casos = [], []

    def nuevo(s, nombre):
        s.casos.append(nombre)
        s.F.append(np.zeros((*s.n, 3)))

    def zona(s, x=(-99, 99), y=(-99, 99), z=(-99, 199), f=None):
        X, Y, Z = np.meshgrid(*s.c, indexing="ij", sparse=True)
        q = s.vol & (X > x[0]) & (X < x[1]) & (Y > y[0]) & (Y < y[1]) & (Z > z[0]) & (Z < z[1])
        return q & f(X, Y, Z) if f else q

    def cara(s, q, eje, signo):
        """Cubos de la zona q cuya cara hacia signo·eje está al aire."""
        v = np.pad(s.vol, 1)
        return q & ~np.roll(v, -signo, eje)[1:-1, 1:-1, 1:-1]

    def _nudos(s, q, eje, signo, peso):
        out = np.zeros(s.n)
        c = np.argwhere(q)
        for a in (0, 1):
            for b in (0, 1):
                d = np.insert([a, b], eje, 1 if signo > 0 else 0)
                np.add.at(out, tuple((c + d).T), peso / 4)
        return out

    def empuja(s, fuerza, eje, signo, q):
        """Reparte `fuerza` (N, hacia signo·eje) en las caras de q que miran hacia quien empuja."""
        q = s.cara(q, eje, -signo)
        assert q.sum() > 3, "no hay nada donde empujar"
        s.F[-1][..., eje] += s._nudos(q, eje, -signo, signo * fuerza / q.sum())

    def peso(s, eje, signo):
        w = np.zeros(s.n)
        c = np.argwhere(s.vol)
        for d in np.ndindex(2, 2, 2):
            np.add.at(w, tuple((c + d).T), s.h**3 * RHO * G20 / 8)
        s.F[-1][..., eje] += signo * w

    def apoya(s, q, eje, signo, ejes=None):
        """Apoyo: las caras de q que miran a signo·eje no se mueven en esos ejes."""
        k = s._nudos(s.cara(q, eje, signo), eje, signo, 1.) > 0
        for e in ejes or (eje,):
            s.fijo[..., e] |= k

    def calcula(s, pieza):
        """Se salta 1 mm alrededor de cada apoyo: ahí el apriete de la tuerca comprime las capas y se comprueba aparte, a mano, en resistencia_v4.py."""
        from scipy.ndimage import distance_transform_edt
        q = np.zeros(s.vol.shape, bool)
        k = s.fijo.any(3)
        for d in np.ndindex(2, 2, 2):
            q |= k[d[0]:k.shape[0] - 1 + d[0], d[1]:k.shape[1] - 1 + d[1], d[2]:k.shape[2] - 1 + d[2]]
        fuera = distance_transform_edt(~q) * s.h <= 1.0
        out = []
        for n, F, r in zip(s.casos, s.F, resuelve(s.vol, s.h, s.fijo, s.F)):
            fl = np.linalg.norm(r["u"], axis=1).max()
            for t, v, lim, i, mx in peor(r, s.vol, s.h, fuera=fuera):
                out.append([pieza, n, t, round(v, 2), lim, round(lim / max(v, .01), 1), *[round(float(s.c[e][i[e]]), 1) for e in range(3)], round(float(fl), 3)])
        return out


def base(L, P):
    """Base y separador juntos, colgados de las dos tuercas de abajo: es lo que pasa en el tirón del paracaídas y a 20 g de pie."""
    c = Caso(L["Base del conducto"] + L["Separador"], .75)
    var = lambda r: (lambda X, Y, Z: np.minimum(np.hypot(X, Y - P.rv), np.hypot(X, Y + P.rv)) < r)
    c.apoya(c.zona(z=(2, 4.2), f=var(P.afT / 1.8)), 2, -1, (0, 1, 2))
    g = G20
    nuc = RHO * L["Núcleo"].volume() + RHO * L["Tapa de la caja de alta tensión"].volume()
    c.nuevo("20 g, de pie: todo cuelga de las dos tuercas")
    c.peso(2, -1)
    cel = lambda X, Y, Z: np.hypot(X - P.cx, Y) < 9
    c.empuja(MASA["celda"] * g, 2, -1, c.zona(z=(42, 44), f=cel))
    pie = c.zona(z=(41, 44), f=lambda X, Y, Z: ((X < P.xBox1) & (np.abs(Y) < P.yBox)) | ((np.abs(X) > 25) & (np.abs(Y) > 13.5)))
    c.empuja((nuc + MASA["generador"] + MASA["cadena"] + MASA["sd"]) * g, 2, -1, pie)
    c.empuja(2 * MASA["placa"] * g, 2, -1, c.zona(z=(42, 44), f=lambda X, Y, Z: (np.abs(np.abs(Y) - 16.85) < .75) & (np.abs(X) < 25.4)))
    c.empuja(RHO * L["Cuerpo (funda)"].volume() * g, 2, -1, c.zona(z=(1, 2.5), f=lambda X, Y, Z: np.hypot(X, Y) > P.Ri))
    return c.calcula("Base y separador")


def separador_inv(L, P):
    """Boca abajo, el núcleo cuelga del separador (pegado con silicona) y el separador, de las dos tuercas de en medio."""
    c = Caso(L["Separador"], .6)
    var = lambda r: (lambda X, Y, Z: np.minimum(np.hypot(X, Y - P.rv), np.hypot(X, Y + P.rv)) < r)
    c.apoya(c.zona(z=(42, 44), f=var(2.75)), 2, 1, (0, 1, 2))
    c.nuevo("20 g, boca abajo: el núcleo tira del separador")
    c.peso(2, 1)
    m = RHO * (L["Núcleo"].volume() + L["Tapa de la caja de alta tensión"].volume()) + sum(MASA[k] for k in ("generador", "cadena", "u1", "bme", "cables"))
    q = c.zona(z=(41.4, 42.2), f=lambda X, Y, Z: (X < P.xBox1) & (np.abs(Y) < P.yBox) & ((X > P.xCam1) | (np.abs(Y) > P.yCam) | (X < -28.4)))
    q = c.cara(q, 2, 1)
    c.F[-1][..., 2] += c._nudos(q, 2, 1, m * G20 / q.sum())
    print(f"    junta de silicona: {q.sum() * c.h**2:.0f} mm2, {m * G20:.1f} N, {m * G20 / (q.sum() * c.h**2):.3f} MPa")
    return c.calcula("Separador")


def tapa(L, P):
    """La tapa y la funda juntas: boca abajo, la tapa empuja las orejas y el labio, y todo cuelga de las dos tuercas de ojo."""
    ra = (0, 0, 1)
    c = Caso((L["Tapa superior"] ^ (cilz(0, 0, 31.0, P.zTapa0, 130) + cilz(0, 0, 30.6, 0, 112))) + L["Cuerpo (funda)"].trim_by_plane(ra, 92.), .6)
    c.apoya(c.zona(z=(114, 116), f=lambda X, Y, Z: np.hypot(X, np.abs(Y) - P.rv) < 3.75), 2, 1, (0, 1, 2))
    g = G20
    c.nuevo("20 g, boca abajo: placas, celda, GPS y tapa")
    c.peso(2, 1)
    c.empuja(2 * MASA["placa"] * g, 2, 1, c.zona(z=(104, 106), f=lambda X, Y, Z: (np.abs(Y) > 16) & (np.abs(Y) < 18.9)))
    c.empuja(MASA["sd"] * g, 2, 1, c.zona(z=(98, 99.8), f=lambda X, Y, Z: np.abs(Y) < P.sd[3] / 2 + .2))
    c.empuja((MASA["celda"] + RHO * L["Tapita de la celda"].volume()) * g, 2, 1, c.zona(z=(110, 111.6), f=lambda X, Y, Z: np.min([np.hypot(X - a, Y - b) for a, b in P.tor], 0) < 3.6))
    c.empuja((MASA["gps"] + MASA["tapa_piezas"]) * g, 2, 1, c.zona(z=(110.5, 112.5)))
    c.empuja((RHO * L["Cuerpo (funda)"].volume() - 7) * g, 2, 1, c.zona(z=(92, 93), f=lambda X, Y, Z: np.hypot(X, Y) > P.Ri))
    return c.calcula("Tapa superior y funda")


def nucleo(L, P):
    c = Caso(L["Núcleo"], .75)
    g = G20
    # apoyos: el fondo encajado en el separador y los cuatro carriles contra la funda
    c.apoya(c.zona(z=(41, 44)), 2, -1, (0, 1, 2))
    lados = dict(x=(0, 26.0, P.xBox1), y=(1, 0, 0))
    for nombre, eje, sg in (("20 g de lado, hacia la batería (+x)", 0, 1), ("20 g de lado, hacia la caja (-x)", 0, -1), ("20 g de lado, hacia la placa A (+y)", 1, 1)):
        c.nuevo(nombre)
        c.peso(eje, sg)
        c.empuja(MASA["celda"] * g, eje, sg, c.zona(z=(43.5, 107), f=lambda X, Y, Z: np.abs(np.hypot(X - P.cx, Y) - 10) < 1.0))
        if eje == 0:
            c.empuja(MASA["generador"] * g, 0, sg, c.zona(x=(P.xCam0 - 1, P.xCam1 + 1), y=(-10.8, 10.8), z=(P.zGen0, P.zGen1)))
            for s_ in (1, -1):
                c.empuja(MASA["placa"] * g, 0, sg, c.zona(y=sorted((s_ * P.yIn, s_ * P.yOut)), f=lambda X, Y, Z: (sg * X > 25)))
        else:
            c.empuja(MASA["generador"] * g, 1, sg, c.zona(x=(P.xCam0, P.xCam1), y=(-11.6, 11.6), z=(P.zGen0, P.zGen1)))
            c.empuja(MASA["placa"] * g, 1, sg, c.zona(y=(P.yOut, P.yOut + 1), f=lambda X, Y, Z: np.abs(X) > 24))
            c.empuja(MASA["placa"] * g, 1, sg, c.zona(y=(-P.yIn, -P.yIn + 1), f=lambda X, Y, Z: np.abs(X) > 24))
    # la funda sujeta los carriles: se fija el borde de fuera (r > 31) en las dos direcciones del plano
    X, Y, Z = np.meshgrid(*[c.o[i] + np.arange(c.n[i]) * c.h for i in range(3)], indexing="ij", sparse=True)
    fuera = (np.hypot(X, Y) > P.Resq - .5) & (Z > 44)
    c.fijo[..., 0] |= fuera
    c.fijo[..., 1] |= fuera
    return c.calcula("Núcleo")


def nucleo_pie(L, P):
    c = Caso(L["Núcleo"], .75)
    g = G20
    c.apoya(c.zona(z=(41, 44)), 2, -1, (0, 1, 2))
    c.nuevo("20 g, de pie: carga hacia abajo")
    c.peso(2, -1)
    c.empuja((MASA["generador"]) * g, 2, -1, c.zona(x=(P.xCam0, P.xCam1), y=(-10.8, 10.8), z=(P.zGen0 - 1, P.zGen0 + .1)))
    return c.calcula("Núcleo")


CASOS = dict(base=base, separador_inv=separador_inv, tapa=tapa, nucleo=nucleo, nucleo_pie=nucleo_pie)


def _uno(n):
    import piezas_v4 as pz
    P = pz.Cotas()
    t = time.time()
    return CASOS[n](dict(pz.crear(P)), P), round(time.time() - t)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--prueba" in sys.argv:
        ok = prueba()
        print("  bien" if ok else "  MAL")
        sys.exit(not ok)
    from concurrent.futures import ProcessPoolExecutor

    from comprobar_v4 import escribe
    if not prueba():          # además deja compilado el programa antes de repartir el trabajo
        sys.exit("la viga de prueba no sale: no me fío del programa")
    cuales = [a for a in sys.argv[1:] if a in CASOS] or list(CASOS)
    todo = []
    with ProcessPoolExecutor(3) as ex:
        for n, (R, t) in zip(cuales, ex.map(_uno, cuales)):
            print(f"  {n}: {t} s", flush=True)
            for r in R:
                print("   ", *r, "" if r[5] >= 4 else "<<< NO LLEGA A 4", flush=True)
            todo += R
    if len(cuales) == len(CASOS):
        escribe("solucion-tensiones.csv", ["pieza", "caso", "tipo_de_tension", "tension_MPa", "limite_MPa", "factor_de_seguridad", "x", "y", "z", "flecha_maxima_mm"], todo)
    sys.exit(any(r[5] < 4 for r in todo))
