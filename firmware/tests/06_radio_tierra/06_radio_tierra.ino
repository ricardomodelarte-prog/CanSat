/*
  06_radio_tierra - Radio LoRa de la estacion de tierra (receptor de prueba)

  *** NO ENCIENDAS NUNCA LA RADIO SIN ANTENA. ***
  Un transmisor sin antena puede estropearse. Esta placa transmite si escribes
  "a" (orden de apagar), asi que conecta la antena ANTES de alimentarla.

  QUE COMPRUEBA
    Que el modulo Ra-02 (SX1278) de tierra recibe las tramas de
    06_radio_cansat con los mismos parametros LORA_* de config.h, y mide la
    calidad del enlace: RSSI (potencia recibida), SNR (senal sobre ruido) y
    el porcentaje de tramas perdidas (se calcula con el numero de secuencia).
    Tambien prueba la orden de apagar: escribe "a" en el monitor serie y la
    placa del CanSat debe mostrar "OK: orden de apagar recibida".
    La potencia de esta placa es LORA_DBM_TIERRA (pensada para la antena Yagi;
    sin ella es aun menos).

  QUE HAY QUE CONECTAR
    - Segundo ESP32 con el Ra-02 en los mismos pines que el CanSat (PIN_LORA_*
      de config.h). 3,3 V y GND.
    - ANTENA puesta.
    - El LED de la placa (PIN_LED_TIERRA) se enciende al recibir cada trama.
    - En la otra placa, 06_radio_cansat funcionando, a un metro o mas.

  BIBLIOTECA EXTERNA
    "RadioLib" (de Jan Gromes) en el gestor de bibliotecas. El programa esta
    escrito para las versiones 7.x y 8.x (la 8 cambio la forma de iniciar la radio).

  QUE SE DEBE VER (monitor serie a 115200)
    Por cada trama correcta, una linea con RSSI, SNR y perdidas.
    Cada 10 segundos, una linea de resumen:
      OK: N tramas en 10 s, perdidas X %
    Valores tipicos a pocos metros: RSSI -30 a -70 dBm, SNR 5 a 10 dB.

  SI FALLA
    - "no se encuentra el modulo" (codigo -2): mira los cables SPI, NSS, RST y 3,3 V.
    - "no llega ninguna trama": la otra placa no esta emitiendo (mira su
      interruptor de radio), las frecuencias o parametros no coinciden, o falta
      una antena.
    - Muchas perdidas (mas del 20 %): antenas mal orientadas o muy cerca (a menos de
      unos 30 cm el receptor puede saturarse), o interferencias.
    - Tramas "ajenas o danadas": llegan paquetes que no son del equipo (otro
      equipo en la misma frecuencia) o con errores.
*/

#include <SPI.h>
#include <RadioLib.h>
#include <CansatComun.h>
#include <ArranqueSeguro.h>

SPIClass spiRadio(VSPI);
SX1278 radio = new Module(cfg::PIN_LORA_NSS, cfg::PIN_LORA_DIO0, cfg::PIN_LORA_RST, RADIOLIB_NC, spiRadio);

constexpr uint32_t VENTANA_MS = 10000;     // cada cuanto se resume
constexpr float PERDIDAS_MAX_PCT = 20.0f;  // mas que esto se considera un fallo
constexpr uint32_t LED_MS = 100;

volatile bool llegoPaquete = false;  // la rutina de interrupcion lo pone a true
uint32_t recibidas = 0;       // tramas correctas
uint32_t perdidas = 0;        // huecos en el numero de secuencia
uint32_t ajenas = 0;          // paquetes que no son nuestros o llegan danados
uint32_t recibidasVentana = 0;
uint16_t ultimaSecuencia = 0;
bool hayAnterior = false;
uint16_t numeroOrden = 0;
uint32_t inicioVentana = 0;
uint32_t apagarLedEn = 0;

// Se ejecuta sola cuando el modulo avisa por DIO0 (paquete recibido)
void IRAM_ATTR avisoPaquete() {
  llegoPaquete = true;
}

// RadioLib 8 cambio la forma de iniciar la radio y de avisar de un paquete.
// Estas dos funciones sirven para RadioLib 7 y para RadioLib 8.
int16_t iniciarRadio(int8_t potencia_dbm) {
#if RADIOLIB_VERSION_MAJOR >= 8
  ConfigLoRa_t c;  // frecuencia y ancho de banda van en hercios
  c.frequency = static_cast<uint32_t>(cfg::LORA_FREQ_MHZ * 1.0e6 + 0.5);
  c.bandwidth = static_cast<uint32_t>(cfg::LORA_BW_KHZ * 1.0e3 + 0.5);
  c.spreadingFactor = cfg::LORA_SF;
  c.codingRate = cfg::LORA_CR;
  c.syncWord = cfg::LORA_SYNC;
  c.power = potencia_dbm;
  c.preambleLength = cfg::LORA_PREAMBULO;
  return radio.begin(c);
#else
  return radio.begin(cfg::LORA_FREQ_MHZ, cfg::LORA_BW_KHZ, cfg::LORA_SF, cfg::LORA_CR, cfg::LORA_SYNC, potencia_dbm,
                     cfg::LORA_PREAMBULO);
#endif
}

void activarAvisoPaquete() {
#if RADIOLIB_VERSION_MAJOR >= 8
  radio.setIrqAction(avisoPaquete);
#else
  radio.setPacketReceivedAction(avisoPaquete);
#endif
}

float porcentajePerdidas() {
  const uint32_t total = recibidas + perdidas;
  return total > 0 ? 100.0f * perdidas / total : 0.0f;
}

