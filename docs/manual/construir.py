"""Une los apartados del manual en manual.html y hace comprobaciones. Uso: python docs/manual/construir.py"""
import os, re, sys
from pathlib import Path
D = Path(__file__).parent
CSS = ("body{font-family:Arial;font-size:10.5pt;line-height:1.15}"
       "h1,h2,h3{page-break-after:avoid}"
       "h1{font-size:19pt;color:#14406b;margin-top:20pt;margin-bottom:8pt}"
       "h2{font-size:14pt;color:#14406b;margin-top:16pt;margin-bottom:6pt}"
       "h3{font-size:11.5pt;color:#333333;margin-top:12pt;margin-bottom:4pt}"
       "p{margin-top:5pt;margin-bottom:5pt}li{margin-bottom:2pt}a{color:#1155cc}"
       "code,pre{font-family:Consolas;font-size:9pt}"
       "td,th{border:1px solid #b8c4d0;padding:3pt 5pt;vertical-align:top;font-size:9.5pt;text-align:left}"
       "th{background-color:#dde8f3;font-weight:bold}"
       ".n{background-color:#fff3d6;border:1px solid #e0b84c}.r{background-color:#fbe3e0;border:1px solid #d9827a}"
       ".k{background-color:#eef4fa}.d{background-color:#f1f1f1}.f{text-align:center;font-size:11.5pt}")
partes = sorted(D.glob("[0-9][0-9].html"))
cuerpo = "".join(p.read_text(encoding="utf-8") for p in partes)
html = f"<html><head><meta charset=utf-8><style>{CSS}</style></head><body>\n{cuerpo}</body></html>\n"
(D / "manual.html").write_text(html, encoding="utf-8", newline="\n")
txt = re.sub(r"<[^>]+>", " ", cuerpo)
avisos = []
privado = os.environ.get("CANSAT_PRIVADO")  # archivo FUERA del proyecto con una expresion regular de datos que no deben salir
patron_privado = Path(privado).read_text(encoding="utf-8").strip() if privado else r"\bIES\b|@\w+\.\w+|\b\d{3} ?\d{3} ?\d{3}\b"
for patron, msg in [("—", "raya"), (patron_privado, "dato personal"),
                    (r"\s\.\s|,,|\.\.(?!\.)", "puntuación"), (r"\b(\w+) \1\b", "palabra repetida")]:
    for m in re.finditer(patron, txt):
        avisos.append(f"{msg}: ...{txt[max(0,m.start()-40):m.end()+40]!r}")
for p in partes:
    s = p.read_text(encoding="utf-8")
    for t in ("table", "ol", "ul", "pre"):
        a, c = len(re.findall(f"<{t}[ >]", s)), s.count(f"</{t}>")
        if a != c: avisos.append(f"{p.name}: <{t}> {a} abiertas y {c} cerradas")
ids = set(re.findall(r"id=(\w+)", cuerpo))
for h in re.findall(r'href="#(\w+)"', cuerpo):
    if h not in ids: avisos.append(f"enlace roto #{h}")
print(f"{len(partes)} partes, {len(html)} caracteres, {len(txt.split())} palabras, {cuerpo.count('<table')} tablas")
print("\n".join(avisos) or "sin avisos")
