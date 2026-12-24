# CanSat con propulsor iónico

Un CanSat de 1.º de Bachillerato: una lata de refresco de 115 × 66 mm que baja en paracaídas, mide temperatura, presión y humedad y las envía por radio una vez por segundo. En la parte de abajo lleva un **propulsor iónico (EHD)**: un hilo muy fino a unos −6 a −8 kV y un anillo de aluminio a masa, que empuja el aire sin hélices ni piezas móviles.

La idea del experimento: durante la caída el propulsor se enciende y se apaga cada 2 s, y se miden su corriente y su tensión. **La pregunta es cómo cambia su funcionamiento cuando el aire es menos denso.** El empuje (solo 0,1-0,2 g, estimado) no se puede medir en vuelo: se mide en tierra, en una campana de vacío.

[Esquemas del CanSat en PDF (5 hojas)](hardware/cansat.pdf) · [Esquema de la estación de tierra en PDF](hardware/tierra.pdf)

> ## ALTA TENSIÓN: REGLA DE SEGURIDAD
>
> **La alta tensión (6-8 kV) solo se enciende con el mentor presente y siguiendo, paso a paso, [la seguridad de alta tensión](docs/montaje-y-pruebas.md#seguridad-de-alta-tension).**
>
> - Nunca cargues un programa en la placa con el tapón de armado puesto ni con el generador de alta tensión conectado.
> - Antes de tocar el propulsor: quita el tapón, espera 30 s y descarga el hilo y el anillo con la varilla de descarga.
> - Nadie trabaja solo con el generador conectado.

## Por dónde empezar

| Si quieres... | Empieza por |
|---|---|
| **Entender el proyecto** | [Especificación](docs/especificacion.md): qué se mide, qué se ha decidido y qué falta por comprobar |
| **Montar el CanSat** | [Guía de montaje](docs/guia-de-montaje.md), con la [tabla de pines](docs/tabla-de-pines.md), la [lista de materiales](hardware/lista-de-materiales.md), la [lista de la compra](hardware/lista-de-compra.md), la [tabla de cables](hardware/tabla-de-cables.csv) y el [dibujo de cableado](docs/guia-de-montaje.md#dibujo-de-cableado). Después, [pruebas y seguridad](docs/montaje-y-pruebas.md) |
| **Programar** | [Instalación](docs/instalacion.md) y, más abajo, [cómo compilar y cargar](#compilar-y-cargar-en-la-placa). El programa de vuelo está en `firmware/cansat` |
| **Modificar el circuito** | Instala KiCad 10 (ver [instalación](docs/instalacion.md#kicad-solo-si-modificas-el-circuito)), cambia los esquemas de `hardware/` y ejecuta `python tools/kicad.py` para pasar la comprobación eléctrica |
| **Que te lo prepare un agente de IA** | [Prepararlo con un agente de IA](#prepararlo-con-un-agente-de-ia) |

## Qué hay en cada carpeta

| Carpeta o archivo | Qué contiene |
|---|---|
| `docs/` | Especificación, guía de montaje, pruebas y seguridad, consumo, instalación y tabla de pines. `docs/manual/` tiene las fuentes del manual completo |
| `hardware/` | Esquemas de KiCad 10 del CanSat y de la estación de tierra, con sus PDF; lista de materiales, reparto de masa y conexiones esperadas (`redes_previstas.json`) |
| `mecanica/` | Piezas impresas en 3D: diseño en Onshape (FeatureScript), con volúmenes, masas y medidas pendientes (ver su [README](mecanica/README.md)) e [imágenes 3D del CanSat completo](mecanica/render/README.md) |
| `firmware/cansat/` | Programa de vuelo del ESP32 |
| `firmware/ground/` | Programa del receptor de la estación de tierra (segundo ESP32) |
| `firmware/tests/` | Programas de prueba módulo a módulo, del `01_i2c` al `09_propulsor_banco` |
| `firmware/tests_pc/` | Tests de la lógica de vuelo, que se ejecutan en el ordenador sin placa |
| `firmware/libraries/` | `CansatComun` (pines en `config.h`, lógica de vuelo, protocolo) y `CansatHardware`, que son nuestras. El resto lo instala `tools/preparar.py` |
| `ground-station/` | Programa de Python del portátil: recibe, guarda en CSV, dibuja gráficas, tiene un simulador y programas de análisis. Sus tests están en `ground-station/tests/` |
| `tools/` | `preparar.py` (instala), `comprobar.py` (comprueba todo), `kicad.py`, `masa.py`, `tablas.py` y las versiones exactas en `versiones.json` |
| `documentos/` | Copias locales de los documentos del proyecto (ver su [índice](documentos/INDICE.md)) |
| `requirements.txt` | Paquetes de Python con la versión comprobada |

Lo que instala `tools/preparar.py` va a `.venv/` y `tools/descargas/`, que git ignora.

## Compilar y cargar en la placa

Todo desde la carpeta del proyecto. Primero hay que haber ejecutado `python tools/preparar.py` (ver [instalación](docs/instalacion.md)). La placa es un ESP32 DevKit de 30 pines, que arduino-cli llama `esp32:esp32:esp32doit-devkit-v1`.

El programa `arduino-cli` queda dentro del proyecto:

- Windows: `tools\descargas\arduino-cli\arduino-cli.exe`
- macOS y Linux: `tools/descargas/arduino-cli/arduino-cli`

Con el nombre completo del programa (aquí, el de macOS y Linux):

```text
# Compilar el programa de vuelo (la primera vez tarda varios minutos)
tools/descargas/arduino-cli/arduino-cli --config-file tools/arduino-cli.yaml compile --fqbn esp32:esp32:esp32doit-devkit-v1 firmware/cansat

# Ver qué puertos USB hay
tools/descargas/arduino-cli/arduino-cli --config-file tools/arduino-cli.yaml board list

# Cargar en la placa (cambia PUERTO por COM5, /dev/cu.usbserial-0001, /dev/ttyUSB0...)
tools/descargas/arduino-cli/arduino-cli --config-file tools/arduino-cli.yaml upload -p PUERTO --fqbn esp32:esp32:esp32doit-devkit-v1 firmware/cansat

# Ver lo que escribe la placa
tools/descargas/arduino-cli/arduino-cli --config-file tools/arduino-cli.yaml monitor -p PUERTO -c baudrate=115200
```

Para el receptor de tierra cambia `firmware/cansat` por `firmware/ground`; para una prueba, por `firmware/tests/01_i2c`, etc. Cómo saber el puerto en cada sistema: [instalación](docs/instalacion.md#saber-el-puerto-usb-de-la-placa).

**Antes de cargar: tapón de armado quitado y generador de alta tensión desconectado.** `firmware/tests/09_propulsor_banco` enciende el generador: solo con el mentor.

Para ver la estación de tierra con datos **simulados** (no son medidas), sin placa:

```text
# Windows
.venv\Scripts\python.exe ground-station/recepcion.py --simular

# macOS y Linux
.venv/bin/python ground-station/recepcion.py --simular
```

Con el receptor conectado: `ground-station/recepcion.py --puerto COM5` (o `--puerto auto`).

## Estado real

Esto es lo que se ha comprobado de verdad (diciembre de 2026) y lo que no.

**Comprobado en el ordenador:**

- Esquemas de KiCad 10 en `hardware/`, con PDF ([`cansat.pdf`](hardware/cansat.pdf), 5 hojas, y [`tierra.pdf`](hardware/tierra.pdf)). La comprobación eléctrica (ERC) de KiCad 10.0.9 da 0 errores y 0 avisos en los dos, y las conexiones coinciden con `hardware/redes_previstas.json` (251 pines del CanSat y 45 de tierra).
- Compilan con arduino-cli 1.6.1 y la plataforma esp32 4.0.0 para `esp32:esp32:esp32doit-devkit-v1`: `firmware/cansat` (programa de vuelo, 35 % de la memoria), `firmware/ground` (receptor de tierra, 27 %) y las pruebas `firmware/tests/01_i2c` a `09_propulsor_banco`.
- Tests: `firmware/tests_pc/test_logica.cpp` (92 comprobaciones, 0 fallos, en el ordenador) y `ground-station/tests` (24 tests de pytest, todos pasan).
- Masa calculada, con placas de 1,6 mm: **329 g** (294 g si todo sale en su mínimo; 339 g lo peor razonable; las bases piden 300-350 g). **Si todas las piezas saliesen en su máximo serían 376 g, y eso pasa del límite**: hay que pesar cada pieza al recibirla. Las placas serán de 1,0 mm y quitan unos 7 g; la cifra definitiva está pendiente ([especificación](docs/especificacion.md#reparto-de-masa-est)).
- Coste calculado de lo que vuela: **392,39 €**, sin envíos (el límite es de 500 €). Está en la [lista de materiales](hardware/lista-de-materiales.md).

**Todavía NO se ha hecho:**

- **Nada se ha probado en una placa real ni con el hardware montado.** No hay piezas compradas. Que compile o pase los tests no significa que funcione en la placa.
- Los datos del propulsor (corriente, empuje, tensión) son **estimaciones**, no medidas.
- La instalación con `tools/preparar.py` y `tools/comprobar.py` solo se ha probado de verdad en **Windows 11**, en un clon limpio del repositorio. En Windows la carpeta del proyecto tiene que tener una ruta corta, de 50 caracteres como mucho ([instalación](docs/instalacion.md#descargar-el-proyecto)). En macOS y Linux el script está pensado para funcionar, pero **no se ha probado**.
- Hay trece pendientes (P1 a P13) en la [especificación](docs/especificacion.md#pendiente-de-medir-o-consultar). El más urgente: **P1, el permiso de la organización para volar con alta tensión, fecha límite 15-01-2027** (con el plan B de volar sin tapón de armado).

## Prepararlo con un agente de IA

Copia este texto en un agente de IA con acceso a la terminal, como Claude Code, abierto en una carpeta vacía. Funciona en Windows, macOS y Linux. El agente te pedirá permiso antes de instalar nada.

```text
Quiero preparar en este ordenador el proyecto CanSat de mi equipo de 1.º de Bachillerato (un CanSat con propulsor iónico de alta tensión, con un ESP32). Hazlo paso a paso, en español claro, y sigue estas reglas.

1. Detecta qué sistema operativo tengo (Windows, macOS o Linux) y qué hay instalado: git, Python 3.10 o más nuevo y gh (GitHub CLI). Antes de instalar nada, enséñame qué vas a instalar, cuánto ocupa (la plataforma ESP32 ocupa unos 8 GB en disco y descarga unos 2,3 GB) y de dónde sale, y pídeme permiso. Pídeme permiso también antes de usar permisos de administrador. Usa solo fuentes oficiales (python.org, git-scm.com, cli.github.com, el gestor de paquetes oficial de mi sistema).

2. Clona https://github.com/ricardomodelarte-prog/CanSat en una carpeta nueva. En Windows, la ruta de esa carpeta tiene que ser corta (50 caracteres como mucho, por ejemplo C:\Users\MI_NOMBRE\CanSat), porque si no el compilador del ESP32 falla. El repositorio es público: no hace falta iniciar sesión para clonarlo. NUNCA me pidas contraseñas ni tokens. Si la carpeta de destino ya existe, no la borres ni la pises: pregúntame qué hacer.

3. Lee README.md y docs/especificacion.md antes de seguir, y cuéntame en pocas frases qué es el proyecto.

4. Desde la carpeta del proyecto, instala las versiones exactas comprobadas ejecutando "python tools/preparar.py" (en macOS y Linux puede llamarse python3; lee tools/versiones.json y requirements.txt, y lo instala todo dentro de la carpeta del proyecto, en .venv y tools/descargas). Si hace falta, instala también el driver USB de la placa (CP210x o CH340) desde la web oficial del fabricante, y pregúntame antes. NO instales KiCad, salvo que yo te diga que quiero modificar el circuito; en ese caso, instala KiCad 10 desde kicad.org y ejecuta "python tools/kicad.py" para pasar la comprobación eléctrica.

5. Ejecuta "python tools/comprobar.py", usando el Python de .venv (.venv\Scripts\python.exe en Windows, .venv/bin/python en macOS y Linux). Compila el programa de vuelo, el receptor y las pruebas, y pasa los tests; la primera compilación tarda varios minutos. Enséñame el resultado real, sin resumirlo como "todo bien" si hay fallos. Después abre la estación de tierra en modo simulado con "python ground-station/recepcion.py --simular" (con el Python de .venv) y avísame de que esos datos son SIMULADOS, no medidas.

6. Antes de cargar nada, pregúntame qué placa tengo y en qué puerto USB está. Nunca cargues un programa si el tapón de armado está puesto o el generador de alta tensión está conectado: pregúntame y espera mi confirmación. No actives, pruebes ni modifiques la alta tensión: eso se hace a mano, con el mentor y siguiendo docs/montaje-y-pruebas.md#seguridad-de-alta-tension. No cargues nunca firmware/tests/09_propulsor_banco por tu cuenta.

7. Si quiero montar el CanSat, guíame paso a paso con docs/guia-de-montaje.md. Espera a que yo confirme cada medida del polímetro antes de pasar al paso siguiente.

8. Termina con un resumen: qué se instaló y dónde, qué comprobaciones pasaron o fallaron (con la salida real) y qué falta por hacer.

Honestidad: no inventes resultados. Recuerda que en este proyecto nada se ha probado todavía con el hardware montado y que la instalación solo se ha probado de verdad en Windows 11; si algo falla en macOS o Linux, cuéntamelo tal cual.
```

## Documentos

| Documento | Qué es |
|---|---|
| [Especificación](docs/especificacion.md) | Resumen del proyecto, requisitos de la organización, diseño, decisiones y pendientes P1-P12 |
| [Manual completo](https://docs.google.com/document/d/11s0HAza6t_-NftCf5Z0vsZjogqej7YR6yAxLIXJuGRA/edit) | Material de estudio del proyecto entero (copia en [`documentos/manual-completo.pdf`](documentos/manual-completo.pdf)) |
| [Guía de montaje](docs/guia-de-montaje.md) | Cómo montar el CanSat y la estación de tierra, con las comprobaciones del polímetro (también en [Google Docs](https://docs.google.com/document/d/12dXXRpoJmgWVBdLTncR_B8_fUwuxU8_hQXnVXbVaIic/edit), sin los dibujos) |
| [Pruebas y seguridad](docs/montaje-y-pruebas.md) | Pruebas módulo a módulo, calibración y [seguridad de alta tensión](docs/montaje-y-pruebas.md#seguridad-de-alta-tension) |
| [Instalación](docs/instalacion.md) | Cómo preparar el ordenador a mano en Windows, macOS y Linux |
| [Consumo](docs/consumo.md) | Consumo eléctrico y autonomía (estimados) |
| [Tabla de pines](docs/tabla-de-pines.md) | Qué va a cada pin del ESP32 (se genera con `python tools/tablas.py`) |
| [Lista de materiales](hardware/lista-de-materiales.md) | Piezas, precios y enlaces |
| **[Primera compra](docs/primera-compra.md)** | **Lo urgente:** qué módulos pedir ya y qué medir en ellos antes de encargar las PCB, con [hoja para imprimir](documentos/imprimir/hoja-de-medidas-pcb.pdf) |
| [Lista de la compra](hardware/lista-de-compra.md) | Lo que hay que comprar, por tiendas y con casillas para marcar |
| [Tabla de cables](hardware/tabla-de-cables.csv) | Qué cable va de dónde a dónde |
| [Dibujo de cableado](docs/guia-de-montaje.md#dibujo-de-cableado) | Cada cable dibujado de patilla a patilla, con colores por red: [todo el CanSat](docs/img/cableado-cansat.png) (A3), hojas de [alimentación](docs/img/cableado-cansat-alimentacion.png), [control y sensores](docs/img/cableado-cansat-control.png), [radio](docs/img/cableado-cansat-radio.png) y [alta tensión](docs/img/cableado-cansat-alta-tension.png) (A4), y [estación de tierra](docs/img/cableado-tierra.png). Se genera con `python tools/cableado.py` |
| [Índice de documentos](documentos/INDICE.md) | Copias locales de los documentos de Drive (PDR, lista de tareas, guía de componentes) |
