// ============================================================================
//  cansat.ino - Programa de vuelo del CanSat con propulsor ionico (EHD)
//
//  Placa: ESP32 DevKit de 30 pines (FQBN esp32:esp32:esp32doit-devkit-v1).
//  Pines y constantes: firmware/libraries/CansatComun/src/config.h
//
//  Como esta organizado (tres tareas que funcionan a la vez):
//   - CONTROL (nucleo 1, prioridad alta, cada 20 ms): mide corriente y tension,
//     lee la presion cada 40 ms, calcula altura y velocidad, decide el estado del
//     vuelo, aplica los interbloqueos del propulsor y prepara los datos.
//   - RADIO Y GPS (nucleo 0): envia una trama por segundo, escucha la orden de
//     apagar y lee el GPS.
//   - MICROSD (nucleo 0, prioridad baja): escribe los datos. Si la tarjeta falla
//     el vuelo sigue igual.
//   - loop(): zumbador, LED y ordenes por USB.
//
//  Seguridad (ademas del tapon de armado, que corta la corriente por hardware):
//   - Lo primero que hace es apagar el propulsor.
//   - "Hombre muerto": si la tarea de control deja de dar senales 200 ms, un
//     temporizador apaga los dos transistores. Si estaba encendido, ya no se
//     vuelve a encender en ese vuelo.
//   - Vigilante de tareas: si control o radio se bloquean 1,5 s, la placa se
//     reinicia. Tras un reinicio en vuelo el propulsor queda apagado para siempre.
//   - Sin modo de pruebas: este programa nunca enciende el propulsor en el suelo.
// ============================================================================
#include <Arduino.h>
#include <Wire.h>
#include <SPI.h>
#include <SD.h>
#include <Preferences.h>
#include <RadioLib.h>
#include <TinyGPSPlus.h>
#include <esp_system.h>
#include <esp_task_wdt.h>
#include <esp_timer.h>
#include <driver/gpio.h>

#include <CansatComun.h>  // antes que las de CansatHardware (incluyen config.h)
#include <Ads1115.h>
#include <ArranqueSeguro.h>
#include "SensorPresion.h"
#include "MemoriaRtc.h"
#include "Avisos.h"

static const char* const VERSION = "1.0";

// ---------------------------------------------------------------------------
// Datos compartidos entre tareas. Se leen y escriben dentro del cerrojo.
// ---------------------------------------------------------------------------
static portMUX_TYPE cerrojo = portMUX_INITIALIZER_UNLOCKED;

struct Resumen {
  uint32_t t_ms = 0;
  vuelo::Estado estado = vuelo::Estado::ESPERA;
  float presion_pa = NAN, temperatura_c = NAN, humedad_pct = NAN;
  float altura_m = NAN, velocidad_ms = NAN, maxima_m = 0;
  float corriente_ua = NAN, tension_v = NAN, hv_in_v = NAN, bateria_v = NAN, tapon_v = NAN;
  bool tapon = false, armado = false, disparo = false, bme_ok = false, ads_ok = false, referencia = false;
  uint32_t motivos = 0;
  uint8_t fallos = 0;
};
static Resumen resumen;

struct PosicionGps {
  int32_t lat_e7 = 0, lon_e7 = 0;
  uint8_t satelites = 0;
  bool fijo = false;
  uint32_t caracteres = 0;  // para saber si el GPS manda algo
};
static PosicionGps posicion;

static volatile bool orden_apagar = false;     // la pone la radio, la lee control
static volatile uint16_t ordenes_recibidas = 0;
static volatile bool sd_ok = false, radio_ok = false, radio_activa = false;
static volatile uint32_t registros_perdidos = 0;
static volatile uint32_t latido_ms = 0;        // ultimo paso de la tarea de control
static volatile bool salida_activa = false;    // algun transistor del propulsor encendido
static volatile bool vigilante_disparado = false;
static char nombre_archivo[20] = "";

static QueueHandle_t cola_registros = nullptr;   // control -> microSD
static QueueHandle_t cola_telemetria = nullptr;  // control -> radio (solo la ultima)

// Ajustes guardados en la memoria del ESP32 (se cambian por USB)
static cfg::PerfilVuelo perfil = cfg::PERFIL_NORMAL;
static bool perfil_bajo = false;
static float frecuencia_mhz = cfg::LORA_FREQ_MHZ;

static esp_reset_reason_t motivo_reinicio = ESP_RST_UNKNOWN;
static bool reiniciado_en_vuelo = false;
static uint16_t secuencia_inicial = 0;

