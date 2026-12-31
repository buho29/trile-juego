# La mesa: a su medida, con las patas más cortas, el tablero plano y lo demás horneado (texturas/mesa*.jpg). La cambia en piezas_juego.blend. Para llevarla al juego: ../completo.py trae puerto Mesa --materiales --exporta.
# Lo llama juego_piezas.py al acabar; para tocar solo la mesa, basta con ejecutar este:  mesa.py [rapido]      rapido: sin hornear ni guardar, para mirar la forma
# La malla de Triverse viene partida por las costuras de su textura: hay que soldarla antes de aligerarla. Sin soldar, cada trozo encoge por su lado y quedan grietas por las que se ve el mar.
import bpy, bmesh, os, sys, math, time
import numpy as np
from mathutils import Matrix
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from horno import activa, hornea, guarda, despliega, final
RAPIDO = 'rapido' in sys.argv; t0 = time.time(); dice = lambda *a: print(f'{time.time() - t0:5.1f} s', *a); SUELO, MESA = -1.005, -.3413
bpy.ops.wm.open_mainfile(filepath=D + '/piezas_juego.blend'); sc = bpy.context.scene; O = bpy.data.objects
if 'Mesa' in O: O.remove(O['Mesa'])
for m in list(bpy.data.materials):
    if m.name.split('.')[0] in ('Mesa', 'Tablero'): bpy.data.materials.remove(m)
for i in list(bpy.data.images):
    if i.name.startswith(('mesa', 'tablero')): bpy.data.images.remove(i)

# ---------- A su medida ----------
antes = set(O); bpy.ops.import_scene.gltf(filepath=D + '/guia/mesa_triverse.glb'); nuevos = [o for o in O if o not in antes]; alta = next(o for o in nuevos if o.type == 'MESH' and len(o.data.vertices) > 200000); w = alta.matrix_world.copy(); alta.parent = None; alta.data.transform(w); alta.matrix_world = Matrix.Identity(4)
for o in nuevos:
    if o is not alta: O.remove(o)
P = np.empty(len(alta.data.vertices) * 3); alta.data.vertices.foreach_get('co', P); P = P.reshape(-1, 3); a, z = P.min(0), P.max(0); E = 1.80 / (z[0] - a[0]); P = (P - [(a[0] + z[0]) / 2, (a[1] + z[1]) / 2, a[2]]) * E; alto = (z[2] - a[2]) * E
PATA = .485; baja = alto - (MESA - SUELO); P[:, 2] = np.where(P[:, 2] < PATA, P[:, 2] * (PATA - baja) / PATA, P[:, 2] - baja); P[:, :2] *= -1; fondo = (z[1] - a[1]) * E; P += [0, .1967 + fondo / 2, SUELO]          # la calavera, hacia el jugador
cima = np.median(P[P[:, 2] > MESA - .01][:, 2]); P[:, 2] += MESA - cima; alta.data.vertices.foreach_set('co', P.ravel()); alta.data.update(); dice('fondo', round(fondo, 3), 'patas', round((PATA - baja) / PATA, 2), 'tablero de', P[:, 1].min().round(3), 'a', P[:, 1].max().round(3))

# ---------- La forma ligera, cerrada ----------
abiertas = lambda bm: [e for e in bm.edges if len(e.link_faces) == 1]
def lazos(bordes):                                    # los bordes abiertos, agrupados por agujero
    s, L = set(bordes), []
    while s:
        pila = [s.pop()]; g = list(pila)
        while pila:
            for v in pila.pop().verts:
                for k in v.link_edges:
                    if k in s: s.discard(k); pila.append(k); g.append(k)
        L.append(g)
    return L
mesa = bpy.data.objects.new('Mesa', alta.data.copy()); sc.collection.objects.link(mesa); me = mesa.data; me.name = 'Mesa'
bm = bmesh.new(); bm.from_mesh(me); n = len(abiertas(bm)); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5); dice('bordes abiertos:', n, 'y, soldada,', len(abiertas(bm)))
bm.to_mesh(me); bm.free()
for u in [u.name for u in me.uv_layers]: me.uv_layers.remove(me.uv_layers[u])
if 'custom_normal' in me.attributes: me.attributes.remove(me.attributes['custom_normal'])
d = mesa.modifiers.new('d', 'DECIMATE'); d.ratio = .022; activa(mesa); bpy.ops.object.modifier_apply(modifier='d'); dice('aligerada')
bm = bmesh.new(); bm.from_mesh(me); bm.normal_update()
for v in bm.verts:
    lejos = min(.90 - abs(v.co.x), v.co.y - .1967, .1967 + fondo - v.co.y)                       # del borde
    if v.co.z > MESA - .028 and (lejos > .022 or v.normal.z > .55 and v.co.z > MESA - .012): v.co.z = MESA - .0002      # las juntas entre tablas se quedan en el dibujo
