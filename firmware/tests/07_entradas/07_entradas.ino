/*
  07_entradas - Bateria, tapon de armado, interruptor de radio, zumbador y LED

  QUE COMPRUEBA
    - Bateria: lee el pin PIN_BATERIA con analogReadMilliVolts y multiplica por
      DIVISOR_BATERIA (el divisor reparte la tension a la mitad).
    - Tapon de armado: lee PIN_TAPON (con su divisor DIVISOR_TAPON) y dice si
      esta puesto (tension >= TAPON_MIN_V).
    - Interruptor de radio: PIN_RADIO_ACTIVA con INPUT_PULLUP. A masa = radio
      permitida; al aire = no permitida.
    - Zumbador (PIN_ZUMBADOR) y LED (PIN_LED).

  QUE HAY QUE CONECTAR
    - El circuito de bateria con su divisor (R1 = R2), a PIN_BATERIA.
    - El tapon de armado con su divisor (R5 = R6), a PIN_TAPON.
    - El interruptor de radio entre PIN_RADIO_ACTIVA y GND.
    - Zumbador en PIN_ZUMBADOR y LED (con su resistencia) en PIN_LED.
    - Puedes probarlo con la placa alimentada por USB: la bateria tiene que
      estar conectada de verdad para que se vea su tension.
    - SIN el modulo de alta tension: aqui no se enciende el propulsor y las
      ordenes de los transistores se quedan apagadas.

  QUE SE DEBE VER (monitor serie a 115200)
    Cada segundo, una linea con la bateria, el tapon y el interruptor, y una
    linea "OK: ..." o "FALLO: ..." sobre la bateria (entre BATERIA_MIN_V y 4,3 V).
    El LED parpadea una vez por segundo. El zumbador suena al empezar, cada vez
    que cambia el tapon o el interruptor, y al escribir cualquier cosa por el
    monitor serie. Pon y quita el tapon y mueve el interruptor para ver el cambio.
    Para el tapon y el interruptor no hay "mal": lo correcto es que la
    lectura coincida con lo que tu haces.

  SI FALLA
    - Bateria 0 V o muy baja: bateria desconectada, fusible fundido o divisor mal.
    - Bateria con el doble o la mitad de lo esperado: mira el valor de
      DIVISOR_BATERIA y las resistencias (deben ser iguales).
    - Tapon siempre "quitado": mira el divisor y que el tapon cierre el circuito.
    - Interruptor al reves: lo correcto es "a masa = permitida".
    - El zumbador no suena: mira el cable y la polaridad. El programa le manda
      un tono de 2700 Hz, que suena tanto en zumbadores pasivos como en activos.
      El LED que no luce: polaridad, o falta su resistencia.
*/

#include <CansatComun.h>
#include <ArranqueSeguro.h>

constexpr float BATERIA_MAX_V = 4.3f;  // una 18650 cargada del todo da 4,2 V
constexpr int LECTURAS_ADC = 16;       // se promedian para quitar ruido
constexpr unsigned FRECUENCIA_ZUMBADOR_HZ = 2700;

bool taponPuestoAntes = false;
bool radioPermitidaAntes = false;
bool primeraVez = true;
uint32_t ultimoInforme = 0;
bool ledEncendido = false;

// Media de varias lecturas del ADC, en milivoltios EN EL PIN (antes del divisor)
float leerMilivoltios(int pin) {
  uint32_t suma = 0;
  for (int i = 0; i < LECTURAS_ADC; i++) suma += analogReadMilliVolts(pin);
  return static_cast<float>(suma) / LECTURAS_ADC;
}

void pitar(unsigned ms) {
  tone(cfg::PIN_ZUMBADOR, FRECUENCIA_ZUMBADOR_HZ);
  delay(ms);
  noTone(cfg::PIN_ZUMBADOR);
  pinMode(cfg::PIN_ZUMBADOR, OUTPUT);
  digitalWrite(cfg::PIN_ZUMBADOR, LOW);
}

void setup() {
  propulsor_apagado();  // siempre lo primero
  Serial.begin(115200);
  delay(1500);
  Serial.println("07_entradas: bateria, tapon, interruptor de radio, zumbador y LED");

  pinMode(cfg::PIN_RADIO_ACTIVA, INPUT_PULLUP);
  pinMode(cfg::PIN_LED, OUTPUT);
  pinMode(cfg::PIN_ZUMBADOR, OUTPUT);
  digitalWrite(cfg::PIN_ZUMBADOR, LOW);

  digitalWrite(cfg::PIN_LED, HIGH);
  pitar(200);  // pitido de arranque con el LED encendido
  digitalWrite(cfg::PIN_LED, LOW);
}

void loop() {
  const float bateria_v = leerMilivoltios(cfg::PIN_BATERIA) / 1000.0f * cfg::DIVISOR_BATERIA;
  const float tapon_v = leerMilivoltios(cfg::PIN_TAPON) / 1000.0f * cfg::DIVISOR_TAPON;
  const bool taponPuesto = tapon_v >= cfg::TAPON_MIN_V;
  const bool radioPermitida = digitalRead(cfg::PIN_RADIO_ACTIVA) == LOW;

  // Un pitido corto cuando algo cambia
  if (!primeraVez && (taponPuesto != taponPuestoAntes || radioPermitida != radioPermitidaAntes)) {
    Serial.printf("Cambio: tapon %s, radio %s\n", taponPuesto ? "PUESTO" : "QUITADO", radioPermitida ? "PERMITIDA" : "NO permitida");
    pitar(100);
  }
  primeraVez = false;
  taponPuestoAntes = taponPuesto;
  radioPermitidaAntes = radioPermitida;

  // Si se escribe algo por el monitor serie, pitido largo
  if (Serial.available()) {
    while (Serial.available()) Serial.read();
    Serial.println("Pitido de prueba");
    digitalWrite(cfg::PIN_LED, HIGH);
    pitar(300);
    digitalWrite(cfg::PIN_LED, ledEncendido ? HIGH : LOW);
  }

  if (millis() - ultimoInforme >= 1000) {
    ultimoInforme = millis();
    ledEncendido = !ledEncendido;  // el LED parpadea una vez por segundo
    digitalWrite(cfg::PIN_LED, ledEncendido ? HIGH : LOW);

    Serial.printf("Bateria %.2f V | Tapon %s (%.2f V, minimo %.1f V) | Radio %s\n", bateria_v, taponPuesto ? "PUESTO" : "QUITADO",
                  tapon_v, cfg::TAPON_MIN_V, radioPermitida ? "PERMITIDA (a masa)" : "NO permitida (al aire)");
    if (bateria_v >= cfg::BATERIA_MIN_V && bateria_v <= BATERIA_MAX_V) {
      Serial.printf("OK: bateria %.2f V, dentro de %.1f a %.1f V\n", bateria_v, cfg::BATERIA_MIN_V, BATERIA_MAX_V);
    } else {
      Serial.printf("FALLO: bateria %.2f V, fuera de %.1f a %.1f V. Mira la bateria y el divisor\n", bateria_v, cfg::BATERIA_MIN_V,
                    BATERIA_MAX_V);
    }
  }
  delay(50);
}
