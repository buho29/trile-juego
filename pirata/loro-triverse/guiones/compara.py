# compara.py : monta el .blend con el original y el aligerado, uno al lado del otro, y el .glb ligero
import sys; sys.path.insert(0, 'trabajo')
from comun import *
import bmesh
ent = sys.argv[1]; SAL = sys.argv[2]; os.makedirs(SAL, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=D + 'orig.blend'); sc = bpy.context.scene; alta = bpy.data.objects['Loro original']; z = np.load(D + ent + '.npz'); V, F, U = z['V'], z['F'], z['U']
for o in [o for o in bpy.data.objects if o is not alta]: bpy.data.objects.remove(o)
sc.name = 'Loro: original y aligerado'
me = bpy.data.meshes.new('Loro aligerado'); me.from_pydata(V.tolist(), [], F.tolist()); me.update(); me.uv_layers.new(name='UVMap'); me.uv_layers.active.data.foreach_set('uv', U.astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth', [True] * len(F)); o = bpy.data.objects.new('Loro aligerado', me); sc.collection.objects.link(o)
m = bpy.data.materials.new('Loro aligerado'); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; p = next(x for x in N if x.type == 'BSDF_PRINCIPLED'); p.inputs['Metallic'].default_value = 0
def tex(f, dato, y): t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(D + f); t.image.colorspace_settings.name = 'Non-Color' if dato else 'sRGB'; t.location = (-620, y); return t.outputs[0]
K.new(tex('loro.jpg', False, 300), p.inputs['Base Color']); n = N.new('ShaderNodeNormalMap'); n.location = (-280, -300); K.new(tex('loro_relieve.jpg', True, -300), n.inputs['Color']); K.new(n.outputs[0], p.inputs['Normal']); s = N.new('ShaderNodeSeparateColor'); s.location = (-280, 0); K.new(tex('loro_orm.jpg', True, 0), s.inputs[0]); K.new(s.outputs[1], p.inputs['Roughness']); K.new(s.outputs[2], p.inputs['Metallic']); me.materials.append(m)
activa(o); bpy.ops.export_scene.gltf(filepath=SAL + '/loro_ligero.glb', use_selection=True, export_format='GLB', export_image_format='AUTO', export_normals=True, export_tangents=False, export_animations=False); peso = os.path.getsize(SAL + '/loro_ligero.glb') / 1e6; dice('loro_ligero.glb', round(peso, 2), 'MB')
luz(sc, (.50, .53, .58)); sc.view_settings.view_transform = 'Standard'
for l in [x for x in bpy.data.objects if x.type == 'LIGHT']: l.data.energy *= .62
malla = bpy.data.objects.new('Malla del aligerado', me.copy()); malla.data.name = 'Malla del aligerado'; sc.collection.objects.link(malla); g = bpy.data.materials.new('Gris'); g.use_nodes = True; b = next(x for x in g.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (.42, .40, .38, 1); b.inputs['Roughness'].default_value = .8; malla.data.materials.clear(); malla.data.materials.append(g); malla.show_wire = malla.show_all_edges = True
PASO = 2.15; alta.location.x, o.location.x, malla.location.x = -PASO / 2, PASO / 2, PASO * 1.5
tm = bpy.data.materials.new('Letras'); tm.use_nodes = True; b = next(x for x in tm.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (.03, .03, .035, 1); b.inputs['Roughness'].default_value = 1
def letras(t, x, y, tam): c = bpy.data.curves.new(t.split('\n')[0], 'FONT'); c.body = t; c.size = tam; c.align_x = 'CENTER'; c.materials.append(tm); q = bpy.data.objects.new('Rótulo ' + t.split('\n')[0].lower(), c); q.location = (x, 0, y); q.rotation_euler = (math.pi / 2, 0, 0); sc.collection.objects.link(q)
num = lambda v: f'{v:,}'.replace(',', '.'); dec = lambda v: f'{v:.1f}'.replace('.', ',')
for t, s_, x in (('ORIGINAL', f'{num(len(alta.data.polygons))} triángulos · {dec(os.path.getsize("macaw.glb") / 1e6)} MB', alta.location.x), ('ALIGERADO', f'{num(len(F))} triángulos · {dec(peso)} MB', o.location.x), ('SU MALLA', 'sin pintar', malla.location.x)): letras(t, x, 1.20, .15); letras(s_, x, 1.06, .085)
for i in bpy.data.images:
    if i.source == 'FILE' and not i.packed_file: i.pack()
activa(o)
for w in bpy.data.screens:                            # cómo se abre: de frente, con los tres a la vista
    for a in w.areas:
        if a.type == 'VIEW_3D':
            e = a.spaces.active; e.shading.type = 'RENDERED'; e.overlay.show_floor = e.overlay.show_axis_x = e.overlay.show_axis_y = e.overlay.show_cursor = e.overlay.show_extras = False; r = e.region_3d
            if r: r.view_perspective = 'PERSP'; r.view_rotation = Vector((0, -1, 0)).to_track_quat('Z', 'Y') if False else __import__('mathutils').Euler((math.radians(88), 0, 0)).to_quaternion(); r.view_location = (PASO / 2, 0, .1); r.view_distance = 7.5
bpy.ops.wm.save_as_mainfile(filepath=SAL + '/loro_comparar.blend', compress=True); dice('loro_comparar.blend', round(os.path.getsize(SAL + '/loro_comparar.blend') / 1e6, 1), 'MB')
# fotos de control: la misma cámara para los dos, cada uno en el centro
for q in bpy.data.objects: q.hide_render = q.type in ('FONT',) or q in (alta, o, malla)
for x, pre in (() if 'sinfotos' in sys.argv else ((alta, 'co'), (o, 'cl'))):
    x.location.x = 0; x.hide_render = False
    for n_, c, gi, al, es in (('frente', (0, 0, 0), 0, 0, 2.15), ('medio', (0, 0, 0), 40, 0, 2.15), ('atras', (0, 0, 0), 180, 0, 2.15), ('cara', (0, 0, .68), 0, 0, .72), ('cara2', (0, 0, .68), 55, 5, .72), ('ala', (.5, 0, -.1), 0, 0, .95), ('patas', (0, 0, -.42), 25, 0, .80), ('boca', (0, -.25, .56), 20, -25, .42)): foto(sc, D + f'{pre}_{n_}.png', c, 6, gi, al, es, 620, 620)
    x.hide_render = True
dice('fotos')
