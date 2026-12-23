"""Paracaídas: cálculo, patrón a tamaño real en 4 hojas A4 y hoja de costura -> documentos/imprimir/paracaidas.pdf

Uso:  .venv/Scripts/python.exe tools/imprimir_paracaidas.py

Fórmula (fuerza de rozamiento del aire):  F = 1/2 · rho · Cd · A · v^2.
En la velocidad límite el rozamiento iguala al peso (F = m·g), y de ahí:
    v = raiz( 2·m·g / (rho·Cd·A) )        A = 2·m·g / (rho·Cd·v^2)
Todo lo que se imprime sale de los números de este archivo: si cambia la masa, el Cd o la velocidad, se vuelve a ejecutar.

Valores de partida (cada uno con su origen):
  g = 9,81 m/s2                      medido en el mundo entero
  rho = 1,2 kg/m3                    densidad del aire usada en el manual (el aire estándar al nivel del mar da 1,225)
  Cd = 0,8                           SUPUESTO (círculo plano, PDR y manual): hay que confirmarlo con el ensayo de caída
  m = 300 a 350 g                    requisito R2 de las bases (con paracaídas)
  v = 8 a 12 m/s                     requisito R8 de las bases; la especificación prevé 9 m/s
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from matplotlib.patches import Circle, Rectangle  # noqa: E402
from imprimir_comun import (GRIS, NEGRO, ROJO, SALIDA, alto_tabla, caja, casilla, guardar_pdf, nueva_pagina, rotulo, tabla, texto)  # noqa: E402

G, RHO, CD = 9.81, 1.2, 0.8
M_MIN, M_MAX, M_DIS = 0.300, 0.350, 0.325      # kg; M_DIS es el centro de la ventana de R2 (la masa de diseño es una elección nuestra)
V_MIN, V_MAX, V_DIS = 8.0, 12.0, 9.0           # m/s
D_ABERTURA = 0.040                             # m, abertura central (decisión de diseño, supuesta)
MARGEN = 0.010                                 # m, margen de costura (dobladillo doble de 5 + 5 mm)
N_CUERDAS = 8
ANCHO_TELA = 1.35                              # m (encargo y guía de montaje; la lista de materiales dice piezas de 155 x 91 cm)
G_M2 = (40.0, 48.0)                            # g/m2: guía de montaje (40) y lista de materiales / masa.csv (48)
PDR = dict(area=0.09, diam=0.34, cd=0.8)       # PDR y guía de componentes: unos 0,09 m2, 34 cm, Cd 0,8


def area(m, v, cd=CD, rho=RHO):
    return 2 * m * G / (rho * cd * v ** 2)


def velocidad(m, a, cd=CD, rho=RHO):
    return math.sqrt(2 * m * G / (rho * cd * a))


def diametro(a):
    return 2 * math.sqrt(a / math.pi)


def coma(x, d=1):
    return f"{x:.{d}f}".replace(".", ",")


A_DIS = area(M_DIS, V_DIS)
D_EF = diametro(A_DIS)                                   # diámetro del círculo con el área que frena
D0 = math.sqrt(D_EF ** 2 + D_ABERTURA ** 2)              # diámetro acabado: se compensa la tela que quita la abertura
D0 = round(D0, 3)
D_CORTE = D0 + 2 * MARGEN
A_TELA = math.pi * D_CORTE ** 2 / 4
A_EFECTIVA = math.pi * D0 ** 2 / 4 - math.pi * D_ABERTURA ** 2 / 4
L_UTIL = D0                                              # SUPUESTO: longitud útil de cada cuerda = diámetro acabado (regla habitual 1 a 1,5 D)
HOLGURA_CUERDA = 0.060                                   # m en cada extremo para lazada y nudo (supuesto, a probar)
L_CORTE = L_UTIL + 2 * HOLGURA_CUERDA
L_TOTAL = N_CUERDAS * L_CORTE + 0.15                     # + 15 cm entre giratorio y mosquetón
N_EN_FILA = int(ANCHO_TELA // D_CORTE)
AVANCE_ESCALONADO = D_CORTE * math.sqrt(3) / 2


def tabla_areas():
    filas = [["Masa", "8 m/s", "9 m/s", "10 m/s", "12 m/s"]]
    for m in (0.300, M_DIS, 0.350):
        fila = [f"{m * 1000:.0f} g"]
        for v in (8, 9, 10, 12):
            a = area(m, v)
            fila.append(f"{coma(a, 3)} m² · Ø {coma(diametro(a) * 100)} cm")
        filas.append(fila)
    return filas


def tabla_velocidades(d_cm=None):
    a = A_EFECTIVA
    filas = [["Masa", "Cd 0,6", "Cd 0,8 (supuesto)", "Cd 1,0"]]
    celdas = {}
    for i, m in enumerate((0.300, M_DIS, 0.350), 1):
        fila = [f"{m * 1000:.0f} g"]
        for j, cd in enumerate((0.6, 0.8, 1.0), 1):
            v = velocidad(m, a, cd)
            fila.append(f"{coma(v)} m/s")
            celdas[(i, j)] = V_MIN <= v <= V_MAX
        filas.append(fila)
    fila = ["325 g, ρ = 1,0 (más alto)"]
    for j, cd in enumerate((0.6, 0.8, 1.0), 1):
        v = velocidad(M_DIS, a, cd, rho=1.0)
        fila.append(f"{coma(v)} m/s")
        celdas[(4, j)] = V_MIN <= v <= V_MAX
    filas.append(fila)
    return filas, celdas


# ----------------------------------------------------------------------------
# Página de cálculo
# ----------------------------------------------------------------------------
def encabezado(ax, titulo, sub, color="#00838f"):
    caja(ax, 0, 0, ax.ancho, 22.0, fc=color, ec="none")
    rotulo(ax, 12.0, 11.5, titulo, pt=17, color="white", negrita=True)
    rotulo(ax, 12.0, 18.0, sub, pt=9.5, color="white")
    rotulo(ax, ax.ancho - 12.0, 11.5, "Newton_CanSat", pt=10, color="white", ha="right", negrita=True)


def pie(ax, n, total):
    rotulo(ax, 12.0, ax.alto - 8.0, "Generado por tools/imprimir_paracaidas.py. Cd supuesto: confirmar con el ensayo de caída.", pt=6.5, color=GRIS)
    rotulo(ax, ax.ancho - 12.0, ax.alto - 8.0, f"Página {n} de {total}", pt=7, color=GRIS, ha="right")


def hoja_calculo(total):
    fig, ax = nueva_pagina()
    encabezado(ax, "Paracaídas: cuánta tela hace falta", "Velocidad de caída entre 8 y 12 m/s con 300 a 350 g · cálculo y contraste con el PDR")
    y = 28.0
    y = texto(ax, 12, y, "**Idea.** Cuando el CanSat cae, el aire lo frena con una fuerza que crece con el cuadrado de la velocidad. La velocidad deja de subir cuando esa fuerza iguala al peso: es la **velocidad límite**. Si queremos que sea de unos 9 m/s, hay que elegir bien el tamaño de la tela.", 186, pt=10) + 2
    caja(ax, 12, y, 186, 27, fc="#e0f7fa", ec="#00838f")
    texto(ax, 15, y + 2, "**Fuerza de rozamiento:**  F = ½ · ρ · Cd · A · v²\n**Velocidad límite** (F = m · g):  v = √( 2·m·g / (ρ·Cd·A) )\n**Área necesaria:**  A = 2·m·g / (ρ·Cd·v²)      **Diámetro:**  D = 2·√(A / π)", 180, pt=10.5, interlineado=1.5)
    y += 29
    y = texto(ax, 12, y, f"m = masa (kg) · g = 9,81 m/s² · ρ = densidad del aire = 1,2 kg/m³ (la del manual; con aire más ligero, en altura, cae algo más deprisa) · Cd = coeficiente de arrastre (sin unidades) = **{coma(CD)} SUPUESTO** para un círculo plano · A = área de tela (m²) · v = velocidad (m/s).", 186, pt=9) + 3
    rotulo(ax, 12, y + 3, "1. Qué área vale para 8 a 12 m/s (Cd = 0,8)", pt=11.5, negrita=True)
    y += 6
    y = tabla(ax, 12, y, tabla_areas(), [28, 39.5, 39.5, 39.5, 39.5], pt=8.5) + 2
    a_max, a_min = area(M_MAX, V_MIN), area(M_MIN, V_MAX)
    y = texto(ax, 12, y, f"El caso más exigente por abajo (350 g y 8 m/s) pide **{coma(a_max, 3)} m²** (Ø {coma(diametro(a_max) * 100)} cm); por arriba (300 g y 12 m/s), **{coma(a_min, 3)} m²** (Ø {coma(diametro(a_min) * 100)} cm). Cualquier área entre las dos cumple para esa pareja de extremos; elegir una a un extremo deja sin margen al otro.", 186, pt=9) + 3
    rotulo(ax, 12, y + 3, "2. Diseño elegido y contraste con el PDR", pt=11.5, negrita=True)
    y += 6
    a350 = area(0.350, V_DIS)
    filas = [["", "m", "v", "A", "Ø del círculo", "Cd"],
             ["PDR / guía de componentes", "350 g", "9 m/s", f"{coma(PDR['area'], 2)} m² (da {coma(a350, 4)} m²)", f"{coma(PDR['diam'] * 100, 0)} cm", "0,8"],
             ["Este diseño", f"{M_DIS * 1000:.0f} g", "9 m/s", f"{coma(A_DIS, 4)} m²", f"{coma(D_EF * 100)} cm", "0,8"]]
    y = tabla(ax, 12, y, filas, [44, 16, 16, 52, 38, 20], pt=8.5) + 2
    y = texto(ax, 12, y, f"Con la misma fórmula, el PDR sale bien: 2·0,35·9,81 / (1,2·0,8·81) = {coma(a350, 4)} m² ≈ 0,09 m², Ø {coma(diametro(a350) * 100)} cm. La diferencia con este diseño es solo la masa: el PDR calcula con 350 g (el máximo) y aquí se toma 325 g, el centro de 300-350 g (la masa nominal estimada del CanSat es 312 g; con las piezas impresas de Onshape, unos 325 g). **Sin contradicción importante entre los dos.**", 186, pt=9) + 3
    rotulo(ax, 12, y + 3, "3. La abertura central", pt=11.5, negrita=True)
    y += 6
    y = texto(ax, 12, y, f"Lleva una abertura central de Ø {coma(D_ABERTURA * 100, 0)} cm (decisión de diseño, supuesta): deja salir aire y reduce el balanceo (manual). Quita {coma(math.pi * D_ABERTURA ** 2 / 4 * 1e4, 1)} cm² de tela, así que se compensa: Ø acabado = √(Ø² + abertura²) = √({coma(D_EF * 100, 1)}² + {coma(D_ABERTURA * 100, 0)}²) = **{coma(D0 * 100)} cm**. Con el margen de costura de {coma(MARGEN * 1000, 0)} mm por lado, el **círculo se corta a Ø {coma(D_CORTE * 100)} cm** (tela: {coma(A_TELA * 1e4, 0)} cm²; con 40 g/m² pesa {coma(A_TELA * G_M2[0], 1)} g y con 48 g/m², {coma(A_TELA * G_M2[1], 1)} g).", 186, pt=9) + 3
    rotulo(ax, 12, y + 3, f"4. Cómo cambia la velocidad si el Cd real no es 0,8 (con este diseño, A = {coma(A_EFECTIVA, 4)} m²)", pt=11.5, negrita=True)
    y += 6
    filas, ok = tabla_velocidades()
    colores = {}
    y0 = y
    y = tabla(ax, 12, y, filas, [58, 42, 44, 42], pt=8.5) + 1
    # marcar en rojo las celdas fuera de 8-12 m/s
    yy = y0 + alto_tabla(filas[:1], [58, 42, 44, 42], 8.5)
    for i in range(1, len(filas)):
        h = alto_tabla([filas[i]], [58, 42, 44, 42], 8.5)
        for j in range(1, 4):
            if not ok[(i, j)]:
                caja(ax, 12 + 58 + (j - 1) * 0 + sum([42, 44, 42][:j - 1]), yy, [42, 44, 42][j - 1], h, fc="#ffcdd2", ec="none", z=0.5)
        yy += h
    vmin = min(velocidad(M_MIN, A_EFECTIVA, 1.0), velocidad(M_MIN, A_EFECTIVA, 0.6))
    y = texto(ax, 12, y, f"v ∝ 1/√Cd: si el Cd real es 0,6 el paracaídas frena menos y la velocidad sube un 15 %; si es 1,0, baja un 11 %. Fondo rojo = fuera de 8 a 12 m/s. Con 300 g y Cd 1,0 el diseño baja a {coma(velocidad(M_MIN, A_EFECTIVA, 1.0))} m/s: **por debajo de 8**, así que hay que **medir el Cd antes de dar el tamaño por bueno** (ficha de ensayo de la última página).", 186, pt=9) + 3
    y = texto(ax, 12, y, f"Duración (a 9 m/s): 500 m en {coma(500 / 9, 0)} s y 1.000 m en {coma(1000 / 9, 0)} s, por debajo de los 120 s recomendados. **Cd = supuesto, no medido. Tamaño definitivo: [PENDIENTE: ensayo de caída].**", 186, pt=9, color=ROJO)
    pie(ax, 1, total)
    return fig


# ----------------------------------------------------------------------------
# Patrón en 4 hojas A4 apaisadas
# ----------------------------------------------------------------------------
MARG = 8.0                       # mm que no se imprime en el borde (según la impresora)
TILE_W, TILE_H = 297.0 - 2 * MARG, 210.0 - 2 * MARG
SOLAPE = 12.0
PASO_X, PASO_Y = TILE_W - SOLAPE, TILE_H - SOLAPE
GRID_W, GRID_H = 2 * TILE_W - SOLAPE, 2 * TILE_H - SOLAPE
CX, CY = GRID_W / 2, GRID_H / 2
NOMBRES = {(0, 0): "A1", (1, 0): "A2", (0, 1): "B1", (1, 1): "B2"}


def hoja_tile(col, fila, n, total):
    fig, ax = nueva_pagina(apaisada=True)
    gx0, gy0 = col * PASO_X, fila * PASO_Y
    L = lambda gx, gy: (MARG + gx - gx0, MARG + gy - gy0)
    clip = Rectangle((MARG, MARG), TILE_W, TILE_H, transform=ax.transData)
    # área imprimible y solapes
    caja(ax, MARG, MARG, TILE_W, TILE_H, ec="#bbbbbb", lw=0.4, ls=(0, (2, 2)))
    if col == 0:
        caja(ax, MARG + PASO_X, MARG, SOLAPE, TILE_H, fc="#ececec", ec="none", z=0)
    else:
        caja(ax, MARG, MARG, SOLAPE, TILE_H, fc="#ececec", ec="none", z=0)
    if fila == 0:
        caja(ax, MARG, MARG + PASO_Y, TILE_W, SOLAPE, fc="#ececec", ec="none", z=0)
    else:
        caja(ax, MARG, MARG, TILE_W, SOLAPE, fc="#ececec", ec="none", z=0)

    def circ(r, **kw):
        c = Circle(L(CX, CY), r, fc="none", **kw)
        ax.add_patch(c)
        c.set_clip_path(clip)

    r_corte, r0, rv = D_CORTE * 500, D0 * 500, D_ABERTURA * 500
    circ(r_corte, ec=NEGRO, lw=1.3, zorder=5)                      # línea de corte
    circ(r0, ec="#1565c0", lw=0.9, ls=(0, (6, 3)), zorder=4)       # línea de dobladillo (diámetro acabado)
    circ(rv, ec=NEGRO, lw=1.3, zorder=5)                           # abertura central: se corta
    circ(rv + 10.0, ec="#2e7d32", lw=0.8, ls=(0, (2, 2)), zorder=4)  # refuerzo de la abertura
    # ejes de doblez cada 90 grados y cruz central
    for ang in (0, 90):
        dx, dy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        xs, ys = zip(L(CX - dx * r_corte, CY - dy * r_corte), L(CX + dx * r_corte, CY + dy * r_corte))
        ln, = ax.plot(xs, ys, color="#999999", lw=0.5, ls=(0, (1, 3)), zorder=3)
        ln.set_clip_path(clip)
    # 8 puntos de cuerda
    for k in range(N_CUERDAS):
        ang = math.radians(-90 + k * 360 / N_CUERDAS)
        px, py = CX + (r0 - 15.0) * math.cos(ang), CY + (r0 - 15.0) * math.sin(ang)
        x, y = L(px, py)
        for rr, ls in ((15.0, (0, (2, 2))),):
            c = Circle((x, y), rr, fc="none", ec="#c62828", lw=0.8, ls=ls, zorder=4)
            ax.add_patch(c)
            c.set_clip_path(clip)
        for dx, dy in ((4, 0), (0, 4)):
            ln, = ax.plot([x - dx, x + dx], [y - dy, y + dy], color="#c62828", lw=0.8, zorder=4)
            ln.set_clip_path(clip)
        if MARG < x < MARG + TILE_W and MARG < y < MARG + TILE_H:
            rotulo(ax, x + 2.5, y - 2.0, f"C{k + 1}", pt=7, color="#c62828", negrita=True)
    # cruces de registro en los solapes
    cruces = [(PASO_X + SOLAPE / 2, 10.0), (PASO_X + SOLAPE / 2, PASO_Y + SOLAPE / 2), (PASO_X + SOLAPE / 2, GRID_H - 10.0),
              (10.0, PASO_Y + SOLAPE / 2), (GRID_W - 10.0, PASO_Y + SOLAPE / 2)]
    for gx, gy in cruces:
        x, y = L(gx, gy)
        if MARG + 1 < x < MARG + TILE_W - 1 and MARG + 1 < y < MARG + TILE_H - 1:
            ax.plot([x - 6, x + 6], [y, y], color=NEGRO, lw=0.7, zorder=8)
            ax.plot([x, x], [y - 6, y + 6], color=NEGRO, lw=0.7, zorder=8)
            ax.add_patch(Circle((x, y), 2.0, fc="none", ec=NEGRO, lw=0.7, zorder=8))
    # centro
    x, y = L(CX, CY)
    ax.plot([x - 5, x + 5], [y, y], color=NEGRO, lw=0.7, zorder=8)
    ax.plot([x, x], [y - 5, y + 5], color=NEGRO, lw=0.7, zorder=8)
    # rótulos de hoja y vecinos
    rotulo(ax, MARG + 16, MARG + 8, f"Hoja {NOMBRES[(col, fila)]} · patrón del paracaídas (3 de 5: ver página 6)".replace("3 de 5: ver página 6", f"página {n} de {total}"), pt=10, negrita=True)
    rotulo(ax, MARG + 16, MARG + 14, "Imprimir al 100 %. Unir las 4 hojas por las cruces de los solapes (zona gris) y pegar con cinta.", pt=7.5)
    veci = []
    if col == 0:
        veci.append(f"→ pegar con {NOMBRES[(1, fila)]}")
    else:
        veci.append(f"← pegar con {NOMBRES[(0, fila)]}")
    veci.append(f"{'↓' if fila == 0 else '↑'} pegar con {NOMBRES[(col, 1 - fila)]}")
    rotulo(ax, MARG + 16, MARG + 20, "   ".join(veci), pt=7.5, color=GRIS)
    # regla de comprobación: 100 mm
    yr = MARG + TILE_H - 6.0
    xr = MARG + 14.0
    ax.plot([xr, xr + 100], [yr, yr], color=NEGRO, lw=1.0, solid_capstyle="butt", zorder=9)
    for i in range(0, 101, 10):
        ax.plot([xr + i, xr + i], [yr - 2.5, yr], color=NEGRO, lw=0.7, zorder=9)
    rotulo(ax, xr, yr + 4.2, "Esta raya mide 100 mm. Si no, la escala está mal.", pt=7)
    # leyenda en la hoja A1 (esquina fuera del círculo)
    if (col, fila) == (0, 0):
        yy = MARG + 36.0
        xl = MARG + 16.0
        items = [(NEGRO, "-", f"CORTAR: Ø {coma(D_CORTE * 100)} cm"), ("#1565c0", "--", f"Dobladillo (acabado Ø {coma(D0 * 100)} cm)"), (NEGRO, "-", f"Abertura central Ø {coma(D_ABERTURA * 100, 0)} cm: cortar"),
                 ("#2e7d32", ":", "Refuerzo de cinta (anillo)"), ("#c62828", ":", "C1 a C8: parche de cuerda Ø 30 mm")]
        for col_, ls, tx in items:
            ax.plot([xl, xl + 10], [yy, yy], color=col_, lw=1.2, ls={"-": "-", "--": (0, (4, 2)), ":": (0, (1, 2))}[ls])
            rotulo(ax, xl + 12, yy + 1.0, tx, pt=7.5)
            yy += 5.0
    fig.axes[0].set_clip_on(True)
    return fig


# ----------------------------------------------------------------------------
# Hoja de costura
# ----------------------------------------------------------------------------
def hoja_costura(n, total):
    fig, ax = nueva_pagina()
    encabezado(ax, "Hoja de costura del paracaídas", f"Circular de Ø {coma(D0 * 100)} cm con abertura central y {N_CUERDAS} cuerdas · una sesión de 1-2 h · guía de montaje, apartado 12", "#ad1457")
    y = 28.0
    y = texto(ax, 12, y, "No sustituye a la guía (apartado 12): indica el orden de trabajo. Responsable del paracaídas en el reparto del equipo: Jorge Lozano. Con el mentor cerca (cortar y sellar con calor).", 186, pt=9.5, color=GRIS) + 2
    rotulo(ax, 12, y + 3, "Material", pt=11.5, negrita=True)
    y += 6
    mat = [f"Tela ripstop de nailon de **135 cm de ancho** (encargo). La lista de materiales dice piezas de 155 × 91 cm a 48 g/m² y la guía 1,35 m a 40 g/m²: **[PENDIENTE: confirmar cuál se compra]**",
           f"Cuerda de 1,5 a 2 mm con rotura ≥ 100 N: {coma(L_TOTAL)} m (la lista trae 30 m de paracord de 2 mm) · 1 giratorio de pesca y 1 mosquetón pequeño, ambos de 50 N o más",
           "Cinta adhesiva para velas, hilo fuerte de nailon o poliéster, aguja y tijeras, rotulador, regla, cinta adhesiva, soldador o cortador térmico (con el mentor)"]
    for s in mat:
        casilla(ax, 13, y + 0.4, 3.4)
        y = texto(ax, 19, y, s, 178, pt=9) + 1.2
    y += 2
    rotulo(ax, 12, y + 3, f"Dónde se corta en la tela de {coma(ANCHO_TELA * 100, 0)} cm de ancho", pt=11.5, negrita=True)
    y += 6
    # diagrama de la tela a escala 0,28
    k = 0.50  # mm de dibujo por cm de tela
    wt, ht = ANCHO_TELA * 100 * k, (D_CORTE * 100 * 2 + 4) * k
    caja(ax, 14, y, wt, ht, fc="#fce4ec", ec=NEGRO)
    for i in range(N_EN_FILA):
        ax.add_patch(Circle((14 + (i + 0.5) * D_CORTE * 100 * k, y + (D_CORTE * 100 / 2 + 1) * k), D_CORTE * 50 * k, fc="white" if i else "#fff59d", ec=NEGRO, lw=0.8))
        rotulo(ax, 14 + (i + 0.5) * D_CORTE * 100 * k, y + (D_CORTE * 50 + 1) * k + 1, str(i + 1), pt=9, ha="center", negrita=True)
    for i in range(N_EN_FILA - 1):
        ax.add_patch(Circle((14 + (i + 1.0) * D_CORTE * 100 * k, y + (D_CORTE * 150 + 3) * k), D_CORTE * 50 * k, fc="white", ec=NEGRO, lw=0.8, ls=(0, (3, 2))))
    ax.annotate("", xy=(14, y + ht + 3), xytext=(14 + wt, y + ht + 3), arrowprops=dict(arrowstyle="<->", lw=0.8))
    rotulo(ax, 14 + wt / 2, y + ht + 7.5, f"{coma(ANCHO_TELA * 100, 0)} cm de ancho de tela", pt=7.5, ha="center")
    xt = 14 + wt + 8
    wtxt = 198 - xt
    ty = y
    ty = texto(ax, xt, ty, "**1** = el paracaídas · **2 y 3** = discos de repuesto o de prueba · discos de rayas = más repuestos en una segunda fila.", wtxt, pt=8.5) + 1.5
    ty = texto(ax, xt, ty, f"Cada disco es de Ø {coma(D_CORTE * 100)} cm. En {coma(ANCHO_TELA * 100, 0)} cm caben **{N_EN_FILA} en fila** ({N_EN_FILA} × {coma(D_CORTE * 100)} = {coma(N_EN_FILA * D_CORTE * 100)} cm; un cuarto no cabe).", wtxt, pt=8.5) + 1.5
    ty = texto(ax, xt, ty, f"**El corte se adelanta {coma(D_CORTE * 100)} cm** a lo largo del rollo por cada fila de discos, o {coma(AVANCE_ESCALONADO * 100)} cm por fila si se colocan al tresbolillo (cada fila entre los huecos de la anterior).", wtxt, pt=8.5) + 1.5
    ty = texto(ax, xt, ty, f"Un solo paracaídas gasta {coma(D_CORTE * 100)} × 135 cm = {coma(D_CORTE * ANCHO_TELA, 2)} m² de rollo, pero el disco solo tiene {coma(A_TELA, 3)} m². Si la tela fuese la de 91 cm de la lista de materiales, caben solo **{int(0.91 // D_CORTE)}** en fila.", wtxt, pt=8.5)
    y = max(y + ht + 10, ty) + 2
    rotulo(ax, 12, y + 3, "Pasos", pt=11.5, negrita=True)
    y += 6
    pasos = [
        f"Imprime las 4 hojas del patrón al 100 % y comprueba que la raya de 100 mm mide 100 mm. Pégalas por las cruces. **Está bien si** el disco mide {coma(D_CORTE * 100)} cm en dos direcciones (±2 mm).",
        f"Pon el patrón sobre la tela (con alfileres o cinta) y marca el contorno de **corte** (Ø {coma(D_CORTE * 100)} cm), la abertura (Ø {coma(D_ABERTURA * 100, 0)} cm) y los 8 puntos C1 a C8. Corta.",
        "El nailon se deshilacha: **sella el borde con calor** (soldador o cortador térmico, con el mentor; nunca llama sobre la tela puesta sobre algo que arda) o cose un dobladillo.",
        f"Abertura central: refuerza con un anillo de cinta de velas por **las dos caras** (unos 10 mm más allá del borde del agujero, el círculo verde del patrón) y una pasada de hilo.",
        f"Dobladillo del borde: dobla {coma(MARGEN * 500, 0)} mm hacia dentro y otros {coma(MARGEN * 500, 0)} mm (así se gastan los {coma(MARGEN * 1000, 0)} mm de margen) y cose a 3 mm del doblez. **Está bien si** queda un disco de Ø {coma(D0 * 100)} cm.",
        "Parches de refuerzo en C1 a C8 (círculos rojos, Ø 30 mm): cinta de velas por las dos caras en cada punto. **Error típico:** coser solo el borde de la tela (manual).",
        f"Corta {N_CUERDAS} cuerdas de **{coma(L_CORTE * 100, 0)} cm** ({coma(L_UTIL * 100, 0)} cm útiles + {coma(HOLGURA_CUERDA * 100, 0)} cm en cada extremo para lazada y nudo; supuesto, a probar). **Están bien si** miden lo mismo (±2 mm): cuerdas distintas inclinan el paracaídas.",
        "Cose cada cuerda a su parche con una lazada y un cuadrado con X (unos 20 × 20 mm). Une las 8 cuerdas al giratorio y este al mosquetón. Sujeta la antena de 165 mm a una cuerda.",
        "Ensayo de R7: cuelga **5,1 kg** (50 N) del paracaídas atado al enganche del CanSat durante 1 minuto. **Está bien si** no se suelta ni se rompe nada. Haz foto o vídeo.",
        "Pliega y comprueba que, junto a la antena, queda dentro de los **45 mm** por encima de la lata (R1) y que nada sobresale por los lados. **[PENDIENTE: enganche y plegado]**",
    ]
    for p in pasos:
        casilla(ax, 13, y + 0.4, 3.6)
        y = texto(ax, 19, y, p, 179, pt=9) + 1.6
    y += 2
    rotulo(ax, 12, y + 3, "Cuerdas, tela y masa", pt=11.5, negrita=True)
    y += 6
    filas = [["Dato", "Valor", "Origen"],
             ["Número de cuerdas", f"{N_CUERDAS} (cada 45°)", "Supuesto habitual: reparte la carga; 50 N / 8 = 6,3 N por cuerda"],
             ["Longitud útil", f"{coma(L_UTIL * 100, 0)} cm = 1 × Ø acabado", "Supuesto (regla práctica de 1 a 1,5 veces el diámetro)"],
             ["Cuerda total", f"{coma(L_TOTAL)} m de 5 m de la lista", f"{N_CUERDAS} × {coma(L_CORTE * 100, 0)} cm + 15 cm de giratorio a mosquetón"],
             ["Masa de la tela", f"{coma(A_TELA * G_M2[0], 1)} g (40 g/m²) o {coma(A_TELA * G_M2[1], 1)} g (48 g/m²)", "Calculado; masa.csv supone 4,4 g y 15 g de paracaídas y enganche en total"]]
    y = tabla(ax, 12, y, filas, [40, 60, 86], pt=8.5)
    pie(ax, n, total)
    return fig


def hoja_ensayo(n, total):
    fig, ax = nueva_pagina()
    encabezado(ax, "Ensayo de caída: medir el Cd real", "Con un peso de la misma masa y forma, no con el CanSat · antes del 20 de febrero (manual, apartado 6)", "#4527a0")
    y = 28.0
    y = texto(ax, 12, y, "**Para qué.** El Cd de 0,8 es un supuesto. Con esta hoja se mide la velocidad real y se saca el Cd real, y con él se corrige el tamaño. Lugar autorizado por el centro, con el mentor y la zona de abajo cerrada.", 186, pt=9.5) + 2
    pasos = ["Escala vertical visible y grabación a 60 imágenes por segundo o más, de lado y desde lejos.",
             "Deja pasar los primeros metros (sin frenar hacen falta 4 m para llegar a 9 m/s).",
             "Mide el tiempo t en los últimos 5 m: **v = 5 / t**. A 9 m/s son 0,56 s; una imagen de error en cada extremo es un 4 %.",
             "Diez caídas. Anota si abre, si gira y si se balancea."]
    for p in pasos:
        casilla(ax, 13, y + 0.4, 3.6)
        y = texto(ax, 19, y, p, 179, pt=9.5) + 1.2
    y += 2
    caja(ax, 12, y, 186, 24, fc="#ede7f6", ec="#4527a0")
    texto(ax, 15, y + 2, f"**Cd real = 2·m·g / (ρ·A·v²)**, con m en kg, g = 9,81, ρ = 1,2 kg/m³ y A = {coma(A_EFECTIVA, 4)} m² (el diseño de este PDF).\n**Tamaño nuevo:** Ø nuevo = Ø antiguo · v / v objetivo (con v objetivo = 9 m/s). Ejemplo: Ø {coma(D0 * 100)} cm y 11 m/s → {coma(D0 * 100 * 11 / 9)} cm.", 180, pt=9.5, interlineado=1.5)
    y += 27
    filas = [["Caída", "Masa (g)", "Tiempo en 5 m (s)", "v = 5/t (m/s)", "Cd real", "¿Abre?", "Giro y balanceo"]]
    for i in range(1, 11):
        filas.append([str(i), "", "", "", "", "", ""])
    filas.append(["Media", "", "", "", "", "", ""])
    y = tabla(ax, 12, y, filas, [16, 22, 34, 30, 22, 22, 40], pt=9.5, relleno=2.6)
    y += 4
    texto(ax, 12, y, "Resultado: Cd medio = ______  ·  v media = ______ m/s  ·  ¿dentro de 8 a 12 m/s con 300 y con 350 g? ______  ·  Tamaño corregido = Ø ______ cm.   **[PENDIENTE: nadie ha hecho este ensayo todavía.]**", 186, pt=9.5)
    pie(ax, n, total)
    return fig


def generar():
    total = 7
    figs = [hoja_calculo(total)]
    for i, (col, fila) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1))):
        figs.append(hoja_tile(col, fila, 2 + i, total))
    figs.append(hoja_costura(6, total))
    figs.append(hoja_ensayo(7, total))
    return figs


def main():
    ruta = guardar_pdf(SALIDA / "paracaidas.pdf", generar(), "Paracaídas del CanSat: cálculo, patrón 1:1 y hoja de costura (Newton_CanSat)", "Paracaídas")
    print("Escrito", ruta)
    print(f"A_dis={A_DIS:.4f} m2 D_ef={D_EF * 100:.2f} cm D0={D0 * 100:.1f} cm Dcorte={D_CORTE * 100:.1f} cm A_efectiva={A_EFECTIVA:.4f} cuerda_corte={L_CORTE * 100:.0f} cm total={L_TOTAL:.2f} m")


if __name__ == "__main__":
    main()
