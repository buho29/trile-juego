import bpy, math, os, time, numpy as np
from mathutils import Vector, Matrix
D = os.path.dirname(os.path.abspath(__file__)) + '/'; t0 = time.time()
def dice(*a): print(f'{time.time() - t0:5.1f} s', *a)
def vacia():
    bpy.ops.wm.read_factory_settings(use_empty=True); return bpy.context.scene
def activa(*o):
    bpy.ops.object.select_all(action='DESELECT')
    for x in o: x.select_set(True)
    bpy.context.view_layer.objects.active = o[0]
def importa(f):                                       # un .glb, con su sitio ya puesto en los puntos
    antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); nuevos = [o for o in bpy.data.objects if o not in antes]; o = max((o for o in nuevos if o.type == 'MESH'), key=lambda o: len(o.data.vertices)); w = o.matrix_world.copy(); o.parent = None; o.data.transform(w); o.matrix_world = Matrix.Identity(4)
    for x in nuevos:
        if x is not o: bpy.data.objects.remove(x)
    return o
def puntos(me): P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P); return P.reshape(-1, 3)
def luz(sc, fondo=(.55, .57, .60)):
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); b.inputs[0].default_value = (*fondo, 1); b.inputs[1].default_value = .8
    for g, f in (((50, 0, 35), 3.2), ((60, 0, -60), 1.1), ((-60, 0, 160), 1.4)):
        l = bpy.data.objects.new('sol', bpy.data.lights.new('sol', 'SUN')); l.data.energy = f; l.data.angle = .15; l.rotation_euler = [math.radians(x) for x in g]; sc.collection.objects.link(l)
def motor(sc, an, al):
    for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
        try: sc.render.engine = e; break
        except TypeError: pass
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = an, al, 100; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'
    try: sc.eevee.taa_render_samples = 16
    except Exception: pass
def foto(sc, f, mira, lejos, giro, alza=0, escala=2.15, an=600, al=640):      # giro: 0 de frente (la cámara en -y), 90 desde su izquierda (+x)
    motor(sc, an, al); c = bpy.data.objects.get('cam')
    if not c: c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(c); c.data.type = 'ORTHO'
    c.data.ortho_scale = escala; c.data.clip_end = 100; a, b = math.radians(giro), math.radians(alza); d = Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b))); c.location = Vector(mira) + d * lejos; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sc.camera = c; sc.render.filepath = f; bpy.ops.render.render(write_still=True)
