# El montón de monedas del cofre: las suelta de verdad (con la física de Blender) sobre un fondo abombado, quita las que quedan tapadas y las junta en una pieza, Monedas.
# Para vaciar el cofre se baja la pieza entera: las paredes tapan los lados. Se ejecuta después de piezas.py, sobre piezas_taller.blend.
import bpy, bmesh, sys, os, math, random, time
import numpy as np
from mathutils import Vector as V, Matrix, Euler
from mathutils.bvhtree import BVHTree
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); import malla; from malla import Malla, ORO, PI
t0 = time.time(); bpy.ops.wm.open_mainfile(filepath=D + '/piezas_taller.blend'); sc = bpy.context.scene; R = random.Random(5)
for n in ('Monedas', 'Monedas_fondo'):
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
AX, AY, BORDE = .90 / 2 - .046, .60 / 2 - .046, .50; r, g = .040, .0062      # hueco del cofre, altura del borde; radio de la moneda y medio grosor
def cupula(x, y): return .425 + .085 * (max(1 - (x / AX) ** 2, 0) * max(1 - (y / AY) ** 2, 0)) ** .75
def moneda(K=22):                                     # disco gordo con el borde en relieve
    m = Malla('moneda'); m.torno([(0, -g * .45), (r * .72, -g * .45), (r * .77, -g), (r * .94, -g), (r, -g * .55), (r, g * .55), (r * .94, g), (r * .77, g), (r * .72, g * .45), (0, g * .45)], K=K, mat=ORO); return m
base = moneda().objeto(); me = base.data; bpy.data.objects.remove(base); bpy.ops.rigidbody.world_add(); w = sc.rigidbody_world; w.collection = bpy.data.collections.new('fisica'); w.substeps_per_frame = 8; w.solver_iterations = 12; w.point_cache.frame_end = 260; col = bpy.data.collections.new('sueltas'); sc.collection.children.link(col)
def pasivo(P, F):
    q = bpy.data.meshes.new('p'); q.from_pydata(P, [], F); o = bpy.data.objects.new('p', q); col.objects.link(o); w.collection.objects.link(o); o.rigid_body.type = 'PASSIVE'; o.rigid_body.collision_shape = 'MESH'; o.rigid_body.friction = .55; o.rigid_body.use_margin = True; o.rigid_body.collision_margin = .001; return o
N, M = 24, 16; X = np.linspace(-AX - .02, AX + .02, N); Y = np.linspace(-AY - .02, AY + .02, M)
fondo = pasivo([(x, y, cupula(x, y) - .03) for y in Y for x in X], [(j * N + i, j * N + i + 1, (j + 1) * N + i + 1, (j + 1) * N + i) for j in range(M - 1) for i in range(N - 1)])
for a, b, c, d in ((-AX, -AY, AX, -AY), (AX, -AY, AX, AY), (AX, AY, -AX, AY), (-AX, AY, -AX, -AY)): pasivo([(a, b, .2), (c, d, .2), (c, d, 1.9), (a, b, 1.9)], [(0, 1, 2, 3)])
C = []
for i in range(230):
    o = bpy.data.objects.new('m', me); col.objects.link(o); w.collection.objects.link(o); b = o.rigid_body; b.type = 'ACTIVE'; b.collision_shape = 'CONVEX_HULL'; b.friction = .6; b.restitution = .05; b.mass = .05; b.linear_damping = .12; b.angular_damping = .25; b.use_margin = True; b.collision_margin = .0008
    o.location = (R.uniform(-1, 1) * (AX - .05), R.uniform(-1, 1) * (AY - .05), .60 + (i // 14) * .055 + R.uniform(0, .02)); o.rotation_euler = (R.gauss(0, .5), R.gauss(0, .5), R.uniform(0, 6)); C.append(o)
for f in range(1, 121): sc.frame_set(f)
dg = bpy.context.evaluated_depsgraph_get(); W = [o.evaluated_get(dg).matrix_world.copy() for o in C]; W = [q for q in W if abs(q.translation.x) < AX + .01 and abs(q.translation.y) < AY + .01 and .3 < q.translation.z < .75]
print('caídas', len(W), 'altura', round(min(q.translation.z for q in W), 3), round(max(q.translation.z for q in W), 3), f'{time.time() - t0:.0f} s')
P = np.array([v.co[:] for v in me.vertices]); F = [tuple(p.vertices) for p in me.polygons]; k = len(P); T = BVHTree.FromPolygons([tuple(q @ V(p)) for q in W for p in P], [tuple(i + n * k for i in f) for n in range(len(W)) for f in F]); nf = len(F)      # cuáles se ven desde arriba o desde los lados
def visible(n):
    q = W[n]; z = q.to_3x3() @ V((0, 0, 1)); z = z if z.z > 0 else -z
    for i in range(20):
        a = R.uniform(0, 2 * PI); s = r * math.sqrt(R.random()) * .97; p = q.translation + q.to_3x3() @ V((math.cos(a) * s, math.sin(a) * s, 0)) + z * (g + .001)
        for dr in ((0, 0, 1), (0, -.8, .6), (.6, -.5, .6), (-.6, -.5, .6)):
            h = T.ray_cast(p, V(dr).normalized())
            if h[0] is None: return True
    return False
S = [q for n, q in enumerate(W) if visible(n)]; m = Malla('Monedas'); b = moneda(20)
for q in S: m.pon(b.v, b.f, b.uv, ORO, R.uniform(.86, 1.08), q)
sc.frame_set(1); bpy.ops.rigidbody.world_remove()
for o in list(col.objects): bpy.data.objects.remove(o)
bpy.data.collections.remove(col); cofre = bpy.data.objects['Cofre']; mo = m.objeto()
fo = Malla('Monedas_fondo'); fo.rejilla([[(x * .985, y * .985, cupula(x, y) - .012) for x in X] for y in Y], lambda i, j: (i * .1, j * .1), ORO, .35); fo = fo.objeto(); mo.parent = cofre; fo.parent = mo
mo.data.calc_loop_triangles(); print('se ven', len(S), 'monedas;', len(mo.data.loop_triangles), 'triangulos'); bpy.data.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=D + '/piezas_taller.blend'); print(f'guardado {time.time() - t0:.0f} s')