// Objetos que solo usa la tarea de control (se preparan en setup)
static Ads1115 ads;
static SensorPresion bme;
static atm::FiltroAltura filtro;
static atm::ReferenciaSuelo referencia;
static vuelo::Maquina maquina;
static hv::Propulsor propulsor;

static Avisos avisos;

// ---------------------------------------------------------------------------
// Hombre muerto: lo ejecuta un temporizador cada 50 ms, aparte de las tareas.
// ---------------------------------------------------------------------------
static void vigilar_control(void*) {
  if (static_cast<int32_t>(millis() - latido_ms) > 200) {
    gpio_set_level(static_cast<gpio_num_t>(cfg::PIN_HV_DISPARO), 0);
    gpio_set_level(static_cast<gpio_num_t>(cfg::PIN_HV_ARMAR), 0);
    if (salida_activa) vigilante_disparado = true;
  }
}

// Libera el bus I2C si un modulo se ha quedado a medias (9 pulsos de reloj).
// Solo con el propulsor apagado.
static void recuperar_i2c() {
  Wire.end();
  pinMode(cfg::PIN_I2C_SDA, INPUT_PULLUP);
  pinMode(cfg::PIN_I2C_SCL, OUTPUT_OPEN_DRAIN);
  for (int i = 0; i < 9; i++) {
    digitalWrite(cfg::PIN_I2C_SCL, LOW);
    delayMicroseconds(5);
    digitalWrite(cfg::PIN_I2C_SCL, HIGH);
    delayMicroseconds(5);
  }
  Wire.begin(cfg::PIN_I2C_SDA, cfg::PIN_I2C_SCL, cfg::I2C_HZ);
  Wire.setTimeOut(10);
}

static float suavizar(float anterior, float nuevo) {
  return isfinite(anterior) ? anterior + 0.1f * (nuevo - anterior) : nuevo;
}

