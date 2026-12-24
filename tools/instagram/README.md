# Piezas de Instagram

Programas para hacer cada semana los reels, carruseles e historias del equipo con el mismo estilo. Aquí solo hay código y guiones. **Las fotos, los vídeos y los audios están en `privado-instagram/`, que git ignora, y no se suben al repositorio.**

## Preparar el ordenador (una vez)

Hace falta Google Chrome (o Edge).

```
echo privado-instagram/ >> .git/info/exclude
python -m venv .venv          (si ya la creó tools/preparar.py, no hace falta)
.venv/Scripts/python -m pip install numpy pillow pillow-heif imageio-ffmpeg faster-whisper
.venv/Scripts/python tools/instagram/preparar.py
```

`preparar.py` descarga la letra Archivo (licencia OFL 1.1) y three.js (licencia MIT), y crea una versión ligera del modelo 3D de `mecanica/render`. En los ejemplos siguientes, `python` es el de `.venv` (en macOS y Linux, `.venv/bin/python`). No crees el entorno dentro de `privado-instagram/`: `tools/comprobar.py` leería los documentos de las bibliotecas y daría enlaces rotos.

El modelo de voz (unos 460 MB) se descarga la primera vez que se usa `voz.py`.

Las fotos nuevas se dejan en `privado-instagram/fotos/original` y se preparan con `python tools/instagram/fotos.py`, que las pasa a JPG y les quita los metadatos.

## Cada semana

1. **Guion.** Copia un archivo de `guiones/` y escribe una frase por escena. Un reel de 15 a 25 s son entre 35 y 58 palabras (2,5 por segundo).
2. **Dibujo.** Copia una pieza de `piezas/` y cambia sus escenas. Cada escena recibe `u` (segundos desde que empieza) y `d` (lo que dura). Usa `u / d` para lo que deba acompañar a la voz.
3. **Revisar.** `python tools/instagram/exportar.py reel-3-nombre --hoja` crea una hoja con los fotogramas clave en `privado-instagram/tmp`. En azul se ve lo que tapa la interfaz de Instagram. El programa avisa si un texto se sale del margen.
4. **Vídeo provisional.** `python tools/instagram/exportar.py reel-3-nombre`. Lleva subtítulos y no lleva voz.
   Si el reel se publica **sin voz**: `python tools/instagram/exportar.py reel-3-nombre --solo-subtitulos` exporta `reel-3-nombre-final.mp4` y su `.srt`, y aquí termina (sin paso 5).
   Cada subtítulo se ve al menos 1,5 s y a 15 letras por segundo como mucho; para dar más aire a una escena, añádele `"extra_sin_voz": 0.5` en el guion.
   También sale la portada (`…-portada.jpg`): el primer fotograma, o el segundo que diga `"portada"` en el guion. La lata y el paracaídas planos están en `figuras.js`.
5. **Voz.** `python tools/instagram/voz.py reel-3-nombre toma1.m4a toma2.m4a toma3.m4a`. Elige la mejor toma, ajusta cada escena y cada subtítulo a la voz, iguala el volumen y exporta `reel-3-nombre-final.mp4`. Lee las líneas que empiezan por `REVISAR`: dicen en qué palabras la voz no coincide con el guion.
6. **Imágenes.** `python tools/instagram/exportar.py carrusel-1-newton` (también las historias).

Hay dos modelos 3D. `modelo-pcb.js` es el **diseño actual** (PCB v1.2 y conector J2, de `mecanica/render/v4-pcb`): lo usa el reel 2 y es el que deben usar las piezas nuevas. `modelo.js` es el primer diseño, el que no cabía: lo usan los reels 1 y 3, el carrusel y la historia.

Si cambia el diseño del CanSat, repite la escena de `mecanica/render/v4-pcb`, ejecuta `python tools/instagram/preparar.py --modelo-pcb` y vuelve a exportar. No hay que tocar las piezas, salvo la masa, que está escrita en `piezas/reel-2-lata.js`.

## Estilo

| Color | Valor | De dónde sale |
|---|---|---|
| Rojo | `#C90118` | Manzana del logo del IES Isaac Newton |
| Verde | `#5A8054` | Hoja del logo |
| Marrón | `#823B2C` | Tronco del logo |
| Negro y blanco | `#140A08`, `#FFFFFF` | Letras y fondo del logo. El negro lleva un punto de marrón |
| Verde claro y verde oscuro | `#A9D39F`, `#3F5F3A` | La hoja aclarada y oscurecida para que se lea bien |

Los tres primeros se midieron el 23-12-2026 en el logo del PDF [«Admisión visual para coles 26-27»](https://site.educa.madrid.org/ies.newton.madrid/wp-content/uploads/ies.newton.madrid/2026/03/Admision-VISUAL-para-coles-26.27.pdf), de la web oficial del centro. El logo no se usa en las piezas: para ponerlo hace falta permiso del instituto.

- Un color plano por escena, un solo objeto y un titular grande.
- Las cosas caen por su peso. Lo único que se mueve solo es el aire cargado, siempre en verde claro.
- Las fotos van a dos tintas.

## Reglas

- **Ninguna cara reconocible**, tampoco al fondo, en reflejos o en pantallas. Amplía cada foto antes de usarla. En las pantallas tampoco deben leerse nombres.
- Quita los metadatos de las fotos antes de usarlas (la ubicación va dentro). Las piezas que exporta este programa ya salen sin ellos.
- Nada de resultados que no existan. Cada cifra propia dice si está calculada o medida.
- La alta tensión nunca se enseña como algo para probar en casa.
- Sin música en el archivo. Si se añade, se elige en Instagram.
