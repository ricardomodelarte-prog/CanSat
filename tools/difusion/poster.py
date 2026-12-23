# -*- coding: utf-8 -*-
"""Genera documentos/difusion/poster-a2.pdf (A2 vertical, 420 x 594 mm) con Edge sin cabecera.

Uso: python -I tools/difusion/poster.py [carpeta_temporal]
Mismo estilo que la charla (estilo.py). Las imagenes son dibujos del repositorio (docs/img) y formas propias.
Si mecanica/render/ tiene una imagen final, hay que anadir su ruta en RENDER_FINAL; hoy no la tiene.
"""
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from PIL import Image

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent
sys.path.insert(0, str(AQUI))
import estilo as S  # noqa: E402

EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
RENDER_FINAL = None  # ruta a la imagen final de mecanica/render/ cuando exista

CAJA_W, CAJA_H = 230, 96


def caja(x, y, txt, color, w=CAJA_W, h=CAJA_H, size=24):
    lineas = txt.split("\n")
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#fff" stroke="#{color}" stroke-width="4"/>']
    n = len(lineas)
    y0 = y + h / 2 - (n - 1) * size * 0.6 + size * 0.35
    for i, l in enumerate(lineas):
        peso = "700" if i == 0 else "400"
        out.append(f'<text x="{x + w / 2}" y="{y0 + i * size * 1.2:.0f}" text-anchor="middle" font-size="{size}" font-weight="{peso}" fill="#{S.TEXTO}">{l}</text>')
    return "".join(out)


def flecha(x1, y1, x2, y2, color=S.NARANJA, etiqueta=None, lx=None, ly=None, dash=False, pts=None):
    d = f'M{x1},{y1} ' + (" ".join(f"L{a},{b}" for a, b in pts) + " " if pts else "") + f"L{x2},{y2}"
    da = ' stroke-dasharray="10 7"' if dash else ""
    out = f'<path d="{d}" fill="none" stroke="#{color}" stroke-width="5"{da} marker-end="url(#pta{color})"/>'
    if etiqueta:
        out += f'<text x="{lx}" y="{ly}" font-size="21" fill="#{color}" font-weight="700" stroke="#fff" stroke-width="7" paint-order="stroke">{etiqueta}</text>'
    return out


