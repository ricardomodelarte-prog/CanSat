"""Saca los fotogramas 3D del vídeo, sin fondo ni rótulos. Se ejecuta DENTRO de Blender:
   blender -b --factory-startup -P render_video.py -- --salida CARPETA [--desde 0] [--hasta 1620] [--paso 1] [--escala 100] [--muestras 48]

La escena es la de ../v4-pcb (render_pcb.py): mismas mallas, luces y materiales. Aquí solo se mueven las piezas según guion_video.py, se cambian
los colores del plástico por los de la presentación y se dibuja el paracaídas abierto. Los fotogramas que ya existen se saltan: se puede parar y seguir.
"""
import math
import sys
import time
from pathlib import Path

VIDEO = Path(__file__).resolve().parent
PCB = VIDEO.parent / "v4-pcb"
mios = sys.argv[sys.argv.index("--") + 1:]
sys.argv = [sys.argv[0], "--", "--vistas", "ninguna"]     # render.py prepara la escena; al no existir esa vista, se para justo antes de sacar imágenes
__file__ = str(PCB / "render_pcb.py")
try:
    exec(compile((PCB / "render_pcb.py").read_text(encoding="utf-8"), "render_pcb.py", "exec"))
except KeyError as e:
    assert e.args == ("ninguna",), e
sys.path.insert(0, str(VIDEO))
import argparse  # noqa: E402

import guion_video as g  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--salida", type=Path, required=True)
ap.add_argument("--desde", type=int, default=0)
ap.add_argument("--hasta", type=int, default=g.N3D)
ap.add_argument("--paso", type=int, default=1)
ap.add_argument("--fotogramas", default="")               # una lista suelta, para pruebas
ap.add_argument("--escala", type=int, default=100)
ap.add_argument("--muestras", type=int, default=48)
o = ap.parse_args(mios)
o.salida = o.salida.resolve()
o.salida.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- ajustes de imagen
sc.render.film_transparent = True
sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = g.W, g.H, o.escala
sc.render.image_settings.color_mode = "RGBA"
sc.render.image_settings.compression = 30
sc.cycles.samples = o.muestras
sc.cycles.denoising_use_gpu = True
sc.cycles.max_bounces = 6
sc.view_settings.view_transform = "Khronos PBR Neutral"    # respeta los colores de la presentación
sc.view_settings.look = "None"
sc.view_settings.exposure = 0
sue.hide_render = True
bg.inputs[0].default_value = (1, 1, 1, 1)
bg.inputs[1].default_value = .6

# colores de tools/difusion/estilo.py. El color del plástico no está decidido: es solo para distinguir las piezas.
PLASTICO = {"Cuerpo (funda)": "C3CCD7", "Tapa superior": "AEB9C7", "Tapita de la celda": "1F7A8C", "Base del conducto": "E07A1F", "Soporte del hilo": "1F7A8C", "Separador": "2F9AB0",
            "Núcleo": "2C66A0", "Tapa de la caja de alta tensión": "1F4E79"}
principled = lambda m: next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
for n, c in PLASTICO.items():
    principled(material("pla", n)).inputs["Base Color"].default_value = (*lin(c), 1)

# ---------------------------------------------------------------- piezas colgadas de su grupo
todo = bpy.data.objects.new("todo", None)
sc.collection.objects.link(todo)
EMP = {}
for k in g.GRUPOS:
    EMP[k] = bpy.data.objects.new("grupo " + k, None)
    sc.collection.objects.link(EMP[k])
    EMP[k].parent = todo
PZ = {k: [] for k in g.GRUPOS}


def parte(me, dentro, nombre):
    """Copia de una malla solo con los triángulos cuyo centro cumple la condición."""
    v = np.array([p.co for p in me.vertices])
    f = np.array([p.vertices[:] for p in me.polygons])
    f = f[[dentro(x) for x in v[f].mean(1)[:, 2] / U]]
    u, i = np.unique(f, return_inverse=True)
    q = bpy.data.meshes.new(nombre)
    q.from_pydata(v[u].tolist(), [], i.reshape(-1, 3).tolist())
    q.shade_smooth()
    q.set_sharp_from_angle(angle=math.radians(38))
    q.materials.append(me.materials[0])
    return q


for m, ob in list(OB):
    if m["clase"] == "texto" or (m.get("de") and m["de"] != "cy"):
        ob.hide_render = True
        continue
    trozos = [(ob, float(np.mean([v.co.z for v in ob.data.vertices])) / U)]
    if m["ref"].startswith("Tuercas M3"):                  # una malla con la tuerca de abajo y la de en medio: se separan
        abajo = bpy.data.objects.new(ob.name + " abajo", parte(ob.data, lambda z: z < 20, "abajo"))
        ob.data = parte(ob.data, lambda z: z >= 20, "arriba")
        sc.collection.objects.link(abajo)
        trozos = [(ob, 44), (abajo, 1)]
    for x, z in trozos:
        k = g.grupo(m, z)
        x.hide_render = True
        if k != "nada":
            x.parent = EMP[k]
            PZ[k].append((m, x, x.data.materials[0]))

# ---------------------------------------------------------------- paracaídas abierto (esquema)
tela = mat("tela", "E07A1F", .75, spec=.2)
principled(tela).inputs["Subsurface Weight"].default_value = 0
cuerda = mat("cuerda blanca", "F4F6F9", .7)
gajos, nm, na = 8, 14, 96
V, F = [], []
a0 = math.radians(4)                                       # abertura central
for i in range(nm + 1):
    b = a0 + (g.MEDIO - a0) * i / nm
    for j in range(na):
        c = 2 * math.pi * j / na
        hin = 1 + .035 * abs(math.sin(gajos * c / 2)) * math.sin(b)              # cada gajo, un poco hinchado
        V.append(tuple(U * q for q in (g.RADIO * hin * math.sin(b) * math.cos(c), g.RADIO * hin * math.sin(b) * math.sin(c), g.Z_BORDE + g.RADIO * (math.cos(b) - math.cos(g.MEDIO)))))
