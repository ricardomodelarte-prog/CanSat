"""Análisis del ensayo de empuje en la campana de vacío.

Uso:
    python ground-station/ensayo_vacio.py ensayo.csv

El CSV tiene las mismas columnas que la calibración, pero medido a varias presiones:
    tension_v,corriente_ua,empuje_mn,presion_pa,temperatura_c,humedad_pct
(las líneas que empiezan por # se ignoran, salvo '# simulado=1').

Qué hace:
  - Calcula T/I (mN/µA) y la densidad del aire de cada fila.
  - Ajusta T/I = a·ρ^n (recta en escala logarítmica) y da n con su incertidumbre.
  - La teoría dice n = 1, porque T/I = d/µ y µ = µ0·ρ0/ρ.
Guarda una gráfica y informe_ensayo.md en una carpeta al lado del CSV.

Esta es la prueba que sí MIDE el empuje. El vuelo solo lo calcula.
"""

import argparse
import math
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np

import analisis
from analisis import AZUL, NARANJA, VERDE, ROJO


@dataclass
class ResultadoEnsayo:
    ruta_csv: str
    simulado: bool
    n_filas: int
    n_densidades: int
    rho: np.ndarray
    t_sobre_i: np.ndarray
    n: float
    sigma_n: float
    a: float
    sigma_a: float
    s_log: float
    compatible_con_1: bool
    carpeta: str = ""


def analizar_ensayo(ruta_csv, d_mm=12.0, mu0=2.1e-4, carpeta_salida=None, escribir=True):
    ruta_csv = Path(ruta_csv)
    cabecera, d, _ = analisis.leer_csv(ruta_csv, analisis.COLUMNAS_CALIBRACION)
    cols = [d[c] for c in analisis.COLUMNAS_CALIBRACION]
    bueno = np.all([np.isfinite(c) for c in cols], axis=0) & (d["corriente_ua"] > 0) & (d["empuje_mn"] > 0)
    if bueno.sum() < 3:
        raise ValueError(f"{ruta_csv}: hacen falta al menos 3 filas buenas (corriente y empuje positivos)")
    rho = analisis.densidad_kgm3(d["presion_pa"][bueno], d["temperatura_c"][bueno], d["humedad_pct"][bueno])
    t_i = d["empuje_mn"][bueno] / d["corriente_ua"][bueno]
    if np.ptp(rho) < 0.005 * rho.mean():
        raise ValueError("la densidad casi no cambia entre filas: no se puede ajustar n")

    # ln(T/I) = ln(a) + n ln(rho)
    aj = analisis.ajuste_lineal(np.log(rho), np.log(t_i))
    a = math.exp(aj["a"])
    r = ResultadoEnsayo(
        ruta_csv=str(ruta_csv), simulado=analisis.es_simulado(cabecera), n_filas=int(bueno.sum()),
        n_densidades=len(np.unique(np.round(rho, 3))), rho=rho, t_sobre_i=t_i,
        n=aj["b"], sigma_n=aj["sigma_b"], a=a, sigma_a=a * aj["sigma_a"], s_log=aj["s"],
        compatible_con_1=abs(aj["b"] - 1.0) <= 2 * aj["sigma_b"],
    )
    if escribir:
        carpeta = Path(carpeta_salida) if carpeta_salida else ruta_csv.parent / (ruta_csv.stem + "_ensayo")
        carpeta.mkdir(parents=True, exist_ok=True)
        r.carpeta = str(carpeta)
        dibujar(r, carpeta, d_mm, mu0)
        (carpeta / "informe_ensayo.md").write_text(informe(r, d_mm, mu0), encoding="utf-8")
    return r


def dibujar(r, carpeta, d_mm, mu0):
    fig, ax = analisis.nueva_figura("Empuje entre corriente (T/I) frente a la densidad, en la campana de vacío",
                                    "Densidad del aire húmedo (kg/m³)", "T/I (mN/µA)", r.simulado)
    ax.plot(r.rho, r.t_sobre_i, "o", color=AZUL, label="Medidas del ensayo")
    xs = np.linspace(r.rho.min(), r.rho.max(), 50)
    ax.plot(xs, r.a * xs ** r.n, color=NARANJA, linewidth=2,
            label=f"Ajuste: T/I = a·ρ^n con n = {analisis.con_inc(r.n, r.sigma_n)}")
    ax.plot(xs, analisis.empuje_sobre_corriente_teorico(xs, d_mm, mu0), color=VERDE, linewidth=2,
            linestyle="--", label="Teoría: T/I = d/µ (n = 1)")
    ax.legend(loc="best", fontsize=9)
    fig.savefig(Path(carpeta) / "ensayo_vacio.png", dpi=110)


