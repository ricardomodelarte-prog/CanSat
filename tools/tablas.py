"""Escribe docs/tabla-de-pines.md a partir del esquema y de config.h.

Uso:  python tools/tablas.py
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
RAIZ = Path(__file__).resolve().parent.parent

USO = {
    "PIN_I2C_SDA": "Datos del bus I2C (BME280 y ADS1115)", "PIN_I2C_SCL": "Reloj del bus I2C",
    "PIN_LORA_SCK": "Radio: reloj", "PIN_LORA_MISO": "Radio: datos hacia el ESP32", "PIN_LORA_MOSI": "Radio: datos hacia la radio",
    "PIN_LORA_NSS": "Radio: seleccion", "PIN_LORA_RST": "Radio: reinicio", "PIN_LORA_DIO0": "Radio: aviso de trama",
    "PIN_SD_SCK": "microSD: reloj", "PIN_SD_MISO": "microSD: datos hacia el ESP32", "PIN_SD_MOSI": "microSD: datos hacia la tarjeta", "PIN_SD_CS": "microSD: seleccion",
    "PIN_GPS_RX": "Recibe del TX del GPS", "PIN_GPS_TX": "Envia al RX del GPS",
    "PIN_HV_ARMAR": "Propulsor, primera orden (Q1)", "PIN_HV_DISPARO": "Propulsor, segunda orden (Q2)",
    "PIN_BATERIA": "Mide la bateria (dividida entre 2)", "PIN_TAPON": "Detecta el tapon de armado (dividido entre 2)",
    "PIN_RADIO_ACTIVA": "Interruptor de la radio", "PIN_ZUMBADOR": "Zumbador (con Q5)", "PIN_LED": "LED verde de estado",
}


def patillas():
    """{GPIO: (numero de patilla, lado, posicion desde la antena)} y las de alimentacion."""
    from esquemas import ESP_PINES
    sal = {}
    for lado, lista in zip(("izquierda", "derecha"), ESP_PINES):
        for i, (num, nombre, _) in enumerate(lista):
            sal[num] = (nombre, lado, i + 1)
    return sal


def generar():
    config = (RAIZ / "firmware/libraries/CansatComun/src/config.h").read_text(encoding="utf-8")
    pin = {n: int(v) for n, v in re.findall(r"constexpr int (PIN_\w+) = (\d+);", config)}
    datos = json.loads((RAIZ / "hardware/redes_previstas.json").read_text(encoding="utf-8"))
    redes, valores = datos["cansat"]["redes"], datos["cansat"]["valores"]
    por_red = {}
    for p, r in redes.items():
        if r:
            por_red.setdefault(r, []).append(p)
    orden = lambda p: [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", p)]

    s = "# Tabla de pines y conexiones\n\nGenerada con `python tools/tablas.py` a partir del esquema y de `config.h`. No la editéis a mano.\n\n"
    s += "Las patillas se cuentan desde la antena, con el conector USB hacia abajo y la chapa metálica a la vista. **Antes de soldar, comprobad que los nombres impresos en vuestra placa coinciden.**\n\n"
    s += "## ESP32 del CanSat\n\n| GPIO | Lado y posición | Red del esquema | Nombre en `config.h` | Para qué sirve |\n|---|---|---|---|---|\n"
    for num, (nombre, lado, pos) in patillas().items():
        red = redes[f"U4.{num}"]
        if nombre.startswith("GPIO"):
            g = int(nombre[4:])
            consts = [c for c in USO if pin.get(c) == g]
            if red is None:
                motivo = {"12": "**No conectar nada**: si recibe tensión al arrancar, la placa no arranca", "1": "Lo usa el USB", "3": "Lo usa el USB", "2": "LED azul de la propia placa"}.get(nombre[4:], "Libre")
                s += f"| {g} | {lado}, {pos} | libre | | {motivo} |\n"
            else:
                s += f"| {g} | {lado}, {pos} | `{red}` | `{consts[0]}` | {USO[consts[0]]} |\n"
        else:
            s += f"| {nombre} | {lado}, {pos} | {'`' + red + '`' if red else 'libre'} | | {'Alimentación' if red else 'Reinicio, sin conectar'} |\n"
    s += "\nLa estación de tierra usa los mismos seis pines de la radio. El resto queda libre y se alimenta por USB.\n"
    s += "\n## Todas las conexiones del CanSat, red a red\n\nCada fila es un mismo punto eléctrico. `R1.2` significa patilla 2 de R1.\n\n| Red | Pines unidos |\n|---|---|\n"
    for r in sorted(por_red):
        s += f"| `{r}` | {', '.join(sorted(por_red[r], key=orden))} |\n"
    s += "\n## Componentes\n\n| Ref. | Valor |\n|---|---|\n"
    for ref in sorted(valores, key=orden):
        s += f"| {ref} | {valores[ref]} |\n"
    return s


if __name__ == "__main__":
    (RAIZ / "docs/tabla-de-pines.md").write_text(generar(), encoding="utf-8", newline="\n")
    print("docs/tabla-de-pines.md actualizada")