def esquema():
    s = [f'<svg viewBox="0 0 1000 636" xmlns="http://www.w3.org/2000/svg" font-family="Calibri, Segoe UI, sans-serif">']
    s.append("<defs>" + "".join(
        f'<marker id="pta{c}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#{c}"/></marker>'
        for c in (S.NARANJA, S.AZUL, S.VERDE, S.GRIS)) + "</defs>")
    # etiquetas de carril
    s.append(f'<text x="0" y="22" font-size="22" font-weight="700" fill="#{S.AZUL}">ENERGÍA</text>')
    s.append(f'<text x="0" y="228" font-size="22" font-weight="700" fill="#{S.VERDE}">MISIÓN PRIMARIA</text>')
    s.append(f'<text x="0" y="442" font-size="22" font-weight="700" fill="#{S.NARANJA}">MISIÓN SECUNDARIA: PROPULSOR</text>')
    # carril de energia
    s += [caja(0, 36, "Batería 18650\nprotección, fusible", S.AZUL), caja(260, 36, "Interruptor\ngeneral", S.AZUL), caja(520, 36, "Elevador\na 5 V", S.AZUL)]
    s += [flecha(232, 84, 258, 84, S.AZUL), flecha(492, 84, 518, 84, S.AZUL)]
    # carril primario
    s += [caja(0, 238, "Sensores\nBME280, GPS, microSD", S.VERDE, size=22), caja(500, 238, "ESP32\nel cerebro", S.VERDE, w=250), caja(780, 238, "Radio LoRa\n433 MHz", S.VERDE, w=220)]
    s += [flecha(232, 286, 498, 286, S.VERDE, "I2C · SPI · UART", 290, 272), flecha(752, 286, 778, 286, S.VERDE)]
    s += [flecha(635, 134, 635, 236, S.AZUL, "5 V", 650, 190)]
    s += [caja(780, 374, "Estación de tierra\nYagi y portátil", S.GRIS, w=220, h=70, size=21)]
    s += [flecha(890, 336, 890, 372, S.GRIS, "1 trama/s", 904, 360)]
    # carril propulsor
    s += [caja(260, 452, "Tapón de armado\ny elevador 12 V", S.NARANJA, size=22), caja(520, 452, "2 transistores\nen serie", S.NARANJA), caja(780, 452, "Ionizador\n−6 a −8 kV", S.NARANJA, w=220)]
    s += [flecha(492, 500, 518, 500, S.NARANJA), flecha(752, 500, 778, 500, S.NARANJA)]
    s += [flecha(272, 134, 272, 450, S.AZUL, "12 V solo con el tapón", 284, 405)]
    s += [flecha(635, 336, 635, 450, S.VERDE, "órdenes", 650, 400)]
    s += [caja(780, 570, "Hilo y anillo\nen el conducto", S.NARANJA, w=220, h=60)]
    s += [flecha(890, 548, 890, 568, S.NARANJA)]
    s += [caja(520, 570, "ADS1115: mide\ncorriente y tensión", S.VERDE, w=230, h=60, size=19)]
    s += [flecha(778, 600, 752, 600, S.NARANJA)]
    s += [flecha(520, 600, 500, 330, S.VERDE, pts=[(505, 600), (505, 330)], dash=True)]
    s.append("</svg>")
    return "".join(s)


