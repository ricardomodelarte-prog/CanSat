"""Estación de tierra del CanSat.

Uso:
    python ground-station/recepcion.py --puerto COM5
    python ground-station/recepcion.py --puerto auto
    python ground-station/recepcion.py --simular            (DATOS SIMULADOS, no son medidas)

Qué hace:
  - Lee por USB (115200 baudios) las líneas del receptor de tierra:
        T,<rssi_dBm>,<snr_dB>,<trama en hexadecimal>
        # texto informativo
        K,<número>            (el receptor ha emitido la orden de apagar)
  - Guarda cada trama buena en datos/AAAA-MM-DD_HHMMSS.csv (se vacía el búfer en cada línea).
  - Dibuja las gráficas en directo.
  - Tiene un botón rojo que manda KILL (apagar el propulsor).

Esta estación NO puede encender el propulsor: la única orden que existe es apagar.
"""

import argparse
import csv
import datetime
import math
import os
import queue
import sys
import textwrap
import threading
import time
import warnings
from collections import deque
from pathlib import Path

import protocolo

CARPETA_DATOS = Path(__file__).resolve().parent / "datos"
BAUDIOS = 115200

AZUL = "#2a78d6"
NARANJA = "#eb6834"
VERDE = "#008300"
ROJO = "#c00000"

COLUMNAS_CSV = (["hora_pc", "simulado", "rssi_dbm", "snr_db"] + protocolo.CAMPOS
                + ["banderas_texto", "trama_hex"])

# Chips USB-serie habituales en las placas ESP32 (identificador de fabricante, VID)
VID_ESP32 = {0x10C4: "CP210x", 0x1A86: "CH340", 0x0403: "FTDI", 0x303A: "Espressif"}


# ---------------------------------------------------------------------------
# Archivo CSV
# ---------------------------------------------------------------------------
def _texto(valor, decimales=None):
    """NaN se guarda como celda vacía."""
    if isinstance(valor, float):
        if math.isnan(valor):
            return ""
        return str(round(valor, decimales if decimales is not None else 4))
    return str(valor)


class RegistroCsv:
    """Guarda cada trama buena y vacía el búfer en cada línea para no perder nada."""

    def __init__(self, simulado, carpeta=CARPETA_DATOS):
        carpeta = Path(carpeta)
        carpeta.mkdir(parents=True, exist_ok=True)
        base = datetime.datetime.now().strftime("%Y-%m-%d_%H%M%S") + ("_SIMULADO" if simulado else "")
        ruta = carpeta / (base + ".csv")
        n = 2
        while ruta.exists():                      # nunca se pisa un archivo anterior
            ruta = carpeta / f"{base}_{n}.csv"
            n += 1
        self.ruta = ruta
        self.simulado = 1 if simulado else 0
        self.archivo = open(ruta, "w", newline="", encoding="utf-8")
        self.escritor = csv.writer(self.archivo)
        self.escritor.writerow(COLUMNAS_CSV)
        self._vaciar()

    def escribir(self, trama, rssi, snr, hexa):
        fila = [datetime.datetime.now().isoformat(timespec="milliseconds"), self.simulado,
                _texto(rssi), _texto(snr)]
        fila += [_texto(getattr(trama, campo)) for campo in protocolo.CAMPOS]
        fila += [" ".join(protocolo.nombres_banderas(trama.banderas)), hexa]
        self.escritor.writerow(fila)
        self._vaciar()

    def _vaciar(self):
        self.archivo.flush()
        try:
            os.fsync(self.archivo.fileno())
        except OSError:
            pass

    def cerrar(self):
        self.archivo.close()


# ---------------------------------------------------------------------------
# Lectura del puerto en un hilo aparte
# ---------------------------------------------------------------------------
def buscar_puerto():
    """Busca un puerto que parezca una placa ESP32. Devuelve su nombre."""
    from serial.tools import list_ports
    puertos = list(list_ports.comports())
    candidatos = [p for p in puertos if p.vid in VID_ESP32]
    if candidatos:
        return candidatos[0].device
    if len(puertos) == 1:
        return puertos[0].device
    nombres = ", ".join(p.device for p in puertos) or "ninguno"
    raise OSError(f"no encuentro la placa (puertos que veo: {nombres}). Usa --puerto COMx")


