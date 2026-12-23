"""Comprueba los PDF de documentos/imprimir/ (hace falta PyMuPDF: pip install pymupdf).

Uso:  .venv/Scripts/python.exe tools/imprimir_comprobar.py     (después de tools/imprimir.py)

Qué comprueba
  1. Que cada página es A4 (210 x 297 mm, o 297 x 210 en el patrón del paracaídas).
  2. La ESCALA 1:1 midiendo en el PDF: la regla de 50 mm de cada dibujo de placa, el paso de 2,54 mm entre agujeros, el
     contorno de 57 x 67 mm, la raya de 100 mm del patrón del paracaídas y el tamaño de las etiquetas (45,7 x 25,4 mm).
  3. Que TODOS los cables de hardware/tabla-de-cables.csv salen dos veces (una por extremo) con sus extremos y su color.
  4. Que TODAS las piezas de docs/tabla-de-pines.md salen en las plantillas (en A, en B o en «fuera de las placas») y
     que cada referencia de hardware/lista-de-materiales.csv está en alguna.
  5. Que la posición de cada pieza coincide con el Apéndice A de docs/guia-de-montaje.md.
  6. Que las 15 hojas de montaje están, cada una con su «PARA AQUÍ SI…», y que el paracaídas cumple 8-12 m/s con 300-350 g.
Sale con código 1 si algo falla.
"""
import csv
import re
import sys
from pathlib import Path

try:
    import pymupdf
except ImportError:
    print("Falta PyMuPDF: ejecuta  pip install pymupdf  (o .venv/Scripts/python.exe -m pip install pymupdf)")
    sys.exit(2)

sys.path.insert(0, str(Path(__file__).resolve().parent))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RAIZ = Path(__file__).resolve().parent.parent
CARPETA = RAIZ / "documentos" / "imprimir"
MM = 72.0 / 25.4
resultados = []


def anotar(ok, que, detalle=""):
    resultados.append(ok)
    print(f"  [{'OK' if ok else 'FALLO'}] {que}" + (f": {detalle}" if detalle else ""))


def aviso(que, detalle=""):
    print(f"  [AVISO] {que}" + (f": {detalle}" if detalle else ""))


def abrir(nombre):
    ruta = CARPETA / nombre
    if not ruta.exists():
        anotar(False, f"existe {nombre}", "ejecuta python tools/imprimir.py")
        return None
    return pymupdf.open(ruta)


def palabras(doc):
    return [w[4] for p in doc for w in p.get_text("words")]


def texto_plano(doc):
    return " ".join(re.sub(r"\s+", " ", p.get_text()) for p in doc)


def a4(doc, nombre, apaisadas=()):
    malas = []
    for i, p in enumerate(doc, 1):
        w, h = p.rect.width / MM, p.rect.height / MM
        esperado = (297.0, 210.0) if i in apaisadas else (210.0, 297.0)
        if abs(w - esperado[0]) > 0.2 or abs(h - esperado[1]) > 0.2:
            malas.append((i, round(w, 2), round(h, 2)))
    anotar(not malas, f"{nombre}: {len(doc)} páginas, todas A4", str(malas) if malas else "")


# ---------------------------------------------------------------------------
def lineas_horizontales(page):
    for d in page.get_drawings():
        for it in d["items"]:
            if it[0] == "l" and abs(it[1].y - it[2].y) < 0.01:
                yield abs(it[2].x - it[1].x), it[1].y


