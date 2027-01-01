import sys; sys.path.insert(0, 'trabajo')
from comun import *
import bmesh
sc = vacia(); o = importa('macaw.glb'); o.name = 'Loro original'; me = o.data; P = puntos(me); dice('leido', len(me.vertices), 'puntos', len(me.polygons), 'triangulos; de', P.min(0).round(3), 'a', P.max(0).round(3))
luz(sc); bpy.ops.wm.save_as_mainfile(filepath=D + 'orig.blend'); dice('guardado')
for n, g in (('frente', 0), ('medio', 40), ('lado', 90), ('atras', 180)): foto(sc, D + f'o_{n}.png', (0, 0, 0), 6, g); dice(n)
