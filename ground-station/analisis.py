"""Análisis posterior del vuelo a partir del CSV de la microSD.

Uso:
    python ground-station/analisis.py vuelo.csv --calibracion calibracion.csv --v0 4500

Qué hace:
  1. Busca los ciclos del propulsor durante el DESCENSO.
  2. En cada ciclo calcula la corriente (encendido menos apagado vecino) y la densidad del aire.
  3. Ajusta una recta corriente-densidad y corrige la variación de tensión.
  4. Con una calibración en tierra CALCULA el empuje (no se mide en vuelo).
  5. Guarda gráficas PNG e informe.md en una carpeta al lado del CSV.

Formato del CSV de la microSD: líneas '# clave=valor', una fila de nombres y los datos.
"""

import argparse
import math
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np

AZUL = "#2a78d6"
NARANJA = "#eb6834"
VERDE = "#008300"
ROJO = "#c00000"

RHO0 = 1.225          # kg/m3, densidad a la que se da mu0
R_AIRE = 287.05       # J/(kg K)
R_VAPOR = 461.5       # J/(kg K)

AVISO_SIMULADO = "DATOS SIMULADOS - NO SON MEDIDAS"

COLUMNAS_VUELO = [
    "t_ms", "estado", "presion_pa", "temperatura_c", "humedad_pct", "altura_m",
    "velocidad_ms", "corriente_ua", "tension_v", "hv_in_v", "bateria_v", "tapon",
    "hv_on", "hv_estable", "motivos", "fallos", "lat_e7", "lon_e7", "satelites", "radio_on",
]
COLUMNAS_CALIBRACION = ["tension_v", "corriente_ua", "empuje_mn", "presion_pa",
                        "temperatura_c", "humedad_pct"]

MIN_CICLOS = 5
MIN_CAMBIO_DENSIDAD_PCT = 2.0
MIN_MUESTRAS = 10   # muestras mínimas en un tramo para fiarse de su media


# ---------------------------------------------------------------------------
# Física: densidad del aire húmedo (misma fórmula que atmosfera.h)
# ---------------------------------------------------------------------------
def presion_saturacion_pa(t_c):
    """Presión de vapor de saturación en Pa (fórmula de Magnus)."""
    return 611.2 * np.exp(17.62 * t_c / (243.12 + t_c))


def densidad_kgm3(p_pa, t_c, hr_pct):
    """Densidad del aire húmedo en kg/m3. Acepta números o arrays."""
    t = np.asarray(t_c, dtype=float) + 273.15
    pv = np.asarray(hr_pct, dtype=float) / 100.0 * presion_saturacion_pa(np.asarray(t_c, dtype=float))
    return (np.asarray(p_pa, dtype=float) - pv) / (R_AIRE * t) + pv / (R_VAPOR * t)


def empuje_sobre_corriente_teorico(rho, d_mm, mu0):
    """T/I teórico en mN/uA. T/I = d/mu, con mu = mu0 * RHO0 / rho."""
    mu = mu0 * RHO0 / rho                       # m2/(V s)
    return (d_mm * 1e-3) / mu * 1e-3            # N/A -> mN/uA


# ---------------------------------------------------------------------------
# Lectura de CSV
# ---------------------------------------------------------------------------
def leer_csv(ruta, columnas_obligatorias):
    """Lee un CSV con líneas '# clave=valor' de cabecera.

    Devuelve (cabecera, columnas, filas_descartadas).
    Los valores vacíos se leen como NaN. Una fila incompleta (por ejemplo, la
    última si se cortó la corriente) se descarta y se cuenta.
    """
    cabecera = {}
    nombres = None
    filas = []
    descartadas = 0
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        for linea in f:
            linea = linea.strip()
            if not linea:
                continue
            if linea.startswith("#"):
                if "=" in linea:
                    clave, valor = linea[1:].split("=", 1)
                    cabecera[clave.strip()] = valor.strip()
                continue
            partes = [p.strip() for p in linea.split(",")]
            if nombres is None:
                nombres = partes
                continue
            if len(partes) != len(nombres):
                descartadas += 1
                continue
            try:
                filas.append([float(p) if p != "" else math.nan for p in partes])
            except ValueError:
                descartadas += 1
    if nombres is None:
        raise ValueError(f"{ruta}: no hay fila de nombres de columnas")
    faltan = [c for c in columnas_obligatorias if c not in nombres]
    if faltan:
        raise ValueError(f"{ruta}: faltan las columnas {', '.join(faltan)}")
    tabla = np.array(filas, dtype=float).reshape(len(filas), len(nombres))
    columnas = {nombre: tabla[:, i] for i, nombre in enumerate(nombres)}
    return cabecera, columnas, descartadas


def es_simulado(cabecera):
    return cabecera.get("simulado", "0").strip() == "1"


