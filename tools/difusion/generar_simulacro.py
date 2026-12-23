# -*- coding: utf-8 -*-
"""Genera documentos/simulacro-jurado.md a partir de simulacro_datos.py.

Uso: python -I tools/difusion/generar_simulacro.py
El archivo tiene tres partes: preguntas (para practicar), rubrica y respuestas (separadas, al final).
"""
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent
sys.path.insert(0, str(AQUI))
import simulacro_datos as D  # noqa: E402


def tema(b):
    return f"({b}) {D.BLOQUES[b][0]}"


def partes():
    out = [("Preguntas comunes: las 15 que todos deben saber", "Las contesta cualquiera del equipo, sin ayuda.", D.COMUNES)]
    for nombre, rol, lista in D.MIEMBROS:
        out.append((f"{nombre}: {rol}", f"{len(lista)} preguntas sobre su parte.", lista))
    return out


def generar():
    L = []
    a = L.append
    todas = [q for _, _, lista in partes() for q in lista]
    a("# CanSat: simulacro de jurado")
    a("")
    a("Equipo Newton_CanSat · IES Isaac Newton (Madrid) · CanSat Spain 2026-2027 · Borrador del 23 de diciembre de 2026, para revisar por Jaime y el equipo.")
    a("")
    a("## Cómo usarlo")
    a("")
    a("1. Hacedlo en parejas: uno pregunta y el otro responde **sin mirar nada**. El que pregunta lee las respuestas solo de la **Parte 3**; quien practica solo ve la Parte 1.")
    a("2. Dos minutos por pregunta. Contestad con vuestras palabras, con números y unidades, y explicando **por qué**.")
    a("3. Puntuad cada respuesta de 0 a 3 con la rúbrica de la Parte 2 y sumad por bloques.")
    a("4. Las preguntas marcadas **DIFÍCIL** son las que más cuesta contestar con honestidad. Practicadlas más.")
    a("5. Si la respuesta lleva **[PENDIENTE: …]**, hoy no hay dato: no lo inventéis. Cuando lo tengáis, actualizad el documento.")
    a("")
    a("**Qué sabemos hoy (23-12-2026):** no hay nada comprado, montado ni ensayado. Todo lo que ponga *est.* es una estimación, no una medida. "
      "Si el PDR y la especificación no coinciden, manda la especificación (versión 3, aprobada el 17-12-2026).")
    a("")
    a("**Bloques de la evaluación** (bases oficiales, apartado 8.2). Cada pregunta lleva su letra:")
    a("")
    a("| Letra | Bloque | Peso |")
    a("|---|---|---:|")
    for b, (n, w) in D.BLOQUES.items():
        a(f"| {b} | {n} | {w} % |")
    a("")
    a("---")
    a("")
    a("# Parte 1. Preguntas (sin respuestas)")
    a("")
    for tit, sub, lista in partes():
        a(f"## {tit}")
        a("")
        a(f"*{sub}*")
        a("")
        for qid, b, q, *_ in lista:
            a(f"**{qid}** · {tema(b)}")
            a("")
            a(q)
            a("")
    a("---")
    a("")
    a("# Parte 2. Rúbrica y hoja de puntuación")
    a("")
    a("Los pesos son los de las bases (apartado 8.2). Los niveles de abajo son nuestros, para practicar: el jurado no publica una escala. "
      "Se basan en lo que dicen las bases que valoran en cada bloque.")
    a("")
    a("## Puntuación de cada respuesta (0 a 3)")
    a("")
    a("| Puntos | Qué se ha visto |")
    a("|---:|---|")
    a("| 0 | No sabe, se equivoca o inventa un dato |")
    a("| 1 | Idea correcta pero sin el porqué, sin números o sin unidades |")
    a("| 2 | Correcta, con el porqué, con números y unidades, y distinguiendo lo medido de lo estimado |")
    a("| 3 | Además dice la limitación o la incertidumbre y lo conecta con otra parte del proyecto |")
    a("")
    a("## Qué mira el jurado en cada bloque")
    a("")
    a("| Bloque y peso | Qué valoran las bases | Cómo se nota en una respuesta |")
    a("|---|---|---|")
    a("| **A. Logros técnicos (35 %)** | Calidad técnica, diseño e integración, hardware, software, comunicaciones y recuperación; proceso de diseño, construcción y pruebas; identificar y resolver problemas. Si algo falla, analizar las causas y proponer mejoras | Explica una decisión técnica y su alternativa descartada. Dice qué se ha probado y qué no. Reconoce fallos y su solución |")
    a("| **B. Valor científico (30 %)** | Claridad de objetivos y preguntas (sobre todo la misión secundaria), adecuación de sensores y procedimientos, calidad de los datos, procesarlos e interpretarlos, conocer los límites del experimento | Enuncia la hipótesis con números. Explica cómo separa el efecto del ruido. Dice qué limita la conclusión |")
    a("| **C. Competencias profesionales (25 %)** | Planificación, reparto de tareas, gestión del tiempo y los recursos, documentación y defensa; terminología y unidades correctas; participación activa y equilibrada; trabajo hecho por el alumnado | Habla con unidades. Explica lo que ha hecho con sus manos. Responde sin que nadie conteste por él o ella |")
    a("| **D. Difusión y financiación (10 %)** | Calidad y alcance de las acciones de comunicación; iniciativa, planificación y estrategia para conseguir recursos. El dinero no puntúa por sí mismo | Enseña datos con fecha (alcance, asistentes). Explica la estrategia, no solo el resultado |")
    a("")
    a("## Hoja de puntuación")
    a("")
    a("Cada ronda: anotad la nota (0-3) de cada pregunta y calculad por bloque: **nota del bloque = suma de puntos ÷ (3 × nº de preguntas del bloque) × 10**. "
      "Después: **nota final = 0,35·A + 0,30·B + 0,25·C + 0,10·D** (sobre 10).")
    a("")
    cuenta = {b: sum(1 for q in todas if q[1] == b) for b in D.BLOQUES}
    a("| Bloque | Preguntas en este documento | Peso | Suma de puntos | Nota del bloque (0-10) | Aportación |")
    a("|---|---:|---:|---:|---:|---:|")
    for b, (n, w) in D.BLOQUES.items():
        a(f"| {b}. {n} | {cuenta[b]} | {w} % |  |  |  |")
    a("| **Total** | " + str(sum(cuenta.values())) + " | 100 % | | | **Nota final: ____ / 10** |")
    a("")
    a("En una ronda normal no se hacen todas las preguntas; usad solo las que preguntéis y contad las de cada bloque. "
      "Fijaos también en cosas que no puntúan una a una: que respondan los alumnos y no el mentor, que no se contradigan entre ellos y que digan «no lo sabemos todavía» cuando es verdad.")
    a("")
    a("---")
    a("")
    a("# Parte 3. Respuestas (no mirar antes de practicar)")
    a("")
    a("Para cada pregunta: la respuesta ideal, el error más frecuente y dónde repasarlo.")
    a("")
    for tit, sub, lista in partes():
        a(f"## Respuestas: {tit}")
        a("")
        for qid, b, q, ans, err, rep in lista:
            a(f"**{qid}** · {tema(b)}")
            a("")
            a(f"*{q}*")
            a("")
            a(f"- **Respuesta ideal:** {ans}")
            a(f"- **Error frecuente:** {err}")
            a(f"- **Repasa:** {rep}")
            a("")
    a("---")
    a("")
    a("## Cosas que habrá que actualizar cuando haya datos")
    a("")
    a("- Todas las marcas **[PENDIENTE: …]** de las respuestas.")
    a("- COM-12 («qué ha fallado») debe ser la lista real de fallos de las pruebas, con causa y solución.")
    a("- Las cifras de presupuesto (COM-11, PAB-4, PAB-5, JAI-3) cambian cuando se actualice `hardware/lista-de-compra.md`.")
    a("- La guía de componentes y la lista de tareas aún dicen «1.013-860 hPa» para la campana de vacío; la especificación dice de 930-950 hPa a unos 800 hPa y manda la especificación.")
    a("")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    destino = RAIZ / "documentos" / "simulacro-jurado.md"
    destino.write_text(generar(), encoding="utf-8", newline="\n")
    n = sum(len(l) for _, _, l in partes())
    print(f"{destino} escrito: {n} preguntas")
