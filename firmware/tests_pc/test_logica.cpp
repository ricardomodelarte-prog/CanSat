// Pruebas de la logica comun en el ordenador. No necesitan ninguna placa.
#include <cstdio>
#include <cstring>
#include <functional>
#include <random>
#include <vector>
#include "CansatComun.h"

static int fallos = 0, total = 0;
#define COMPROBAR(c) do { total++; if (!(c)) { fallos++; printf("FALLO %s:%d  %s\n", __FILE__, __LINE__, #c); } } while (0)
#define CERCA(a, b, tol) COMPROBAR(std::fabs((a) - (b)) <= (tol))

using vuelo::Estado;

// --- Atmosfera --------------------------------------------------------------
static void atmosfera() {
  CERCA(atm::altura_m(101325, 101325, 15), 0, 0.01);
  CERCA(atm::altura_m(89874.6f, 101325, 15), 1000, 1.0);  // tabla de la atmosfera estandar
  CERCA(atm::altura_m(95460.8f, 101325, 15), 500, 1.0);
  CERCA(atm::densidad_kgm3(101325, 15, 0), 1.225, 0.001);
  COMPROBAR(atm::densidad_kgm3(101325, 30, 100) < atm::densidad_kgm3(101325, 30, 0));
  COMPROBAR(std::isnan(atm::altura_m(-1, 101325, 15)));
  COMPROBAR(std::isnan(atm::altura_m(NAN, 101325, 15)));

  // Caida a 9 m/s con ruido de 0,2 m: la velocidad sale con menos de 1 m/s de error.
  std::mt19937 g(1);
  std::normal_distribution<float> ruido(0, 0.2f);
  atm::FiltroAltura f;
  float peor = 0;
  for (int i = 0; i < 1000; i++) {
    f.actualizar(1000 - 9 * i * 0.04f + ruido(g), 0.04f);
    if (i > 100) peor = std::max(peor, std::fabs(f.velocidad() + 9));
  }
  COMPROBAR(peor < 1.0f);
  const float v = f.velocidad();
  f.actualizar(NAN, 0.04f);
  COMPROBAR(f.velocidad() == v);

  // La referencia del suelo sigue una deriva lenta, pero no una subida.
  atm::ReferenciaSuelo r;
  for (int i = 0; i < 50; i++) r.actualizar(95000, 10, 0, 0, true);
  COMPROBAR(r.lista());
  CERCA(r.p0(), 95000, 1);
  for (int i = 0; i < 25 * 600; i++) r.actualizar(94500, 10, 0, 0, true);
  CERCA(r.p0(), 94500, 5);
  for (int i = 0; i < 25 * 60; i++) r.actualizar(94000, 10, 5, 2, true);
  CERCA(r.p0(), 94500, 5);
  for (int i = 0; i < 25 * 60; i++) r.actualizar(94000, 10, 5, 0, false);
  CERCA(r.p0(), 94500, 5);
}

// --- Conversion de medidas --------------------------------------------------
static void medidas() {
  // 50 uA por 1 kohm = 50 mV; con 0,256 V de fondo son 6400 cuentas negativas.
  CERCA(med::corriente_uA(-6400), 50.0, 0.01);
  // 8 kV entre 2,0001 Gohm son 4 uA; por 100 kohm, 0,4 V negativos = 6400 cuentas.
  CERCA(med::tension_hilo_V(-6400), -8000, 2);
  // 12 V divididos por 122/22 son 2,164 V
  CERCA(med::tension_entrada_hv_V((int16_t)(2.16393f / 4.096f * 32768)), 12.0, 0.01);
  COMPROBAR(med::corriente_saturada(-32768) && med::corriente_saturada(32767) && !med::corriente_saturada(-6400));
}

