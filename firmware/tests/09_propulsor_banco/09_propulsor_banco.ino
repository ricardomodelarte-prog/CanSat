/*
  ##########################################################################
  ##                                                                      ##
  ##   ALTA TENSION: ESTE PROGRAMA ENCIENDE EL GENERADOR (6-8 kV)         ##
  ##                                                                      ##
  ##   - Solo con el MENTOR delante y siguiendo el protocolo de           ##
  ##     docs/montaje-y-pruebas.md (seccion de alta tension).             ##
  ##   - Conecta y desconecta cables SIEMPRE con el tapon de armado       ##
  ##     QUITADO, y descarga el hilo y el anillo con la varilla antes     ##
  ##     de tocarlos.                                                     ##
  ##   - Nadie a menos de 30 cm del hilo mientras el LED rojo de armado   ##
  ##     este encendido.                                                  ##
  ##   - Cualquier tecla + Enter en el monitor serie APAGA al momento.    ##
  ##     Quitar el tapon de armado tambien lo apaga (corta los 12 V).     ##
  ##                                                                      ##
  ##########################################################################

  09_propulsor_banco - Medidas del propulsor en el taller (pendientes P2 a P6)

  PARA QUE SIRVE
    Encender el propulsor durante un tiempo fijo y medir la tension del hilo,
    la corriente y la tension de entrada del generador, junto con la presion,
    temperatura y humedad. Con esto se hacen:
      P2 tension real y estabilidad (pulsos largos, hasta 300 s)
      P3 separacion del hilo (pulsos cortos acercando el anillo entre pulso y pulso)
      P4 polaridad (el signo de la tension y de la corriente)
      P5 viento y conducto, y P6 campana de vacio (repetir en cada condicion)
    Y la calibracion del empuje: el programa escribe una linea "CAL," con las
    medias; el empuje se lee en la balanza y se anade a mano.

  QUE HAY QUE CONECTAR
    La placa del CanSat completa con el generador y el propulsor montados,
    el ADS1115 y el BME280. Tapon QUITADO hasta que el programa lo pida.

  ORDENES (monitor serie a 115200, con "Nueva linea")
    MENTOR PRESENTE   desbloquea durante 15 minutos (hay que escribirlo exacto)
    cero              mide 3 s con el propulsor apagado (lecturas de cero)
    pulso N           enciende N segundos (1 a 300) tras 3 s de aviso
    cabecera          escribe la cabecera del archivo de calibracion
    estado            lecturas actuales con el propulsor apagado

  QUE SE DEBE VER
    Durante el pulso, una linea por segundo con las medias. Al final:
      CAL,<tension V>,<corriente uA>,,<presion Pa>,<temperatura C>,<humedad %>
    Copia lo que va DETRAS de "CAL," en un archivo .csv, debajo de la
    cabecera (orden "cabecera"), y escribe el empuje en mN en el hueco vacio
    (entre las dos comas seguidas).

  SE APAGA SOLO SI
    - la corriente pasa de HV_CORRIENTE_MAX_UA o el conversor se satura
      (chispa o corto) en 3 medidas seguidas,
    - la tension de entrada pasa de 14 V, o el ADS1115 deja de responder,
    - se acaba el tiempo, se pulsa una tecla, o el programa se queda colgado
      (dos temporizadores independientes apagan las salidas).
*/

#include <Wire.h>
#include <Adafruit_BME280.h>
#include <esp_timer.h>
#include <driver/gpio.h>
#include <CansatComun.h>
#include <Ads1115.h>
#include <ArranqueSeguro.h>

static const char* const FRASE = "MENTOR PRESENTE";
static const uint32_t DESBLOQUEO_MS = 15UL * 60UL * 1000UL;
static const float HV_IN_MAX_V = 14.0f;

static Ads1115 ads;
static Adafruit_BME280 bme;
static bool bme_ok = false;
static uint32_t desbloqueado_hasta = 0;
static bool desbloqueado = false;

// Proteccion independiente del bucle: si el programa deja de dar senales 200 ms,
// o se pasa del tiempo del pulso, se apagan las dos salidas.
static volatile uint32_t latido_ms = 0;
static volatile uint32_t fin_pulso_ms = 0;
static volatile bool encendido = false;

// (Las estructuras van antes de las funciones por como Arduino genera los prototipos.)
struct Ambiente {
  float p = NAN, t = NAN, h = NAN;
};

struct Medida {
  bool ok = false, saturada = false;
  float i = NAN, v = NAN, vin = NAN;
};

static void apagar_salidas() {
  gpio_set_level(static_cast<gpio_num_t>(cfg::PIN_HV_DISPARO), 0);
  gpio_set_level(static_cast<gpio_num_t>(cfg::PIN_HV_ARMAR), 0);
}

static void vigilar(void*) {
  if (!encendido) return;
  const uint32_t t = millis();
  if (static_cast<int32_t>(t - latido_ms) > 200 || static_cast<int32_t>(t - fin_pulso_ms) > 500) {
    apagar_salidas();
    encendido = false;
  }
}

