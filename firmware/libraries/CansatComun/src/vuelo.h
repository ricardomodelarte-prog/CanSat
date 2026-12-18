// Estados del vuelo: ESPERA -> ASCENSO -> DESCENSO -> ATERRIZADO.
#pragma once
#include <math.h>
#include <stdint.h>
#include "config.h"

namespace vuelo {

enum class Estado : uint8_t { ESPERA = 0, ASCENSO = 1, DESCENSO = 2, ATERRIZADO = 3 };

inline const char* nombre(Estado e) {
  switch (e) {
    case Estado::ESPERA: return "ESPERA";
    case Estado::ASCENSO: return "ASCENSO";
    case Estado::DESCENSO: return "DESCENSO";
    case Estado::ATERRIZADO: return "ATERRIZADO";
  }
  return "?";
}

// Cierto solo si la condicion se mantiene sin interrupciones durante un tiempo.
class Mantenida {
 public:
  bool actualizar(bool condicion, uint32_t t_ms, uint32_t duracion_ms) {
    if (!condicion) {
      activa_ = false;
      return false;
    }
    if (!activa_) {
      activa_ = true;
      desde_ = t_ms;
    }
    return t_ms - desde_ >= duracion_ms;
  }
  void reiniciar() { activa_ = false; }

 private:
  bool activa_ = false;
  uint32_t desde_ = 0;
};

class Maquina {
 public:
  explicit Maquina(const cfg::PerfilVuelo& p = cfg::PERFIL_NORMAL) : p_(p) {}

  void perfil(const cfg::PerfilVuelo& p) { p_ = p; }
  const cfg::PerfilVuelo& perfil() const { return p_; }

  // altura en metros sobre el suelo; velocidad positiva hacia arriba.
  // Solo se llama con datos de presion validos.
  Estado actualizar(uint32_t t_ms, float altura, float velocidad) {
    if (!isfinite(altura) || !isfinite(velocidad)) return estado_;
    switch (estado_) {
      case Estado::ESPERA:
        if (cond_.actualizar(altura > p_.ascenso_m, t_ms, p_.ascenso_ms)) {
          maxima_ = altura;
          cambiar(Estado::ASCENSO, t_ms);
        }
        break;

      case Estado::ASCENSO:
        if (altura > maxima_) maxima_ = altura;
        if (cond_.actualizar(maxima_ - altura > p_.caida_m && velocidad < -p_.caida_ms, t_ms, p_.caida_tiempo_ms)) {
          cambiar(Estado::DESCENSO, t_ms);
        } else if (cond2_.actualizar(altura < 10.0f && fabsf(velocidad) < 1.0f, t_ms, 30000)) {
          cambiar(Estado::ESPERA, t_ms);  // ha vuelto al suelo sin soltarse
        }
        break;

      case Estado::DESCENSO:
        if (cond_.actualizar(fabsf(velocidad) < cfg::ATERRIZADO_VEL_MAX, t_ms, cfg::ATERRIZADO_TIEMPO_MS) ||
            t_ms - desde_ >= cfg::DESCENSO_MAX_MS) {
          cambiar(Estado::ATERRIZADO, t_ms);
        }
        break;

      case Estado::ATERRIZADO:
        break;  // de aqui no se sale
    }
    return estado_;
  }

  // Tras un reinicio en vuelo se recupera el estado guardado.
  void restaurar(Estado e, float maxima, uint32_t t_ms) {
    maxima_ = maxima;
    cambiar(e, t_ms);
  }

  Estado estado() const { return estado_; }
  float maxima() const { return maxima_; }

 private:
  void cambiar(Estado e, uint32_t t_ms) {
    estado_ = e;
    desde_ = t_ms;
    cond_.reiniciar();
    cond2_.reiniciar();
  }
  cfg::PerfilVuelo p_;
  Estado estado_ = Estado::ESPERA;
  uint32_t desde_ = 0;
  float maxima_ = 0.0f;
  Mantenida cond_, cond2_;
};

}  // namespace vuelo
