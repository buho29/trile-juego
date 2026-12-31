# Fotos de las piezas de piezas_taller.blend, con luz de tarde: fotos.py prefijo pieza:giro,alto,zoom[,x,y,z] ...   (grados; x y z, lo que se aparta la mirada del centro, en metros)
import bpy, sys, os, math, numpy as np
from mathutils import Vector as V
D = os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.open_mainfile(filepath=D + '/piezas_taller.blend'); sc = bpy.context.scene; sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.render.resolution_x, sc.render.resolution_y = 640, 560; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = -.35; sc.render.image_settings.file_format = 'JPEG'; sc.render.use_persistent_data = True
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; g = w.node_tree.nodes['Background']; g.inputs[0].default_value = (.80, .85, .92, 1); g.inputs[1].default_value = .85
s = bpy.data.objects.new('sol', bpy.data.lights.new('sol', 'SUN')); sc.collection.objects.link(s); s.data.energy = 3.6; s.data.color = (1, .90, .76); s.data.angle = .06
me = bpy.data.meshes.new('suelo'); me.from_pydata([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [], [(0, 1, 2, 3)]); so = bpy.data.objects.new('suelo', me); sc.collection.objects.link(so); m = bpy.data.materials.new('suelo'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.42, .38, .33, 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9; me.materials.append(m)
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.lens = 65; bpy.context.view_layer.update(); todas = [o for o in bpy.data.objects if o.type == 'MESH' and o.name != 'suelo']
fam = lambda n: [o for o in todas if o.name == n or (o.parent and o.parent.name == n)]
for i, a in enumerate(sys.argv[2:]):
    n, q = a.split(':'); k = max(n.find('-'), n.find('+')); n, baja = (n[:k], [n[k:]]) if k > 0 else (n, []); q = [float(x) for x in q.split(',')]; F = fam(n)      # Cofre-0.12: con las monedas 12 cm más abajo; Cofre-9, sin ellas
    if 'Monedas' in bpy.data.objects: mo = bpy.data.objects['Monedas']; mo.location.z = float(baja[0]) if baja else 0; F = F + ([mo, bpy.data.objects['Monedas_fondo']] if n == 'Cofre' and baja != ['-9'] else [])
    F = [o for o in F if not (n == 'Cofre' and baja == ['-9'] and o.name.startswith('Monedas'))]
    for o in todas: o.hide_render = o not in F
    B = np.array([o.matrix_world @ V(v) for o in F for v in o.bound_box]); k = V((B.min(0) + B.max(0)) / 2) + V(q[3:6] if len(q) > 3 else (0, 0, 0)); r = float(np.linalg.norm(B.max(0) - B.min(0))) / 2; so.hide_render = bool(B.min(0)[2] > .05 or q[1] < -5)
    x, h = math.radians(q[0]), math.radians(q[1]); d = V((math.sin(x) * math.cos(h), -math.cos(x) * math.cos(h), math.sin(h))); c.location = k + d * r * 4.2 / q[2]; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    l = V((math.sin(x + .95) * .8, -math.cos(x + .95) * .8, .62)); s.rotation_euler = (-l).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = f'{sys.argv[1]}_{i:02d}.jpg'; bpy.ops.render.render(write_still=True)
print('fotos', len(sys.argv) - 2)