F = [(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j) for i in range(nm) for j in range(na)]
me = bpy.data.meshes.new("paracaídas")
me.from_pydata(V, [], F)
me.shade_smooth()
me.materials.append(tela)
PARA = [bpy.data.objects.new("paracaídas", me)]


def cordel(p, q, r, m):
    cu = bpy.data.curves.new("cordel", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", r * U, 3
    s = cu.splines.new("POLY")
    s.points.add(1)
    for k, x in enumerate((p, q)):
        s.points[k].co = (*(U * y for y in x), 1)
    cu.materials.append(m)
    PARA.append(bpy.data.objects.new("cordel", cu))


rb = g.RADIO * math.sin(g.MEDIO)
gris = mat("cuerda gris", "5B6770", .7)
for j in range(gajos):
    c = 2 * math.pi * j / gajos
    cordel((rb * math.cos(c), rb * math.sin(c), g.Z_BORDE), (0, 0, g.Z_NUDO + 10), .7, gris)
for s in (-1, 1):
    cordel((0, s * 28.7, 124.5), (0, 0, g.Z_NUDO), 1.0, tela)
cordel((0, 0, g.Z_NUDO - 3), (0, 0, g.Z_NUDO + 13), 2.6, material("acero"))
for ob in PARA:
    sc.collection.objects.link(ob)
    ob.parent = todo

# ---------------------------------------------------------------- un fotograma
FANT, PUESTO = {}, {}


def fantasma(k, m0):
    """Copia de un material que se puede volver transparente, una por grupo."""
    if (k, m0.name) not in FANT:
        FANT[k, m0.name] = m0.copy()
    return FANT[k, m0.name]


def coloca(t):
    cam.data.sensor_fit, cam.data.sensor_height, cam.data.lens, cam.data.type = "VERTICAL", g.SENSOR, g.FOCAL, "PERSP"
    cam.data.clip_start, cam.data.clip_end = .1, 2000
    p, B, az = g.camara(t)
    cam.matrix_world = Matrix([[B[0][i], B[1][i], B[2][i], p[i] * U] for i in range(3)] + [[0, 0, 0, 1]])
    # las luces van con la cámara, como en vista() de ../render.py
    c = Vector((0, 0, float(g.curva(t, g.CAM_BAJADA if t >= g.ESC["bajada"][0] - 1e-6 else g.CAM)[4]) * U))
    gir = Matrix.Rotation(math.radians(az) + math.pi / 2, 4, "Z")
    for l, (q, _) in zip(LUCES, LB):
        l.location = gir @ (q + Vector((0, 0, c.z - 6)))
        l.rotation_euler = (c - l.location).to_track_quat("-Z", "Y").to_euler()
    corte = g.cortado(t)
    for k in g.GRUPOS:
        dx, dy, dz, gi, ex, ey, ve = g.postura(k, t)
        EMP[k].matrix_basis = Matrix.Translation(((ex + dx) * U, (ey + dy) * U, dz * U)) @ Matrix.Rotation(math.radians(gi), 4, "Z") @ Matrix.Translation((-ex * U, -ey * U, 0))
        al = g.opacidad(k, t)
        for m, ob, m0 in PZ[k]:
            se = ve and ((m.get("de") == "cy" or (not m.get("de") and m.get("cy") == "entera")) if corte else not m.get("de"))
            if ob.hide_render == se:
                ob.hide_render = not se
            if se:
                q = m0 if al >= .999 else fantasma(k, m0)
                if ob.data.materials[0] != q:
                    ob.data.materials[0] = q
                if al < .999:
                    principled(q).inputs["Alpha"].default_value = al
    baja = t >= g.ESC["bajada"][0] - 1e-6
    for ob in PARA:
        ob.hide_render = not baja
    todo.matrix_basis = Matrix() if not baja else Matrix.Translation(Vector(g.PIVOTE) * U) @ Matrix.Rotation(math.radians(g.balanceo(t)), 4, "Y") @ Matrix.Translation(-Vector(g.PIVOTE) * U)


# la proyección de guion_video.py (la de los rótulos) tiene que ser la de Blender
for t in (0, 13.5, 20, 30, 50):
    coloca(t)
    bpy.context.view_layer.update()
    for p in ((30, -20, 100), (-10, 25, 10)):
        q = world_to_camera_view(sc, cam, Vector(p) * U)
        a = g.proyecta(p, t)
        assert abs(q.x * g.W - a[0]) < .5 and abs((1 - q.y) * g.H - a[1]) < .5, (t, p, q, a)

lista = [int(x) for x in o.fotogramas.split(",")] if o.fotogramas else range(o.desde, min(o.hasta, g.N3D), o.paso)
t0, hechos = time.time(), 0
for n in lista:
    f = o.salida / f"{n:05d}.png"
    if f.exists():
        continue
    coloca(n / g.FPS)
    prov = o.salida / f"_{n:05d}.png"                      # se le pone el nombre bueno al terminar: si se corta, no queda un fotograma a medias
    sc.render.filepath = str(prov)
    bpy.ops.render.render(write_still=True)
    prov.replace(f)
    hechos += 1
    print(f"FOTOGRAMA {n} ({(time.time() - t0) / hechos:.1f} s cada uno)", flush=True)
print("TERMINADO", hechos, flush=True)