// ===========================================================================
//  TAREA DE CONTROL
// ===========================================================================
static void tarea_control(void*) {
  esp_task_wdt_add(nullptr);
  TickType_t despertar = xTaskGetTickCount();

  uint32_t t_bme = 0, t_bme_ok = 0, t_comprobar = 0, t_reintento_bme = 0, t_recuperar = 0;
  uint32_t t_ads_ok = 0, t_registro = 0, t_telemetria = 0, t_presion_anterior = 0;
  bool hay_ads = false, hay_bme = false;
  uint8_t fallos_bme = 0;
  uint16_t secuencia = secuencia_inicial;
  float p = NAN, tc = NAN, hr = NAN;
  float bateria = NAN, tapon_v = NAN;
  hv::MediaFase corriente_on, corriente_off, tension_on;

  for (;;) {
    vTaskDelayUntil(&despertar, pdMS_TO_TICKS(cfg::PERIODO_ELECTRICO_MS));
    const uint32_t t = millis();
    latido_ms = t;
    esp_task_wdt_reset();

    // 1. Medidas electricas. Corresponden a las salidas que habia hasta ahora.
    const hv::Salidas antes = propulsor.salidas();
    const bool estable = propulsor.estable(t);
    int16_t ci = 0, cv = 0, cin = 0;
    const bool ads_bien = ads.medir(Ads1115::CORRIENTE, ci) && ads.medir(Ads1115::TENSION, cv) &&
                          ads.medir(Ads1115::ENTRADA_HV, cin);
    float i_ua = NAN, v_hilo = NAN, v_in = NAN;
    if (ads_bien) {
      t_ads_ok = t;
      hay_ads = true;
      i_ua = med::corriente_uA(ci);
      v_hilo = med::tension_hilo_V(cv);
      v_in = med::tension_entrada_hv_V(cin);
    }
    const bool ads_ok = hay_ads && t - t_ads_ok < 100;
    if (ads_bien && estable) {
      if (antes.disparo) {
        corriente_on.anadir(i_ua);
        tension_on.anadir(fabsf(v_hilo));
      } else {
        corriente_off.anadir(i_ua);
      }
    }

    // 2. Presion, temperatura y humedad cada 40 ms
    bool presion_nueva = false;
    if (t - t_bme >= cfg::PERIODO_PRESION_MS) {
      t_bme = t;
      if (bme.ok() && bme.leer(p, tc, hr)) {
        fallos_bme = 0;
        t_bme_ok = t;
        hay_bme = true;
        presion_nueva = true;
      } else if (bme.ok() && ++fallos_bme >= 3) {
        bme.marcar_fallo();
      }
    }
    if (bme.ok() && t - t_comprobar >= 1000) {
      t_comprobar = t;
      if (!bme.comprobar()) bme.marcar_fallo();
    }
    // Volver a arrancar un sensor bloquea unos ms: solo con el propulsor apagado.
    if (!antes.armar) {
      if (!bme.ok() && !ads_ok && t - t_recuperar >= 2000) {
        t_recuperar = t;
        recuperar_i2c();
      }
      if (!bme.ok() && t - t_reintento_bme >= 1000) {
        t_reintento_bme = t;
        bme.iniciar(Wire);
      }
    }
    const bool presion_ok = hay_bme && t - t_bme_ok < cfg::PRESION_CADUCA_MS;

    // 3. Altura, velocidad y estado del vuelo
    if (presion_nueva) {
      const float dt = t_presion_anterior ? (t - t_presion_anterior) / 1000.0f : cfg::PERIODO_PRESION_MS / 1000.0f;
      t_presion_anterior = t;
      const bool en_espera = maquina.estado() == vuelo::Estado::ESPERA;
      if (referencia.actualizar(p, tc, filtro.altura(), filtro.velocidad(), en_espera)) {
        filtro.actualizar(atm::altura_m(p, referencia.p0(), referencia.t0()), dt);
        if (filtro.listo()) maquina.actualizar(t, filtro.altura(), filtro.velocidad());
      }
    }
    const bool altura_valida = presion_ok && referencia.lista() && filtro.listo();
    const float altura = altura_valida ? filtro.altura() : NAN;
    const float velocidad = altura_valida ? filtro.velocidad() : NAN;

    // 4. Bateria y tapon de armado
    bateria = suavizar(bateria, analogReadMilliVolts(cfg::PIN_BATERIA) * cfg::DIVISOR_BATERIA / 1000.0f);
    tapon_v = suavizar(tapon_v, analogReadMilliVolts(cfg::PIN_TAPON) * cfg::DIVISOR_TAPON / 1000.0f);
    const bool tapon = tapon_v >= cfg::TAPON_MIN_V;

    // 5. Propulsor: interbloqueos y salidas
    if (orden_apagar) propulsor.bloquear(hv::M_ORDEN);
    if (vigilante_disparado) propulsor.bloquear(hv::M_VIGILANTE);
    hv::Entradas e;
    e.t_ms = t;
    e.estado = maquina.estado();
    e.presion_ok = presion_ok;
    e.altura_m = altura;
    e.velocidad_ms = velocidad;
    e.medida_ok = ads_ok;
    e.medida_nueva = ads_bien;
    e.corriente_ua = i_ua;
    e.corriente_saturada = ads_bien && med::corriente_saturada(ci);
    e.tension_v = v_hilo;
    e.hv_in_v = v_in;
    e.bateria_v = bateria;
    e.tapon = tapon;
    hv::Salidas s = propulsor.actualizar(e);
    if (vigilante_disparado) s = hv::Salidas();
    salida_activa = s.armar || s.disparo;  // antes de encender, para el hombre muerto
    digitalWrite(cfg::PIN_HV_ARMAR, s.armar ? HIGH : LOW);
    digitalWrite(cfg::PIN_HV_DISPARO, (s.armar && s.disparo) ? HIGH : LOW);
    salida_activa = s.armar || s.disparo;
    const uint32_t motivos = propulsor.motivos();

    // 6. Memoria que sobrevive a un reinicio
    rtc::guardar(static_cast<uint8_t>(maquina.estado()), referencia.p0(), referencia.t0(), maquina.maxima(),
                 motivos & hv::M_DEFINITIVOS, secuencia);

    // 7. Datos para la microSD (en la rampa, 5 por segundo; en vuelo, 50)
    PosicionGps gps;
    portENTER_CRITICAL(&cerrojo);
    gps = posicion;
    portEXIT_CRITICAL(&cerrojo);
    const bool en_espera = maquina.estado() == vuelo::Estado::ESPERA;
    if (!en_espera || t - t_registro >= cfg::PERIODO_SD_ESPERA_MS) {
      t_registro = t;
      reg::Registro r;
      r.t_ms = t;
      r.estado = static_cast<uint8_t>(maquina.estado());
      if (presion_ok) {
        r.presion_pa = p;
        r.temperatura_c = tc;
        r.humedad_pct = hr;
      }
      r.altura_m = altura;
      r.velocidad_ms = velocidad;
      r.corriente_ua = i_ua;
      r.tension_v = v_hilo;
      r.hv_in_v = v_in;
      r.bateria_v = bateria;
      r.tapon = tapon;
      r.hv_on = antes.disparo;  // estado del propulsor durante la medida
      r.hv_estable = estable;
      r.radio_on = radio_activa;
      r.motivos = motivos;
      r.fallos = propulsor.fallos();
      r.lat_e7 = gps.lat_e7;
      r.lon_e7 = gps.lon_e7;
      r.satelites = gps.satelites;
      if (xQueueSend(cola_registros, &r, 0) != pdTRUE) registros_perdidos = registros_perdidos + 1;
    }

    // 8. Trama de radio, una por segundo (la tarea de radio la envia)
    if (t - t_telemetria >= cfg::PERIODO_RADIO_MS) {
      t_telemetria = t;
      proto::Telemetria tm;
      tm.secuencia = secuencia++;
      tm.estado = static_cast<uint8_t>(maquina.estado());
      tm.tiempo_ms = t;
      if (presion_ok) {
        tm.presion_pa = p;
        tm.temperatura_c = tc;
        tm.humedad_pct = hr;
      }
      tm.altura_m = altura;
      tm.velocidad_ms = velocidad;
      tm.corriente_on_ua = corriente_on.cerrar();
      tm.corriente_off_ua = corriente_off.cerrar();
      tm.tension_v = tension_on.cerrar();
      tm.bateria_v = bateria;
      uint16_t b = 0;
      if (tapon) b |= proto::B_TAPON;
      if (s.disparo) b |= proto::B_HV_ON;
      if (propulsor.bloqueado()) b |= proto::B_HV_BLOQUEADO;
      if (motivos & hv::M_ORDEN) b |= proto::B_ORDEN_APAGAR;
      if (bme.ok()) b |= proto::B_BME_OK;
      if (ads_ok) b |= proto::B_ADS_OK;
      if (sd_ok) b |= proto::B_SD_OK;
      if (reiniciado_en_vuelo) b |= proto::B_REINICIO;
      if (perfil_bajo) b |= proto::B_PERFIL_BAJO;
      if (motivos & hv::M_TRANSISTOR) b |= proto::B_FALLO_TRANSISTOR;
      tm.banderas = b;  // la tarea de radio anade el GPS
      xQueueOverwrite(cola_telemetria, &tm);
    }

    // 9. Resumen para el USB y los avisos
    portENTER_CRITICAL(&cerrojo);
    resumen.t_ms = t;
    resumen.estado = maquina.estado();
    resumen.presion_pa = presion_ok ? p : NAN;
    resumen.temperatura_c = presion_ok ? tc : NAN;
    resumen.humedad_pct = presion_ok ? hr : NAN;
    resumen.altura_m = altura;
    resumen.velocidad_ms = velocidad;
    resumen.maxima_m = maquina.maxima();
    resumen.corriente_ua = i_ua;
    resumen.tension_v = v_hilo;
    resumen.hv_in_v = v_in;
    resumen.bateria_v = bateria;
    resumen.tapon_v = tapon_v;
    resumen.tapon = tapon;
    resumen.armado = s.armar;
    resumen.disparo = s.disparo;
    resumen.bme_ok = bme.ok();
    resumen.ads_ok = ads_ok;
    resumen.referencia = referencia.lista();
    resumen.motivos = motivos;
    resumen.fallos = propulsor.fallos();
    portEXIT_CRITICAL(&cerrojo);
  }
}