def informe(r, d_mm, mu0):
    L = ["# Informe del ensayo en la campana de vacío", ""]
    if r.simulado:
        L += ["> **DATOS SIMULADOS. Los números de este informe NO son medidas.**", ""]
    L += [
        "## Qué se ha hecho",
        "",
        f"- Archivo: `{Path(r.ruta_csv).name}`",
        f"- Filas buenas: {r.n_filas}, con {r.n_densidades} densidades distintas",
        f"- Intervalo de densidad: de {r.rho.min():.4f} a {r.rho.max():.4f} kg/m³ "
        f"({100 * (r.rho.max() - r.rho.min()) / r.rho.max():.1f} %)",
        "- Para cada fila: T/I = empuje / corriente, y densidad del aire húmedo con presión, temperatura y humedad.",
        "- Ajuste: ln(T/I) = ln(a) + n·ln(ρ), por mínimos cuadrados.",
        "",
        "## Resultado",
        "",
        f"- **n = {analisis.con_inc(r.n, r.sigma_n)}**",
        f"- a = {analisis.con_inc(r.a, r.sigma_a)} (mN/µA por (kg/m³)^n)",
        f"- Dispersión de los puntos alrededor del ajuste: {100 * r.s_log:.1f} % en T/I",
        "",
        "## Comparación con la teoría",
        "",
        f"La teoría (T/I = d/µ, µ = µ0·ρ0/ρ, d = {d_mm:g} mm, µ0 = {mu0:.2e} m²/(V s)) dice n = 1.",
        "",
    ]
    z = (r.n - 1.0) / r.sigma_n if r.sigma_n > 0 else math.nan
    if r.compatible_con_1:
        L.append(f"El valor medido está a {abs(z):.1f} incertidumbres de 1 (menos de 2): "
                 "**es compatible con n = 1**. Eso no prueba que la teoría sea cierta, "
                 "solo que estos datos no la contradicen.")
    else:
        L.append(f"El valor medido está a {abs(z):.1f} incertidumbres de 1 (más de 2): "
                 "**no es compatible con n = 1**. Hay que revisar el ensayo y la teoría.")
    L += [
        "",
        "![T/I frente a densidad](ensayo_vacio.png)",
        "",
        "## Límites",
        "",
        "- La incertidumbre sale de la dispersión de los puntos. Es más fiable con más puntos y más densidades.",
        "- No incluye errores sistemáticos de la balanza ni de los sensores.",
        "- Para que T/I solo dependa de la densidad, la tensión del propulsor debe ser la misma en todo el ensayo.",
        "- La densidad llega a la campana de vacío cambiando la presión; hay que dejar que la temperatura y la humedad se asienten.",
        "",
    ]
    return "\n".join(L)


def main(argumentos=None):
    p = argparse.ArgumentParser(description="Análisis del ensayo de empuje en la campana de vacío.")
    p.add_argument("csv", help="CSV del ensayo (mismas columnas que la calibración)")
    p.add_argument("--d-mm", type=float, default=12.0, help="separación hilo-anillo en mm (12)")
    p.add_argument("--mu0", type=float, default=2.1e-4, help="movilidad a 1.225 kg/m3 en m2/(V s) (2.1e-4)")
    p.add_argument("--salida", help="carpeta de salida (por defecto, al lado del CSV)")
    a = p.parse_args(argumentos)
    analisis.salida_segura()
    try:
        r = analizar_ensayo(a.csv, a.d_mm, a.mu0, a.salida)
    except (OSError, ValueError) as error:
        print(f"Error: {error}")
        return 1
    if r.simulado:
        print("*** DATOS SIMULADOS: los números NO son medidas ***")
    print(f"n = {analisis.con_inc(r.n, r.sigma_n)}   (la teoría dice n = 1)")
    print("Compatible con n = 1" if r.compatible_con_1 else "NO compatible con n = 1")
    print(f"Informe y gráfica en: {r.carpeta}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
