# ALTA TENSIÓN: 6.000-8.000 V

> **BORRADOR. No válido hasta que lo revise y firme el mentor.** Sin firma no se conecta el generador.

| **Quién** | **Mentor delante siempre**, desde que se enchufa el generador (conector J2). Máximo 3 alumnos: uno en el ordenador, uno en el tapón y uno que apunta. Nadie solo. **Nadie con marcapasos u otro implante electrónico en la sala.** |
|---|---|
| **No se enciende si…** | falta el mentor · falta la varilla · hay un cable o aislante dañado · la mesa está húmeda o hay alcohol, disolventes o metal suelto · no se puede ventilar · la entrada del generador marca 2 V o más con todo apagado · alguien tiene dudas |
| **ANTES** | 1. Puerta con el cartel «ALTA TENSIÓN – PRUEBA EN CURSO». Ventana abierta. Gafas puestas.<br>2. Tapón **fuera** y S1 apagado. Programa 09 ya cargado, **con el generador desenchufado (J2 separado)**.<br>3. El mentor revisa cables, hilo, separación y sujeción.<br>4. Pinza de la varilla a GND. Después, enchufar J2 (violeta con violeta) con S1 apagado, sin USB y sin tapón. Lo miran dos personas.<br>5. Encender S1, sin tapón. Conectar el USB solo para leer, sin cargar nada. Escribir **estado** y **cero**: menos de 2 V.<br>6. Todos a más de 30 cm. Manos fuera de la mesa.<br>7. El mentor dice «adelante». Se escribe **MENTOR PRESENTE**.<br>8. Poner el tapón: se enciende el LED rojo. |
| **DURANTE** | 9. Escribir **pulso N** (N segundos). Suenan tres pitidos y enciende.<br>10. LED rojo encendido = **nadie acerca nada**.<br>11. Para parar: cualquier tecla y Enter, o **quitar el tapón**. |
| **DESPUÉS** | 12. **Quitar el tapón.** Mirar que el LED rojo se apaga.<br>13. Esperar **30 segundos**.<br>14. Varilla: tocar el **anillo** y después el **hilo**. Dos veces cada uno.<br>15. Solo ahora se puede tocar.<br>16. Al terminar: S1 apagado, generador desenchufado (J2) y con su cinta roja, batería desconectada. Apuntarlo. |
| **SI ALGO VA MAL** | **Chispas, humo u olor raro:** tapón fuera, S1 apagado y alejarse. No tocar hasta que el mentor lo revise y lo descargue.<br>**Calambre:** cortar primero, no tocar a la persona mientras siga en contacto. Se acaba la sesión. Avisar al mentor; si se encuentra mal, **112**.<br>**Batería caliente o hinchada:** no tocarla con las manos. Alejarse; el mentor la lleva a un recipiente con arena. |

> Revisado por el mentor. Nombre: ____________________ Fecha: ___ / ___ / ______<br>Cambios que pide: ____________________________________________<br><br>Firma: ______________________________

# Por qué hacemos cada cosa

Newton_CanSat, IES Isaac Newton (Madrid). Borrador del 23 de diciembre de 2026, sin revisar ni firmar. Resume la [guía de pruebas y seguridad](https://github.com/ricardomodelarte-prog/CanSat/blob/master/docs/montaje-y-pruebas.md). Los valores son de diseño: **no hay ninguno medido**.

## Qué peligro hay

El hilo está a unos −6.000 a −8.000 V y el anillo, a masa (0 V). La corriente prevista es de unos 20 a 40 µA (calculado): P = V·I = 7.000 · 0,000040 = 0,28 W como mucho. Es poca potencia, pero el generador puede dar más si algo lo toca. Un calambre hace dar un salto, tirar cosas o caerse. Una chispa puede encender vapores de alcohol. Por eso las reglas no se negocian.

## Qué hace cada protección

| **Medida** | **Por qué** |
|---|---|
| Tapón de armado | Corta la alimentación del generador aunque el programa se cuelgue. Lo pone y lo quita una sola persona. |
| MENTOR PRESENTE | Desbloquea el programa durante 15 min. Es un recordatorio, no una protección: **no sustituye al mentor**. |
| 30 segundos | Al apagar queda carga guardada, que se va por el divisor de 2 GΩ. Si hay unos 500 pF (supuesto), τ = R·C = 2·10⁹ · 500·10⁻¹² = 1 s; en 30 s queda muy poco. Como la capacidad no está medida, **hace falta también la varilla**. |
| Varilla de descarga | Punta metálica, mango aislante de 20 cm o más y tres resistencias de 330 kΩ en serie: 990 kΩ. Con 8.000 V, I = V/R = 8.000/990.000 = 8 mA como máximo y solo un instante. Así no salta una chispa fuerte ni se rompe el hilo de 0,05 mm. |
| 30 cm y manos fuera | En aire seco, 8 kV saltan unos pocos milímetros, y bastante más si hay puntas. 30 cm dejan mucho margen y evitan gestos sin querer. |
| Mesa seca y aislante | El agua y el metal suelto dan otro camino a la corriente. |

## Ozono y ventilación

El efecto corona convierte parte del oxígeno en ozono (O₃), que irrita los ojos y la garganta. No hemos medido cuánto. El [límite laboral en España](https://www.insst.es/documentacion/material-normativo/limites-de-exposicion-profesional-lep/ozono-trabajo-ligero) es muy bajo: de 0,05 a 0,1 partes por millón, según el esfuerzo. Abrid una ventana antes de empezar y haced pulsos cortos. Si huele fuerte, como a tormenta o a fotocopiadora, o pica la garganta, parad, salid y ventilad. Si la corriente de aire molesta a la balanza, se protege la balanza con una caja: **no se cierra la ventana**. Dentro de la campana de vacío, abridla despacio y en un sitio ventilado.

## Prohibido siempre

Tocar o ajustar con el tapón puesto. Abrir el generador. Puentear el tapón, los transistores o las protecciones. Cargar programas con el tapón puesto o el generador conectado. Dejar el montaje encendido sin vigilancia.

## En vuelo

El propulsor no se enciende en vuelo sin **permiso escrito de la organización**. [PENDIENTE: no se ha pedido ni recibido, que sepamos.] Sin ese permiso, el CanSat vuela sin tapón y con el generador desenchufado (J2 separado).

## Lo que tiene que decidir el mentor

- [PENDIENTE] Sala, ventilación y normas propias del instituto.
- [PENDIENTE] Quién atiende un accidente y dónde está el botiquín.
- [PENDIENTE] Si 30 s y 30 cm le parecen suficientes.
- [PENDIENTE] Autorización de las familias, si el centro la exige.
