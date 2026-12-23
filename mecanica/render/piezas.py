"""Las 14 piezas impresas, traducidas de ../cansat_piezas.fs a sólidos (manifold3d).

Los números NO están copiados aquí: se leen del mapa DEFECTOS del .fs, y los nombres y
volúmenes de referencia, de la tabla de ../README.md. Si cambian allí, cambian aquí.
Ejes como en el .fs: z hacia arriba desde la cara inferior; milímetros.
"""
import math
import re
from pathlib import Path
from types import SimpleNamespace

import manifold3d as m3
import numpy as np

AQUI = Path(__file__).resolve().parent
FS = AQUI.parent / "cansat_piezas.fs"
LEEME = AQUI.parent / "README.md"
SEG = 192  # lados de los cilindros
M = m3.Manifold


def leer_parametros(cambios=None):
    txt = FS.read_text(encoding="utf-8")
    bloque = txt.split("const DEFECTOS = {")[1].split("};")[0]
    d = {}
    for clave, v in re.findall(r'"(\w+)"\s*:\s*([^,\n]+)', bloque):
        v = re.sub(r"\*\s*(millimeter|degree)", "", v).strip()
        d[clave] = {"true": True, "false": False}.get(v)
        if d[clave] is None:
            d[clave] = float(v)
    d.update(cambios or {})
    return SimpleNamespace(**d)


def leer_tabla():
    """[(nombre corto, volumen cm3)] de la tabla del README, en orden, y el total."""
    filas, total = [], None
    sec = LEEME.read_text(encoding="utf-8").split("## Piezas, volumen y masa")[1].split("\n## ")[0]
    for linea in sec.splitlines():
        c = [x.strip().strip("*") for x in linea.strip().strip("|").split("|")]
        if len(c) < 3:
            continue
        nums = [x for x in c[1:] if re.fullmatch(r"\d+,\d+", x)]
        if not nums:
            continue
        v = float(nums[0].replace(",", "."))
        if c[0].lower().startswith("total"):
            total = v
        else:
            filas.append((re.sub(r"\s*\(.*\)$", "", c[0]), v))
    return filas, total


# ---------------------------------------------------------------- utilidades
def caja(x0, x1, y0, y1, z0, z1):
    a = (min(x0, x1), min(y0, y1), min(z0, z1))
    b = (max(x0, x1), max(y0, y1), max(z0, z1))
    return M.cube(tuple(q - p for p, q in zip(a, b))).translate(a)


def cil(a, b, r, r2=None, seg=SEG):
    """Cilindro (o cono) entre dos puntos."""
    a, b = np.array(a, float), np.array(b, float)
    v = b - a
    L = float(np.linalg.norm(v))
    c = M.cylinder(L, r, r if r2 is None else r2, seg)
    w = v / L
    u = np.cross([0, 1, 0] if abs(w[1]) < 0.9 else [1, 0, 0], w)
    u /= np.linalg.norm(u)
    t = np.cross(w, u)
    return c.transform(np.column_stack([u, t, w, a]))


def cilz(x, y, r, z0, z1):
    return cil((x, y, z0), (x, y, z1), r)


def tubo(x, y, re_, ri, z0, z1):
    return cilz(x, y, re_, z0, z1) - cilz(x, y, ri, z0 - 1, z1 + 1)


def giro(m, g, x=0, y=0):
    return m.translate((-x, -y, 0)).rotate((0, 0, g)).translate((x, y, 0))


def une(l):
    return M.batch_boolean(list(l), m3.OpType.Add)


def ventana(ang, r0, r1, ancho, z0, z1):
    return giro(caja(r0, r1, -ancho / 2, ancho / 2, z0, z1), ang)


def orificio(ang, r0, r1, z, r, lat=0):
    return giro(cil((r0, lat, z), (r1, lat, z), r, seg=48), ang)


def pol(r, g):
    return r * math.cos(math.radians(g)), r * math.sin(math.radians(g))


