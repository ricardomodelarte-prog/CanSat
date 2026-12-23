"""SIMULADOR DE VUELO DEL CANSAT.

###########################################################################
#  TODO LO QUE SALE DE AQUÍ ES SIMULADO. LOS NÚMEROS NO SON MEDIDAS.     #
#  Los genera un modelo con ruido aleatorio. Sirve para probar los        #
#  programas de tierra, no para sacar conclusiones sobre el propulsor.    #
###########################################################################

Simula un vuelo completo: espera, subida, suelta, caída a 9 m/s y aterrizaje.
Usa atmósfera estándar, ruido de sensores, pérdida de tramas, ciclos del
propulsor y una corriente que sigue el modelo

    I = C · (µ0·ρ0/ρ) · V · (V − V0(ρ))

con V0 proporcional a la densidad (ley de Peek, aproximada). Las cifras del
modelo (I = 30 µA a 7200 V, V0 = 4500 V a 1.225 kg/m3, µ0 = 2.1e-4 m2/(V s))
son SUPUESTOS para el simulador, no medidas.

Usos:
    python ground-station/simulador.py --salida vuelo_SIMULADO.csv --altura 600 --semilla 1
    python ground-station/simulador.py --calibracion calibracion_ejemplo_SIMULADA.csv
    python ground-station/simulador.py --ensayo ensayo_vacio_SIMULADO.csv

La estación de tierra lo usa con:  python ground-station/recepcion.py --simular

Fallos simulados (opcionales; sin --fallo todo funciona como siempre):
    --fallo perdida-radio   la radio se corta 25 s durante la caida; la microSD lo graba todo
    --fallo sin-tapon       el tapon de armado no esta puesto: el propulsor no se enciende
    --fallo bme-colgado     el BME280 se queda con su ultima lectura al pasar de 100 m
"""

import argparse
import math
import random
import sys
import time
from collections import deque
from pathlib import Path

import analisis
import protocolo

AVISO = "SIMULADO: estos datos NO son medidas. Los ha generado simulador.py con un modelo."

# ---------------------------------------------------------------------------
# Modelo del propulsor (supuestos del simulador)
# ---------------------------------------------------------------------------
RHO0 = analisis.RHO0       # 1.225 kg/m3
MU0 = 2.1e-4               # m2/(V s) a RHO0
D_M = 0.012                # separación hilo-anillo (m)
V_AJUSTE = 7200.0          # tensión de referencia (V)
V0_REF = 4500.0            # tensión de arranque a RHO0 (V)
I_REF_UA = 30.0            # corriente a V_AJUSTE y RHO0 (µA)

TAU_ENCENDER_S = 0.05      # la tensión sube con esta constante de tiempo
TAU_APAGAR_S = 0.10        # y baja con esta
ASENTADO_S = 0.3           # HV_ESTABLECE_MS de config.h


def v0_modelo(rho):
    return V0_REF * rho / RHO0


def corriente_modelo_ua(rho, tension_v):
    """Corriente ideal (sin ruido) del propulsor según el modelo, en µA."""
    exceso = max(tension_v - v0_modelo(rho), 0.0)
    return I_REF_UA * (RHO0 / rho) * tension_v * exceso / (V_AJUSTE * (V_AJUSTE - V0_REF))


def empuje_modelo_mn(rho, corriente_ua):
    """T = I·d/µ con µ = µ0·ρ0/ρ, en mN."""
    mu = MU0 * RHO0 / rho
    return corriente_ua * 1e-6 * D_M / mu * 1e3


# ---------------------------------------------------------------------------
# Atmósfera estándar
# ---------------------------------------------------------------------------
def atmosfera_estandar(altura_m, p_suelo_pa=101325.0, t_suelo_c=15.0):
    """Devuelve (presión en Pa, temperatura en °C) a una altura sobre el suelo."""
    t_k = t_suelo_c + 273.15 - 0.0065 * altura_m
    p = p_suelo_pa * (t_k / (t_suelo_c + 273.15)) ** 5.25588
    return p, t_k - 273.15


