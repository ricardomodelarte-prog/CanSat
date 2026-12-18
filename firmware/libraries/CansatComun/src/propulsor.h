// ============================================================================
//  Interbloqueos del propulsor de alta tension.
//
//  Regla: por defecto esta apagado. Solo se enciende si TODAS las condiciones se
//  cumplen a la vez, y hay motivos que lo apagan para siempre en ese vuelo.
//  El tapon de armado es aparte: sin el, el generador no tiene corriente aunque
//  este codigo se equivoque.
// ============================================================================
#pragma once
#include <math.h>
#include <stdint.h>
#include "config.h"
#include "vuelo.h"

namespace hv {

enum Motivo : uint32_t {
  M_NINGUNO = 0,
  // Pasajeros: si desaparecen, se puede volver a encender
  M_ESTADO = 1u << 0,      // no estamos en DESCENSO
  M_ALTURA = 1u << 1,      // sin altura valida
  M_VELOCIDAD = 1u << 2,   // no cae
  M_PRESION = 1u << 3,     // el sensor de presion no responde
  M_MEDIDA = 1u << 4,      // el ADS1115 no responde: no podriamos vigilar
  M_BATERIA = 1u << 5,
  M_TAPON = 1u << 6,
  M_PAUSA = 1u << 7,       // descanso despues de un fallo
  // Definitivos: ya no se enciende en este vuelo
  M_ORDEN = 1u << 16,      // orden de apagado desde tierra
  M_TIEMPO = 1u << 17,     // tiempo total agotado
  M_FALLOS = 1u << 18,     // demasiados fallos electricos
  M_REINICIO = 1u << 19,   // la placa se reinicio en vuelo
  M_SUELO = 1u << 20,      // ya ha bajado de la altura minima o ha aterrizado
  M_TRANSISTOR = 1u << 21, // hay tension con los transistores apagados
  M_VIGILANTE = 1u << 22,  // el programa de control se quedo colgado con el propulsor encendido
};
constexpr uint32_t M_DEFINITIVOS = 0xFFFF0000u;

struct Entradas {
  uint32_t t_ms = 0;
  vuelo::Estado estado = vuelo::Estado::ESPERA;
  bool presion_ok = false;
  float altura_m = NAN;
  float velocidad_ms = NAN;
  bool medida_ok = false;     // el ADS1115 responde
  bool medida_nueva = false;  // hay una medida electrica desde la ultima llamada
  float corriente_ua = NAN;
  bool corriente_saturada = false;
  float tension_v = NAN;
  float hv_in_v = NAN;
  float bateria_v = NAN;
  bool tapon = false;
};

struct Salidas {
  bool armar = false;    // transistor Q1
  bool disparo = false;  // transistor Q2
};

class Propulsor {
 public:
  explicit Propulsor(const cfg::PerfilVuelo& p = cfg::PERFIL_NORMAL) : p_(p) {}
  void perfil(const cfg::PerfilVuelo& p) { p_ = p; }

  // No existe ninguna funcion contraria: apagar es definitivo.
  void bloquear(Motivo m) { definitivos_ |= (m & M_DEFINITIVOS); }

  Salidas actualizar(const Entradas& e) {
    vigilar_medidas(e);
    pasajeros_ = condiciones(e);

    if ((definitivos_ | pasajeros_) != 0) {
      apagar(e.t_ms);
      return sal_;
    }
    if (!usado_) {
      usado_ = true;
      t_primero_ = e.t_ms;
    }
    if (e.t_ms - t_primero_ >= cfg::HV_TIEMPO_TOTAL_MS) {
      definitivos_ |= M_TIEMPO;
      apagar(e.t_ms);
      return sal_;
    }
    if (!en_ciclo_) {
      en_ciclo_ = true;
      t_ciclo_ = e.t_ms;
    }
    const uint32_t fase = (e.t_ms - t_ciclo_) % (p_.hv_on_ms + p_.hv_off_ms);
    poner(true, fase < p_.hv_on_ms, e.t_ms);
    return sal_;
  }

  Salidas salidas() const { return sal_; }
  uint32_t motivos() const { return definitivos_ | pasajeros_; }
  bool bloqueado() const { return definitivos_ != 0; }
  uint8_t fallos() const { return fallos_; }
  // La tension ya se ha asentado tras el ultimo cambio: la medida sirve para promediar.
  bool estable(uint32_t t_ms) const { return t_ms - t_cambio_ >= cfg::HV_ESTABLECE_MS; }

