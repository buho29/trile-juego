# h/alta.npz -> h/alta.blend, con el material del original, y fotos de lo arreglado
import sys; sys.path.insert(0, 'trabajo')
from comun import *
bpy.ops.wm.open_mainfile(filepath=D + 'orig.blend'); sc = bpy.context.scene; o = bpy.data.objects['Loro original']; m = o.data.materials[0]; z = np.load(D + 'h/alta.npz'); V, F, N, U = z['V'], z['F'].astype(np.int32), z['N'], z['U']
me = bpy.data.meshes.new('alta'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(len(F) * 3); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, len(F) * 3, 3, dtype=np.int32)); me.uv_layers.new(name='UVMap'); me.update(calc_edges=True); me.uv_layers.active.data.foreach_set('uv', U[F.ravel()].ravel()); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.materials.append(m); me.normals_split_custom_set(N[F.ravel()].tolist()); o.data = me; o.name = 'Alta'
for l in [x for x in bpy.data.objects if x.type == 'LIGHT']: l.data.energy *= .62
bpy.ops.wm.save_as_mainfile(filepath=D + 'h/alta.blend'); dice('guardada', len(me.polygons))
for n, c, g, a, e in (('patas', (0, 0, -.36), 20, 12, .80), ('patas_lado', (.2, 0, -.36), 90, 0, .55), ('patas_abajo', (0, 0, -.42), 0, -89, .80), ('nuca', (0, .2, .66), 180, 10, .55), ('nuca2', (0, .2, .66), 235, 10, .55), ('tobillo', (.2, 0, -.30), 40, 5, .30)): foto(sc, D + f'h/a_{n}.png', c, 6, g, a, e, 560, 560)