# ---------------------------------------------------------------------------
# Perfiles y máquina de estados (copia sencilla de vuelo.h y config.h)
# ---------------------------------------------------------------------------
PERFILES = {
    # ascenso_m, ascenso_s, caida_m, caida_ms, caida_tiempo_s, altura_min_hv_m, hv_on_s, hv_off_s
    "normal": (50.0, 1.0, 10.0, 5.0, 1.0, 30.0, 2.0, 2.0),
    "bajo": (25.0, 1.0, 5.0, 5.0, 0.5, 15.0, 0.5, 0.5),
}
HV_CAIDA_MIN_MS = 3.0
HV_TIEMPO_TOTAL_S = 180.0
# Fallos que se pueden activar para ensayar el diagnostico (por defecto no hay ninguno)
FALLOS = ("perdida-radio", "sin-tapon", "bme-colgado")
PERDIDA_RADIO_INICIO_S = 8.0     # la radio se corta 8 s despues de empezar la caida...
PERDIDA_RADIO_DURACION_S = 25.0  # ...y vuelve 25 s despues
BME_COLGADO_ALTURA_M = 100.0     # el BME280 deja de contestar al pasar de esta altura
ATERRIZADO_VEL_MAX = 0.7
ATERRIZADO_TIEMPO_S = 10.0
DESCENSO_MAX_S = 300.0


class Mantenida:
    """Cierta solo si la condición se mantiene sin interrupciones un tiempo."""

    def __init__(self):
        self.desde = None

    def actualizar(self, condicion, t, duracion):
        if not condicion:
            self.desde = None
            return False
        if self.desde is None:
            self.desde = t
        return t - self.desde >= duracion

    def reiniciar(self):
        self.desde = None


class Maquina:
    """ESPERA -> ASCENSO -> DESCENSO -> ATERRIZADO (sin la vuelta a ESPERA de vuelo.h)."""

    def __init__(self, perfil):
        (self.ascenso_m, self.ascenso_s, self.caida_m, self.caida_ms,
         self.caida_tiempo_s, _, _, _) = perfil
        self.estado = 0
        self.desde = 0.0
        self.maxima = 0.0
        self.cond = Mantenida()

    def actualizar(self, t, altura, velocidad):
        if self.estado == 0:
            if self.cond.actualizar(altura > self.ascenso_m, t, self.ascenso_s):
                self.maxima = altura
                self._cambiar(1, t)
        elif self.estado == 1:
            self.maxima = max(self.maxima, altura)
            if self.cond.actualizar(self.maxima - altura > self.caida_m and velocidad < -self.caida_ms,
                                    t, self.caida_tiempo_s):
                self._cambiar(2, t)
        elif self.estado == 2:
            if (self.cond.actualizar(abs(velocidad) < ATERRIZADO_VEL_MAX, t, ATERRIZADO_TIEMPO_S)
                    or t - self.desde >= DESCENSO_MAX_S):
                self._cambiar(3, t)
        return self.estado

    def _cambiar(self, nuevo, t):
        self.estado = nuevo
        self.desde = t
        self.cond.reiniciar()


