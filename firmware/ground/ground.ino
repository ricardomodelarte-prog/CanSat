// ============================================================================
//  ground.ino - Receptor de la estacion de tierra
//
//  Placa: ESP32 DevKit de 30 pines con un Ra-02 y la antena Yagi.
//  Se conecta al portatil por USB (115200 baudios) y lo usa
//  ground-station/recepcion.py.
//
//  Lo que escribe por USB (una linea cada vez):
//    T,<rssi dBm>,<snr dB>,<trama en hexadecimal>   cada trama recibida
//    K,<numero>                                    ha emitido la orden de apagar
//    # texto                                       informacion
//  Lo que entiende:
//    KILL          emitir la orden de APAGAR el propulsor hasta que el CanSat
//                  confirme que la ha recibido. No existe ninguna orden para
//                  encenderlo.
//    freq 433.900  cambiar la frecuencia (se guarda en la placa)
// ============================================================================
#include <Arduino.h>
#include <SPI.h>
#include <Preferences.h>
#include <RadioLib.h>
#include <CansatComun.h>

static SPIClass spi_radio(VSPI);
static SX1278 radio = new Module(cfg::PIN_LORA_NSS, cfg::PIN_LORA_DIO0, cfg::PIN_LORA_RST, RADIOLIB_NC, spi_radio);
static volatile bool aviso_radio = false;
static Preferences ajustes;

static float frecuencia_mhz = cfg::LORA_FREQ_MHZ;
static bool radio_lista = false;
static bool apagar_pendiente = false;
static uint16_t numero_orden = 0;
static uint32_t t_ultima_trama = 0, t_ultima_orden = 0, t_aviso = 0, t_led = 0, t_intento = 0;

static void IRAM_ATTR al_aviso_radio() { aviso_radio = true; }

static int16_t iniciar_radio() {
  ConfigLoRa_t c;  // en RadioLib 8 la frecuencia y el ancho de banda van en hercios
  c.frequency = static_cast<uint32_t>(frecuencia_mhz * 1.0e6 + 0.5);
  c.bandwidth = static_cast<uint32_t>(cfg::LORA_BW_KHZ * 1.0e3f + 0.5f);
  c.spreadingFactor = cfg::LORA_SF;
  c.codingRate = cfg::LORA_CR;
  c.syncWord = cfg::LORA_SYNC;
  c.power = cfg::LORA_DBM_TIERRA;  // con la Yagi (unos 5-6 dB, est.) queda por debajo de 10 mW p.r.a.
  c.preambleLength = cfg::LORA_PREAMBULO;
  int16_t r = radio.begin(c);
  if (r == RADIOLIB_ERR_NONE) r = radio.setCRC(true);
  if (r == RADIOLIB_ERR_NONE) {
    radio.setIrqAction(al_aviso_radio);
    aviso_radio = false;
    r = radio.startReceive();
  }
  return r;
}

static void emitir_orden() {
  uint8_t b[proto::LARGO_APAGAR];
  const size_t n = proto::codificar_apagar(numero_orden, b);
  radio.clearIrqAction();  // la emision tambien activa DIO0
  const int16_t r = radio.transmit(b, n);
  radio.setIrqAction(al_aviso_radio);
  aviso_radio = false;
  radio.startReceive();
  t_ultima_orden = millis();
  if (r == RADIOLIB_ERR_NONE) Serial.printf("K,%u\n", numero_orden);
  else Serial.printf("# FALLO al emitir la orden (codigo %d)\n", r);
}

static void recibir() {
  aviso_radio = false;
  uint8_t b[64];
  const size_t n = radio.getPacketLength();
  const int16_t r = (n > 0 && n <= sizeof(b)) ? radio.readData(b, n) : RADIOLIB_ERR_PACKET_TOO_LONG;
  const float rssi = radio.getRSSI(), snr = radio.getSNR();
  radio.startReceive();
  if (r != RADIOLIB_ERR_NONE) {
    Serial.printf("# trama danada (codigo %d, RSSI %.0f dBm)\n", r, rssi);
    return;
  }
  t_ultima_trama = millis();
  digitalWrite(cfg::PIN_LED_TIERRA, HIGH);
  t_led = t_ultima_trama;
  Serial.printf("T,%.1f,%.1f,", rssi, snr);
  for (size_t i = 0; i < n; i++) Serial.printf("%02x", b[i]);
  Serial.print('\n');

  proto::Telemetria t;
  if (apagar_pendiente && proto::decodificar(b, n, t)) {
    if (t.banderas & proto::B_ORDEN_APAGAR) {
      apagar_pendiente = false;
      Serial.println("# El CanSat confirma la orden de apagar");
    } else {
      delay(20);       // margen para que el CanSat pase a escuchar
      emitir_orden();
    }
  }
}

