"""Monta la escena en Blender y saca las imágenes. Se ejecuta DENTRO de Blender:
   blender -b --factory-startup -P render.py -- [--vistas 1,2,3] [--escala 25] [--muestras 64] [--blend]
"""
import argparse
import json
import math
import re
import sys
from pathlib import Path

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

AQUI = Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument("--vistas", default="")
ap.add_argument("--escala", type=int, default=25)
ap.add_argument("--muestras", type=int, default=64)
ap.add_argument("--blend", action="store_true")
ap.add_argument("--solo-rotulos", action="store_true")   # recoloca los rótulos sin volver a calcular la imagen
ar = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
U = 0.1   # 1 mm = 0,1 unidades de Blender

J = json.load((AQUI / "salida/escena.json").open(encoding="utf-8"))
D = np.load(AQUI / "salida/escena.npz")
G = J["g"]

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# ---------------------------------------------------------------- materiales
fs = (AQUI.parent / "cansat_piezas.fs").read_text(encoding="utf-8")
col = re.search(r"const COLORES = \[(.*?)\];", fs, re.S)
COLORES = [[float(x) for x in t.split(",")] for t in re.findall(r"\[([\d., ]+)\]", col[1])] if col else [[.8, .8, .8]] * 14
PIEZAS = [m["nombre"] for m in J["mallas"] if m["clase"] == "impresa" and not m["nombre"].endswith("(corte)")]


def lin(c):
    if isinstance(c, str):
        c = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]


def mat(nombre, c, rug=.45, metal=0., trans=0., coat=0., emis=0., alfa=1., spec=.5, capas=False):
    m = bpy.data.materials.get(nombre)
    if m:
        return m
    m = bpy.data.materials.new(nombre)
    if hasattr(m, "use_nodes") and not m.use_nodes:
        m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    c = lin(c)
    b.inputs["Base Color"].default_value = (*c, 1)
    b.inputs["Roughness"].default_value = rug
    b.inputs["Metallic"].default_value = metal
    b.inputs["Transmission Weight"].default_value = trans
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Specular IOR Level"].default_value = spec
    if emis:
        b.inputs["Emission Color"].default_value = (*c, 1)
        b.inputs["Emission Strength"].default_value = emis
    if alfa < 1:
        b.inputs["Alpha"].default_value = alfa
    if capas:   # capas de impresión de 0,2 mm
        co = nt.nodes.new("ShaderNodeNewGeometry")
        se = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(co.outputs["Position"], se.inputs[0])
        mu = nt.nodes.new("ShaderNodeMath")
        mu.operation = "MULTIPLY"
        mu.inputs[1].default_value = 2 * math.pi / (.2 * U)
        nt.links.new(se.outputs["Z"], mu.inputs[0])
        si = nt.nodes.new("ShaderNodeMath")
        si.operation = "SINE"
        nt.links.new(mu.outputs[0], si.inputs[0])
        no = nt.nodes.new("ShaderNodeTexNoise")
        no.inputs["Scale"].default_value = 3
        ad = nt.nodes.new("ShaderNodeMath")
        ad.operation = "ADD"
        nt.links.new(si.outputs[0], ad.inputs[0])
        nt.links.new(no.outputs[0], ad.inputs[1])
        bu = nt.nodes.new("ShaderNodeBump")
        bu.inputs["Strength"].default_value = .22
        bu.inputs["Distance"].default_value = .025 * U
        nt.links.new(ad.outputs[0], bu.inputs["Height"])
        nt.links.new(bu.outputs[0], b.inputs["Normal"])
    return m