void procesarPaquete() {
  uint8_t buffer[255];
  const size_t n = radio.getPacketLength();
  const int16_t estado = (n > 0 && n <= sizeof(buffer)) ? radio.readData(buffer, n) : RADIOLIB_ERR_PACKET_TOO_LONG;
  const float rssi = radio.getRSSI();
  const float snr = radio.getSNR();

  proto::Telemetria t;
  if (estado != RADIOLIB_ERR_NONE || !proto::decodificar(buffer, n, t)) {
    ajenas++;
    Serial.printf("Paquete ajeno o danado (%u bytes, codigo %d, RSSI %.0f dBm)\n", static_cast<unsigned>(n), estado, rssi);
    return;
  }

  // Cuenta las tramas que faltan entre la anterior y esta
  if (hayAnterior) {
    const uint16_t salto = static_cast<uint16_t>(t.secuencia - ultimaSecuencia);
    if (salto >= 1 && salto < 1000) perdidas += salto - 1;  // un salto enorme es un reinicio del CanSat
  }
  ultimaSecuencia = t.secuencia;
  hayAnterior = true;
  recibidas++;
  recibidasVentana++;

  digitalWrite(cfg::PIN_LED_TIERRA, HIGH);
  apagarLedEn = millis() + LED_MS;

  Serial.printf("Trama %5u | RSSI %4.0f dBm | SNR %5.1f dB | t=%lu ms | T=%.1f C P=%.1f hPa | perdidas %.1f %%\n", t.secuencia, rssi,
                snr, static_cast<unsigned long>(t.tiempo_ms), t.temperatura_c, t.presion_pa / 100.0f, porcentajePerdidas());
}

void enviarOrdenApagar() {
  uint8_t orden[proto::LARGO_APAGAR];
  const size_t n = proto::codificar_apagar(numeroOrden, orden);
  radio.standby();
  const int16_t estado = radio.transmit(orden, n);
  if (estado == RADIOLIB_ERR_NONE) {
    Serial.printf("OK: orden de apagar numero %u enviada\n", numeroOrden);
    numeroOrden++;
  } else {
    Serial.printf("FALLO: no se ha podido enviar la orden (codigo %d)\n", estado);
  }
  llegoPaquete = false;  // el fin de la transmision tambien pone DIO0 a 1: no es un paquete
  radio.startReceive();
}

void setup() {
  propulsor_apagado();  // siempre lo primero
  Serial.begin(115200);
  delay(1500);
  Serial.println("06_radio_tierra: receptor de prueba");
  Serial.println("AVISO: la antena tiene que estar puesta. Empiezo en 3 segundos...");
  delay(3000);

  pinMode(cfg::PIN_LED_TIERRA, OUTPUT);
  digitalWrite(cfg::PIN_LED_TIERRA, LOW);

  spiRadio.begin(cfg::PIN_LORA_SCK, cfg::PIN_LORA_MISO, cfg::PIN_LORA_MOSI, cfg::PIN_LORA_NSS);
  int16_t estado = iniciarRadio(cfg::LORA_DBM_TIERRA);
  if (estado == RADIOLIB_ERR_NONE) estado = radio.setCRC(true);  // el mismo ajuste que en el CanSat
  if (estado != RADIOLIB_ERR_NONE) {
    if (estado == RADIOLIB_ERR_CHIP_NOT_FOUND) {
      Serial.println("FALLO: no se encuentra el modulo (codigo -2). Mira cables SPI, NSS, RST y 3,3 V");
    } else {
      Serial.printf("FALLO: la radio no arranca (codigo %d). Mira los parametros de config.h\n", estado);
    }
    while (true) delay(1000);  // paramos aqui
  }

  activarAvisoPaquete();
  estado = radio.startReceive();
  if (estado != RADIOLIB_ERR_NONE) {
    Serial.printf("FALLO: no se puede empezar a escuchar (codigo %d)\n", estado);
    while (true) delay(1000);
  }

  Serial.printf("Radio lista: %.3f MHz, %.0f kHz, SF%u, CR 4/%u, %d dBm\n", cfg::LORA_FREQ_MHZ, cfg::LORA_BW_KHZ, cfg::LORA_SF,
                cfg::LORA_CR, cfg::LORA_DBM_TIERRA);
  Serial.println("Escuchando. Escribe 'a' para enviar la orden de apagar el propulsor.");
  inicioVentana = millis();
}

void loop() {
  if (llegoPaquete) {
    llegoPaquete = false;
    procesarPaquete();
    radio.startReceive();  // seguimos escuchando
  }

  if (Serial.available()) {
    const char c = Serial.read();
    if (c == 'a' || c == 'A') enviarOrdenApagar();
  }

  if (apagarLedEn != 0 && millis() > apagarLedEn) {
    digitalWrite(cfg::PIN_LED_TIERRA, LOW);
    apagarLedEn = 0;
  }

  // Resumen cada VENTANA_MS
  if (millis() - inicioVentana >= VENTANA_MS) {
    inicioVentana = millis();
    if (recibidasVentana == 0) {
      Serial.println("FALLO: no ha llegado ninguna trama en 10 s. Mira antenas, frecuencia y que el CanSat emita");
    } else if (porcentajePerdidas() > PERDIDAS_MAX_PCT) {
      Serial.printf("FALLO: %lu tramas en 10 s, pero perdidas %.1f %% (mas del %.0f %%)\n",
                    static_cast<unsigned long>(recibidasVentana), porcentajePerdidas(), PERDIDAS_MAX_PCT);
    } else {
      Serial.printf("OK: %lu tramas en 10 s, perdidas %.1f %% (%lu paquetes ajenos o danados)\n",
                    static_cast<unsigned long>(recibidasVentana), porcentajePerdidas(), static_cast<unsigned long>(ajenas));
    }
    recibidasVentana = 0;
  }
}
