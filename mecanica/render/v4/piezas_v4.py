"""Piezas impresas de la solución v4 («esqueleto y funda») y cotas que usan los demás programas.

Ejes: z desde la cara inferior; +x hacia la batería; placa A en +y; placa B en -y. Todo en mm.
"""
import math
import sys
from pathlib import Path

import manifold3d as m3
import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
from piezas import caja, cil, cilz, giro, pol, tubo, une, ventana, orificio   # noqa: E402

CS = m3.CrossSection
C = dict(
    Re=33.0, Ri=31.8, Rlid=31.6, Resq=31.4,                    # cuerpo (fuera y dentro), tapas, y todo lo demás del esqueleto
    zBase=2.0, zSep0=40.0, zSep1=43.0, zTapa0=111.0, zTapa1=113.0, zTot=115.0,
    rLabio=30.4,                                               # labio de la funda sobre el borde de la tapa
    # varillas de acero M3
    rv=28.7, dv=3.0, dagv=3.4, afT=5.5, hT=2.4, zVar0=0.2, zVar1=119.0, rFundaV=4.75,
    # conducto (igual que en la v3 salvo ángulos)
    zHilo=20.0, zAnillo=8.0, lado=21.0, anchoMarco=5.0, grosorMarco=3.0, altoClavija=4.0, dClavija=3.0,
    rNylon=26.5, angNylon=(31.0, 149.0, 211.0, 332.0), rAnillo=22.5, dTuboAnillo=4.0,
    angSalidas=(0.0, 58.0, 122.0, 180.0, 238.0, 304.0), anchoSalida=12.0, altoSalida=14.0, zSalida=12.0, margenDef=3.2, rDef=29.3, gDef=1.2,
    rRej=25.0, pasoRej=6.75, ranRej=4.0, gNervio=2.5,           # rejilla de entrada: ranuras y nervios
    gPuntal=1.7, aPuntal=9.0, rCubo=8.5, zCubo=37.0,            # puntales del borde y cubos del separador
    xW46=3.6, dW46=1.6,                                         # canal del cable del anillo, junto a la varilla de -y
    # caja de alta tensión
    pAT=3.0, xBox1=7.2, yBox=13.8, xCam0=-21.4, xCam1=4.2, yCam=10.8, xCanal1=-24.4, rCanal=28.4,
    zComp1=47.6, zGen0=50.6, zGen1=93.2, zBox1=94.7, zTapaCaja=96.2, zChim=99.0, ranura=1.0,
    xHV=-23.2, dHV=4.6, dEnchufe=1.8,                                         # bajada de W44
    # celda
    cx=16.7, rCelda=9.2, hCelda=0.3, pCuna=1.2, zCelda0=43.5, zCelda1=108.5, xPlaca0=26.2, xPlaca1=27.2,
    # placas
    yIn=16.1, gPl=1.5, wPl=50.8, filas=24, cols=20, zPl0=43.1,
    # GPS y microSD
    gps=(-12.5, 0.0, 22.0, 20.0, 6.0), sd=(-9.57, 0.0, 22.86, 25.4, 3.5), zSd=97.4,      # la tarjeta entra por el lado de 25,4 mm (archivos de Adafruit)
    # BME280 y protección U1 (contra la placa vertical x = 27,2)
    zBme=72.0, bme=(15.4, 11.6, 2.4), zU1=45.5, u1=(22.0, 8.0, 3.0),
    # tapa
    s1=(-12.0, -23.6), s2=(-28.4, 0.0), sw=(10.0, 2.5), d2=(8.8, -25.0), d3=(15.4, -21.4), d10=(-20.2, 20.2), rLed=2.5, rLedB=2.9,
    bz=(11.9, 22.2), rBz=6.0, j1=(22.5, -17.6), j1ang=52.0, ant=(21.6, 19.0), usb=(-10.16, 21.6), usbA=(12.6, 9.0),
    angTor=(75.0, -105.0), rTor=14.2, dTor=3.4,
)
G = 2.54


