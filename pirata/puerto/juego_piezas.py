# Prepara las piezas de piezas_taller.blend para el juego y las deja en piezas_juego.blend: quita las caras que no se ven, hornea su color en una sola textura (piezas.jpg),
# aligera las monedas y levanta la obra: suelo, muro, columna, barandilla y fachada. Al acabar llama a mesa.py y a vaso.py, que hacen la mesa y los vasos. Para llevarlas al juego: ../completo.py trae puerto --exporta.
#   juego_piezas.py [rapido]      rapido: sin hornear ni texturas, para mirar las formas
# En el juego: x a la derecha del pirata, y arriba, z hacia su espalda. Aquí: x igual, y = -z, z = y. Las piezas miran a -y, y el jugador está en +y.
import bpy, bmesh, sys, os, math, random, time, json
import numpy as np
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); import malla
from malla import Malla, PI, MADERA, HIERRO, CRISTAL, ORO, NEGRO
from horno import activa, hornea, guarda, despliega, final, T
RAPIDO = 'rapido' in sys.argv; t0 = time.time(); dice = lambda *a: print(f'{time.time() - t0:5.1f} s', *a)
bpy.ops.wm.open_mainfile(filepath=D + '/piezas_taller.blend'); sc = bpy.context.scene; O = bpy.data.objects; malla.TIRAS = [tuple(t) for t in json.load(open(D + '/vetas.json'))]; R = malla.R; R.seed(11)
SUELO, MESA = -1.005, -.3413
def suelta(o):                                        # la deja en el origen, sin padre ni giro
    o.parent = None; o.matrix_world = Matrix.Identity(4)
def junta(n, *o): activa(*o); bpy.ops.object.join(); o[0].name = o[0].data.name = n; return o[0]
tri = lambda o: (o.data.calc_loop_triangles(), len(o.data.loop_triangles))[1]

# ---------- Una caja de tablas: por ella llegan las copas, y sirve de apoyo ----------
def cajon():
    m = Malla('Cajon'); a, f, h, g = .62, .58, MESA - SUELO, .022; n = 5      # su tapa, a la altura del tablero
    for s in (-1, 1):
        for i in range(n):
            z = h * (i + .5) / n; m.caja((0, s * (f / 2 - g / 2), z), (a - .02, g, h / n - .006), b=.005, tuerce=.004); m.caja((s * (a / 2 - g / 2), 0, z), (g, f - .02, h / n - .006), b=.005, tuerce=.004)
        for x in (-1, 1): m.caja((x * (a / 2 - .034), s * (f / 2 + .009), h / 2), (.068, .020, h), b=.005); m.caja((x * (a / 2 + .009), s * (f / 2 - .034), h / 2), (.020, .068, h), b=.005)
        for x in (-1, 1):
            for z in (.05, h - .05): m.remache((x * (a / 2 - .034), s * (f / 2 + .018), z), (0, s, 0), .008)
    m.caja((0, 0, h / 2), (a - .06, f - .06, h - .05), NEGRO, b=.001, seg=1); an = (a + .036) / 6
    for i in range(6): m.caja((-(a + .036) / 2 + an * (i + .5), 0, h - .011), (an - .004, f + .036, .022), b=.005, eje=1)
    return m.objeto()
b = O['Cofre_bisagras']; cofre = O['Cofre']; tapa = O['Cofre_tapa']; EJE = tapa.location.copy()
for o in (b, tapa): m = o.matrix_local.copy(); o.parent = None; o.matrix_world = Matrix.Translation(o.location) if o is b else Matrix.Identity(4)
bpy.context.view_layer.update(); activa(b); bpy.ops.object.transform_apply(location=True, rotation=False, scale=False); suelta(cofre); cofre = junta('Cofre', cofre, b)
barril, farol, remate, brazo, cristal = (O[n] for n in ('Barril', 'Farol', 'Farol_remate', 'Farol_brazo', 'Farol_cristal'))
for o in (barril, farol, remate, brazo, cristal): suelta(o)
caja = cajon(); piezas = [cofre, tapa, barril, farol, remate, brazo, caja]