def abrir_puerto_serie(puerto):
    """Devuelve una función que abre el puerto. 'auto' lo busca en cada intento."""
    import serial

    def abrir():
        nombre = buscar_puerto() if puerto == "auto" else puerto
        ser = serial.Serial()
        ser.port = nombre
        ser.baudrate = BAUDIOS
        ser.timeout = 0.2
        ser.write_timeout = 1.0
        ser.dtr = False   # así la placa no se reinicia al abrir el puerto
        ser.rts = False
        ser.open()
        return ser, nombre
    return abrir


class Lector(threading.Thread):
    """Lee líneas del receptor y las deja en una cola. Si falla el USB, reintenta."""

    def __init__(self, abrir, cola, salida, parar, al_conectar=()):
        super().__init__(daemon=True)
        self.abrir = abrir          # función que devuelve (puerto, nombre)
        self.cola = cola            # lo que llega: ("linea", texto), ("conexion", ok, texto)...
        self.salida = salida        # órdenes por enviar (texto)
        self.parar = parar
        self.al_conectar = al_conectar
        self.ultimo_error = None

    def run(self):
        while not self.parar.is_set():
            puerto = None
            try:
                puerto, nombre = self.abrir()
                self.ultimo_error = None
                self.cola.put(("conexion", True, f"Conectado a {nombre}"))
                for orden in self.al_conectar:
                    puerto.write(orden.encode("ascii"))
                self._leer(puerto)
            except Exception as error:   # el hilo no debe morir nunca
                texto = f"Sin conexión USB ({error}). Reintentando..."
                if texto != self.ultimo_error:
                    self.cola.put(("conexion", False, texto))
                    self.ultimo_error = texto
            finally:
                if puerto is not None:
                    try:
                        puerto.close()
                    except Exception:
                        pass
            self.parar.wait(2.0)

    def _leer(self, puerto):
        pendiente = b""
        while not self.parar.is_set():
            while True:
                try:
                    orden = self.salida.get_nowait()
                except queue.Empty:
                    break
                try:
                    puerto.write(orden.encode("ascii"))
                except Exception:
                    self.salida.put(orden)   # no se pierde: se enviará al reconectar
                    raise
                self.cola.put(("enviado", orden.strip()))
            pendiente += puerto.readline()
            if pendiente.endswith(b"\n"):
                self.cola.put(("linea", pendiente.decode("utf-8", errors="replace")))
                pendiente = b""


# ---------------------------------------------------------------------------
# Datos que se muestran
# ---------------------------------------------------------------------------
SERIES = ["t", "altura", "velocidad", "temperatura", "presion", "i_on", "i_off", "tension"]


class Datos:
    def __init__(self):
        self.series = {nombre: [] for nombre in SERIES}
        self.contador = protocolo.ContadorPerdidas()
        self.rechazadas = 0
        self.ultima = None          # última Telemetria
        self.rssi = math.nan
        self.snr = math.nan
        self.t_ultima = None        # reloj del PC (monotonic) de la última trama buena
        self.mensajes = deque(maxlen=4)
        self.conectado = False
        self.conexion = "Conectando..."
        self.orden = "ninguna"      # ninguna, pendiente, enviada, emitida, confirmada
        self.numero_orden = None
        self.cambio = False         # hay datos nuevos para dibujar

    def mensaje(self, texto):
        self.mensajes.append(texto)
        print(texto)

    def anadir(self, t, rssi, snr):
        s = self.series
        s["t"].append(t.tiempo_ms / 1000.0)
        s["altura"].append(t.altura_m)
        s["velocidad"].append(t.velocidad_ms)
        s["temperatura"].append(t.temperatura_c)
        s["presion"].append(t.presion_pa / 100.0)    # hPa
        s["i_on"].append(t.corriente_on_ua)
        s["i_off"].append(t.corriente_off_ua)
        s["tension"].append(t.tension_v)
        self.ultima = t
        self.rssi, self.snr = rssi, snr
        self.t_ultima = time.monotonic()
        self.cambio = True
        if t.banderas & protocolo.B_ORDEN_APAGAR:
            self.orden = "confirmada"

    def pedir_apagar(self, salida):
        """Se llama al pulsar el botón. Manda KILL, sin confirmación previa."""
        salida.put("KILL\n")
        if self.orden != "confirmada":
            self.orden = "pendiente"
        print("*** KILL pulsado: orden de apagar el propulsor puesta en cola ***")

    def texto_orden(self):
        if self.orden == "ninguna":
            return ""
        if self.orden == "pendiente":
            if not self.conectado:
                return "KILL pulsado, pero NO hay conexión USB.\nSe enviará al reconectar."
            return "KILL pulsado. Enviando al receptor..."
        if self.orden == "enviada":
            return "KILL enviado al receptor.\nEsperando que lo emita por radio..."
        if self.orden == "emitida":
            return (f"El receptor ha emitido la orden n.º {self.numero_orden}.\n"
                    "Esperando la confirmación del CanSat...")
        return "CONFIRMADO: el CanSat dice que ha\nrecibido la orden (ORDEN_APAGAR)."


