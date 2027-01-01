# monta.py (Blender) : piel, ojos, párpados, huesos, el catalejo y la percha (enseres.py) -> loro.blend, listo para completo.py trae loro
from comun import *
from esqueleto import HUESOS, NOMBRES, MIRA, OJO
import bmesh
from mathutils import Quaternion
sc = vacia(); sc.name = 'Loro'; R_ = math.radians
uni = lambda v: np.asarray(v, float) / np.linalg.norm(v)

# ---------- Los ojos: por dónde gira cada párpado ----------
e = np.load('ojos.npz'); EJE = {}
for L in 'LR':
    B, m0, u, der, arr = e[L + '_borde'], e[L + '_medio'], e[L + '_u'], e[L + '_der'], e[L + '_arr']; s = 1 if L == 'L' else -1; mejor = None
    for gi in np.arange(-30, 31, 2.5):                # el eje que deja el hueco más estrecho visto desde él: así el párpado se mueve lo mínimo
        for ti in np.arange(-25, 26, 2.5):
            A = uni(np.cos(R_(ti)) * (np.cos(R_(gi)) * der + np.sin(R_(gi)) * u) + np.sin(R_(ti)) * arr); M = uni(m0 - (m0 @ A) * A); Z = np.cross(A, M); Z = Z if Z[2] > 0 else -Z; q = B - np.outer(B @ A, A); k = np.linalg.norm(q, axis=1) > .30; f = np.degrees(np.arctan2(q @ Z, q @ M)); c = f[k].max() - f[k].min() + .05 * (abs(gi) + abs(ti))
            if mejor is None or c < mejor[0]: mejor = (c, A, M, Z, f[k].max(), f[k].min(), gi, ti)
    c, A, M, Z, sube, baja, gi, ti = mejor
    if np.cross(A, M) @ Z < 0: A = -A                 # que girar en positivo sea subir
    EJE[L] = dict(A=A, M=M, Z=np.cross(A, M), sube=sube, baja=baja); dice('ojo', L, 'hueco de', round(baja), 'a', round(sube), 'grados; eje', gi, ti)

# ---------- La malla de los ojos: globos, párpados y canto ----------
V, F, UV, G = [], [], [], []                          # G: a qué hueso va cada punto
def mete(P, caras, uv, hueso): o = len(V); V.extend(P); UV.extend(uv); G.extend([hueso] * len(P)); F.extend([tuple(i + o for i in c) for c in caras])
def reja(na, nb, da=False): return [(i * nb + j, i * nb + (j + 1) % nb, (i + 1) * nb + (j + 1) % nb, (i + 1) * nb + j) for i in range(na - 1) for j in range(nb if da else nb - 1)]
ANG = 52                                              # hasta dónde llega el dibujo del ojo, en grados desde la pupila
for L in 'LR':
    c, r = OJO[L]; g = uni(MIRA[L]); ho = uni(np.cross([0, 0, 1], g)); ve = np.cross(g, ho); th = np.radians([0.01, 6, 12, 17, 21, 24, 28, 36, 48, 62, 78, 96, 116]); ph = np.arange(28) * 2 * np.pi / 28; P, uv = [], []
    for t in th:
        for p in ph: P.append(c + (r - .0034) * (np.cos(t) * g + np.sin(t) * (np.cos(p) * ho + np.sin(p) * ve))); k = min(np.degrees(t) / ANG, 1) * .235; uv.append((.25 + k * np.cos(p), .5 + 2 * k * np.sin(p)))
    mete(P, [f[::-1] for f in reja(len(th), 28, True)], uv, 'ojo.' + L)
    x = EJE[L]; es = lambda f, a, rr: c + rr * (np.sin(a) * x['A'] + np.cos(a) * (np.cos(f) * x['M'] + np.sin(f) * x['Z'])); al = np.radians(np.linspace(-88, 88, 19)); recorre = x['sube'] - x['baja']
    for nom, borde, sig, largo, col in (('parpado', x['sube'] + 2.0, 1, recorre + 14, .5625), ('bajo', x['baja'] - 2.5, -1, 62, .6875)):
        fi = [0, 0, 1.2, 3.0, 6.0] + list(np.linspace(12, largo, 9)); rad = [r - .0040, r - .0012] + [r - .0009] * 12; P = [es(R_(borde + sig * f), a, q) for f, q in zip(fi, rad) for a in al]; uv = [(col + .045 * np.sin(a), 1 - (.02 if i < 2 else .05 if i == 2 else .11 if i == 3 else .11 + .85 * min(f / 70, 1))) for i, f in enumerate(fi) for a in al]; c_ = reja(len(fi), 19); mete(P, c_ if sig < 0 else [f[::-1] for f in c_], uv, nom + '.' + L)
