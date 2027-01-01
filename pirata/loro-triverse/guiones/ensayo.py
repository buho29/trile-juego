# ensayo.py : graba la actuación en h/loro_anim.blend y saca una tira de fotos para revisarla
import sys; sys.path.insert(0, 'trabajo')
from comun import *
from posa import *
import anima
bpy.ops.wm.open_mainfile(filepath=D + 'h/loro.blend'); sc = bpy.context.scene; lo = Loro(bpy.data.objects['Esqueleto']); anima.graba(lo); bpy.ops.wm.save_as_mainfile(filepath=D + 'h/loro_anim.blend'); dice('grabada', anima.N, 'fotogramas')
paso = int(sys.argv[1]) if len(sys.argv) > 1 else 6; de, a = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (1, anima.N); F = []
for f in range(de, a + 1, paso): sc.frame_set(f); foto(sc, D + f'h/en_{f:03d}.png', (0, .05, -.02), 6, anima.LADO, 6, 2.5, 250, 280); F.append(f'h/en_{f:03d}.png')
open(D + 'h/en.txt', 'w').write('\n'.join(F)); dice(len(F), 'fotos')
