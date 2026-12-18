"""Pruebas de la estación de tierra. Se ejecutan con:  python -m pytest ground-station/tests"""

import math
import queue
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import analisis
import ensayo_vacio
import protocolo
import recepcion
import simulador

# Vector real generado por el código C++ del firmware
HEX_REAL = "434e0102010240e20100c8afd20450c3cb1194fc350c0500201c13000084d717803c36fe0800cc13"
HEX_APAGAR = "434e4bb40100ad15"


# ---------------------------------------------------------------------------
# Protocolo
# ---------------------------------------------------------------------------
def test_id_equipo_se_lee_de_config_h():
    assert protocolo.ID_EQUIPO == 0x4E43


def test_vector_real_del_cpp():
    t = protocolo.decodificar(bytes.fromhex(HEX_REAL))
    assert t is not None
    assert t.secuencia == 513
    assert t.estado == 2
    assert t.banderas == protocolo.B_HV_ON | protocolo.B_TAPON | protocolo.B_BME_OK
    assert protocolo.nombres_banderas(t.banderas) == ["TAPON", "HV_ON", "BME_OK"]
    assert t.tiempo_ms == 123456
    assert t.presion_pa == 90000
    assert t.temperatura_c == pytest.approx(12.34)
    assert t.humedad_pct == 40
    assert t.altura_m == pytest.approx(455.5)
    assert t.velocidad_ms == pytest.approx(-8.76)
    assert t.corriente_on_ua == pytest.approx(31.25)
    assert t.corriente_off_ua == pytest.approx(0.05)
    assert t.tension_v == 7200
    assert t.bateria_v == pytest.approx(3.9)
    assert t.lat_e7 == 400000000 and t.lon_e7 == -30000000
    assert t.satelites == 8


def test_codificar_da_el_mismo_vector_del_cpp():
    t = protocolo.decodificar(bytes.fromhex(HEX_REAL))
    assert protocolo.codificar(t).hex() == HEX_REAL


def test_ida_y_vuelta():
    t = protocolo.Telemetria(
        secuencia=65535, estado=3, banderas=0x7FF, tiempo_ms=4_000_000_000, presion_pa=101326.0,
        temperatura_c=-12.5, humedad_pct=99.5, altura_m=-3.2, velocidad_ms=-9.01,
        corriente_on_ua=-0.5, corriente_off_ua=0.0, tension_v=8000, bateria_v=4.18,
        lat_e7=-123456789, lon_e7=987654321, satelites=12)
    r = protocolo.decodificar(protocolo.codificar(t))
    assert r.secuencia == 65535 and r.estado == 3 and r.banderas == 0x7FF
    assert r.tiempo_ms == 4_000_000_000
    assert r.presion_pa == 101326.0
    assert r.temperatura_c == pytest.approx(-12.5)
    assert r.humedad_pct == 99.5
    assert r.altura_m == pytest.approx(-3.2)
    assert r.velocidad_ms == pytest.approx(-9.01)
    assert r.corriente_on_ua == pytest.approx(-0.5)
    assert r.tension_v == 8000
    assert r.bateria_v == pytest.approx(4.18)
    assert r.lat_e7 == -123456789 and r.lon_e7 == 987654321 and r.satelites == 12


def test_valores_sin_dato_son_nan():
    r = protocolo.decodificar(protocolo.codificar(protocolo.Telemetria()))
    for campo in ("presion_pa", "temperatura_c", "humedad_pct", "altura_m", "velocidad_ms",
                  "corriente_on_ua", "corriente_off_ua", "tension_v", "bateria_v"):
        assert math.isnan(getattr(r, campo)), campo


def test_crc_malo_se_rechaza():
    malo = bytearray.fromhex(HEX_REAL)
    malo[12] ^= 0x01
    assert protocolo.decodificar(bytes(malo)) is None
    assert "CRC" in protocolo.comprobar_trama(bytes(malo))


def test_otro_equipo_se_rechaza():
    otro = bytearray.fromhex(HEX_REAL)
    otro[0] = 0x99
    crc = protocolo.crc16(bytes(otro[:38]))        # CRC bien puesto: solo falla el equipo
    otro[38], otro[39] = crc & 0xFF, crc >> 8
    assert protocolo.decodificar(bytes(otro)) is None
    assert "otro equipo" in protocolo.comprobar_trama(bytes(otro))


def test_largo_incorrecto_se_rechaza():
    buena = bytes.fromhex(HEX_REAL)
    assert protocolo.decodificar(buena[:39]) is None
    assert protocolo.decodificar(buena + b"\x00") is None
    assert protocolo.decodificar(b"") is None


def test_orden_de_apagar():
    assert protocolo.codificar_apagar(1).hex() == HEX_APAGAR
    assert protocolo.es_apagar(bytes.fromhex(HEX_APAGAR))
    malo = bytearray.fromhex(HEX_APAGAR)
    malo[4] ^= 1
    assert not protocolo.es_apagar(bytes(malo))
    assert not protocolo.es_apagar(bytes.fromhex(HEX_APAGAR)[:7])


