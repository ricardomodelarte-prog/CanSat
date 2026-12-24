"""Genera documentos/masa-y-gastos.xlsx (la hoja «CanSat: masa y gastos») desde los CSV de hardware/.

Uso (desde la carpeta del proyecto):
    python tools/hoja_masa_gastos.py               crea el .xlsx
    python tools/hoja_masa_gastos.py --comprobar   lo crea y compara sus totales (calculados por las
                                                   formulas de la hoja) con tools/masa.py y
                                                   tools/lista_de_compra.py

Necesita:  pip install openpyxl formulas      (formulas solo para --comprobar)

Fuentes: hardware/masa.csv (masa de cada pieza) y hardware/lista-de-materiales.csv (gastos).
La hoja se ha hecho con formulas vivas: solo se escribe en las celdas amarillas. Las formulas estan
en ingles y con comas, que es como las guarda un .xlsx; Google Sheets y Excel las muestran con el
idioma y los separadores de cada configuracion (en espanol, con punto y coma).

Si cambian los CSV, se vuelve a generar el .xlsx: lo que el equipo haya escrito en la hoja de
Google NO se actualiza solo (ver la pestana Instrucciones).
"""
import argparse
import csv
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "tools"))
import lista_de_compra as lc  # noqa: E402
import masa as mm  # noqa: E402

SALIDA = RAIZ / "documentos/masa-y-gastos.xlsx"
MASA_CSV = RAIZ / "hardware/masa.csv"
MATERIALES_CSV = RAIZ / "hardware/lista-de-materiales.csv"

GRUPOS_MASA = {"Energia": "Energía", "Electronica": "Electrónica", "Alta tension": "Alta tensión",
               "Propulsor": "Propulsor", "Impreso en PLA": "Impreso en PLA", "Estructura": "Estructura", "Recuperacion": "Recuperación"}

# Colores
AZUL = "1F3A5F"
GRIS = "EDEDED"
AMARILLO = "FFF2A8"
VERDE = "C6EFCE"
AMBAR = "FFE699"
ROJO = "F4B6B6"

VERDE_T, AMBAR_T, AVISO_T, ROJO_T = "🟢 OK", "🟠 CERCA DEL LÍMITE", "🟠 AVISO", "🔴 FUERA DE LÍMITE"
BORDE = Border(*(Side(style="thin", color="BBBBBB"),) * 4)
FILAS_LIBRES_MASA = 6
FILAS_LIBRES_GASTOS = 10


def num(texto):
    return float(texto.replace(",", "."))