static void apagar() {
  encendido = false;
  propulsor_apagado();
}

static void pitido(uint32_t ms) {
  tone(cfg::PIN_ZUMBADOR, 2700);
  delay(ms);
  noTone(cfg::PIN_ZUMBADOR);
  digitalWrite(cfg::PIN_ZUMBADOR, LOW);
}

static bool tecla_pulsada() {
  bool hay = false;
  while (Serial.available()) {
    Serial.read();
    hay = true;
  }
  return hay;
}

static float tapon_v() { return analogReadMilliVolts(cfg::PIN_TAPON) * cfg::DIVISOR_TAPON / 1000.0f; }
static float bateria_v() { return analogReadMilliVolts(cfg::PIN_BATERIA) * cfg::DIVISOR_BATERIA / 1000.0f; }

static Ambiente ambiente() {
  Ambiente a;
  if (bme_ok) {
    a.t = bme.readTemperature();
    a.p = bme.readPressure();
    a.h = bme.readHumidity();
  }
  return a;
}

static Medida medir() {
  Medida m;
  int16_t ci, cv, cin;
  m.ok = ads.medir(Ads1115::CORRIENTE, ci) && ads.medir(Ads1115::TENSION, cv) && ads.medir(Ads1115::ENTRADA_HV, cin);
  if (m.ok) {
    m.saturada = med::corriente_saturada(ci);
    m.i = med::corriente_uA(ci);
    m.v = med::tension_hilo_V(cv);
    m.vin = med::tension_entrada_hv_V(cin);
  }
  return m;
}

static void cabecera() {
  Serial.println("# Archivo de calibracion. Anade el empuje (mN) en el hueco de cada fila.");
  Serial.println("# simulado=0");
  Serial.println("tension_v,corriente_ua,empuje_mn,presion_pa,temperatura_c,humedad_pct");
}

static void estado() {
  const Medida m = medir();
  const Ambiente a = ambiente();
  Serial.printf("# ADS1115 %s: corriente %.3f uA, hilo %.0f V, entrada %.2f V | BME280 %s: %.0f Pa %.2f C %.1f %% | bateria %.2f V | tapon %.2f V (%s)\n",
                m.ok ? "OK" : "FALLO", m.i, m.v, m.vin, bme_ok ? "OK" : "FALLO", a.p, a.t, a.h, bateria_v(), tapon_v(),
                tapon_v() >= cfg::TAPON_MIN_V ? "PUESTO" : "quitado");
}

static void cero() {
  double si = 0, sv = 0, sin_ = 0;
  int n = 0;
  const uint32_t t0 = millis();
  while (millis() - t0 < 3000) {
    const Medida m = medir();
    if (m.ok) {
      si += m.i;
      sv += m.v;
      sin_ += m.vin;
      n++;
    }
    delay(20);
  }
  if (n == 0) return (void)Serial.println("# FALLO: el ADS1115 no responde");
  Serial.printf("# cero (%d medidas, propulsor apagado): corriente %.3f uA, hilo %.1f V, entrada %.2f V\n", n, si / n, sv / n, sin_ / n);
  Serial.println("#   Deberian salir casi 0. Si la entrada pasa de 2 V con todo apagado, un transistor conduce: NO sigas.");
}

