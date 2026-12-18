// Memoria que sobrevive a un reinicio de la placa (pero no a quitar la bateria).
// Si la placa se reinicia en pleno vuelo, el programa recupera el estado y la
// presion del suelo, y deja el propulsor apagado para siempre.
#pragma once
#include <Arduino.h>
#include <esp_attr.h>
#include <string.h>

namespace rtc {

struct Guardado {
  uint32_t magia;
  uint8_t estado;        // vuelo::Estado
  float p0_pa, t0_c;     // referencia del suelo
  float maxima_m;        // altura maxima alcanzada
  uint32_t definitivos;  // motivos de apagado definitivo
  uint16_t secuencia;    // numero de la proxima trama de radio
  uint32_t comprobacion;
};

constexpr uint32_t MAGIA = 0xCA5A7001u;

// FNV-1a de todos los bytes menos el de comprobacion.
inline uint32_t suma(const Guardado& g) {
  const uint8_t* b = reinterpret_cast<const uint8_t*>(&g);
  uint32_t h = 2166136261u;
  for (size_t i = 0; i < offsetof(Guardado, comprobacion); i++) h = (h ^ b[i]) * 16777619u;
  return h;
}

RTC_NOINIT_ATTR static Guardado memoria;

inline void guardar(uint8_t estado, float p0, float t0, float maxima, uint32_t definitivos, uint16_t secuencia) {
  Guardado g;
  memset(&g, 0, sizeof(g));  // los huecos entre campos tambien quedan a cero
  g.magia = MAGIA;
  g.estado = estado;
  g.p0_pa = p0;
  g.t0_c = t0;
  g.maxima_m = maxima;
  g.definitivos = definitivos;
  g.secuencia = secuencia;
  g.comprobacion = suma(g);
  memoria = g;
}

// Devuelve false si lo guardado no es valido (por ejemplo, tras quitar la bateria).
inline bool leer(Guardado& g) {
  g = memoria;
  return g.magia == MAGIA && g.comprobacion == suma(g);
}

}  // namespace rtc