class Cotas:
    def __init__(s, **k):
        s.__dict__.update(C)
        s.__dict__.update(k)
        s.yOut = s.yIn + s.gPl
        s.zPl1 = s.zPl0 + s.filas * G
        s.tor = [(s.cx + s.rTor * math.cos(math.radians(a)), s.rTor * math.sin(math.radians(a))) for a in s.angTor]


def u_col(c, P):
    return (c - (P.cols - 1) / 2) * G


def z_fila(f, P):
    return P.zPl1 - G / 2 - f * G


def ext(poli, z0, z1):
    """Prisma vertical a partir de una lista de contornos."""
    return m3.Manifold.extrude(CS([p for p in poli]), z1 - z0).translate((0, 0, z0))


def hexa(x, y, af, z0, z1, g=0.0):
    """Tuerca o su hueco: af = distancia entre caras; con g = 0 dos caras son paralelas al eje y."""
    r = af / math.sqrt(3)
    return ext([[(x + r * math.cos(math.radians(60 * k + 90 + g)), y + r * math.sin(math.radians(60 * k + 90 + g))) for k in range(6)]], z0, z1)


def casco(a, b, r, z0, z1):
    """Pared vertical de grueso 2r entre dos puntos del plano."""
    return m3.Manifold.batch_hull([cilz(*a, r, z0, z1), cilz(*b, r, z0, z1)])


def carriles(P, z0, z1):
    """Cuatro columnas con ranura donde entran las placas por arriba."""
    p, h = [], []
    e = P.wPl / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            x = lambda a, b: sorted((sx * a, sx * b))
            y = lambda a, b: sorted((sy * a, sy * b))
            p.append(caja(*x(e - .9, 29.5), *y(P.yIn - 2.9, 20.6), z0, z1))
            h.append(caja(*x(0, e + .25), *y(P.yIn - .15, P.yOut + .15), z0 - 1, z1 + 1))      # la ranura
            h.append(caja(*x(0, e - .45), *y(0, P.yIn), z0 - 1, z1 + 1))                       # deja sitio a las soldaduras
    return (une(p) - une(h)) ^ cilz(0, 0, P.Resq, z0 - 1, z1 + 1)


