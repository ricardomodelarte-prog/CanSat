// ============================================================================
//  config.h - TODOS los pines y constantes del CanSat y de la estacion de tierra
//
//  Es el unico sitio donde se cambian. Coincide con hardware/ y con
//  docs/tabla-de-pines.md; tools/comprobar.py avisa si deja de coincidir.
// ============================================================================
#pragma once
#include <stdint.h>

namespace cfg {

// ---------------------------------------------------------------------------
// Pines del ESP32 DevKit de 30 pines (numero de GPIO)
// ---------------------------------------------------------------------------
// Bus I2C: BME280 y ADS1115
constexpr int PIN_I2C_SDA = 21;
constexpr int PIN_I2C_SCL = 22;

// Radio LoRa Ra-02 (bus VSPI). La estacion de tierra usa los mismos pines.
constexpr int PIN_LORA_SCK = 18;
constexpr int PIN_LORA_MISO = 19;
constexpr int PIN_LORA_MOSI = 23;
constexpr int PIN_LORA_NSS = 5;
constexpr int PIN_LORA_RST = 4;
constexpr int PIN_LORA_DIO0 = 34;  // solo entrada

// Tarjeta microSD (bus HSPI, separado del de la radio)
constexpr int PIN_SD_SCK = 14;
constexpr int PIN_SD_MISO = 35;  // solo entrada, con resistencia externa a 3,3 V
constexpr int PIN_SD_MOSI = 13;
constexpr int PIN_SD_CS = 15;

// GPS (puerto serie 2)
constexpr int PIN_GPS_RX = 16;  // recibe del TX del GPS
constexpr int PIN_GPS_TX = 17;  // va al RX del GPS

// Propulsor: dos ordenes separadas, cada una con su transistor
constexpr int PIN_HV_ARMAR = 25;
constexpr int PIN_HV_DISPARO = 26;

// Entradas de vigilancia
constexpr int PIN_BATERIA = 36;      // VP, bateria dividida entre 2
constexpr int PIN_TAPON = 39;        // VN, tapon de armado puesto
constexpr int PIN_RADIO_ACTIVA = 27; // interruptor de radio: a masa = permitida

// Avisos
constexpr int PIN_ZUMBADOR = 32;
constexpr int PIN_LED = 33;

// Estacion de tierra: LED de trama recibida (el de la propia placa)
constexpr int PIN_LED_TIERRA = 2;

// ---------------------------------------------------------------------------
// Direcciones I2C
// ---------------------------------------------------------------------------
constexpr uint8_t I2C_BME280 = 0x76;
constexpr uint8_t I2C_ADS1115 = 0x48;
constexpr uint32_t I2C_HZ = 400000;

// ---------------------------------------------------------------------------
// Identidad y radio (requisitos R10 y R12 de las bases)
// ---------------------------------------------------------------------------
constexpr uint16_t ID_EQUIPO = 0x4E43;  // "NC"
// Frecuencia por defecto. La organizacion asignara la definitiva: se cambia
// por USB con la orden "freq 433.900", sin volver a compilar.
constexpr float LORA_FREQ_MHZ = 433.500f;
constexpr float LORA_FREQ_MIN_MHZ = 433.175f;  // deja dentro de la banda 433,05-434,79
constexpr float LORA_FREQ_MAX_MHZ = 434.665f;  // todo el ancho de 125 kHz
constexpr float LORA_BW_KHZ = 125.0f;
constexpr uint8_t LORA_SF = 7;
constexpr uint8_t LORA_CR = 5;          // 4/5
constexpr uint8_t LORA_SYNC = 0x12;
constexpr uint16_t LORA_PREAMBULO = 8;
// Limite legal en 433,05-434,79 MHz: 10 mW p.r.a. y ciclo de trabajo <= 10 %
// (pendiente P11 de la especificacion). Se deja margen para la ganancia de la antena.
constexpr int8_t LORA_DBM_CANSAT = 8;   // 6,3 mW a la antena de hilo
constexpr int8_t LORA_DBM_TIERRA = 2;   // la Yagi gana unos 5-6 dB (est.): 2 + 6 = 8 dBm
constexpr uint32_t PERIODO_RADIO_MS = 1000;

// ---------------------------------------------------------------------------
// Ritmo de medida
// ---------------------------------------------------------------------------
constexpr uint32_t PERIODO_ELECTRICO_MS = 20;  // 50 medidas por segundo
constexpr uint32_t PERIODO_PRESION_MS = 40;    // 25 medidas por segundo
constexpr uint32_t PERIODO_SD_ESPERA_MS = 200; // en la rampa se graba menos
constexpr uint32_t PERIODO_FLUSH_SD_MS = 1000; // como mucho se pierde 1 s de datos

// ---------------------------------------------------------------------------
// Circuito de medida (hardware/cansat.kicad_sch, hoja de alta tension)
// ---------------------------------------------------------------------------
constexpr float R_CORRIENTE_OHM = 1000.0f;     // R20
constexpr float R_DIVISOR_ALTA_OHM = 2.0e9f;   // R30 + R31
constexpr float R_DIVISOR_BAJA_OHM = 100.0e3f; // R32
constexpr float R_HV_IN_ALTA_OHM = 100.0e3f;   // R16
constexpr float R_HV_IN_BAJA_OHM = 22.0e3f;    // R17
constexpr float DIVISOR_BATERIA = 2.0f;        // R1 = R2
constexpr float DIVISOR_TAPON = 2.0f;          // R5 = R6
// Se sustituyen por los valores medidos en la calibracion (docs/montaje-y-pruebas.md)
constexpr float CAL_CORRIENTE = 1.000f;
constexpr float CAL_TENSION = 1.000f;

// ---------------------------------------------------------------------------
// Limites de seguridad del propulsor
// ---------------------------------------------------------------------------
constexpr float HV_CORRIENTE_MAX_UA = 200.0f;  // mas que esto es una chispa o un corto
constexpr float HV_TENSION_MIN_V = 3000.0f;    // encendido y por debajo: algo va mal
constexpr float HV_TENSION_MAX_V = 12000.0f;
constexpr float HV_IN_ENCENDIDO_MIN_V = 9.0f;  // tension a la entrada del generador
constexpr float HV_IN_APAGADO_MAX_V = 2.0f;    // apagado y por encima: transistor averiado
constexpr uint32_t HV_ESTABLECE_MS = 300;      // margen tras encender o apagar
constexpr uint8_t HV_MUESTRAS_FALLO = 3;       // medidas seguidas para dar un fallo
constexpr uint8_t HV_FALLOS_MAX = 5;           // despues, apagado definitivo
constexpr uint32_t HV_PAUSA_FALLO_MS = 2000;
constexpr uint32_t HV_TIEMPO_TOTAL_MS = 180000;
constexpr float BATERIA_MIN_V = 3.3f;
constexpr float TAPON_MIN_V = 2.5f;
constexpr float HV_CAIDA_MIN_MS = 3.0f;        // m/s de bajada para poder encender
constexpr uint32_t PRESION_CADUCA_MS = 500;    // sin presion reciente, apagado

// ---------------------------------------------------------------------------
// Perfiles de vuelo: se eligen por USB con "perfil normal" o "perfil bajo"
// ---------------------------------------------------------------------------
struct PerfilVuelo {
  const char* nombre;
  float ascenso_m;          // altura para pasar a ASCENSO
  uint32_t ascenso_ms;      // durante este tiempo
  float caida_m;            // metros bajados desde el maximo
  float caida_ms;           // velocidad de bajada minima (m/s)
  uint32_t caida_tiempo_ms; // durante este tiempo
  float altura_min_hv_m;    // por debajo, propulsor apagado
  uint32_t hv_on_ms;        // ciclo: encendido
  uint32_t hv_off_ms;       // ciclo: apagado
};

constexpr PerfilVuelo PERFIL_NORMAL = {"normal", 50.0f, 1000, 10.0f, 5.0f, 1000, 30.0f, 2000, 2000};
constexpr PerfilVuelo PERFIL_BAJO = {"bajo", 25.0f, 1000, 5.0f, 5.0f, 500, 15.0f, 500, 500};

// Aterrizaje
constexpr float ATERRIZADO_VEL_MAX = 0.7f;        // m/s
constexpr uint32_t ATERRIZADO_TIEMPO_MS = 10000;
constexpr uint32_t DESCENSO_MAX_MS = 300000;

}  // namespace cfg
