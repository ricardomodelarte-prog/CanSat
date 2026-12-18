// Altitud, densidad del aire y velocidad vertical a partir de la presion.
#pragma once
#include <math.h>
#include <stdint.h>

namespace atm {

constexpr float G = 9.80665f;
constexpr float R_AIRE = 287.05f;   // J/(kg K), aire seco
constexpr float R_VAPOR = 461.5f;   // J/(kg K), vapor de agua
constexpr float GRADIENTE = 0.0065f;  // K/m, atmosfera estandar

// Altura en metros sobre el punto donde la presion era p0_pa y la temperatura t0_c.
inline float altura_m(float p_pa, float p0_pa, float t0_c) {
  if (!(p_pa > 0.0f) || !(p0_pa > 0.0f)) return NAN;
  const float t0 = t0_c + 273.15f;
  return t0 / GRADIENTE * (1.0f - powf(p_pa / p0_pa, R_AIRE * GRADIENTE / G));
}

// Presion de vapor de saturacion en Pa (formula de Magnus).
inline float presion_saturacion_pa(float t_c) {
  return 611.2f * expf(17.62f * t_c / (243.12f + t_c));
}

// Densidad del aire humedo en kg/m3. El vapor pesa menos que el aire seco.
inline float densidad_kgm3(float p_pa, float t_c, float hr_pct) {
  const float t = t_c + 273.15f;
  const float pv = hr_pct / 100.0f * presion_saturacion_pa(t_c);
  return (p_pa - pv) / (R_AIRE * t) + pv / (R_VAPOR * t);
}

// Filtro alfa-beta: sigue la altura y calcula la velocidad sin amplificar el ruido.
class FiltroAltura {
 public:
  void reiniciar(float h) {
    h_ = h;
    v_ = 0.0f;
    iniciado_ = true;
  }
  void actualizar(float medida, float dt) {
    if (!isfinite(medida) || !(dt > 0.0f)) return;
    if (!iniciado_ || dt > 2.0f) {  // primer dato o demasiado tiempo sin datos
      reiniciar(medida);
      return;
    }
    const float prevista = h_ + v_ * dt;
    const float error = medida - prevista;
    h_ = prevista + ALFA * error;
    v_ += BETA / dt * error;
  }
  float altura() const { return h_; }
  float velocidad() const { return v_; }  // positiva hacia arriba
  bool listo() const { return iniciado_; }

 private:
  // Para 25 medidas por segundo: responde en unos 0,4 s.
  static constexpr float ALFA = 0.15f;
  static constexpr float BETA = 0.012f;
  float h_ = 0.0f, v_ = 0.0f;
  bool iniciado_ = false;
};

// Presion del suelo. En la rampa se corrige despacio, porque en 4 horas el tiempo
// atmosferico puede mover la presion varios hPa (unos 8 m de altura por hPa).
class ReferenciaSuelo {
 public:
  // Devuelve true cuando ya hay referencia. "quieto" solo es cierto en ESPERA.
  bool actualizar(float p_pa, float t_c, float altura, float velocidad, bool en_espera) {
    if (!isfinite(p_pa) || !isfinite(t_c)) return lista();
    if (n_ < MUESTRAS) {
      n_++;
      p0_ += (p_pa - p0_) / n_;
      t0_ += (t_c - t0_) / n_;
      return lista();
    }
    if (en_espera && fabsf(velocidad) < 0.5f && fabsf(altura) < 15.0f) {
      p0_ += (p_pa - p0_) * K;
      t0_ += (t_c - t0_) * K;
    }
    return true;
  }
  void restaurar(float p0_pa, float t0_c) {
    p0_ = p0_pa;
    t0_ = t0_c;
    n_ = MUESTRAS;
  }
  bool lista() const { return n_ >= MUESTRAS; }
  float p0() const { return static_cast<float>(p0_); }
  float t0() const { return static_cast<float>(t0_); }

 private:
  static constexpr uint16_t MUESTRAS = 50;   // 2 s
  static constexpr double K = 1.0 / 1500.0;  // 60 s a 25 medidas por segundo
  // En double: con float, las correcciones pequenas se pierden al redondear.
  double p0_ = 0.0, t0_ = 0.0;
  uint16_t n_ = 0;
};

}  // namespace atm