# ---------- Fuera las caras que no se ven desde ningún sitio ----------
def limpia(o, lejos=.12):
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); A = BVHTree.FromBMesh(bm); az = random.Random(3); quita = []
    dirs = []
    for i in range(40): z = 1 - 2 * (i + .5) / 40; a = i * 2.39996; s = math.sqrt(1 - z * z); dirs.append(V((s * math.cos(a), s * math.sin(a), z)))
    for f in bm.faces:                                # se mira desde muchos puntos de la cara: con pocos, los de una chapa larga caían todos debajo de un remache y se borraba entera
        n = f.normal; c = f.calc_center_median(); P = [c.lerp(v.co, k) for v in f.verts for k in (.35, .8, .97)] + [c.lerp((v.co + w.co) / 2, k) for v, w in zip(f.verts, list(f.verts)[1:] + [f.verts[0]]) for k in (.3, .6, .93)] + [c]
        if f.calc_area() > 6e-4: T = [(c, v.co, w.co) for v, w in zip(f.verts, list(f.verts)[1:] + [f.verts[0]])]; P += [a + (b - a) * u + (d - a) * v for a, b, d in T for u, v in ((x, y) if x + y < 1 else (1 - x, 1 - y) for x, y in ((az.random(), az.random()) for _ in range(12)))]
        if not any((lambda h: h[0] is None or h[3] > lejos)(A.ray_cast(p + n * .0008, d)) for p in P for d in dirs if d.dot(n) > .08): quita.append(f)
    bmesh.ops.delete(bm, geom=quita, context='FACES'); bm.to_mesh(me); bm.free(); return len(quita)
for o in piezas: a = tri(o); q = limpia(o); dice(f'{o.name:14} {a:6} -> {tri(o):6} triangulos')

# ---------- El color de todas, horneado en una textura ----------
def viste(o, mapa, uv='horno'):                       # cambia los materiales de trabajo por los del juego y tira lo que ya no hace falta
    for i, s in enumerate(o.material_slots): s.material = mapa[s.material.name.split(' (')[0]]
    for u in [u.name for u in o.data.uv_layers if u.name != uv]: o.data.uv_layers.remove(o.data.uv_layers[u])
    for c in [c.name for c in o.data.color_attributes]: o.data.color_attributes.remove(o.data.color_attributes[c])
if not RAPIDO:
    despliega(piezas); dice('desplegadas')
    for n in bpy.data.materials:
        for x in n.node_tree.nodes if n.node_tree else ():
            if x.type == 'AMBIENT_OCCLUSION': x.samples = 24
    for i, o in enumerate(piezas): o.location.x = 3 * i          # separadas, para que no se hagan sombra unas a otras
    guarda(hornea(piezas, 'piezas', 2048), 'piezas.jpg', 88); dice('horneadas')
    for o in piezas: o.location.x = 0
    M = {MADERA: final('Madera piezas', 'piezas.jpg', rug=.68, uv='horno'), HIERRO: final('Hierro piezas', 'piezas.jpg', rug=.52, metal=.45, uv='horno')}; M[NEGRO] = M[MADERA]
    for o in piezas: viste(o, M)
c = final('Cristal farol', base=(.95, .62, .28), rug=.4, brillo=(1, .42, .10, 1.6)); cristal.data.materials.clear(); cristal.data.materials.append(c)

# ---------- Las monedas, con menos caras y su sombra en los vértices ----------
mo, fo = O['Monedas'], O['Monedas_fondo']; suelta(mo); suelta(fo); n1 = 22 if False else 20; me = mo.data; k = len(malla.V((0, 0, 0)))  # (cada moneda de monedas.py son 20 lados por 10 aros)
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); vistas = set(); M = Malla('Monedas'); az = random.Random(4); discos = []
for v in bm.verts:
    if v in vistas: continue
    pila, isla = [v], []; vistas.add(v)
    while pila:
        w = pila.pop(); isla.append(w)
        for e in w.link_edges:
            u = e.other_vert(w)
            if u not in vistas: vistas.add(u); pila.append(u)
    P = np.array([x.co for x in isla]); c = P.mean(0); w = np.linalg.eigh((P - c).T @ (P - c))[1][:, 0]; discos.append((V(c), V(w if w[2] > 0 else -w)))
bm.free(); r, g = .040, .0062; K = 11
for c, n in discos:                                   # solo la cara de arriba, el borde y el canto
    q = Matrix.Translation(c) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(az.uniform(0, 6), 4, 'Z'); aros = [(r, -g * .6), (r * .96, g), (r * .74, g * .5)]
    P = [V((a * math.cos(2 * PI * j / K), a * math.sin(2 * PI * j / K), z)) for a, z in aros for j in range(K)] + [V((0, 0, g * .5))]; F = [(i * K + j, i * K + (j + 1) % K, (i + 1) * K + (j + 1) % K, (i + 1) * K + j) for i in range(2) for j in range(K)] + [(2 * K + j, 2 * K + (j + 1) % K, 3 * K) for j in range(K)]
    M.pon(P, F, [[(0, 0)] * len(f) for f in F], ORO, az.uniform(.88, 1.08), q)