// ===========================================================================
//  TAREA DE RADIO Y GPS
// ===========================================================================
static SPIClass spi_radio(VSPI);
static SX1278 radio = new Module(cfg::PIN_LORA_NSS, cfg::PIN_LORA_DIO0, cfg::PIN_LORA_RST, RADIOLIB_NC, spi_radio);
static volatile bool aviso_radio = false;
static TinyGPSPlus gps;

static void IRAM_ATTR al_aviso_radio() { aviso_radio = true; }

static int16_t iniciar_radio() {
  ConfigLoRa_t c;  // en RadioLib 8 la frecuencia y el ancho de banda van en hercios
  c.frequency = static_cast<uint32_t>(frecuencia_mhz * 1.0e6 + 0.5);
  c.bandwidth = static_cast<uint32_t>(cfg::LORA_BW_KHZ * 1.0e3f + 0.5f);
  c.spreadingFactor = cfg::LORA_SF;
  c.codingRate = cfg::LORA_CR;
  c.syncWord = cfg::LORA_SYNC;
  c.power = cfg::LORA_DBM_CANSAT;
  c.preambleLength = cfg::LORA_PREAMBULO;
  int16_t r = radio.begin(c);
  if (r == RADIOLIB_ERR_NONE) r = radio.setCRC(true);
  if (r == RADIOLIB_ERR_NONE) radio.setIrqAction(al_aviso_radio);
  return r;
}

