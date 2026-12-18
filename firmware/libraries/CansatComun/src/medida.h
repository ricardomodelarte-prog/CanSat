// Conversion de las lecturas del ADS1115 en corriente y tension del propulsor.
#pragma once
#include <stdint.h>
#include "config.h"

namespace med {

// Fondos de escala del ADS1115 que usamos (voltios)
constexpr float FS_CORRIENTE_V = 0.256f;  // 0,0078 microamperios por paso
constexpr float FS_TENSION_V = 2.048f;    // 1,25 V de alta tension por paso
constexpr float FS_HV_IN_V = 4.096f;

inline float cuentas_a_voltios(int16_t cuentas, float fondo_escala_v) {
  return cuentas * fondo_escala_v / 32768.0f;
}

// Corriente del anillo en microamperios. La entrada es (anillo - referencia).
// El ionizador es negativo: la corriente sale de la referencia hacia el anillo y
// la lectura es negativa. Se cambia el signo para que "funcionando" sea positivo.
inline float corriente_uA(int16_t cuentas) {
  const float v = cuentas_a_voltios(cuentas, FS_CORRIENTE_V);
  return -v / cfg::R_CORRIENTE_OHM * 1.0e6f * cfg::CAL_CORRIENTE;
}

// El conversor ha llegado a su tope: la corriente real es mayor que la medida.
inline bool corriente_saturada(int16_t cuentas) { return cuentas >= 32767 || cuentas <= -32768; }

// Tension del hilo en voltios, con su signo (negativa con el ionizador).
// La entrada es (divisor - referencia).
inline float tension_hilo_V(int16_t cuentas) {
  const float v = cuentas_a_voltios(cuentas, FS_TENSION_V);
  return v * (cfg::R_DIVISOR_ALTA_OHM + cfg::R_DIVISOR_BAJA_OHM) / cfg::R_DIVISOR_BAJA_OHM * cfg::CAL_TENSION;
}

// Tension a la entrada del generador (los 12 V, despues de los dos transistores).
inline float tension_entrada_hv_V(int16_t cuentas) {
  const float v = cuentas_a_voltios(cuentas, FS_HV_IN_V);
  return v * (cfg::R_HV_IN_ALTA_OHM + cfg::R_HV_IN_BAJA_OHM) / cfg::R_HV_IN_BAJA_OHM;
}

}  // namespace med
