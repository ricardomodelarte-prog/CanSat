/*
  ##########################################################################
  ##                                                                      ##
  ##   AVISO DE SEGURIDAD: SIN EL MODULO DE ALTA TENSION CONECTADO        ##
  ##                                                                      ##
  ##   - ANTES de empezar, DESCONECTA el modulo ionizador (el cable de    ##
  ##     12 V que va a el). Si esta conectado, esta prueba lo ENCENDERIA  ##
  ##     y daria varios miles de voltios.                                 ##
  ##   - Esta prueba se hace siempre con el mentor delante.               ##
  ##   - Comprueba que el hilo y el anillo no se tocan con las manos.     ##
  ##   - El programa no empieza hasta que escribas SIN MODULO.            ##
  ##                                                                      ##
  ##########################################################################

  08_transistores - Prueba de los dos transistores del propulsor

  QUE COMPRUEBA
    Que el corte del generador funciona como se diseno: los dos transistores
    estan en serie en el lado positivo de los 12 V, uno con la orden
    PIN_HV_ARMAR (Q1) y otro con PIN_HV_DISPARO (Q2). Solo debe haber 12 V a la
    salida cuando se activan LAS DOS ordenes a la vez. El programa recorre las
    cuatro combinaciones, 1 segundo cada una, y mide con el ADS1115 la tension
    a la entrada del generador (canal ENTRADA_HV):
        ARMAR=0 DISPARO=0 -> menos de HV_IN_APAGADO_MAX_V (2 V)
        ARMAR=1 DISPARO=0 -> menos de HV_IN_APAGADO_MAX_V
        ARMAR=0 DISPARO=1 -> menos de HV_IN_APAGADO_MAX_V
        ARMAR=1 DISPARO=1 -> unos 12 V (entre HV_IN_ENCENDIDO_MIN_V y 14 V)
    Despues deja las dos ordenes apagadas, tambien si algo falla.

  QUE HAY QUE CONECTAR
    - Bateria, interruptor general, TAPON DE ARMADO PUESTO y el elevador a 12 V
      funcionando, para que haya 12 V antes de los transistores.
    - Los dos transistores y sus resistencias de puerta, con sus ordenes
      PIN_HV_ARMAR y PIN_HV_DISPARO.
    - ADS1115 en el bus I2C, con el divisor de la entrada del generador.
    - El MODULO IONIZADOR DESCONECTADO (el cable de salida de los transistores
      sin conectar a nada, o solo a una resistencia de prueba si el mentor la da).

  QUE SE DEBE VER (monitor serie a 115200, con "Nueva linea" activada)
    El aviso, y se queda esperando que escribas SIN MODULO y pulses Enter.
    Luego cuatro lineas, una por combinacion, que empiezan por "OK:" o "FALLO:",
    y una linea final:
      OK: los dos transistores funcionan
    Para repetir la prueba, escribe SIN MODULO otra vez.

  SI FALLA
    - ARMAR=0 DISPARO=0 con tension: un transistor esta en cortocircuito, o las
      resistencias de puerta (R12, R15) no estan o estan mal. NO sigas sin el mentor.
    - ARMAR=1 DISPARO=0 con tension: el transistor de DISPARO (Q2) conduce sin
      orden. ARMAR=0 DISPARO=1 con tension: lo hace el de ARMAR (Q1).
      Mira la orientacion de los dos transistores (patillas) y las soldaduras.
    - ARMAR=1 DISPARO=1 sin 12 V: tapon quitado, elevador de 12 V apagado,
      fusible fundido, un transistor al reves, o el divisor de medida mal.
    - "el ADS1115 no responde": mira 01_i2c y 03_ads1115.
*/

#include <Wire.h>
#include <CansatComun.h>
#include <Ads1115.h>
#include <ArranqueSeguro.h>

Ads1115 ads;

constexpr uint32_t DURACION_PASO_MS = 1000;
constexpr int LECTURAS = 10;
constexpr float HV_IN_ENCENDIDO_MAX_V = 14.0f;  // "unos 12 V": por encima algo va mal
const char* FRASE_CONFIRMACION = "SIN MODULO";

enum Resultado : uint8_t { PASO_BIEN, PASO_MAL, ADS_NO_RESPONDE };

// Al salir de la funcion donde se crea (por donde sea, incluso con un error),
// deja los dos transistores apagados.
struct GuardaApagado {
  ~GuardaApagado() { propulsor_apagado(); }
};

// Media de LECTURAS medidas de la entrada del generador, en voltios
bool leerEntradaHV(float& voltios) {
  float suma = 0.0f;
  for (int i = 0; i < LECTURAS; i++) {
    int16_t cuentas = 0;
    if (!ads.medir(Ads1115::ENTRADA_HV, cuentas)) return false;
    suma += med::tension_entrada_hv_V(cuentas);
    delay(20);
  }
  voltios = suma / LECTURAS;
  return true;
}