# ---------------------------------------------------------------------------
# El vuelo simulado
# ---------------------------------------------------------------------------
class VueloSimulado:
    """Avanza el vuelo a 50 pasos por segundo (como las medidas eléctricas del CanSat)."""

    DT = 0.02
    ESPERA_S = 10.0
    V_SUBIDA = 5.0
    V_CAIDA = 9.0
    FIN_TRAS_ATERRIZAR_S = 20.0

    def __init__(self, altura_max=600.0, semilla=1, perfil="normal", perdidas=0.03,
                 corruptas=0.005, p_suelo_pa=101325.0, t_suelo_c=15.0, hr_pct=40.0, fallo=None):
        if fallo is not None and fallo not in FALLOS:
            raise ValueError(f"fallo desconocido: {fallo!r}. Valores posibles: {', '.join(FALLOS)}")
        self.fallo = fallo
        self.t_caida = None          # instante en que empieza la caida
        self.bme_colgado = False
        self.rng = random.Random(semilla)
        self.altura_max = altura_max
        self.semilla = semilla
        self.perfil_nombre = perfil
        self.perfil = PERFILES[perfil]
        self.prob_perdida = perdidas
        self.prob_corrupta = corruptas
        self.p_suelo = p_suelo_pa
        self.t_suelo = t_suelo_c
        self.hr = hr_pct
        self.maquina = Maquina(self.perfil)

        self.t = 0.0
        self.paso_n = 0
        self.fase = "espera"
        self.t_fase = 0.0
        self.h = 0.0
        self.v = 0.0
        self.x = 0.0                # distancia horizontal por el viento (m)
        self.terminado = False

        # Propulsor
        self.hv_on = False
        self.nivel = 0.0            # 0 apagado, 1 tensión completa
        self.t_cambio = -10.0
        self.t_primer_encendido = None
        self.t_ciclo = None
        self.tension_ciclo = V_AJUSTE
        self.ruido_ciclo = 0.0
        self.bloqueado = False
        self.orden_apagar = False
        self.offset_i = 0.05        # corriente con el propulsor apagado

        # Última medida de cada sensor y datos del último segundo
        self.p_med = self.t_med = self.hr_med = math.nan
        self.h_med = 0.0
        self.v_med = 0.0
        self.secuencia = 0
        self.filas_sd = []
        self._reiniciar_segundo()

    # --- órdenes ---
    def apagar(self):
        """Orden de tierra: apaga el propulsor para siempre."""
        self.orden_apagar = True
        self.bloqueado = True

    # --- avance ---
    def avanzar_un_segundo(self):
        """Simula 1 s y devuelve la trama de telemetría de ese segundo (objeto Telemetria)."""
        for _ in range(50):
            self._paso()
        return self._telemetria()

    def correr_hasta_el_final(self):
        """Simula todo el vuelo y devuelve la lista de tramas (una por segundo)."""
        tramas = []
        while not self.terminado:
            tramas.append(self.avanzar_un_segundo())
        return tramas

    def _reiniciar_segundo(self):
        self.i_on_seg = []
        self.i_off_seg = []
        self.v_on_seg = []

    def _mover(self):
        dt = self.DT
        if self.fase == "espera":
            if self.t >= self.ESPERA_S:
                self.fase, self.t_fase = "subida", self.t
        elif self.fase == "subida":
            self.v = self.V_SUBIDA
            self.h += self.v * dt
            if self.h >= self.altura_max:
                self.fase, self.t_fase = "suelta", self.t
        elif self.fase == "suelta":
            # En 2 s pasa de subir a caer
            f = min((self.t - self.t_fase) / 2.0, 1.0)
            self.v = (1 - f) * self.V_SUBIDA - f * self.V_CAIDA
            self.h += self.v * dt
            if f >= 1.0:
                self.fase, self.t_fase = "caida", self.t
                self.t_caida = self.t
        elif self.fase == "caida":
            self.v = -self.V_CAIDA + 0.4 * math.sin(2 * math.pi * (self.t - self.t_fase) / 3.5)
            self.h += self.v * dt
            if self.h <= 0.0:
                self.h, self.v = 0.0, 0.0
                self.fase, self.t_fase = "suelo", self.t
        elif self.fase == "suelo":
            if self.t - self.t_fase >= self.FIN_TRAS_ATERRIZAR_S:
                self.terminado = True
        if self.fase in ("subida", "suelta", "caida"):
            self.x += 3.0 * dt  # viento de 3 m/s

    def _paso(self):
        r = self.rng
        self.t += self.DT
        self.paso_n += 1
        self._mover()

        # Medidas del barómetro (25 por segundo: un paso sí y otro no)
        p_real, t_real = atmosfera_estandar(self.h, self.p_suelo, self.t_suelo)
        hr_real = self.hr
        hay_presion = self.paso_n % 2 == 0
        if self.fallo == "bme-colgado" and not self.bme_colgado and self.h > BME_COLGADO_ALTURA_M:
            self.bme_colgado = True   # el sensor se queda con su ultima lectura para siempre
        if self.bme_colgado:
            hay_presion = False       # no hay medidas nuevas: se repite la ultima
        if hay_presion:
            self.p_med = p_real + r.gauss(0, 3.0)
            self.t_med = t_real + r.gauss(0, 0.05)
            self.hr_med = hr_real + r.gauss(0, 0.3)
        if not self.bme_colgado:      # la altura y la velocidad salen del BME280
            self.h_med = self.h + r.gauss(0, 0.3)
            self.v_med = self.v + r.gauss(0, 0.15)
        else:
            self.v_med = 0.0          # altura congelada: la velocidad que se deduce es cero
        estado = self.maquina.actualizar(self.t, self.h_med, self.v_med)

        # ¿Puede estar encendido el propulsor? (resumen de las condiciones de seguridad)
        (_, _, _, _, _, altura_min_hv, hv_on_s, hv_off_s) = self.perfil
        if estado == 3:
            self.bloqueado = True
        permitido = (self.fallo != "sin-tapon" and estado == 2 and self.v_med < -HV_CAIDA_MIN_MS and self.h_med > altura_min_hv
                     and not self.bloqueado
                     and (self.t_primer_encendido is None
                          or self.t - self.t_primer_encendido < HV_TIEMPO_TOTAL_S))
        quiere = False
        if permitido:
            if self.t_ciclo is None:
                self.t_ciclo = self.t
            quiere = (self.t - self.t_ciclo) % (hv_on_s + hv_off_s) < hv_on_s
        else:
            self.t_ciclo = None
        if quiere and not self.hv_on:
            # Empieza un ciclo: tensión y pequeño efecto propio de este ciclo
            if self.t_primer_encendido is None:
                self.t_primer_encendido = self.t
            deriva = 1.0 - 5e-5 * (self.t - self.t_primer_encendido)
            self.tension_ciclo = V_AJUSTE * deriva * (1.0 + r.gauss(0, 0.004))
            self.ruido_ciclo = r.gauss(0, 0.004)
        if quiere != self.hv_on:
            self.hv_on = quiere
            self.t_cambio = self.t
        estable = (self.t - self.t_cambio) >= ASENTADO_S

        # Electrónica del propulsor
        tau = TAU_ENCENDER_S if self.hv_on else TAU_APAGAR_S
        self.nivel += ((1.0 if self.hv_on else 0.0) - self.nivel) * (1 - math.exp(-self.DT / tau))
        tension = self.tension_ciclo * self.nivel
        rho_real = float(analisis.densidad_kgm3(p_real, t_real, hr_real))
        i_ideal = corriente_modelo_ua(rho_real, tension) * (1.0 + self.ruido_ciclo)
        self.offset_i += r.gauss(0, 0.0003)
        i_med = i_ideal + self.offset_i + r.gauss(0, 0.2)
        v_medida = tension * (1.0 + r.gauss(0, 0.0015)) + (r.gauss(0, 1.0) if not self.hv_on else 0.0)
        hv_in = (12.0 if self.hv_on else 0.0) + r.gauss(0, 0.02)

        if estable:
            if self.hv_on:
                self.i_on_seg.append(i_med)
                self.v_on_seg.append(abs(v_medida))
            else:
                self.i_off_seg.append(i_med)

        # Fila de la microSD (en ESPERA se graba menos, como en config.h)
        if estado == 0 and self.paso_n % 10 != 0:
            return
        sat = self._satelites()
        lat_e7, lon_e7 = self._posicion()
        self.filas_sd.append([
            int(round(self.t * 1000)), estado,
            p_med_texto(self.p_med, hay_presion, 1), p_med_texto(self.t_med, hay_presion, 2),
            p_med_texto(self.hr_med, hay_presion, 1),
            f"{self.h_med:.2f}", f"{self.v_med:.2f}", f"{i_med:.3f}", f"{-v_medida:.1f}",
            f"{hv_in:.2f}", f"{self._bateria():.3f}", 0 if self.fallo == "sin-tapon" else 1,
            int(self.hv_on), int(estable),
            0, 0, lat_e7, lon_e7, sat, 1,
        ])

    # --- datos auxiliares ---
    def _satelites(self):
        return 0 if self.t < 20.0 else 7 + int(self.t) % 3

    def _posicion(self):
        if self._satelites() < 4:
            return 0, 0
        lon = -3.0 + self.x / 85280.0   # 1 grado de longitud son unos 85 km a 40 N
        return int(round(40.0e7)), int(round(lon * 1e7))

    def _bateria(self):
        return 4.15 - 0.0004 * self.t - (0.03 if self.hv_on else 0.0)

    def _telemetria(self):
        r = self.rng
        bandera = protocolo.B_ADS_OK | protocolo.B_SD_OK
        if self.fallo != "sin-tapon":
            bandera |= protocolo.B_TAPON
        if not self.bme_colgado:
            bandera |= protocolo.B_BME_OK
        if self.hv_on:
            bandera |= protocolo.B_HV_ON
        if self.bloqueado:
            bandera |= protocolo.B_HV_BLOQUEADO
        if self.orden_apagar:
            bandera |= protocolo.B_ORDEN_APAGAR
        sat = self._satelites()
        if sat >= 4:
            bandera |= protocolo.B_GPS_FIJO
        if self.perfil_nombre == "bajo":
            bandera |= protocolo.B_PERFIL_BAJO
        lat_e7, lon_e7 = self._posicion()
        nan = math.nan
        t = protocolo.Telemetria(
            secuencia=self.secuencia, estado=self.maquina.estado, banderas=bandera,
            tiempo_ms=int(round(self.t * 1000)),
            presion_pa=self.p_med, temperatura_c=self.t_med, humedad_pct=self.hr_med,
            altura_m=self.h_med, velocidad_ms=self.v_med,
            corriente_on_ua=(sum(self.i_on_seg) / len(self.i_on_seg)) if self.i_on_seg else nan,
            corriente_off_ua=(sum(self.i_off_seg) / len(self.i_off_seg)) if self.i_off_seg else nan,
            tension_v=(sum(self.v_on_seg) / len(self.v_on_seg)) if self.v_on_seg else nan,
            bateria_v=self._bateria() + r.gauss(0, 0.005),
            lat_e7=lat_e7, lon_e7=lon_e7, satelites=sat,
        )
        self.secuencia = (self.secuencia + 1) & 0xFFFF
        self._reiniciar_segundo()
        return t

    def radio_cortada(self):
        """Fallo 'perdida-radio': durante unos segundos de la caida no llega ninguna trama a tierra."""
        if self.fallo != "perdida-radio" or self.t_caida is None:
            return False
        desde = self.t - self.t_caida
        return PERDIDA_RADIO_INICIO_S <= desde < PERDIDA_RADIO_INICIO_S + PERDIDA_RADIO_DURACION_S

    def linea_de_radio(self, trama):
        """Convierte una trama en la línea de texto del receptor, o None si se pierde."""
        r = self.rng
        if r.random() < self.prob_perdida:
            return None
        if self.radio_cortada():
            return None
        hexa = protocolo.codificar(trama).hex()
        if r.random() < self.prob_corrupta:           # un carácter cambiado: el CRC lo detecta
            pos = r.randrange(len(hexa))
            hexa = hexa[:pos] + ("0" if hexa[pos] != "0" else "1") + hexa[pos + 1:]
        distancia = math.hypot(self.x, self.h) + 20.0
        rssi = -45.0 - 20.0 * math.log10(max(distancia, 20.0) / 20.0) + r.gauss(0, 1.5)
        snr = min(10.0, rssi + 110.0) + r.gauss(0, 0.7)
        return f"T,{rssi:.1f},{snr:.1f},{hexa}"


