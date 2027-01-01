# Modela lo que hay encima del cajón por el que llegan las copas, que es lo que ofrece Barbabola: la botella de ron, la de absenta, la garrafa de aguardiente (los chupitos), la cafetera,
# y los tarros de las setas, las pastillas y el somnífero. Las deja en piezas_juego.blend como tres mallas: Botellas (lo que no se transparenta), Botellas_cobre y Botellas_cristal.
# Los dibujos salen de texturas/botellas.jpg, que hace texturas.py. Para llevarlas al juego: ../completo.py trae puerto Botellas Botellas_cobre Botellas_cristal --exporta. Lo llama juego_piezas.py al acabar.
# Medidas en metros desde el centro de la tapa del cajón: x hacia la mesa, y hacia el jugador, z arriba. Por el centro (y entre -0,08 y 0,08) pasan las copas: ahí no se pone nada.
import bpy, os, sys, math, random
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); import malla
from malla import Malla, V, PI, Matrix
from horno import final
COSAS, COBRE, VIDRIO = 'Botellas', 'Cobre', 'Cristal botellas'
bpy.ops.wm.open_mainfile(filepath=D + '/piezas_juego.blend'); O = bpy.data.objects; az = random.Random(5)
for n in ('Botellas', 'Botellas_cobre', 'Botellas_cristal'):
    if n in O: O.remove(O[n])
bpy.data.orphans_purge(do_recursive=True)
m, cu, vi = Malla('Botellas'), Malla('Botellas_cobre'), Malla('Botellas_cristal')

# ---------- Dónde está cada dibujo en botellas.jpg (1024 x 1024; x, y, ancho y alto, desde arriba). Lo mismo que en texturas.py ----------
SITIO = dict(ron=(0, 0, 400, 320), absenta=(400, 0, 400, 320), somnifero=(0, 320, 640, 160), barro=(640, 320, 384, 320), sombrero=(0, 480, 320, 160), cobre=(320, 480, 320, 160),
             corcho=(800, 0, 112, 112), lacre=(912, 0, 112, 112), cuerda=(800, 112, 112, 112), madera=(912, 112, 112, 112), crema=(800, 224, 112, 96), lacre_verde=(912, 224, 112, 96),
             de_ron=(0, 640, 64, 384), de_absenta=(64, 640, 64, 384), rosa=(128, 640, 96, 96), turquesa=(224, 640, 96, 96), amarilla=(320, 640, 96, 96), azul=(416, 640, 96, 96), blanca=(512, 640, 96, 96))
def en(n, u, v):                                      # u a la derecha, v arriba, de 0 a 1
    x, y, a, b = SITIO[n]; return (x + 3 + min(max(u, 0), 1) * (a - 6)) / 1024, 1 - (y + b - 3 - min(max(v, 0), 1) * (b - 6)) / 1024