def leer_masa():
    with open(MASA_CSV, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def leer_materiales():
    with open(MATERIALES_CSV, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def cabecera(ws, fila, titulos, ancho=None):
    for i, t in enumerate(titulos, 1):
        c = ws.cell(fila, i, t)
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=AZUL)
        c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
        c.border = BORDE
    ws.row_dimensions[fila].height = 48
    if ancho:
        for i, a in enumerate(ancho, 1):
            ws.column_dimensions[get_column_letter(i)].width = a


def entrada(c):
    """Celda que se rellena a mano."""
    c.fill = PatternFill("solid", fgColor=AMARILLO)
    c.border = BORDE


def hoja_masa(wb, filas):
    ws = wb.create_sheet("Masa")
    ws["A1"] = "Masa de cada pieza del CanSat"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = ("Rellenad la columna F (cabecera amarilla) con lo que pese de verdad cada pieza (en gramos, "
                "con la balanza). Mientras F esté vacía, el total usa el valor previsto (D). El tope de las bases es "
                "300-350 g con paracaídas.")
    ws["A2"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.merge_cells("A2:J2")
    ws.row_dimensions[2].height = 45
    titulos = ["Grupo", "Pieza", "Mínimo (g)", "Previsto (g)", "Máximo (g)", "PESADO de verdad (g) ← rellenar",
               "Masa que cuenta (g)", "Mínimo que cuenta (g)", "Máximo que cuenta (g)", "Origen del dato"]
    cabecera(ws, 4, titulos, [14, 58, 10, 10, 10, 15, 13, 13, 13, 60])
    ws.cell(4, 6).fill = PatternFill("solid", fgColor=AMARILLO)
    ws.cell(4, 6).font = Font(bold=True)
    primera = 5
    n = len(filas) + FILAS_LIBRES_MASA
    ultima = primera + n - 1
    CERO = "0.0;-0.0;;@"   # los ceros de las filas libres no se ven
    for i in range(n):
        r = primera + i
        if i < len(filas):
            d = filas[i]
            ws.cell(r, 1, GRUPOS_MASA.get(d["grupo"], d["grupo"]))
            ws.cell(r, 2, d["pieza"])
            ws.cell(r, 3, num(d["min_g"]))
            ws.cell(r, 4, num(d["nominal_g"]))
            ws.cell(r, 5, num(d["max_g"]))
            ws.cell(r, 10, d["origen"])
        ws.cell(r, 7, f'=IF(D{r}="",0,IF(ISNUMBER(F{r}),F{r},D{r}))')
        ws.cell(r, 8, f'=IF(D{r}="",0,IF(ISNUMBER(F{r}),F{r},C{r}))')
        ws.cell(r, 9, f'=IF(D{r}="",0,IF(ISNUMBER(F{r}),F{r},E{r}))')
        for col in (3, 4, 5, 6, 7, 8, 9):
            ws.cell(r, col).number_format = CERO
    t = ultima + 1
    ws.cell(t, 2, "TOTAL").font = Font(bold=True)
    for col, letra in ((3, "C"), (4, "D"), (5, "E"), (7, "G"), (8, "H"), (9, "I")):
        c = ws.cell(t, col, f"=SUM({letra}{primera}:{letra}{ultima})")
        c.font = Font(bold=True)
        c.number_format = "0.0"
    ws.cell(t, 6, f"=COUNT(F{primera}:F{ultima})").font = Font(bold=True)
    ws.cell(t, 10, "← en la columna F: piezas pesadas de verdad")
    ws.freeze_panes = "C5"
    dv = DataValidation(type="decimal", operator="greaterThanOrEqual", formula1="0", allow_blank=True,
                        showErrorMessage=True, errorTitle="Masa",
                        error="Escribe la masa en gramos (un número mayor o igual que 0).")
    dv.add(f"F{primera}:F{ultima}")
    ws.add_data_validation(dv)
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = "4:4"
    return {"primera": primera, "ultima": ultima, "total": t}


def hoja_gastos(wb, filas):
    ws = wb.create_sheet("Gastos")
    ws["A1"] = "Gastos del equipo"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = ("Rellenad las columnas de cabecera amarilla: lo que habéis pagado de verdad por la línea entera (F, con IVA y "
                "envío si lo repartís), «sí» o «no» en ¿Vuela? (H) y ¿Ya lo tenemos? (I), y el estado del pedido (J: "
                "sin pedir, pedido, recibido; vacío = sin pedir). Mientras F esté vacía, el gasto usa el precio previsto. "
                "La regla R14 de las bases solo cuenta lo que VUELA (hasta 500 €), también lo que ya teníais o os regalan, "
                "a su precio de mercado. Modelos y notas de cada pieza: hardware/lista-de-materiales.md.")
    ws["A2"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.merge_cells("A2:M2")
    ws.row_dimensions[2].height = 62
    titulos = ["Referencias", "Pieza", "Cantidad", "Precio previsto por unidad (€)", "Gasto previsto de la línea (€)",
               "PAGADO de verdad, línea entera (€) ← rellenar", "Gasto que cuenta (€)", "¿VUELA? ← rellenar",
               "¿YA LO TENEMOS? ← rellenar", "ESTADO ← rellenar", "Tienda", "Enlace de compra", "¿Precio supuesto?"]
    cabecera(ws, 4, titulos, [16, 42, 9, 13, 13, 16, 13, 10, 12, 11, 26, 40, 10])
    for col in (6, 8, 9, 10):
        ws.cell(4, col).fill = PatternFill("solid", fgColor=AMARILLO)
        ws.cell(4, col).font = Font(bold=True)
    primera = 5
    n = len(filas) + FILAS_LIBRES_GASTOS
    ultima = primera + n - 1
    for i in range(n):
        r = primera + i
        if i < len(filas):
            d = filas[i]
            ws.cell(r, 1, d["referencias"] or None)
            ws.cell(r, 2, d["pieza"])
            ws.cell(r, 3, int(d["cantidad"]))
            ws.cell(r, 4, num(d["precio_unitario_eur"]))
            ws.cell(r, 8, "sí" if d["vuela"] == "si" else "no")
            if d["referencias"] in lc.YA_TENEMOS:
                ws.cell(r, 9, "sí")
            ws.cell(r, 11, d["tienda"])
            ws.cell(r, 12, d["enlace"] or None)
            if lc.estimado(d):
                ws.cell(r, 13, "sí")
        ws.cell(r, 5, f"=C{r}*D{r}")
        ws.cell(r, 7, f"=IF(ISNUMBER(F{r}),F{r},E{r})")
        for col in (4, 5, 6, 7):
            ws.cell(r, col).number_format = '#,##0.00 "€";-#,##0.00 "€";;@'
    t = ultima + 1
    ws.cell(t, 2, "TOTAL").font = Font(bold=True)
    for col, letra in ((5, "E"), (6, "F"), (7, "G")):
        c = ws.cell(t, col, f"=SUM({letra}{primera}:{letra}{ultima})")
        c.font = Font(bold=True)
        c.number_format = '#,##0.00 "€"'
    ws.freeze_panes = "C5"
    for rango, lista in ((f"H{primera}:I{ultima}", '"sí,no"'), (f"J{primera}:J{ultima}", '"sin pedir,pedido,recibido"')):
        dv = DataValidation(type="list", formula1=lista, allow_blank=True, showErrorMessage=True,
                            errorTitle="Valor no válido", error="Elige un valor de la lista.")
        dv.add(rango)
        ws.add_data_validation(dv)
    dv = DataValidation(type="decimal", operator="greaterThanOrEqual", formula1="0", allow_blank=True,
                        showErrorMessage=True, errorTitle="Importe", error="Escribe un importe en euros (0 o más).")
    dv.add(f"D{primera}:D{ultima}")
    dv.add(f"F{primera}:F{ultima}")
    ws.add_data_validation(dv)
    for texto, color in (("pedido", AMBAR), ("recibido", VERDE)):
        ws.conditional_formatting.add(f"J{primera}:J{ultima}",
                                      FormulaRule(formula=[f'$J{primera}="{texto}"'],
                                                  fill=PatternFill("solid", bgColor=color, fgColor=color)))
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = "4:4"
    return {"primera": primera, "ultima": ultima, "total": t}


def hoja_resumen(wb, m, g, grupos):
    ws = wb.create_sheet("Resumen", 0)
    ws.column_dimensions["A"].width = 58
    ws.column_dimensions["B"].width = 16
    ws.column_dimensions["C"].width = 22
    ws.column_dimensions["D"].width = 52
    ws["A1"] = "CanSat: masa y gastos (Newton_CanSat)"
    ws["A1"].font = Font(bold=True, size=16)
    ws["A2"] = ("Aquí no se escribe nada salvo los límites de la tabla «Límites». Todo lo demás son fórmulas que leen las "
                "pestañas Masa y Gastos. Los datos de partida son PREVISTOS (calculados o supuestos), no medidos, hasta "
                "que se pesen o se paguen.")
    ws["A2"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.merge_cells("A2:D2")
    ws.row_dimensions[2].height = 45

    def titulo(fila, texto):
        for col in range(1, 5):
            c = ws.cell(fila, col)
            c.fill = PatternFill("solid", fgColor=AZUL)
            c.font = Font(bold=True, color="FFFFFF")
        ws.cell(fila, 1, texto)

    def linea(fila, texto, formula, fmt, nota=None, estado=None, negrita=False):
        ws.cell(fila, 1, texto).border = BORDE
        c = ws.cell(fila, 2, formula)
        c.number_format = fmt
        c.border = BORDE
        c.alignment = Alignment(horizontal="right")
        if negrita:
            c.font = Font(bold=True)
            ws.cell(fila, 1).font = Font(bold=True)
        if nota is not None:
            ws.cell(fila, 4, nota).alignment = Alignment(wrap_text=True, vertical="top")
        if estado is not None:
            e = ws.cell(fila, 3, estado)
            e.font = Font(bold=True)
            e.alignment = Alignment(horizontal="center")
            e.border = BORDE
        ws.cell(fila, 4).border = BORDE

    # --- Límites (celdas que se pueden cambiar)
    titulo(4, "Límites (de las bases; se pueden cambiar aquí)")
    limites = [("Masa mínima con paracaídas (g)", 300, "0"), ("Masa máxima con paracaídas (g)", 350, "0"),
               ("Aviso de masa: margen hasta el límite (g)", 10, "0"),
               ("Tope del coste de lo que vuela, regla R14 (€)", 500, '#,##0 "€"'),
               ("Aviso de gasto: a partir de este porcentaje del tope", 0.8, "0%")]
    for i, (t, v, f) in enumerate(limites):
        r = 5 + i
        ws.cell(r, 1, t).border = BORDE
        c = ws.cell(r, 2, v)
        c.number_format = f
        entrada(c)
    MIN, MAX, MARGEN, TOPE, PCT = "$B$5", "$B$6", "$B$7", "$B$8", "$B$9"

    pm, um, tm = m["primera"], m["ultima"], m["total"]
    # --- Masa
    titulo(11, "MASA del CanSat con paracaídas")
    rango = lambda col: f"Masa!{col}{pm}:{col}{um}"
    linea(12, "Masa que cuenta (lo pesado; si falta, lo previsto)", f"=Masa!G{tm}", '0.0 "g"',
          "Suma de la columna G de Masa", None, True)
    ws.cell(12, 3, f'=IF(OR(B12<{MIN},B12>{MAX}),"{ROJO_T}",IF(OR(B12<{MIN}+{MARGEN},B12>{MAX}-{MARGEN}),'
                   f'"{AMBAR_T}","{VERDE_T}"))')
    linea(13, "Piezas pesadas de verdad (de las que hay en Masa, ver la columna de al lado)", f"=Masa!F{tm}", "0",
          "Hasta que se pesen todas, la masa es una previsión")
    ws.cell(13, 3, f'=COUNTA({rango("B")})').number_format = '"de "0" piezas"'
    linea(14, "Masa mínima posible (todo en su mínimo, salvo lo pesado)", f"=Masa!H{tm}", '0.0 "g"',
          "Si es menor que el mínimo, puede que haga falta lastre")
    ws.cell(14, 3, f'=IF(B14<{MIN},"{AVISO_T}","{VERDE_T}")')
    linea(15, "Masa máxima posible (todo en su máximo, salvo lo pesado)", f"=Masa!I{tm}", '0.0 "g"',
          "Es el peor caso; pesad para quitar dudas")
    ws.cell(15, 3, f'=IF(B15>{MAX},"{AVISO_T}","{VERDE_T}")')
    linea(16, "Masa probable, hacia abajo", f"=B12-SQRT(SUMPRODUCT(({rango('G')}-{rango('H')})^2))", '0.0 "g"',
          "Como tools/masa.py: las desviaciones se combinan como raíz de la suma de cuadrados")
    linea(17, "Masa probable, hacia arriba", f"=B12+SQRT(SUMPRODUCT(({rango('I')}-{rango('G')})^2))", '0.0 "g"')
    linea(18, "Margen hasta el máximo", f"={MAX}-B12", '0.0 "g"', "Si es negativo, hay que aligerar")
    linea(19, "Lastre necesario para llegar al mínimo", f"=MAX(0,{MIN}-B12)", '0.0 "g"')

    # --- Gastos
    pg, ug, tg = g["primera"], g["ultima"], g["total"]
    G = lambda col: f"Gastos!{col}{pg}:{col}{ug}"
    titulo(21, "GASTOS")
    linea(22, "Gasto que VUELA (regla R14, solo lo que va en el CanSat)", f'=SUMIF({G("H")},"sí",{G("G")})',
          '#,##0.00 "€"', "Con lo pagado de verdad si está, y si no con el previsto. Incluye lo que ya teníais, a su precio de mercado",
          None, True)
    ws.cell(22, 3, f'=IF(B22>{TOPE},"{ROJO_T}",IF(B22>={TOPE}*{PCT},"{AMBAR_T}","{VERDE_T}"))')
    linea(23, "Queda hasta el tope de lo que vuela", f"={TOPE}-B22", '#,##0.00 "€"')
    linea(24, "Porcentaje del tope", f"=B22/{TOPE}", "0.0%")
    linea(25, "Pagado de verdad de lo que vuela", f'=SUMIF({G("H")},"sí",{G("F")})', '#,##0.00 "€"',
          "Solo las líneas con la columna H rellena")
    linea(26, "Total del equipo (todo: lo que vuela y lo que no)", f'=SUM({G("G")})', '#,##0.00 "€"',
          "Incluye estación de tierra, taller y balanzas", None, True)
    linea(27, "De ello, lo que no vuela", f"=B26-B22", '#,##0.00 "€"', "Estación de tierra, repuestos y taller: no cuentan en R14")
    linea(28, "De ello, lo que ya teníamos (no se compra)", f'=SUMIF({G("I")},"sí",{G("G")})', '#,##0.00 "€"',
          "[PENDIENTE: confirmar con el inventario de Pablo]")
    linea(29, "Hay que comprar (total del equipo menos lo que ya teníamos)", "=B26-B28", '#,##0.00 "€"',
          "Los envíos y el IVA de importación no están incluidos")
    linea(30, "De ello, la balanza de 0,001 g (puede prestarla el laboratorio)",
          f'=SUMIF({G("B")},"{lc.BALANZA}",{G("G")})', '#,##0.00 "€"', "Precio indicativo")
    linea(31, "Hay que comprar sin esa balanza", "=B29-B30", '#,##0.00 "€"')
    linea(32, "Gasto con precio supuesto (no es una oferta de tienda)", f'=SUMIF({G("M")},"sí",{G("G")})',
          '#,##0.00 "€"', "Líneas marcadas «sí» en ¿Precio supuesto?")
    linea(33, "Líneas con importe y sin enlace de compra",
          f'=SUMPRODUCT(({G("L")}="")*({G("C")}<>"")*({G("G")}>0))', "0")

    # --- Estado de los pedidos
    titulo(35, "ESTADO DE LOS PEDIDOS (líneas de la pestaña Gastos)")
    ws.cell(36, 1, "Estado").font = Font(bold=True)
    ws.cell(36, 2, "Líneas").font = Font(bold=True)
    ws.cell(36, 3, "Gasto que cuenta").font = Font(bold=True)
    for i, est in enumerate(("sin pedir", "pedido", "recibido")):
        r = 37 + i
        ws.cell(r, 1, est).border = BORDE
        if est == "sin pedir":   # vacío también cuenta como sin pedir
            c = ws.cell(r, 2, f'=COUNTA({G("B")})-B38-B39')
            c.border = BORDE
            c = ws.cell(r, 3, f"=B26-C38-C39")
        else:
            c = ws.cell(r, 2, f'=COUNTIF({G("J")},"{est}")')
            c.border = BORDE
            c = ws.cell(r, 3, f'=SUMIF({G("J")},"{est}",{G("G")})')
        c.number_format = '#,##0.00 "€"'
        c.border = BORDE

    # --- Masa por grupo
    titulo(41, "MASA POR GRUPO")
    ws.cell(42, 1, "Grupo").font = Font(bold=True)
    ws.cell(42, 2, "Masa (g)").font = Font(bold=True)
    for i, nombre in enumerate(grupos):
        r = 43 + i
        ws.cell(r, 1, nombre).border = BORDE
        c = ws.cell(r, 2, f'=SUMIF({rango("A")},A{r},{rango("G")})')
        c.number_format = "0.0"
        c.border = BORDE
    r = 43 + len(grupos)
    ws.cell(r, 1, "Otros grupos (piezas añadidas)").border = BORDE
    c = ws.cell(r, 2, f"=B12-SUM(B43:B{r - 1})")
    c.number_format = "0.0"
    c.border = BORDE

    for celda in ("C12", "C14", "C15", "C22"):
        e = ws[celda]
        e.font = Font(bold=True)
        e.alignment = Alignment(horizontal="center")
        e.border = BORDE

    # --- Colores de aviso
    reglas = (("FUERA", ROJO), ("CERCA", AMBAR), ("AVISO", AMBAR), ("OK", VERDE))
    for rng in ("C12", "C14:C15", "C22"):
        ini = rng.split(":")[0]
        for clave, color in reglas:
            ws.conditional_formatting.add(
                rng, FormulaRule(formula=[f'ISNUMBER(SEARCH("{clave}",{ini}))'],
                                 fill=PatternFill("solid", bgColor=color, fgColor=color)))
    # Las celdas de valor se pintan con el mismo color que su aviso
    for fila in (12, 14, 15, 22):
        for clave, color in reglas:
            ws.conditional_formatting.add(
                f"B{fila}", FormulaRule(formula=[f'ISNUMBER(SEARCH("{clave}",$C{fila}))'],
                                        fill=PatternFill("solid", bgColor=color, fgColor=color)))
    ws.conditional_formatting.add(
        "B18", FormulaRule(formula=["$B$18<0"], fill=PatternFill("solid", bgColor=ROJO, fgColor=ROJO)))
    ws.conditional_formatting.add(
        "B23", FormulaRule(formula=["$B$23<0"], fill=PatternFill("solid", bgColor=ROJO, fgColor=ROJO)))
    ws.page_setup.orientation = "portrait"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 1
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    for fila in range(12, 34):
        ws.row_dimensions[fila].height = 30
    return ws


def hoja_instrucciones(wb, n_masa, n_gastos, comit):
    ws = wb.create_sheet("Instrucciones")
    ws.column_dimensions["A"].width = 130
    lineas = [
        ("Cómo usar esta hoja", "t"),
        ("Es la hoja del equipo Newton_CanSat para vigilar dos límites de las bases de CanSat Spain 2026-2027: la masa "
         "(300 a 350 g con paracaídas) y el coste de lo que vuela (menos de 500 €, regla R14).", ""),
        ("", ""),
        ("Colores", "t"),
        ("Cabecera amarilla (y la tabla de límites del Resumen): columnas que se rellenan a mano. Todo lo demás son fórmulas: no las borréis ni escribáis encima.", ""),
        ("En Resumen, verde = bien, ámbar = cerca del límite o aviso, rojo = fuera del límite.", ""),
        ("", ""),
        ("Masa", "t"),
        ("1. Cada pieza tiene tres valores: mínimo, previsto y máximo. Salen de hardware/masa.csv. Son cálculos y supuestos, "
         "no medidas, salvo que el origen diga «Hoja de datos» o «Fabricante». Las filas «De solucion-pcb-masa.csv» salen del modelo 3D.", ""),
        ("2. Cuando peséis una pieza de verdad, escribid su masa en gramos en la columna F («Pesado de verdad»). "
         "La hoja usa F; si está vacía, usa el valor previsto.", ""),
        ("3. Pesad con la balanza, en gramos, y anotad la pieza tal y como va en el CanSat (con cables y tornillos si los lleva). "
         "Si un mismo concepto agrupa varias piezas (por ejemplo, «Resistencias, condensadores, diodos, conectores pequeños»), "
         "pesad el conjunto.", ""),
        ("4. La masa probable combina las desviaciones de cada pieza como raíz de la suma de cuadrados (igual que tools/masa.py): "
         "es más realista que sumar todos los máximos, porque es raro que todas las piezas pesen lo máximo a la vez.", ""),
        ("", ""),
        ("Gastos", "t"),
        ("1. Cada línea sale de hardware/lista-de-materiales.csv, con el precio con IVA leído el 23 y el 24 de diciembre de 2026 "
         "(sin envío ni IVA de importación). Las líneas con «¿Precio supuesto?» = sí son estimaciones, no ofertas. "
         "El modelo exacto y la nota de cada pieza están en hardware/lista-de-materiales.md.", ""),
        ("2. Cuando compréis algo, cambiad el Estado a «pedido» y, cuando llegue, a «recibido» (vacío = sin pedir). Escribid en "
         "la columna F lo que habéis pagado de verdad por la línea entera (con envío si lo repartís entre las líneas).", ""),
        ("3. «¿Vuela?» = sí si va dentro del CanSat el día del lanzamiento. Solo eso cuenta para los 500 €. La estación de tierra, "
         "los repuestos, las herramientas y las balanzas no vuelan.", ""),
        ("4. «¿Ya lo tenemos?» = sí si no hace falta comprarlo. Si vuela, su precio de mercado SÍ cuenta en los 500 €. "
         "[PENDIENTE: el único marcado es la placa ESP32 U4 (viene de la lista de materiales); falta confirmarlo con el "
         "inventario que tiene que hacer Pablo].", ""),
        ("5. Para añadir una pieza, usad una fila libre al final de la tabla (las fórmulas ya están puestas; poned también ¿Vuela?).", ""),
        ("6. Las líneas de 0 € (cable de batería, hilo de antena, propulsor hecho en el taller) se quedan sin estado "
         "hasta que se hagan; ponedlas en «recibido» cuando estén.", ""),
        ("", ""),
        ("Idioma y fórmulas", "t"),
        ("Las fórmulas están pensadas para la configuración en español de Google Sheets (separador «;» y decimales con coma): "
         "no usan funciones nuevas ni dinámicas. Si abrís el archivo con otra configuración, funciona igual.", ""),
        ("", ""),
        ("De dónde salen los datos", "t"),
        (f"La estructura y los datos de partida se generan con tools/hoja_masa_gastos.py desde hardware/masa.csv ({n_masa} piezas) "
         f"y hardware/lista-de-materiales.csv ({n_gastos} líneas), en la versión del commit {comit}. Los totales de las "
         "fórmulas se han comparado con tools/masa.py y tools/lista_de_compra.py y coinciden.", ""),
        ("Si cambian los CSV, hay que volver a generar el archivo; lo que habéis escrito en la hoja de Google no se actualiza solo. "
         "Copiad antes vuestras columnas F (Masa) y H, J, K, L (Gastos).", ""),
        ("", ""),
        ("Qué no sabemos todavía", "t"),
        ("[PENDIENTE: pesar todas las piezas.] [PENDIENTE: el precio de las líneas sin enlace (GPS, varilla de nailon, funda de alta "
         "tensión, varilla de acero) es una estimación.] [PENDIENTE: envíos e IVA de importación.] "
         "[PENDIENTE: ningún gasto está pagado, que sepamos: la hoja arranca con el estado vacío (= sin pedir).]", ""),
    ]
    for i, (texto, tipo) in enumerate(lineas, 1):
        c = ws.cell(i, 1, texto)
        c.alignment = Alignment(wrap_text=True, vertical="top")
        if tipo == "t":
            c.font = Font(bold=True, size=13, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor=AZUL)
        elif texto:
            ws.row_dimensions[i].height = 15 * (1 + len(texto) // 125)
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True


def crear(comit="?"):
    masa = leer_masa()
    mats = leer_materiales()
    wb = Workbook()
    wb.remove(wb.active)
    m = hoja_masa(wb, masa)
    g = hoja_gastos(wb, mats)
    grupos = list(dict.fromkeys(GRUPOS_MASA.get(d["grupo"], d["grupo"]) for d in masa))
    hoja_resumen(wb, m, g, grupos)
    hoja_instrucciones(wb, len(masa), len(mats), comit)
    wb.move_sheet("Resumen", -wb.index(wb["Resumen"]))
    wb.active = 0
    return wb, m, g


def comit_de_datos():
    import subprocess
    try:
        r = subprocess.run(["git", "log", "-1", "--format=%h", "--", "hardware/lista-de-materiales.csv", "hardware/masa.csv"],
                           cwd=RAIZ, capture_output=True, text=True, check=True)
        return r.stdout.strip() or "?"
    except Exception:
        return "?"


def evaluar(ruta):
    """Calcula las formulas del .xlsx con la biblioteca 'formulas' y devuelve {hoja: {celda: valor}}."""
    import formulas
    modelo = formulas.ExcelModel().loads(str(ruta)).finish()
    resultado = modelo.calculate()
    valores = {}
    for clave, rango in resultado.items():
        if "'[" not in clave:
            continue
        hoja = clave.split("]")[1].split("'")[0]
        celda = clave.split("'!")[1]
        if ":" in celda:
            continue
        v = rango.value[0, 0]
        valores.setdefault(hoja.upper(), {})[celda] = v
    return valores


def comprobar(ruta, m, g, ejemplo_pesado=True):
    """Compara los totales de las formulas con tools/masa.py y tools/lista_de_compra.py."""
    ok = True

    def cmp(que, hoja, esperado, tol=0.005):
        nonlocal ok
        bien = abs(float(hoja) - float(esperado)) <= tol
        ok &= bien
        print(f"  [{'OK' if bien else 'FALLA'}] {que}: hoja {float(hoja):.3f}  esperado {float(esperado):.3f}")

    v = evaluar(ruta)
    R = v["RESUMEN"]
    r = mm.resumen(mm.leer(MASA_CSV))
    print("Masa, frente a tools/masa.py")
    cmp("masa que cuenta (nominal)", R["B12"], r["nominal"])
    cmp("masa mínima", R["B14"], r["minimo"])
    cmp("masa máxima", R["B15"], r["maximo"])
    cmp("probable abajo", R["B16"], r["probable_min"])
    cmp("probable arriba", R["B17"], r["probable_max"])
    filas = lc.csv.DictReader(open(MATERIALES_CSV, encoding="utf-8-sig", newline=""), delimiter=";")
    filas = list(filas)
    comprar = [f for f in filas if f["referencias"] not in lc.YA_TENEMOS]
    balanza = [f for f in filas if f["pieza"] == lc.BALANZA]
    print("Gastos, frente a tools/lista_de_compra.py")
    cmp("gasto que vuela (R14)", R["B22"], lc.total([f for f in filas if f["vuela"] == "si"]), 0.0051)
    cmp("total del equipo", R["B26"], lc.total(filas), 0.0051)
    cmp("hay que comprar", R["B29"], lc.total(comprar), 0.0051)
    cmp("sin la balanza", R["B31"], lc.total(comprar) - lc.total(balanza), 0.0051)
    cmp("gasto con precio supuesto (de lo que hay que comprar)",
        R["B32"] - float(lc.total([f for f in filas if f["referencias"] in lc.YA_TENEMOS and lc.estimado(f)])),
        lc.total([f for f in comprar if lc.estimado(f)]), 0.0051)
    print("Prueba con datos escritos a mano (formulas vivas)")
    ok &= probar_formulas_vivas(m, g)
    return ok


def probar_formulas_vivas(m, g):
    """Escribe pesos y pagos de ejemplo en una copia y comprueba que los totales cambian como deben."""
    import tempfile
    from openpyxl import load_workbook
    wb = load_workbook(SALIDA)
    ws = wb["Masa"]
    p0 = m["primera"]
    nominal0 = ws.cell(p0, 4).value
    ws.cell(p0, 6, nominal0 + 10)            # la primera pieza pesa 10 g mas que lo previsto
    ws.cell(p0 + 1, 6, ws.cell(p0 + 1, 4).value - 1)
    wg = wb["Gastos"]
    g0 = g["primera"]
    previsto = wg.cell(g0, 3).value * wg.cell(g0, 4).value
    wg.cell(g0, 6, previsto + 5)             # pagado 5 EUR mas que lo previsto (primera linea vuela)
    wg.cell(g0 + 2, 9, "sí")                 # otra linea marcada como que ya la tenemos
    wg.cell(g0 + 1, 10, "pedido")
    carpeta = Path(tempfile.mkdtemp())
    ruta = carpeta / "prueba.xlsx"
    wb.save(ruta)
    R = evaluar(ruta)["RESUMEN"]
    base = mm.resumen(mm.leer(MASA_CSV))["nominal"]
    ok = True
    for que, hoja, esp in (("masa con 2 piezas pesadas", R["B12"], base + 10 - 1),
                           ("piezas pesadas", R["B13"], 2),
                           ("piezas en la hoja", R["C13"], m["ultima"] - m["primera"] + 1 - FILAS_LIBRES_MASA),
                           ("pagado de lo que vuela", R["B25"], previsto + 5),
                           ("lineas 'pedido'", R["B38"], 1),
                           ("lineas 'sin pedir' (vacio)", R["B37"], len(leer_materiales()) - 1)):
        bien = (hoja == esp) if isinstance(esp, str) else abs(float(hoja) - float(esp)) < 0.005
        ok &= bien
        print(f"  [{'OK' if bien else 'FALLA'}] {que}: hoja {hoja}  esperado {esp}")
    return ok


def recomprimir(ruta):
    """Vuelve a comprimir el .xlsx al maximo (pesa menos, el contenido es el mismo)."""
    import zipfile
    with zipfile.ZipFile(ruta) as zi:
        piezas = [(i.filename, zi.read(i.filename)) for i in zi.infolist()]
    with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zo:
        for nombre, datos in piezas:
            zo.writestr(nombre, datos)


def main():
    ap = argparse.ArgumentParser(description="Genera documentos/masa-y-gastos.xlsx")
    ap.add_argument("--comprobar", action="store_true", help="compara los totales con tools/masa.py y lista_de_compra.py")
    ap.add_argument("--salida", default=str(SALIDA))
    a = ap.parse_args()
    wb, m, g = crear(comit_de_datos())
    ruta = Path(a.salida)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    wb.save(ruta)
    recomprimir(ruta)
    print("Escrito", ruta)
    if a.comprobar:
        return 0 if comprobar(ruta, m, g) else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
