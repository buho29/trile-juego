# forma.py cuerpo cabeza patas : de h/alta.npz a la malla ligera, cerrada y con las cuencas de los ojos abiertas -> h/ligera.npz
import sys; sys.path.insert(0, 'trabajo')
from comun import *
import bmesh, openvdb as vdb
cu = [int(x) for x in sys.argv[1:4]]; H, R = .0033, .005; z = np.load(D + 'h/alta.npz'); V, F, Q = z['V'].astype(np.float32), z['F'].astype(np.int32), z['pieza']; sc = vacia()
def hazmalla(P, T, n='m'): me = bpy.data.meshes.new(n); me.vertices.add(len(P)); me.vertices.foreach_set('co', np.asarray(P, np.float32).ravel()); me.loops.add(len(T) * 3); me.loops.foreach_set('vertex_index', np.asarray(T, np.int32).ravel()); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start', np.arange(0, len(T) * 3, 3, dtype=np.int32)); me.update(calc_edges=True); return me
def caras(me): T = np.empty(len(me.polygons) * 3, np.int32); me.loops.foreach_get('vertex_index', T); return T.reshape(-1, 3)
PP, TT, o = [], [], 0                                 # cada pieza, soldada y tapada: así se sabe qué es dentro
for i in range(Q.max() + 1):
    f = F[Q == i]; u, g = np.unique(f, return_inverse=True); bm = bmesh.new(); bm.from_mesh(hazmalla(V[u], g.reshape(-1, 3))); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=5e-6); ab = [e for e in bm.edges if len(e.link_faces) == 1]; n0 = len(ab); bmesh.ops.holes_fill(bm, edges=ab, sides=0); bmesh.ops.triangulate(bm, faces=[f_ for f_ in bm.faces if len(f_.verts) > 3]); m = bpy.data.meshes.new('p'); bm.to_mesh(m); dice('pieza', i, len(m.polygons), 'caras; bordes abiertos', n0, '->', sum(len(e.link_faces) == 1 for e in bm.edges)); bm.free(); PP.append(puntos(m)); TT.append(caras(m) + o); o += len(PP[-1])
P, T = np.concatenate(PP), np.concatenate(TT); tr = vdb.createLinearTransform(voxelSize=H); nivel = lambda p, t=None, q=None: vdb.FloatGrid.createLevelSetFromPolygons(np.asarray(p, np.float32), triangles=None if t is None or not len(t) else np.asarray(t, np.uint32), quads=None if q is None or not len(q) else np.asarray(q, np.uint32), transform=tr, halfWidth=5)
g0 = nivel(P, T); p, t, q = g0.convertToPolygons(isovalue=R); g1 = nivel(p, t, q); dice('engordada')
lo, hi = np.array([-.24, -.44, .40]), np.array([.24, .04, .96]); a, b = np.floor(lo / H).astype(int), np.ceil(hi / H).astype(int); A0, A1 = np.zeros(b - a, np.float32), np.zeros(b - a, np.float32); g0.copyToArray(A0, ijk=tuple(int(x) for x in a)); g1.copyToArray(A1, ijk=tuple(int(x) for x in a))      # la cara va tal cual, sin cerrar rendijas
ej = [(np.arange(a[k], b[k]) * H) for k in range(3)]; ss = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1)); X, Y, Z = np.meshgrid(*ej, indexing='ij', sparse=True); m = ss((X - lo[0]) / .03) * ss((hi[0] - X) / .03) * ss((-.02 - Y) / .05) * ss((Z - .43) / .03) * ss((hi[2] - Z) / .03); g1.copyFromArray(((A0 - R) * m + A1 * (1 - m)).astype(np.float32), ijk=tuple(int(x) for x in a)); p, t, q = g1.convertToPolygons(isovalue=-R); dice('cerrada', len(p))
T = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]] + ([t] if len(t) else [])).astype(np.int32)
par = np.arange(len(p));                              # solo el trozo grande: se propaga la etiqueta más baja hasta que no cambia nada
E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]]])
while True:
    m_ = np.minimum(par[E[:, 0]], par[E[:, 1]]); nu = par.copy(); np.minimum.at(nu, E[:, 0], m_); np.minimum.at(nu, E[:, 1], m_); nu = nu[nu]
    if (nu == par).all(): break
    par = nu
u, k = np.unique(par, return_counts=True); gr = par == u[np.argmax(k)]; T = T[gr[T].all(1)]; us, T = np.unique(T, return_inverse=True); p = p[us]; T = T.reshape(-1, 3); dice(len(u), 'trozos; queda uno de', len(p))
me = hazmalla(p, T); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); vol = bm.calc_volume(signed=True); bm.to_mesh(me); bm.free(); dice('volumen', round(vol, 4)); ob = bpy.data.objects.new('Ligera', me); sc.collection.objects.link(ob); activa(ob)
def partes(P): ca = P[:, 2] > .44; pa = (P[:, 2] < -.268) & (P[:, 2] > -.47) & (P[:, 1] < .225) & (np.abs(P[:, 0]) < .37) & (np.abs(P[:, 0]) > .06); return [~ca & ~pa, ca, pa & ~ca]
for i, n in enumerate(cu):
    me = ob.data; P = puntos(me); m = partes(P)[i]; T = caras(me); suyas = int((m[T].sum(1) >= 2).sum()); g = ob.vertex_groups.new(name=f'g{i}'); g.add(np.flatnonzero(m).tolist(), 1., 'REPLACE'); g.add(np.flatnonzero(~m).tolist(), 0., 'REPLACE'); d = ob.modifiers.new('d', 'DECIMATE'); d.vertex_group = g.name; d.ratio = (len(T) - suyas + n) / len(T); d.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d'); ob.vertex_groups.clear(); dice('parte', i, 'de', suyas, 'a', n)
me = ob.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-5); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); dice('ligera', len(bm.faces), 'caras', sum(len(e.link_faces) != 2 for e in bm.edges), 'bordes malos; tuneles', (2 - (len(bm.verts) - len(bm.edges) + len(bm.faces))) // 2); bm.to_mesh(me); bm.free(); np.savez(D + 'h/entera.npz', V=puntos(me), F=caras(me))
m = bpy.data.materials.new('gris'); m.use_nodes = True; pp = m.node_tree.nodes['Principled BSDF']; pp.inputs['Base Color'].default_value = (.55, .5, .45, 1); pp.inputs['Roughness'].default_value = .6; me.materials.clear(); me.materials.append(m)
for f in me.polygons: f.use_smooth = True
luz(sc); bpy.ops.wm.save_as_mainfile(filepath=D + 'h/entera.blend')
for n, c, g, a, e in (('medio', (0, 0, 0), 40, 0, 2.15), ('cara2', (0, 0, .68), 55, 5, .72), ('boca', (0, -.25, .58), 25, 5, .36), ('patas', (0, 0, -.36), 20, 12, .80), ('nuca', (0, .2, .66), 200, 10, .55), ('talon', (.15, .1, -.34), 110, 10, .40)): foto(sc, D + f'h/e_{n}.png', c, 6, g, a, e, 560, 560)
dice('fotos')