def nucleo(P):
    """Caja de alta tensión + cuna de la celda + carriles de las placas + soporte de U1 y BME280, de una pieza."""
    z0 = P.zSep1 - P.ranura
    caj = (caja(-40, P.xBox1, -P.yBox, P.yBox, z0, P.zBox1) + caja(-40, P.xCam0, -P.yBox, P.yBox, z0, P.zChim)) ^ cilz(0, 0, P.Resq, 0, 120)
    h = [caja(-40, P.xCanal1, -P.yCam, P.yCam, z0 - 1, 120) ^ cilz(0, 0, P.rCanal, 0, 120),       # canal de R30 y R31
         caja(P.xCam0, P.xCam1, -P.yCam, P.yCam, z0 - 1, P.zComp1),                              # compartimento de R33-R35
         caja(P.xCanal1 - 1, P.xCam0 + 1, -7, 7, z0 - 1, P.zComp1),                              # paso del nudo HILO al canal
         caja(P.xCam0, P.xCam1, -P.yCam, P.yCam, P.zGen0, 120),                                  # generador
         caja(-4, 3.2, -7.6, 7.6, P.zComp1 - 1, P.zGen0 + 1),                                        # salida de -HV del generador, hacia abajo
         caja(P.xCam1 - 1, P.xBox1 + 1, -9.6, -2.6, P.zGen1 - 4.0, 120),                             # cables de 12 V del generador
         caja(-27.6, -24.9, -40, 0, P.zChim - 3.2, 120)]                                         # salida de R31.2 (VDIV)
    p = [caj - une(h)]
    zt = P.zTapa0
    cx, ri, re_ = P.cx, P.rCelda + P.hCelda, P.rCelda + P.hCelda + P.pCuna
    an = tubo(cx, 0, re_, ri, P.zSep1, P.zCelda1 - 1.5)
    cun = [an ^ ext([[(cx, 0)] + [(cx + 20 * math.cos(math.radians(a)), s * 20 * math.sin(math.radians(a))) for a in (range(38, 169, 5) if s > 0 else range(168, 37, -5))]], 0, 120)
           for s in (1, -1)]
    p.append((une(cun) - caja(-40, P.xBox1 - .5, -40, 40, 0, 120) - caja(-40, P.xBox1 + .15, -40, 40, P.zBox1, 120)))
    p.append(carriles(P, P.zSep1, zt) - caja(20, 32, -22, -12, 104.6, 120))   # ahí va J1
    for s in (1, -1):
        # aleta de la cuna al carril derecho y pared lateral del hueco de U1 y BME280
        p.append(casco((cx + 10.1 * math.cos(math.radians(40)), s * 10.1 * math.sin(math.radians(40))), (26.6, s * 13.6), .7, P.zSep1, zt - 21))
        p.append(caja(24.4, P.xPlaca1, *sorted((s * 5.6, s * 7.0)), P.zSep1, zt - 21))
        # pestañas que abrazan a U1 y al BME280 por los lados
        p.append(caja(P.xPlaca1 - .5, 28.7, *sorted((s * (P.u1[1] / 2 + .2), s * (P.u1[1] / 2 + 1.4))), P.zU1 + 5.5, P.zU1 + 16.5))
        p.append(caja(P.xPlaca1 - .5, 29.9, *sorted((s * (P.bme[1] / 2 + .2), s * (P.bme[1] / 2 + 1.2))), P.zBme - 1.2, P.zBme + P.bme[0] + .4))
    p.append(caja(P.xPlaca0, P.xPlaca1, -7, 7, P.zSep1, zt - 21))
    p.append(caja(P.xPlaca1 - .5, 28.7, .2, 5.4, P.zU1 - 2, P.zU1 - .3))                       # topes de abajo
    p.append(caja(P.xPlaca1 - .5, 29.9, -7, 7, P.zBme - 1.6, P.zBme - .3))
    s = une(p) - cilz(cx, 0, ri, P.zSep1 - 2, 120)
    s -= caja(24.0, 32, -4.5, -.1, P.zSep1 - 1, P.zSep1 + 1.8)                                   # la tira de níquel del negativo sale hacia U1
    return s ^ cilz(0, 0, P.Resq, 0, 120)


def tapa_caja(P):
    """Tapa de la caja de alta tensión: encaja 1,5 mm y se sella con silicona neutra."""
    d = .2
    p = caja(P.xCam0 + d, P.xBox1, -P.yBox, P.yBox, P.zBox1, P.zTapaCaja) + caja(P.xCam0 + d, P.xCam1 - d, -P.yCam + d, P.yCam - d, P.zGen1, P.zBox1 + .1)
    return p - caja(P.xCam1 + .6, P.xBox1 + 1, -9.6, -2.6, P.zBox1 - 3, P.zTapaCaja + .1) - caja(-3, P.xCam1 + 1, -9.5, 9.5, 90, P.zBox1)   # paso de los cables de 12 V


def separador(P):
    s = cilz(0, 0, P.Rlid, P.zSep0, P.zSep1)
    z = P.zSep1 - P.ranura
    s -= (caja(-40, P.xBox1 + .2, -P.yBox - .2, P.yBox + .2, z, 50) ^ cilz(0, 0, P.Resq + .2, 0, 60)) - \
         ((caja(-40, P.xCanal1 - .2, -P.yCam + .2, P.yCam - .2, z - 1, 60) ^ cilz(0, 0, P.rCanal - .2, 0, 60)) + caja(P.xCanal1 - .3, P.xCam1 - .2, -6.8, 6.8, z - 1, 60)
          + caja(P.xCam0 + .2, P.xCam1 - .2, -P.yCam + .2, P.yCam - .2, z - 1, 60))
    s -= cilz(P.xHV, 0, P.dHV / 2, 0, 60)
    for sy in (1, -1):       # cubos de refuerzo alrededor de las varillas, por debajo
        s += cil((0, sy * P.rv, P.zCubo), (0, sy * P.rv, P.zSep0 + .1), P.rCubo - 1.5, P.rCubo + 2) ^ cilz(0, 0, P.Rlid, 0, 60)
        s -= cilz(0, sy * P.rv, P.dagv / 2, 0, 60)
    return s - cilz(P.xW46, -P.rv, P.dW46 / 2 + .1, 0, 60)


