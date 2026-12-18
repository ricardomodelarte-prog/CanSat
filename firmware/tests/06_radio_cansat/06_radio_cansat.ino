/*
  06_radio_cansat - Radio LoRa del CanSat (emisor de tramas de prueba)

  *** NO ENCIENDAS NUNCA LA RADIO SIN ANTENA. ***
  Un transmisor sin antena puede estropearse. Conecta la antena (el hilo de
  165 mm o una antena de prueba) ANTES de alimentar la placa.

  QUE COMPRUEBA
    Que el modulo Ra-02 (SX1278) arranca con los parametros de config.h
    (frecuencia, ancho de banda, SF, CR, sincronizacion, preambulo y
    potencia LORA_DBM_CANSAT) y que envia una trama de telemetria de
    protocolo.h cada PERIODO_RADIO_MS (1 s). Tambien escucha entre envios
    por si tierra manda la orden de apagar el propulsor.
    Se usa con 06_radio_tierra en OTRA placa ESP32.

  QUE HAY QUE CONECTAR
    - Ra-02 en el bus VSPI: PIN_LORA_SCK, PIN_LORA_MISO, PIN_LORA_MOSI,
      PIN_LORA_NSS, PIN_LORA_RST y PIN_LORA_DIO0 (config.h). 3,3 V y GND.
    - ANTENA puesta.
    - Interruptor de radio (PIN_RADIO_ACTIVA): a masa = radio permitida.
      Si esta en la otra posicion, el programa no transmite (como en vuelo).
      Si no tienes el interruptor montado, une ese pin a GND con un cable.

  BIBLIOTECA EXTERNA
    "RadioLib" (de Jan Gromes) en el gestor de bibliotecas. El programa esta
    escrito para las versiones 7.x y 8.x (la 8 cambio la forma de iniciar la radio).

  QUE SE DEBE VER (monitor serie a 115200)
    Los parametros usados y, cada segundo, una linea:
      OK: trama N enviada (40 bytes, X ms en el aire; calculado Y ms)
    Si desde la placa de tierra escribes "a", aparece:
      OK: orden de apagar recibida ...

  SI FALLA
    - "no se encuentra el modulo" (codigo -2): mira los 4 cables SPI, NSS, RST,
      3,3 V (el Ra-02 NO soporta 5 V) y GND.
    - "no termina de transmitir" (codigo -5): DIO0 no llega al pin PIN_LORA_DIO0.
    - Nada en pantalla de tierra pero aqui OK: frecuencia o parametros distintos
      entre las dos placas, o antenas mal puestas.
    - No sale ninguna trama: mira el interruptor de radio (debe estar a masa).
*/

#include <SPI.h>
#include <RadioLib.h>
#include <CansatComun.h>
#include <ArranqueSeguro.h>

SPIClass spiRadio(VSPI);
SX1278 radio = new Module(cfg::PIN_LORA_NSS, cfg::PIN_LORA_DIO0, cfg::PIN_LORA_RST, RADIOLIB_NC, spiRadio);

volatile bool llegoPaquete = false;  // la rutina de interrupcion lo pone a true
bool escuchando = false;
bool radioPermitida = true;  // se corrige en cuanto se lee el interruptor
uint16_t secuencia = 0;
uint32_t ultimoEnvio = 0;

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

void enviarTrama() {
  // Datos inventados, solo para comprobar la radio
  proto::Telemetria t;
  t.secuencia = secuencia++;
  t.estado = 0;
  t.tiempo_ms = millis();
  t.presion_pa = 101325.0f;
  t.temperatura_c = 20.0f + (t.secuencia % 10) * 0.1f;  // cambia un poco para ver que llega distinto
  t.humedad_pct = 50.0f;
  t.bateria_v = 3.9f;

  uint8_t trama[proto::LARGO_TELEMETRIA];
  const size_t n = proto::codificar(t, trama);

  const uint32_t t0 = millis();
  const int16_t estado = radio.transmit(trama, n);
  const uint32_t ms = millis() - t0;

  if (estado == RADIOLIB_ERR_NONE) {
    Serial.printf("OK: trama %u enviada (%u bytes, %lu ms en el aire; calculado %.0f ms)\n", t.secuencia, static_cast<unsigned>(n),
                  static_cast<unsigned long>(ms), proto::tiempo_en_aire_ms(n));
  } else if (estado == RADIOLIB_ERR_TX_TIMEOUT) {
    Serial.println("FALLO: no termina de transmitir (codigo -5). Mira que DIO0 llegue a su pin");
  } else {
    Serial.printf("FALLO: no se ha podido enviar (codigo %d)\n", estado);
  }
}