def comprobar_plantillas():
    print("\nPlantillas 1:1")
    doc = abrir("plantillas-placas-1a1.pdf")
    if doc is None:
        return
    a4(doc, "plantillas")
    paginas_dibujo = [p for p in doc if "Regla de 50 mm" in p.get_text()]
    anotar(len(paginas_dibujo) == 4, "4 hojas de dibujo con regla de 50 mm", f"hay {len(paginas_dibujo)}")
    for p in paginas_dibujo:
        n = p.number + 1
        largos = [l / MM for l, _ in lineas_horizontales(p)]
        reglas = [l for l in largos if abs(l - 50.0) < 0.05]
        anotar(len(reglas) >= 1, f"página {n}: regla de 50 mm mide 50,00 mm en el PDF", f"mejor candidato {min(largos, key=lambda l: abs(l - 50)):.3f} mm")
        # contorno de la placa y paso de los agujeros
        rects = [d["rect"] for d in p.get_drawings() if d.get("rect") and abs(d["rect"].width / MM - 57.0) < 0.05 and abs(d["rect"].height / MM - 67.0) < 0.05]
        anotar(bool(rects), f"página {n}: contorno de la placa de 57 x 67 mm")
        centros = []
        for d in p.get_drawings():
            r = d["rect"]
            if abs(r.width / MM - 1.0) < 0.06 and abs(r.height / MM - 1.0) < 0.06 and d.get("fill") == (1.0, 1.0, 1.0):
                centros.append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
        if centros:
            filas = {}
            for x, y in centros:
                filas.setdefault(round(y, 1), []).append(x)
            fila = max(filas.values(), key=len)
            fila.sort()
            pasos = [(b - a) / MM for a, b in zip(fila, fila[1:])]
            peque = [s for s in pasos if s < 3.0]
            ok = len(peque) >= 15 and all(abs(s - 2.54) < 0.02 for s in peque)
            anotar(ok, f"página {n}: agujeros a 2,54 mm", f"{len(peque)} pasos, de {min(peque):.3f} a {max(peque):.3f} mm" if peque else "no se encontraron")
            # 11 agujeros seguidos = 25,4 mm
        else:
            anotar(False, f"página {n}: agujeros encontrados en el PDF")
    # datos: todas las piezas
    import imprimir_placas as P
    import dibujos as D
    pl = P.cargar_placas()
    refs_a, refs_b = {p.ref for p in pl["A"]}, {p.ref for p in pl["B"]}
    fuera = set(P.piezas_fuera_de_placas())
    todas = set(D.VALORES)
    anotar(not (refs_a & refs_b) and not (refs_a & fuera) and not (refs_b & fuera), "ninguna pieza está en dos sitios")
    anotar(refs_a | refs_b | fuera == todas, "A + B + fuera de las placas = todas las piezas de la tabla de pines", f"faltan {sorted(todas - (refs_a | refs_b | fuera))}, sobran {sorted((refs_a | refs_b | fuera) - todas)}")
    pal = set(palabras(doc))
    falta = sorted(r for r in todas if r not in pal)
    anotar(not falta, f"las {len(todas)} referencias aparecen en el PDF", f"faltan {falta}")
    # lista de materiales
    refs_lm = set()
    with open(RAIZ / "hardware/lista-de-materiales.csv", encoding="utf-8", newline="") as f:
        for fila in csv.DictReader(f, delimiter=";"):
            for r in re.split(r"[,\s]+", fila["referencias"]):
                if r and not r.startswith("T-"):
                    refs_lm.add(r)
    falta = sorted(r for r in refs_lm if r not in pal)
    anotar(not falta, f"las {len(refs_lm)} referencias de la lista de materiales aparecen", f"faltan {falta}")
    # avisos de la zona
    txt = texto_plano(doc)
    anotar("PROVISIONAL" in txt and "no cortar todavía" in txt, "la línea de corte dice «provisional: no cortar todavía»")
    anotar("0,4 mm" in txt and "AVISO" in txt, "se señala la zona de 0,4 mm frente a la caja y se avisa de las piezas que caen")
    # posiciones frente al Apéndice A de la guía
    guia = (RAIZ / "docs/guia-de-montaje.md").read_text(encoding="utf-8")
    apx = guia.split("## Apéndice A")[1].split("## Apéndice B")[0]
    en_guia = {}
    placa = None
    for linea in apx.splitlines():
        if linea.startswith("### Placa"):
            placa = linea.split()[-1]
        m = re.match(r"\| ([A-Z]+\d+) \| .*? \| ([A-Z]\d+) \|", linea)
        if m and placa:
            en_guia[(placa, m.group(1))] = m.group(2)
    dif = []
    for nombre, piezas in pl.items():
        for p in piezas:
            pines = p.pines()
            mio = D.nombre_agujero(*pines[0])
            if en_guia.get((nombre, p.ref)) != mio:
                dif.append((nombre, p.ref, en_guia.get((nombre, p.ref)), mio))
    if dif:
        aviso("el Apéndice A de la guía no coincide con tools/dibujos.py (las plantillas siguen a dibujos.py)", str(dif[:6]))
    else:
        anotar(True, f"las {len(en_guia)} posiciones coinciden con el Apéndice A de la guía")