F0 = Malla('fondo'); H = [tuple(v.co) for v in fo.data.vertices]; M.pon(H, [tuple(p.vertices) for p in fo.data.polygons], [[(0, 0)] * len(p.vertices) for p in fo.data.polygons], ORO, .5); O.remove(mo); O.remove(fo); mo = M.objeto(liso=50)
def sombra(o, lejos, rayos=36, piso=.28, fuerza=1.):  # oclusión en los vértices, multiplicando lo que ya tuvieran
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); A = BVHTree.FromBMesh(bm); at = me.color_attributes['tono']; col = np.empty(len(me.loops) * 4, np.float32); at.data.foreach_get('color', col); col = col.reshape(-1, 4); dirs = []
    for i in range(rayos * 2): z = 1 - 2 * (i + .5) / (rayos * 2); a = i * 2.39996; s = math.sqrt(1 - z * z); dirs.append(V((s * math.cos(a), s * math.sin(a), z)))
    memo = {}
    for p in me.polygons:
        n = p.normal; c = p.center
        for li in p.loop_indices:
            vi = me.loops[li].vertex_index; k = (vi, round(n.x, 1), round(n.y, 1), round(n.z, 1))
            if k not in memo:
                x = me.vertices[vi].co.lerp(c, .12) + n * .0015; s = w = 0.
                for d in dirs:
                    e = d.dot(n)
                    if e > .05: h = A.ray_cast(x, d, lejos); w += e; s += e * (0 if h[0] is not None else 1)
                memo[k] = piso + (1 - piso) * (s / w) ** fuerza
            col[li, :3] *= memo[k]
    at.data.foreach_set('color', col.ravel()); bm.free()
sombra(mo, .12); oro = final('Oro', base=(.82, .50, .11), rug=.34, metal=.82); mo.data.materials.clear(); mo.data.materials.append(oro); mo.data.uv_layers.remove(mo.data.uv_layers[0]); dice('monedas', len(discos), tri(mo), 'triangulos')

# ---------- La obra ----------
G = lambda x, z, y=SUELO: V((x, -z, y)); COL, ANT = V((1.15, 2.65)), V((-3.4, -.72)); MUR = V((3.35, -.15)); FAC = -3.45      # en metros del juego (x, z): la columna, la esquina de la barandilla, la del muro y la fachada
o_ = Malla('Obra'); ALTO = 3.3; LOSA, SILLAR, PIEDRA, FACHADA = 'Losas', 'Muro', 'Piedra', 'Fachada'
def pared(a, b, alto, mat, esc=3.2, u0=0., n=(10, 6)):       # de a hasta b, mirando a la izquierda de quien va de a hacia b
    L = (b - a).length; P = [[(lambda q: G(q.x, q.y, SUELO + alto * j / n[1]))(a.lerp(b, i / n[0])) for i in range(n[0] + 1)] for j in range(n[1] + 1)]; o_.rejilla(P, lambda j, i: ((u0 + L * i / n[0]) / esc, alto * j / n[1] / esc), mat, 1.)