// --- Radio ------------------------------------------------------------------
static void protocolo() {
  proto::Telemetria t;
  t.secuencia = 1234; t.estado = 2; t.banderas = proto::B_HV_ON | proto::B_TAPON; t.tiempo_ms = 987654321;
  t.presion_pa = 94322; t.temperatura_c = -3.21f; t.humedad_pct = 55.5f; t.altura_m = 612.3f; t.velocidad_ms = -9.12f;
  t.corriente_on_ua = 23.45f; t.corriente_off_ua = -0.02f; t.tension_v = 7123; t.bateria_v = 3.86f;
  t.lat_e7 = 404168000; t.lon_e7 = -37038000; t.satelites = 9;
  uint8_t b[64];
  COMPROBAR(proto::codificar(t, b) == 40);
  proto::Telemetria r;
  COMPROBAR(proto::decodificar(b, 40, r));
  COMPROBAR(r.secuencia == 1234 && r.estado == 2 && r.banderas == t.banderas && r.tiempo_ms == t.tiempo_ms);
  CERCA(r.presion_pa, 94322, 1); CERCA(r.temperatura_c, -3.21, 0.006); CERCA(r.humedad_pct, 55.5, 0.26);
  CERCA(r.altura_m, 612.3, 0.06); CERCA(r.velocidad_ms, -9.12, 0.006); CERCA(r.corriente_on_ua, 23.45, 0.006);
  CERCA(r.corriente_off_ua, -0.02, 0.006); CERCA(r.tension_v, 7123, 0.5); CERCA(r.bateria_v, 3.86, 0.011);
  COMPROBAR(r.lat_e7 == 404168000 && r.lon_e7 == -37038000 && r.satelites == 9);

  // Cualquier bit cambiado se detecta.
  bool detecta = true;
  for (int i = 0; i < 40 * 8; i++) {
    uint8_t c[40];
    memcpy(c, b, 40);
    c[i / 8] ^= 1 << (i % 8);
    if (proto::decodificar(c, 40, r)) detecta = false;
  }
  COMPROBAR(detecta);
  COMPROBAR(!proto::decodificar(b, 39, r));

  // Trama de otro equipo, con su CRC correcto: se ignora.
  uint8_t otro[40];
  memcpy(otro, b, 40);
  otro[0] ^= 0x55;
  proto::detalle::p16(otro + 38, proto::crc16(otro, 38));
  COMPROBAR(!proto::decodificar(otro, 40, r));

  // Los datos que faltan viajan como "sin dato" y los enormes se recortan.
  proto::Telemetria v;
  v.altura_m = 1e9f;
  proto::codificar(v, b);
  COMPROBAR(proto::decodificar(b, 40, r));
  COMPROBAR(std::isnan(r.presion_pa) && std::isnan(r.temperatura_c) && std::isnan(r.humedad_pct) && std::isnan(r.tension_v));
  CERCA(r.altura_m, 3276.7, 0.1);

  // Orden de apagado
  uint8_t k[8];
  COMPROBAR(proto::codificar_apagar(7, k) == 8);
  COMPROBAR(proto::es_apagar(k, 8));
  bool falsa = false;
  for (int i = 0; i < 64; i++) {
    uint8_t c[8];
    memcpy(c, k, 8);
    c[i / 8] ^= 1 << (i % 8);
    if (proto::es_apagar(c, 8)) falsa = true;
  }
  COMPROBAR(!falsa);
  COMPROBAR(!proto::es_apagar(b, 40));

  // Tiempo de emision por debajo del 10 % legal, contando las respuestas.
  CERCA(proto::tiempo_en_aire_ms(40), 82.2, 0.1);
  COMPROBAR(proto::tiempo_en_aire_ms(40) / cfg::PERIODO_RADIO_MS < 0.10f);
}

// --- Vuelo simulado: altura en funcion del tiempo ---------------------------
struct Vuelo {
  vuelo::Maquina m;
  hv::Propulsor p;
  atm::FiltroAltura f;
  hv::Entradas e;
  uint32_t t = 0, pasos = 0;
  uint32_t ms_encendido = 0;
  int encendidos = 0;
  bool encendido_fuera = false;  // encendido en un estado que no toca
  float altura_min_encendido = 1e9f;
  std::function<void(Vuelo&)> antes = [](Vuelo&) {};  // para provocar averias

