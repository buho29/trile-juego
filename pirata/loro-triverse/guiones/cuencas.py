# Abre los ojos en la malla ligera: corta por el borde del párpado y deja un canto hacia dentro -> h/ligera.npz (V, F, canto)
import sys; sys.path.insert(0, 'trabajo')
from comun import *
import bmesh
z, e = np.load(D + 'h/entera.npz'), np.load(D + 'h/ojos.npz'); sc = vacia(); me = bpy.data.meshes.new('Ligera'); me.from_pydata(z['V'].tolist(), [], z['F'].tolist()); me.update(); o = bpy.data.objects.new('Ligera', me); sc.collection.objects.link(o); piel, canto = bpy.data.materials.new('piel'), bpy.data.materials.new('canto'); me.materials.append(piel); me.materials.append(canto)
for L in 'LR':
    c, r, B, m = e[L + '_c'], float(e[L + '_r']), e[L + '_borde'], e[L + '_medio']; n = len(B); P = np.r_[c + B * (r - .016), c + B * (r * 1.45), [c + m * (r - .016)], [c + m * r * 1.75]]; F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(2 * n, (i + 1) % n, i) for i in range(n)] + [(2 * n + 1, n + i, n + (i + 1) % n) for i in range(n)]
    k = bpy.data.meshes.new('k'); k.from_pydata(P.tolist(), [], F); k.update(); k.materials.append(piel); k.materials.append(canto); k.polygons.foreach_set('material_index', [1] * len(F)); bm = bmesh.new(); bm.from_mesh(k); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(k); bm.free(); ko = bpy.data.objects.new('k', k); sc.collection.objects.link(ko); b = o.modifiers.new('b', 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.object = ko; b.solver = 'EXACT'; b.material_mode = 'INDEX'; activa(o); bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(ko); dice(L, len(o.data.polygons), 'caras,', sum(p.material_index == 1 for p in o.data.polygons), 'del corte')
me = o.data; bm = bmesh.new(); bm.from_mesh(me); fuera = []
for f in bm.faces:                                    # el fondo del hueco, fuera: queda detrás del ojo
    if f.material_index == 1:
        L = 'L' if f.calc_center_median().x > 0 else 'R'
        if all(np.linalg.norm(np.array(v.co) - e[L + '_c']) < float(e[L + '_r']) - .0155 for v in f.verts): fuera.append(f)
bmesh.ops.delete(bm, geom=fuera, context='FACES'); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=2e-5); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-5); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); ab = [x for x in bm.edges if len(x.link_faces) == 1]; dice('quedan', len(bm.faces), 'caras;', sum(f.material_index == 1 for f in bm.faces), 'de canto; bordes abiertos', len(ab), 'malos', sum(len(x.link_faces) > 2 for x in bm.edges)); bm.to_mesh(me); bm.free()
T = np.array([list(p.vertices) for p in me.polygons]); k = np.array([p.material_index for p in me.polygons]) == 1; np.savez(D + 'h/ligera.npz', V=puntos(me), F=T, canto=k)
for i, c_ in ((piel, (.55, .5, .45, 1)), (canto, (.8, .15, .1, 1))): i.use_nodes = True; i.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = c_
luz(sc); s = bpy.data.objects['Ligera']
for f in me.polygons: f.use_smooth = f.material_index == 0
for L in 'LR': bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=float(e[L + '_r']) - .0035, location=e[L + '_c']); bpy.ops.object.shade_smooth()
for n, c, g, a, es in (('cara', (0, 0, .68), 0, 0, .72), ('cara2', (0, 0, .68), 55, 5, .72), ('ojo', (.16, -.18, .74), 45, 0, .26), ('ojor', (-.16, -.18, .74), -45, 0, .26)): foto(sc, D + f'h/c_{n}.png', c, 6, g, a, es, 560, 560)