z = np.load('canto.npz'); mete(z['V'].tolist(), z['F'].tolist(), [(.8125, .5)] * len(z['V']), 'cabeza')
ojos = bpy.data.meshes.new('Loro_ojos'); ojos.from_pydata([tuple(p) for p in V], [], F); ojos.update(); ojos.uv_layers.new(name='UVMap'); ojos.uv_layers.active.data.foreach_set('uv', np.array([UV[l.vertex_index] for l in ojos.loops], np.float32).ravel()); ojos.polygons.foreach_set('use_smooth', [True] * len(ojos.polygons)); oj = bpy.data.objects.new('Loro_ojos', ojos); sc.collection.objects.link(oj)
bm = bmesh.new(); bm.from_mesh(ojos); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bm.to_mesh(ojos); bm.free()

# ---------- La piel ----------
q = np.load('uv.npz'); W = np.load('pesos.npz')['W']; me = bpy.data.meshes.new('Loro'); me.from_pydata(q['V'].tolist(), [], q['F'].tolist()); me.update(); me.uv_layers.new(name='UVMap'); me.uv_layers.active.data.foreach_set('uv', q['U'].astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); lo = bpy.data.objects.new('Loro', me); sc.collection.objects.link(lo); assert len(W) == len(q['V'])
# la pluma azul del pañuelo, también en su lado derecho: la misma, en espejo y con la misma textura
Vp, Fp, Up = q['V'].astype(float), q['F'], q['U'].reshape(-1, 3, 2); co = Vp[Fp].mean(1); t_ = bpy.data.images.load(D + 't.png'); AA = np.empty(t_.size[0] * t_.size[1] * 4, np.float32); t_.pixels.foreach_get(AA); AA = AA.reshape(t_.size[1], t_.size[0], 4)[..., :3]; bpy.data.images.remove(t_); uv_ = Up.mean(1); cf = AA[(uv_[:, 1] * 2047).astype(int), (uv_[:, 0] * 2047).astype(int)]
pl = (cf[:, 2] > cf[:, 0]) & (cf[:, 1] > cf[:, 0] - .04) & (co[:, 0] > .036) & (co[:, 0] < .23) & (co[:, 1] > .15) & (co[:, 1] < .30) & (co[:, 2] > .635) & (co[:, 2] < .73)
ar_ = {}
for i, f in enumerate(Fp):
    for k in range(3): ar_.setdefault(tuple(sorted((f[k], f[(k + 1) % 3]))), []).append(i)
ve_ = [[] for _ in Fp]
for g_ in ar_.values():
    if len(g_) == 2: ve_[g_[0]].append(g_[1]); ve_[g_[1]].append(g_[0])
zona_ = (co[:, 0] > .036) & (co[:, 0] < .23) & (co[:, 1] > .15) & (co[:, 2] > .63) & (co[:, 2] < .735)
for _ in range(2): pl = pl | (zona_ & (np.array([sum(pl[j] for j in v) for v in ve_]) >= 2))
s_ = max((list(c) for c in (lambda vis: [(lambda pila, g: [(g.append(x), [pila.append(j) or vis.add(j) for j in ve_[x] if pl[j] and j not in vis]) for x in iter(lambda: pila.pop() if pila else None, None)] and g)([i], []) for i in np.flatnonzero(pl) if not (i in vis or vis.add(i))])(set())), key=len)
us_, fn_ = np.unique(Fp[s_], return_inverse=True); fn_ = fn_.reshape(-1, 3); P_ = Vp[us_] * [-1, 1, 1] + [-.005, .009, .002]; dice('pluma', len(s_), 'caras', P_.min(0).round(3), P_.max(0).round(3)); n0 = len(Vp); me2 = bpy.data.meshes.new('Loro'); me2.from_pydata(np.r_[Vp, P_].tolist(), [], np.r_[Fp, fn_[:, ::-1] + n0].tolist()); me2.update(); me2.uv_layers.new(name='UVMap'); me2.uv_layers.active.data.foreach_set('uv', np.concatenate([Up, Up[s_][:, ::-1]]).astype(np.float32).ravel()); me2.polygons.foreach_set('use_smooth', [True] * len(me2.polygons)); lo.data = me2; bpy.data.meshes.remove(me); me = me2; me.name = 'Loro'; W = np.r_[W, np.tile(np.eye(len(NOMBRES), dtype=W.dtype)[NOMBRES.index('cabeza')], (len(P_), 1))]
def material(n, color, orm, relieve=None):
    m = bpy.data.materials.new(n); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; p = next(x for x in N if x.type == 'BSDF_PRINCIPLED'); m.use_backface_culling = True
    def tex(f, dato, yy_): t_ = N.new('ShaderNodeTexImage'); t_.image = bpy.data.images.load(TEXTURAS + f, check_existing=True); t_.image.colorspace_settings.name = 'Non-Color' if dato else 'sRGB'; t_.location = (-640, yy_); return t_.outputs[0]
    K.new(tex(color, False, 300), p.inputs['Base Color']); s_ = N.new('ShaderNodeSeparateColor'); s_.location = (-300, 0); K.new(tex(orm, True, 0), s_.inputs[0]); K.new(s_.outputs[1], p.inputs['Roughness']); K.new(s_.outputs[2], p.inputs['Metallic'])
    if relieve: k_ = N.new('ShaderNodeNormalMap'); k_.location = (-300, -300); K.new(tex(relieve, True, -300), k_.inputs['Color']); K.new(k_.outputs[0], p.inputs['Normal'])
    return m