def p_med_texto(valor, hay, decimales):
    """Texto de un valor del barómetro, o vacío si en este paso no hubo medida."""
    return f"{valor:.{decimales}f}" if hay and math.isfinite(valor) else ""


# ---------------------------------------------------------------------------
# Receptor simulado: imita el puerto serie del ESP32 de tierra
# ---------------------------------------------------------------------------
class ReceptorSimulado:
    """Tiene readline(), write() y close() como un puerto serie.

    aceleracion = segundos de vuelo simulados por cada segundo real.
    Acepta 'KILL' y 'freq 433.900', igual que el receptor real. Cualquier otra
    cosa se ignora: no existe ninguna orden para encender el propulsor.
    """

    def __init__(self, altura_max=600.0, semilla=1, aceleracion=1.0, perdidas=0.03, perfil="normal",
                 fallo=None):
        self.vuelo = VueloSimulado(altura_max, semilla, perfil, perdidas, fallo=fallo)
        self.aceleracion = max(aceleracion, 0.01)
        self.lineas = deque([
            "# RECEPTOR SIMULADO: los datos NO son medidas",
            "# frecuencia 433.500 MHz (simulada)",
        ])
        self.siguiente = time.monotonic() + 1.0 / self.aceleracion
        self.numero_orden = 0

    def readline(self):
        """Devuelve una línea (bytes) o b'' si no llega nada en 0.2 s."""
        limite = time.monotonic() + 0.2
        while time.monotonic() < limite:
            if self.lineas:
                return (self.lineas.popleft() + "\n").encode()
            if time.monotonic() >= self.siguiente:
                self.siguiente += 1.0 / self.aceleracion
                trama = self.vuelo.avanzar_un_segundo()
                linea = self.vuelo.linea_de_radio(trama)
                if linea is not None:
                    self.lineas.append(linea)
            else:
                time.sleep(0.01)
        return b""

    def write(self, datos):
        orden = datos.decode("ascii", errors="replace").strip()
        if orden.upper() == "KILL":
            self.numero_orden += 1
            self.lineas.append(f"K,{self.numero_orden}")
            self.vuelo.apagar()
        elif orden.lower().startswith("freq "):
            self.lineas.append(f"# frecuencia {orden[5:].strip()} MHz (simulada)")
        else:
            self.lineas.append("# orden no reconocida (simulada)")
        return len(datos)

    def close(self):
        pass


