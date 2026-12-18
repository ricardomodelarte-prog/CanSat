/*
  05_gps - GPS (Beitian BN-220 o compatible) con TinyGPSPlus

  QUE COMPRUEBA
    1. Que llegan datos del GPS por el puerto serie 2 (aunque no haya posicion).
    2. Que esos datos son frases NMEA correctas (el control de errores las acepta).
    3. Cuantos satelites ve y, cuando los hay suficientes, la posicion.

  QUE HAY QUE CONECTAR
    - GPS a 3,3 V y GND (el BN-220 va a 3,3 V a 5 V; mira tu modulo).
    - TX del GPS al pin PIN_GPS_RX de la placa, y RX del GPS al pin PIN_GPS_TX
      (los cables van CRUZADOS: lo que sale de uno entra en el otro).
    - Velocidad: 9600 baudios, que es la de fabrica del BN-220.
    - Para tener posicion hay que sacarlo al EXTERIOR o ponerlo junto a una
      ventana, con la antena (la parte ceramica) hacia el cielo.

  QUE SE DEBE VER (monitor serie a 115200)
    Una linea por segundo. Las primeras veces, sin posicion:
      OK: llegan datos del GPS (...), todavia sin posicion
    Pasados unos minutos en exterior (el primer arranque en frio puede tardar
    hasta 5 minutos, los siguientes unos segundos):
      OK: posicion valida ...  con latitud, longitud, altura y satelites.
    La luz del modulo suele parpadear cuando tiene posicion.

  SI FALLA
    - "no llega ningun caracter": TX y RX estan sin cruzar, falta alimentacion
      o el cable esta suelto. Cambia los dos cables de sitio.
    - "llegan caracteres pero no frases correctas": la velocidad no es 9600
      (algunos GPS vienen a 38400) o hay mucho ruido en el cable.
    - Datos pero siempre 0 satelites: dentro de un edificio no hay senal.
    - Puedes poner MOSTRAR_NMEA a true para ver el texto crudo del GPS.

  BIBLIOTECA EXTERNA
    "TinyGPSPlus" (de Mikal Hart) en el gestor de bibliotecas.
*/

#include <TinyGPSPlus.h>
#include <CansatComun.h>
#include <ArranqueSeguro.h>

constexpr uint32_t BAUDIOS_GPS = 9600;
constexpr bool MOSTRAR_NMEA = false;  // true = escribe tambien el texto crudo que llega
constexpr uint32_t ESPERA_DATOS_MS = 3000;

TinyGPSPlus gps;
uint32_t ultimoInforme = 0;

void setup() {
  propulsor_apagado();  // siempre lo primero
  Serial.begin(115200);
  delay(1500);
  Serial.println("05_gps: GPS con TinyGPSPlus");

  Serial2.setRxBufferSize(1024);  // por si el monitor serie tarda en imprimir
  Serial2.begin(BAUDIOS_GPS, SERIAL_8N1, cfg::PIN_GPS_RX, cfg::PIN_GPS_TX);
  Serial.printf("Escuchando al GPS en el pin %d a %lu baudios...\n", cfg::PIN_GPS_RX, static_cast<unsigned long>(BAUDIOS_GPS));
}

void loop() {
  // Todo lo que llega del GPS se pasa a TinyGPSPlus, que lo va entendiendo
  while (Serial2.available()) {
    const char c = Serial2.read();
    if (MOSTRAR_NMEA) Serial.write(c);
    gps.encode(c);
  }

  if (millis() - ultimoInforme < 1000) return;
  ultimoInforme = millis();

  const uint32_t caracteres = gps.charsProcessed();
  const uint32_t buenas = gps.passedChecksum();
  const uint32_t malas = gps.failedChecksum();

  if (caracteres == 0) {
    if (millis() > ESPERA_DATOS_MS) {
      Serial.println("FALLO: no llega ningun caracter del GPS. Cruza TX y RX, mira 3,3 V y GND");
    }
    return;
  }
  if (buenas == 0) {
    Serial.printf("FALLO: llegan %lu caracteres pero ninguna frase correcta (%lu con error). Mira la velocidad\n",
                  static_cast<unsigned long>(caracteres), static_cast<unsigned long>(malas));
    return;
  }

  Serial.printf("Caracteres %lu, frases correctas %lu, con error %lu, satelites %lu\n", static_cast<unsigned long>(caracteres),
                static_cast<unsigned long>(buenas), static_cast<unsigned long>(malas),
                static_cast<unsigned long>(gps.satellites.isValid() ? gps.satellites.value() : 0));

  if (gps.location.isValid() && gps.location.age() < 3000) {
    Serial.printf("OK: posicion valida: lat %.6f, lon %.6f, altura %.1f m, %lu satelites, HDOP %.1f\n", gps.location.lat(),
                  gps.location.lng(), gps.altitude.meters(), static_cast<unsigned long>(gps.satellites.value()),
                  gps.hdop.hdop());
  } else {
    Serial.println("OK: llegan datos del GPS (frases correctas), todavia sin posicion. Sacalo al exterior y espera");
  }
}