def base(P):
    """Tapa inferior, fundas aislantes de las varillas, laberinto y soporte del anillo, de una pieza."""
    zs, Rl = P.zSep0, P.Rlid
    col = []
    for s in (1, -1):
        c = cilz(0, s * P.rv, P.rFundaV, .5, P.zCubo)
        if s < 0:
            c = m3.Manifold.batch_hull([c, cilz(P.xW46, -P.rv, P.dW46 / 2 + 3, .5, P.zCubo)])
        col.append(c ^ cilz(0, 0, Rl, 0, 60))
    ran, paso, r = P.ranRej, P.pasoRej, P.rRej
    rej = []
    for k in range(-3, 4):
        yc = k * paso
        if abs(yc) + ran / 2 < r:
            sx = math.sqrt(r * r - (abs(yc) + ran / 2) ** 2)
            rej.append(caja(-sx, sx, yc - ran / 2, yc + ran / 2, -1, 4))
    p = [cilz(0, 0, P.Re, 0, P.zBase) + cilz(0, 0, r + .2, P.zBase - .5, P.gNervio) - une(rej), tubo(0, 0, Rl, Rl - 1.6, P.zBase - .5, 7)]
    ny = [pol(P.rNylon, a) for a in P.angNylon]
    p += [cilz(x, y, 3.2, P.zBase - .5, 6) ^ cilz(0, 0, Rl, 0, 60) for x, y in ny]
    ri = P.rDef - P.gDef
    z0, z1 = 6.5, P.zSalida + P.altoSalida + 2
    m = P.anchoSalida / 2 + P.margenDef
    sect = une([giro(caja(0, 40, -m, m, 0, z1), a) for a in P.angSalidas])
    p += [tubo(0, 0, Rl, ri, 5, 10) ^ sect, tubo(0, 0, P.rDef, ri, 5, z1) ^ sect]
    p += [tubo(0, 0, Rl, Rl - 1.6, 6, 13) ^ giro(caja(0, 40, -7.6, 7.6, 0, 60), a) for a in (90, 270)]      # refuerzo del aro junto a las varillas
    p += [tubo(0, 0, Rl, Rl - P.gPuntal, 5, zs) ^ giro(caja(0, 40, -P.aPuntal / 2, P.aPuntal / 2, 0, 60), a) for a in P.angNylon]     # cuatro puntales: sujetan el borde del separador
    p.append(tubo(0, 0, 25.2, 20.6, .5, P.zBase + 1.0) ^ une([giro(caja(0, 40, -6.5, 6.5, 0, 60), a) for a in (0, 120, 240)]))     # apoyo de los tres postes del anillo
    h = []
    for a in (0, 120, 240):
        x, y = pol(P.rAnillo, a)
        tx, ty = pol(8, a - 90)
        p.append(cilz(x, y, 3, P.zBase - .5, P.zAnillo) ^ cilz(0, 0, 28, 0, 60))
        h.append(cil((x + tx, y + ty, P.zAnillo), (x - tx, y - ty, P.zAnillo), P.dTuboAnillo / 2 + .3))
    s = une(p) + une(col)
    s -= tubo(0, 0, P.rAnillo + 2.45, P.rAnillo - 2.45, P.zAnillo - 2.45, P.zAnillo + 2.9) - une([cilz(*pol(P.rAnillo, a), 3.2, 0, P.zAnillo) for a in (0, 120, 240)])  # sitio del anillo
    s -= tubo(0, 0, 24.3, 23.0, P.zAnillo + 2.8, 15.0)      # rebaje para meter el anillo inclinado
    s -= une(h)
    for sy in (1, -1):
        s -= cilz(0, sy * P.rv, P.dagv / 2, -1, 60) + hexa(0, sy * P.rv, P.afT + .3, -1, P.zVar0 + P.hT + .2, 30)
    for x, y in ny:
        s -= cilz(x, y, 1.6, -1, 60)
    # canal de W46: sube junto a la varilla y sale hacia el anillo por debajo de él
    s -= cilz(P.xW46, -P.rv, P.dW46 / 2, 4.2, 60) + cil((P.xW46, -P.rv, 5.0), (P.xW46 * .75, -P.rAnillo + 1.2, 5.0), P.dW46 / 2)
    return s