def cuna(P, xc, z0, grosor, ancho, largo, Ri):
    h, pared, suelo = P.holguraAlojamiento, P.paredSoporte, P.sueloSoporte
    yi = ancho / 2 + h
    yo = yi + pared
    xi = xc - grosor / 2 - h - pared
    xo = math.sqrt(Ri * Ri - yo * yo) - 0.1
    z1 = z0 + suelo + largo
    return une([caja(xi, xo, -yo, yo, z0, z0 + suelo), caja(xi, xi + pared, -yo, yo, z0, z1),
                caja(xi, xo, yi, yo, z0, z1), caja(xi, xo, -yo, -yi, z0, z1)])


def derivadas(P):
    """Alturas y medidas que también necesitan los componentes y los cables."""
    g = SimpleNamespace()
    gh = P.holguraAlojamiento
    g.Re, g.Ri = P.diamExt / 2, P.diamInt / 2
    g.H = P.altoTotal
    g.rIns = g.Ri - P.holguraDeslizante
    g.zSep0 = P.altoConducto
    g.zSep1 = g.zSep0 + P.grosorSeparador
    g.zTapa0 = g.H - P.grosorTapaSup
    g.zRim = P.grosorTapaInf + P.altoBordeTapaInf
    g.zHilo = g.zSep0 - P.espacioLibreSobreHilo
    g.zAnillo = g.zHilo - P.separacionHiloAnillo
    g.rAnillo = P.diamAnillo / 2
    g.angT = [P.angTornillo1, P.angTornillo2, P.angTornillo3]
    g.ix, g.iy = P.genAncho + 2 * gh, P.genAlto + 2 * gh
    g.iz = P.genLargo + 2 * gh + P.extraCajaAlto + P.enchufeTapaCaja
    g.ox, g.oy = g.ix + 2 * P.paredAT, g.iy + 2 * P.paredAT
    g.zInt0 = g.zSep1 + P.paredAT
    g.zInt1 = g.zInt0 + g.iz
    g.zLid = g.zInt1 + P.grosorTapaCaja
    g.zCelda0 = g.zSep1 + P.sueloCelda
    g.zCelda1 = g.zCelda0 + P.celdaAlto
    g.yPl = P.separacionPlacas / 2
    g.zU1 = P.bmeZ + P.sueloSoporte + P.bmeL if P.apilarU1SobreBME else P.u1Z
    g.zG0 = g.zTapa0 - P.gpsH - gh - P.labioGPS
    g.zF1 = g.zHilo - P.altoClavijaHilo / 2
    g.zF0 = g.zF1 - P.grosorMarcoHilo
    g.zSdTop = g.zLid + P.sdSuelo + P.sdH
    return g


