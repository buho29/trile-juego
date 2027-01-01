# lee.py (Blender) : el modelo tal como salió de Triverse -> original.blend, original.npz (puntos, caras, normales y UV por punto) y sus dos imágenes
from comun import *
import json, struct
sc = vacia(); o = importa(ORIGINAL); o.name = 'Original'; me = o.data; dice('leido', len(me.vertices), 'puntos', len(me.polygons), 'triangulos'); luz(sc); bpy.ops.wm.save_as_mainfile(filepath=D + 'original.blend')
b = open(ORIGINAL, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); bin_ = b[28 + n:]; p = j['materials'][0]['pbrMetallicRoughness']
for cual, nombre in (('baseColorTexture', 'tex0'), ('metallicRoughnessTexture', 'tex1')):
    x = j['textures'][p[cual]['index']]; i = j['images'][x.get('source', x.get('extensions', {}).get('EXT_texture_webp', {}).get('source'))]; v = j['bufferViews'][i['bufferView']]; open(nombre + '.webp', 'wb').write(bin_[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']])
n = len(me.vertices); F = np.empty(len(me.polygons) * 3, np.int32); me.loops.foreach_get('vertex_index', F); U = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', U); U = U.reshape(-1, 2); cn = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', cn); cn = cn.reshape(-1, 3)
Uv, Nv = np.zeros((n, 2), np.float32), np.zeros((n, 3), np.float32); Uv[F] = U; Nv[F] = cn; V = puntos(me); F = F.reshape(-1, 3); np.savez('original.npz', V=V, F=F, U=Uv, N=Nv)

