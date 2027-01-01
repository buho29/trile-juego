# Del .glb: puntos, caras, normales y UV por punto, sin soldar
import sys; sys.path.insert(0, 'trabajo')
from comun import *
bpy.ops.wm.open_mainfile(filepath=D + 'orig.blend'); me = bpy.data.objects['Loro original'].data; n = len(me.vertices); F = np.empty(len(me.polygons) * 3, np.int32); me.loops.foreach_get('vertex_index', F); U = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', U); U = U.reshape(-1, 2); cn = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', cn); cn = cn.reshape(-1, 3); Uv, Nv = np.zeros((n, 2), np.float32), np.zeros((n, 3), np.float32); Uv[F] = U; Nv[F] = cn; dice('la UV por punto falla en', np.abs(Uv[F] - U).max()); np.savez(D + 'original.npz', V=puntos(me), F=F.reshape(-1, 3), U=Uv, N=Nv)