static void tarea_radio(void*) {
  esp_task_wdt_add(nullptr);
  spi_radio.begin(cfg::PIN_LORA_SCK, cfg::PIN_LORA_MISO, cfg::PIN_LORA_MOSI, cfg::PIN_LORA_NSS);
  Serial2.setRxBufferSize(1024);
  Serial2.begin(9600, SERIAL_8N1, cfg::PIN_GPS_RX, cfg::PIN_GPS_TX);

  enum class Modo { APAGADA, ESCUCHANDO, EMITIENDO } modo = Modo::APAGADA;
  bool lista = false, primera = true;
  uint32_t t_intento = 0, t_emision = 0, t_gps = 0;

  for (;;) {
    esp_task_wdt_reset();
    const uint32_t t = millis();

    // GPS: se lee siempre, aunque la radio este apagada
    while (Serial2.available()) gps.encode(static_cast<char>(Serial2.read()));
    if (t - t_gps >= 200) {
      t_gps = t;
      PosicionGps g;
      g.fijo = gps.location.isValid() && gps.location.age() < 2000;
      if (g.fijo) {
        g.lat_e7 = static_cast<int32_t>(lround(gps.location.lat() * 1.0e7));
        g.lon_e7 = static_cast<int32_t>(lround(gps.location.lng() * 1.0e7));
      }
      g.satelites = gps.satellites.isValid() ? static_cast<uint8_t>(min<uint32_t>(gps.satellites.value(), 254)) : 0;
      g.caracteres = gps.charsProcessed();
      portENTER_CRITICAL(&cerrojo);
      posicion = g;
      portEXIT_CRITICAL(&cerrojo);
    }

    // Interruptor de radio: a masa = permitida. Si no, ni emite ni escucha.
    const bool permitida = digitalRead(cfg::PIN_RADIO_ACTIVA) == LOW;
    radio_activa = permitida && lista;

    if (!lista && (primera || t - t_intento >= 5000)) {
      primera = false;
      t_intento = t;
      lista = iniciar_radio() == RADIOLIB_ERR_NONE;
      radio_ok = lista;
      modo = Modo::APAGADA;
    }
    if (lista && !permitida && modo != Modo::APAGADA) {
      radio.standby();
      modo = Modo::APAGADA;
    }
    if (lista && permitida && modo == Modo::APAGADA) {
      aviso_radio = false;
      radio.startReceive();
      modo = Modo::ESCUCHANDO;
    }

    if (modo == Modo::ESCUCHANDO && aviso_radio) {
      // Ha llegado algo. La unica orden posible es la de apagar el propulsor.
      aviso_radio = false;
      uint8_t b[64];
      const size_t n = radio.getPacketLength();
      if (n > 0 && n <= sizeof(b) && radio.readData(b, n) == RADIOLIB_ERR_NONE && proto::es_apagar(b, n)) {
        orden_apagar = true;
        ordenes_recibidas = ordenes_recibidas + 1;
      }
      radio.startReceive();
    }

    proto::Telemetria tm;
    if (xQueueReceive(cola_telemetria, &tm, 0) == pdTRUE && modo == Modo::ESCUCHANDO) {
      PosicionGps g;
      portENTER_CRITICAL(&cerrojo);
      g = posicion;
      portEXIT_CRITICAL(&cerrojo);
      tm.lat_e7 = g.lat_e7;
      tm.lon_e7 = g.lon_e7;
      tm.satelites = g.satelites;
      if (g.fijo) tm.banderas |= proto::B_GPS_FIJO;
      uint8_t trama[proto::LARGO_TELEMETRIA];
      const size_t n = proto::codificar(tm, trama);
      aviso_radio = false;
      if (radio.startTransmit(trama, n) == RADIOLIB_ERR_NONE) {
        modo = Modo::EMITIENDO;
        t_emision = t;
      } else {
        lista = false;
        radio_ok = false;
      }
    }

    if (modo == Modo::EMITIENDO) {
      if (aviso_radio) {  // ha terminado de emitir: a escuchar
        aviso_radio = false;
        radio.finishTransmit();
        radio.startReceive();
        modo = Modo::ESCUCHANDO;
      } else if (t - t_emision > 500) {  // 40 bytes tardan 82 ms: algo va mal
        lista = false;
        radio_ok = false;
        modo = Modo::APAGADA;
        primera = true;  // volver a arrancarla ya
      }
    }

    vTaskDelay(pdMS_TO_TICKS(5));
  }
}

// ===========================================================================
//  TAREA DE LA MICROSD
// ===========================================================================
static SPIClass spi_sd(HSPI);

