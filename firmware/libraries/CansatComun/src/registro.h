// Una fila de datos para la tarjeta microSD.
#pragma once
#include <math.h>
#include <stdint.h>
#include <stdio.h>

namespace reg {

struct Registro {
  uint32_t t_ms = 0;
  uint8_t estado = 0;
  float presion_pa = NAN, temperatura_c = NAN, humedad_pct = NAN;
  float altura_m = NAN, velocidad_ms = NAN;
  float corriente_ua = NAN, tension_v = NAN, hv_in_v = NAN, bateria_v = NAN;
  bool tapon = false, hv_on = false, hv_estable = false, radio_on = false;
  uint32_t motivos = 0;
  uint8_t fallos = 0;
  int32_t lat_e7 = 0, lon_e7 = 0;
  uint8_t satelites = 0;
};

constexpr const char* CABECERA =
    "t_ms,estado,presion_pa,temperatura_c,humedad_pct,altura_m,velocidad_ms,corriente_ua,tension_v,hv_in_v,"
    "bateria_v,tapon,hv_on,hv_estable,motivos,fallos,lat_e7,lon_e7,satelites,radio_on\n";

constexpr size_t LARGO_MAX = 200;

namespace detalle {
// Un hueco vacio significa "sin dato".
inline int numero(char* b, size_t n, float v, int decimales) {
  return isfinite(v) ? snprintf(b, n, "%.*f,", decimales, static_cast<double>(v)) : snprintf(b, n, ",");
}
}  // namespace detalle

// Escribe la fila terminada en salto de linea. Devuelve su largo, o 0 si no cabe.
inline size_t fila(const Registro& r, char* b, size_t n) {
  if (n < LARGO_MAX) return 0;
  const float v[] = {r.presion_pa, r.temperatura_c, r.humedad_pct, r.altura_m, r.velocidad_ms, r.corriente_ua, r.tension_v, r.hv_in_v, r.bateria_v};
  const int dec[] = {1, 2, 1, 2, 2, 3, 0, 2, 3};
  int p = snprintf(b, n, "%lu,%u,", static_cast<unsigned long>(r.t_ms), r.estado);
  for (int i = 0; i < 9; i++) {
    p += detalle::numero(b + p, n - p, v[i], dec[i]);
    if (p < 0 || static_cast<size_t>(p) >= n) return 0;
  }
  p += snprintf(b + p, n - p, "%d,%d,%d,%lu,%u,%ld,%ld,%u,%d\n", r.tapon, r.hv_on, r.hv_estable, static_cast<unsigned long>(r.motivos),
                r.fallos, static_cast<long>(r.lat_e7), static_cast<long>(r.lon_e7), r.satelites, r.radio_on);
  return static_cast<size_t>(p) < n ? static_cast<size_t>(p) : 0;
}

}  // namespace reg
