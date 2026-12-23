# -*- coding: utf-8 -*-
"""Convierte un .pptx a PDF con ONLYOFFICE (x2t) y despues a PNG (PyMuPDF) para revisar cada diapositiva.

Uso: python -I tools/difusion/a_imagen.py entrada.pptx carpeta_salida [dpi]
"""
import subprocess
import sys
from pathlib import Path

import pymupdf

ALLFONTS = Path.home() / "AppData/Local/ONLYOFFICE/DesktopEditors/data/fonts/AllFonts.js"
X2T = Path(r"C:\Program Files\ONLYOFFICE\DesktopEditors\converter\x2t.exe")


def a_pdf(origen, pdf):
    xml = pdf.with_suffix(".xml")
    xml.write_text(
        '<?xml version="1.0" encoding="utf-8"?><TaskQueueDataConvert xmlns:xsd="http://www.w3.org/2001/XMLSchema" '
        'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><m_sFileFrom>%s</m_sFileFrom><m_sFileTo>%s</m_sFileTo>'
        '<m_bIsNoBase64>true</m_bIsNoBase64><m_sFontDir>C:\\Windows\\Fonts</m_sFontDir><m_sAllFontsPath>%s</m_sAllFontsPath></TaskQueueDataConvert>' % (origen, pdf, ALLFONTS),
        encoding="utf-8")
    r = subprocess.run([str(X2T), str(xml)], capture_output=True, text=True)
    print(r.stdout[-300:], r.stderr[-300:])
    return pdf.exists()


if __name__ == "__main__":
    ent = Path(sys.argv[1]).resolve()
    sal = Path(sys.argv[2]).resolve()
    dpi = int(sys.argv[3]) if len(sys.argv) > 3 else 80
    sal.mkdir(parents=True, exist_ok=True)
    pdf = sal / (ent.stem + ".pdf")
    if not a_pdf(ent, pdf):
        sys.exit("no se pudo convertir")
    d = pymupdf.open(pdf)
    for i, p in enumerate(d, 1):
        p.get_pixmap(dpi=dpi).save(sal / f"{ent.stem}-{i:02d}.png")
    print(len(d), "paginas ->", sal)