def test_lineas_del_receptor():
    r = protocolo.interpretar_linea(f"T,-80.5,9.25,{HEX_REAL}\r\n")
    assert r[0] == "trama" and r[1] == -80.5 and r[2] == 9.25 and r[3].hex() == HEX_REAL
    assert protocolo.interpretar_linea("# hola") == ("info", "hola")
    assert protocolo.interpretar_linea("K,3") == ("kill", 3)
    assert protocolo.interpretar_linea("T,1,2")[0] == "error"
    assert protocolo.interpretar_linea("T,1,2,zz")[0] == "error"
    assert protocolo.interpretar_linea("")[0] == "vacia"


# ---------------------------------------------------------------------------
# Tramas perdidas
# ---------------------------------------------------------------------------
def test_perdidas_sin_saltos():
    c = protocolo.ContadorPerdidas()
    for s in (10, 11, 12, 13):
        c.nueva(s)
    assert c.perdidas == 0 and c.recibidas == 4


def test_perdidas_con_saltos():
    c = protocolo.ContadorPerdidas()
    for s in (1, 2, 5, 6, 10):
        c.nueva(s)
    assert c.perdidas == 2 + 3


def test_perdidas_con_vuelta_del_contador():
    c = protocolo.ContadorPerdidas()
    for s in (65534, 65535, 0, 1):
        c.nueva(s)
    assert c.perdidas == 0
    c = protocolo.ContadorPerdidas()
    for s in (65534, 1):          # faltan 65535 y 0
        c.nueva(s)
    assert c.perdidas == 2


def test_reinicio_de_la_placa_no_cuenta_como_perdida():
    c = protocolo.ContadorPerdidas()
    for s in (500, 501, 3):
        c.nueva(s)
    assert c.perdidas == 0 and c.reinicios == 1


# ---------------------------------------------------------------------------
# Recepción: archivo CSV y órdenes
# ---------------------------------------------------------------------------
def test_recepcion_guarda_filas_reales_y_cuenta(tmp_path):
    registro = recepcion.RegistroCsv(simulado=False, carpeta=tmp_path)
    datos = recepcion.Datos()
    for linea in (f"T,-80,9,{HEX_REAL}", f"T,-80,9,{HEX_REAL[:-2]}00", "# hola", "K,1"):
        recepcion.procesar_mensaje(datos, registro, ("linea", linea))
    registro.cerrar()
    filas = registro.ruta.read_text(encoding="utf-8").splitlines()
    assert len(filas) == 2                       # cabecera y una trama buena
    assert filas[0].split(",")[:2] == ["hora_pc", "simulado"]
    assert filas[1].split(",")[1] == "0"
    assert filas[1].endswith(HEX_REAL)
    assert datos.rechazadas == 1 and datos.contador.recibidas == 1
    assert datos.orden == "emitida" and datos.numero_orden == 1


def test_archivo_simulado_se_llama_simulado_y_marca_1(tmp_path):
    registro = recepcion.RegistroCsv(simulado=True, carpeta=tmp_path)
    datos = recepcion.Datos()
    recepcion.procesar_mensaje(datos, registro, ("linea", f"T,-80,9,{HEX_REAL}"))
    registro.cerrar()
    assert registro.ruta.name.endswith("_SIMULADO.csv")
    assert registro.ruta.read_text(encoding="utf-8").splitlines()[1].split(",")[1] == "1"


def test_boton_apagar_manda_solo_kill_y_se_confirma_con_la_bandera(tmp_path):
    registro = recepcion.RegistroCsv(simulado=True, carpeta=tmp_path)
    datos = recepcion.Datos()
    salida = queue.Queue()
    datos.pedir_apagar(salida)
    assert salida.get_nowait() == "KILL\n" and salida.empty()
    assert datos.orden == "pendiente"
    t = protocolo.decodificar(bytes.fromhex(HEX_REAL))
    t.banderas |= protocolo.B_ORDEN_APAGAR
    recepcion.procesar_mensaje(datos, registro,
                               ("linea", f"T,-80,9,{protocolo.codificar(t).hex()}"))
    registro.cerrar()
    assert datos.orden == "confirmada"


def test_simulador_obedece_kill_y_no_tiene_orden_de_encender():
    rx = simulador.ReceptorSimulado(altura_max=600, semilla=3, aceleracion=1000, perdidas=0.0)
    rx.write(b"ENCENDER\n")
    rx.write(b"HV_ON\n")
    assert not rx.vuelo.orden_apagar and not rx.vuelo.hv_on
    # Se avanza hasta que el propulsor esté encendido, y entonces se manda KILL
    for _ in range(400):
        rx.vuelo.avanzar_un_segundo()
        if rx.vuelo.hv_on:
            break
    assert rx.vuelo.hv_on
    rx.write(b"KILL\n")
    trama = rx.vuelo.avanzar_un_segundo()
    assert not rx.vuelo.hv_on
    assert trama.banderas & protocolo.B_ORDEN_APAGAR
    assert trama.banderas & protocolo.B_HV_BLOQUEADO
    assert not trama.banderas & protocolo.B_HV_ON
    for _ in range(100):
        assert not rx.vuelo.avanzar_un_segundo().banderas & protocolo.B_HV_ON
    assert "K,1" in rx.lineas