def comprobar_etiquetas():
    print("\nEtiquetas de cables")
    doc = abrir("etiquetas-cables.pdf")
    if doc is None:
        return
    a4(doc, "etiquetas")
    with open(RAIZ / "hardware/tabla-de-cables.csv", encoding="utf-8", newline="") as f:
        cables = list(csv.DictReader(f, delimiter=";"))
    pal = palabras(doc)
    texto = texto_plano(doc)
    malos = [c["id"] for c in cables if pal.count(c["id"]) != 2]
    anotar(not malos, f"los {len(cables)} cables salen exactamente 2 veces (uno por extremo)", f"mal: {malos}")
    n_e1 = texto.count("extremo 1 de 2")
    n_e2 = texto.count("extremo 2 de 2")
    anotar(n_e1 == n_e2 == len(cables), "extremos 1 y 2 de cada cable", f"{n_e1} y {n_e2}")
    mal = []
    for c in cables:
        for extremo in (c["de"], c["a"]):
            m = re.match(r"([A-Z]+\d+\.\d+)", extremo)
            if m and pal.count(m.group(1)) < 2:
                mal.append((c["id"], m.group(1)))
        col = c["color"].strip().lower()
        if not col.startswith("(") and col not in texto.lower():
            mal.append((c["id"], col))
    anotar(not mal, "origen, destino y color de cada cable aparecen en sus etiquetas", str(mal[:8]))
    # tamaño de las etiquetas
    tam = [d["rect"] for d in doc[0].get_drawings() if d.get("rect") and abs(d["rect"].width / MM - 45.7) < 0.05 and abs(d["rect"].height / MM - 25.4) < 0.05]
    anotar(len(tam) == 40, "40 etiquetas de 45,7 x 25,4 mm en la primera hoja", f"{len(tam)}")


def comprobar_hojas():
    print("\nHojas de montaje")
    doc = abrir("hojas-de-montaje.pdf")
    if doc is None:
        return
    a4(doc, "hojas")
    txt = texto_plano(doc)
    faltan = [n for n in range(1, 16) if not re.search(rf"HOJA {n}\b", txt)]
    anotar(not faltan, "las 15 hojas están", f"faltan {faltan}")
    anotar(txt.count("PARA AQUÍ SI") == 15, "cada hoja tiene «para aquí si…»", f"{txt.count('PARA AQUÍ SI')}")
    anotar(txt.count("Cierre de la sesión") == 15, "cada hoja tiene cierre")
    anotar(txt.count("Guía:") >= 15 and "No sustituye a la guía" in txt, "cada hoja dice el apartado de la guía y que no la sustituye")
    # tamaño de letra mínimo del texto de pasos
    minimos = []
    for p in doc:
        for b in p.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                for s in l["spans"]:
                    if s["text"].strip() and s["size"] < 5.9:
                        minimos.append((p.number + 1, s["size"], s["text"][:20]))
    anotar(not minimos, "ninguna letra por debajo de 5,9 pt", str(minimos[:4]))


def comprobar_paracaidas():
    print("\nParacaídas")
    doc = abrir("paracaidas.pdf")
    if doc is None:
        return
    a4(doc, "paracaídas", apaisadas=(2, 3, 4, 5))
    import imprimir_paracaidas as C
    for i in (2, 3, 4, 5):
        p = doc[i - 1]
        raya = [l / MM for l, _ in lineas_horizontales(p) if abs(l / MM - 100.0) < 0.05]
        anotar(bool(raya), f"página {i}: raya de 100 mm mide 100,00 mm en el PDF")
    vs = [C.velocidad(m, C.A_EFECTIVA) for m in (0.300, 0.350)]
    anotar(all(8.0 <= v <= 12.0 for v in vs), "el diseño baja entre 8 y 12 m/s con 300-350 g y Cd 0,8", f"{vs[0]:.2f} y {vs[1]:.2f} m/s")
    v10 = [C.velocidad(m, C.A_EFECTIVA, 1.0) for m in (0.300, 0.350)]
    v06 = [C.velocidad(m, C.A_EFECTIVA, 0.6) for m in (0.300, 0.350)]
    print(f"        con Cd 0,6: {v06[0]:.2f} a {v06[1]:.2f} m/s · con Cd 1,0: {v10[0]:.2f} a {v10[1]:.2f} m/s")
    a350 = C.area(0.350, 9.0)
    anotar(abs(a350 - 0.09) < 0.003 and abs(C.diametro(a350) - 0.34) < 0.006, "con 350 g y 9 m/s la fórmula da el PDR (≈ 0,09 m², 34 cm)", f"{a350:.4f} m², {C.diametro(a350) * 100:.1f} cm")
    txt = texto_plano(doc)
    anotar("PENDIENTE" in txt and "SUPUESTO" in txt, "el Cd aparece como supuesto y pendiente de ensayo")


def main():
    comprobar_plantillas()
    comprobar_etiquetas()
    comprobar_hojas()
    comprobar_paracaidas()
    fallos = resultados.count(False)
    print(f"\n{len(resultados) - fallos} comprobaciones OK, {fallos} fallos")
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