void escucharOrden() {
  if (!llegoPaquete) return;
  llegoPaquete = false;

  uint8_t buffer[64];
  const size_t n = radio.getPacketLength();
  if (n > 0 && n <= sizeof(buffer) && radio.readData(buffer, n) == RADIOLIB_ERR_NONE) {
    if (proto::es_apagar(buffer, n)) {
      Serial.printf("OK: orden de apagar recibida (numero %u, RSSI %.0f dBm)\n", proto::detalle::g16(buffer + 4), radio.getRSSI());
    } else {
      Serial.printf("Ha llegado un paquete de %u bytes que no es una orden valida\n", static_cast<unsigned>(n));
    }
  } else {
    Serial.println("FALLO: ha llegado un paquete danado o demasiado largo");
  }
  radio.startReceive();  // seguimos escuchando
}

void setup() {
  propulsor_apagado();  // siempre lo primero
  Serial.begin(115200);
  delay(1500);
  Serial.println("06_radio_cansat: emisor de tramas de prueba");
  Serial.println("AVISO: la antena tiene que estar puesta. Empiezo en 3 segundos...");
  delay(3000);

  pinMode(cfg::PIN_RADIO_ACTIVA, INPUT_PULLUP);  // a masa = permitida

  spiRadio.begin(cfg::PIN_LORA_SCK, cfg::PIN_LORA_MISO, cfg::PIN_LORA_MOSI, cfg::PIN_LORA_NSS);
  int16_t estado = iniciarRadio(cfg::LORA_DBM_CANSAT);
  if (estado == RADIOLIB_ERR_NONE) estado = radio.setCRC(true);  // el mismo ajuste en tierra
  if (estado != RADIOLIB_ERR_NONE) {
    if (estado == RADIOLIB_ERR_CHIP_NOT_FOUND) {
      Serial.println("FALLO: no se encuentra el modulo (codigo -2). Mira cables SPI, NSS, RST y 3,3 V");
    } else {
      Serial.printf("FALLO: la radio no arranca (codigo %d). Mira los parametros de config.h\n", estado);
    }
    while (true) delay(1000);  // paramos aqui
  }
  activarAvisoPaquete();

  Serial.printf("Radio lista: %.3f MHz, %.0f kHz, SF%u, CR 4/%u, %d dBm, cada %lu ms\n", cfg::LORA_FREQ_MHZ, cfg::LORA_BW_KHZ,
                cfg::LORA_SF, cfg::LORA_CR, cfg::LORA_DBM_CANSAT, static_cast<unsigned long>(cfg::PERIODO_RADIO_MS));
  ultimoEnvio = millis();
}

void loop() {
  const bool permitida = digitalRead(cfg::PIN_RADIO_ACTIVA) == LOW;
  if (permitida != radioPermitida) {
    radioPermitida = permitida;
    if (permitida) {
      Serial.println("Interruptor de radio: PERMITIDA");
      ultimoEnvio = millis();  // sin esto enviaria de golpe todas las tramas atrasadas
    } else {
      radio.standby();
      escuchando = false;
      Serial.println("Interruptor de radio: NO permitida. La radio no transmite");
    }
  }
  if (!radioPermitida) {
    delay(50);
    return;
  }

  if (millis() - ultimoEnvio >= cfg::PERIODO_RADIO_MS) {
    ultimoEnvio += cfg::PERIODO_RADIO_MS;
    enviarTrama();
    llegoPaquete = false;  // el fin de la transmision tambien pone DIO0 a 1: no es un paquete
    radio.startReceive();
    escuchando = true;
  }

  if (escuchando) escucharOrden();
}
