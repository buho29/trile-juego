# rueda.py lado prefijo fotograma... (o de-a) : fotogramas del loro en la barandilla, con la cámara del gif
import sys; sys.path.insert(0, 'trabajo')
from comun import *
import anima
lado, pre, *fs = sys.argv[1:]; lado = int(lado); bpy.ops.wm.open_mainfile(filepath=D + 'h/escena.blend'); sc = bpy.context.scene; es = bpy.data.objects['Loro_esqueleto']; f, p = Vector(es['frente']), Vector(es['pie'])
# la actuación, siempre la última
for a in [a for a in bpy.data.actions if a.name.startswith('Actuacion')]: bpy.data.actions.remove(a)
from posa import Loro
anima.graba(Loro(es)); sc.render.fps = anima.FPS
# a la tarde le da el sol de espaldas: un poco de luz rebotada de la terraza, para que se le vea la cara
LA, DIST, SUBE, MIRA_, LENTE = 31, 1.75, .09, .238, 86
s, c = math.sin(math.radians(LA)), math.cos(math.radians(LA)); d = Vector((f.x * c - f.y * s, f.x * s + f.y * c, 0)); m = p + Vector((0, 0, MIRA_)) + Vector((-d.y, d.x, 0)) * .030; k = bpy.data.objects.new('Camara_gif', bpy.data.cameras.new('Camara_gif')); sc.collection.objects.link(k); k.location = m + d * DIST + Vector((0, 0, SUBE)); k.rotation_euler = (m - k.location).to_track_quat('-Z', 'Y').to_euler(); k.data.lens = LENTE; k.data.clip_start = .05; k.data.dof.use_dof = True; k.data.dof.focus_distance = (p + f * .05 + Vector((0, 0, .38)) - k.location).length; k.data.dof.aperture_fstop = 7.0; sc.camera = k
l = bpy.data.objects.new('Rebote', bpy.data.lights.new('Rebote', 'AREA')); l.data.energy = 7; l.data.size = .9; l.data.color = (1, .90, .78); sc.collection.objects.link(l); l.location = m + d * 1.1 + Vector((0, 0, .75)) + Vector((-d.y, d.x, 0)) * .55; l.rotation_euler = (m + Vector((0, 0, .1)) - l.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.resolution_x, sc.render.resolution_y = lado, round(lado * .875 / 2) * 2; sc.render.resolution_percentage = 100; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
try: sc.eevee.taa_render_samples = 32
except Exception as x: print(x)
lista = [n for a in fs for n in (range(int(a.split('-')[0]), int(a.split('-')[1]) + 1) if '-' in a else [int(a)])]
for n in lista: sc.frame_set(n); sc.render.filepath = D + f'h/{pre}_{n:03d}.png'; bpy.ops.render.render(write_still=True)
dice(len(lista), 'fotogramas')
