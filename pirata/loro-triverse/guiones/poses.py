# poses.py salida [postura...] : fotos de prueba con los huesos movidos
import sys; sys.path.insert(0, 'trabajo')
from comun import *
from posa import *
bpy.ops.wm.open_mainfile(filepath=D + 'h/loro.blend'); sc = bpy.context.scene; lo = Loro(bpy.data.objects['Esqueleto']); pre, *cuales = sys.argv[1:]
CA, CU, CL, OJ, BO = ((0, 0, .68), 0, 0, .78), ((0, .05, -.02), 30, 5, 2.15), ((0, .05, -.02), 90, 0, 2.15), ((.15, -.15, .74), 40, 0, .30), ((0, -.22, .58), 35, 8, .42)
def plegadas(k=1.): [lo.ala(L, baja=38 * k, tuerce=34 * k, atras=-6 * k, codo=(8 * k, 22 * k, 0), punta=(2 * k, 14 * k, 0)) for L in 'LR']
POSES = {
    'reposo': (lambda: None, [CA, CU, CL, OJ]),
    'cierra': (lambda: ([lo.parpado(L, 1) for L in 'LR'], lo.pico(-17)), [CA, OJ, BO, ((0, 0, .68), 90, 0, .78)]),
    'medio': (lambda: ([lo.parpado(L, .45) for L in 'LR'], lo.pico(-8), lo.mira(-22, -8)), [CA, OJ, ((0, 0, .68), 55, 5, .78)]),
    'grita': (lambda: (lo.pico(20), lo.mira(10, 6)), [CA, BO, ((0, 0, .68), 90, 0, .78)]),
    'plegado': (lambda: plegadas(), [((0, .05, -.02), 0, 5, 2.15), CU, CL, ((0, .05, -.02), 180, 5, 2.15)]),
    'vuela': (lambda: ([lo.ala(L, baja=-62, tuerce=-10, codo=(-14, 0, 0), punta=(-10, 0, 0)) for L in 'LR'], lo.pico(14)), [((0, .05, .1), 0, 5, 2.4), ((0, .05, .1), 150, 10, 2.4)]),
    'gira': (lambda: (plegadas(), lo.gira('cuello', q(Z, 22) @ q(Y, 8)), lo.gira('cabeza', q(Z, 30) @ q(Y, 18)), lo.mira(12, 0), lo.pico(-15)), [((0, .05, -.02), 0, 5, 2.15), CU, ((0, .05, .45), 0, 0, 1.0)]),
    'cola': (lambda: (plegadas(), lo.gira('cola1', q(X, -28)), lo.gira('cola2', q(X, -14)), lo.gira('cola3', q(X, -10)), lo.mueve('cuerpo', (0, 0, -.05)), lo.gira('cuerpo', q(X, -8))), [CU, CL]),
}
F = []
for c in cuales or POSES:
    lo.limpia(); POSES[c][0](); bpy.context.view_layer.update()
    for i, (m, g, a, e) in enumerate(POSES[c][1]): foto(sc, D + f'h/{pre}_{c}{i}.png', m, 6, g, a, e, 480, 560); F.append(f'h/{pre}_{c}{i}.png')
open(D + f'h/{pre}.txt', 'w').write('\n'.join(F)); dice(len(F), 'fotos')
