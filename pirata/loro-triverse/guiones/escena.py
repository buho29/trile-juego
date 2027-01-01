# escena.py [prueba] : el loro en la barandilla, dentro de una copia de la escena del juego -> h/escena.blend. El archivo del proyecto solo se lee
import sys; sys.path.insert(0, 'trabajo')
from comun import *
from bpy_extras.object_utils import world_to_camera_view
bpy.ops.wm.open_mainfile(filepath='pirata/barbabola_completo.blend'); sc = bpy.context.scene; O = bpy.data.objects
bpy.ops.file.make_paths_absolute(); bpy.ops.wm.save_as_mainfile(filepath=D + 'h/escena.blend')      # desde aquí, la copia
with bpy.data.libraries.load(D + 'h/loro_anim.blend') as (de, a): a.objects = [n for n in de.objects if n in ('Esqueleto', 'Loro', 'Ojos')]
co = bpy.data.collections.new('Loro'); sc.collection.children.link(co); [co.objects.link(o) for o in a.objects]; es = next(o for o in a.objects if o.type == 'ARMATURE'); es.name = 'Loro_esqueleto'
COL, ANT = Vector((1.15, -2.65)), Vector((-3.4, .72)); e = (ANT - COL).normalized(); dentro = Vector((e.y, -e.x)); dentro = dentro if dentro.dot(Vector((0, .7)) - COL) > 0 else -dentro; cam = O['Camara_juego']; sc.render.resolution_x, sc.render.resolution_y = 1280, 720; bpy.context.view_layer.update(); ALTO = -.4575
mejor = min(np.arange(.5, 5.2, .01), key=lambda t: abs(world_to_camera_view(sc, cam, Vector((*(COL + e * t), ALTO))).x - .789)); P = COL + e * mejor; v = lambda p: world_to_camera_view(sc, cam, Vector(p)); E = .326
pie = P - dentro * .090; es.scale = (E,) * 3; giro = math.atan2(dentro.x, -dentro.y); es.rotation_mode = 'XYZ'; es.rotation_euler = (0, 0, giro); es.location = (pie.x, pie.y, ALTO + .388 * E); bpy.context.view_layer.update()
ca = Vector((pie.x, pie.y, ALTO + 1.43 * E)); pj = v(ca) - v((pie.x, pie.y, ALTO)); dir_ = (cam.matrix_world.translation - ca); dir_.z = 0; ang = math.degrees(math.atan2(dentro.x * dir_.y - dentro.y * dir_.x, dentro.dot(dir_.to_2d()))); dice('a', round(float(mejor), 2), 'm de la columna', P, '| alto en pantalla', round(pj.y * 720), 'px de 720 | la camara del juego, a', round(ang), 'grados de su frente (positivo: a su izquierda) y', round(dir_.length, 2), 'm')
es['frente'] = [dentro.x, dentro.y, 0.]; es['pie'] = [pie.x, pie.y, ALTO]; dice('colecciones', [(c.name, len(c.objects), c.hide_render) for c in sc.collection.children]); dice('vista', sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure, sc.render.engine); bpy.ops.wm.save_mainfile()
try: sc.eevee.taa_render_samples = 24
except Exception: pass
def toma(f, c, an, al): sc.camera = c; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = an, al, 100; sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = f; bpy.ops.render.render(write_still=True)
sc.frame_set(55); toma(D + 'h/s_juego.png', cam, 960, 540); dice('juego')
def camara(n, lado, dist, alto, mira, lente): k = bpy.data.objects.new(n, bpy.data.cameras.new(n)); sc.collection.objects.link(k); k.data.lens = lente; k.data.clip_start = .05; f = Vector((dentro.x, dentro.y)); s, c_ = math.sin(math.radians(lado)), math.cos(math.radians(lado)); d = Vector((f.x * c_ - f.y * s, f.x * s + f.y * c_)); m = Vector((pie.x, pie.y, ALTO + mira)); k.location = m + Vector((d.x * dist, d.y * dist, alto)); k.rotation_euler = (m - k.location).to_track_quat('-Z', 'Y').to_euler(); return k
for i, (la, di, al, mi, le) in enumerate(((30, 1.7, .10, .20, 62), (-30, 1.7, .10, .20, 62), (30, 1.7, -.05, .20, 55))): toma(D + f'h/s_{i}.png', camara(f'P{i}', la, di, al, mi, le), 480, 540); dice('toma', i)