# ---------------------------------------------------------------------------
# Archivos CSV simulados
# ---------------------------------------------------------------------------
COLUMNAS_SD = analisis.COLUMNAS_VUELO


def escribir_sd_csv(ruta, altura_max=600.0, semilla=1, perfil="normal", fallo=None):
    """Simula un vuelo entero y guarda el CSV de la microSD simulada."""
    vuelo = VueloSimulado(altura_max, semilla, perfil, fallo=fallo)
    vuelo.correr_hasta_el_final()
    cabecera = [
        f"# {AVISO}",
        "# simulado=1",
        "# programa=simulador.py",
        f"# altura_max_m={altura_max:g}",
        f"# semilla={semilla}",
        f"# perfil={perfil}",
        "# modelo=I = C*(mu0*rho0/rho)*V*(V-V0(rho)) con V0 proporcional a rho",
        f"# mu0_m2_Vs={MU0:g}",
        f"# rho0_kgm3={RHO0:g}",
        f"# v0_ref_v={V0_REF:g}",
        f"# i_ref_ua={I_REF_UA:g}",
        f"# v_ref_v={V_AJUSTE:g}",
        "# nota=motivos y fallos valen 0 en la simulacion",
    ]
    if fallo:   # no se escribe cual: sirve para ensayar el diagnostico sin ver la respuesta
        cabecera.insert(2, "# fallo_simulado=si (el nombre no se escribe: hay que diagnosticarlo)")
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with open(ruta, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(cabecera) + "\n")
        f.write(",".join(COLUMNAS_SD) + "\n")
        for fila in vuelo.filas_sd:
            f.write(",".join(str(x) for x in fila) + "\n")
    return ruta