def soporte_hilo(P):
    """Marco hexagonal del hilo, con cuatro orejetas en vez de tres."""
    ap, L, w = P.lado * math.cos(math.radians(30)), P.lado, P.anchoMarco
    f1 = P.zHilo - P.altoClavija / 2
    f0 = f1 - P.grosorMarco
    lb = L + w * math.tan(math.radians(30))
    p = [giro(caja(-lb / 2, lb / 2, ap - w / 2, ap + w / 2, f0, f1), 60 * k) for k in range(6)]
    p += [cilz(*pol(L, 60 * k), P.dClavija / 2, f1 - .5, f1 + P.altoClavija) for k in range(6)]
    p += [giro(caja(ap, 29.0, -3.6, 3.6, f0, f1), a) for a in P.angNylon]
    x = P.xHV
    p.append(cilz(x, 0, 2.2, f0, P.zHilo + 5) ^ caja(x - 3, -P.lado, -3, 3, 0, 60))                  # columnita del enchufe de W44
    h = [cilz(*pol(P.rNylon, a), 1.6, 0, 60) for a in P.angNylon]
    h += [cilz(x, 0, P.dEnchufe / 2 + .05, P.zHilo - .1, 60), caja(x - .2, x + 2, -3, 3, P.zHilo - .2, P.zHilo + .9)]     # hueco del enchufe y paso del hilo
    return une(p) - une(h)


def funda(P):
    """El cuerpo: un tubo que se quita aflojando las dos tuercas de ojo."""
    s = tubo(0, 0, P.Re, P.Ri, P.zBase, P.zTot)
    for sy in (1, -1):
        s += caja(-5.4, 5.4, *sorted((sy * 24.4, sy * 32.4)), P.zTapa1, P.zTot) ^ cilz(0, 0, P.Re, 0, 120)
    for sy in (1, -1):        # las dos orejas se ensanchan junto a la pared
        s += caja(-13, 13, *sorted((sy * 27.0, sy * 32.6)), P.zTapa1, P.zTot) ^ cilz(0, 0, P.Re - .1, 0, 120)
    # labio que apoya en todo el borde de la tapa; se corta donde asoman el zumbador, el LED verde y el USB
    lab = tubo(0, 0, P.Re - .1, P.rLabio, P.zTapa1, P.zTot)
    lab += tubo(0, 0, P.Ri + .1, P.Ri - 1.0, P.zTapa1 - 1.0, P.zTapa1 + .1) - cil((0, 0, P.zTapa1 - 1.01), (0, 0, P.zTapa1 + .11), P.Ri, P.Ri - 1.12)      # refuerzo a 45 grados bajo el labio
    s = s + lab - cilz(*P.bz, P.rBz + .6, P.zTapa1 - 1.2, 120) - une([cilz(*q, P.rLed + .5, P.zTapa1 - 1.2, 120) for q in (P.d2, P.d10)]) - caja(P.usb[0] - P.usbA[0] / 2, P.usb[0] + P.usbA[0] / 2, 0, P.usb[1] + P.usbA[1] / 2, P.zTapa1 - 1.2, 120)
    h = [cilz(0, sy * P.rv, P.dagv / 2, 100, 120) for sy in (1, -1)]
    h += [ventana(a, P.Ri - 1, P.Re + 1, P.anchoSalida, P.zSalida, P.zSalida + P.altoSalida) for a in P.angSalidas]
    zb = P.zBme + P.bme[0] / 2
    h += [orificio(0, P.Ri - .5, P.Re + .5, zb + f * 5, 1.5, l) for f in (-1, 0, 1) for l in (-2.5, 2.5)]
    return s - une(h)