static void atender_orden(const char* linea) {
  if (strcasecmp(linea, "KILL") == 0) {
    numero_orden++;
    apagar_pendiente = true;
    Serial.println("# Orden de apagar: se emite hasta que el CanSat la confirme");
    if (radio_lista) emitir_orden();
    return;
  }
  float f = 0;
  if (sscanf(linea, "freq %f", &f) == 1) {
    if (!(f >= cfg::LORA_FREQ_MIN_MHZ && f <= cfg::LORA_FREQ_MAX_MHZ)) {
      Serial.printf("# NO: la frecuencia tiene que estar entre %.3f y %.3f MHz\n", cfg::LORA_FREQ_MIN_MHZ, cfg::LORA_FREQ_MAX_MHZ);
      return;
    }
    frecuencia_mhz = f;
    ajustes.putFloat("freq", f);
    radio_lista = iniciar_radio() == RADIOLIB_ERR_NONE;
    Serial.printf("# frecuencia %.3f MHz%s\n", frecuencia_mhz, radio_lista ? "" : " (FALLO de la radio)");
    return;
  }
  Serial.printf("# orden no reconocida: '%s' (solo KILL o freq X)\n", linea);
}

void setup() {
  pinMode(cfg::PIN_LED_TIERRA, OUTPUT);
  digitalWrite(cfg::PIN_LED_TIERRA, LOW);
  Serial.begin(115200);
  ajustes.begin("tierra", false);
  const float f = ajustes.getFloat("freq", cfg::LORA_FREQ_MHZ);
  frecuencia_mhz = (f >= cfg::LORA_FREQ_MIN_MHZ && f <= cfg::LORA_FREQ_MAX_MHZ) ? f : cfg::LORA_FREQ_MHZ;
  spi_radio.begin(cfg::PIN_LORA_SCK, cfg::PIN_LORA_MISO, cfg::PIN_LORA_MOSI, cfg::PIN_LORA_NSS);
  const int16_t r = iniciar_radio();
  radio_lista = r == RADIOLIB_ERR_NONE;
  t_intento = millis();
  Serial.printf("# receptor de tierra, frecuencia %.3f MHz, %d dBm\n", frecuencia_mhz, cfg::LORA_DBM_TIERRA);
  if (!radio_lista) Serial.printf("# FALLO: la radio no arranca (codigo %d). Mira cables y 3,3 V\n", r);
}

void loop() {
  static char linea[40];
  static size_t largo = 0;
  const uint32_t t = millis();

  while (Serial.available()) {
    const char c = static_cast<char>(Serial.read());
    if (c == '\n' || c == '\r') {
      if (largo > 0) {
        linea[largo] = '\0';
        atender_orden(linea);
        largo = 0;
      }
    } else if (largo < sizeof(linea) - 1) {
      linea[largo++] = c;
    }
  }

  if (!radio_lista) {
    if (t - t_intento >= 5000) {
      t_intento = t;
      radio_lista = iniciar_radio() == RADIOLIB_ERR_NONE;
      if (radio_lista) Serial.println("# radio lista");
    }
    delay(10);
    return;
  }

  if (aviso_radio) recibir();

  // Si no llegan tramas, la orden se repite igualmente cada 1,5 s.
  if (apagar_pendiente && t - t_ultima_trama > 1500 && t - t_ultima_orden > 1500) emitir_orden();

  if (t - t_led > 50) digitalWrite(cfg::PIN_LED_TIERRA, LOW);
  if (t - t_ultima_trama > 10000 && t - t_aviso > 10000) {
    t_aviso = t;
    Serial.printf("# sin tramas desde hace %lu s\n", static_cast<unsigned long>((t - t_ultima_trama) / 1000));
  }
  delay(2);
}