M = {
    "fr4": ("2f6b3c", .4, 0, 0, .3), "estano": ("c9ccd0", .28, 1), "oro": ("d9b25a", .25, 1), "metal": ("c4c7cb", .25, 1), "metal_blindaje": ("b9bcc0", .33, 1),
    "acero": ("b5b8bc", .22, 1), "laton": ("c9a24e", .25, 1), "cobre": ("c67a4b", .25, 1), "niquel": ("bdbbb2", .22, 1), "aluminio": ("d4d6d9", .3, 1), "plata": ("d8d8d6", .3, 1),
    "nicrom": ("d8894a", .3, 1), "pcb_negra": ("17191c", .35, 0, 0, .4), "pcb_modulo": ("1d2126", .4, 0, 0, .3), "pcb_azul": ("1d4f91", .35, 0, 0, .4), "pcb_verde": ("1f6b45", .35, 0, 0, .4),
    "pcb_violeta": ("5a2c82", .35, 0, 0, .4), "plastico_negro": ("16171a", .45), "epoxi_negro": ("1b1c1f", .5), "serigrafia": ("f2f2ee", .6), "tinta": ("33363b", .6),
    "res_beige": ("d8c08c", .45, 0, 0, .3), "res_azul": ("4a86bd", .4, 0, 0, .3), "res_at": ("3f7fbf", .35, 0, 0, .4), "res_slim": ("2a4f86", .35, 0, 0, .4), "ferrita": ("3b3d42", .55), "vidrio_naranja": ("c8551e", .1, 0, .35, .5),
    "elco_funda": ("23305c", .35, 0, 0, .3), "elco_banda": ("c3cbd8", .4), "cer_naranja": ("d88a2b", .4, 0, 0, .3), "cer_azul": ("3d7fb8", .4, 0, 0, .3), "cer_smd": ("b09a78", .5),
    "ptc_amarillo": ("e2b01e", .45, 0, 0, .2), "pot_azul": ("2f6fc4", .4), "funda_celda": ("c43a78", .3, 0, 0, .4), "ceramica": ("cdbf9f", .5), "conector": ("ece9e0", .5), "microsd": ("202226", .4),
    "jumper_rojo": ("d02a22", .35, 0, 0, .3), "nailon": ("efece2", .35, 0, .25), "cuerda": ("e07a1c", .8),
    "led_rojo": ("e0261c", .12, 0, .55, 0, .25), "led_ambar": ("f0a21a", .12, 0, .55, 0, .25), "led_verde": ("28b34a", .12, 0, .55, 0, .25), "led_azul": ("2b5fe0", .3),
    "cable_rojo": ("cf2020", .42), "cable_negro": ("17181a", .42), "cable_naranja": ("ef7a1a", .42), "cable_marrón": ("6b4024", .42), "cable_amarillo": ("f0cd1e", .42), "cable_verde": ("2c9a45", .42),
    "cable_azul": ("2363c9", .42), "cable_blanco": ("f0f0ec", .42), "cable_violeta": ("7d3bb0", .42), "cable_gris": ("8d9196", .42), "cable_at": ("b51d1d", .3, 0, 0, .3), "cable_antena": ("3a3d42", .42),
    "puente": ("4a90d9", .4), "puente_negro": ("202124", .4),
    "banda_negro": ("111111", .4), "banda_marrón": ("6a3a1a", .4), "banda_rojo": ("c42020", .4), "banda_naranja": ("ea7a18", .4), "banda_amarillo": ("f0d020", .4), "banda_verde": ("2a9040", .4),
    "banda_azul": ("2050b0", .4), "banda_violeta": ("7a38a8", .4), "banda_gris": ("b8babd", .4), "banda_blanco": ("f0f0f0", .4), "banda_oro": ("b8923a", .3, .8),
}


def material(k, nombre=None):
    if k == "pla":
        i = PIEZAS.index(nombre.replace(" (corte)", ""))
        c = [.12 + .8 * x for x in COLORES[i % len(COLORES)]]
        return mat("PLA " + PIEZAS[i], c, .48, capas=True)
    return mat(k, *M[k])


