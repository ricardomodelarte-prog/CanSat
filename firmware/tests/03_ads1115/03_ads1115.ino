/*
  03_ads1115 - Medida de corriente, tension y entrada del generador (en reposo)

  QUE COMPRUEBA
    Que el ADS1115 responde y que, con todo apagado, las tres medidas del
    propulsor salen cerca de cero:
      - corriente del anillo (microamperios)
      - tension del hilo (voltios)
      - tension a la entrada del generador (voltios, los 12 V)
    Hace 50 medidas de cada una y muestra la media y la desviacion tipica
    (cuanto se mueven las medidas: es el ruido).

  QUE HAY QUE CONECTAR
    - ADS1115 en PIN_I2C_SDA y PIN_I2C_SCL (direccion I2C_ADS1115).
    - Los circuitos de medida del propulsor montados (resistencia de 1 kohm,
      referencia de 1,65 V, divisores) para que las entradas no queden al aire.
    - TODO APAGADO: tapon de armado QUITADO y modulo ionizador sin alimentar.
      Este programa no enciende nada; solo mira.

  QUE SE DEBE VER (monitor serie a 115200)
    Cada 2 segundos, tres lineas con media y desviacion, y una ultima linea:
      OK: ...    si los tres valores estan cerca de cero.
      FALLO: ... si algo no responde o no esta cerca de cero.
    Valores esperados con todo apagado:
      corriente: menos de 1 uA (lo normal es 0,0 a 0,1 uA)
      tension del hilo: menos de 50 V (un paso del conversor son 1,25 V)
      entrada del generador: menos de HV_IN_APAGADO_MAX_V (2 V), normalmente 0,00 V

  SI FALLA
    - "el ADS1115 no responde": mira 01_i2c, cables y ADDR a GND.
    - Medida saturada (tope del conversor): una entrada esta al aire o a 3,3 V.
      Una entrada sin conectar da valores que bailan.
    - Corriente lejos de cero: la referencia de 1,65 V no es de 1,65 V, o la
      entrada AIN3 no esta unida a esa referencia.
    - Entrada del generador con tension: el tapon esta puesto o un transistor
      conduce. Quita el tapon y repite. Si sigue, avisa al mentor.
    - Desviacion grande (mas de unos pocos pasos): cables largos o sin apantallar,
      o la alimentacion de 3,3 V tiene ruido.
*/

#include <Wire.h>
#include <CansatComun.h>
#include <Ads1115.h>
#include <ArranqueSeguro.h>

Ads1115 ads;

constexpr int N_MEDIDAS = 50;
// "Cerca de cero" para este programa (la entrada del generador usa HV_IN_APAGADO_MAX_V)
constexpr float MAX_CORRIENTE_UA = 1.0f;
constexpr float MAX_TENSION_HILO_V = 50.0f;

// Acumula medidas y calcula media y desviacion tipica
struct Estadistica {
  double suma = 0.0;
  double suma2 = 0.0;
  int n = 0;
  void anadir(float x) {
    suma += x;
    suma2 += static_cast<double>(x) * x;
    n++;
  }
  float media() const { return n > 0 ? static_cast<float>(suma / n) : NAN; }
  float desviacion() const {
    if (n < 2) return NAN;
    const double varianza = (suma2 - suma * suma / n) / (n - 1);
    return varianza > 0.0 ? static_cast<float>(sqrt(varianza)) : 0.0f;
  }
};

// Convierte las cuentas del conversor en la unidad de cada canal (medida.h)
float convertir(Ads1115::Canal canal, int16_t cuentas) {
  if (canal == Ads1115::CORRIENTE) return med::corriente_uA(cuentas);
  if (canal == Ads1115::TENSION) return med::tension_hilo_V(cuentas);
  return med::tension_entrada_hv_V(cuentas);
}

// Hace N_MEDIDAS medidas de un canal. Devuelve false si el ADS1115 no responde.
// "saturada" pasa a true si alguna medida llega al tope del conversor.
bool medirVarias(Ads1115::Canal canal, Estadistica& e, bool& saturada) {
  for (int i = 0; i < N_MEDIDAS; i++) {
    int16_t cuentas = 0;
    if (!ads.medir(canal, cuentas)) return false;
    if (cuentas >= 32767 || cuentas <= -32768) saturada = true;
    e.anadir(convertir(canal, cuentas));
  }
  return true;
}

void setup() {
  propulsor_apagado();  // siempre lo primero
  Serial.begin(115200);
  delay(1500);
  Serial.println("03_ads1115: corriente, tension y entrada del generador");

  Wire.begin(cfg::PIN_I2C_SDA, cfg::PIN_I2C_SCL);
  Wire.setClock(cfg::I2C_HZ);

  if (!ads.begin(Wire)) {
    Serial.printf("FALLO: el ADS1115 no responde en 0x%02X. Mira 01_i2c, cables y ADDR a GND\n", cfg::I2C_ADS1115);
    while (true) delay(1000);
  }
  Serial.println("ADS1115 encontrado. Con todo apagado, las tres medidas deben salir cerca de cero.");
}

void loop() {
  Estadistica corriente, tension, entrada;
  bool saturada = false;

  const bool responde = medirVarias(Ads1115::CORRIENTE, corriente, saturada) &&
                        medirVarias(Ads1115::TENSION, tension, saturada) &&
                        medirVarias(Ads1115::ENTRADA_HV, entrada, saturada);
  if (!responde) {
    Serial.println("FALLO: el ADS1115 ha dejado de responder durante la medida");
    delay(2000);
    return;
  }

  Serial.printf("Corriente del anillo : media %7.3f uA   desviacion %6.3f uA\n", corriente.media(), corriente.desviacion());
  Serial.printf("Tension del hilo     : media %7.2f V    desviacion %6.2f V\n", tension.media(), tension.desviacion());
  Serial.printf("Entrada del generador: media %7.3f V    desviacion %6.3f V\n", entrada.media(), entrada.desviacion());

  bool bien = true;
  if (saturada) {
    Serial.println("  -> una medida ha llegado al tope del conversor: hay una entrada al aire o a 3,3 V");
    bien = false;
  }
  if (fabsf(corriente.media()) > MAX_CORRIENTE_UA) {
    Serial.println("  -> la corriente no esta cerca de cero: revisa la referencia de 1,65 V");
    bien = false;
  }
  if (fabsf(tension.media()) > MAX_TENSION_HILO_V) {
    Serial.println("  -> la tension del hilo no esta cerca de cero");
    bien = false;
  }
  if (fabsf(entrada.media()) > cfg::HV_IN_APAGADO_MAX_V) {
    Serial.println("  -> hay tension a la entrada del generador: quita el tapon de armado");
    bien = false;
  }

  if (bien) {
    Serial.println("OK: las tres medidas estan cerca de cero con todo apagado");
  } else {
    Serial.println("FALLO: alguna medida no esta cerca de cero (mira las lineas con ->)");
  }
  Serial.println();
  delay(2000);
}
