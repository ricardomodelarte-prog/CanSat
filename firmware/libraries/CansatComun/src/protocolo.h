// Tramas de radio. Telemetria: 40 bytes. Orden de apagado: 8 bytes.
// Todos los numeros van con el byte menos significativo primero.
#pragma once
#include <math.h>
#include <stddef.h>
#include <stdint.h>
#include "config.h"

namespace proto {

constexpr uint8_t TIPO_TELEMETRIA = 0x01;
constexpr uint8_t TIPO_APAGAR = 0x4B;  // 'K'. Es la unica orden que existe.
constexpr size_t LARGO_TELEMETRIA = 40;
constexpr size_t LARGO_APAGAR = 8;

enum Banderas : uint16_t {
  B_TAPON = 1 << 0,         // tapon de armado puesto
  B_HV_ON = 1 << 1,         // propulsor encendido en el momento de enviar
  B_HV_BLOQUEADO = 1 << 2,  // apagado definitivo
  B_ORDEN_APAGAR = 1 << 3,  // se ha recibido la orden de tierra
  B_BME_OK = 1 << 4,
  B_ADS_OK = 1 << 5,
  B_SD_OK = 1 << 6,
  B_GPS_FIJO = 1 << 7,
  B_REINICIO = 1 << 8,      // la placa se ha reiniciado en vuelo
  B_PERFIL_BAJO = 1 << 9,
  B_FALLO_TRANSISTOR = 1 << 10,
};

struct Telemetria {
  uint16_t secuencia = 0;
  uint8_t estado = 0;          // vuelo::Estado
  uint16_t banderas = 0;
  uint32_t tiempo_ms = 0;
  float presion_pa = NAN;
  float temperatura_c = NAN;
  float humedad_pct = NAN;
  float altura_m = NAN;
  float velocidad_ms = NAN;
  float corriente_on_ua = NAN;   // media con el propulsor encendido
  float corriente_off_ua = NAN;  // media con el propulsor apagado
  float tension_v = NAN;         // valor absoluto, media con el propulsor encendido
  float bateria_v = NAN;
  int32_t lat_e7 = 0;  // grados x 10^7; 0,0 significa sin posicion
  int32_t lon_e7 = 0;
  uint8_t satelites = 0;
};

// CRC-16/CCITT-FALSE
inline uint16_t crc16(const uint8_t* d, size_t n) {
  uint16_t crc = 0xFFFF;
  for (size_t i = 0; i < n; i++) {
    crc ^= static_cast<uint16_t>(d[i]) << 8;
    for (int b = 0; b < 8; b++) crc = (crc & 0x8000) ? static_cast<uint16_t>((crc << 1) ^ 0x1021) : static_cast<uint16_t>(crc << 1);
  }
  return crc;
}

namespace detalle {
// Valores reservados para "sin dato"
constexpr int16_t SIN_DATO_I16 = INT16_MIN;
constexpr uint16_t SIN_DATO_U16 = 0xFFFF;
constexpr uint8_t SIN_DATO_U8 = 0xFF;

inline void p16(uint8_t* b, uint16_t v) { b[0] = v & 0xFF; b[1] = v >> 8; }
inline void p32(uint8_t* b, uint32_t v) { for (int i = 0; i < 4; i++) b[i] = (v >> (8 * i)) & 0xFF; }
inline uint16_t g16(const uint8_t* b) { return static_cast<uint16_t>(b[0] | (b[1] << 8)); }
inline uint32_t g32(const uint8_t* b) {
  return static_cast<uint32_t>(b[0]) | (static_cast<uint32_t>(b[1]) << 8) | (static_cast<uint32_t>(b[2]) << 16) | (static_cast<uint32_t>(b[3]) << 24);
}
inline int16_t a_i16(float v, float escala) {
  if (!isfinite(v)) return SIN_DATO_I16;
  const float x = roundf(v * escala);
  return x > 32767.0f ? 32767 : (x < -32767.0f ? -32767 : static_cast<int16_t>(x));
}
inline uint16_t a_u16(float v, float escala) {
  if (!isfinite(v)) return SIN_DATO_U16;
  const float x = roundf(v * escala);
  return x > 65534.0f ? 65534 : (x < 0.0f ? 0 : static_cast<uint16_t>(x));
}
inline uint8_t a_u8(float v, float escala) {
  if (!isfinite(v)) return SIN_DATO_U8;
  const float x = roundf(v * escala);
  return x > 254.0f ? 254 : (x < 0.0f ? 0 : static_cast<uint8_t>(x));
}
inline float de_i16(int16_t v, float escala) { return v == SIN_DATO_I16 ? NAN : v / escala; }
inline float de_u16(uint16_t v, float escala) { return v == SIN_DATO_U16 ? NAN : v / escala; }
inline float de_u8(uint8_t v, float escala) { return v == SIN_DATO_U8 ? NAN : v / escala; }
}  // namespace detalle

// Posicion de cada dato en la trama:
//  0 id equipo (2) | 2 tipo | 3 estado | 4 secuencia (2) | 6 tiempo ms (4)
// 10 presion/2 Pa (2) | 12 temperatura x100 (2) | 14 humedad x2 (1) | 15 bateria x50 (1)
// 16 altura x10 (2) | 18 velocidad x100 (2) | 20 corriente on x100 (2)
// 22 corriente off x100 (2) | 24 tension V (2) | 26 banderas (2)
// 28 latitud x1e7 (4) | 32 longitud x1e7 (4) | 36 satelites (1) | 37 reservado | 38 CRC (2)
inline size_t codificar(const Telemetria& t, uint8_t* b) {
  using namespace detalle;
  p16(b, cfg::ID_EQUIPO);
  b[2] = TIPO_TELEMETRIA;
  b[3] = t.estado;
  p16(b + 4, t.secuencia);
  p32(b + 6, t.tiempo_ms);
  p16(b + 10, a_u16(t.presion_pa, 0.5f));
  p16(b + 12, static_cast<uint16_t>(a_i16(t.temperatura_c, 100.0f)));
  b[14] = a_u8(t.humedad_pct, 2.0f);
  b[15] = a_u8(t.bateria_v, 50.0f);
  p16(b + 16, static_cast<uint16_t>(a_i16(t.altura_m, 10.0f)));
  p16(b + 18, static_cast<uint16_t>(a_i16(t.velocidad_ms, 100.0f)));
  p16(b + 20, static_cast<uint16_t>(a_i16(t.corriente_on_ua, 100.0f)));
  p16(b + 22, static_cast<uint16_t>(a_i16(t.corriente_off_ua, 100.0f)));
  p16(b + 24, a_u16(t.tension_v, 1.0f));
  p16(b + 26, t.banderas);
  p32(b + 28, static_cast<uint32_t>(t.lat_e7));
  p32(b + 32, static_cast<uint32_t>(t.lon_e7));
  b[36] = t.satelites;
  b[37] = 0;
  p16(b + 38, crc16(b, 38));
  return LARGO_TELEMETRIA;
}

// Devuelve false si la trama no es nuestra, tiene otro largo o llega danada.
inline bool decodificar(const uint8_t* b, size_t n, Telemetria& t) {
  using namespace detalle;
  if (n != LARGO_TELEMETRIA || g16(b) != cfg::ID_EQUIPO || b[2] != TIPO_TELEMETRIA) return false;
  if (g16(b + 38) != crc16(b, 38)) return false;
  t = Telemetria();
  t.estado = b[3];
  t.secuencia = g16(b + 4);
  t.tiempo_ms = g32(b + 6);
  t.presion_pa = de_u16(g16(b + 10), 0.5f);
  t.temperatura_c = de_i16(static_cast<int16_t>(g16(b + 12)), 100.0f);
  t.humedad_pct = de_u8(b[14], 2.0f);
  t.bateria_v = de_u8(b[15], 50.0f);
  t.altura_m = de_i16(static_cast<int16_t>(g16(b + 16)), 10.0f);
  t.velocidad_ms = de_i16(static_cast<int16_t>(g16(b + 18)), 100.0f);
  t.corriente_on_ua = de_i16(static_cast<int16_t>(g16(b + 20)), 100.0f);
  t.corriente_off_ua = de_i16(static_cast<int16_t>(g16(b + 22)), 100.0f);
  t.tension_v = de_u16(g16(b + 24), 1.0f);
  t.banderas = g16(b + 26);
  t.lat_e7 = static_cast<int32_t>(g32(b + 28));
  t.lon_e7 = static_cast<int32_t>(g32(b + 32));
  t.satelites = b[36];
  return true;
}

// Orden de apagado: id (2) | tipo | complemento del tipo | numero (2) | CRC (2)
inline size_t codificar_apagar(uint16_t numero, uint8_t* b) {
  detalle::p16(b, cfg::ID_EQUIPO);
  b[2] = TIPO_APAGAR;
  b[3] = static_cast<uint8_t>(~TIPO_APAGAR);
  detalle::p16(b + 4, numero);
  detalle::p16(b + 6, crc16(b, 6));
  return LARGO_APAGAR;
}

inline bool es_apagar(const uint8_t* b, size_t n) {
  return n == LARGO_APAGAR && detalle::g16(b) == cfg::ID_EQUIPO && b[2] == TIPO_APAGAR &&
         b[3] == static_cast<uint8_t>(~TIPO_APAGAR) && detalle::g16(b + 6) == crc16(b, 6);
}

// Tiempo en el aire de una trama LoRa, en milisegundos (formula de la hoja de datos del SX1278).
inline float tiempo_en_aire_ms(size_t bytes) {
  const float simbolo = powf(2.0f, cfg::LORA_SF) / cfg::LORA_BW_KHZ;  // ms
  const float num = 8.0f * bytes - 4.0f * cfg::LORA_SF + 28.0f + 16.0f;
  const float bloques = num > 0 ? ceilf(num / (4.0f * cfg::LORA_SF)) : 0.0f;
  return (cfg::LORA_PREAMBULO + 4.25f + 8.0f + bloques * cfg::LORA_CR) * simbolo;
}

}  // namespace proto