// Pone una combinacion durante DURACION_PASO_MS, mide y la apaga al terminar.
Resultado probarCombinacion(bool armar, bool disparo) {
  digitalWrite(cfg::PIN_HV_ARMAR, armar ? HIGH : LOW);
  digitalWrite(cfg::PIN_HV_DISPARO, disparo ? HIGH : LOW);
  const uint32_t inicio = millis();
  delay(cfg::HV_ESTABLECE_MS);  // margen para que la tension se asiente

  float voltios = 0.0f;
  const bool medido = leerEntradaHV(voltios);
  if (!medido) {
    propulsor_apagado();  // si algo falla, se apaga ya
    Serial.println("FALLO: el ADS1115 no responde. Paro la prueba");
    return ADS_NO_RESPONDE;
  }

  bool bien;
  if (armar && disparo) {
    bien = voltios >= cfg::HV_IN_ENCENDIDO_MIN_V && voltios <= HV_IN_ENCENDIDO_MAX_V;
  } else {
    bien = voltios < cfg::HV_IN_APAGADO_MAX_V;
  }

  Serial.printf("%s ARMAR=%d DISPARO=%d -> %.2f V ", bien ? "OK:" : "FALLO:", armar ? 1 : 0, disparo ? 1 : 0, voltios);
  if (armar && disparo) {
    Serial.printf("(esperado: entre %.0f y %.0f V)\n", cfg::HV_IN_ENCENDIDO_MIN_V, HV_IN_ENCENDIDO_MAX_V);
  } else {
    Serial.printf("(esperado: menos de %.0f V)\n", cfg::HV_IN_APAGADO_MAX_V);
  }
  if (!bien) {
    if (armar && disparo) {
      Serial.println("      No hay 12 V con las dos ordenes: tapon, elevador, fusible o un transistor al reves");
    } else if (armar) {
      Serial.println("      El transistor de DISPARO (Q2) conduce sin recibir orden");
    } else if (disparo) {
      Serial.println("      El transistor de ARMAR (Q1) conduce sin recibir orden");
    } else {
      Serial.println("      Hay tension con todo apagado: transistor en cortocircuito o resistencias de puerta mal");
    }
  }

  while (millis() - inicio < DURACION_PASO_MS) delay(5);  // la combinacion dura 1 s en total
  propulsor_apagado();
  return bien ? PASO_BIEN : PASO_MAL;
}

void probarTransistores() {
  GuardaApagado guarda;  // pase lo que pase, al salir queda todo apagado
  propulsor_apagado();

  if (!ads.begin(Wire)) {
    Serial.printf("FALLO: el ADS1115 no responde en 0x%02X. Mira 01_i2c\n", cfg::I2C_ADS1115);
    return;
  }

  // Las tres combinaciones sin tension primero y la de los 12 V la ultima
  bool todoBien = true;
  const bool armar[4] = {false, true, false, true};
  const bool disparo[4] = {false, false, true, true};
  for (int i = 0; i < 4; i++) {
    const Resultado r = probarCombinacion(armar[i], disparo[i]);
    if (r == ADS_NO_RESPONDE) {
      todoBien = false;
      break;
    }
    if (r == PASO_MAL) todoBien = false;
  }

  propulsor_apagado();
  if (todoBien) {
    Serial.println("OK: los dos transistores funcionan");
  } else {
    Serial.println("FALLO: algun transistor no funciona como debe (mira las lineas de arriba)");
  }
  Serial.println("Propulsor apagado.");
}

// No sale de aqui hasta que se escribe la frase exacta
void esperarConfirmacion() {
  Serial.println();
  Serial.printf("ANTES DE EMPEZAR: desconecta el modulo de alta tension. Escribe %s y pulsa Enter.\n", FRASE_CONFIRMACION);
  uint32_t ultimoAviso = millis();
  while (true) {
    if (Serial.available()) {
      String linea = Serial.readStringUntil('\n');
      linea.trim();
      if (linea == FRASE_CONFIRMACION) return;
      if (linea.length() > 0) Serial.printf("No es lo que pedia. Escribe exactamente %s\n", FRASE_CONFIRMACION);
    }
    if (millis() - ultimoAviso > 10000) {
      ultimoAviso = millis();
      Serial.printf("Sigo esperando. No pasa nada hasta que escribas %s\n", FRASE_CONFIRMACION);
    }
    delay(20);
  }
}

void setup() {
  propulsor_apagado();  // siempre lo primero
  Serial.begin(115200);
  delay(1500);
  Serial.println("08_transistores: prueba de los transistores del propulsor");
  Serial.println("*** SIN EL MODULO DE ALTA TENSION CONECTADO. Con el mentor delante. ***");

  Wire.begin(cfg::PIN_I2C_SDA, cfg::PIN_I2C_SCL);
  Wire.setClock(cfg::I2C_HZ);
}

void loop() {
  esperarConfirmacion();
  probarTransistores();
}