def html(tmp):
    corte = Image.open(RAIZ / "docs/img/corte-lateral.png").convert("RGB")
    corte = corte.crop((60, 55, 700, 880))
    corte.save(tmp / "corte.png")
    css = f"""
@page {{ size: 420mm 594mm; margin: 0 }}
* {{ box-sizing: border-box; margin: 0; padding: 0 }}
html, body {{ width: 420mm; height: 594mm; font-family: Calibri, 'Segoe UI', sans-serif; color: #{S.TEXTO}; background: #{S.CLARO} }}
html {{ overflow: hidden }} body {{ position: relative; overflow: hidden; height: 593mm }}
.cab {{ background: #{S.MARINO}; color: #fff; height: 52mm; padding: 5mm 14mm 0 20mm; position: relative }}
.cab:before {{ content: ''; position: absolute; left: 0; top: 0; bottom: 0; width: 6mm; background: #{S.NARANJA} }}
.cab h1 {{ font-size: 15.5mm; line-height: 1.08; font-weight: 700; max-width: 300mm }}
.cab .sub {{ font-size: 8.6mm; color: #C9D6E6; margin-top: 4mm }}
.cab .eq {{ position: absolute; right: 14mm; top: 10mm; text-align: right; font-size: 9mm; line-height: 1.3 }}
.cab .eq b {{ display: block; font-size: 14mm; color: #{S.NARANJA} }}
.pag {{ padding: 6mm 14mm 0 14mm }}
.fila {{ display: flex; gap: 8mm; margin-bottom: 6mm }}
.bloque {{ background: #fff; border: 0.6mm solid #{S.LINEA}; border-top: 2.2mm solid #{S.AZUL}; padding: 4mm 6mm; flex: 1 }}
.bloque h2 {{ font-size: 10.5mm; color: #{S.MARINO}; margin-bottom: 3mm }}
.bloque p, .bloque li {{ font-size: 8.2mm; line-height: 1.18; margin-bottom: 1.5mm }}
.v {{ border-top-color: #{S.VERDE} }} .n {{ border-top-color: #{S.NARANJA} }} .a {{ border-top-color: #{S.AZUL} }}
.fx {{ font-size: 14mm; font-weight: 700; color: #{S.AZUL}; text-align: center; letter-spacing: 1mm; margin: 1mm 0 1mm }}
.leyenda {{ font-size: 7.4mm; color: #{S.GRIS}; text-align: center; margin-bottom: 3mm }}
.chips {{ display: flex; gap: 4mm; margin-top: 3mm }}
.chip {{ flex: 1; background: #{S.CLARO}; border-left: 2mm solid #{S.NARANJA}; padding: 2mm 3mm; font-size: 7.6mm }}
.chip b {{ display: block; font-size: 9.5mm; color: #{S.MARINO} }}
.hueco {{ border: 0.9mm dashed #{S.NARANJA}; color: #{S.NARANJA}; font-weight: 700; display: flex; align-items: center; justify-content: center; text-align: center; font-size: 8mm; padding: 4mm; background: #FFF8F1 }}
.plan li {{ list-style: none; position: relative; padding-left: 12mm }}
.plan li:before {{ content: ''; position: absolute; left: 1mm; top: 2mm; width: 5.2mm; height: 5.2mm; border-radius: 50%; background: #{S.MARINO} }}
.plan li.p:before {{ background: #fff; border: 1.2mm solid #{S.VERDE} }}
.plan b {{ color: #{S.MARINO} }}
.equipo {{ display: flex; flex-wrap: wrap; gap: 3mm 6mm }}
.equipo div {{ width: 31%; font-size: 7.8mm; line-height: 1.15 }} .equipo b {{ color: #{S.AZUL} }}
.pie {{ position: absolute; left: 0; right: 0; bottom: 0; height: 33mm; background: #{S.MARINO}; color: #fff; padding: 3.5mm 14mm 0 20mm; font-size: 7.4mm; line-height: 1.2 }}
.pie:before {{ content: ''; position: absolute; left: 0; top: 0; bottom: 0; width: 6mm; background: #{S.NARANJA} }}
.pie b {{ color: #{S.NARANJA} }}
"""
    if RENDER_FINAL:
        render = f'<img src="{Path(RENDER_FINAL).as_posix()}" style="width:100%">'
    else:
        render = ('<div class="hueco" style="height:34mm; font-size:6.8mm">[PENDIENTE: imagen final del CanSat montado; mecanica/render/ aún no la tiene]</div>')
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Newton_CanSat: póster A2</title><style>{css}</style></head><body>
<div class="cab"><h1>¿Funciona igual un propulsor iónico cuando hay menos aire?</h1>
<div class="sub">CanSat Spain 2026-2027 · IES Isaac Newton · Madrid · 1.º de Bachillerato</div>
<div class="eq"><b>Newton_CanSat</b>Mentor: Andrés Cidoncha</div></div>
<div class="pag">
<div class="fila">
 <div class="bloque a" style="flex:1.05"><h2>Misión</h2>
  <p><b>Primaria.</b> El CanSat cae en paracaídas a unos 9 m/s (32 km/h). Mide temperatura, presión y humedad y las envía por radio cada segundo.</p>
  <p><b>Secundaria.</b> Un propulsor iónico se enciende y se apaga cada 2 s durante la caída. Medimos su corriente y su tensión.</p>
  <div class="chips"><div class="chip" style="flex:1.5; white-space:nowrap"><b>66 × 115 mm</b>una lata</div><div class="chip"><b>300-350 g</b>con paracaídas</div><div class="chip"><b>≤ 500 €</b>lo que vuela</div></div>
 </div>
 <div class="bloque n" style="flex:1.15"><h2>Hipótesis</h2>
  <div class="fx">T / I = d / μ</div>
  <div class="leyenda">T empuje · I corriente · d separación · μ movilidad de los iones</div>
  <p>Con menos aire, los iones chocan menos y μ sube. T/I debería <b>bajar en la misma proporción que la densidad</b>.</p>
  <p><b>Predicción (cálculo):</b> −9 a −10 % a 1.000 m; −14 a −16 % en la campana de vacío.</p>
  <p>Empuje previsto: 1-2 mN, unos 0,1-0,2 g (est.). No frena la caída: es un experimento de medida.</p>
 </div>