static const char* texto_reinicio(esp_reset_reason_t r) {
  switch (r) {
    case ESP_RST_POWERON: return "encendido";
    case ESP_RST_SW: return "programa";
    case ESP_RST_PANIC: return "fallo_del_programa";
    case ESP_RST_INT_WDT:
    case ESP_RST_TASK_WDT:
    case ESP_RST_WDT: return "vigilante";
    case ESP_RST_BROWNOUT: return "bateria_baja";
    default: return "otro";
  }
}

static bool abrir_archivo(File& f, bool& montada) {
  if (montada) SD.end();
  montada = SD.begin(cfg::PIN_SD_CS, spi_sd, 10000000, "/sd", 2);
  if (!montada) return false;
  char nombre[20];
  for (int i = 0; i < 1000; i++) {
    snprintf(nombre, sizeof(nombre), "/VUELO_%03d.CSV", i);
    if (!SD.exists(nombre)) break;
  }
  f = SD.open(nombre, FILE_APPEND);  // nunca borra datos anteriores
  if (!f) return false;
  // Cabecera: lineas "# clave=valor" y despues los nombres de las columnas.
  f.printf("# programa=cansat %s\n", VERSION);
  f.printf("# simulado=0\n");
  f.printf("# id_equipo=0x%04X\n", cfg::ID_EQUIPO);
  f.printf("# perfil=%s\n", perfil.nombre);
  f.printf("# frecuencia_mhz=%.3f\n", frecuencia_mhz);
  f.printf("# reinicio=%s\n", texto_reinicio(motivo_reinicio));
  f.printf("# reiniciado_en_vuelo=%d\n", reiniciado_en_vuelo ? 1 : 0);
  f.printf("# cal_corriente=%.4f\n", cfg::CAL_CORRIENTE);
  f.printf("# cal_tension=%.4f\n", cfg::CAL_TENSION);
  f.printf("# arranque_ms=%lu\n", static_cast<unsigned long>(millis()));
  f.print(reg::CABECERA);
  f.flush();
  strncpy(nombre_archivo, nombre, sizeof(nombre_archivo) - 1);
  return true;
}

static void tarea_sd(void*) {
  // No se vigila con el perro guardian: una tarjeta lenta no debe reiniciar la placa.
  spi_sd.begin(cfg::PIN_SD_SCK, cfg::PIN_SD_MISO, cfg::PIN_SD_MOSI, cfg::PIN_SD_CS);
  File f;
  bool abierto = false, montada = false, primera = true;
  uint32_t t_intento = 0, t_flush = 0;
  char linea[reg::LARGO_MAX];

  for (;;) {
    const uint32_t t = millis();
    if (!abierto && (primera || t - t_intento >= 5000)) {
      primera = false;
      t_intento = t;
      abierto = abrir_archivo(f, montada);
      sd_ok = abierto;
    }
    reg::Registro r;
    if (xQueueReceive(cola_registros, &r, pdMS_TO_TICKS(100)) == pdTRUE && abierto) {
      const size_t n = reg::fila(r, linea, sizeof(linea));
      if (n > 0 && f.write(reinterpret_cast<const uint8_t*>(linea), n) != n) {
        f.close();
        abierto = false;
        sd_ok = false;
      }
    }
    if (abierto && t - t_flush >= cfg::PERIODO_FLUSH_SD_MS) {
      t_flush = t;
      f.flush();
    }
  }
}

// ===========================================================================
//  ORDENES POR USB (solo en ESPERA y con el propulsor apagado)
// ===========================================================================
static Preferences ajustes;

static void imprimir_estado(const Resumen& r) {
  PosicionGps g;
  portENTER_CRITICAL(&cerrojo);
  g = posicion;
  portEXIT_CRITICAL(&cerrojo);
  Serial.printf("# estado=%s t=%lu s perfil=%s freq=%.3f MHz\n", vuelo::nombre(r.estado), static_cast<unsigned long>(r.t_ms / 1000),
                perfil.nombre, frecuencia_mhz);
  Serial.printf("#  BME280 %s: %.1f Pa, %.2f C, %.1f %%, altura %.2f m, velocidad %.2f m/s, referencia %s\n",
                r.bme_ok ? "OK" : "FALLO", r.presion_pa, r.temperatura_c, r.humedad_pct, r.altura_m, r.velocidad_ms,
                r.referencia ? "lista" : "calculando");
  Serial.printf("#  ADS1115 %s: corriente %.3f uA, hilo %.0f V, entrada del generador %.2f V\n", r.ads_ok ? "OK" : "FALLO",
                r.corriente_ua, r.tension_v, r.hv_in_v);
  Serial.printf("#  bateria %.3f V, tapon %s (%.2f V), propulsor %s, motivos 0x%08lX, fallos %u\n", r.bateria_v,
                r.tapon ? "PUESTO" : "quitado", r.tapon_v, r.disparo ? "ENCENDIDO" : "apagado",
                static_cast<unsigned long>(r.motivos), r.fallos);
  Serial.printf("#  microSD %s %s (perdidos %lu), radio %s %s, GPS %u satelites %s (%lu caracteres)\n", sd_ok ? "OK" : "FALLO",
                nombre_archivo, static_cast<unsigned long>(registros_perdidos), radio_ok ? "OK" : "FALLO",
                radio_activa ? "emitiendo" : "callada (interruptor)", g.satelites, g.fijo ? "con posicion" : "sin posicion",
                static_cast<unsigned long>(g.caracteres));
  if (reiniciado_en_vuelo) Serial.println("#  AVISO: la placa se reinicio en vuelo; el propulsor queda apagado");
}