  explicit Vuelo(const cfg::PerfilVuelo& perfil = cfg::PERFIL_NORMAL) : m(perfil), p(perfil) {
    e.presion_ok = true; e.medida_ok = true; e.bateria_v = 3.9f; e.tapon = true;
  }
  void paso(float h) {
    t += 20;
    if (++pasos % 2 == 0) {
      f.actualizar(h, 0.04f);
      m.actualizar(t, f.altura(), f.velocidad());
    }
    e.t_ms = t; e.estado = m.estado(); e.altura_m = f.altura(); e.velocidad_ms = f.velocidad(); e.medida_nueva = true;
    const bool on = p.salidas().disparo;
    e.corriente_ua = on ? 25.0f : 0.0f; e.tension_v = on ? -7000.0f : 0.0f; e.hv_in_v = on ? 12.0f : 0.0f; e.corriente_saturada = false;
    antes(*this);
    const auto s = p.actualizar(e);
    if (s.disparo) {
      ms_encendido += 20;
      if (!on) encendidos++;
      if (m.estado() != Estado::DESCENSO || !s.armar) encendido_fuera = true;
      altura_min_encendido = std::min(altura_min_encendido, h);
    }
  }
  // Mueve la altura de h0 a h1 a velocidad constante.
  void tramo(float h0, float h1, float vel) {
    const int n = (int)(std::fabs(h1 - h0) / vel / 0.02f);
    for (int i = 1; i <= n; i++) paso(h0 + (h1 - h0) * i / n);
  }
  void quieto(float h, float s) { for (int i = 0; i < s / 0.02f; i++) paso(h); }
  void completo(float cima, float sube = 10, float baja = 9) {
    quieto(0, 5); tramo(0, cima, sube); quieto(cima, 2); tramo(cima, 0, baja); quieto(0, 15);
  }
};

static void estados() {
  Vuelo v;
  v.quieto(0, 60);
  COMPROBAR(v.m.estado() == Estado::ESPERA);
  v.tramo(0, 40, 2); v.quieto(40, 5);
  COMPROBAR(v.m.estado() == Estado::ESPERA);  // todavia no llega a 50 m
  v.tramo(40, 500, 20);
  COMPROBAR(v.m.estado() == Estado::ASCENSO);
  v.quieto(500, 20);
  COMPROBAR(v.m.estado() == Estado::ASCENSO);
  v.tramo(500, 100, 9);
  COMPROBAR(v.m.estado() == Estado::DESCENSO);
  v.tramo(100, 0, 9);
  v.quieto(0, 15);
  COMPROBAR(v.m.estado() == Estado::ATERRIZADO);
  v.tramo(0, 200, 10); v.tramo(200, 0, 9);
  COMPROBAR(v.m.estado() == Estado::ATERRIZADO);

  // Un dron que sube y baja despacio sin soltar: ni DESCENSO ni alta tension.
  Vuelo d;
  d.completo(120, 3, 4);
  COMPROBAR(d.encendidos == 0);
  d.quieto(0, 40);
  COMPROBAR(d.m.estado() == Estado::ESPERA);

  // Un golpe de presion de medio segundo en la rampa no cambia de estado.
  Vuelo g;
  g.quieto(0, 5); g.quieto(80, 0.5f); g.quieto(0, 5);
  COMPROBAR(g.m.estado() == Estado::ESPERA);
}

