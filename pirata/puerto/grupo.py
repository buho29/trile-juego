# Todas las piezas juntas, con la mesa de Triverse a su tamaño: grupo.py salida.jpg [ancho alto muestras]. Es solo una foto: no guarda nada.
import bpy, sys, os, math, numpy as np
from mathutils import Vector as V
D = os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.open_mainfile(filepath=D + '/piezas_taller.blend'); sc = bpy.context.scene; O = bpy.data.objects; a, h, n = [int(x) for x in sys.argv[2:5]] if len(sys.argv) > 4 else (1280, 720, 28)
bpy.ops.import_scene.gltf(filepath=D + '/guia/mesa_triverse.glb'); m = next(o for o in O if o.type == 'MESH' and len(o.data.vertices) > 200000); bpy.context.view_layer.update(); B = np.array([m.matrix_world @ V(v) for v in m.bound_box]); e = 1.8 / (B.max(0) - B.min(0))[0]
r = m
while r.parent: r = r.parent
r.scale = [x * e for x in r.scale]; bpy.context.view_layer.update(); B = np.array([m.matrix_world @ V(v) for v in m.bound_box]); r.location -= V(((B.min(0) + B.max(0))[0] / 2, (B.min(0) + B.max(0))[1] / 2, B.min(0)[2]))
def copia(n, p, giro, esc=1., sin=(), baja=None, abre=None):          # una pieza con todo lo que cuelga de ella
    def una(o, padre):
        if o.name in sin: return
        q = o.copy(); sc.collection.objects.link(q); q.parent = padre
        if o.name == 'Monedas': q.location.z = baja
        if o.name == 'Cofre_tapa' and abre is not None: q.rotation_euler.x = math.radians(abre)
        for c in o.children: una(c, q)
        return q
    q = una(O[n], None); q.location = p; q.rotation_euler = (0, 0, math.radians(giro)); q.scale = (esc,) * 3
orig = [o for o in O if o.name.split('_')[0] in ('Barril', 'Cofre', 'Farol', 'Monedas')]
copia('Cofre', (-1.75, .35, 0), 24, 1., baja=.07); copia('Cofre', (-1.62, -.72, 0), 38, .66, baja=-.13); copia('Cofre', (1.72, -.62, 0), -30, .62, baja=0, sin=('Monedas', 'Monedas_fondo'), abre=0)
copia('Barril', (1.42, .62, 0), 10); copia('Barril', (2.06, .28, 0), 100, .86); copia('Barril', (-2.72, 1.50, 0), 50, 1.1); copia('Farol', (1.42, .62, .845), 25, .95, sin=('Farol_brazo', 'Farol_remate'))
for o in orig: o.hide_render = True
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = n; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.render.resolution_x, sc.render.resolution_y = a, h; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = -.1; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; g = w.node_tree.nodes['Background']; g.inputs[0].default_value = (.60, .74, .95, 1); g.inputs[1].default_value = .70
def luz(t, c, f, **k):
    o = O.new(t, bpy.data.lights.new(t, k.pop('tipo', 'SUN'))); sc.collection.objects.link(o); o.data.color = c; o.data.energy = f
    for x, v in k.items(): setattr(o.data, x, v)
    return o
s = luz('sol', (1, .78, .50), 4.6, angle=.05); s.rotation_euler = (-V((.75, -.55, .62))).to_track_quat('-Z', 'Y').to_euler(); f = luz('llama', (1, .55, .18), 9, tipo='POINT', shadow_soft_size=.12); f.location = (1.42, .62, 1.0)
me = bpy.data.meshes.new('suelo'); me.from_pydata([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [], [(0, 1, 2, 3)]); so = O.new('suelo', me); sc.collection.objects.link(so); k = bpy.data.materials.new('suelo'); k.use_nodes = True; b = k.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.44, .37, .29, 1); b.inputs['Roughness'].default_value = .9; me.materials.append(k)
c = O.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.lens = 36; c.location = (0, -5.0, 1.95); c.rotation_euler = (V((0, .12, .52)) - c.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True); print('foto', a, h)