static void ayuda() {
  Serial.println("# Ordenes (solo en ESPERA y con el propulsor apagado):");
  Serial.println("#   estado          muestra todos los datos");
  Serial.println("#   freq 433.900    cambia la frecuencia de radio (433.175 a 434.665) y reinicia");
  Serial.println("#   perfil normal   umbrales para un lanzamiento de 500 m o mas y reinicia");
  Serial.println("#   perfil bajo     umbrales para un lanzamiento de 100-150 m y reinicia");
  Serial.println("#   ayuda           esta lista");
}

static void atender_orden(const char* linea, const Resumen& r) {
  if (strcmp(linea, "ayuda") == 0) return ayuda();
  if (strcmp(linea, "estado") == 0) return imprimir_estado(r);
  const bool se_puede = r.estado == vuelo::Estado::ESPERA && !r.armado && !r.disparo;
  float f = 0;
  if (sscanf(linea, "freq %f", &f) == 1) {
    if (!se_puede) return (void)Serial.println("# NO: solo en ESPERA");
    if (!(f >= cfg::LORA_FREQ_MIN_MHZ && f <= cfg::LORA_FREQ_MAX_MHZ)) {
      return (void)Serial.printf("# NO: la frecuencia tiene que estar entre %.3f y %.3f MHz\n", cfg::LORA_FREQ_MIN_MHZ,
                                 cfg::LORA_FREQ_MAX_MHZ);
    }
    ajustes.putFloat("freq", f);
    Serial.printf("# Guardado: %.3f MHz. Reinicio...\n", f);
    delay(300);
    ESP.restart();
  }
  if (strncmp(linea, "perfil ", 7) == 0) {
    if (!se_puede) return (void)Serial.println("# NO: solo en ESPERA");
    const char* p = linea + 7;
    if (strcmp(p, "normal") != 0 && strcmp(p, "bajo") != 0) return (void)Serial.println("# NO: perfil normal o perfil bajo");
    ajustes.putUChar("perfil", strcmp(p, "bajo") == 0 ? 1 : 0);
    Serial.printf("# Guardado: perfil %s. Reinicio...\n", p);
    delay(300);
    ESP.restart();
  }
  Serial.printf("# Orden desconocida: '%s'. Escribe ayuda\n", linea);
}

// ===========================================================================
//  ARRANQUE
// ===========================================================================
static uint32_t t_aviso_arranque = 0;
static bool arranque_bien = false, aviso_hecho = false;

