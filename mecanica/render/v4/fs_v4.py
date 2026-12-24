"""Escribe y comprueba ../../cansat_piezas_v4.fs (las piezas de la v4 en FeatureScript).

    python fs_v4.py            pone al día los parámetros del .fs con los números de piezas_v4.py y después lo comprueba
    python fs_v4.py comprobar  solo lo comprueba

NO es una compilación en Onshape. La comprobación traduce el .fs a JavaScript, lo ejecuta con Node (con unas pocas
funciones de Onshape imitadas), rehace las piezas con manifold3d y las compara con las de piezas_v4.py, que son las que
han pasado las pruebas de choques, montaje y resistencia. También mira que no se repita ningún identificador, que los
de un mismo grupo vayan seguidos (Onshape lo exige) y que los tipos de los argumentos sean los declarados.
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

import piezas_v4 as pz
from piezas_v4 import AQUI, G, Cotas, m3

FS = AQUI.parent.parent / "cansat_piezas_v4.fs"
S, M = "supuesto", "PENDIENTE DE MEDIR"
P = Cotas()


def tabla():
    """(grupo, [(clave, valor, unidad, texto, etiqueta)])"""
    g = []
    A = lambda nombre, *f: g.append((nombre, f))
    A("Cuerpo y tapas",
      ("Re", P.Re, "mm", "Radio exterior del cuerpo", ""), ("Ri", P.Ri, "mm", "Radio interior del cuerpo", ""), ("Rlid", P.Rlid, "mm", "Radio de las piezas que entran en el cuerpo", S),
      ("Resq", P.Resq, "mm", "Radio del nucleo", S), ("zBase", P.zBase, "mm", "Grosor del suelo", ""), ("zSep0", P.zSep0, "mm", "Separador: cara de abajo", ""), ("zSep1", P.zSep1, "mm", "Separador: cara de arriba", ""),
      ("zTapa0", P.zTapa0, "mm", "Tapa superior: cara de abajo", ""), ("zTapa1", P.zTapa1, "mm", "Tapa superior: cara de arriba", ""), ("zTot", P.zTot, "mm", "Altura total del cuerpo", ""), ("rLabio", P.rLabio, "mm", "Radio interior del labio del cuerpo", S))
    A("Varillas de acero M3",
      ("rv", P.rv, "mm", "Distancia de las varillas al eje", S), ("dv", P.dv, "mm", "Diametro de la varilla (solo referencia)", ""), ("dagv", P.dagv, "mm", "Diametro del agujero de la varilla", S), ("afT", P.afT, "mm", "Tuerca M3: distancia entre caras", ""),
      ("hT", P.hT, "mm", "Tuerca M3: altura", ""), ("zVar0", P.zVar0, "mm", "Extremo de abajo de la varilla", S), ("zVar1", P.zVar1, "mm", "Extremo de arriba de la varilla (solo referencia)", S), ("rFundaV", P.rFundaV, "mm", "Radio de la columna aislante de la varilla", S),
      ("zCubo", P.zCubo, "mm", "Altura de la columna aislante", S), ("rCubo", P.rCubo, "mm", "Radio medio del refuerzo conico del separador", S))
    A("Conducto y propulsor",
      ("zHilo", P.zHilo, "mm", "Altura del hilo", ""), ("zAnillo", P.zAnillo, "mm", "Altura del centro del anillo", ""), ("lado", P.lado, "mm", "Lado del hexagono del hilo", ""), ("anchoMarco", P.anchoMarco, "mm", "Marco del hilo: ancho", S),
      ("grosorMarco", P.grosorMarco, "mm", "Marco del hilo: grosor", S), ("altoClavija", P.altoClavija, "mm", "Clavijas del hilo: altura", S), ("dClavija", P.dClavija, "mm", "Clavijas del hilo: diametro", S), ("rNylon", P.rNylon, "mm", "Varillas de nailon: distancia al eje", S),
      *[(f"angNylon{i + 1}", a, "gr", f"Varilla de nailon {i + 1}: angulo", S) for i, a in enumerate(P.angNylon)],
      ("rAnillo", P.rAnillo, "mm", "Radio medio del anillo", ""), ("dTuboAnillo", P.dTuboAnillo, "mm", "Diametro del tubo del anillo", ""), *[(f"angSalida{i + 1}", a, "gr", f"Salida de aire {i + 1}: angulo", S) for i, a in enumerate(P.angSalidas)],
      ("anchoSalida", P.anchoSalida, "mm", "Salidas de aire: ancho", ""), ("altoSalida", P.altoSalida, "mm", "Salidas de aire: alto", ""), ("zSalida", P.zSalida, "mm", "Salidas de aire: altura", ""), ("margenDef", P.margenDef, "mm", "Laberinto: margen a cada lado", S),
      ("rRej", P.rRej, "mm", "Rejilla: radio", S), ("pasoRej", P.pasoRej, "mm", "Rejilla: distancia entre ranuras", S), ("ranRej", P.ranRej, "mm", "Rejilla: ancho de las ranuras", S), ("gNervio", P.gNervio, "mm", "Rejilla: altura de los nervios", S),
      ("rDef", P.rDef, "mm", "Laberinto: radio exterior", S), ("gDef", P.gDef, "mm", "Laberinto: grosor", S), ("gPuntal", P.gPuntal, "mm", "Puntales del separador: grosor", S), ("aPuntal", P.aPuntal, "mm", "Puntales del separador: ancho", S),
      ("xW46", P.xW46, "mm", "Canal del cable del anillo: x", S), ("dW46", P.dW46, "mm", "Canal del cable del anillo: diametro", M), ("xHV", P.xHV, "mm", "Bajada del cable de alta tension: x", S), ("dHV", P.dHV, "mm", "Bajada del cable de alta tension: diametro", M),
      ("dEnchufe", P.dEnchufe, "mm", "Enchufe torneado del hilo: diametro", M))
    A("Caja de alta tension",
      ("xBox1", P.xBox1, "mm", "Caja: cara hacia la celda (x)", S), ("yBox", P.yBox, "mm", "Caja: semiancho exterior", S), ("xCam0", P.xCam0, "mm", "Hueco del generador: x menor", S), ("xCam1", P.xCam1, "mm", "Hueco del generador: x mayor", S),
      ("yCam", P.yCam, "mm", "Hueco del generador: semiancho", S), ("xCanal1", P.xCanal1, "mm", "Canal de R30 y R31: x mayor", S), ("rCanal", P.rCanal, "mm", "Canal de R30 y R31: radio exterior", S), ("zComp1", P.zComp1, "mm", "Techo del hueco de R33 a R35", S),
      ("zGen0", P.zGen0, "mm", "Suelo del generador", S), ("zGen1", P.zGen1, "mm", "Techo del hueco del generador", S), ("zBox1", P.zBox1, "mm", "Borde de la caja", S), ("zTapaCaja", P.zTapaCaja, "mm", "Cara de arriba de la tapa de la caja", S),
      ("zChim", P.zChim, "mm", "Borde del canal de R30 y R31", S), ("ranura", P.ranura, "mm", "Profundidad de la ranura del separador", S),
      ("genL", 42.0, "mm", "Generador: largo (solo referencia)", M), ("genA", 25.0, "mm", "Generador: ancho (solo referencia)", M), ("genF", 21.0, "mm", "Generador: fondo (solo referencia)", M))
    A("Celda y placas",
      ("cx", P.cx, "mm", "Celda: posicion x", S), ("rCelda", P.rCelda, "mm", "Celda: radio con su funda", M), ("hCelda", P.hCelda, "mm", "Celda: holgura", S), ("pCuna", P.pCuna, "mm", "Celda: pared de la cuna", S), ("zCelda0", P.zCelda0, "mm", "Celda: altura de abajo (solo referencia)", S),
      ("zCelda1", P.zCelda1, "mm", "Celda: altura de arriba", M), ("xPlaca0", P.xPlaca0, "mm", "Pared de U1 y BME280: x menor", S), ("xPlaca1", P.xPlaca1, "mm", "Pared de U1 y BME280: x mayor", S), ("yIn", P.yIn, "mm", "Placas: cara interior (y)", S),
      ("gPl", P.gPl, "mm", "Placas: grosor", M), ("wPl", P.wPl, "mm", "Placas: ancho", S), ("altoPl", P.filas * G, "mm", "Placas: alto", S), ("zPl0", P.zPl0, "mm", "Placas: borde de abajo", S))
    A("Modulos",
      *[(f"gps{k}", v, "mm", f"GPS: {t}", e) for k, v, t, e in zip("XYLWH", P.gps, ("posicion x", "posicion y", "largo", "ancho", "alto"), (S, S, "", "", "")) if k != "Y"],
      ("sdX", P.sd[0], "mm", "microSD: posicion x", S), ("sdL", P.sd[2], "mm", "microSD: largo", M), ("sdW", P.sd[3], "mm", "microSD: ancho", M), ("zSd", P.zSd, "mm", "microSD: altura", S),
      ("zBme", P.zBme, "mm", "BME280: altura", S), ("bmeL", P.bme[0], "mm", "BME280: largo", M), ("bmeW", P.bme[1], "mm", "BME280: ancho", M), ("zU1", P.zU1, "mm", "Proteccion U1: altura", S), ("u1W", P.u1[1], "mm", "Proteccion U1: ancho", M))
    A("Agujeros de la tapa superior",
      *[(f"{n}{k}", v, "mm", f"{t}: {k.lower()}", S) for n, q, t in (("s1", P.s1, "Interruptor S1"), ("s2", P.s2, "Interruptor S2"), ("d2", P.d2, "LED D2"), ("d3", P.d3, "LED D3"), ("d10", P.d10, "LED D10"), ("bz", P.bz, "Zumbador"), ("j1", P.j1, "Tapon J1"), ("ant", P.ant, "Antena"), ("usb", P.usb, "USB")) for k, v in zip("XY", q)],
      ("swL", P.sw[0], "mm", "Interruptores: largo", M), ("swA", P.sw[1], "mm", "Interruptores: ancho", M), ("rLed", P.rLed, "mm", "LED: radio", ""), ("rBz", P.rBz, "mm", "Zumbador: radio", ""), ("j1ang", P.j1ang, "gr", "Tapon J1: giro", S),
      ("usbL", P.usbA[0], "mm", "Paso del USB: largo", M), ("usbA", P.usbA[1], "mm", "Paso del USB: ancho", M), *[(f"angTor{i + 1}", a, "gr", f"Tornillo {i + 1} de la tapita: angulo", S) for i, a in enumerate(P.angTor)],
      ("rTor", P.rTor, "mm", "Tornillos de la tapita: distancia al eje de la celda", S), ("dTor", P.dTor, "mm", "Tornillos de la tapita: diametro del agujero", S))
    return g


def num(v):
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def bloques():
    """Los tres trozos del .fs que salen de la tabla."""
    T = tabla()
    todo = [f for _, fs in T for f in fs]
    U = {"mm": "millimeter", "gr": "degree"}
    d = ",\n".join(f'    "{k}" : {num(v)} * {U[u]}' for k, v, u, *_ in todo)
    listas = {"angNylon": 4, "angSalida": 6, "angTor": 2}
    n = []
    for k, v, u, *_ in todo:
        r = re.sub(r"\d$", "", k)
        if r in listas:
            if k.endswith("1"):
                n.append(f'        "{r + "s" if r == "angSalida" else r}" : [' + ", ".join(f"d.{r}{i + 1} / degree" for i in range(listas[r])) + "]")
        else:
            n.append(f'        "{k}" : d.{k} / {U[u]}')
    o = []
    for g, fs in T:
        o.append(f'        annotation {{ "Group Name" : "{g}", "Collapsed By Default" : true }}\n        {{')
        for k, v, u, t, e in fs:
            o.append(f'            annotation {{ "Name" : "{t}{f" [{e}]" if e else ""}" }}')
            if u == "gr":
                o.append(f"            isAngle(definition.{k}, {{ (degree) : [-360, {num(v)}, 360] }} as AngleBoundSpec);")
            else:
                pos = v < 0 or re.search(r"[XY]$|^x", k)
                o.append(f"            isLength(definition.{k}, {{ (millimeter) : [{-100 if pos else 0}, {num(v)}, {100 if pos else 200}] }} as LengthBoundSpec);")
        o.append("        }")
    return dict(DEFECTOS=d + ",\n" + '    "mostrarReferencias" : false', NUMEROS=",\n".join(n), INTERFAZ="\n".join(o))


def escribe():
    t = FS.read_text(encoding="utf-8")
    for k, b in bloques().items():
        t, n = re.subn(rf"(// <{k}>[^\n]*\n).*?(\n *// </{k}>)", lambda m: m[1] + b + m[2], t, flags=re.S)
        assert n == 1, k
    FS.write_text(t, encoding="utf-8", newline="\n")


# ------------------------------------------------------------------------------------------------ imitación de Onshape
IMITA = r"""
const millimeter = 1, degree = Math.PI / 180, kilogram = 1, meter = 1000;
const {abs, sqrt, floor, cos, sin, tan, acos, atan2, min, max} = Math;
const EntityType = {BODY: 'BODY'}, BooleanOperationType = {UNION: 'U', SUBTRACTION: 'S', INTERSECTION: 'I'}, BoundingType = {BLIND: 'BLIND'};
const vivos = [], usados = new Set(), abiertos = []; let nOps = 0;
const dentro = (x, p) => x === p || x.startsWith(p + '/');
function usa(id) {
  if (usados.has(id)) throw Error('identificador repetido ' + id);
  usados.add(id); nOps++;
  // los identificadores con el mismo padre tienen que ir seguidos
  const partes = id.split('/');
  for (let i = 1; i < partes.length; i++) {
    const p = partes.slice(0, i).join('/');
    if (cerrados.has(p)) throw Error('se vuelve a usar un grupo ya cerrado: ' + p + ' en ' + id);
  }
  for (const a of [...abiertos]) if (!dentro(id, a)) { cerrados.add(a); abiertos.splice(abiertos.indexOf(a), 1); }
  for (let i = 1; i < partes.length; i++) { const p = partes.slice(0, i).join('/'); if (!abiertos.includes(p)) abiertos.push(p); }
}
const cerrados = new Set();
const Q = f => ({esQuery: true, f});
const qCreatedBy = (id, t) => Q(() => vivos.filter(b => dentro(b.id, id)));
const qUnion = l => Q(() => [...new Set(l.flatMap(q => q.f()))]);
const qNothing = () => Q(() => []);
const qSubtraction = (a, b) => Q(() => { const y = b.f(); return a.f().filter(x => !y.includes(x)); });
const evaluateQuery = (c, q) => q.f().map(b => Q(() => vivos.includes(b) ? [b] : []));
const quita = l => { for (const b of l) vivos.splice(vivos.indexOf(b), 1); };
const crea = (id, e) => { usa(id); vivos.push({id, e}); };
const vector = (...v) => { const r = [...v]; r.valueOf = () => { throw Error('vector'); }; return r; };
const porV = v => v;
const plane = (o, n, x) => ({o, n, x}), line = (o, d) => ({o, d});
const rotationAround = (l, a) => { if (l.d[2] !== 1) throw Error('eje'); return {cx: l.o[0], cy: l.o[1], a}; };
function fCuboid(c, id, d) { crea(id, ['caja', ...d.corner1, ...d.corner2]); for (let i = 0; i < 3; i++) if (!(d.corner1[i] < d.corner2[i])) throw Error('caja vacia ' + id); }
function fCylinder(c, id, d) { if (!(d.radius > 0)) throw Error('radio ' + id); crea(id, ['cil', ...d.bottomCenter, ...d.topCenter, d.radius, d.radius]); }
function fCone(c, id, d) { crea(id, ['cil', ...d.bottomCenter, ...d.topCenter, d.bottomRadius, d.topRadius]); }
function newSketchOnPlane(c, id, d) { usa(id); return {id, z: d.sketchPlane.o[2], p: null}; }
const croquis = {};
function skPolyline(s, n, d) { s.p = d.points; const a = d.points[0], b = d.points.at(-1); if (a[0] !== b[0] || a[1] !== b[1]) throw Error('contorno abierto'); }
function skSolve(s) { croquis[s.id] = s; vivos.push({id: s.id, e: ['croquis']}); }
const qSketchRegion = id => ({region: id});
function opExtrude(c, id, d) { const s = croquis[d.entities.region]; crea(id, ['prisma', s.z, d.endDepth, s.p.slice(0, -1).map(q => [q[0], q[1]])]); }
function opDeleteBodies(c, id, d) { usa(id); const l = d.entities.f(); if (!l.length) throw Error('nada que borrar ' + id); quita(l); }
function opTransform(c, id, d) { usa(id); const l = d.bodies.f(); if (!l.length) throw Error('nada que girar ' + id); for (const b of l) b.e = ['giro', d.transform.cx, d.transform.cy, d.transform.a, b.e]; }
function opBoolean(c, id, d) {
  const t = d.tools.f();
  if (t.some(b => b.e[0] === 'croquis')) throw Error('croquis suelto en ' + id);
  if (d.operationType === 'S') {
    const o = d.targets.f(); if (o.some(b => t.includes(b))) throw Error('una herramienta es tambien objetivo ' + id);
    usa(id); quita(t); for (const b of o) b.e = ['resta', b.e, ...t.map(x => x.e)];
  } else {
    if (t.length < 2) throw Error('hacen falta dos cuerpos ' + id);
    quita(t); crea(id, [d.operationType === 'U' ? 'une' : 'corta', ...t.map(x => x.e)]);
  }
}
const size = l => l.length, append = (l, x) => [...l, x], concatenateArrays = l => l.flat();
const toString = x => String(x), roundToPrecision = (x, n) => Number(x.toFixed(n));
const TIPOS = {number: x => typeof x === 'number' && isFinite(x), string: x => typeof x === 'string', Id: x => typeof x === 'string', boolean: x => typeof x === 'boolean', array: Array.isArray, map: x => typeof x === 'object', Query: x => x && x.esQuery, Context: x => x === CTX, Vector: Array.isArray, Sketch: x => !!x};
const CTX = {};
function T(f, n, t, x) { if (!TIPOS[t](x)) throw Error(`${f}: ${n} no es ${t}`); }
let PIEZAS, REFS, AVISOS;
"""


def a_js(t):
    """Traduce la parte de FeatureScript que usa este archivo."""
    t = re.sub(r"//[^\n]*", "", t.split("const COLORES")[1].split("annotation { \"Feature Type Name\"")[0])
    t = "const COLORES" + t
    assert not re.search(r"(?<![\d\w])\.\d", t), "número sin cero delante"
    ini = t.index("function analizar(")
    fin = t.index("function crearPiezas(")
    t = t[:ini] + "function analizar(context, piezas, refs, avisos) { PIEZAS = piezas; REFS = refs; AVISOS = avisos; return ''; }\n" + t[fin:]
    ini = t.index("function ponerPropiedades(")
    fin = t.index("function nombreDe(")
    fin2 = t.index("function n2(")
    t = t[:ini] + "function ponerPropiedades() {}\n" + t[fin2:]

    def cab(m):
        ps = [p.strip().split(" is ") for p in m[2].split(",")] if m[2].strip() else []
        return f"function {m[1]}({', '.join(p[0] for p in ps)})\n{{ " + " ".join(f"T('{m[1]}', '{p[0]}', '{p[1]}', {p[0]});" for p in ps if len(p) == 2)
    t = re.sub(r"function (\w+)\(([^)]*)\)(?: returns \w+)?\s*\{", cab, t)
    t = re.sub(r'\+ "', '+ "/', t)
    t = re.sub(r'\+ \("', '+ ("/', t)
    t = t.replace(" ~ ", " + ").replace("var ", "let ")
    t = re.sub(r"for \(let (\w+) in ", r"for (let \1 of ", t)
    t = re.sub(r"(vector\([^()]*(?:\([^()]*\)[^()]*)*\)) \* millimeter", r"\1", t)
    return t


def solido(e, g=0.0):
    """Rehace con manifold3d el árbol de operaciones que ha salido del .fs."""
    k = e[0]
    if k == "caja":
        return pz.caja(e[1], e[4], e[2], e[5], e[3], e[6])
    if k == "cil":
        return pz.cil(e[1:4], e[4:7], e[7], e[8])
    if k == "prisma":
        p = np.array(e[3])
        a = np.sum(p[:, 0] * np.roll(p[:, 1], -1) - p[:, 1] * np.roll(p[:, 0], -1))
        return m3.Manifold.extrude(m3.CrossSection([p if a > 0 else p[::-1]]), e[2]).translate((0, 0, e[1]))
    if k == "giro":
        return solido(e[4]).translate((-e[1], -e[2], 0)).rotate((0, 0, float(np.degrees(e[3])))).translate((e[1], e[2], 0))
    h = [solido(x) for x in e[1:]]
    if k == "une":
        return pz.une(h)
    r = h[0]
    for x in h[1:]:
        r = r - x if k == "resta" else r ^ x
    return r


def ejecuta(texto):
    js = IMITA + a_js(texto) + """
