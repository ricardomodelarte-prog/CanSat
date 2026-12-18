/*
  01_i2c - Escaner del bus I2C

  QUE COMPRUEBA
    Que el BME280 (sensor de presion, temperatura y humedad) y el ADS1115
    (conversor de corriente y tension) responden en el bus I2C.

  QUE HAY QUE CONECTAR
    - ESP32 con el BME280 y el ADS1115 en los pines PIN_I2C_SDA y PIN_I2C_SCL
      de config.h (los dos modulos comparten los mismos dos cables).
    - Alimentacion de los dos modulos a 3,3 V y GND comun.
    - Direcciones: BME280 en I2C_BME280 y ADS1115 en I2C_ADS1115 (config.h).
    - No hace falta nada mas: ni radio, ni SD, ni propulsor.

  QUE SE DEBE VER (monitor serie a 115200)
    Cada 3 segundos, una lista de las direcciones encontradas y una ultima
    linea que empieza por "OK:" si estan los dos modulos.

  SI FALLA
    - No sale ninguna direccion: mira SDA y SCL (no estan cruzados), 3,3 V y GND.
    - Falta el BME280 pero aparece la 0x77: el pin SDO del modulo esta a 3,3 V.
      Hay que ponerlo a GND para que sea la 0x76.
    - Falta el ADS1115: el pin ADDR debe ir a GND para que sea la 0x48.
    - Salen direcciones raras: hay un cable suelto o un soldado mal.
*/

#include <Wire.h>
#include <CansatComun.h>
#include <ArranqueSeguro.h>

void setup() {
  propulsor_apagado();  // siempre lo primero
  Serial.begin(115200);
  delay(1500);  // tiempo para abrir el monitor serie
  Serial.println("01_i2c: escaner del bus I2C");

  Wire.begin(cfg::PIN_I2C_SDA, cfg::PIN_I2C_SCL);
  Wire.setClock(cfg::I2C_HZ);
}

void loop() {
  bool hayBme = false;
  bool hayAds = false;
  bool hayBmeOtra = false;  // BME280 con la direccion alternativa 0x77
  int total = 0;

  Serial.println("--- Buscando dispositivos ---");
  for (uint8_t dir = 1; dir < 127; dir++) {
    Wire.beginTransmission(dir);
    if (Wire.endTransmission() == 0) {  // 0 = alguien ha contestado
      total++;
      if (dir == cfg::I2C_BME280) {
        hayBme = true;
        Serial.printf("  Encontrado 0x%02X: BME280\n", dir);
      } else if (dir == cfg::I2C_ADS1115) {
        hayAds = true;
        Serial.printf("  Encontrado 0x%02X: ADS1115\n", dir);
      } else {
        if (dir == 0x77) hayBmeOtra = true;
        Serial.printf("  Encontrado 0x%02X: desconocido\n", dir);
      }
    }
  }
  Serial.printf("Dispositivos encontrados: %d\n", total);

  if (hayBme && hayAds) {
    Serial.printf("OK: estan el BME280 (0x%02X) y el ADS1115 (0x%02X)\n", cfg::I2C_BME280, cfg::I2C_ADS1115);
  } else {
    if (!hayBme) {
      Serial.printf("FALLO: no responde el BME280 (0x%02X)%s\n", cfg::I2C_BME280,
                    hayBmeOtra ? ". Hay algo en 0x77: pon SDO a GND" : "");
    }
    if (!hayAds) {
      Serial.printf("FALLO: no responde el ADS1115 (0x%02X). Mira que ADDR este a GND\n", cfg::I2C_ADS1115);
    }
  }
  Serial.println();
  delay(3000);
}