def procesar_mensaje(datos, registro, mensaje):
    """Trata un mensaje de la cola: una línea del receptor o un aviso del hilo lector."""
    tipo = mensaje[0]
    if tipo == "conexion":
        datos.conectado, datos.conexion = mensaje[1], mensaje[2]
        datos.mensaje(mensaje[2])
    elif tipo == "enviado":
        if mensaje[1].upper() == "KILL" and datos.orden in ("ninguna", "pendiente"):
            datos.orden = "enviada"
    elif tipo == "linea":
        linea = protocolo.interpretar_linea(mensaje[1])
        clase = linea[0]
        if clase == "trama":
            _, rssi, snr, bruto = linea
            trama = protocolo.decodificar(bruto)
            if trama is None:
                datos.rechazadas += 1
                datos.mensaje(f"Trama rechazada: {protocolo.comprobar_trama(bruto)}")
            else:
                datos.contador.nueva(trama.secuencia)
                registro.escribir(trama, rssi, snr, bruto.hex())
                datos.anadir(trama, rssi, snr)
        elif clase == "kill":
            datos.numero_orden = linea[1]
            if datos.orden != "confirmada":
                datos.orden = "emitida"
            datos.mensaje(f"Receptor: orden de apagar n.º {linea[1]} emitida")
        elif clase == "info":
            datos.mensaje(f"Receptor: {linea[1]}")
        elif clase in ("error", "otra"):
            datos.mensaje(f"Línea rara: {linea[1][:60]}")


# ---------------------------------------------------------------------------
# Ventana
# ---------------------------------------------------------------------------
GRAFICAS = [
    # título, etiqueta del eje Y, [(serie, color, leyenda)]
    ("Altitud", "Altura (m)", [("altura", AZUL, None)]),
    ("Velocidad vertical", "Velocidad (m/s)", [("velocidad", VERDE, None)]),
    ("Temperatura", "Temperatura (°C)", [("temperatura", NARANJA, None)]),
    ("Presión", "Presión (hPa)", [("presion", AZUL, None)]),
    ("Corriente del propulsor", "Corriente (µA)",
     [("i_on", NARANJA, "Encendido"), ("i_off", AZUL, "Apagado")]),
    ("Tensión del propulsor", "Tensión (V)", [("tension", VERDE, None)]),
]