def tapa_superior(P):
    t0, t1 = P.zTapa0, P.zTapa1
    X, Y, lx, ly, lz = P.gps
    p = [cilz(0, 0, P.Rlid, t0, t1) - (tubo(0, 0, 40, P.Rlid - 1.1, t1 - 1.1, t1 + 1) - cil((0, 0, t1 - 1.1), (0, 0, t1 + .01), P.Rlid, P.Rlid - 1.1))]      # canto achaflanado: deja sitio al refuerzo del labio
    # marco del GPS, colgado de la tapa y abierto por -x para meterlo de lado
    mar = caja(X - lx / 2, X + lx / 2 + 1.5, -ly / 2 - 1.5, ly / 2 + 1.5, t0 - lz - 1.4, t0 + .1) - caja(X - lx / 2 - 2, X + lx / 2 + .3, -ly / 2 - .3, ly / 2 + .3, t0 - lz - .3, t0)
    mar -= caja(X - lx / 2 - 2, X + lx / 2 - 1.2, -ly / 2 + 1.2, ly / 2 - 1.2, 90, t0) + caja(X - 4.5, X + 4.5, ly / 2 - 3, ly / 2 + 3, 90, t0 - 1.5)
    # cuatro patas con ranura: ahí entra la microSD de lado, y además sujetan la tapa de la caja de alta tensión
    xs, ys, zs = P.sd[0], P.sd[3] / 2, P.zSd
    for sy in (-1, 1):
        y = lambda a, b: sorted((sy * a, sy * b))
        for x0, x1 in ((-21.0, -17.2), (-6.2, -1.4)):
            mar += caja(x0, x1, *y(ys + .2, ys + 1.6), P.zTapaCaja + .1, t0 + .1) + caja(x0, x1, *y(ly / 2 + 1.2, ys + 1.6), t0 - lz - 1.4, t0 + .1)
            mar += caja(x0, x1, *y(ys - 1.2, ys + .3), P.zTapaCaja + .4, zs - .1) + caja(x0, x1, *y(ys - 1.2, ys + .3), zs + 1.75, zs + 2.75)
        if sy > 0:
            mar += caja(-1.5, xs + P.sd[2] / 2 + 1.4, *y(ys + .2, ys + 1.6), P.zTapaCaja + .1, zs + 1.75) + caja(xs + P.sd[2] / 2 + .2, xs + P.sd[2] / 2 + 1.4, *y(ys - 1.5, ys + 1.6), P.zTapaCaja + .1, zs + 1.75)   # tope
    p.append(mar)
    p += [cilz(*q, 3.8, t0 - 3.0, t0 + .1) for q in P.tor]                       # tuercas de la tapita de la celda
    p += [caja(-2.6, 2.6, *sorted((sy * (P.yIn + .1), sy * (P.yOut + 1.2))), P.zPl1 + .3, t0 + .1) for sy in (-1, 1)]     # topes de las placas
    # casquillo del zumbador y pozo de J1
    p.append(tubo(*P.bz, P.rBz + 1.3, P.rBz + .2, t0 - 1.0, t0 + .1))
    pozo = lambda a, b, z0, z1: giro(caja(P.j1[0] - a / 2, P.j1[0] + a / 2, P.j1[1] - b / 2, P.j1[1] + b / 2, z0, z1), P.j1ang, *P.j1)
    p.append(pozo(8.2, 5.4, t0 - 5.0, t0 + .1))
    s = une(p) ^ cilz(0, 0, P.Rlid, 0, 120)
    d = .2
    h = [cilz(0, sy * P.rv, P.dagv / 2, 90, 120) for sy in (1, -1)]
    h.append(cilz(P.cx, 0, P.rCelda + .4, 90, 120))
    h.append(caja(P.cx + 5, 28.4, 1.0, 4.4, 90, t0 + 1.2) )                                       # paso de W01 desde la tapita
    h += [cilz(*q, P.dTor / 2, 90, 120) + hexa(*q, P.afT + .3, 90, t0 - .4) for q in P.tor]
    a, b = P.sw
    h.append(caja(P.s1[0] - a / 2 - d, P.s1[0] + a / 2 + d, P.s1[1] - b / 2 - d, P.s1[1] + b / 2 + d, 90, 120))
    h.append(caja(P.s2[0] - b / 2 - d, P.s2[0] + b / 2 + d, P.s2[1] - a / 2 - d, P.s2[1] + a / 2 + d, 90, 120))
    h += [cilz(*q, P.rLed + d, 90, 120) for q in (P.d2, P.d3, P.d10)]
    h.append(cilz(*P.bz, P.rBz + .2, 90, 120))
    h.append(cilz(*P.ant, 1.1, 90, 120))
    h.append(caja(P.usb[0] - P.usbA[0] / 2, P.usb[0] + P.usbA[0] / 2, P.usb[1] - P.usbA[1] / 2, P.usb[1] + P.usbA[1] / 2, 90, 120))
    h.append(pozo(5.6, 3.0, t0 - 4.0, 120))
    h += [giro(cilz(P.j1[0] + k * 1.27, P.j1[1], .55, 90, 120), P.j1ang, *P.j1) for k in (-1, 1)]
    return s - une(h)


