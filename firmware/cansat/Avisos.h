// Zumbador y LED. No se sabe aun si el zumbador sera activo o pasivo: tone()
// sirve para los dos.
#pragma once
#include <Arduino.h>
#include <CansatComun.h>

class Avisos {
 public:
  enum class Sonido { NADA, ARRANQUE_OK, ARRANQUE_FALLO, TAPON_EN_ESPERA, FALLO_TRANSISTOR, BALIZA };

  void iniciar() {
    pinMode(cfg::PIN_ZUMBADOR, OUTPUT);
    digitalWrite(cfg::PIN_ZUMBADOR, LOW);
    pinMode(cfg::PIN_LED, OUTPUT);
    digitalWrite(cfg::PIN_LED, LOW);
  }

  // t_inicio: cuando empezo el aviso de arranque (solo para ARRANQUE_*).
  void actualizar(uint32_t t, Sonido s, uint32_t t_inicio, bool todo_bien) {
    bool sonar = false;
    switch (s) {
      case Sonido::NADA: break;
      case Sonido::ARRANQUE_OK: sonar = pitidos(t - t_inicio, 300, 0, 1); break;         // un pitido largo
      case Sonido::ARRANQUE_FALLO: sonar = pitidos(t - t_inicio, 150, 150, 3); break;    // tres cortos
      case Sonido::TAPON_EN_ESPERA: sonar = pitidos(t % 5000, 80, 0, 1); break;         // recuerda que esta armado
      case Sonido::FALLO_TRANSISTOR: sonar = pitidos(t % 200, 100, 100, 1); break;      // sin parar
      case Sonido::BALIZA: sonar = pitidos(t % 2000, 400, 0, 1); break;                 // para encontrarlo
    }
    if (sonar != sonando_) {
      sonando_ = sonar;
      if (sonar) tone(cfg::PIN_ZUMBADOR, 2700);
      else {
        noTone(cfg::PIN_ZUMBADOR);
        digitalWrite(cfg::PIN_ZUMBADOR, LOW);
      }
    }
    // LED: lento (1 Hz) si todo va bien, rapido (5 Hz) si falla algun modulo.
    digitalWrite(cfg::PIN_LED, ((t / (todo_bien ? 500 : 100)) % 2) ? HIGH : LOW);
  }

 private:
  static bool pitidos(uint32_t fase, uint32_t on, uint32_t off, uint32_t veces) {
    const uint32_t ciclo = on + off;
    if (fase >= ciclo * veces) return false;
    return fase % ciclo < on;
  }
  bool sonando_ = false;
};
