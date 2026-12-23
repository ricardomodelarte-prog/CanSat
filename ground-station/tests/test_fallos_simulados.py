"""Pruebas de los fallos simulados (simulador.py --fallo ...). Se ejecutan con:
    python -m pytest ground-station/tests

Todos los datos son SIMULADOS. Comprueban que cada fallo se nota donde debe y que sin fallo
todo sigue igual.
"""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import analisis
import protocolo
import simulador


def vuelo(fallo=None, altura=300.0, semilla=4):
    v = simulador.VueloSimulado(altura, semilla, fallo=fallo, perdidas=0.0, corruptas=0.0)
    tramas = v.correr_hasta_el_final()
    return v, tramas


def test_fallo_desconocido_da_error():
    with pytest.raises(ValueError):
        simulador.VueloSimulado(300, 1, fallo="inventado")


def test_sin_fallo_el_propulsor_cicla_y_las_banderas_estan_bien():
    v, tramas = vuelo()
    assert any(t.banderas & protocolo.B_HV_ON for t in tramas)
    assert all(t.banderas & protocolo.B_TAPON and t.banderas & protocolo.B_BME_OK for t in tramas)
    assert v.maquina.estado == 3


def test_perdida_de_radio_corta_solo_la_radio_y_la_sd_lo_tiene_todo():
    v = simulador.VueloSimulado(300.0, 4, fallo="perdida-radio", perdidas=0.0, corruptas=0.0)
    tramas, lineas = [], []
    while not v.terminado:                       # como el receptor: una trama y su linea cada segundo
        tramas.append(v.avanzar_un_segundo())
        lineas.append(v.linea_de_radio(tramas[-1]))
    perdidas = [i for i, linea in enumerate(lineas) if linea is None]
    assert len(perdidas) == int(simulador.PERDIDA_RADIO_DURACION_S)      # 25 tramas
    assert perdidas == list(range(perdidas[0], perdidas[0] + len(perdidas)))   # seguidas
    # La microSD no se entera: durante el corte sigue habiendo 50 muestras por segundo
    corte_ini = (v.t_caida + simulador.PERDIDA_RADIO_INICIO_S) * 1000
    corte_fin = corte_ini + simulador.PERDIDA_RADIO_DURACION_S * 1000
    en_el_corte = [f for f in v.filas_sd if corte_ini <= f[0] < corte_fin]
    assert len(en_el_corte) == 50 * int(simulador.PERDIDA_RADIO_DURACION_S)
    assert any(t.banderas & protocolo.B_HV_ON for t in tramas)


def test_sin_fallo_no_se_pierde_ninguna_trama_si_las_perdidas_son_cero():
    v = simulador.VueloSimulado(300.0, 4, perdidas=0.0, corruptas=0.0)
    lineas = []
    while not v.terminado:
        lineas.append(v.linea_de_radio(v.avanzar_un_segundo()))
    assert all(linea is not None for linea in lineas)


def test_sin_tapon_nunca_enciende_y_lo_dice_la_bandera(tmp_path):
    v, tramas = vuelo("sin-tapon")
    assert v.maquina.estado == 3                       # el vuelo se detecta bien
    assert not any(t.banderas & protocolo.B_HV_ON for t in tramas)
    assert not any(t.banderas & protocolo.B_TAPON for t in tramas)
    ruta = simulador.escribir_sd_csv(tmp_path / "v_SIMULADO.csv", 300, 4, fallo="sin-tapon")
    _, d, _ = analisis.leer_csv(ruta, analisis.COLUMNAS_VUELO)
    assert np.all(d["tapon"] == 0) and np.all(d["hv_on"] == 0)


def test_bme_colgado_congela_altura_y_no_pasa_a_descenso(tmp_path):
    v, tramas = vuelo("bme-colgado")
    assert v.maquina.estado == 1                       # se queda en ASCENSO
    assert not any(t.banderas & protocolo.B_HV_ON for t in tramas)
    colgadas = [t for t in tramas if not t.banderas & protocolo.B_BME_OK]
    assert len(colgadas) > 60
    assert len({round(t.altura_m, 3) for t in colgadas[5:]}) == 1       # altura clavada
    assert len({round(t.presion_pa, 3) for t in colgadas[5:]}) == 1     # presion clavada
    assert 90 < colgadas[-1].altura_m < 120


def test_el_nombre_del_fallo_no_se_escribe_en_el_csv(tmp_path):
    for fallo in simulador.FALLOS:
        ruta = simulador.escribir_sd_csv(tmp_path / f"{fallo}_SIMULADO.csv", 150, 2, fallo=fallo)
        cabecera = [l for l in ruta.read_text(encoding="utf-8").splitlines() if l.startswith("#")]
        assert any("fallo_simulado=si" in l for l in cabecera)
        assert not any(fallo in l for l in cabecera)
        assert any("SIMULADO" in l for l in cabecera)


def test_sin_fallo_el_csv_no_cambia_de_cabecera(tmp_path):
    ruta = simulador.escribir_sd_csv(tmp_path / "v_SIMULADO.csv", 150, 2)
    assert "fallo_simulado" not in ruta.read_text(encoding="utf-8")


def test_receptor_simulado_acepta_fallo():
    rx = simulador.ReceptorSimulado(altura_max=150, semilla=1, aceleracion=1000, fallo="sin-tapon")
    assert rx.vuelo.fallo == "sin-tapon"
