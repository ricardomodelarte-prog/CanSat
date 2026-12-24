# Las dos PCB del CanSat (v1.2, de 1,0 mm)

> **✅ Buena: la v1.2, de 1,0 mm de grosor. ⛔ NO PIDAS la v1.0 ni la v1.1.** Sus zip empiezan por `NO-PEDIR` y se guardan solo como prueba. La v1.0 tiene mal las huellas de U2, U3, U4 y U5. La v1.1 es igual que la v1.2, pero de 1,6 mm: no entra en la ranura del núcleo.
>
> **El grosor se elige a mano en el pedido.** La web de JLCPCB trae marcado 1,6 mm: hay que poner **1.0mm** en los dos diseños. Por eso las placas llevan escrito «v1.2 1.0 mm».
>
> **Antes de pedir hay que medir las piezas** y hacer la prueba de papel.

El informe completo está en [`solucion-pcb.md`](../../mecanica/render/informe/solucion-pcb.md): qué estaba mal, qué ha cambiado, [qué hay que medir](../../mecanica/render/informe/solucion-pcb.md#9-qué-hay-que-medir-antes-de-pedir) y [cómo se hace el pedido](../../mecanica/render/informe/solucion-pcb.md#10-cómo-hacer-el-pedido).

| Archivo | Qué es |
|---|---|
| [`cansat_A.pdf`](cansat_A.pdf) y [`cansat_B.pdf`](cansat_B.pdf) | Las dos caras y el plano de montaje de cada placa, a escala 3:1 |
| [`cansat_pcb.pdf`](cansat_pcb.pdf) | El esquema |
| `cansat_A.kicad_pcb` y `cansat_B.kicad_pcb` | Las placas, para abrirlas con KiCad 10 |
| [`fabricacion/`](fabricacion/) | Un zip por placa, con gerbers y taladros: [`cansat_A_v1.2.zip`](fabricacion/cansat_A_v1.2.zip) y [`cansat_B_v1.2.zip`](fabricacion/cansat_B_v1.2.zip) |
| [`datos-reales.csv`](datos-reales.csv) y [`datos-reales-patillas.csv`](datos-reales-patillas.csv) | Las medidas de las piezas **reales**, con la fuente de cada una |
| [`comprobacion-pcb.csv`](comprobacion-pcb.csv) y [`comprobacion-esquema.csv`](comprobacion-esquema.csv) | Los resultados de las comprobaciones |
| [`anchos-de-pista.csv`](anchos-de-pista.csv) | La corriente y el ancho de cada red |
| `cansat_pcb.pretty/` | Las huellas |
| `programas/` | Los programas que lo hacen y lo comprueban todo |

## Si al medir una pieza sale otra medida

1. Cambia el dato en `datos-reales.csv` o en `datos-reales-patillas.csv`. **No toques primero el diseño.**
2. Ejecuta `python hardware/pcb/programas/comparar_modulos.py`. Si la huella no coincide con la pieza, dice cuál y por cuánto.
3. Corrige la pieza en `mecanica/render/v4/componentes_v4.py`.
4. Repite `hacer_pcb.py` y `mecanica/render/v4-pcb/hacer_v4_pcb.py`. Los dos tienen que acabar bien.

**¿Por qué en ese orden?** En la v1.0, la huella y su comprobación salían de la misma medida. Estaba mal en los dos sitios y nadie lo vio. Ahora la pieza real y el diseño van en archivos distintos, y el programa los compara.
