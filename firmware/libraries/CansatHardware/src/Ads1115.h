// Controlador minimo del ADS1115. Se escribe aparte porque el programa de vuelo
// necesita tres medidas cada 20 ms, con un tiempo maximo conocido y sin bloquearse
// si el modulo se desconecta.
#pragma once
#include <Arduino.h>
#include <Wire.h>
#include <config.h>

class Ads1115 {
 public:
  enum Canal : uint16_t {
    CORRIENTE = (0b001u << 12) | (0b101u << 9),  // AIN0 - AIN3, fondo 0,256 V
    TENSION = (0b010u << 12) | (0b010u << 9),    // AIN1 - AIN3, fondo 2,048 V
    ENTRADA_HV = (0b110u << 12) | (0b001u << 9), // AIN2 - masa, fondo 4,096 V
  };

  bool begin(TwoWire& bus, uint8_t direccion = cfg::I2C_ADS1115) {
    bus_ = &bus;
    dir_ = direccion;
    bus_->beginTransmission(dir_);
    return bus_->endTransmission() == 0;
  }

  // Hace una medida (unos 1,5 ms). Devuelve false si el modulo no responde.
  bool medir(Canal canal, int16_t& cuentas) {
    const uint16_t orden = 0x8000u | canal | 0x0100u | (0b111u << 5) | 0b11u;  // una medida, 860/s
    if (!escribir(REG_CONFIG, orden)) return false;
    delayMicroseconds(1150);
    const uint32_t t0 = micros();
    uint16_t r = 0;
    do {
      if (!leer(REG_CONFIG, r)) return false;
      if (r & 0x8000u) {
        // Comprueba que la configuracion es la pedida: si el modulo se ha reiniciado
        // por una chispa, la medida seria de otro canal.
        if ((r & 0x7FFFu) != (orden & 0x7FFFu) || !leer(REG_DATO, r)) return false;
        cuentas = static_cast<int16_t>(r);
        return true;
      }
    } while (micros() - t0 < 1500);
    return false;
  }

 private:
  static constexpr uint8_t REG_DATO = 0, REG_CONFIG = 1;
  bool escribir(uint8_t reg, uint16_t v) {
    bus_->beginTransmission(dir_);
    bus_->write(reg);
    bus_->write(static_cast<uint8_t>(v >> 8));
    bus_->write(static_cast<uint8_t>(v & 0xFF));
    return bus_->endTransmission() == 0;
  }
  bool leer(uint8_t reg, uint16_t& v) {
    bus_->beginTransmission(dir_);
    bus_->write(reg);
    if (bus_->endTransmission() != 0) return false;
    if (bus_->requestFrom(dir_, static_cast<uint8_t>(2)) != 2) return false;
    v = static_cast<uint16_t>(bus_->read()) << 8;
    v |= static_cast<uint16_t>(bus_->read());
    return true;
  }
  TwoWire* bus_ = nullptr;
  uint8_t dir_ = 0;
};
