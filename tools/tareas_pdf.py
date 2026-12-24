"""Pasa documentos/lista-de-tareas.md a documentos/lista-de-tareas.pdf (A4), con Edge o Chrome sin ventana.

Uso (desde la carpeta del proyecto):
    python tools/tareas_pdf.py

El .md es el que manda. Solo entiende lo que usa esa lista: titulos, parrafos, tablas, negrita y enlaces.
Los enlaces a archivos del repositorio se escriben con su ruta, porque en papel no se pueden pulsar.
"""
import html
import os
import re
import subprocess
import tempfile
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MD = RAIZ / "documentos/lista-de-tareas.md"
PDF = MD.with_suffix(".pdf")
NAVEGADORES = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Google\Chrome\Application\chrome.exe",
               "/usr/bin/google-chrome", "/usr/bin/chromium"]
CSS = """@page{size:A4;margin:13mm 12mm 14mm}
body{font:9.5pt/1.38 Arial,'Segoe UI Symbol',sans-serif;color:#111;margin:0}
h1{font-size:18pt;margin:0 0 3mm}h2{font-size:12.5pt;margin:6mm 0 2mm;color:#0d47a1;break-after:avoid}
p{margin:0 0 2.2mm}table{border-collapse:collapse;width:100%;margin:0 0 3mm}
th,td{border:.25mm solid #999;padding:1.1mm 1.6mm;text-align:left;vertical-align:top}
th{background:#e8eef7}tr{break-inside:avoid}thead{display:table-header-group}td.c{width:5mm;font-size:13pt;line-height:1;text-align:center}
a{color:#0d47a1}.r{color:#555;font-size:8pt;word-break:break-word}"""


def enlace(m):
    texto, destino = m.group(1), m.group(2)
    if destino.startswith("http"):
        return f'<a href="{destino}">{texto}</a>'
    ruta = os.path.normpath(MD.parent / destino.split("#")[0])
    assert os.path.exists(ruta), f"enlace roto en {MD.name}: {destino}"
    return f'{texto} <span class="r">({Path(ruta).relative_to(RAIZ).as_posix()})</span>'


def linea(t):
    t = html.escape(re.sub(r"\\([.\-_*])", r"\1", t.strip()), quote=False)
    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", enlace, t)
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)


def a_html(texto):
    sal, filas = [], []

    def cierra_tabla():
        if filas:
            cab, *resto = filas
            sal.append("<table><thead><tr>" + "".join(f"<th>{c}</th>" for c in cab) + "</tr></thead><tbody>")
            for f in resto:
                assert len(f) == len(cab), f"fila con {len(f)} casillas y no {len(cab)}: {f}"
                sal.append("<tr>" + "".join(f'<td class="c">{c}</td>' if c in ("☐", "☑") else f"<td>{c}</td>" for c in f) + "</tr>")
            sal.append("</tbody></table>")
            filas.clear()

    for l in texto.splitlines():
        if l.startswith("|"):
            celdas = [linea(c) for c in l.strip().strip("|").split("|")] if l.strip() != "|" else []
            if l.startswith("|  |"):      # cabecera con la primera casilla vacia
                celdas = [""] + [linea(c) for c in l.strip()[4:].strip("|").split("|")]
            if not all(re.fullmatch(r":?-+:?", c) for c in celdas):
                filas.append(celdas)
            continue
        cierra_tabla()
        m = re.match(r"(#+) (.*)", l)
        if m:
            n = len(m.group(1))
            sal.append(f"<h{n}>{linea(m.group(2)).replace('<b>', '').replace('</b>', '')}</h{n}>")
        elif l.strip():
            sal.append(f"<p>{linea(l)}</p>")
    cierra_tabla()
    return f'<!doctype html><html lang="es"><meta charset="utf-8"><title>CanSat: lista de tareas</title><style>{CSS}</style>' + "\n".join(sal) + "</html>"


def main():
    nav = next((n for n in NAVEGADORES if Path(n).exists()), None)
    assert nav, "no encuentro Edge ni Chrome"
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        t = Path(tmp)
        (t / "lista.html").write_text(a_html(MD.read_text(encoding="utf-8")), encoding="utf-8")
        nuevo = t / "lista.pdf"
        subprocess.run([nav, "--headless=new", "--disable-gpu", "--no-first-run", "--no-pdf-header-footer", f"--user-data-dir={t / 'perfil'}",
                        f"--print-to-pdf={nuevo}", (t / "lista.html").as_uri()], capture_output=True, timeout=90)
        for _ in range(40):               # Edge puede volver antes de acabar de escribir
            if nuevo.exists() and nuevo.read_bytes().rstrip().endswith(b"%%EOF"):
                break
            time.sleep(0.5)
        datos = nuevo.read_bytes()
        assert datos.startswith(b"%PDF"), "el navegador no ha creado el PDF"
        PDF.write_bytes(datos)
    print("Escrito", PDF)


if __name__ == "__main__":
    main()
