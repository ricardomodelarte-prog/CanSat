"""Genera TODO el material imprimible en documentos/imprimir/ (hojas de montaje, plantillas 1:1, etiquetas y paracaídas).

Uso:  .venv/Scripts/python.exe tools/imprimir.py            (tarda un par de minutos)
      .venv/Scripts/python.exe tools/imprimir.py hojas placas etiquetas paracaidas   (solo algunos)
Después:  .venv/Scripts/python.exe tools/imprimir_comprobar.py    (mide la escala en el PDF y comprueba que salen todos los cables y piezas)

Solo hace falta matplotlib (requirements.txt). Para comprobar hace falta además PyMuPDF (pip install pymupdf).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

PASOS = {"hojas": "imprimir_hojas", "placas": "imprimir_placas", "etiquetas": "imprimir_etiquetas", "paracaidas": "imprimir_paracaidas"}


def main():
    quiere = sys.argv[1:] or list(PASOS)
    for nombre in quiere:
        if nombre not in PASOS:
            raise SystemExit(f"No conozco «{nombre}». Opciones: {', '.join(PASOS)}")
        print(f"== {nombre}")
        __import__(PASOS[nombre]).main()


if __name__ == "__main__":
    main()