def torno(d, P, c, K, mat, pinta, tono=1., giro=0., M=None):      # perfil [(radio, altura)] de abajo arriba por fuera. pinta(vuelta, trozo): de 0 a 1 alrededor, y a lo largo del perfil
    L = [0.]
    for a, b in zip(P, P[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    d.rejilla([[V(c) + V((r * math.cos(giro + 2 * PI * j / K), r * math.sin(giro + 2 * PI * j / K), z)) for j in range(K)] for r, z in P], lambda i, j: pinta(j / K, L[i] / L[-1]), mat, tono, True, M)
def radio(P, z):
    for (r0, z0), (r1, z1) in zip(P, P[1:]):
        if z0 <= z <= z1 and z1 > z0: return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return P[-1][0]
def etiqueta(P, c, n, z0, z1, mira, abre):            # papel pegado a la botella. mira: hacia dónde da, en grados desde la mesa; abre: cuánto la rodea
    K, N = 14, 8; A = [(mira - abre / 2 + abre * j / K) * PI / 180 for j in range(K + 1)]; Z = [z0 + (z1 - z0) * i / N for i in range(N + 1)]
    m.rejilla([[V(c) + V(((radio(P, z) + .0010) * math.cos(a), (radio(P, z) + .0010) * math.sin(a), z)) for a in A] for z in Z], lambda i, j: en(n, j / K, i / N), COSAS)
def relleno(P, c, hasta, n, fondo=.006, K=20):        # lo que lleva dentro, hasta esa altura
    Q = [(0, fondo)] + [(max(r - .0028, .001), max(z, fondo)) for r, z in P if r > .004 and z < hasta and z >= fondo * .4] + [(radio(P, hasta) - .0028, hasta), (0, hasta + .0002)]
    torno(m, Q, c, K, COSAS, lambda u, t: en(n, .5, min(t * 1.15, 1)))
    return Q
def corcho(c, z, r, alto, lacre=None):
    torno(m, [(r * .92, z - .006), (r, z + alto * .2), (r * 1.06, z + alto - .0025), (r * .96, z + alto), (0, z + alto)], c, 14, COSAS, lambda u, t: en('corcho', u, t))
    if lacre:                                         # lacre por encima, con sus goterones
        K = 18; cae = [az.uniform(.006, .022) if j % 3 == 0 else az.uniform(.002, .007) for j in range(K)]; rr = r * 1.22
        P = [[V(c) + V((rr * f * math.cos(2 * PI * j / K), rr * f * math.sin(2 * PI * j / K), z + h - (cae[j] if baja else 0))) for j in range(K)] for f, h, baja in ((1., 0, 1), (1.08, .003, 1), (1.05, .009, 0), (1.02, alto, 0), (.80, alto + .004, 0), (0, alto + .005, 0))]
        m.rejilla(P, lambda i, j: en(lacre, j / K, i / 5), COSAS, 1., True)
def cuerda(c, z, r, vueltas=3, g=.0021):
    for i in range(vueltas): m.tubo([V(c) + V((r * math.cos(a), r * math.sin(a), z + i * g * 1.75 + .0006 * math.sin(3 * a + i))) for a in (2 * PI * j / 18 for j in range(18))], g, 5, COSAS, True); pinta_ultimo('cuerda')
def pinta_ultimo(n, d=m):                  # los tubos de malla.py no saben de láminas: se les pone el dibujo después
    for k in range(ULTIMO[0], len(d.uv)): d.uv[k] = [en(n, (u * 3) % 1, v % 1) for u, v in d.uv[k]]
    ULTIMO[0] = len(d.uv)
ULTIMO = [0]
def ya(d=m): ULTIMO[0] = len(d.uv)
def vidrio(P, c, K, tinte, M=None): torno(vi, P, c, K, VIDRIO, lambda u, t: (u, t), M=M); vi.t[-(len(P) - 1) * K:] = [tinte] * ((len(P) - 1) * K)

CLARO, VERDE, AMBAR, NARANJA = (.90, .97, .93), (.07, .26, .04), (.26, .095, .012), (.85, .22, .015)      # cuanto más oscuro el cristal, menos se transparenta (ver puerto.js)

# ---------- El ron: panzuda, de cristal ámbar, con lacre rojo y cuerda en el cuello ----------
c = (.197, -.215, 0); P = [(0, 0), (.050, 0), (.058, .004), (.0645, .022), (.0665, .060), (.0650, .100), (.0585, .130), (.0440, .153), (.0290, .172), (.0215, .194), (.0195, .222), (.0195, .236), (.0235, .238), (.0235, .248), (.0185, .250)]
relleno(P, c, .158, 'de_ron'); etiqueta(P, c, 'ron', .032, .108, 60, 100); vidrio(P, c, 28, AMBAR); corcho(c, .250, .0165, .017, 'lacre'); ya(); cuerda(c, .200, .0228, 4); HUELLAS = [(.197, -.215, .0665), (.062, -.232, .0405), (-.070, -.222, .056), (-.212, -.205, .058), (.118, -.128, .037), (.008, -.131, .034), (-.108, -.126, .0325)]

# ---------- La absenta: alta, estrecha y verde ----------
c = (.062, -.232, 0); P = [(0, 0), (.036, 0), (.0395, .003), (.0405, .012), (.0405, .165), (.0385, .184), (.0290, .204), (.0180, .222), (.0150, .245), (.0145, .290), (.0180, .292), (.0180, .302), (.0140, .303)]
relleno(P, c, .190, 'de_absenta'); etiqueta(P, c, 'absenta', .060, .142, 66, 128); vidrio(P, c, 24, VERDE); corcho(c, .303, .0125, .013, 'lacre_verde')

# ---------- El aguardiente de los chupitos: garrafa de barro con tres equis y su asa ----------
c = (-.070, -.222, 0); P = [(0, 0), (.050, 0), (.0545, .004), (.0560, .015), (.0560, .095), (.0530, .118), (.0420, .140), (.0250, .154), (.0185, .162), (.0180, .174), (.0225, .176), (.0235, .182), (.0215, .187), (.0150, .188)]
g = (58 - 180) * PI / 180; L = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(P[1:], P[2:])); torno(m, P[1:], c, 28, COSAS, lambda u, t: en('barro', u, t), giro=g); corcho(c, .187, .0135, .014); ya()
a = 160 * PI / 180; e = V((math.cos(a), math.sin(a), 0)); m.tubo([V(c) + e * (.0345 - .0165 * math.cos(q) + .030 * math.sin(q)) + V((0, 0, .1475 + .0285 * math.cos(q))) for q in (PI * k / 12 for k in range(13))], .0062, 8, COSAS, arriba=(-e.y, e.x, 0), ry=.0048)
for k in range(ULTIMO[0], len(m.uv)): m.uv[k] = [en('barro', .02, .93)] * len(m.uv[k])
ya()

# ---------- La cafetera de cobre, con el mango de madera ----------
c = (-.212, -.205, 0); P = [(0, 0), (.054, 0), (.0575, .003), (.0580, .010), (.0555, .016), (.0480, .090), (.0420, .128), (.0410, .134), (.0440, .137), (.0440, .142), (.0400, .144)]
pc = lambda u, t: en('cobre', (u * 2) % 1.0001, t); torno(cu, P, c, 26, COBRE, pc); torno(cu, [(.0425, .142), (.0400, .149), (.0280, .160), (.0120, .166), (.0055, .168), (.0050, .173)], c, 22, COBRE, pc); k0 = len(cu.uv)
b = 20 * PI / 180; e = V((math.cos(b), math.sin(b), 0)); N = V((-e.y, e.x, 0))      # el pico, hacia la mesa
def pico(Q):
    A = []
    for i, (r, z, g1, g2) in enumerate(Q):
        t = V((Q[min(i + 1, len(Q) - 1)][0] - Q[max(i - 1, 0)][0], Q[min(i + 1, len(Q) - 1)][1] - Q[max(i - 1, 0)][1])).normalized(); n = e * -t.y + V((0, 0, t.x)); A.append([V(c) + e * r + V((0, 0, z)) + N * g1 * math.cos(2 * PI * j / 10) - n * g2 * math.sin(2 * PI * j / 10) for j in range(10)])
    cu.rejilla(A, lambda i, j: en('cobre', j / 10, i / 6), COBRE, 1., True)
pico([(.044, .040, .0155, .020), (.060, .055, .0120, .014), (.071, .080, .0085, .0095), (.079, .108, .0068, .0075), (.089, .126, .0060, .0068), (.097, .130, .0062, .0058)])
bm = 200 * PI / 180; e = V((math.cos(bm), math.sin(bm), 0)); cu.tubo([V(c) + e * r + V((0, 0, z)) for r, z in ((.040, .118), (.058, .121))], .0075, 8, COBRE); cu.uv[k0 + 50:] = [[en('cobre', .5, .5)] * len(u) for u in cu.uv[k0 + 50:]]
m.tubo([V(c) + e * r + V((0, 0, z)) for r, z in ((.056, .121), (.066, .1225), (.084, .125), (.094, .1265))], .0078, 8, COSAS, ry=.0085); pinta_ultimo('madera'); m.torno([(.0045, .172), (.0085, .176), (.0095, .182), (.0070, .188), (0, .190)], c, 12, COSAS); pinta_ultimo('madera')

# ---------- Los tarros, delante y más bajos ----------
def tarro(c, r, h, tapa=True):                        # de cristal claro, con corcho ancho y cuerda
    P = [(0, 0), (r * .90, 0), (r * .98, .002), (r, .007), (r, h * .78), (r * .93, h * .90), (r * .84, h * .95), (r * .84, h), (r * .78, h)]; vidrio(P, c, 24, CLARO)
    corcho(c, h - .002, r * .77, .015); ya(); cuerda(c, h * .945, r * .865, 2, .0019)
def seta(M, R, alto):
    H = R * .86; T = lambda P: [[M @ V(p) for p in f] for f in P]; K = 12
    m.rejilla(T([[(R * .25 * f * math.cos(2 * PI * j / 8), R * .25 * f * math.sin(2 * PI * j / 8), z) for j in range(8)] for f, z in ((1.25, 0), (1, alto * .4), (1.05, alto))]), lambda i, j: en('crema', j / 8, i / 2), COSAS, .95, True)
    A = [1.95, 1.60, 1.25, .85, .45, .0]; m.rejilla(T([[(R * math.sin(a) * math.cos(2 * PI * j / K), R * math.sin(a) * math.sin(2 * PI * j / K), alto - H * .15 + H * math.cos(a) * (.75 if a > PI / 2 else 1)) for j in range(K)] for a in A]), lambda i, j: en('sombrero', j / K, 1 - A[i] / 1.95), COSAS, 1., True)
def echa(c, x, y, z, inclina, hacia, giro=0.): return Matrix.Translation(V(c) + V((x, y, z))) @ Matrix.Rotation(hacia, 4, 'Z') @ Matrix.Rotation(inclina, 4, 'Y') @ Matrix.Rotation(giro, 4, 'Z')
c = (.118, -.128, 0); tarro(c, .037, .098)
for R, al, x, y, z, i, h in ((.0165, .042, .000, .012, .004, .10, 1.2), (.0150, .030, .016, -.004, .004, .25, -.3), (.0145, .034, -.016, .003, .004, .22, 3.0), (.0125, .022, .002, -.018, .004, .30, -1.6), (.0135, .050, .004, .002, .012, .10, 2.), (.0120, .046, -.010, .016, .010, .32, 2.1)): seta(echa(c, x, y, z, i, h), R, al)
ya()
c = (.008, -.131, 0); tarro(c, .034, .078); q = 0     # las pastillas
for piso in range(5):
    for k in range(6 if piso < 4 else 4):
        a = k * PI / 3 + piso * .55; r = .0205 if k else .004; M = echa(c, r * math.cos(a), r * math.sin(a), .0085 + piso * .0108, az.uniform(.1, .6), az.uniform(0, 6)); n = ('rosa', 'turquesa', 'amarilla')[q % 3]; q += 1; A, R = .0036, .0108
        m.rejilla([[M @ V((R * f * math.cos(2 * PI * j / 12), R * f * math.sin(2 * PI * j / 12), z)) for j in range(12)] for f, z in ((0, -A), (.84, -A), (1, -A * .45), (1, A * .45), (.84, A), (0, A))], lambda i, j, n=n: en(n, .5 + (0, .42, .5, .5, .42, 0)[i] * math.cos(2 * PI * j / 12), .5 + (0, .42, .5, .5, .42, 0)[i] * math.sin(2 * PI * j / 12)), COSAS, 1., True)
c = (-.108, -.126, 0); P = [(0, 0), (.0309, 0), (.0323, .0015), (.0325, .066), (.0314, .0705), (.0285, .0725), (.0285, .0870)]      # el somnífero: el mismo frasco que sirve, con sus cápsulas
vidrio(P, c, 24, NARANJA); etiqueta(P, c, 'somnifero', .014, .056, 68, 200); torno(m, [(.0300, .079), (.0312, .080), (.0312, .096), (.0295, .098), (0, .098)], c, 24, COSAS, lambda u, t: en('blanca', u, t))
for piso in range(4):
    for k in range(6):
        a = k * 2.4 + piso; r = .0185 if k else .004; M = echa(c, r * math.cos(a), r * math.sin(a), .009 + piso * .0125, PI / 2 + .35 * math.sin(k * 5.1 + piso), a * 1.9)
        for n, s in (('azul', 1), ('blanca', -1)): m.rejilla([[M @ V((.005 * f * math.cos(s * 2 * PI * j / 8), .005 * f * math.sin(s * 2 * PI * j / 8), s * z)) for j in range(8)] for f, z in ((1, 0), (1, .0075), (.7, .011), (0, .0125))], lambda i, j, n=n: en(n, .5, .5), COSAS, 1., True)

# ---------- Los materiales, y a piezas_juego.blend ----------
M = {COSAS: final('Botellas', 'botellas.jpg', rug=.48), COBRE: final('Cobre', 'botellas.jpg', rug=.34, metal=.80), VIDRIO: final('Cristal botellas', rug=.05)}
p = M[COSAS].node_tree.nodes['Principled BSDF']; M[COSAS].node_tree.links.new(p.inputs['Base Color'].links[0].from_socket, p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .16      # un poco de luz propia, como lo que sirve copas.js
p = M[VIDRIO].node_tree.nodes['Principled BSDF']; p.inputs['Alpha'].default_value = .3; n = M[VIDRIO].node_tree.nodes.new('ShaderNodeVertexColor'); n.layer_name = 'tono'; M[VIDRIO].node_tree.links.new(n.outputs[0], p.inputs['Base Color'])
tinte = vi.t; vi.t = [1.] * len(vi.f); hechas = []
for d in (m, cu, vi):
    o = d.objeto(liso=50); hechas.append(o)
    for s in o.material_slots: s.material = M[s.material.name.split('.')[0].split(' (')[0]] if s.material.name.split(' (')[0] in M else M[COSAS]
t = hechas[2].data.color_attributes['tono']; t.data.foreach_set('color', [x for f, k in zip(hechas[2].data.polygons, tinte) for _ in f.loop_indices for x in (*k, 1)])
hechas[0].data['huellas'] = [v for h in HUELLAS for v in h]      # dónde se apoya cada cosa y su radio: ahí pone el juego una sombra blanda
for o in hechas: o.data.calc_loop_triangles(); print(o.name, len(o.data.loop_triangles), 'triangulos', [round(x, 3) for x in o.dimensions], [s.material.name for s in o.material_slots])
bpy.data.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=D + '/piezas_juego.blend')