void setup() {
  propulsor_apagado();  // SIEMPRE lo primero
  avisos.iniciar();
  pinMode(cfg::PIN_RADIO_ACTIVA, INPUT_PULLUP);
  Serial.begin(115200);
  motivo_reinicio = esp_reset_reason();

  // Ajustes guardados
  ajustes.begin("cansat", false);
  const float f = ajustes.getFloat("freq", cfg::LORA_FREQ_MHZ);
  frecuencia_mhz = (f >= cfg::LORA_FREQ_MIN_MHZ && f <= cfg::LORA_FREQ_MAX_MHZ) ? f : cfg::LORA_FREQ_MHZ;
  perfil_bajo = ajustes.getUChar("perfil", 0) == 1;
  perfil = perfil_bajo ? cfg::PERFIL_BAJO : cfg::PERFIL_NORMAL;
  maquina.perfil(perfil);
  propulsor.perfil(perfil);

  // Sensores del bus I2C
  Wire.begin(cfg::PIN_I2C_SDA, cfg::PIN_I2C_SCL, cfg::I2C_HZ);
  Wire.setTimeOut(10);
  ads.begin(Wire);
  bme.iniciar(Wire);

  // Reinicio en pleno vuelo: se recupera lo guardado y el propulsor no vuelve a encenderse.
  rtc::Guardado g;
  if (motivo_reinicio != ESP_RST_POWERON && rtc::leer(g) && g.estado >= 1 && g.estado <= 3 && g.p0_pa > 30000.0f) {
    referencia.restaurar(g.p0_pa, g.t0_c);
    maquina.restaurar(static_cast<vuelo::Estado>(g.estado), g.maxima_m, millis());
    propulsor.bloquear(hv::M_REINICIO);
    propulsor.bloquear(static_cast<hv::Motivo>(g.definitivos));
    secuencia_inicial = g.secuencia;
    reiniciado_en_vuelo = true;
  }

  cola_registros = xQueueCreate(200, sizeof(reg::Registro));
  cola_telemetria = xQueueCreate(1, sizeof(proto::Telemetria));

  // Vigilante de tareas: 1,5 s y reinicio. No vigila las tareas "ociosas".
  esp_task_wdt_config_t w = {};
  w.timeout_ms = 1500;
  w.idle_core_mask = 0;
  w.trigger_panic = true;
  esp_task_wdt_reconfigure(&w);

  latido_ms = millis();
  xTaskCreatePinnedToCore(tarea_control, "control", 8192, nullptr, 5, nullptr, 1);
  xTaskCreatePinnedToCore(tarea_radio, "radio", 8192, nullptr, 2, nullptr, 0);
  xTaskCreatePinnedToCore(tarea_sd, "microsd", 8192, nullptr, 1, nullptr, 0);

  esp_timer_create_args_t a = {};
  a.callback = &vigilar_control;
  a.name = "hombre_muerto";
  esp_timer_handle_t temporizador = nullptr;
  if (esp_timer_create(&a, &temporizador) == ESP_OK) esp_timer_start_periodic(temporizador, 50000);

  Serial.printf("\n# CanSat %s. Perfil %s, %.3f MHz, reinicio: %s%s\n", VERSION, perfil.nombre, frecuencia_mhz,
                texto_reinicio(motivo_reinicio), reiniciado_en_vuelo ? " (EN VUELO: propulsor bloqueado)" : "");
  ayuda();
}

// ===========================================================================
//  BUCLE: avisos, ordenes por USB y una linea de estado por segundo
// ===========================================================================
void loop() {
  static char linea[40];
  static size_t largo = 0;
  static uint32_t t_linea = 0;
  const uint32_t t = millis();

  Resumen r;
  portENTER_CRITICAL(&cerrojo);
  r = resumen;
  portEXIT_CRITICAL(&cerrojo);

  // A los 3 s del arranque: un pitido si todo responde, tres si falta algo.
  const bool todo_bien = r.bme_ok && r.ads_ok && sd_ok && radio_ok;
  if (!aviso_hecho && t >= 3000) {
    aviso_hecho = true;
    arranque_bien = todo_bien;
    t_aviso_arranque = t;
    if (!todo_bien) {
      Serial.println("# AVISO: falta algun modulo. Escribe estado para ver cual");
    }
  }

  Avisos::Sonido sonido = Avisos::Sonido::NADA;
  if (r.motivos & hv::M_TRANSISTOR) sonido = Avisos::Sonido::FALLO_TRANSISTOR;
  else if (r.estado == vuelo::Estado::ATERRIZADO) sonido = Avisos::Sonido::BALIZA;
  else if (aviso_hecho && t - t_aviso_arranque < 2000) sonido = arranque_bien ? Avisos::Sonido::ARRANQUE_OK : Avisos::Sonido::ARRANQUE_FALLO;
  else if (r.estado == vuelo::Estado::ESPERA && r.tapon) sonido = Avisos::Sonido::TAPON_EN_ESPERA;
  avisos.actualizar(t, sonido, t_aviso_arranque, todo_bien);

  while (Serial.available()) {
    const char c = static_cast<char>(Serial.read());
    if (c == '\n' || c == '\r') {
      if (largo > 0) {
        linea[largo] = '\0';
        atender_orden(linea, r);
        largo = 0;
      }
    } else if (largo < sizeof(linea) - 1) {
      linea[largo++] = c;
    }
  }

  if (t - t_linea >= 1000) {
    t_linea = t;
    Serial.printf("# %s h=%.1f m v=%.1f m/s I=%.2f uA V=%.0f bat=%.2f V tapon=%d hv=%d motivos=0x%lX sd=%d radio=%d\n",
                  vuelo::nombre(r.estado), r.altura_m, r.velocidad_ms, r.corriente_ua, r.tension_v, r.bateria_v, r.tapon,
                  r.disparo, static_cast<unsigned long>(r.motivos), sd_ok, radio_activa);
  }
  delay(10);
}