def crear(P):
    """Lista de 14 sólidos en el mismo orden que el .fs y que la tabla del README."""
    g = derivadas(P)
    gh, gd, pd = P.holguraAlojamiento, P.holguraDeslizante, P.paredSoporte
    Re, Ri, H, rIns = g.Re, g.Ri, g.H, g.rIns
    zT0 = g.zTapa0
    gTI = P.grosorTapaInf
    out = []

    # 1 cuerpo
    b = tubo(0, 0, Re, Ri, 0, H) + tubo(0, 0, Ri + 0.5, Ri - P.anchoResalteApoyo, g.zSep0 - P.altoResalteApoyo, g.zSep0)
    h = [orificio(a, Ri - 0.5, Re + 0.5, z, P.diamTornillo / 2) for a in g.angT
         for z in (gTI + P.altoBordeTapaInf / 2, g.zSep0 + P.grosorSeparador / 2, zT0 - P.altoBordeTapaSup / 2)]
    h.append(ventana(P.usbAngulo, Ri - 1, Re + 1, P.usbAncho, P.usbZ - P.usbAlto / 2, P.usbZ + P.usbAlto / 2))
    h.append(ventana(P.j1Angulo, Ri - 1, Re + 1, P.j1Ancho, P.j1Z - P.j1Alto / 2, P.j1Z + P.j1Alto / 2))
    zs = g.zLid + P.sdSuelo + P.sdH / 2
    h.append(ventana(P.sdAngulo, Ri - 1, Re + 1, P.sdVentanaAncho, zs - P.sdVentanaAlto / 2, zs + P.sdVentanaAlto / 2))
    zb = P.bmeZ + P.sueloSoporte + P.bmeL / 2
    h += [orificio(P.bmeAngulo, Ri - 0.5, Re + 0.5, zb + (f - 1) * P.bmePasoAire, P.bmeAireDiam / 2, (c - 0.5) * P.bmePasoAire)
          for f in range(3) for c in range(2)]
    n = int(P.nSalidas)
    h += [ventana(P.angSalida0 + 360 * k / n, Ri - 1, Re + 1, P.anchoSalida, P.zSalida, P.zSalida + P.altoSalida) for k in range(n)]
    out.append(b - une(h))

    # 2 tapa superior
    aro = tubo(0, 0, rIns, rIns - P.grosorBordeTapa, zT0 - P.altoBordeTapaSup, zT0 + 0.5)
    lam = une([giro(caja(-8, rIns + 2, -P.anchoPestana / 2, P.anchoPestana / 2, zT0 - P.altoBordeTapaSup - 1, zT0 + 1), a) for a in g.angT])
    p = [cilz(0, 0, rIns, zT0, H), aro ^ lam,
         caja(-P.ojalAncho / 2, P.ojalAncho / 2, -P.ojalFondo / 2, P.ojalFondo / 2, H - 0.5, H + P.ojalAlto),
         tubo(P.buzX, P.buzY, P.buzD / 2 + gh + pd, P.buzD / 2 + gh, zT0 - P.buzAltoSoporte, zT0 + 0.5)]
    if g.zCelda1 < zT0:
        p.append(cilz(P.celdaX, P.celdaY, P.bosContactoCelda / 2, g.zCelda1, zT0 + 0.5))
    h = [caja(x - P.swAncho / 2 - gd, x + P.swAncho / 2 + gd, y - P.swAlto / 2 - gd, y + P.swAlto / 2 + gd, zT0 - 1, H + 1)
         for x, y in ((P.s1X, P.s1Y), (P.s2X, P.s2Y))]
    h += [cilz(P.ledX0 + k * P.ledPaso, P.ledY, P.ledD / 2 + gd, zT0 - 1, H + 1) for k in range(3)]
    h += [cilz(P.antenaX, P.antenaY, P.antenaDiam / 2 + gd, zT0 - 1, H + 1), cilz(P.cuerdaX, P.cuerdaY, P.cuerdaDiam / 2 + gd, zT0 - 1, H + 1),
          cilz(P.buzX, P.buzY, P.buzSonido / 2, zT0 - 1, H + 1),
          cil((0, -P.ojalFondo / 2 - 1, H + P.ojalAlto * 0.55), (0, P.ojalFondo / 2 + 1, H + P.ojalAlto * 0.55), P.ojalDiam / 2)]
    out.append(une(p) - une(h))

    # 3 tapa inferior con rejilla
    var = [pol(P.radioVarillas, P.angVarilla0 + 120 * k) for k in range(3)]
    p = [cilz(0, 0, rIns, 0, gTI), tubo(0, 0, rIns, rIns - P.grosorBordeTapa, gTI - 0.5, g.zRim)]
    p += [cilz(x, y, P.diamBosVarilla / 2, gTI - 0.5, gTI + P.altoBosVarilla) for x, y in var]
    h = [cilz(x, y, (P.diamVarilla + gd) / 2, -1, gTI + P.altoBosVarilla + 1) for x, y in var]
    ran = P.pasoRejilla * P.aberturaRejilla
    m = math.floor((P.radioRejilla - ran / 2) / P.pasoRejilla)
    for k in range(-m, m + 1):
        yc = k * P.pasoRejilla
        s = math.sqrt(P.radioRejilla ** 2 - (abs(yc) + ran / 2) ** 2)
        h.append(caja(-s, s, yc - ran / 2, yc + ran / 2, -1, gTI))
    out.append(une(p) - une(h))

    # 4 separador con ranuras
    rp, gl = P.grosorPlaca + 2 * gd, P.grosorGuiaPlaca
    p = [cilz(0, 0, rIns, g.zSep0, g.zSep1)]
    for s in (-1, 1):
        y = s * g.yPl
        z0, z1 = g.zSep1 - 0.5, g.zSep1 + P.altoGuiaPlaca
        p += [caja(P.guiaDerX0, P.guiaDerX1, y + s * rp / 2, y + s * (rp / 2 + gl), z0, z1),
              caja(P.guiaDerX0, P.guiaDerX1, y - s * rp / 2, y - s * (rp / 2 + gl), z0, z1),
              caja(P.guiaIzqX0, P.guiaIzqX1, y + s * rp / 2, y + s * (rp / 2 + gl), z0, z1)]
    out.append(une(p) - cilz(P.cajaX, P.cajaY, P.pasoCableAT / 2, g.zSep0 - 1, g.zSep1 + 1)
               - cilz(P.pasoAnilloX, P.pasoAnilloY, P.pasoCableAnillo / 2, g.zSep0 - 1, g.zSep1 + 1))

    # 5 laberinto
    rf = Ri - P.huecoDeflector
    ri = rf - P.grosorDeflector
    z0, z1 = g.zRim + P.altoAnilloLaberinto - 0.5, P.zSalida + P.altoSalida + 2
    sect = une([giro(caja(-8, Ri + 2, -(P.anchoSalida / 2 + P.margenDeflector), P.anchoSalida / 2 + P.margenDeflector, z0 - 1, z1 + 1),
                     P.angSalida0 + 360 * k / n) for k in range(n)])
    out.append(tubo(0, 0, rIns, ri, g.zRim, g.zRim + P.altoAnilloLaberinto) + (tubo(0, 0, rf, ri, z0, z1) ^ sect))

    # 6 soporte del hilo
    ap = P.ladoHexagono * math.cos(math.radians(30))
    lb = P.ladoHexagono + P.anchoMarcoHilo * math.tan(math.radians(30))
    p = [giro(caja(-lb / 2, lb / 2, ap - P.anchoMarcoHilo / 2, ap + P.anchoMarcoHilo / 2, g.zF0, g.zF1), 60 * k - 60) for k in range(6)]
    p += [cilz(*pol(P.ladoHexagono, 60 * k), P.diamClavijaHilo / 2, g.zF1 - 0.5, g.zF1 + P.altoClavijaHilo) for k in range(6)]
    p += [giro(caja(P.ladoHexagono - 1, P.radioExtOrejeta, -P.anchoOrejeta / 2, P.anchoOrejeta / 2, g.zF0, g.zF1), P.angVarilla0 + 120 * k) for k in range(3)]
    out.append(une(p) - une([cilz(x, y, (P.diamVarilla + gd) / 2, g.zF0 - 1, g.zF1 + 1) for x, y in var]))

    # 7 soporte del anillo
    p = [tubo(0, 0, P.radioBaseAnilloExt, P.radioBaseAnilloInt, gTI, gTI + P.grosorBaseAnillo)]
    h = []
    for k in range(3):
        a = P.angVarilla0 + 60 + 120 * k
        x, y = pol(g.rAnillo, a)
        tx, ty = pol(8, a - 90)
        p.append(cilz(x, y, P.diamPosteAnillo / 2, gTI, g.zAnillo))
        h.append(cil((x + tx, y + ty, g.zAnillo), (x - tx, y - ty, g.zAnillo), P.diamTuboAnillo / 2 + gh))
    out.append(une(p) - une(h))

    # 8 alojamiento de la celda
    r0 = P.celdaD / 2 + gh
    r1 = r0 + pd
    cx, cy = P.celdaX, P.celdaY
    b = cilz(cx, cy, r1, g.zSep1, g.zCelda0) + tubo(cx, cy, r1, r0, g.zSep1, g.zSep1 + P.altoParedCelda)
    h = [giro(caja(cx, cx + r1 + 2, cy - P.anchoHuecoCelda / 2, cy + P.anchoHuecoCelda / 2, g.zCelda0, g.zSep1 + P.altoParedCelda + 1),
              90 + 120 * k, cx, cy) for k in range(3)]
    h.append(cilz(cx, cy, P.diamAgujeroContacto / 2, g.zSep1 - 1, g.zCelda0 + 1))
    out.append(b - une(h))

    # 9 caja de alta tensión y 10 su tapa
    X, Y = P.cajaX, P.cajaY
    b = caja(X - g.ox / 2, X + g.ox / 2, Y - g.oy / 2, Y + g.oy / 2, g.zSep1, g.zInt1)
    out.append(b - une([caja(X - g.ix / 2, X + g.ix / 2, Y - g.iy / 2, Y + g.iy / 2, g.zInt0, g.zInt1 + 1),
                        cilz(X, Y, P.pasoCableAT / 2, g.zSep1 - 1, g.zInt0 + 1),
                        caja(X + g.ix / 2 - 0.5, X + g.ox / 2 + 1, Y - P.anchoSalidaCablesCaja / 2, Y + P.anchoSalidaCablesCaja / 2,
                             g.zInt1 - P.altoSalidaCablesCaja, g.zInt1 + 1)]))
    out.append(caja(X - g.ox / 2, X + g.ox / 2, Y - g.oy / 2, Y + g.oy / 2, g.zInt1, g.zLid)
               + caja(X - g.ix / 2 + gd, X + g.ix / 2 - gd, Y - g.iy / 2 + gd, Y + g.iy / 2 - gd, g.zInt1 - P.enchufeTapaCaja, g.zInt1 + 0.5))

    # 11 soporte del GPS
    X, Y, lx, ly = P.gpsX, P.gpsY, P.gpsL / 2, P.gpsW / 2
    z0 = g.zG0
    out.append(caja(X - lx - gh - pd, X + lx + gh + pd, Y - ly - gh - pd, Y + ly + gh + pd, z0, zT0)
               - une([caja(X - lx - gh, X + lx + gh, Y - ly - gh, Y + ly + gh, z0 + P.labioGPS, zT0 + 1),
                      caja(X - lx + 3, X + lx - 3, Y - ly + 3, Y + ly - 3, z0 - 1, z0 + P.labioGPS + 1),
                      caja(X + lx, X + lx + gh + pd + 1, Y - 3, Y + 3, z0 + P.labioGPS, zT0 - 1)]))

    # 12 soporte de la microSD
    X, Y, lx, ly = P.sdX, P.sdY, P.sdL / 2, P.sdW / 2
    out.append(caja(X - lx - gh - pd, X + lx + gh + pd, Y - ly - gh - pd, Y + ly + gh + pd, g.zLid, g.zSdTop)
               - une([caja(X - lx - gh, X + lx + gh, Y - ly - gh, Y + ly + gh, g.zLid + P.sdSuelo, g.zSdTop + 1),
                      caja(X - lx - gh - pd - 1, X - lx + 2, Y - ly + 1.5, Y + ly - 1.5, g.zLid + P.sdSuelo, g.zSdTop + 1)]))

    # 13 y 14 cunas del BME280 y de U1
    out.append(cuna(P, P.bmeX, P.bmeZ, P.bmeH, P.bmeW, P.bmeL, Ri))
    out.append(cuna(P, P.u1X, g.zU1, P.u1H, P.u1W, P.u1L, Ri))
    return out


if __name__ == "__main__":
    filas, total = leer_tabla()
    ps = crear(leer_parametros())
    for (n, v), p in zip(filas, ps):
        print(f"{n:45s} {v:6.2f} {p.volume()/1000:6.2f} {100*(p.volume()/1000/v-1):+.2f} %  cuerpos={len(p.decompose())}")
    print("total", total, round(sum(p.volume() for p in ps) / 1000, 2))
