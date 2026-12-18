// Deja el propulsor apagado. Es lo PRIMERO que hace cualquier programa de este
// proyecto que vaya en la placa del CanSat. Antes de ejecutarse, las resistencias
// R12 y R15 ya mantienen apagados los transistores.
#pragma once
#include <Arduino.h>
#include <config.h>

inline void propulsor_apagado() {
  digitalWrite(cfg::PIN_HV_DISPARO, LOW);
  digitalWrite(cfg::PIN_HV_ARMAR, LOW);
  pinMode(cfg::PIN_HV_DISPARO, OUTPUT);
  pinMode(cfg::PIN_HV_ARMAR, OUTPUT);
  digitalWrite(cfg::PIN_HV_DISPARO, LOW);
  digitalWrite(cfg::PIN_HV_ARMAR, LOW);
}