static void pulso(uint32_t segundos) {
  if (!desbloqueado) return (void)Serial.println("# NO: primero escribe MENTOR PRESENTE");
  if (segundos < 1 || segundos > 300) return (void)Serial.println("# NO: pulso de 1 a 300 segundos");
  if (!medir().ok) return (void)Serial.println("# NO: el ADS1115 no responde, sin medida no se enciende");
  if (tapon_v() < cfg::TAPON_MIN_V) return (void)Serial.println("# NO: el tapon de armado no esta puesto");

  Serial.printf("# Enciendo %lu s dentro de 3 s. Todos a 30 cm. Cualquier tecla lo cancela.\n", static_cast<unsigned long>(segundos));
  tecla_pulsada();
  for (int i = 0; i < 3; i++) {
    pitido(150);
    const uint32_t t = millis();
    while (millis() - t < 850) {
      if (tecla_pulsada()) return (void)Serial.println("# Cancelado");
      delay(10);
    }
  }

  // Encendido: primero ARMAR, luego DISPARO.
  latido_ms = millis();
  fin_pulso_ms = millis() + segundos * 1000UL;
  encendido = true;
  digitalWrite(cfg::PIN_HV_ARMAR, HIGH);
  delay(50);
  digitalWrite(cfg::PIN_HV_DISPARO, HIGH);
  const uint32_t t0 = millis();

  const char* motivo = "tiempo cumplido";
  uint8_t malas = 0;
  double si = 0, sv = 0, svin = 0, si2 = 0;  // medias desde que se asienta
  uint32_t n = 0;
  double s1i = 0, s1v = 0;
  uint32_t n1 = 0, t_seg = t0;
  for (;;) {
    const uint32_t t = millis();
    latido_ms = t;
    if (!encendido) { motivo = "temporizador de seguridad"; break; }
    if (t - t0 >= segundos * 1000UL) break;
    if (tecla_pulsada()) { motivo = "tecla pulsada"; break; }
    const Medida m = medir();
    bool mala = !m.ok;
    if (m.ok) {
      mala = m.saturada || !(fabsf(m.i) <= cfg::HV_CORRIENTE_MAX_UA) || !(m.vin <= HV_IN_MAX_V);
      if (t - t0 >= cfg::HV_ESTABLECE_MS) {
        si += m.i; si2 += static_cast<double>(m.i) * m.i; sv += fabsf(m.v); svin += m.vin; n++;
        s1i += m.i; s1v += m.v; n1++;  // con signo: el ionizador da tension negativa (P4)
      }
    }
    malas = mala ? malas + 1 : 0;
    if (malas >= cfg::HV_MUESTRAS_FALLO) { motivo = m.ok ? "corriente o tension fuera de limites (chispa?)" : "el ADS1115 no responde"; break; }
    if (t - t_seg >= 1000) {
      t_seg = t;
      if (n1) Serial.printf("  t=%3lu s  I=%7.2f uA  V=%6.0f V  entrada=%5.2f V\n", static_cast<unsigned long>((t - t0) / 1000), s1i / n1, s1v / n1, m.vin);
      s1i = s1v = 0;
      n1 = 0;
    }
    delay(15);
  }
  apagar();

  Serial.printf("# APAGADO (%s) tras %.1f s\n", motivo, (millis() - t0) / 1000.0f);
  if (n >= 10) {
    const double mi = si / n, desv = sqrt(fmax(0.0, si2 / n - mi * mi));
    const Ambiente a = ambiente();
    Serial.printf("# %lu medidas: corriente %.3f uA (desviacion %.3f), hilo %.0f V, entrada %.2f V\n", static_cast<unsigned long>(n), mi,
                  desv, sv / n, svin / n);
    Serial.printf("CAL,%.0f,%.3f,,%.1f,%.2f,%.1f\n", sv / n, mi, a.p, a.t, a.h);
  } else {
    Serial.println("# Muy pocas medidas: no hay linea CAL");
  }
  Serial.println("# Antes de tocar: quita el tapon y descarga hilo y anillo con la varilla.");
}

static void atender(const char* linea) {
  unsigned long s = 0;
  if (strcmp(linea, FRASE) == 0) {
    desbloqueado = true;
    desbloqueado_hasta = millis() + DESBLOQUEO_MS;
    Serial.println("# Desbloqueado 15 minutos. Ya se puede usar 'pulso N'.");
  } else if (strcmp(linea, "cero") == 0) {
    cero();
  } else if (sscanf(linea, "pulso %lu", &s) == 1) {
    pulso(static_cast<uint32_t>(s));
  } else if (strcmp(linea, "cabecera") == 0) {
    cabecera();
  } else if (strcmp(linea, "estado") == 0) {
    estado();
  } else {
    Serial.println("# Ordenes: MENTOR PRESENTE, cero, pulso N, cabecera, estado");
  }
}

void setup() {
  propulsor_apagado();  // SIEMPRE lo primero
  pinMode(cfg::PIN_ZUMBADOR, OUTPUT);
  digitalWrite(cfg::PIN_ZUMBADOR, LOW);
  Serial.begin(115200);
  delay(1500);
  Wire.begin(cfg::PIN_I2C_SDA, cfg::PIN_I2C_SCL, cfg::I2C_HZ);
  Wire.setTimeOut(10);
  ads.begin(Wire);
  bme_ok = bme.begin(cfg::I2C_BME280, &Wire);

  esp_timer_create_args_t a = {};
  a.callback = &vigilar;
  a.name = "vigilante_banco";
  esp_timer_handle_t temporizador = nullptr;
  if (esp_timer_create(&a, &temporizador) != ESP_OK || esp_timer_start_periodic(temporizador, 50000) != ESP_OK) {
    Serial.println("# FALLO: no arranca el temporizador de seguridad. No se puede usar este programa.");
    for (;;) delay(1000);
  }

  Serial.println("\n# 09_propulsor_banco: ALTA TENSION. Solo con el mentor delante.");
  Serial.println("# Escribe MENTOR PRESENTE para desbloquear. Tapon quitado hasta que haga falta.");
  estado();
}

void loop() {
  static char linea[40];
  static size_t largo = 0;
  if (desbloqueado && static_cast<int32_t>(millis() - desbloqueado_hasta) > 0) {
    desbloqueado = false;
    Serial.println("# Bloqueado otra vez (15 minutos). Escribe MENTOR PRESENTE para seguir.");
  }
  while (Serial.available()) {
    const char c = static_cast<char>(Serial.read());
    if (c == '\n' || c == '\r') {
      if (largo > 0) {
        linea[largo] = '\0';
        atender(linea);
        largo = 0;
      }
    } else if (largo < sizeof(linea) - 1) {
      linea[largo++] = c;
    }
  }
  delay(10);
}