static void propulsor() {
  // Vuelo normal de 500 m
  Vuelo v;
  v.completo(500);
  COMPROBAR(v.encendidos >= 11 && v.encendidos <= 13);
  COMPROBAR(!v.encendido_fuera);
  COMPROBAR(v.altura_min_encendido > 28.0f);
  COMPROBAR(!v.p.salidas().armar && !v.p.salidas().disparo && v.p.bloqueado());

  // Vuelo bajo: pocos ciclos con el perfil normal, bastantes con el perfil bajo
  Vuelo n, b(cfg::PERFIL_BAJO);
  n.completo(110, 5); b.completo(110, 5);
  COMPROBAR(n.encendidos <= 2);
  COMPROBAR(b.encendidos >= 7);
  COMPROBAR(b.altura_min_encendido > 13.0f);

  // Cada condicion, por separado, impide encender.
  const std::vector<std::function<void(Vuelo&)>> averias = {
      [](Vuelo& x) { x.e.tapon = false; },
      [](Vuelo& x) { x.e.presion_ok = false; },
      [](Vuelo& x) { x.e.medida_ok = false; },
      [](Vuelo& x) { x.e.bateria_v = 3.2f; },
      [](Vuelo& x) { x.e.bateria_v = NAN; },
      [](Vuelo& x) { x.e.altura_m = NAN; },
      [](Vuelo& x) { x.e.velocidad_ms = NAN; },
      [](Vuelo& x) { x.p.bloquear(hv::M_ORDEN); },
      [](Vuelo& x) { x.p.bloquear(hv::M_REINICIO); },
      [](Vuelo& x) { x.p.bloquear(hv::M_VIGILANTE); },
  };
  for (const auto& a : averias) {
    Vuelo x;
    x.antes = a;
    x.completo(500);
    COMPROBAR(x.encendidos == 0);
  }

  // Orden de apagado a mitad de la caida: se apaga en el siguiente paso y no vuelve.
  Vuelo o;
  o.quieto(0, 5); o.tramo(0, 500, 10); o.tramo(500, 300, 9);
  COMPROBAR(o.encendidos > 0);
  const int antes = o.encendidos;
  o.p.bloquear(hv::M_ORDEN);
  o.paso(299.9f);
  COMPROBAR(!o.p.salidas().disparo && !o.p.salidas().armar);
  o.tramo(299.9f, 0, 9);
  COMPROBAR(o.encendidos == antes);

  // bloquear() no acepta motivos pasajeros.
  hv::Propulsor q;
  q.bloquear(hv::M_TAPON);
  COMPROBAR(!q.bloqueado());

  // Cortocircuito: 5 intentos como mucho, y cada uno muy corto.
  Vuelo c;
  c.antes = [](Vuelo& x) { if (x.p.salidas().disparo) x.e.corriente_saturada = true; };
  c.completo(1000);
  COMPROBAR(c.encendidos == cfg::HV_FALLOS_MAX);
  COMPROBAR(c.ms_encendido <= cfg::HV_FALLOS_MAX * 100u);
  COMPROBAR(c.p.motivos() & hv::M_FALLOS);

  // Una sola medida disparada no apaga el propulsor.
  Vuelo u;
  int cuenta = 0;
  u.antes = [&cuenta](Vuelo& x) { if (x.p.salidas().disparo && ++cuenta % 40 == 0) x.e.corriente_ua = 900; };
  u.completo(500);
  COMPROBAR(u.p.fallos() == 0);

  // El generador no da tension: se detecta y se abandona.
  Vuelo s;
  s.antes = [](Vuelo& x) { x.e.tension_v = -500; };
  s.completo(1000);
  COMPROBAR(s.encendidos == cfg::HV_FALLOS_MAX);

  // Transistor averiado: tension con todo apagado, ya en la rampa.
  Vuelo a;
  a.antes = [](Vuelo& x) { x.e.hv_in_v = 12; };
  a.quieto(0, 2);
  COMPROBAR(a.p.motivos() & hv::M_TRANSISTOR);
  a.completo(500);
  COMPROBAR(a.encendidos == 0);

  // Tiempo total: nunca mas de 180 s desde el primer encendido.
  Vuelo l;
  l.quieto(0, 5); l.tramo(0, 3000, 50);
  l.tramo(3000, 500, 9);
  COMPROBAR(l.p.motivos() & hv::M_TIEMPO);
  COMPROBAR(l.ms_encendido <= 92000);

  // El contador de milisegundos da la vuelta a los 49 dias: no pasa nada raro.
  Vuelo w;
  w.t = 0xFFFFFFFFu - 60000u;
  w.completo(500);
  COMPROBAR(w.encendidos >= 11 && w.encendidos <= 13 && !w.encendido_fuera);

  hv::MediaFase mf;
  COMPROBAR(std::isnan(mf.cerrar()));
  mf.anadir(10); mf.anadir(20); mf.anadir(NAN);
  CERCA(mf.cerrar(), 15, 1e-4);
  CERCA(mf.cerrar(), 15, 1e-4);
}

