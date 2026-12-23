"""Cuentas de mecanica/resistencia.md: enganche a 50 N y estructura a 20 g.

Uso:  python mecanica/resistencia.py
Unidades: N, mm y MPa (1 MPa = 1 N/mm2). Las medidas son los valores por defecto de cansat_piezas.fs
y las masas, las nominales de hardware/masa.csv y mecanica/README.md. Si cambian allí, hay que cambiarlas aquí.
"""
import math
import sys

# Resistencias prudentes del PLA impreso macizo (MPa). Fuentes en resistencia.md
PLANO = 45.0       # tracción o flexión en el plano de las capas
CAPAS = 14.0       # tracción que separa las capas
CORTE = 10.0       # cortante entre capas
APLASTA = 45.0     # aplastamiento (supuesto: como la tracción)

F = 50.0           # tirón del paracaídas (R7)
A20 = 20 * 9.81    # aceleración de R9, m/s2


def flexion(momento, ancho, grueso):
    """Tensión de flexión de una sección rectangular: M / W, con W = b*h^2/6."""
    return momento / (ancho * grueso**2 / 6)


def seccion_dedo(r, t, ancho):
    """W (mm3) de la sección en arco de una pared curva de radio medio r, grosor t y longitud de arco dada."""
    n, a = 2000, ancho / r / 2
    pts = [(r + t * (j / 20 - 0.475)) for j in range(20)]
    area = sx = 0.0
    trozos = []
    for i in range(n):
        ang = -a + 2 * a * (i + 0.5) / n
        for rr in pts:
            da = rr * (2 * a / n) * (t / 20)
            x = rr * math.cos(ang)
            trozos.append((x, da))
            area += da
            sx += x * da
    xg = sx / area
    inercia = sum((x - xg) ** 2 * da for x, da in trozos)
    borde = max(r + t / 2 - xg, xg - (r - t / 2) * math.cos(a))
    return inercia / borde


def enganche():
    f1 = F / 2     # solo trabajan los tornillos de 0 y 180 grados
    m_tapa = f1 * (31.6 - 8)
    return [
        ("Ojal: tracción a los lados del agujero", F / ((16 - 5.5) * 8), CAPAS),
        ("Ojal: flexión del puente de arriba", flexion(F * 5.5 / 4, 8, 1.75), PLANO),
        ("Ojal: cortante del puente", 1.5 * F / (2 * 1.75 * 8), CORTE),
        ("Ojal: unión con la tapa, tirón recto", F / (16 * 8), CAPAS),
        ("Ojal: unión con la tapa, tirón a 45 grados",
         F * math.sin(math.pi / 4) / (16 * 8) + flexion(F * math.sin(math.pi / 4) * 8.25, 16, 8), CAPAS),
        ("Tapa: flexión junto al ojal (ancho eficaz 30 mm)", flexion(m_tapa, 30, 2), PLANO),
        ("Tapa CON nervio de 16 x 2 mm (propuesta)", flexion(m_tapa, 16, 4), PLANO),
        ("Tornillo: aplastamiento de la pared (1,2 mm)", f1 / (3 * 1.2), APLASTA),
        ("Tornillo: desgarro de la pared hacia arriba", f1 / (2 * (5 - 1.6) * 1.2), CORTE),
        ("Tornillo: aplastamiento de la pestaña (2 mm)", f1 / (3 * 2), APLASTA),
        ("Tornillo: desgarro de la pestaña hacia abajo", f1 / (2 * (3 - 1.6) * 2), CORTE),
        ("Pestaña: tracción y flexión en el agujero", f1 / ((14 - 3.2) * 2) + flexion(f1 * 1, 14 - 3.2, 2), CAPAS),
        ("Cuerpo: tracción de la pared (con ventanas, 60 %)", F / (0.6 * math.pi * (33**2 - 31.8**2)), CAPAS),
    ]


MASAS = {          # gramos
    "Celda 18650": 46.0,
    "Generador de alta tensión": 42.0,
    "Caja de alta tensión y su tapa (CAD)": 24.8,
    "Cada placa con sus componentes y cables (65 g / 2)": 32.5,
    "GPS y su soporte": 6.8,
    "Anillo, hilo, varillas y sus soportes": 11.7,
    "Todo lo que apoya en el separador, con él": 209.0,
    "CanSat entero (aprox.)": 325.0,
}


def inercia(gramos):
    return gramos / 1000 * A20


def veinte_g():
    sep, placa, celda = inercia(209), inercia(32.5), inercia(46)
    gen = inercia(42 + 3.5 + 4 + 24.8)
    # Pieza de pie que vuelca: momento en la base = fuerza x altura del centro de masas
    m_placa = placa * 33.5
    m_celda = celda * 32.5
    dedo = 2 * math.pi * 9.9 / 3 - 12
    return [
        ("Resalte del cuerpo: cortante (hacia abajo)", sep / (2 * math.pi * 31.8 * 2), CORTE),
        ("Separador: flexión como disco apoyado", 1.24 * sep / (math.pi * 3**2), PLANO),
        ("Tapa inferior: aplastamiento, 1 solo tornillo", inercia(25) / (3 * 1.2), APLASTA),
        ("Caja de alta tensión pegada: despegue de lado", flexion(gen * 26, 31.6, 27.6), CAPAS),
        ("Placa de lado, hacia fuera: 2 labios", flexion(m_placa, 41, 1.6), CAPAS),
        ("Placa de lado, hacia dentro: 1 labio", flexion(m_placa, 20, 1.6), CAPAS),
        ("Celda de lado: 1 dedo del alojamiento", m_celda / seccion_dedo(9.9, 1.2, dedo), CAPAS),
    ]


def tabla(filas):
    for nombre, tension, limite in filas:
        print(f"{nombre:52s} {tension:7.2f} MPa   límite {limite:4.0f}   FS = {limite / tension:6.2f}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print("ENGANCHE A 50 N")
    tabla(enganche())
    print("\nFUERZAS A 20 g")
    for nombre, g in MASAS.items():
        print(f"{nombre:52s} {g:6.1f} g   {inercia(g):5.1f} N")
    print("\nESTRUCTURA A 20 g")
    tabla(veinte_g())