# ---------------------------------------------------------------------------
# Ajustes
# ---------------------------------------------------------------------------
def ajuste_lineal(x, y):
    """Recta y = a + b x por mínimos cuadrados, con incertidumbres de los residuos."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    n = len(x)
    xm = x.mean()
    sxx = np.sum((x - xm) ** 2)
    b = np.sum((x - xm) * (y - y.mean())) / sxx
    a = y.mean() - b * xm
    gl = n - 2
    s2 = np.sum((y - a - b * x) ** 2) / gl if gl > 0 else math.nan
    var_b = s2 / sxx
    var_a = s2 * (1.0 / n + xm ** 2 / sxx)
    cov_ab = -xm * var_b
    return {"a": a, "b": b, "sigma_a": math.sqrt(var_a), "sigma_b": math.sqrt(var_b),
            "cov_ab": cov_ab, "s": math.sqrt(s2), "n": n}


def ajuste_lineal_ponderado(x, y, sigma):
    """Recta y = a + b x con pesos 1/sigma^2.

    Si los puntos se separan de la recta más de lo que dicen sus incertidumbres
    (chi2 reducido > 1), las incertidumbres de a y b se multiplican por
    sqrt(chi2 reducido). Así no se presume de más precisión de la que hay.
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    w = 1.0 / np.asarray(sigma, dtype=float) ** 2
    x0 = np.sum(w * x) / np.sum(w)      # se centra x para no perder cifras
    xc = x - x0
    s = np.sum(w)
    sx = np.sum(w * xc)
    sy = np.sum(w * y)
    sxx = np.sum(w * xc * xc)
    sxy = np.sum(w * xc * y)
    delta = s * sxx - sx ** 2
    b = (s * sxy - sx * sy) / delta
    a_c = (sxx * sy - sx * sxy) / delta          # valor de la recta en x = x0
    var_b = s / delta
    var_ac = sxx / delta
    cov_c = -sx / delta
    gl = len(x) - 2
    chi2 = float(np.sum(w * (y - a_c - b * xc) ** 2))
    chi2_red = chi2 / gl if gl > 0 else math.nan
    escala = max(1.0, math.sqrt(chi2_red)) if gl > 0 else 1.0
    # a = valor en x = 0:  a = a_c - b * x0
    a = a_c - b * x0
    var_a = var_ac + x0 ** 2 * var_b - 2 * x0 * cov_c
    cov_ab = cov_c - x0 * var_b
    return {"a": a, "b": b,
            "sigma_a": math.sqrt(var_a) * escala, "sigma_b": math.sqrt(var_b) * escala,
            "cov_ab": cov_ab * escala ** 2, "chi2_red": chi2_red, "gl": gl, "escala": escala,
            "n": len(x)}