// Vuelos al azar: en ninguno se enciende fuera de DESCENSO ni cerca del suelo.
static void azar() {
  std::mt19937 g(2027);
  std::uniform_real_distribution<float> u(0, 1);
  int malos = 0;
  for (int k = 0; k < 300; k++) {
    Vuelo v(u(g) < 0.5f ? cfg::PERFIL_NORMAL : cfg::PERFIL_BAJO);
    const float min_hv = v.m.perfil().altura_min_hv_m;
    std::normal_distribution<float> ruido(0, 0.3f);
    v.antes = [&](Vuelo& x) {
      x.e.tapon = u(g) > 0.01f;
      x.e.presion_ok = u(g) > 0.01f;
      if (u(g) < 0.01f) x.e.corriente_ua = 1e6f;
    };
    float h = 0;
    for (int i = 0; i < 6; i++) {
      const float h2 = u(g) * 400, vel = 1 + u(g) * 20;
      const int n = (int)(std::fabs(h2 - h) / vel / 0.02f) + 1;
      for (int j = 1; j <= n; j++) v.paso(h + (h2 - h) * j / n + ruido(g));
      h = h2;
    }
    if (v.encendido_fuera || v.altura_min_encendido < min_hv - 5) malos++;
  }
  COMPROBAR(malos == 0);
}

static void registro() {
  auto comas = [](const char* s) { int n = 0; for (; *s; s++) n += *s == ','; return n; };
  char b[reg::LARGO_MAX];
  reg::Registro r;
  r.t_ms = 4294967295u; r.estado = 2; r.presion_pa = 90000.26f; r.corriente_ua = 25.1234f; r.tension_v = -7123.4f;
  r.hv_on = true; r.motivos = 0xFFFFFFFFu; r.lat_e7 = -1800000000; r.lon_e7 = -1800000000;
  size_t n = reg::fila(r, b, sizeof b);
  COMPROBAR(n > 0 && b[n - 1] == '\n');
  COMPROBAR(comas(b) == comas(reg::CABECERA));
  COMPROBAR(strncmp(b, "4294967295,2,90000.3,,,,,25.123,-7123,,,0,1,0,4294967295,", 57) == 0);
  // Ni con los valores mas largos posibles se sale del espacio reservado.
  for (float* f : {&r.presion_pa, &r.temperatura_c, &r.humedad_pct, &r.altura_m, &r.velocidad_ms, &r.corriente_ua, &r.tension_v, &r.hv_in_v, &r.bateria_v}) *f = -3.4e38f;
  COMPROBAR(reg::fila(r, b, sizeof b) == 0);
}

int main(int argc, char** argv) {
  if (argc > 1 && !strcmp(argv[1], "--vector")) {
    // Trama de ejemplo para comprobar que el programa de Python la entiende igual.
    proto::Telemetria t;
    t.secuencia = 513; t.estado = 2; t.banderas = proto::B_HV_ON | proto::B_TAPON | proto::B_BME_OK; t.tiempo_ms = 123456;
    t.presion_pa = 90000; t.temperatura_c = 12.34f; t.humedad_pct = 40; t.altura_m = 455.5f; t.velocidad_ms = -8.76f;
    t.corriente_on_ua = 31.25f; t.corriente_off_ua = 0.05f; t.tension_v = 7200; t.bateria_v = 3.9f;
    t.lat_e7 = 400000000; t.lon_e7 = -30000000; t.satelites = 8;
    uint8_t b[40], k[8];
    proto::codificar(t, b);
    for (uint8_t x : b) printf("%02x", x);
    proto::codificar_apagar(1, k);
    printf("\n");
    for (uint8_t x : k) printf("%02x", x);
    printf("\n");
    return 0;
  }
  atmosfera(); medidas(); protocolo(); estados(); propulsor(); azar(); registro();
  printf("%d comprobaciones, %d fallos\n", total, fallos);
  return fallos ? 1 : 0;
}