 private:
  uint32_t condiciones(const Entradas& e) {
    uint32_t m = 0;
    if (e.estado != vuelo::Estado::DESCENSO) m |= M_ESTADO;
    if (e.estado == vuelo::Estado::ATERRIZADO) definitivos_ |= M_SUELO;
    if (!e.presion_ok) m |= M_PRESION;
    if (!isfinite(e.altura_m)) {
      m |= M_ALTURA;
    } else if (e.altura_m < p_.altura_min_hv_m) {
      m |= M_ALTURA;
      // En plena caida, pasar por debajo del minimo lo apaga para siempre.
      if (e.estado == vuelo::Estado::DESCENSO && e.presion_ok) definitivos_ |= M_SUELO;
    }
    if (!(e.velocidad_ms < -cfg::HV_CAIDA_MIN_MS)) m |= M_VELOCIDAD;  // tambien si es NAN
    if (!e.medida_ok) m |= M_MEDIDA;
    if (!(e.bateria_v >= cfg::BATERIA_MIN_V)) m |= M_BATERIA;
    if (!e.tapon) m |= M_TAPON;
    if (en_pausa_) {
      if (e.t_ms - t_pausa_ >= cfg::HV_PAUSA_FALLO_MS) en_pausa_ = false;
      else m |= M_PAUSA;
    }
    return m;
  }

  void vigilar_medidas(const Entradas& e) {
    if (!e.medida_ok || !e.medida_nueva) return;
    const bool asentado = estable(e.t_ms);
    if (sal_.disparo) {
      n_transistor_ = 0;
      const float i = fabsf(e.corriente_ua), v = fabsf(e.tension_v);
      bool mal = e.corriente_saturada || !(i <= cfg::HV_CORRIENTE_MAX_UA) || !(v <= cfg::HV_TENSION_MAX_V);
      if (asentado) mal = mal || v < cfg::HV_TENSION_MIN_V || !(e.hv_in_v >= cfg::HV_IN_ENCENDIDO_MIN_V);
      n_mal_ = mal ? n_mal_ + 1 : 0;
      if (n_mal_ >= cfg::HV_MUESTRAS_FALLO) {
        n_mal_ = 0;
        en_pausa_ = true;
        t_pausa_ = e.t_ms;
        if (++fallos_ >= cfg::HV_FALLOS_MAX) definitivos_ |= M_FALLOS;
      }
    } else {
      n_mal_ = 0;
      const bool hay_tension = asentado && e.hv_in_v > cfg::HV_IN_APAGADO_MAX_V;
      n_transistor_ = hay_tension ? n_transistor_ + 1 : 0;
      if (n_transistor_ >= cfg::HV_MUESTRAS_FALLO) {
        n_transistor_ = cfg::HV_MUESTRAS_FALLO;
        definitivos_ |= M_TRANSISTOR;
      }
    }
  }

  void apagar(uint32_t t_ms) {
    en_ciclo_ = false;
    poner(false, false, t_ms);
  }
  void poner(bool armar, bool disparo, uint32_t t_ms) {
    if (disparo != sal_.disparo) t_cambio_ = t_ms;
    sal_.armar = armar;
    sal_.disparo = disparo;
  }

  cfg::PerfilVuelo p_;
  Salidas sal_;
  uint32_t definitivos_ = 0, pasajeros_ = M_ESTADO;
  bool usado_ = false, en_ciclo_ = false, en_pausa_ = false;
  uint32_t t_primero_ = 0, t_ciclo_ = 0, t_cambio_ = 0, t_pausa_ = 0;
  uint8_t n_mal_ = 0, n_transistor_ = 0, fallos_ = 0;
};

// Media de las ultimas medidas de cada fase, para la trama de radio.
class MediaFase {
 public:
  void anadir(float x) {
    if (!isfinite(x)) return;
    suma_ += x;
    n_++;
  }
  // Devuelve la media y empieza de nuevo. Sin datos nuevos, repite la anterior.
  float cerrar() {
    if (n_ > 0) {
      ultima_ = static_cast<float>(suma_ / n_);
      suma_ = 0.0;
      n_ = 0;
    }
    return ultima_;
  }

 private:
  double suma_ = 0.0;
  uint32_t n_ = 0;
  float ultima_ = NAN;
};

}  // namespace hv