def ajuste_origen(x, y):
    """Recta y = k x pasando por el origen. Devuelve k y su incertidumbre."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    k = np.sum(x * y) / np.sum(x * x)
    gl = len(x) - 1
    s2 = np.sum((y - k * x) ** 2) / gl if gl > 0 else math.nan
    return k, math.sqrt(s2 / np.sum(x * x))


def salida_segura():
    """Evita errores si la consola no sabe escribir algún carácter (por ejemplo µ)."""
    try:
        sys.stdout.reconfigure(errors="replace")
    except Exception:
        pass


def con_inc(valor, sigma):
    """Texto 'valor ± sigma' con 2 cifras significativas en la incertidumbre."""
    if not (math.isfinite(valor) and math.isfinite(sigma)) or sigma <= 0:
        return f"{valor:.4g}"
    dec = max(0, 1 - int(math.floor(math.log10(sigma))))
    return f"{valor:.{dec}f} ± {sigma:.{dec}f}"


# ---------------------------------------------------------------------------
# Calibración en tierra
# ---------------------------------------------------------------------------
def estimar_v0(tension, corriente):
    """Estima V0 con el modelo I = C V (V - V0): I/V = C V - C V0 es una recta.

    Devuelve (V0, incertidumbre) o None si los datos no sirven
    (hacen falta al menos 3 puntos y tensiones bien distintas).
    """
    tension = np.asarray(tension, dtype=float)
    corriente = np.asarray(corriente, dtype=float)
    if len(tension) < 3 or np.ptp(tension) < 0.05 * np.mean(tension):
        return None
    r = ajuste_lineal(tension, corriente / tension)
    if not (r["b"] > 0):
        return None
    v0 = -r["a"] / r["b"]
    var = (r["sigma_a"] ** 2 / r["b"] ** 2 + r["a"] ** 2 * r["sigma_b"] ** 2 / r["b"] ** 4
           + 2 * (-1 / r["b"]) * (r["a"] / r["b"] ** 2) * r["cov_ab"])
    if not (0 < v0 < tension.min()) or var < 0:
        return None
    return v0, math.sqrt(var)


def leer_calibracion(ruta):
    """Lee la calibración en tierra y calcula k (mN/uA) y, si se puede, V0."""
    cabecera, d, _ = leer_csv(ruta, COLUMNAS_CALIBRACION)
    cols = [d[c] for c in COLUMNAS_CALIBRACION]
    bueno = np.all([np.isfinite(c) for c in cols], axis=0) & (d["corriente_ua"] > 0)
    if bueno.sum() < 2:
        raise ValueError(f"{ruta}: hacen falta al menos 2 filas buenas")
    tension = np.abs(d["tension_v"][bueno])
    corriente = d["corriente_ua"][bueno]
    empuje = d["empuje_mn"][bueno]
    rho = densidad_kgm3(d["presion_pa"][bueno], d["temperatura_c"][bueno], d["humedad_pct"][bueno])
    k, sigma_k = ajuste_origen(corriente, empuje)
    return {
        "ruta": str(ruta), "simulado": es_simulado(cabecera), "n": int(bueno.sum()),
        "k": float(k), "sigma_k": float(sigma_k), "rho_cal": float(np.mean(rho)),
        "v0": estimar_v0(tension, corriente),
        "tension": tension, "corriente": corriente, "empuje": empuje, "rho": rho,
    }


# ---------------------------------------------------------------------------
# Ciclos del propulsor
# ---------------------------------------------------------------------------
@dataclass
class Ciclo:
    numero: int
    t_ini_s: float
    t_fin_s: float
    altura_m: float
    rho: float
    tension_v: float
    sigma_tension_v: float
    i_on: float
    sem_on: float
    i_off: float
    sem_off: float
    delta_i: float
    sigma_delta_i: float
    delta_i_corr: float = math.nan
    sigma_delta_i_corr: float = math.nan
    empuje_mn: float = math.nan
    sigma_empuje_mn: float = math.nan


def _media_y_error(valores):
    """Media y error estándar (desviación / raíz de n)."""
    n = len(valores)
    return float(np.mean(valores)), float(np.std(valores, ddof=1) / math.sqrt(n))


def buscar_ciclos(d, ventana_apagado_s=2.0):
    """Busca los ciclos en DESCENSO. Devuelve (ciclos, descartados).

    descartados es una lista de (número de ciclo, motivo).
    """
    t = d["t_ms"] / 1000.0
    corriente = d["corriente_ua"]
    encendido = np.nan_to_num(d["hv_on"], nan=0.0) == 1
    estable = np.nan_to_num(d["hv_estable"], nan=0.0) == 1
    bien = np.isfinite(corriente)
    en_descenso = d["estado"] == 2

    marca = np.concatenate(([0], (encendido & en_descenso).astype(int), [0]))
    cambios = np.diff(marca)
    inicios = np.where(cambios == 1)[0]
    finales = np.where(cambios == -1)[0]      # índice siguiente al último encendido

    ciclos = []
    descartados = []
    for i, (s, e) in enumerate(zip(inicios, finales), start=1):
        # Tramo encendido y asentado
        idx_on = np.arange(s, e)
        idx_on = idx_on[estable[idx_on] & bien[idx_on]]
        if len(idx_on) < MIN_MUESTRAS:
            descartados.append((i, "pocas muestras con el propulsor encendido y asentado"))
            continue

        # Tramos apagados vecinos (antes y después), asentados y dentro de la ventana
        apagados = []
        desde = finales[i - 2] if i > 1 else 0
        antes = np.arange(desde, s)
        antes = antes[~encendido[antes] & estable[antes] & bien[antes] & (t[antes] >= t[s] - ventana_apagado_s)]
        hasta = inicios[i] if i < len(inicios) else len(t)
        despues = np.arange(e, hasta)
        despues = despues[~encendido[despues] & estable[despues] & bien[despues]
                          & (t[despues] <= t[e - 1] + ventana_apagado_s)]
        for idx in (antes, despues):
            if len(idx) >= MIN_MUESTRAS:
                apagados.append(_media_y_error(corriente[idx]))
        if not apagados:
            descartados.append((i, "sin tramo apagado vecino con suficientes muestras"))
            continue

        # Densidad media del ciclo (con las filas que tienen presión, temperatura y humedad)
        filas = np.arange(s, e)
        con_atm = (np.isfinite(d["presion_pa"][filas]) & np.isfinite(d["temperatura_c"][filas])
                   & np.isfinite(d["humedad_pct"][filas]))
        filas = filas[con_atm]
        if len(filas) < 3:
            descartados.append((i, "sin datos de presión, temperatura y humedad"))
            continue
        rho = float(np.mean(densidad_kgm3(d["presion_pa"][filas], d["temperatura_c"][filas],
                                          d["humedad_pct"][filas])))

        i_on, sem_on = _media_y_error(corriente[idx_on])
        i_off = float(np.mean([a[0] for a in apagados]))
        sem_off = math.sqrt(sum(a[1] ** 2 for a in apagados)) / len(apagados)
        v_med, v_sem = _media_y_error(np.abs(d["tension_v"][idx_on]))
        altura = d["altura_m"][s:e]
        ciclos.append(Ciclo(
            numero=i, t_ini_s=float(t[s]), t_fin_s=float(t[e - 1]),
            altura_m=float(np.nanmean(altura)) if np.any(np.isfinite(altura)) else math.nan,
            rho=rho, tension_v=v_med, sigma_tension_v=v_sem,
            i_on=i_on, sem_on=sem_on, i_off=i_off, sem_off=sem_off,
            delta_i=i_on - i_off, sigma_delta_i=max(math.hypot(sem_on, sem_off), 1e-9),
        ))
    return ciclos, descartados


# ---------------------------------------------------------------------------
# Análisis completo
# ---------------------------------------------------------------------------
@dataclass
class Resultado:
    ruta_csv: str = ""
    carpeta: str = ""
    simulado: bool = False
    cabecera: dict = None
    n_filas: int = 0
    filas_descartadas: int = 0
    duracion_s: float = math.nan
    altura_max_m: float = math.nan
    n_ciclos_encontrados: int = 0
    ciclos: list = None
    descartados: list = None
    cambio_densidad_pct: float = math.nan
    suficiente: bool = False
    motivos: list = None
    v0: float = None
    v0_origen: str = ""
    sigma_v0: float = math.nan
    ajuste_bruto: dict = None
    ajuste_corr: dict = None
    elasticidad: tuple = None
    calibracion: dict = None
    d_mm: float = 12.0
    mu0: float = 2.1e-4
    ventana_apagado_s: float = 2.0
    graficas: list = None


def analizar(ruta_csv, calibracion=None, v0=None, d_mm=12.0, mu0=2.1e-4,
             carpeta_salida=None, ventana_apagado_s=2.0, escribir=True):
    """Hace todo el análisis. Si escribir es True, guarda las gráficas y informe.md."""
    ruta_csv = Path(ruta_csv)
    cabecera, d, descartadas = leer_csv(ruta_csv, COLUMNAS_VUELO)
    r = Resultado(ruta_csv=str(ruta_csv), cabecera=cabecera, simulado=es_simulado(cabecera),
                  n_filas=len(d["t_ms"]), filas_descartadas=descartadas, d_mm=d_mm, mu0=mu0,
                  ventana_apagado_s=ventana_apagado_s, motivos=[], graficas=[])
    if r.n_filas == 0:
        raise ValueError(f"{ruta_csv}: no hay filas de datos")
    t = d["t_ms"] / 1000.0
    r.duracion_s = float(t[-1] - t[0])
    r.altura_max_m = float(np.nanmax(d["altura_m"])) if np.any(np.isfinite(d["altura_m"])) else math.nan

    # 1. Ciclos
    r.ciclos, r.descartados = buscar_ciclos(d, ventana_apagado_s)
    r.n_ciclos_encontrados = len(r.ciclos) + len(r.descartados)
    ciclos = r.ciclos
    if ciclos:
        rhos = np.array([c.rho for c in ciclos])
        r.cambio_densidad_pct = float(100.0 * (rhos.max() - rhos.min()) / rhos.max())
    else:
        r.cambio_densidad_pct = 0.0

    # 2. ¿El vuelo permite comprobar el efecto?
    if len(ciclos) < MIN_CICLOS:
        r.motivos.append(f"hay {len(ciclos)} ciclos válidos y hacen falta al menos {MIN_CICLOS}")
    if r.cambio_densidad_pct < MIN_CAMBIO_DENSIDAD_PCT:
        r.motivos.append(f"la densidad cambia un {r.cambio_densidad_pct:.1f} % y hace falta al menos "
                         f"un {MIN_CAMBIO_DENSIDAD_PCT:g} %")
    r.suficiente = not r.motivos

    # 3. Calibración y V0
    if calibracion is not None:
        r.calibracion = leer_calibracion(calibracion)
    if v0 is not None:
        r.v0, r.v0_origen = float(v0), "dado con --v0"
    elif r.calibracion is not None and r.calibracion["v0"] is not None:
        r.v0, r.sigma_v0 = r.calibracion["v0"]
        r.v0_origen = "estimado con la calibración (recta I/V frente a V)"

    # 4. Ajustes, corrección de tensión y empuje calculado (solo si el vuelo sirve)
    if r.suficiente:
        rho = np.array([c.rho for c in ciclos])
        di = np.array([c.delta_i for c in ciclos])
        sdi = np.array([c.sigma_delta_i for c in ciclos])
        r.ajuste_bruto = ajuste_lineal_ponderado(rho, di, sdi)

        if r.v0 is not None:
            v = np.array([c.tension_v for c in ciclos])
            v_ref = float(np.mean(v))
            if np.all(v > r.v0) and v_ref > r.v0:
                factor = v_ref * (v_ref - r.v0) / (v * (v - r.v0))
                for c, f in zip(ciclos, factor):
                    c.delta_i_corr = c.delta_i * f
                    c.sigma_delta_i_corr = c.sigma_delta_i * f
                dic = np.array([c.delta_i_corr for c in ciclos])
                sdic = np.array([c.sigma_delta_i_corr for c in ciclos])
                r.ajuste_corr = ajuste_lineal_ponderado(rho, dic, sdic)
                r.ajuste_corr["v_ref"] = v_ref
            else:
                r.motivos.append("V0 es mayor que la tensión medida: no se corrige la tensión")

        ajuste = r.ajuste_corr or r.ajuste_bruto
        i_med = float(np.mean([c.delta_i_corr if r.ajuste_corr else c.delta_i for c in ciclos]))
        rho_med = float(np.mean(rho))
        elasticidad = ajuste["b"] * rho_med / i_med
        r.elasticidad = (elasticidad, abs(elasticidad) * ajuste["sigma_b"] / abs(ajuste["b"])
                         if ajuste["b"] != 0 else math.nan)

        if r.calibracion is not None:
            k, sk, rho_cal = r.calibracion["k"], r.calibracion["sigma_k"], r.calibracion["rho_cal"]
            for c in ciclos:
                c.empuje_mn = k * c.delta_i * c.rho / rho_cal
                rel = math.hypot(sk / k, c.sigma_delta_i / c.delta_i) if c.delta_i != 0 else math.nan
                c.sigma_empuje_mn = abs(c.empuje_mn) * rel

    # 5. Salida
    if escribir:
        carpeta = Path(carpeta_salida) if carpeta_salida else ruta_csv.parent / (ruta_csv.stem + "_analisis")
        carpeta.mkdir(parents=True, exist_ok=True)
        r.carpeta = str(carpeta)
        r.graficas = dibujar_graficas(r, d, carpeta)
        (carpeta / "informe.md").write_text(escribir_informe(r), encoding="utf-8")
    return r


# ---------------------------------------------------------------------------
# Gráficas
# ---------------------------------------------------------------------------
def nueva_figura(titulo, xlabel, ylabel, simulado):
    """Una figura con un solo eje Y. Si los datos son simulados, lo avisa bien grande."""
    from matplotlib.figure import Figure
    fig = Figure(figsize=(9, 5.4))
    ax = fig.add_subplot(111)
    ax.set_title(titulo, fontsize=11)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(True, color="#d9d9d9", linewidth=0.7)
    ax.set_axisbelow(True)
    if simulado:
        fig.text(0.5, 0.985, AVISO_SIMULADO, color=ROJO, fontsize=16, fontweight="bold",
                 ha="center", va="top")
        fig.subplots_adjust(top=0.82, bottom=0.12, left=0.10, right=0.96)
    else:
        fig.subplots_adjust(top=0.90, bottom=0.12, left=0.10, right=0.96)
    return fig, ax


def guardar(fig, carpeta, nombre):
    ruta = Path(carpeta) / nombre
    fig.savefig(ruta, dpi=110)
    return nombre


def dibujar_graficas(r, d, carpeta):
    """Dibuja las gráficas PNG y devuelve la lista de nombres de archivo."""
    t = d["t_ms"] / 1000.0
    ciclos = r.ciclos
    sim = r.simulado
    nombres = []

    def sombrear(ax):
        for c in ciclos:
            ax.axvspan(c.t_ini_s, c.t_fin_s, color=NARANJA, alpha=0.18, linewidth=0)

    def zona_ciclos(ax):
        if ciclos:
            ax.set_xlim(ciclos[0].t_ini_s - 5, ciclos[-1].t_fin_s + 5)

    fig, ax = nueva_figura("Altura durante el vuelo (zonas naranja: propulsor encendido)",
                           "Tiempo desde el arranque (s)", "Altura sobre el suelo (m)", sim)
    ax.plot(t, d["altura_m"], color=AZUL, linewidth=1.3)
    sombrear(ax)
    nombres.append(guardar(fig, carpeta, "01_altura.png"))

    fig, ax = nueva_figura("Corriente medida (zonas naranja: propulsor encendido)",
                           "Tiempo desde el arranque (s)", "Corriente (µA)", sim)
    ax.plot(t, d["corriente_ua"], color=AZUL, linewidth=0.8)
    sombrear(ax)
    zona_ciclos(ax)
    nombres.append(guardar(fig, carpeta, "02_corriente.png"))

    fig, ax = nueva_figura("Tensión del propulsor, en valor absoluto",
                           "Tiempo desde el arranque (s)", "Tensión (V)", sim)
    ax.plot(t, np.abs(d["tension_v"]), color=VERDE, linewidth=0.8)
    sombrear(ax)
    zona_ciclos(ax)
    nombres.append(guardar(fig, carpeta, "03_tension.png"))

    if not r.suficiente:
        return nombres

    rho = np.array([c.rho for c in ciclos])
    xs = np.linspace(rho.min(), rho.max(), 50)

    def grafica_ajuste(titulo, ylabel, y, sy, ajuste, nombre):
        fig, ax = nueva_figura(titulo, "Densidad del aire húmedo (kg/m³)", ylabel, sim)
        ax.errorbar(rho, y, yerr=sy, fmt="o", color=AZUL, capsize=3, label="Un punto por ciclo")
        ax.plot(xs, ajuste["a"] + ajuste["b"] * xs, color=NARANJA, linewidth=2,
                label=f"Ajuste: pendiente = {con_inc(ajuste['b'], ajuste['sigma_b'])} µA por kg/m³")
        ax.legend(loc="best", fontsize=9)
        return guardar(fig, carpeta, nombre)

    nombres.append(grafica_ajuste(
        "Corriente del propulsor frente a la densidad (sin corregir la tensión)",
        "Corriente encendido − apagado (µA)",
        [c.delta_i for c in ciclos], [c.sigma_delta_i for c in ciclos],
        r.ajuste_bruto, "04_corriente_vs_densidad.png"))

    if r.ajuste_corr is not None:
        nombres.append(grafica_ajuste(
            f"Corriente corregida a {r.ajuste_corr['v_ref']:.0f} V frente a la densidad",
            "Corriente corregida (µA)",
            [c.delta_i_corr for c in ciclos], [c.sigma_delta_i_corr for c in ciclos],
            r.ajuste_corr, "05_corriente_corregida_vs_densidad.png"))

    if r.calibracion is not None:
        fig, ax = nueva_figura("Empuje CALCULADO (no medido) frente a la densidad",
                               "Densidad del aire húmedo (kg/m³)", "Empuje calculado (mN)", sim)
        ax.errorbar(rho, [c.empuje_mn for c in ciclos], yerr=[c.sigma_empuje_mn for c in ciclos],
                    fmt="o", color=NARANJA, capsize=3)
        ax.text(0.02, 0.04, "CALCULADO con T = k·I·(ρ/ρcal), NO medido en vuelo.\n"
                            "No demuestra la hipótesis.", transform=ax.transAxes, fontsize=10,
                color=ROJO, fontweight="bold", va="bottom")
        nombres.append(guardar(fig, carpeta, "06_empuje_calculado.png"))

        fig, ax = nueva_figura("Empuje entre corriente (T/I) frente a la densidad: calibración y teoría",
                               "Densidad del aire húmedo (kg/m³)", "T/I (mN/µA)", sim)
        cal = r.calibracion
        rr = np.linspace(min(rho.min(), cal["rho_cal"]) * 0.98, max(rho.max(), cal["rho_cal"]) * 1.02, 50)
        ax.plot(rr, empuje_sobre_corriente_teorico(rr, r.d_mm, r.mu0), color=VERDE, linewidth=2,
                label=f"Teoría: T/I = d/µ  (d = {r.d_mm:g} mm, µ0 = {r.mu0:.2e} m²/(V s))")
        ax.plot(rr, cal["k"] * rr / cal["rho_cal"], color=AZUL, linestyle="--", linewidth=1.5,
                label="Suposición usada en vuelo: T/I proporcional a ρ")
        ax.errorbar([cal["rho_cal"]], [cal["k"]], yerr=[cal["sigma_k"]], fmt="o", color=NARANJA,
                    capsize=4, markersize=8, label="Medida en tierra (calibración)")
        ax.legend(loc="best", fontsize=9)
        nombres.append(guardar(fig, carpeta, "07_empuje_sobre_corriente.png"))
    return nombres


# ---------------------------------------------------------------------------
# Informe
# ---------------------------------------------------------------------------
def escribir_informe(r):
    L = []
    L.append("# Informe de análisis del vuelo")
    L.append("")
    if r.simulado:
        L.append("> **DATOS SIMULADOS. Los números de este informe NO son medidas.**")
        L.append("> Los ha generado un programa con un modelo. Sirven para probar el análisis, "
                 "no para sacar conclusiones sobre el propulsor.")
        L.append("")
    if r.calibracion is not None and r.calibracion["simulado"]:
        L.append("> **La calibración usada también es SIMULADA.** El empuje y k de este informe no son medidas.")
        L.append("")
    L.append("> **EL EMPUJE EN VUELO SE CALCULA, NO SE MIDE.** En vuelo solo se miden la corriente y la tensión. "
             "El empuje se calcula con la corriente y con una calibración hecha en tierra, suponiendo que "
             "T/I es proporcional a la densidad. Esa suposición es justo la hipótesis que se quiere comprobar. "
             "Por eso **el empuje calculado en vuelo no demuestra la hipótesis**. "
             "La prueba de verdad es el ensayo de empuje en la campana de vacío (`ensayo_vacio.py`).")
    L.append("")

    L.append("## 1. Datos")
    L.append("")
    L.append(f"- Archivo: `{Path(r.ruta_csv).name}`")
    L.append(f"- Filas leídas: {r.n_filas} (descartadas por estar incompletas o mal escritas: {r.filas_descartadas})")
    L.append(f"- Duración: {r.duracion_s:.1f} s")
    L.append(f"- Altura máxima: {r.altura_max_m:.1f} m")
    if r.cabecera:
        L.append("- Cabecera del archivo: " + "; ".join(f"{k}={v}" for k, v in r.cabecera.items()))
    L.append("")

    L.append("## 2. Ciclos del propulsor en DESCENSO")
    L.append("")
    L.append(f"- Ciclos encontrados: {r.n_ciclos_encontrados}")
    L.append(f"- Ciclos válidos: {len(r.ciclos)}")
    for numero, motivo in r.descartados:
        L.append(f"- Ciclo {numero} descartado: {motivo}")
    L.append(f"- Cambio de densidad entre ciclos: {r.cambio_densidad_pct:.2f} %")
    L.append("")
    L.append("Cómo se calcula cada ciclo:")
    L.append("")
    L.append("- Corriente del ciclo = media con el propulsor encendido (`hv_on=1` y `hv_estable=1`) "
             "menos la media de los tramos apagados vecinos (también con `hv_estable=1`, "
             f"a menos de {r.ventana_apagado_s:g} s del ciclo).")
    L.append("- Error = error estándar de cada media (desviación entre raíz de n). "
             "Las muestras seguidas pueden estar relacionadas, así que es una estimación optimista.")
    L.append("- Densidad = media del ciclo del aire húmedo, con presión, temperatura y humedad.")
    L.append("")

    L.append("## 3. ¿Este vuelo permite comprobar el efecto?")
    L.append("")
    if r.suficiente:
        L.append(f"Sí se puede mirar la corriente. Hay {len(r.ciclos)} ciclos válidos (mínimo {MIN_CICLOS}) y la densidad "
                 f"cambia un {r.cambio_densidad_pct:.1f} % (mínimo {MIN_CAMBIO_DENSIDAD_PCT:g} %). "
                 "Con esto se puede ver si la corriente cambia con la densidad. "
                 "El empuje, en cambio, solo se puede comprobar en la campana de vacío.")
    else:
        L.append("**El vuelo no permite comprobar el efecto.** Motivos:")
        L.append("")
        for m in r.motivos:
            L.append(f"- {m}")
        L.append("")
        L.append(f"Hacen falta al menos {MIN_CICLOS} ciclos válidos y un cambio de densidad de al menos "
                 f"{MIN_CAMBIO_DENSIDAD_PCT:g} %. No se calcula ningún ajuste ni empuje, "
                 "porque no se podría interpretar. La hipótesis se debe responder con el ensayo en la campana de vacío.")
    L.append("")

    if r.suficiente:
        L.append("## 4. Corriente frente a densidad")
        L.append("")
        b = r.ajuste_bruto
        L.append("Ajuste lineal ponderado (pesos 1/σ²) de la corriente del ciclo frente a la densidad:")
        L.append("")
        L.append(f"- Pendiente: **{con_inc(b['b'], b['sigma_b'])} µA por (kg/m³)**")
        L.append(f"- Valor en ρ = 0: {con_inc(b['a'], b['sigma_a'])} µA (es solo el punto de la recta, sin significado físico)")
        L.append(f"- χ² reducido: {b['chi2_red']:.2f} con {b['gl']} grados de libertad")
        if b["escala"] > 1:
            L.append(f"- Los puntos se separan de la recta más de lo que dicen sus errores. "
                     f"Las incertidumbres se han multiplicado por {b['escala']:.2f}.")
        L.append("")
        L.append("![Corriente frente a densidad](04_corriente_vs_densidad.png)")
        L.append("")

        L.append("## 5. Corrección por la tensión")
        L.append("")
        if r.ajuste_corr is not None:
            c = r.ajuste_corr
            L.append("La tensión cambia un poco de un ciclo a otro y eso cambia la corriente. "
                     "Con el modelo I = C·µ·V·(V−V0) se lleva cada ciclo a la tensión media "
                     f"({c['v_ref']:.0f} V) multiplicando por V̄(V̄−V0) / (V(V−V0)).")
            L.append("")
            L.append(f"- V0 = {r.v0:.0f} V" + (f" ± {r.sigma_v0:.0f} V" if math.isfinite(r.sigma_v0) else "")
                     + f" ({r.v0_origen})")
            L.append(f"- Pendiente corregida: **{con_inc(c['b'], c['sigma_b'])} µA por (kg/m³)**")
            L.append(f"- χ² reducido: {c['chi2_red']:.2f} con {c['gl']} grados de libertad")
            if c["escala"] > 1:
                L.append(f"- Incertidumbres multiplicadas por {c['escala']:.2f}.")
            L.append("")
            L.append("![Corriente corregida](05_corriente_corregida_vs_densidad.png)")
        else:
            L.append("No se ha corregido la tensión porque no hay V0. "
                     "Se puede dar con `--v0` o estimar con una calibración en tierra con varias tensiones.")
        L.append("")
        if r.elasticidad is not None:
            e, se = r.elasticidad
            L.append(f"Dicho de otra forma: la corriente cambia un {e:.2f} ± {se:.2f} % por cada 1 % de cambio de densidad. "
                     "Si solo cambiase la movilidad (µ proporcional a 1/ρ) y V0 fuese constante, saldría −1. "
                     "Pero V0 también depende de la densidad, así que −1 no es una predicción exacta. "
                     "Este número es solo una referencia.")
            L.append("")

        L.append("## 6. Empuje CALCULADO (no medido)")
        L.append("")
        L.append("> **Recuerda: este empuje es un cálculo, no una medida. No demuestra la hipótesis.**")
        L.append("")
        if r.calibracion is not None:
            cal = r.calibracion
            L.append(f"- Calibración en tierra: `{Path(cal['ruta']).name}`, {cal['n']} filas, "
                     f"densidad media ρcal = {cal['rho_cal']:.4f} kg/m³")
            L.append(f"- k = T/I medido en tierra (recta por el origen): **{con_inc(cal['k'], cal['sigma_k'])} mN/µA**")
            L.append("- Fórmula usada en vuelo: T = k · I · (ρ / ρcal)")
            L.append("- Incertidumbre de T: combina la de k y la de la corriente del ciclo. "
                     "No incluye el error de la densidad ni el de la suposición T/I ∝ ρ.")
            L.append("")
            L.append("![Empuje calculado](06_empuje_calculado.png)")
        else:
            L.append("No se calcula el empuje porque falta la calibración en tierra (`--calibracion archivo.csv`).")
        L.append("")

        L.append("## 7. Comparación con la teoría")
        L.append("")
        L.append(f"Teoría: T/I = d/µ, con µ = µ0·ρ0/ρ, d = {r.d_mm:g} mm y µ0 = {r.mu0:.2e} m²/(V s) "
                 f"a ρ0 = {RHO0} kg/m³.")
        L.append("")
        if r.calibracion is not None:
            cal = r.calibracion
            teo = float(empuje_sobre_corriente_teorico(cal["rho_cal"], r.d_mm, r.mu0))
            razon = cal["k"] / teo
            L.append(f"- T/I teórico a ρcal = {cal['rho_cal']:.4f} kg/m³: {teo:.4f} mN/µA")
            L.append(f"- T/I medido en tierra (k): {con_inc(cal['k'], cal['sigma_k'])} mN/µA")
            L.append(f"- Medido / teórico = {con_inc(razon, cal['sigma_k'] / teo)}")
            L.append("")
            L.append("Esta comparación usa solo la calibración en tierra a una densidad. "
                     "En vuelo T/I se ha supuesto proporcional a ρ, así que no hay un T/I medido en vuelo con el que comparar. "
                     "Que T/I cambie de verdad con ρ lo dirá el ensayo de vacío.")
            L.append("")
            L.append("![T/I frente a densidad](07_empuje_sobre_corriente.png)")
        else:
            L.append("Sin calibración no se puede comparar con la teoría.")
        L.append("")

    L.append("## Límites de este análisis")
    L.append("")
    L.append("- La corriente y la tensión sí se miden en vuelo. El empuje no.")
    L.append("- Con pocos ciclos o poco cambio de densidad, la humedad, el viento o la tensión pueden "
             "explicar lo que se ve tan bien como la densidad.")
    L.append("- La densidad se calcula con el sensor de presión, temperatura y humedad, con sus propios errores.")
    L.append("- Los errores estándar suponen muestras independientes.")
    L.append("")

    if r.ciclos:
        L.append("## Tabla de ciclos")
        L.append("")
        L.append("| Ciclo | t (s) | Altura (m) | ρ (kg/m³) | V (V) | I encendido (µA) | I apagado (µA) | ΔI (µA) | ΔI corregida (µA) | T calculado (mN) |")
        L.append("|---|---|---|---|---|---|---|---|---|---|")
        for c in r.ciclos:
            corr = f"{c.delta_i_corr:.3f}" if math.isfinite(c.delta_i_corr) else "-"
            emp = f"{c.empuje_mn:.3f}" if math.isfinite(c.empuje_mn) else "-"
            L.append(f"| {c.numero} | {c.t_ini_s:.1f} | {c.altura_m:.1f} | {c.rho:.4f} | {c.tension_v:.0f} | "
                     f"{c.i_on:.3f} ± {c.sem_on:.3f} | {c.i_off:.3f} ± {c.sem_off:.3f} | "
                     f"{c.delta_i:.3f} ± {c.sigma_delta_i:.3f} | {corr} | {emp} |")
        L.append("")
    L.append("## Gráficas")
    L.append("")
    for g in r.graficas:
        L.append(f"- `{g}`")
    L.append("")
    return "\n".join(L)


# ---------------------------------------------------------------------------
# Línea de órdenes
# ---------------------------------------------------------------------------
def main(argumentos=None):
    p = argparse.ArgumentParser(description="Análisis del CSV de la microSD de un vuelo.")
    p.add_argument("csv", help="CSV de la microSD (real o simulado)")
    p.add_argument("--calibracion", help="CSV de la calibración en tierra")
    p.add_argument("--v0", type=float, help="tensión de arranque V0 en voltios")
    p.add_argument("--d-mm", type=float, default=12.0, help="separación hilo-anillo en mm (12)")
    p.add_argument("--mu0", type=float, default=2.1e-4,
                   help="movilidad a 1.225 kg/m3 en m2/(V s) (2.1e-4)")
    p.add_argument("--salida", help="carpeta de salida (por defecto, al lado del CSV)")
    p.add_argument("--ventana-apagado", type=float, default=2.0,
                   help="segundos de tramo apagado que se usan a cada lado del ciclo (2)")
    a = p.parse_args(argumentos)
    salida_segura()
    try:
        r = analizar(a.csv, calibracion=a.calibracion, v0=a.v0, d_mm=a.d_mm, mu0=a.mu0,
                     carpeta_salida=a.salida, ventana_apagado_s=a.ventana_apagado)
    except (OSError, ValueError) as error:
        print(f"Error: {error}")
        return 1
    if r.simulado:
        print("*** DATOS SIMULADOS: los números NO son medidas ***")
    print(f"Ciclos válidos: {len(r.ciclos)} de {r.n_ciclos_encontrados}")
    print(f"Cambio de densidad: {r.cambio_densidad_pct:.2f} %")
    if r.suficiente:
        print(f"Pendiente corriente-densidad: {con_inc(r.ajuste_bruto['b'], r.ajuste_bruto['sigma_b'])} µA/(kg/m3)")
        if r.ajuste_corr:
            print(f"Pendiente corregida:          {con_inc(r.ajuste_corr['b'], r.ajuste_corr['sigma_b'])} µA/(kg/m3)")
    else:
        print("EL VUELO NO PERMITE COMPROBAR EL EFECTO: " + "; ".join(r.motivos))
    print("El empuje en vuelo es CALCULADO, no medido: no demuestra la hipótesis.")
    print(f"Informe y gráficas en: {r.carpeta}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
