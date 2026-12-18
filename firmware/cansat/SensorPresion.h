// BME280 (presion, temperatura y humedad) con comprobaciones para el vuelo.
// Si el sensor se reinicia por una chispa vuelve al modo dormido y repetiria
// siempre la ultima medida: por eso se mira cada segundo que siga en modo normal.
#pragma once
#include <Adafruit_BME280.h>
#include <Wire.h>
#include <CansatComun.h>

class SensorPresion {
 public:
  // Puede tardar unos 50 ms: solo se llama con el propulsor apagado.
  bool iniciar(TwoWire& bus) {
    bus_ = &bus;
    ok_ = bme_.begin(cfg::I2C_BME280, bus_);
    if (ok_) {
      // Modo normal, medida continua. Temperatura x2, presion x8, humedad x1,
      // filtro x2 y 0,5 ms de pausa: una medida nueva cada unos 25 ms.
      bme_.setSampling(Adafruit_BME280::MODE_NORMAL, Adafruit_BME280::SAMPLING_X2, Adafruit_BME280::SAMPLING_X8,
                       Adafruit_BME280::SAMPLING_X1, Adafruit_BME280::FILTER_X2, Adafruit_BME280::STANDBY_MS_0_5);
      ok_ = comprobar();
    }
    return ok_;
  }

  // Devuelve false si la presion o la temperatura no responden o son imposibles.
  // La humedad es opcional: si es imposible se deja sin dato.
  bool leer(float& p_pa, float& t_c, float& hr_pct) {
    if (!ok_) return false;
    const float t = bme_.readTemperature();
    const float p = bme_.readPressure();
    const float h = bme_.readHumidity();
    if (!(t > -40.0f && t < 85.0f && p > 30000.0f && p < 110000.0f)) return false;
    t_c = t;
    p_pa = p;
    hr_pct = (h >= 0.0f && h <= 100.0f) ? h : NAN;
    return true;
  }

  // Lee directamente dos registros: el numero del chip (0x60) y el modo (normal = 3).
  bool comprobar() {
    uint8_t id = 0, modo = 0;
    if (!leer_registro(0xD0, id) || !leer_registro(0xF4, modo)) return false;
    return id == 0x60 && (modo & 0x03) == 0x03;
  }

  void marcar_fallo() { ok_ = false; }
  bool ok() const { return ok_; }

 private:
  bool leer_registro(uint8_t reg, uint8_t& v) {
    bus_->beginTransmission(cfg::I2C_BME280);
    bus_->write(reg);
    if (bus_->endTransmission() != 0) return false;
    if (bus_->requestFrom(cfg::I2C_BME280, static_cast<uint8_t>(1)) != 1) return false;
    v = static_cast<uint8_t>(bus_->read());
    return true;
  }
  Adafruit_BME280 bme_;
  TwoWire* bus_ = nullptr;
  bool ok_ = false;
};
