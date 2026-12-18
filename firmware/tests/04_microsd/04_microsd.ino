/*
  04_microsd - Tarjeta microSD: escribir, leer, velocidad y peor retraso

  QUE COMPRUEBA
    1. Que la tarjeta se monta en su propio bus SPI (HSPI), separado del de la radio.
    2. Que lo escrito se lee igual (se compara byte a byte).
    3. La velocidad de escritura con registros de 64 bytes, como en vuelo.
    4. El peor retraso de una sola escritura. En vuelo se mide cada
       PERIODO_ELECTRICO_MS (20 ms): si una escritura tarda mas, se pierde una medida.
    5. Que borra su archivo de prueba (no deja nada en la tarjeta).

  QUE HAY QUE CONECTAR
    - Modulo microSD en PIN_SD_SCK, PIN_SD_MISO, PIN_SD_MOSI y PIN_SD_CS (config.h).
    - PIN_SD_MISO es solo de entrada: lleva una resistencia externa a 3,3 V.
    - Tarjeta formateada en FAT32 (hasta 32 GB).
    - La radio no hace falta.

  QUE SE DEBE VER (monitor serie a 115200)
    El tipo y tamano de la tarjeta, y tres lineas de resultado:
      OK: la escritura y la lectura coinciden ...
      OK: peor retraso ... (o FALLO si pasa de 20 ms)
      OK: archivo de prueba borrado
    Para repetir la prueba, escribe cualquier cosa y pulsa Enter.

  SI FALLA
    - "no se puede montar la tarjeta": mira los 4 cables, la alimentacion
      (muchos modulos necesitan 5 V; si el tuyo es de 3,3 V, no le pongas 5 V),
      que la tarjeta este bien metida y en FAT32. Prueba otra tarjeta.
    - Funciona solo con 4 MHz: cables largos o contactos flojos.
    - Peor retraso de mas de 20 ms: pasa en algunas tarjetas. El programa de
      vuelo debe guardar en memoria y grabar en bloques (o desde otra tarea).
      Anota la tarjeta que has usado y prueba con otra.
*/

#include <SPI.h>
#include <SD.h>
#include <CansatComun.h>
#include <ArranqueSeguro.h>

SPIClass spiSD(HSPI);  // bus propio para la SD

const char* ARCHIVO = "/prueba_sd.bin";
constexpr size_t TAM_REGISTRO = 64;
constexpr int N_REGISTROS = 2048;  // 128 KB en total
// Como en vuelo: un flush cada PERIODO_FLUSH_SD_MS (1 s) de medidas
constexpr int REGISTROS_POR_FLUSH = cfg::PERIODO_FLUSH_SD_MS / cfg::PERIODO_ELECTRICO_MS;
constexpr uint32_t FRECUENCIAS_SD_HZ[] = {10000000, 4000000};  // se prueba la primera y, si falla, la segunda

// Byte que debe haber en la posicion i del archivo (un patron facil de comprobar)
uint8_t patron(uint32_t i) {
  return static_cast<uint8_t>(i * 7 + (i >> 8));
}

bool montarTarjeta() {
  spiSD.begin(cfg::PIN_SD_SCK, cfg::PIN_SD_MISO, cfg::PIN_SD_MOSI, cfg::PIN_SD_CS);
  for (uint32_t frecuencia : FRECUENCIAS_SD_HZ) {
    if (SD.begin(cfg::PIN_SD_CS, spiSD, frecuencia)) {
      Serial.printf("Tarjeta montada a %lu MHz\n", static_cast<unsigned long>(frecuencia / 1000000));
      return true;
    }
    Serial.printf("No se monta a %lu MHz\n", static_cast<unsigned long>(frecuencia / 1000000));
  }
  return false;
}