# ---------------------------------------------------------------------------
# Análisis del vuelo
# ---------------------------------------------------------------------------
def test_analisis_recupera_la_pendiente_conocida(tmp_path):
    csv = simulador.escribir_sd_csv(tmp_path / "vuelo_SIMULADO.csv", altura_max=600, semilla=7)
    cal = simulador.generar_calibracion(tmp_path / "cal_SIMULADA.csv", semilla=7)
    r = analisis.analizar(csv, calibracion=cal, carpeta_salida=tmp_path / "salida")
    assert r.simulado and r.suficiente
    assert len(r.ciclos) >= 10
    assert r.v0 is not None and r.ajuste_corr is not None
    # Pendiente conocida: la del modelo ideal a la tensión media, sobre el mismo intervalo de densidad
    rho = np.array([c.rho for c in r.ciclos])
    v_ref = r.ajuste_corr["v_ref"]
    grilla = np.linspace(rho.min(), rho.max(), 50)
    verdad = np.polyfit(grilla, [simulador.corriente_modelo_ua(x, v_ref) for x in grilla], 1)[0]
    b, sb = r.ajuste_corr["b"], r.ajuste_corr["sigma_b"]
    assert abs(b - verdad) <= 2 * sb, (b, sb, verdad)
    assert sb < 0.1 * abs(verdad)               # y la incertidumbre es razonable
    # El informe avisa de que es simulado y de que el empuje es calculado
    texto = (tmp_path / "salida" / "informe.md").read_text(encoding="utf-8")
    assert "DATOS SIMULADOS" in texto
    assert "CALCULA, NO SE MIDE" in texto and "no demuestra la hipótesis" in texto
    assert (tmp_path / "salida" / "05_corriente_corregida_vs_densidad.png").exists()


def test_vuelo_de_100_m_es_insuficiente(tmp_path):
    csv = simulador.escribir_sd_csv(tmp_path / "corto_SIMULADO.csv", altura_max=100, semilla=2)
    r = analisis.analizar(csv, carpeta_salida=tmp_path / "salida")
    assert not r.suficiente
    assert len(r.ciclos) < 5
    assert r.cambio_densidad_pct < 2.0
    texto = (tmp_path / "salida" / "informe.md").read_text(encoding="utf-8")
    assert "no permite comprobar el efecto" in texto


def test_ajuste_ponderado_recupera_una_recta():
    rng = np.random.default_rng(0)
    x = np.linspace(1.1, 1.2, 30)
    sigma = np.full(30, 0.05)
    y = 100 - 50 * x + rng.normal(0, 0.05, 30)
    aj = analisis.ajuste_lineal_ponderado(x, y, sigma)
    assert abs(aj["b"] + 50) < 3 * aj["sigma_b"]
    assert abs(aj["a"] - 100) < 3 * aj["sigma_a"]


def test_k_por_el_origen():
    i = np.array([10.0, 20.0, 30.0, 40.0])
    k, sk = analisis.ajuste_origen(i, 0.056 * i + np.array([0.01, -0.01, 0.01, -0.01]))
    assert abs(k - 0.056) < 3 * sk + 1e-3


# ---------------------------------------------------------------------------
# Ensayo en la campana de vacío
# ---------------------------------------------------------------------------
def test_ensayo_vacio_recupera_n_igual_a_1(tmp_path):
    ruta = simulador.generar_ensayo_vacio(tmp_path / "ensayo_SIMULADO.csv", semilla=5)
    r = ensayo_vacio.analizar_ensayo(ruta, carpeta_salida=tmp_path / "salida")
    assert r.simulado
    assert abs(r.n - 1.0) <= 2 * r.sigma_n, (r.n, r.sigma_n)
    assert r.sigma_n < 0.2
    assert r.compatible_con_1
    assert (tmp_path / "salida" / "ensayo_vacio.png").exists()
    assert "DATOS SIMULADOS" in (tmp_path / "salida" / "informe_ensayo.md").read_text(encoding="utf-8")


def test_ensayo_vacio_detecta_otro_exponente(tmp_path):
    """Si T/I fuera proporcional a rho^3, el análisis no debe decir que n = 1."""
    ruta = tmp_path / "raro.csv"
    filas = ["tension_v,corriente_ua,empuje_mn,presion_pa,temperatura_c,humedad_pct"]
    for p in (101300, 98000, 95000, 92000, 89000, 86000):
        rho = float(analisis.densidad_kgm3(p, 20.0, 40.0))
        for factor in (1.0, 1.01):
            filas.append(f"7200,30,{30 * 0.056 * (rho / 1.2) ** 3 * factor:.5f},{p},20,40")
    ruta.write_text("\n".join(filas) + "\n", encoding="utf-8")
    r = ensayo_vacio.analizar_ensayo(ruta, escribir=False)
    assert not r.compatible_con_1
    assert r.n == pytest.approx(3.0, abs=0.3)
