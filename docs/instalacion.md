# Instalación

Cómo preparar el ordenador para compilar los programas, pasar los tests y cargar el código en la placa. Es lo mismo que hace el [agente de IA del README](../README.md#prepararlo-con-un-agente-de-ia), pero a mano.

**Dónde se ha probado:** la instalación con `tools/preparar.py` y `tools/comprobar.py` solo se ha probado de verdad en **Windows 11**. En macOS y Linux el script está pensado para funcionar (descarga el paquete de arduino-cli de cada sistema), pero **no se ha probado**. Si algo falla ahí, apunta el mensaje de error completo y avisa.

> **Seguridad.** Nunca cargues un programa en la placa con el tapón de armado puesto ni con el generador de alta tensión conectado. La alta tensión solo se enciende con el mentor y siguiendo la [seguridad de alta tensión](montaje-y-pruebas.md#seguridad-de-alta-tension).

## Índice

1. [Qué se instala y cuánto ocupa](#qué-se-instala-y-cuánto-ocupa)
2. [Instalar Git y Python](#instalar-git-y-python)
3. [Descargar el proyecto](#descargar-el-proyecto)
4. [Preparar las herramientas](#preparar-las-herramientas)
5. [Comprobar que todo está bien](#comprobar-que-todo-está-bien)
6. [Driver USB de la placa](#driver-usb-de-la-placa)
7. [Saber el puerto USB de la placa](#saber-el-puerto-usb-de-la-placa)
8. [Compilar y cargar](#compilar-y-cargar)
9. [Monitor serie](#monitor-serie)
10. [Estación de tierra en el portátil](#estación-de-tierra-en-el-portátil)
11. [KiCad, solo si modificas el circuito](#kicad-solo-si-modificas-el-circuito)
12. [Borrar todo o liberar espacio](#borrar-todo-o-liberar-espacio)
13. [Si algo falla](#si-algo-falla)

## Qué se instala y cuánto ocupa

`python tools/preparar.py` instala todo **dentro de la carpeta del proyecto**, en carpetas que git ignora, sin permisos de administrador y sin tocar nada fuera:

| Qué | Dónde | Tamaño aproximado | De dónde sale |
|---|---|---|---|
| Paquetes de Python (numpy, matplotlib, pyserial, pytest, ziglang) | `.venv/` | unos 200 MB | PyPI |
| arduino-cli 1.6.1 | `tools/descargas/arduino-cli/` | unos 40 MB | GitHub de Arduino (se comprueba su suma SHA-256) |
| Plataforma ESP32 4.0.0 | `tools/descargas/arduino-datos/` | **unos 8 GB en disco** (descarga de unos 2,3 GB) | Índice oficial de Espressif |
| Bibliotecas de Arduino (BME280, BusIO, Unified Sensor, RadioLib, TinyGPSPlus) | `firmware/libraries/` | pequeñas | Índice oficial de Arduino |

Las versiones exactas están en `tools/versiones.json` y `requirements.txt`. Antes de instalar, el script te enseña esta lista y te pregunta si sigues.

Necesitas conexión a internet y espacio libre: **unos 10 GB** para ir sobrado (los 8 GB de la plataforma más la descarga de 2,3 GB, que luego se puede borrar).

## Instalar Git y Python

Hace falta **Git** y **Python 3.10 o más nuevo** (el proyecto se ha probado con Python 3.12). Instálalos solo desde sus páginas oficiales o, en Linux, con el gestor de paquetes de tu distribución.

### Windows

1. Git: descárgalo de [git-scm.com](https://git-scm.com/download/win) e instálalo con las opciones por defecto.
2. Python: descárgalo de [python.org/downloads](https://www.python.org/downloads/). En la primera pantalla del instalador, **marca "Add python.exe to PATH"**.
3. Abre PowerShell (o "Git Bash") y comprueba:

```text
git --version
python --version
```

### macOS

1. Git: lo traen las herramientas de línea de comandos de Apple. Escribe `git --version` en la Terminal; si no está, macOS te ofrecerá instalarlas. También puedes bajarlo de [git-scm.com](https://git-scm.com/download/mac).
2. Python: descárgalo de [python.org/downloads](https://www.python.org/downloads/macos/).
3. En macOS el comando suele llamarse `python3`. Comprueba:

```text
git --version
python3 --version
```

### Linux

Instala Git y Python con el gestor de tu distribución. En Debian y Ubuntu, por ejemplo:

```text
sudo apt install git python3 python3-venv
```

`python3-venv` hace falta para crear `.venv` en esas distribuciones. En otras, el paquete tiene otro nombre. Comprueba:

```text
git --version
python3 --version
```

> En macOS y Linux, en los comandos de esta guía donde pone `python` puede que tengas que escribir `python3` (solo en los pasos anteriores a crear `.venv`; después usarás el Python de `.venv`).

## Descargar el proyecto

El repositorio es **público**: para descargarlo no hace falta iniciar sesión en GitHub. Para subir cambios sí hace falta; hazlo tú en tu terminal (`gh auth login`) y **nunca pegues tu contraseña ni un token en un chat ni en un agente de IA**.

Lo más cómodo es GitHub CLI (`gh`), de [cli.github.com](https://cli.github.com/):

```text
gh repo clone ricardomodelarte-prog/CanSat
cd CanSat
```

**En Windows, clónalo en una carpeta de ruta corta**, como `C:\Users\TU_NOMBRE\CanSat` o `C:\CanSat`: la ruta completa de la carpeta del proyecto no puede pasar de unos 50 caracteres. Con más, el compilador del ESP32 falla con `bits/c++config.h: No such file or directory`, porque en Windows no admite rutas de más de 259 caracteres. Activar las rutas largas de Windows no lo arregla. `tools/preparar.py` y `tools/comprobar.py` lo comprueban y avisan. En macOS y Linux no pasa.

Sin `gh` también vale `git clone https://github.com/ricardomodelarte-prog/CanSat.git`. Si la carpeta `CanSat` ya existe, no la pises: clónalo en otra o borra la vieja solo si estás seguro de que no tiene cambios tuyos.

**Todos los comandos que siguen se ejecutan desde la carpeta del proyecto** (la que contiene `README.md` y `tools/`).

## Preparar las herramientas

Windows:

```text
python tools/preparar.py
```

macOS y Linux:

```text
python3 tools/preparar.py
```

El script enseña lo que va a instalar y pregunta `Seguir? [s/N]`. Escribe `s` y pulsa Enter. La plataforma ESP32 pesa mucho: **tarda bastante** según tu conexión. Al terminar escribe `Listo. Ahora: python tools/comprobar.py`.

Opciones útiles:

| Opción | Para qué |
|---|---|
| `--si` | No pregunta (solo si ya sabes lo que hace) |
| `--solo-python` | Instala solo `.venv`, unos 200 MB. Sirve para la estación de tierra y los tests de Python, pero no para compilar |
| `--borrar-cache` | Al terminar, borra los 2,3 GB descargados (ver [liberar espacio](#borrar-todo-o-liberar-espacio)) |

Si se corta a mitad (por ejemplo, por la conexión), puedes volver a ejecutarlo: el script salta lo que ya está instalado con la versión correcta. No hemos probado a fondo ese caso.

## Comprobar que todo está bien

Desde ahora usa el **Python de `.venv`**, que es el que tiene los paquetes con las versiones comprobadas:

| Sistema | Python de `.venv` |
|---|---|
| Windows | `.venv\Scripts\python.exe` |
| macOS y Linux | `.venv/bin/python` |

Windows:

```text
.venv\Scripts\python.exe tools/comprobar.py
```

macOS y Linux:

```text
.venv/bin/python tools/comprobar.py
```

Comprueba las herramientas y sus versiones, los tests de la lógica de vuelo en C++ y los de Python, que pines, esquema, tabla de pines y lista de materiales coincidan, que los enlaces entre documentos funcionen y que compilen el programa de vuelo, el receptor y las pruebas. **La primera compilación de cada programa tarda varios minutos.** Para una comprobación más corta: añade `--rapido` (solo vuelo y tierra) o `--sin-compilar`.

Debe terminar con una línea como `Resumen: ... 0 FALLO`. Cada línea sale como `[OK]`, `[AVISO]`, `[FALLO]` o `[OPCIONAL]`. Si algo sale `FALLO`, lee el motivo que escribe a su lado. La parte de KiCad aparece como `[OPCIONAL]` si KiCad no está instalado, y eso es normal.

**Importante:** que todo salga `OK` solo significa que el código y los documentos son coherentes en el ordenador. **No significa que funcione en la placa.** Eso se prueba módulo a módulo con la guía de [pruebas y seguridad](montaje-y-pruebas.md).

## Driver USB de la placa

La placa ESP32 se conecta al ordenador con un cable USB **de datos** (algunos cables solo cargan y no sirven). Según la placa, el chip que habla con el ordenador es un **CP210x** o un **CH340**; se ve en el chip pequeño junto al conector USB. Si el ordenador no la reconoce, instala el driver desde la web del fabricante:

- CP210x: Silicon Labs, "CP210x USB to UART Bridge VCP Drivers".
- CH340: WCH, "CH341SER".

En Windows suele hacer falta si la placa no aparece en el Administrador de dispositivos como puerto COM. En Linux y en versiones recientes de macOS el sistema suele traerlo ya (no lo hemos comprobado). Si el ordenador te pide permiso de administrador para instalar un driver, hazlo solo con el instalador oficial.

## Saber el puerto USB de la placa

Conecta la placa y mira qué puerto aparece. Es el valor que sustituye a `PUERTO` en los comandos de más abajo.

### Puerto en Windows

1. Abre el **Administrador de dispositivos** (clic derecho en el botón de inicio).
2. Despliega **Puertos (COM y LPT)**. Verás algo como `Silicon Labs CP210x ... (COM5)`. El puerto es `COM5`.
3. Si dudas, desconecta la placa y mira qué entrada desaparece.

### Puerto en macOS

```text
ls /dev/cu.*
```

Busca algo como `/dev/cu.usbserial-0001` o `/dev/cu.SLAB_USBtoUART`. Compara el resultado con la placa desconectada.

### Puerto en Linux

```text
ls /dev/ttyUSB* /dev/ttyACM*
```

Suele salir `/dev/ttyUSB0`. Para poder usar el puerto sin ser administrador, tu usuario debe estar en el grupo `dialout` (en algunas distribuciones, como Arch, se llama `uucp`):

```text
sudo usermod -aG dialout $USER
```

Después **cierra la sesión y vuelve a entrar** para que el cambio se aplique. Si sale `Permission denied`, es esto.

### En cualquier sistema

El propio arduino-cli lista los puertos (ver el siguiente apartado para el nombre del programa):

```text
arduino-cli --config-file tools/arduino-cli.yaml board list
```

## Compilar y cargar

> **Antes de cargar: tapón de armado quitado y generador de alta tensión desconectado.** Al cargar, la placa se reinicia y sus pines pasan por estados raros. Y el programa `firmware/tests/09_propulsor_banco` enciende el generador: solo se carga con el mentor presente.

`arduino-cli` está dentro del proyecto, así que no hace falta instalarlo en el sistema:

| Sistema | Programa |
|---|---|
| Windows | `tools\descargas\arduino-cli\arduino-cli.exe` |
| macOS y Linux | `tools/descargas/arduino-cli/arduino-cli` |

Los ejemplos usan el de macOS y Linux; en Windows, cambia el nombre del programa. La opción `--config-file tools/arduino-cli.yaml` hace que use las carpetas del proyecto (y no las de tu usuario). La placa es `esp32:esp32:esp32doit-devkit-v1`.

```text
# Compilar el programa de vuelo (la primera vez tarda varios minutos)
tools/descargas/arduino-cli/arduino-cli --config-file tools/arduino-cli.yaml compile --fqbn esp32:esp32:esp32doit-devkit-v1 firmware/cansat

# Cargarlo en la placa
tools/descargas/arduino-cli/arduino-cli --config-file tools/arduino-cli.yaml upload -p PUERTO --fqbn esp32:esp32:esp32doit-devkit-v1 firmware/cansat
```

Ejemplo en Windows con el puerto `COM5`:

```text
tools\descargas\arduino-cli\arduino-cli.exe --config-file tools/arduino-cli.yaml upload -p COM5 --fqbn esp32:esp32:esp32doit-devkit-v1 firmware/cansat
```

Los programas están en:

| Carpeta | Programa |
|---|---|
| `firmware/cansat` | Vuelo |
| `firmware/ground` | Receptor de la estación de tierra |
| `firmware/tests/01_i2c` ... `firmware/tests/09_propulsor_banco` | Pruebas, en el orden de [pruebas y seguridad](montaje-y-pruebas.md) |

Si la carga se queda en `Connecting...`, en muchas placas ESP32 ayuda mantener pulsado el botón `BOOT` mientras empieza la carga. Si el puerto no aparece, revisa el cable y el [driver](#driver-usb-de-la-placa).

## Monitor serie

Para ver lo que escribe la placa (115200 baudios):

```text
tools/descargas/arduino-cli/arduino-cli --config-file tools/arduino-cli.yaml monitor -p PUERTO -c baudrate=115200
```

Se sale con `Ctrl+C`. Los programas de prueba también aceptan órdenes escritas (por ejemplo `estado`); cada uno las explica al principio de su archivo `.ino`. Un solo programa puede usar el puerto a la vez: si la estación de tierra está abierta, el monitor no podrá conectarse.

## Estación de tierra en el portátil

El programa de Python de `ground-station/` se ejecuta con el Python de `.venv`. Primero, **sin placa y con datos simulados** (no son medidas):

```text
.venv\Scripts\python.exe ground-station/recepcion.py --simular
```

En macOS y Linux: `.venv/bin/python ground-station/recepcion.py --simular`.

Con el receptor de tierra conectado, cambia `--simular` por `--puerto COM5` (o `--puerto auto` para que lo busque).

## KiCad, solo si modificas el circuito

**KiCad no hace falta para montar ni para programar**, y `tools/preparar.py` no lo instala. Solo lo necesitas si vas a modificar los esquemas de `hardware/`.

1. Instala **KiCad 10** desde [kicad.org](https://www.kicad.org/download/) (la versión comprobada es la 10.0.9).
2. Desde la carpeta del proyecto, con el Python de `.venv`:

```text
.venv\Scripts\python.exe tools/kicad.py
```

En macOS y Linux: `.venv/bin/python tools/kicad.py`.

Pasa la comprobación eléctrica (ERC) de KiCad, compara las conexiones con `hardware/redes_previstas.json` y exporta los PDF. Con los esquemas actuales debe dar 0 errores y 0 avisos. Si KiCad está instalado, `tools/comprobar.py` también lo ejecuta.

`tools/kicad.py` busca KiCad en el PATH y en las carpetas habituales de Windows y macOS; esa búsqueda en Linux no se ha probado.

## Borrar todo o liberar espacio

**Borrar todo lo instalado** (el código y los documentos no se tocan): borra estas dos carpetas del proyecto.

- `.venv`
- `tools/descargas`

Las bibliotecas de Arduino de otros autores que `preparar.py` copió en `firmware/libraries/` (todas menos `CansatComun` y `CansatHardware`) también las puedes borrar, y volver a instalarlas con `preparar.py`. **No borres `CansatComun` ni `CansatHardware`: son nuestras.**

Windows (PowerShell):

```text
Remove-Item -Recurse -Force .venv, tools\descargas
```

macOS y Linux:

```text
rm -rf .venv tools/descargas
```

**Liberar 2,3 GB sin desinstalar nada:** `python tools/preparar.py --borrar-cache` borra los archivos descargados de la plataforma ESP32 una vez instalada, y deja lo instalado. En una instalación nueva, añade la opción desde el principio. En una instalación ya hecha, volver a ejecutarlo con esa opción no debería descargar nada otra vez (lo que ya está instalado se salta), pero ese caso no lo hemos probado.

## Si algo falla

| Síntoma | Qué mirar |
|---|---|
| `python` no se reconoce (Windows) | Reinstala Python marcando "Add python.exe to PATH", o prueba con `py` |
| `no existe .venv` o `no esta: ejecuta python tools/preparar.py` | Falta el paso de [preparar las herramientas](#preparar-las-herramientas) |
| `Hace falta Python 3.10 o mas nuevo` | Instala un Python más reciente |
| `La suma SHA-256 ... no coincide` | La descarga se ha corrompido o alguien la ha cambiado: no se instala. Vuelve a intentarlo y, si se repite, avisa |
| `comprobar.py` marca `FALLO` en la plataforma o una biblioteca | Ejecuta de nuevo `tools/preparar.py`: las versiones deben coincidir con `tools/versiones.json` |
| `comprobar.py` marca `FALLO` en enlaces internos | Un documento enlaza a un archivo que no existe: avisa a quien lo haya cambiado |
| `Permission denied` al cargar (Linux) | El grupo `dialout`, ver [más arriba](#puerto-en-linux) |
| La placa no aparece como puerto | Cable solo de carga, o falta el [driver](#driver-usb-de-la-placa) |
| Se agota el espacio en disco | La plataforma ESP32 ocupa unos 8 GB; mira [liberar espacio](#borrar-todo-o-liberar-espacio) |