class Ventana:
    def __init__(self, datos, salida, simulado):
        import matplotlib.pyplot as plt
        from matplotlib.widgets import Button
        self.plt = plt
        self.datos = datos
        self.salida = salida

        self.fig = plt.figure(figsize=(14, 8.6))
        try:
            self.fig.canvas.manager.set_window_title(
                "Estación de tierra CanSat" + (" - DATOS SIMULADOS" if simulado else ""))
        except Exception:
            pass
        arriba = 0.88 if simulado else 0.95
        gs = self.fig.add_gridspec(3, 3, width_ratios=[1, 1, 0.95], left=0.055, right=0.985,
                                   top=arriba, bottom=0.075, wspace=0.28, hspace=0.55)
        if simulado:
            self.fig.text(0.5, 0.995, "DATOS SIMULADOS", color=ROJO, fontsize=32,
                          fontweight="bold", ha="center", va="top")

        self.lineas = []   # (eje, [(serie, línea)])
        for i, (titulo, etiqueta, series) in enumerate(GRAFICAS):
            ax = self.fig.add_subplot(gs[i // 2, i % 2])
            ax.set_title(titulo, fontsize=10)
            ax.set_xlabel("Tiempo del CanSat (s)", fontsize=9)
            ax.set_ylabel(etiqueta, fontsize=9)
            ax.tick_params(labelsize=8)
            ax.grid(True, color="#d9d9d9", linewidth=0.7)
            ax.set_axisbelow(True)
            pares = []
            for serie, color, leyenda in series:
                marca = "o" if (leyenda or serie == "tension") else None
                linea, = ax.plot([], [], color=color, linewidth=1.5, marker=marca,
                                 markersize=3, label=leyenda)
                pares.append((serie, linea))
            if len(series) > 1:
                ax.legend(loc="upper left", fontsize=8)
            self.lineas.append((ax, pares))

        # Panel de texto
        self.panel = self.fig.add_subplot(gs[0:2, 2])
        self.panel.axis("off")
        self.texto = self.panel.text(0.0, 1.0, "", va="top", ha="left", family="monospace",
                                     fontsize=9.5, transform=self.panel.transAxes)
        self.aviso = self.panel.text(0.0, 0.0, "", va="bottom", ha="left", color=ROJO,
                                     fontsize=12, fontweight="bold", transform=self.panel.transAxes)

        # Botón de apagar: un solo clic, sin confirmación
        ax_boton = self.fig.add_axes([0.725, 0.16, 0.25, 0.14])
        self.boton = Button(ax_boton, "APAGAR PROPULSOR", color=ROJO, hovercolor="#ff2a2a")
        self.boton.label.set_color("white")
        self.boton.label.set_fontsize(17)
        self.boton.label.set_fontweight("bold")
        self.boton.on_clicked(lambda evento: self.datos.pedir_apagar(self.salida))
        self.estado_orden = self.fig.text(0.725, 0.145, "", va="top", ha="left", fontsize=10,
                                          fontweight="bold")

    def actualizar(self):
        d = self.datos
        if d.cambio:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                for ax, pares in self.lineas:
                    for serie, linea in pares:
                        linea.set_data(d.series["t"], d.series[serie])
                    ax.relim()
                    ax.autoscale_view()
            d.cambio = False
        self.texto.set_text(self._texto_panel())
        orden = d.texto_orden()
        self.estado_orden.set_text(orden)
        self.estado_orden.set_color(VERDE if d.orden == "confirmada" else ROJO)
        avisos = []
        if not d.conectado:
            avisos.append("SIN CONEXIÓN USB")
        elif d.t_ultima is not None and time.monotonic() - d.t_ultima > 5:
            avisos.append("SIN SEÑAL DEL CANSAT")
        self.aviso.set_text("\n".join(avisos))
        self.fig.canvas.draw_idle()

    def _texto_panel(self):
        d = self.datos
        t = d.ultima
        c = d.contador
        envolver = lambda txt, sangria: textwrap.fill(txt, 38, subsequent_indent=sangria)
        lineas = []
        if t is None:
            lineas.append("Estado:       (sin tramas)")
        else:
            b = t.banderas
            hv = ("BLOQUEADO" if b & protocolo.B_HV_BLOQUEADO
                  else "ENCENDIDO" if b & protocolo.B_HV_ON else "apagado")
            lineas.append(f"Estado:       {protocolo.nombre_estado(t.estado)}")
            lineas.append(f"Propulsor:    {hv}")
            if t.lat_e7 == 0 and t.lon_e7 == 0:
                lineas.append("GPS:          sin posición")
            else:
                lineas.append(f"GPS:          {t.lat_e7 / 1e7:.5f}, {t.lon_e7 / 1e7:.5f}")
            lineas.append(f"Satélites:    {t.satelites}")
            bateria = "sin dato" if math.isnan(t.bateria_v) else f"{t.bateria_v:.2f} V"
            lineas.append(f"Batería:      {bateria}")
        lineas.append(f"RSSI:         {d.rssi:.1f} dBm  (SNR {d.snr:.1f} dB)" if d.t_ultima else "RSSI:         -")
        lineas.append(f"Tramas:       {c.recibidas} buenas")
        lineas.append(f"Perdidas:     {c.perdidas} ({c.porcentaje():.1f} %)")
        lineas.append(f"Rechazadas:   {d.rechazadas}")
        if c.reinicios:
            lineas.append(f"Reinicios:    {c.reinicios} (salto de secuencia)")
        if d.t_ultima is None:
            lineas.append("Última trama: todavía ninguna")
        else:
            lineas.append(f"Última trama: hace {time.monotonic() - d.t_ultima:.1f} s")
        if t is not None:
            nombres = ", ".join(protocolo.nombres_banderas(t.banderas)) or "ninguna"
            lineas.append(envolver("Banderas:     " + nombres, "              "))
        lineas.append(envolver("Conexión:     " + d.conexion, "              "))
        lineas.append("")
        lineas.append("Mensajes:")
        for m in d.mensajes:
            lineas.append(textwrap.shorten(m, 38, placeholder="..."))
        return "\n".join(lineas)


# ---------------------------------------------------------------------------
# Programa principal
# ---------------------------------------------------------------------------
def resumen(datos, registro):
    c = datos.contador
    print()
    print(f"Tramas buenas: {c.recibidas}   perdidas: {c.perdidas} ({c.porcentaje():.1f} %)   "
          f"rechazadas: {datos.rechazadas}")
    print(f"Datos guardados en: {registro.ruta}")


def hilo_stdin(datos, salida, parar):
    """Sin ventana no hay botón: escribir KILL y Enter manda la orden de apagar."""
    try:
        for linea in sys.stdin:
            if parar.is_set():
                return
            if linea.strip().upper() == "KILL":
                datos.pedir_apagar(salida)
    except Exception:
        return


def main(argumentos=None):
    for flujo in (sys.stdout, sys.stderr):
        try:
            flujo.reconfigure(errors="replace")
        except Exception:
            pass
    p = argparse.ArgumentParser(description="Estación de tierra del CanSat.")
    p.add_argument("--puerto", help="puerto serie (COM5), o 'auto' para buscarlo")
    p.add_argument("--simular", action="store_true", help="usa un vuelo SIMULADO (no son medidas)")
    p.add_argument("--sin-ventana", action="store_true", help="solo guarda, sin gráficas")
    p.add_argument("--segundos", type=float, help="termina solo pasados N segundos")
    p.add_argument("--frecuencia", type=float, help="manda 'freq X' al receptor al conectar (MHz)")
    p.add_argument("--altura", type=float, default=600.0, help="[simulación] altura de la suelta en m (600)")
    p.add_argument("--semilla", type=int, default=1, help="[simulación] semilla del ruido (1)")
    p.add_argument("--aceleracion", type=float, default=1.0,
                   help="[simulación] segundos simulados por segundo real (1)")
    p.add_argument("--fallo", choices=("perdida-radio", "sin-tapon", "bme-colgado"),
                   help="[simulación] activa un fallo simulado para ensayar el diagnóstico")
    p.add_argument("--captura", help="guarda una imagen PNG de la ventana al terminar")
    a = p.parse_args(argumentos)
    if not a.simular and not a.puerto:
        p.error("indica --puerto COMx (o --puerto auto), o --simular")

    registro = RegistroCsv(a.simular)
    datos = Datos()
    cola = queue.Queue()
    salida = queue.Queue()
    parar = threading.Event()

    if a.simular:
        from simulador import ReceptorSimulado
        receptor = ReceptorSimulado(a.altura, a.semilla, a.aceleracion, fallo=a.fallo)
        abrir = lambda: (receptor, "receptor SIMULADO")
        print("*** DATOS SIMULADOS: los números NO son medidas ***")
    else:
        abrir = abrir_puerto_serie(a.puerto)
    al_conectar = [f"freq {a.frecuencia:.3f}\n"] if a.frecuencia else []
    lector = Lector(abrir, cola, salida, parar, al_conectar)
    lector.start()
    print(f"Guardando en {registro.ruta}")

    if a.sin_ventana:
        print("Sin ventana no hay botón. Para apagar el propulsor escribe KILL y pulsa Enter.")
        threading.Thread(target=hilo_stdin, args=(datos, salida, parar), daemon=True).start()

    fin = time.monotonic() + a.segundos if a.segundos else None
    ventana = None
    try:
        if not a.sin_ventana:
            ventana = Ventana(datos, salida, a.simular)
        while True:
            while True:
                try:
                    mensaje = cola.get_nowait()
                except queue.Empty:
                    break
                procesar_mensaje(datos, registro, mensaje)
            if ventana is not None:
                ventana.actualizar()
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")   # con el motor Agg, pause avisa de que no hay ventana
                    ventana.plt.pause(0.3)
                if not ventana.plt.fignum_exists(ventana.fig.number):
                    break
            else:
                time.sleep(0.2)
            if fin is not None and time.monotonic() >= fin:
                break
        if ventana is not None and a.captura:
            ventana.actualizar()
            ventana.fig.savefig(a.captura, dpi=90)
            print(f"Captura guardada en {a.captura}")
    except KeyboardInterrupt:
        print("\nInterrumpido con Ctrl+C")
    finally:
        parar.set()
        lector.join(timeout=3.0)
        while True:   # lo que haya quedado en la cola también se guarda
            try:
                procesar_mensaje(datos, registro, cola.get_nowait())
            except queue.Empty:
                break
        registro.cerrar()
        if ventana is not None:
            ventana.plt.close(ventana.fig)
    resumen(datos, registro)
    return 0


if __name__ == "__main__":
    sys.exit(main())