def transparente(nombre, c, alfa):
    """Plástico translúcido sin refracción, para ver lo que hay dentro."""
    m = bpy.data.materials.get(nombre)
    if m:
        return m
    m = bpy.data.materials.new(nombre)
    if hasattr(m, "use_nodes") and not m.use_nodes:
        m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    a = nt.nodes.new("ShaderNodeBsdfTransparent")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (*lin(c), 1)
    b.inputs["Roughness"].default_value = .15
    f = nt.nodes.new("ShaderNodeLayerWeight")
    f.inputs["Blend"].default_value = .2
    r = nt.nodes.new("ShaderNodeMapRange")
    r.inputs["To Min"].default_value = alfa
    r.inputs["To Max"].default_value = min(1, alfa * 2 + .2)
    x = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(f.outputs["Facing"], r.inputs["Value"])
    nt.links.new(r.outputs[0], x.inputs[0])
    nt.links.new(a.outputs[0], x.inputs[1])
    nt.links.new(b.outputs[0], x.inputs[2])
    nt.links.new(x.outputs[0], o.inputs[0])
    return m


# ---------------------------------------------------------------- objetos
cols = {}
for k in ("impresas", "componentes", "cables", "puentes", "textos", "estudio"):
    cols[k] = bpy.data.collections.new(k)
    sc.collection.children.link(cols[k])
OB = []
for m in J["mallas"]:
    v, f = D[m["k"] + "v"] * U, D[m["k"] + "f"]
    me = bpy.data.meshes.new(m["nombre"])
    me.vertices.add(len(v))
    me.vertices.foreach_set("co", v.ravel())
    me.loops.add(f.size)
    me.loops.foreach_set("vertex_index", f.ravel())
    me.polygons.add(len(f))
    me.polygons.foreach_set("loop_start", np.arange(0, f.size, 3))
    me.polygons.foreach_set("loop_total", np.full(len(f), 3))
    me.update(calc_edges=True)
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(38))
    me.materials.append(material(m["mat"], m["nombre"]))
    ob = bpy.data.objects.new(m["nombre"], me)
    cols[{"impresa": "impresas", "componente": "componentes", "cable": "cables"}.get(m["clase"], "puentes")].objects.link(ob)
    OB.append((m, ob))
for i, t in enumerate(J["textos"]):
    cu = bpy.data.curves.new(f"texto {t['t']} {i}", "FONT")
    cu.body = t["t"]
    cu.size = t["tam"] * U * 1.25
    cu.offset = .012 * U * t["tam"]
    cu.materials.append(material(t["mat"]))
    ob = bpy.data.objects.new(cu.name, cu)
    a = np.array(t["M"])
    ob.matrix_world = Matrix([[*a[0][:3], a[0][3] * U], [*a[1][:3], a[1][3] * U], [*a[2][:3], a[2][3] * U], [0, 0, 0, 1]])
    cols["textos"].objects.link(ob)
    OB.append((dict(nombre=cu.name, clase="texto", ref=t["grupo"], grupo=t["grupo"], mat=t["mat"]), ob))
BASE = {ob.name: ob.matrix_world.copy() for _, ob in OB}

# ---------------------------------------------------------------- estudio
wd = bpy.data.worlds.new("mundo")
sc.world = wd
if hasattr(wd, "use_nodes") and not wd.use_nodes:
    wd.use_nodes = True
