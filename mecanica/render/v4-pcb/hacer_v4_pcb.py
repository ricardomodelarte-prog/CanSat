"""Repite todas las comprobaciones de la v4 con las dos PCB. Lo que no depende entre sí va a la vez.

    python hacer_v4_pcb.py               comprobaciones e imágenes
    python hacer_v4_pcb.py --prueba      igual, con imágenes pequeñas en salida/pruebas/
    python hacer_v4_pcb.py --solo-comprobar   sin imágenes (unos 6 minutos)
    python hacer_v4_pcb.py --v4          la v4 perforada SIN cambios, para ver que sigue saliendo lo mismo (escribe en salida/control-v4/)

Antes hay que hacer las placas: python ../../../hardware/pcb/programas/hacer_pcb.py
Se usa el mismo Python que en ../v4/hacer_v4.py. Termina con error si falla cualquier comprobación.
"""
import subprocess
import sys

import variante
import hacer_v4 as h

h.AQUI = variante.AQUI
V = ["--v4"] if variante.CONTROL else []
v = lambda *o: ["variante.py", *V, *o]


def main():
    mal = h.tanda("Cables", v("rutas_v4", "9"), hilos=8)
    otra = [] if V else [["iguales.py"], ["grosores.py"]]
    mal += h.tanda("Choques, redes y curvas", v("comprobar_v4", "choques"), v("resistencia_v4"), v("aire_v4"), *otra)
    mal += h.tanda("Alta tensión, holguras y montaje", v("comprobar_v4", "tension"), v("comprobar_v4", "holguras"), v("montaje_v4"), hilos=4)
    mal += h.tanda("Fallos a propósito, masa y tensiones a 20 g", v("comprobar_v4", "sabotaje"), v("montaje_v4", "sabotaje"), v("masa_v4"), v("elementos_v4"), hilos=4)
    if V:
        mal += h.tanda("¿Sale lo mismo que en la v4 publicada?", ["control.py"])
    elif "--solo-comprobar" not in sys.argv:
        mal += h.tanda("Escena", v("escena_v4"))
        a = ["--escala", "25", "--muestras", "24"] if "--prueba" in sys.argv else ["--escala", "100", "--muestras", "64"]
        for f in (variante.SALIDA / "crudas").glob("*.*"):           # intermedias: las crea render_pcb.py
            f.unlink()
        r = subprocess.run([h.blender(), "-b", "--factory-startup", "--python-exit-code", "3", "-P", "render_pcb.py", "--", *a], cwd=variante.AQUI, capture_output=True, text=True, encoding="utf-8", errors="replace")
        print("\n".join(x for x in r.stdout.splitlines() if x.startswith(("HECHA", "AVISO"))))
        mal += [] if r.returncode == 0 else ["render_pcb.py"]
        mal += h.tanda("Rótulos", v("rotular_v4"))
    print("\nTODO BIEN" if not mal else "\nHA FALLADO: " + "; ".join(mal))
    sys.exit(bool(mal))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
