"""Protocolo de radio del CanSat.

Es el mismo formato que firmware/libraries/CansatComun/src/protocolo.h.
Todos los números van con el byte menos significativo primero.

Trama de telemetría: 40 bytes. Orden de apagar: 8 bytes.
Un dato que no existe ("sin dato") se decodifica como NaN.
"""

import math
import re
import struct
from dataclasses import dataclass
from pathlib import Path

NAN = float("nan")

# ---------------------------------------------------------------------------
# Identificador del equipo: se lee de config.h para no copiarlo a mano
# ---------------------------------------------------------------------------
RUTA_CONFIG = (Path(__file__).resolve().parent.parent
               / "firmware" / "libraries" / "CansatComun" / "src" / "config.h")


def leer_id_equipo(ruta=RUTA_CONFIG):
    """Busca en config.h la línea 'constexpr uint16_t ID_EQUIPO = 0x4E43;'."""
    texto = Path(ruta).read_text(encoding="utf-8", errors="replace")
    busqueda = re.search(r"ID_EQUIPO\s*=\s*(0[xX][0-9A-Fa-f]+|\d+)\s*;", texto)
    if busqueda is None:
        raise ValueError(f"No encuentro ID_EQUIPO en {ruta}")
    return int(busqueda.group(1), 0)


ID_EQUIPO = leer_id_equipo()

TIPO_TELEMETRIA = 0x01
TIPO_APAGAR = 0x4B  # 'K'. Es la única orden que existe.
LARGO_TELEMETRIA = 40
LARGO_APAGAR = 8

# ---------------------------------------------------------------------------
# Banderas y estados (mismo orden que protocolo.h y vuelo.h)
# ---------------------------------------------------------------------------
B_TAPON = 1 << 0           # tapón de armado puesto
B_HV_ON = 1 << 1           # propulsor encendido en el momento de enviar
B_HV_BLOQUEADO = 1 << 2    # apagado definitivo
B_ORDEN_APAGAR = 1 << 3    # se ha recibido la orden de tierra
B_BME_OK = 1 << 4
B_ADS_OK = 1 << 5
B_SD_OK = 1 << 6
B_GPS_FIJO = 1 << 7
B_REINICIO = 1 << 8        # la placa se ha reiniciado en vuelo
B_PERFIL_BAJO = 1 << 9
B_FALLO_TRANSISTOR = 1 << 10

BANDERAS = [
    ("TAPON", B_TAPON),
    ("HV_ON", B_HV_ON),
    ("HV_BLOQUEADO", B_HV_BLOQUEADO),
    ("ORDEN_APAGAR", B_ORDEN_APAGAR),
    ("BME_OK", B_BME_OK),
    ("ADS_OK", B_ADS_OK),
    ("SD_OK", B_SD_OK),
    ("GPS_FIJO", B_GPS_FIJO),
    ("REINICIO", B_REINICIO),
    ("PERFIL_BAJO", B_PERFIL_BAJO),
    ("FALLO_TRANSISTOR", B_FALLO_TRANSISTOR),
]

ESTADOS = {0: "ESPERA", 1: "ASCENSO", 2: "DESCENSO", 3: "ATERRIZADO"}


def nombres_banderas(valor):
    """Lista con los nombres de las banderas que están activas."""
    return [nombre for nombre, bit in BANDERAS if valor & bit]


def nombre_estado(numero):
    return ESTADOS.get(numero, f"DESCONOCIDO({numero})")


# ---------------------------------------------------------------------------
# CRC-16/CCITT-FALSE
# ---------------------------------------------------------------------------
def crc16(datos):
    crc = 0xFFFF
    for byte in datos:
        crc ^= byte << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return crc


# ---------------------------------------------------------------------------
# Datos de una trama
# ---------------------------------------------------------------------------
@dataclass
class Telemetria:
    secuencia: int = 0
    estado: int = 0
    banderas: int = 0
    tiempo_ms: int = 0
    presion_pa: float = NAN
    temperatura_c: float = NAN
    humedad_pct: float = NAN
    altura_m: float = NAN
    velocidad_ms: float = NAN
    corriente_on_ua: float = NAN    # media con el propulsor encendido
    corriente_off_ua: float = NAN   # media con el propulsor apagado
    tension_v: float = NAN          # valor absoluto, media con el propulsor encendido
    bateria_v: float = NAN
    lat_e7: int = 0                 # grados x 10^7; 0 y 0 significa sin posición
    lon_e7: int = 0
    satelites: int = 0