const P = aNumeros(DEFECTOS);
crearPiezas(CTX, 'F', P, true);
const saca = l => l.map(p => ({nombre: p.nombre, cuerpos: p.q.f().map(b => b.e)}));
process.stdout.write(JSON.stringify({ops: nOps, piezas: saca(PIEZAS), refs: saca(REFS), avisos: AVISOS, sueltos: vivos.length}));
"""
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "fs.js"
        f.write_text(js, encoding="utf-8")
        r = subprocess.run(["node", str(f)], capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        raise SystemExit("  MAL: el .fs no se ejecuta\n" + "\n".join(x for x in r.stderr.splitlines() if x.strip())[:1500])
    return json.loads(r.stdout)


def comprueba(texto=None, habla=True):
    t = texto or FS.read_text(encoding="utf-8")
    di = print if habla else (lambda *a: None)
    fallos = []
    if any(ord(c) > 126 for l in t.splitlines() if "annotation" in l for c in l):
        fallos.append("hay anotaciones con letras que no son ASCII")
    for a, b in ("()", "{}", "[]"):
        s = re.sub(r"//[^\n]*", "", t)
        if s.count(a) != s.count(b):
            fallos.append(f"no cuadran los {a}{b}")
    b = bloques()
    for k in b:
        if not re.search(rf"// <{k}>[^\n]*\n{re.escape(b[k])}\n", t):
            fallos.append(f"el bloque {k} no coincide con piezas_v4.py")
    r = ejecuta(t)
    ref = pz.crear(P)
    hechas = []
    for (n, m), p in zip(ref, r["piezas"], strict=True):
        s = pz.une([solido(e) for e in p["cuerpos"]])
        dif = (s - m).volume() + (m - s).volume()
        c = [x for x in s.decompose() if x.volume() > .01]
        ok = dif < 4.0 and len(c) == 1 and len(p["cuerpos"]) == 1
        di(f"  {p['nombre']:32s} {s.volume() / 1000:6.2f} cm3; modelo {m.volume() / 1000:6.2f}; diferencia {dif:6.3f} mm3; cuerpos {len(c)} {'' if ok else '  <-- MAL'}")
        if not ok:
            fallos.append(p["nombre"])
            for q in ((s - m), (m - s)):
                for x in sorted(q.decompose(), key=lambda x: -x.volume())[:3]:
                    if x.volume() > .3:
                        di("      ", round(x.volume(), 2), np.round(x.bounding_box(), 1))
        hechas.append((p["nombre"], s))
    for x in r["refs"]:
        s = solido(x["cuerpos"][0])
        for n, m in hechas:
            if (v := (s ^ m).volume()) > .01:
                fallos.append(f"{x['nombre']} choca con {n} ({v:.2f} mm3)")
    if any("NO VALE" in a for a in r["avisos"]):
        fallos.append("una pared de alta tensión baja de 3 mm")
    di(f"  {r['ops']} operaciones, {len(r['refs'])} cuerpos de referencia; {len(b['INTERFAZ'].split('annotation')) - 1 - len(tabla())} parámetros")
    di("  BIEN: el .fs da las mismas piezas (sin compilar en Onshape)" if not fallos else "  MAL: " + "; ".join(fallos))
    return fallos


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "comprobar" not in sys.argv:
        escribe()
    malo = comprueba()
    if not malo:
        # la comprobación tiene que saltar si alguien toca el .fs
        t = FS.read_text(encoding="utf-8")
        for que, a, b in (("un número cambiado", "P.Ri - 1.12", "P.Ri - 3.12"), ("un agujero que falta", 'h = append(h, cilZ(context, idp + "an"', 'var nada = append(h, cilZ(context, idp + "an"'), ("un parámetro distinto", '"yBox" : 13.8', '"yBox" : 13.5')):
            assert t.count(a) == 1, a
            try:
                f = comprueba(t.replace(a, b), False)
            except SystemExit:
                f = ["no se ejecuta"]
            print(f"  sabotaje «{que}»: {'detectado' if f else 'NO DETECTADO'}")
            malo += [] if f else [que]
    sys.exit(bool(malo))