me.materials.append(material('Loro', 'loro.jpg', 'loro_orm.jpg', 'loro_relieve.jpg')); ojos.materials.append(material('Loro ojos', 'loro_ojos.jpg', 'loro_ojos_orm.jpg'))

# ---------- El esqueleto ----------
ar = bpy.data.armatures.new('Loro_esqueleto'); es_ = bpy.data.objects.new('Loro_esqueleto', ar); sc.collection.objects.link(es_); activa(es_); bpy.ops.object.mode_set(mode='EDIT')
for n in NOMBRES: b = ar.edit_bones.new(n); b.head, b.tail = HUESOS[n][1], HUESOS[n][2]; b.parent = ar.edit_bones[HUESOS[n][0]] if HUESOS[n][0] else None
for n in NOMBRES:
    b = ar.edit_bones[n]; L = n[-1]
    if n[:-2] in ('parpado', 'bajo'): x = EJE[L]; b.tail = Vector(b.head) + Vector(x['M']) * b.length; b.align_roll(Vector(x['Z']))
    elif n[:-2] == 'ojo': b.align_roll(Vector((0, 0, 1)))
    elif n.startswith('ala'): b.align_roll(Vector((0, 1, .8)))
    elif n in ('raiz', 'cuerpo', 'pecho', 'cuello', 'cabeza'): b.align_roll(Vector((0, -1, 0)))
    else: b.align_roll(Vector((0, 0, 1)) if abs(Vector(b.tail - b.head).normalized().z) < .8 else Vector((0, -1, 0)))
bpy.ops.object.mode_set(mode='OBJECT'); ar.display_type = 'STICK'; es_.show_in_front = True
for o, pesos in ((lo, W), (oj, None)):
    for i, n in enumerate(NOMBRES):
        if pesos is None: k = [j for j, g in enumerate(G) if g == n]; k and o.vertex_groups.new(name=n).add(k, 1, 'REPLACE'); continue
        k = np.flatnonzero(pesos[:, i] > 0)
        if len(k):
            vg = o.vertex_groups.new(name=n)
            for j in k: vg.add([int(j)], float(pesos[j, i]), 'REPLACE')
    o.parent = es_; mo = o.modifiers.new('Esqueleto', 'ARMATURE'); mo.object = es_; mo.use_deform_preserve_volume = False
es_['parpados'] = {L: [EJE[L]['sube'], EJE[L]['baja']] for L in 'LR'}
# ---------- Los enseres, y la postura en la que se ve aquí. Al juego va con los huesos en reposo: allí los mueve loro.js ----------
with bpy.data.libraries.load(D + 'enseres.blend') as (_, a): a.objects = ['Catalejo', 'Percha']
for o in a.objects: sc.collection.objects.link(o); o.parent = es_
a.objects[0].location, a.objects[0].rotation_euler, a.objects[1].location = (-.95, .10, -.340), (0, 0, .5), (-.95, .48, -.386)
q = lambda eje, g: Quaternion(Vector(eje), R_(g)); B = {b.name: b.matrix_local.to_quaternion() for b in ar.bones}
def gira(h, g): es_.pose.bones[h].rotation_mode = 'QUATERNION'; es_.pose.bones[h].rotation_quaternion = B[h].inverted() @ g @ B[h]
for L, k in (('L', 1), ('R', -1)):
    eje = (ar.bones['ala3.' + L].tail_local - ar.bones['ala1.' + L].head_local).normalized()
    for h, (baja, tuerce, atras) in (('ala1.', (38, 34, -6)), ('ala2.', (8, 22, 0)), ('ala3.', (2, 14, 0))): gira(h + L, q((1, 0, 0), atras) @ q((0, 1, 0), k * baja) @ q(eje, k * tuerce))
    gira('dedos.' + L, q((1, 0, 0), -11))
gira('pico', q((1, 0, 0), -12)); luz(sc, (.50, .53, .58)); bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=AQUI + 'loro.blend', compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True); dice('loro.blend', len(me.polygons), '+', len(ojos.polygons), 'caras;', [(i.name, i.filepath) for i in bpy.data.images if i.source == 'FILE'])
