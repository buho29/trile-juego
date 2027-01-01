# Suelda las costuras y cuenta trozos y agujeros
import sys; sys.path.insert(0, 'trabajo')
from comun import *
import bmesh
sc = vacia(); o = importa('macaw.glb'); me = o.data; bm = bmesh.new(); bm.from_mesh(me); ab = lambda: sum(len(e.link_faces) == 1 for e in bm.edges); dice('bordes abiertos sin soldar', ab()); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5); dice('soldada:', len(bm.verts), 'puntos', len(bm.faces), 'caras,', ab(), 'bordes abiertos,', sum(len(e.link_faces) > 2 for e in bm.edges), 'con mas de dos caras')
bm.verts.ensure_lookup_table(); visto = np.zeros(len(bm.verts), bool); T = []
for v in bm.verts:
    if visto[v.index]: continue
    pila = [v]; visto[v.index] = True; g = []
    while pila:
        q = pila.pop(); g.append(q.index)
        for e in q.link_edges:
            k = e.other_vert(q)
            if not visto[k.index]: visto[k.index] = True; pila.append(k)
    T.append(g)
T.sort(key=len, reverse=True); C = np.array([v.co for v in bm.verts]); dice(len(T), 'trozos')
for g in T[:25]: q = C[g]; print('  ', len(g), 'puntos, de', q.min(0).round(3), 'a', q.max(0).round(3))
for u in [u for u in bm.loops.layers.uv.values()]: bm.loops.layers.uv.remove(u)
bm.to_mesh(me); bm.free(); me.materials.clear()
if 'custom_normal' in me.attributes: me.attributes.remove(me.attributes['custom_normal'])
o.name = 'Soldada'; bpy.ops.wm.save_as_mainfile(filepath=D + 'soldada.blend'); dice('guardada')