# El tablero, de una pieza: se quita lo de dentro y se tapa cosiéndolo al canto, vértice a vértice
X, Y0, Y1 = .9 - .024, .1967 + .024, .1967 + fondo - .024; dentro = lambda v: abs(v.co.x) < X and Y0 < v.co.y < Y1 and v.co.z > MESA - .036
bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(dentro(v) for v in f.verts)], context='FACES'); L = sorted(lazos(abiertas(bm)), key=lambda g: -sum(e.calc_length() for e in g)); dice('agujeros del tablero (m):', [round(sum(e.calc_length() for e in g), 3) for g in L][:12])
for v in {v for e in L[0] for v in e.verts}: v.co.z = MESA - .0002
tapa = bmesh.ops.holes_fill(bm, edges=L[0], sides=0)['faces']; dice('tapa de', [len(f.verts) for f in tapa], 'lados')
resto = lazos(abiertas(bm))
for g in resto:                                       # lo que quedaba en el fondo de alguna junta, debajo del tablero, y dos solapas de 2 mm que trae la malla de Triverse
    if len(g) == 2 and g[0].link_faces[0] is g[1].link_faces[0]: bmesh.ops.delete(bm, geom=[g[0].link_faces[0]], context='FACES')
    else: bmesh.ops.holes_fill(bm, edges=g, sides=0)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bm.normal_update()
plano = lambda f: f.normal.z > .97 and f.calc_center_median().z > MESA - .004
arriba = [f for f in bm.faces if plano(f)]; bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1.2), verts=list({v for f in arriba for v in f.verts}), edges=list({e for f in arriba for e in f.edges})); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bm.normal_update()
for f in bm.faces: f.smooth = True
for e in bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < math.radians(33) and plano(e.link_faces[0]) == plano(e.link_faces[1])
n = len(abiertas(bm)); dice(len(bm.faces), 'triangulos,', n, 'bordes abiertos,', sum(f.calc_area() < 1e-10 for f in bm.faces), 'triangulos sin superficie'); bm.to_mesh(me); bm.free()
if n: raise SystemExit('la mesa tiene agujeros')

# ---------- Al horno ----------
SACO = .010                                           # desde cuánto se mira la mesa original, en metros: con más, en los adornos se acierta en el de al lado
blanco = lambda C: (C[..., 2] > .88 * C[..., 0]) & (C.max(-1) > .22)                            # lo que Triverse dejó sin pintar, en el fondo de las juntas
if not RAPIDO:
    me.materials.clear(); me.materials.append(bpy.data.materials.new('tmp')); me.materials[0].use_nodes = True; me.polygons.foreach_set('material_index', [0] * len(me.polygons)); despliega([mesa], .003, 60); me.uv_layers.active = me.uv_layers['horno']; dice('desplegada')
    guarda(hornea([mesa], 'mesa', 2048, desde=[alta], saco=SACO, tacha=blanco), 'mesa.jpg', 88); dice('color')
    guarda(hornea([mesa], 'mesa_n', 1024, 'NORMAL', desde=[alta], color=False, saco=SACO), 'mesa_relieve.jpg', 90); dice('relieve')
    canal = lambda n, de, v: np.array(hornea([mesa], n, 1024, desde=[alta], sale=de, color=False, saco=SACO, vacio=(v, v, v)).pixels[:]).reshape(-1, 4)[:, 0]
    g, h = canal('mesa_r', 'Roughness', .6), canal('mesa_m', 'Metallic', 0); q = bpy.data.images.new('mesa_orm', 1024, 1024, alpha=False); q.colorspace_settings.name = 'Non-Color'; q.pixels = np.c_[np.ones(len(g)), g, h, np.ones(len(g))].astype(np.float32).ravel(); guarda(q, 'mesa_orm.jpg', 88); dice('brillo')
    for i in list(bpy.data.images):                   # las del horno, fuera: el material carga las de la carpeta
        if i.name.startswith('mesa'): bpy.data.images.remove(i)
    me.materials.clear(); me.materials.append(final('Mesa', 'mesa.jpg', 'mesa_relieve.jpg', 'mesa_orm.jpg', uv='horno')); me.materials.append(final('Tablero', 'tablero.jpg', 'tablero_relieve.jpg', rug=.62, uv='horno'))
    u = me.uv_layers['horno'].data; x0, x1, y0, y1 = P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max()
    for p in me.polygons:                             # el tablero lleva la foto de sus tablas, con más detalle
        if p.normal.z > .97 and p.center.z > MESA - .006:
            p.material_index = 1
            for li in p.loop_indices: c = me.vertices[me.loops[li].vertex_index].co; u[li].uv = (1 - (c.x - x0) / (x1 - x0), 1 - (c.y - y0) / (y1 - y0))
    O.remove(alta); bpy.data.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=D + '/piezas_juego.blend'); dice('hecha')