def _escribir_tabla(ruta, aviso, filas, extra=()):
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with open(ruta, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {aviso}\n# simulado=1\n")
        for linea in extra:
            f.write(f"# {linea}\n")
        f.write(",".join(analisis.COLUMNAS_CALIBRACION) + "\n")
        for fila in filas:
            f.write(f"{fila[0]:.0f},{fila[1]:.2f},{fila[2]:.3f},{fila[3]:.0f},{fila[4]:.1f},{fila[5]:.0f}\n")
    return ruta


def generar_calibracion(ruta, semilla=1):
    """Calibración en tierra SIMULADA: 5 tensiones, 2 medidas cada una, aire de unos 20 °C."""
    r = random.Random(semilla)
    filas = []
    for tension in (6000, 6500, 7000, 7500, 8000):
        for _ in range(2):
            p, t_c, hr = 101300.0 + r.gauss(0, 30), 20.0 + r.gauss(0, 0.2), 40.0
            rho = float(analisis.densidad_kgm3(p, t_c, hr))
            i = corriente_modelo_ua(rho, tension) + r.gauss(0, 0.3)
            emp = empuje_modelo_mn(rho, i) + r.gauss(0, 0.02)
            filas.append((tension, i, emp, p, t_c, hr))
    return _escribir_tabla(ruta, AVISO + " Calibracion en tierra inventada.", filas,
                           [f"semilla={semilla}", "balanza=ruido de 0.02 mN supuesto"])


def generar_ensayo_vacio(ruta, semilla=1, ruido=0.015):
    """Ensayo en campana de vacío SIMULADO. El modelo cumple T/I proporcional a rho (n = 1)."""
    r = random.Random(semilla)
    filas = []
    for p in (101300, 98000, 95000, 92000, 89000, 86000):
        for _ in range(3):
            presion, t_c, hr = p + r.gauss(0, 50), 20.0, 40.0
            rho = float(analisis.densidad_kgm3(presion, t_c, hr))
            i = corriente_modelo_ua(rho, V_AJUSTE) + r.gauss(0, 0.2)
            emp = empuje_modelo_mn(rho, i) * (1 + r.gauss(0, ruido))
            filas.append((V_AJUSTE, i, emp, presion, t_c, hr))
    return _escribir_tabla(ruta, AVISO + " Ensayo de vacio inventado.", filas,
                           [f"semilla={semilla}", f"ruido_relativo_empuje={ruido}"])


# ---------------------------------------------------------------------------
def main(argumentos=None):
    p = argparse.ArgumentParser(description="Simulador del CanSat (DATOS SIMULADOS, NO MEDIDAS).")
    p.add_argument("--salida", help="guarda el CSV de la microSD simulada en esta ruta")
    p.add_argument("--calibracion", help="guarda una calibración simulada en esta ruta")
    p.add_argument("--ensayo", help="guarda un ensayo de vacío simulado en esta ruta")
    p.add_argument("--altura", type=float, default=600.0, help="altura de la suelta en m (600)")
    p.add_argument("--semilla", type=int, default=1, help="semilla del ruido (1)")
    p.add_argument("--perfil", choices=list(PERFILES), default="normal")
    p.add_argument("--fallo", choices=FALLOS,
                   help="activa un fallo simulado para ensayar el diagnostico (con --salida)")
    a = p.parse_args(argumentos)
    analisis.salida_segura()
    print("*** " + AVISO + " ***")
    if not (a.salida or a.calibracion or a.ensayo):
        p.error("indica --salida, --calibracion o --ensayo")
    if a.salida:
        print("Guardado:", escribir_sd_csv(a.salida, a.altura, a.semilla, a.perfil, a.fallo))
    if a.calibracion:
        print("Guardado:", generar_calibracion(a.calibracion, a.semilla))
    if a.ensayo:
        print("Guardado:", generar_ensayo_vacio(a.ensayo, a.semilla))
    return 0


if __name__ == "__main__":
    sys.exit(main())
