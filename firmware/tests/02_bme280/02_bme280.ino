/*
  02_bme280 - Temperatura, presion y humedad

  QUE COMPRUEBA
    Que el BME280 mide con valores razonables y que atmosfera.h calcula bien
    la densidad del aire y la altura relativa a partir de esas medidas.

  QUE HAY QUE CONECTAR
    - BME280 en PIN_I2C_SDA y PIN_I2C_SCL (direccion I2C_BME280 de config.h).
    - Nada mas. Antes de este programa conviene haber pasado 01_i2c.

  BIBLIOTECA EXTERNA
    "Adafruit BME280 Library" (el gestor de bibliotecas instala tambien
    "Adafruit Unified Sensor" y "Adafruit BusIO").

  QUE SE DEBE VER (monitor serie a 115200)
    Una linea por segundo que empieza por "OK:" con:
      - temperatura: la de la habitacion (15 a 30 C)
      - presion: unos 950 a 1030 hPa al nivel del mar (menos si estas alto)
      - humedad: entre 20 y 80 %
      - densidad: cerca de 1,2 kg/m3 al nivel del mar
      - altura: cerca de 0 m. Los primeros 5 s se usan para fijar el cero.
    Prueba: sube el sensor 2 m y la altura debe subir unos 2 m (con un ruido
    de +-1 m, porque 1 m son solo 0,12 hPa). Escribe cualquier cosa y pulsa
    Enter para volver a poner la altura a cero.
    Si respiras sobre el sensor, la humedad debe subir.

  SI FALLA
    - "no se encuentra el BME280": revisa 01_i2c, cables y la direccion 0x76.
    - "es un BMP280": el modulo que tienes no mide humedad. Hay que cambiarlo.
    - Valores fuera de rango o "nan": cable suelto, o modulo defectuoso.
    - Temperatura 1 o 2 grados alta: es normal si el modulo esta pegado al ESP32.
*/

#include <Wire.h>
#include <Adafruit_BME280.h>
#include <CansatComun.h>
#include <ArranqueSeguro.h>

Adafruit_BME280 bme;

// Referencia para la altura relativa: media de las primeras lecturas
constexpr int LECTURAS_REFERENCIA = 5;
int lecturasHechas = 0;
float sumaPresion = 0.0f;
float sumaTemperatura = 0.0f;
float presionCero_pa = NAN;
float temperaturaCero_c = NAN;

// Valores que consideramos razonables en el taller
constexpr float TEMP_MIN_C = -40.0f;
constexpr float TEMP_MAX_C = 85.0f;
constexpr float PRESION_MIN_PA = 30000.0f;
constexpr float PRESION_MAX_PA = 110000.0f;

void setup() {
  propulsor_apagado();  // siempre lo primero
  Serial.begin(115200);
  delay(1500);
  Serial.println("02_bme280: temperatura, presion y humedad");

  Wire.begin(cfg::PIN_I2C_SDA, cfg::PIN_I2C_SCL);
  Wire.setClock(cfg::I2C_HZ);

  if (!bme.begin(cfg::I2C_BME280, &Wire)) {
    const uint8_t id = bme.sensorID();  // el BME280 da 0x60; el BMP280, 0x56 a 0x58
    if (id >= 0x56 && id <= 0x58) {
      Serial.println("FALLO: es un BMP280 (no mide humedad). Hay que cambiarlo por un BME280");
    } else {
      Serial.printf("FALLO: no se encuentra el BME280 en 0x%02X (identificador leido 0x%02X)\n", cfg::I2C_BME280, id);
    }
    while (true) delay(1000);  // paramos aqui
  }
  Serial.println("BME280 encontrado. Fijando la altura cero, no lo muevas...");
}

void loop() {
  delay(1000);

  // Si se escribe algo por el monitor serie, se vuelve a fijar el cero
  if (Serial.available()) {
    while (Serial.available()) Serial.read();
    lecturasHechas = 0;
    sumaPresion = 0.0f;
    sumaTemperatura = 0.0f;
    presionCero_pa = NAN;
    Serial.println("Altura a cero otra vez. Espera 5 s...");
  }

  const float t_c = bme.readTemperature();
  const float p_pa = bme.readPressure();
  const float hr_pct = bme.readHumidity();

  const bool valido = isfinite(t_c) && isfinite(p_pa) && isfinite(hr_pct) && t_c > TEMP_MIN_C &&
                      t_c < TEMP_MAX_C && p_pa > PRESION_MIN_PA && p_pa < PRESION_MAX_PA && hr_pct >= 0.0f &&
                      hr_pct <= 100.0f;
  if (!valido) {
    Serial.printf("FALLO: lectura imposible (T=%.1f C, P=%.0f Pa, H=%.1f %%). Mira cables y modulo\n", t_c, p_pa, hr_pct);
    return;
  }

  // Los primeros segundos fijan el punto cero de altura
  if (lecturasHechas < LECTURAS_REFERENCIA) {
    sumaPresion += p_pa;
    sumaTemperatura += t_c;
    lecturasHechas++;
    if (lecturasHechas == LECTURAS_REFERENCIA) {
      presionCero_pa = sumaPresion / LECTURAS_REFERENCIA;
      temperaturaCero_c = sumaTemperatura / LECTURAS_REFERENCIA;
    }
  }

  const float densidad = atm::densidad_kgm3(p_pa, t_c, hr_pct);
  const float altura = atm::altura_m(p_pa, presionCero_pa, temperaturaCero_c);  // nan hasta que hay cero

  Serial.printf("OK: T=%.2f C  P=%.2f hPa  H=%.1f %%  densidad=%.3f kg/m3  ", t_c, p_pa / 100.0f, hr_pct, densidad);
  if (isfinite(altura)) {
    Serial.printf("altura=%.1f m\n", altura);
  } else {
    Serial.println("altura=fijando el cero...");
  }
}