# Orden de los campos que se guardan en el CSV (los 16 de Telemetria)
CAMPOS = [
    "secuencia", "estado", "banderas", "tiempo_ms", "presion_pa", "temperatura_c",
    "humedad_pct", "altura_m", "velocidad_ms", "corriente_on_ua", "corriente_off_ua",
    "tension_v", "bateria_v", "lat_e7", "lon_e7", "satelites",
]

# Formato de struct de los 40 bytes (sin relleno, byte menos significativo primero):
# id, tipo, estado, secuencia, tiempo, presión, temperatura, humedad, batería,
# altura, velocidad, corriente on, corriente off, tensión, banderas, lat, lon,
# satélites, reservado, CRC
_FORMATO = "<HBBHIHhBBhhhhHHiiBBH"


def _redondear(x):
    """Como roundf de C: el .5 se redondea alejándose de cero."""
    return int(math.floor(abs(x) + 0.5)) * (1 if x >= 0 else -1)


def _a_i16(valor, escala):
    if not math.isfinite(valor):
        return -32768
    return max(-32767, min(32767, _redondear(valor * escala)))


def _a_u16(valor, escala):
    if not math.isfinite(valor):
        return 0xFFFF
    return max(0, min(65534, _redondear(valor * escala)))


def _a_u8(valor, escala):
    if not math.isfinite(valor):
        return 0xFF
    return max(0, min(254, _redondear(valor * escala)))


def _de_i16(v, escala):
    return NAN if v == -32768 else v / escala


def _de_u16(v, escala):
    return NAN if v == 0xFFFF else v / escala


def _de_u8(v, escala):
    return NAN if v == 0xFF else v / escala


def codificar(t):
    """Convierte una Telemetria en 40 bytes (lo usa el simulador)."""
    sin_crc = struct.pack(
        _FORMATO,
        ID_EQUIPO, TIPO_TELEMETRIA, t.estado & 0xFF, t.secuencia & 0xFFFF,
        t.tiempo_ms & 0xFFFFFFFF,
        _a_u16(t.presion_pa, 0.5),
        _a_i16(t.temperatura_c, 100.0),
        _a_u8(t.humedad_pct, 2.0),
        _a_u8(t.bateria_v, 50.0),
        _a_i16(t.altura_m, 10.0),
        _a_i16(t.velocidad_ms, 100.0),
        _a_i16(t.corriente_on_ua, 100.0),
        _a_i16(t.corriente_off_ua, 100.0),
        _a_u16(t.tension_v, 1.0),
        t.banderas & 0xFFFF,
        t.lat_e7, t.lon_e7,
        t.satelites & 0xFF, 0, 0,
    )
    return sin_crc[:38] + struct.pack("<H", crc16(sin_crc[:38]))


def comprobar_trama(datos):
    """Devuelve None si la trama es buena, o un texto que explica por qué se rechaza."""
    if len(datos) != LARGO_TELEMETRIA:
        return f"largo incorrecto ({len(datos)} bytes, deberían ser {LARGO_TELEMETRIA})"
    id_equipo, tipo = struct.unpack_from("<HB", datos, 0)
    if id_equipo != ID_EQUIPO:
        return f"es de otro equipo (id 0x{id_equipo:04X})"
    if tipo != TIPO_TELEMETRIA:
        return f"tipo de trama desconocido (0x{tipo:02X})"
    if struct.unpack_from("<H", datos, 38)[0] != crc16(datos[:38]):
        return "CRC incorrecto"
    return None