void probarSD() {
  if (!montarTarjeta()) {
    Serial.println("FALLO: no se puede montar la tarjeta. Mira cables, alimentacion, FAT32 y la resistencia de MISO");
    return;
  }

  const uint8_t tipo = SD.cardType();
  const char* nombreTipo = tipo == CARD_MMC ? "MMC" : tipo == CARD_SD ? "SD" : tipo == CARD_SDHC ? "SDHC" : "desconocida";
  Serial.printf("Tipo: %s, tamano: %llu MB\n", nombreTipo, SD.cardSize() / (1024ULL * 1024ULL));

  // ---- Escritura ----
  File f = SD.open(ARCHIVO, FILE_WRITE);
  if (!f) {
    Serial.println("FALLO: no se puede crear el archivo de prueba (tarjeta protegida o sin formato)");
    SD.end();
    return;
  }
  uint8_t registro[TAM_REGISTRO];
  uint32_t sumaUs = 0;  // tiempo total dentro de write/flush/close
  uint32_t peorUs = 0;  // la llamada mas lenta
  bool escrituraBien = true;
  for (int r = 0; r < N_REGISTROS && escrituraBien; r++) {
    for (size_t j = 0; j < TAM_REGISTRO; j++) registro[j] = patron(static_cast<uint32_t>(r) * TAM_REGISTRO + j);

    uint32_t t0 = micros();
    const size_t escritos = f.write(registro, TAM_REGISTRO);
    uint32_t dt = micros() - t0;
    sumaUs += dt;
    if (dt > peorUs) peorUs = dt;
    if (escritos != TAM_REGISTRO) escrituraBien = false;

    if ((r + 1) % REGISTROS_POR_FLUSH == 0) {
      t0 = micros();
      f.flush();
      dt = micros() - t0;
      sumaUs += dt;
      if (dt > peorUs) peorUs = dt;
    }
  }
  const uint32_t t0 = micros();
  f.close();
  const uint32_t dtCierre = micros() - t0;
  sumaUs += dtCierre;
  if (dtCierre > peorUs) peorUs = dtCierre;

  // ---- Lectura y comparacion ----
  const uint32_t bytesEsperados = static_cast<uint32_t>(N_REGISTROS) * TAM_REGISTRO;
  uint32_t errores = 0;
  uint32_t leidos = 0;
  uint32_t lecturaUs = 0;
  f = SD.open(ARCHIVO, FILE_READ);
  if (f) {
    uint8_t bloque[512];
    while (true) {
      const uint32_t tl = micros();
      const size_t n = f.read(bloque, sizeof(bloque));
      lecturaUs += micros() - tl;
      if (n == 0) break;
      for (size_t j = 0; j < n; j++) {
        if (bloque[j] != patron(leidos + j)) errores++;
      }
      leidos += n;
    }
    f.close();
  }

  // ---- Resultados ----
  if (escrituraBien && leidos == bytesEsperados && errores == 0) {
    const float kbEscritura = (bytesEsperados / 1024.0f) / (sumaUs / 1.0e6f);
    const float kbLectura = (leidos / 1024.0f) / (lecturaUs / 1.0e6f);
    Serial.printf("Velocidad: escritura %.0f KB/s (registros de %u bytes), lectura %.0f KB/s\n", kbEscritura,
                  static_cast<unsigned>(TAM_REGISTRO), kbLectura);
    Serial.printf("OK: la escritura y la lectura coinciden (%lu bytes)\n", static_cast<unsigned long>(leidos));
  } else {
    Serial.printf("FALLO: esperaba %lu bytes y he leido %lu, con %lu errores. Mira cables y la tarjeta\n",
                  static_cast<unsigned long>(bytesEsperados), static_cast<unsigned long>(leidos),
                  static_cast<unsigned long>(errores));
  }

  const float peorMs = peorUs / 1000.0f;
  if (peorMs <= cfg::PERIODO_ELECTRICO_MS) {
    Serial.printf("OK: peor retraso de una escritura %.1f ms (cabe en los %lu ms de la medida electrica)\n", peorMs,
                  static_cast<unsigned long>(cfg::PERIODO_ELECTRICO_MS));
  } else {
    Serial.printf("FALLO: peor retraso de una escritura %.1f ms, mas que los %lu ms de la medida electrica. "
                  "Hay que grabar por bloques o desde otra tarea\n",
                  peorMs, static_cast<unsigned long>(cfg::PERIODO_ELECTRICO_MS));
  }

  // ---- Borrar el archivo de prueba ----
  SD.remove(ARCHIVO);
  if (!SD.exists(ARCHIVO)) {
    Serial.println("OK: archivo de prueba borrado");
  } else {
    Serial.println("FALLO: no se ha podido borrar el archivo de prueba");
  }
  SD.end();
}

void setup() {
  propulsor_apagado();  // siempre lo primero
  Serial.begin(115200);
  delay(1500);
  Serial.println("04_microsd: prueba de la tarjeta");
  probarSD();
  Serial.println("Escribe cualquier cosa y pulsa Enter para repetir.");
}

void loop() {
  if (Serial.available()) {
    while (Serial.available()) Serial.read();
    Serial.println();
    probarSD();
    Serial.println("Escribe cualquier cosa y pulsa Enter para repetir.");
  }
  delay(100);
}