def tapita(P):
    """Tapa de la celda: lleva el contacto positivo de lámina y se quita con dos tornillos M3."""
    t1, zt = P.zTapa1, P.zTot
    cx = P.cx
    p = m3.Manifold.batch_hull([cilz(cx, 0, 11.6, t1, zt), *[cilz(*q, 3.7, t1, zt) for q in P.tor]]) + cilz(cx, 0, P.rCelda + .1, 111.6, t1 + .1)
    # lengüeta de 1,6 mm donde se engancha el contacto Keystone 209
    p -= caja(cx - 4.4, cx + 4.4, -6.4, 4.4, 113.2, 114.3) + caja(cx - 4.4, cx + 4.4, 4.0, 6.2, 90, 114.3)
    for q in P.tor:
        p -= cilz(*q, P.dTor / 2, 90, 120) + cil((*q, zt - 1.75), (*q, zt + .01), 1.55, 3.2)
    return p


def crear(P):
    return [("Cuerpo (funda)", funda(P)), ("Tapa superior", tapa_superior(P)), ("Tapita de la celda", tapita(P)), ("Base del conducto", base(P)),
            ("Soporte del hilo", soporte_hilo(P)), ("Separador", separador(P)), ("Núcleo", nucleo(P)), ("Tapa de la caja de alta tensión", tapa_caja(P))]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    P = Cotas()
    L = crear(P)
    tot = 0
    for n, s in L:
        b = np.round(s.bounding_box(), 2)
        d = s.decompose()
        tot += s.volume() / 1000
        print(f"{n:36s} {s.volume()/1000:6.2f} cm3 {s.volume()/1000*1.24:6.1f} g cuerpos={len(d)} {[round(x.volume(),1) for x in d][:6]} z {b[2]}..{b[5]}")
    print("total", round(tot, 2), "cm3", round(tot * 1.24, 1), "g")
    for i, (n, a) in enumerate(L):
        for m, b in L[i + 1:]:
            v = (a ^ b).volume()
            if v > .05:
                print("CHOCAN", n, "|", m, round(v, 2), np.round((a ^ b).bounding_box(), 1))