</div>
<div class="bloque v" style="margin-bottom:6mm"><h2>Esquema: cómo está hecho</h2>
 <div style="display:flex; gap:7mm; align-items:flex-start">
  <div style="flex:2.4">{esquema()}</div>
  <div style="flex:1; text-align:center">{render}
   <img src="corte.png" style="width:66%; margin-top:3mm; border:0.5mm solid #{S.LINEA}">
   <div class="leyenda" style="margin-top:1.5mm">Corte lateral (propuesta), dibujo de docs/img</div></div>
 </div></div>
<div class="fila">
 <div class="bloque a plan" style="flex:1.25"><h2>Plan <span style="font-size:7mm; color:#5B6770; font-weight:400">● oficial · ○ propuesta del equipo</span></h2><ul>
  <li><b>18 dic 2026:</b> PDR entregado</li>
  <li class="p"><b>Enero:</b> sensores, radio, ionizador y antena</li>
  <li class="p"><b>Febrero:</b> montaje, paracaídas, empuje y vacío</li>
  <li><b>Marzo:</b> CDR y ensayo general</li>
  <li><b>Marzo-abril:</b> lanzamiento de Madrid (por confirmar)</li>
  <li><b>30 abr y 12-13 may:</b> PLR y final nacional, si pasamos</li></ul>
  
 </div>
 <div class="bloque n" style="flex:1"><h2>Resultados <span style="font-size:7mm; color:#5B6770; font-weight:400">aún sin medidas</span></h2>
  <div class="hueco" style="height:20mm; margin-bottom:3mm">[PENDIENTE: empuje frente a densidad (balanza y campana)]</div>
  <div class="hueco" style="height:20mm; margin-bottom:3mm">[PENDIENTE: corriente y tensión en vuelo]</div>
  <div class="hueco" style="height:20mm">[PENDIENTE: velocidad de descenso medida]</div>
  
 </div>
 </div>
<div class="bloque v"><h2>Equipo</h2><div class="equipo">
  <div><b>Ricardo Junquera</b>: diseño 3D e integración</div><div><b>Jorge Lozano</b>: paracaídas y 3D</div><div><b>Mikel Piñón</b>: software y datos</div>
  <div><b>Agustín Ramos</b>: física del propulsor</div><div><b>Pablo Esteban</b>: misión primaria y presupuesto</div><div><b>Jaime Cebrián</b>: difusión y vídeo</div></div></div>
</div>
<div class="pie"><b>Seguridad:</b> la alta tensión solo se enciende con el mentor presente y, en vuelo, con permiso escrito de la organización. &nbsp;
<b>Datos:</b> las cifras con «est.» son estimaciones, no medidas nuestras. Todavía no hay resultados. <br>Fuentes: bases oficiales de CanSat Spain 2026-2027 y especificación del equipo (versión 3). Dibujos: equipo Newton_CanSat.</div>
</body></html>"""


def main():
    tmp = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix="poster_"))
    tmp.mkdir(parents=True, exist_ok=True)
    h = tmp / "poster.html"
    h.write_text(html(tmp), encoding="utf-8")
    pdf = RAIZ / "documentos" / "difusion" / "poster-a2.pdf"
    if pdf.exists():
        pdf.unlink()
    perfil = tmp / "perfil_edge"
    proc = subprocess.Popen([str(EDGE), "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={perfil}",
                             f"--print-to-pdf={pdf}", h.as_uri()], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(60):  # Edge a veces no termina solo despues de escribir el PDF
        time.sleep(1)
        if pdf.exists() and proc.poll() is not None:
            break
        if pdf.exists():
            time.sleep(2)
            break
    proc.kill()
    print(pdf, pdf.exists())


if __name__ == "__main__":
    main()