bg = next(n for n in wd.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (.86, .9, .96, 1)
bg.inputs[1].default_value = .55


def luz(nombre, pos, tam, w, c=(1, 1, 1), mira=(0, 0, 6)):
    l = bpy.data.lights.new(nombre, "AREA")
    l.shape, l.size, l.energy, l.color = "DISK", tam, w, c
    o = bpy.data.objects.new(nombre, l)
    o.location = pos
    o.rotation_euler = (Vector(mira) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    cols["estudio"].objects.link(o)
    return o


LUCES = [luz("principal", (-16, -22, 26), 12, 5200, (1, .97, .93)), luz("relleno", (24, -16, 14), 16, 2300, (.93, .96, 1)), luz("contra", (6, 24, 22), 10, 3600)]
LB = [(l.location.copy(), l.rotation_euler.copy()) for l in LUCES]
suelo = bpy.data.meshes.new("fondo")   # fondo de estudio: suelo que sube en curva
n, R = 24, 14
perf = [(-60, 0)] + [(40 + R * math.sin(t), R - R * math.cos(t)) for t in np.linspace(0, math.pi / 2, n)] + [(40 + R, 90)]
vs = [(x, y, z) for x in (-140, 140) for y, z in perf]
suelo.from_pydata(vs, [], [(i, i + 1, i + 1 + len(perf), i + len(perf)) for i in range(len(perf) - 1)])
suelo.shade_smooth()
suelo.materials.append(mat("fondo", "dfe3e8", .7, spec=.2))
sue = bpy.data.objects.new("fondo", suelo)
cols["estudio"].objects.link(sue)
cam = bpy.data.objects.new("camara", bpy.data.cameras.new("camara"))
cols["estudio"].objects.link(cam)
sc.camera = cam

sc.render.engine = "CYCLES"
pr = bpy.context.preferences.addons["cycles"].preferences
for tipo in ("OPTIX", "CUDA"):
    try:
        pr.compute_device_type = tipo
        pr.get_devices()
        for d in pr.devices:
            d.use = d.type == tipo
        if any(d.use for d in pr.devices):
            sc.cycles.device = "GPU"
            print("GPU:", tipo, [d.name for d in pr.devices if d.use])
            break
    except Exception as e:  # noqa: BLE001
        print(tipo, e)
sc.cycles.samples = ar.muestras
sc.cycles.adaptive_threshold = .015
sc.cycles.use_denoising = True
sc.cycles.denoiser = "OPENIMAGEDENOISE"
sc.cycles.max_bounces = 10
sc.cycles.transparent_max_bounces = 24
sc.view_settings.view_transform = "AgX"
for look in ("AgX - Medium High Contrast", "Medium High Contrast"):
    try:
        sc.view_settings.look = look
        break
    except TypeError:
        pass
sc.view_settings.exposure = .15
sc.render.image_settings.file_format = "PNG"

EXT = ("Cuerda del paracaídas", "Mosquetón", "Giratorio")


def limpia():
    for m, ob in OB:
        ob.matrix_world = BASE[ob.name]
        ob.hide_render = m["nombre"].endswith("(corte)")
        ob.hide_viewport = False
        if ob.type == "MESH":
            ob.data.materials[0] = material(m["mat"], m["nombre"])
    sue.hide_render = False
    sue.location = (0, 0, 0)
    sue.rotation_euler = (0, 0, 0)


def quita(f):
    for m, ob in OB:
        if f(m):
            ob.hide_render = True


def ancla(refs, p):
    """Punto visible de esas referencias para el rótulo: p si la cámara lo ve; si no, el centro de lo que se ve."""
    dg = bpy.context.evaluated_depsgraph_get()
    o = cam.matrix_world.translation
    eje = -(cam.matrix_world.to_3x3() @ Vector((0, 0, 1)))
    suyos = {ob.name for m, ob in OB if m["ref"] in refs and ob.type == "MESH" and not ob.hide_render}

    def ve(q):
        q = Vector([float(x) for x in q]) * U
        s = world_to_camera_view(sc, cam, q)
        if not (.02 < s.x < .98 and .03 < s.y < .97):
            return None
        ini = q - eje * 200 if cam.data.type == "ORTHO" else o
        ok, h, _, _, ob, _ = sc.ray_cast(dg, ini, (q - ini).normalized())
        return (s.x, 1 - s.y) if ok and ob.name in suyos else None
    r = ve(p)
    if r:
        return r
    v = []
    for m, ob in OB:
        if ob.name in suyos:
            w = np.array(ob.matrix_world)
            t = D[m["k"] + "v"][D[m["k"] + "f"]].mean(1) @ w[:3, :3].T + w[:3, 3] / U
            v += [r for r in map(ve, t[::max(1, len(t) // 1500)]) if r]
    if not v:
        return None
    v = np.array(v)
    return tuple(v[np.argmin(np.linalg.norm(v - np.median(v, 0), axis=1))])


def vista(nombre, az, el, centro, alto, res, etiquetas=(), titulo="", orto=False, focal=85, giro_luz=True, notas=()):
    """Cámara a un azimut y elevación; 'alto' es lo que cabe en vertical, en mm."""
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
    c = Vector(centro) * U
    cam.data.sensor_fit = "VERTICAL"
    cam.data.sensor_height = 24
    cam.data.lens = focal
    dist = alto * U / 2 / (12 / focal)
    cam.data.type = "ORTHO" if orto else "PERSP"
    cam.data.ortho_scale = alto * U * max(1, res[0] / res[1])
    cam.data.clip_start, cam.data.clip_end = .1, 2000
    cam.location = c + d * dist
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    g = Matrix.Rotation(a + math.pi / 2, 4, "Z")
    for l, (p, r) in zip(LUCES, LB):
        q = p.copy() + Vector((0, 0, c.z - 6))
        l.location = g @ q
        l.rotation_euler = (c - l.location).to_track_quat("-Z", "Y").to_euler()
    sue.rotation_euler = (0, 0, a + math.pi / 2)
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = ar.escala
    sal = AQUI / ("imagenes" if ar.escala == 100 else "salida/pruebas")
    crudo = AQUI / "salida" / "crudas"
    crudo.mkdir(parents=True, exist_ok=True)
    sal.mkdir(parents=True, exist_ok=True)
    bpy.context.view_layer.update()
    et = []
    for m, ob in OB:   # el rayo de los rótulos no choca con lo oculto ni con lo translúcido
        ob.hide_viewport = ob.hide_render or ob.type != "MESH" or ob.data.materials[0].name.startswith("translúcido")
    bpy.context.view_layer.update()
    for t, p, refs, *k in etiquetas:
        q = world_to_camera_view(sc, cam, Vector([float(x) for x in p]) * U)
        x, y = q.x, 1 - q.y
        if refs:
            r = ancla(refs, p)
            if r is None:
                print("AVISO no se ve:", nombre, t, flush=True)
            else:
                x, y = r
        et.append(dict(t=t, x=x, y=y, negrita=bool(k)))
    json.dump(dict(etiquetas=et, titulo=titulo, notas=list(notas), destino=str(sal / f"{nombre}.png")), (crudo / f"{nombre}.json").open("w", encoding="utf-8"), ensure_ascii=False)
    sc.render.filepath = str(crudo / f"{nombre}.png")
    if not ar.solo_rotulos:
        bpy.ops.render.render(write_still=True)
    print("HECHA", nombre, flush=True)


def centro(*refs, clase=None):
    """Centro de la caja que envuelve a esas referencias (en mm), donde estén ahora."""
    lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    for m, ob in OB:
        if ob.type == "MESH" and m["ref"] in refs and not m["nombre"].endswith("(corte)") and (clase is None or m["clase"] == clase):
            w = np.array(ob.matrix_world)
            v = D[m["k"] + "v"] @ w[:3, :3].T + w[:3, 3] / U
            lo, hi = np.minimum(lo, v.min(0)), np.maximum(hi, v.max(0))
    return (lo + hi) / 2


exec((AQUI / "vistas.py").read_text(encoding="utf-8"))
elegidas = [v for v in ar.vistas.split(",") if v] or list(VISTAS)
for v in elegidas:
    limpia()
    VISTAS[v]()
if ar.blend:
    limpia()
    bpy.ops.wm.save_as_mainfile(filepath=str(AQUI / "cansat.blend"), compress=True)
    print("BLEND", (AQUI / "cansat.blend").stat().st_size / 1e6, "MB")