def decodificar(datos):
    """Devuelve una Telemetria, o None si la trama no es nuestra o llega dañada."""
    datos = bytes(datos)
    if comprobar_trama(datos) is not None:
        return None
    (_, _, estado, secuencia, tiempo, presion, temperatura, humedad, bateria,
     altura, velocidad, c_on, c_off, tension, banderas, lat, lon,
     satelites, _, _) = struct.unpack(_FORMATO, datos)
    return Telemetria(
        secuencia=secuencia,
        estado=estado,
        banderas=banderas,
        tiempo_ms=tiempo,
        presion_pa=_de_u16(presion, 0.5),
        temperatura_c=_de_i16(temperatura, 100.0),
        humedad_pct=_de_u8(humedad, 2.0),
        altura_m=_de_i16(altura, 10.0),
        velocidad_ms=_de_i16(velocidad, 100.0),
        corriente_on_ua=_de_i16(c_on, 100.0),
        corriente_off_ua=_de_i16(c_off, 100.0),
        tension_v=_de_u16(tension, 1.0),
        bateria_v=_de_u8(bateria, 50.0),
        lat_e7=lat,
        lon_e7=lon,
        satelites=satelites,
    )


# ---------------------------------------------------------------------------
# Orden de apagar: id (2) | tipo | complemento del tipo | número (2) | CRC (2)
# ---------------------------------------------------------------------------
def codificar_apagar(numero):
    cuerpo = struct.pack("<HBBH", ID_EQUIPO, TIPO_APAGAR, (~TIPO_APAGAR) & 0xFF, numero & 0xFFFF)
    return cuerpo + struct.pack("<H", crc16(cuerpo))


def es_apagar(datos):
    datos = bytes(datos)
    if len(datos) != LARGO_APAGAR:
        return False
    id_equipo, tipo, complemento, _ = struct.unpack_from("<HBBH", datos, 0)
    return (id_equipo == ID_EQUIPO and tipo == TIPO_APAGAR
            and complemento == ((~TIPO_APAGAR) & 0xFF)
            and struct.unpack_from("<H", datos, 6)[0] == crc16(datos[:6]))


# ---------------------------------------------------------------------------
# Líneas de texto del receptor de tierra
# ---------------------------------------------------------------------------
def interpretar_linea(texto):
    """Clasifica una línea que llega del receptor por USB.

    Devuelve una tupla:
      ("trama", rssi_dbm, snr_db, bytes)   línea T,rssi,snr,hex
      ("info", texto)                      línea # texto
      ("kill", numero)                     línea K,numero
      ("error", texto)                     línea T o K mal formada
      ("otra", texto)                      cualquier otra cosa
      ("vacia",)
    """
    texto = texto.strip()
    if not texto:
        return ("vacia",)
    if texto.startswith("#"):
        return ("info", texto[1:].strip())
    if texto.startswith("T,"):
        partes = texto.split(",", 3)
        if len(partes) != 4:
            return ("error", f"línea T incompleta: {texto}")
        try:
            return ("trama", float(partes[1]), float(partes[2]), bytes.fromhex(partes[3].strip()))
        except ValueError:
            return ("error", f"línea T con números o hexadecimal mal escritos: {texto}")
    if texto.startswith("K,"):
        try:
            return ("kill", int(texto[2:].strip()))
        except ValueError:
            return ("error", f"línea K mal escrita: {texto}")
    return ("otra", texto)


# ---------------------------------------------------------------------------
# Tramas perdidas
# ---------------------------------------------------------------------------
class ContadorPerdidas:
    """Cuenta las tramas perdidas mirando los saltos del número de secuencia.

    La secuencia es de 16 bits y después de 65535 vuelve a 0 (por eso se usa & 0xFFFF).
    Un salto enorme (más de LIMITE_REINICIO) se toma como reinicio de la placa y no
    se suma como pérdida.
    """

    LIMITE_REINICIO = 1000

    def __init__(self):
        self.ultima = None
        self.recibidas = 0
        self.perdidas = 0
        self.reinicios = 0

    def nueva(self, secuencia):
        """Anota una trama buena. Devuelve cuántas se han perdido justo antes."""
        self.recibidas += 1
        perdidas_ahora = 0
        if self.ultima is not None:
            salto = (secuencia - self.ultima) & 0xFFFF
            if salto == 0:
                self.recibidas -= 1  # trama repetida: no cuenta
            elif salto > self.LIMITE_REINICIO:
                self.reinicios += 1
            else:
                perdidas_ahora = salto - 1
                self.perdidas += perdidas_ahora
        self.ultima = secuencia
        return perdidas_ahora

    def porcentaje(self):
        total = self.recibidas + self.perdidas
        return 100.0 * self.perdidas / total if total else 0.0
