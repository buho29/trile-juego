# Lo que comparten los guiones del loro. Todos trabajan en trabajo/, que no va al repositorio: se rehace con rehaz.ps1
import math, os, sys, time, numpy as np
try:
    import bpy
    from mathutils import Matrix, Vector
except ImportError: bpy = None                        # los que no necesitan Blender
AQUI = os.path.dirname(os.path.abspath(__file__)) + '/'; TEXTURAS = os.path.normpath(AQUI + '../texturas') + '/'; ORIGINAL = AQUI + 'loro_triverse.glb'
os.makedirs(AQUI + 'trabajo', exist_ok=True); os.chdir(AQUI + 'trabajo'); D = AQUI + 'trabajo/'; t0 = time.time()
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