pared(MUR, COL, ALTO, SILLAR); pared(V((3.35, FAC)), MUR, ALTO, SILLAR, u0=1.3); borde = [G(3.35, FAC), G(*MUR), G(*COL), G(*(COL + (COL - ANT).normalized() * .1)), G(*ANT), G(-3.4, FAC)]
x0, x1 = -3.55, 3.5; PIE = .052; alt = (x1 - x0) / 2 * (1 - PIE); o_.pon([G(x0, FAC), G(x1, FAC), G(x1, FAC, SUELO + alt), G(x0, FAC, SUELO + alt)], [(0, 1, 2, 3)], [[(0, PIE), (1, PIE), (1, 1), (0, 1)]], FACHADA)      # PIE: la tira de suelo que trae el dibujo por abajo
N = 28; esq = [V((p.x, p.y)) for p in borde]; dentro = lambda x, y: all((b.x - a.x) * (y - a.y) - (b.y - a.y) * (x - a.x) > -.02 for a, b in zip(esq, esq[1:] + esq[:1])) or all((b.x - a.x) * (y - a.y) - (b.y - a.y) * (x - a.x) < .02 for a, b in zip(esq, esq[1:] + esq[:1]))
o_.pon([V((p.x, p.y, SUELO)) for p in borde][::-1], [tuple(range(len(borde)))], [[(p.x / 2.6, p.y / 2.6) for p in borde][::-1]], LOSA)
fila = lambda h0, h1, r, K=22: o_.rejilla([[G(COL.x + math.cos(2 * PI * j / K) * (r + d), COL.y - math.sin(2 * PI * j / K) * (r + d), SUELO + h) for j in range(K)] for h, d in ((h0 + .004, -.018), (h0 + .018, 0), (h1 - .018, 0), (h1 - .004, -.018))], lambda i, j: (j / K * 2 * PI * r / 1.1, (h0, h0 + .02, h1 - .02, h1)[i] / 1.1), PIEDRA, R.uniform(.86, 1.06), True)
o_.rejilla([[G(COL.x + math.cos(2 * PI * j / 16) * .28, COL.y - math.sin(2 * PI * j / 16) * .28, SUELO + z) for j in range(16)] for z in (0, ALTO)], lambda i, j: (0, 0), PIEDRA, .35, True); h = 0
for i in range(12): q = R.uniform(.22, .32); fila(h, h + q, .30 if i else .345); h += q
# la barandilla: zócalo, balaustres y pasamanos a trozos
def barandilla(a, b, desde=.0):
    L = (b - a).length; e = (b - a) / L; n = V((-e.y, e.x)); giro = Matrix.Rotation(math.atan2(-e.y, e.x), 4, 'Z'); lugar = lambda t, y=0.: Matrix.Translation(G(*(a + e * t), SUELO + y)) @ giro; t = desde
    while t < L - .05:
        q = min(R.uniform(1.05, 1.35), L - t)
        if L - t - q < .4: q = L - t
        o_.caja((q / 2, 0, .055), (q - .008, .30, .11), PIEDRA, b=.012, M=lugar(t), tono=R.uniform(.88, 1.05), seg=1, tuerce=.002); o_.caja((q / 2, 0, .485), (q - .008, .30, .125), PIEDRA, b=.018, M=lugar(t), tono=R.uniform(.92, 1.08), seg=2, tuerce=.002); t += q
    k = round((L - desde - .30) / .43)
    for i in range(k): o_.torno([(.0, .105), (.082, .108), (.086, .125), (.086, .150), (.058, .165), (.050, .180), (.068, .215), (.083, .255), (.080, .295), (.056, .350), (.046, .375), (.062, .388), (.062, .402), (.078, .412), (.080, .428)], (0, 0, 0), 12, PIEDRA, lugar(desde + .22 + (L - desde - .40) * i / (k - 1)))
barandilla(COL, ANT, .26); barandilla(ANT, V((-3.4, FAC)), .20)
o_.caja((0, 0, .32), (.40, .40, .64), PIEDRA, b=.018, M=Matrix.Translation(G(*ANT)), seg=1); o_.caja((0, 0, .665), (.46, .46, .07), PIEDRA, b=.016, M=Matrix.Translation(G(*ANT)), seg=1); obra = o_.objeto(liso=40); dice('obra', tri(obra), 'triangulos')
sombra(obra, .9, 30, .35)
if all(os.path.exists(T + f + '.jpg') for f in ('losas', 'muro', 'fachada', 'piedra')):
    M = {LOSA: final('Losas', 'losas.jpg', 'losas_relieve.jpg', rug=.86, fuerza=.9), SILLAR: final('Muro', 'muro.jpg', 'muro_relieve.jpg', rug=.88, fuerza=1.), PIEDRA: final('Piedra', 'piedra.jpg', rug=.85), FACHADA: final('Fachada', 'fachada.jpg', rug=.9)}
    for s in obra.material_slots: s.material = M[s.material.name.split(' (')[0]]

# ---------- La bandera, con el vuelo hecho ----------
f = Malla('Bandera'); an, al = .78, 1.05; onda = lambda u, v: .035 * math.sin(u * 9 + v * 2.2) * (.25 + v) + .02 * math.sin(u * 17 - v * 5) * v
f.rejilla([[V(((u - .5) * an, onda(u, v) - .03, -v * al)) for u in np.linspace(0, 1, 15)][::1] for v in np.linspace(1, 0, 13)], lambda i, j: (j / 14, i / 12), 'Tela', 1.); f.tubo([(-an / 2 - .10, 0, .012), (an / 2 + .10, 0, .012)], .020, 8, MADERA); tela = f.objeto(liso=80)
if True:
    t = final('Tela', 'bandera.png', rug=.85); t.use_backface_culling = False; p = t.node_tree.nodes['Principled BSDF']; i = next(x for x in t.node_tree.nodes if x.type == 'TEX_IMAGE'); t.node_tree.links.new(i.outputs[1], p.inputs['Alpha'])
    for s in tela.material_slots: s.material = t if s.material.name.startswith('Tela') else final('Palo', base=(.12, .06, .028), rug=.7)

# ---------- Al juego ----------
for o in list(O):
    if o.type != 'MESH': O.remove(o)
tapa.location = EJE; bpy.data.orphans_purge(do_recursive=True); total = 0
for o in O: total += tri(o); dice(f'{o.name:14} {tri(o):6} triangulos')
dice('total', total); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=D + '/piezas_juego.blend')
import runpy; runpy.run_path(D + '/mesa.py'); runpy.run_path(D + '/vaso.py')          # la mesa y los vasos
