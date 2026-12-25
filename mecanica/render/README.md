# Imágenes 3D del CanSat completo

Las 14 piezas impresas, los componentes comprados, los 49 cables de la [tabla de cables de entonces](datos-14-piezas/tabla-de-cables.csv) y los 61 puentes de las placas de [`cableado.csv`](datos-14-piezas/cableado.csv), dibujados a su tamaño. Sirven para ver el montaje y para encontrar lo que no cabe **antes** de imprimir y soldar.

> **Enseñan el diseño actual, con sus fallos.** Lo que en las imágenes atraviesa la pared o choca no es un error del dibujo: no cabe. La lista está en [informe/comprobacion.md](informe/comprobacion.md) y una colocación que evita los choques, en [informe/propuesta.md](informe/propuesta.md).

## Imágenes (4K)

| Imagen | Qué enseña |
|---|---|
| [01-exterior](imagenes/01-exterior.png) | El CanSat montado, con la antena y el enganche |
| [02-interior-transparente](imagenes/02-interior-transparente.png) | Interior con el cuerpo transparente |
| [02b-corte](imagenes/02b-corte.png) | Corte del cuerpo |
| [02c-interior-alta-tension](imagenes/02c-interior-alta-tension.png) | El lado de la caja de alta tensión |
| [03-despiece](imagenes/03-despiece.png) | Todas las piezas separadas y con su nombre |
| [04-electronica-placa-B](imagenes/04-electronica-placa-B.png) | Electrónica y cables, sin el cuerpo: placa B |
| [04b-electronica-placa-A](imagenes/04b-electronica-placa-A.png) | Electrónica y cables, sin el cuerpo: placa A |
| [04c-placas-cara-de-soldadura](imagenes/04c-placas-cara-de-soldadura.png) | Los puentes, en la cara de soldadura |
| [05-propulsor](imagenes/05-propulsor.png) | El hilo, el anillo y sus soportes |

## Repetirlo cuando cambie una medida

```
python mecanica/render/hacer.py
```

Hace la geometría, los cables, la comprobación, las 9 imágenes y `cansat.blend`. Para ir más rápido:

- `--prueba`: imágenes pequeñas en `salida/pruebas/`.
- `--vistas 1,3`: solo esas (1, 2, 2b, 2c, 3, 4, 4b, 4c, 5).
- `--sin-trazar`: usa los cables ya calculados, si no han cambiado las medidas.
- `--solo-comprobar`: sin imágenes.

Hace falta [Blender](https://www.blender.org/) 5.3 (`winget install BlenderFoundation.Blender`). Los paquetes de Python se instalan solos en `%LOCALAPPDATA%\cansat-venv`. Enchufad el portátil antes: con la tarjeta gráfica limitada para ahorrar energía, cada imagen en 4K tardó unos 8 minutos.

## El vídeo de la presentación

[`documentos/video-cansat.mp4`](../../documentos/video-cansat.mp4): 60 segundos, sin sonido, para que alguien del equipo hable encima. Sale de la escena de `v4-pcb`, la del diseño actual, no de la de las imágenes de arriba.

```
python mecanica/render/video/hacer_video.py --borrador
python mecanica/render/video/hacer_video.py
```

Se puede parar y seguir: los fotogramas hechos se guardan en `video/salida/`, que git ignora. Los tiempos, los rótulos y la cámara están en [`guion_video.py`](video/guion_video.py). Si cambias cómo se mueve una pieza, ejecuta `comprobar_video.py`: avisa si alguna atraviesa a otra.

## De dónde sale cada dato

| Dato | Archivo |
|---|---|
| Forma de las piezas impresas | [`cansat_piezas.fs`](../cansat_piezas.fs) (se leen sus parámetros) |
| Nombres y volúmenes de referencia | [README de mecánica](../README.md) |
| Medidas de los componentes | [`medidas-componentes.csv`](datos-14-piezas/medidas-componentes.csv); lo que falta ahí, en [`medidas.csv`](medidas.csv) |
| Sitio de cada pieza en las placas | [Copia del Apéndice A antiguo](datos-14-piezas/apendice-a.md) |
| Cables y puentes | [`tabla-de-cables.csv`](datos-14-piezas/tabla-de-cables.csv) y [`cableado.csv`](datos-14-piezas/cableado.csv) |

Los programas: `piezas.py` (impresas), `componentes.py` (compradas), `cables.py` (recorrido de los cables), `escena.py` (lo junta), `comprobar.py`, `render.py` y `vistas.py` (Blender), `rotular.py` (rótulos) y `propuesta.py` (recolocación). Si cambia la **forma** de una pieza en el `.fs`, y no solo un número, hay que cambiarla también en `piezas.py`; la comprobación de volúmenes avisa.

## Qué es supuesto

- **Placas a ±15 mm y de 54,8 mm de ancho:** provisional, hasta que se decida. Son `separacionPlacas` y `anchoPlaca` en `medidas.csv`. El `.fs` trae 57 mm de ancho.
- **Medidas marcadas «supuesto»** en `medidas.csv` y en `medidas-componentes.csv`: hay que medir las piezas reales. Las más importantes: 1 mm de soldadura por detrás de las placas, 2,5 mm de separador de pines bajo los módulos y los diámetros de los cables.
- **Recorrido de los cables:** lo calcula el programa. El diseño no deja paso entre las placas y la caja, así que algunos cables cruzan las placas por agujeros libres **ensanchados**. Es una propuesta.
- **R30-R35 y el cable de alta tensión (W44):** no tienen sitio en la caja actual. Se dibujan donde está la tapa de la caja, y W44 atravesando la pared.
- **Detalles de los módulos** (chips, letras, botones): aproximados. Todos los modelos son nuestros; no hay modelos ni texturas de terceros.
- **Unión del hilo con W44:** está sin decidir; se dibuja un casquillo de latón.
