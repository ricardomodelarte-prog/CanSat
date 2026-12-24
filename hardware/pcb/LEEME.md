# Las dos PCB del CanSat

> **⛔ NO PEDIR la v1.0.** Hay huellas que no coinciden con los módulos reales. Si se fabrica, los módulos no se pueden montar.

Aviso del 24 de diciembre de 2026. Lo que está mal en la v1.0:

- **U2 y U3 (elevadores Pololu).** Las tres patillas están en el lado corto del módulo, no en el largo, y su orden sale al revés: VIN y VOUT quedan cruzados.
- **U5 (radio Ra-02 con adaptador).** El adaptador que se iba a comprar tiene dos filas de 8 patillas. La huella solo tiene una.

Se están revisando **todas** las huellas y se prepara la **v1.1**. Los archivos de fabricación de la v1.0 se llaman ahora `NO-PEDIR_…` y se quitarán cuando exista la v1.1.

El informe está en [`solucion-pcb.md`](../../mecanica/render/informe/solucion-pcb.md).
