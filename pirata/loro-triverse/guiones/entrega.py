# entrega.py carpeta : loro_huesos.blend (texturas dentro, esqueleto a la vista, actuación puesta) y loro.glb para el juego; y las fotos del antes y el después
import sys; sys.path.insert(0, 'trabajo')
from comun import *
from posa import *
import anima
SAL = sys.argv[1]; bpy.ops.wm.open_mainfile(filepath=D + 'h/loro_anim.blend'); sc = bpy.context.scene; es, lo, oj = (bpy.data.objects[n] for n in ('Esqueleto', 'Loro', 'Ojos'))
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
L = Loro(es); anima.graba(L)
for i in list(bpy.data.images):
    n = os.path.splitext(i.filepath.replace('\\', '/').split('/')[-1])[0]; f = D + 'h/' + n + '.jpg'
    if n and os.path.exists(f):
        j = bpy.data.images.load(f); j.colorspace_settings.name = i.colorspace_settings.name
        for m in bpy.data.materials:
            for t in m.node_tree.nodes:
                if t.type == 'TEX_IMAGE' and t.image == i: t.image = j
        bpy.data.images.remove(i); j.name = 'loro_' + n if not n.startswith('loro') else n; j.pack()
print([(i.name, tuple(i.size), len(i.packed_files)) for i in bpy.data.images])
# para el juego
activa(es, lo, oj); bpy.ops.export_scene.gltf(filepath=SAL + '/loro.glb', use_selection=True, export_format='GLB', export_image_format='AUTO', export_normals=True, export_tangents=False, export_animations=True, export_force_sampling=True, export_skins=True, export_def_bones=False, export_optimize_animation_size=True, export_extras=True); dice('loro.glb', round(os.path.getsize(SAL + '/loro.glb') / 1e6, 2), 'MB')
# una cámara que lo coge entero, y cómo se abre
cam = bpy.data.objects.new('Camara', bpy.data.cameras.new('Camara')); sc.collection.objects.link(cam); cam.data.lens = 70; a = math.radians(30); d = Vector((math.sin(a), -math.cos(a), .10)); m = Vector((0, .05, 0)); cam.location = m + d * 6.2; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sc.camera = cam; sc.render.resolution_x = sc.render.resolution_y = 1000; sc.frame_set(1); es.show_in_front = True; es.data.display_type = 'STICK'; activa(es); bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.select_all(action='DESELECT')
for w in bpy.data.screens:
    for ar in w.areas:
        if ar.type == 'VIEW_3D': e = ar.spaces.active; e.shading.type = 'RENDERED'; o = e.overlay; o.show_floor = o.show_axis_x = o.show_axis_y = o.show_cursor = o.show_extras = False; r = e.region_3d; r.view_perspective = 'PERSP'; r.view_rotation = (-d).to_track_quat('-Z', 'Y'); r.view_location = m; r.view_distance = 4.4
bpy.ops.wm.save_as_mainfile(filepath=SAL + '/loro_huesos.blend', compress=True); dice('loro_huesos.blend', round(os.path.getsize(SAL + '/loro_huesos.blend') / 1e6, 2), 'MB'); bpy.ops.object.mode_set(mode='OBJECT')
# antes y después, con la misma cámara
bpy.data.objects.remove(cam); L.limpia(); es.animation_data_clear(); L.limpia(); bpy.context.view_layer.update()
T = (('patas', (0, 0, -.38), 20, 12, .78), ('talon', (.10, .12, -.36), 130, -25, .50), ('panuelo', (0, .2, .70), 205, 12, .62), ('lunar', (0, 0, .80), 62, 20, .62), ('cola', (0, .2, -.66), 15, 0, .74), ('pico', (0, -.22, .58), 55, -5, .40))
for n, c, g, al, e in T: foto(sc, D + f'h/dd_{n}.png', c, 6, g, al, e, 420, 420)
bpy.ops.wm.open_mainfile(filepath=D + 'orig.blend'); sc = bpy.context.scene
for l in [x for x in bpy.data.objects if x.type == 'LIGHT']: l.data.energy *= .62
w = next(n for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND'); w.inputs[0].default_value = (.50, .53, .58, 1)
for n, c, g, al, e in T: foto(sc, D + f'h/da_{n}.png', c, 6, g, al, e, 420, 420)
dice('fotos')
