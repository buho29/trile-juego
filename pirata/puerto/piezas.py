# Modela las piezas sueltas del puerto y las guarda en piezas_taller.blend: el barril, el cofre (la caja y la tapa, aparte) y el farol (el cristal y el brazo, aparte).
# Se guían por las imágenes de guia/. La madera es la de la mesa (vetas.png, que hace vetas.py).
import bpy, sys, os, json, math
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import malla
from malla import Malla, V, R, PI, MADERA, HIERRO, CRISTAL, ORO, NEGRO, veta, nueva_tira, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
im = bpy.data.images.load(D + '/vetas.png'); im.name = 'vetas.png'; malla.TIRAS = [tuple(t) for t in json.load(open(D + '/vetas.json'))]

# Tabla plana con la forma de un contorno P (en un plano), con el canto matado. n: hacia dónde mira; largo: hacia dónde va la veta
def plancha(m, P, n, grosor, largo, mat=MADERA, tono=None, canto=.003):
    P = [V(p) for p in P]; n = V(n); a = V(largo); b = n.cross(a); c = sum(P, V()) / len(P); k = len(P); u = [p.dot(a) for p in P]; w = [p.dot(b) for p in P]; t = nueva_tira(); L = max(u) - min(u); G = max(w) - min(w)
    if sum(((P[i] - c).cross(P[(i + 1) % k] - c)).dot(n) for i in range(k)) < 0: P.reverse()
    mete = lambda p: p + V([math.copysign(min(canto, abs((c - p).dot(e))), (c - p).dot(e)) for e in (a, b)][0] * a) + math.copysign(min(canto, abs((c - p).dot(b))), (c - p).dot(b)) * b
    Q = [p - n * grosor for p in P] + [p - n * canto for p in P] + [mete(p) for p in P]; uv = lambda p: veta(t, L, p.dot(a) - min(u), (p.dot(b) - min(w)) / G) if mat == MADERA else (p.dot(a) * 3, p.dot(b) * 3)
    F = [(r * k + i, r * k + (i + 1) % k, (r + 1) * k + (i + 1) % k, (r + 1) * k + i) for r in range(2) for i in range(k)] + [tuple(2 * k + i for i in range(k))]
    m.pon(Q, F, [[uv(Q[i]) for i in f] for f in F], mat, tono or (R.uniform(.8, 1.12) if mat == MADERA else 1.))
# Como el torno, pero cuadrado: [(media anchura, altura)]
def cuadrado(m, P, mat=HIERRO, c=(0, 0)):
    P = malla.hacia_fuera(P)
    m.rejilla([[(c[0] + x * a, c[1] + y * a, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for a, z in P], lambda i, j: (j, i), mat, 1., True)

def barril():
    m = Malla('Barril'); H, rm, re, g = .85, .325, .276, .040; r = lambda h: re + (rm - re) * (1 - (2 * min(max(h, 0), H) / H - 1) ** 2)
    w = [R.uniform(.78, 1.28) for _ in range(15)]; a = np.cumsum([0] + w) / sum(w) * 2 * PI
    for a0, a1 in zip(a, a[1:]):
        t = nueva_tira(); q = R.uniform(-.005, .005); A0, A1 = a0 + .0026 / rm, a1 - .0026 / rm; e = .017 / rm
        C = [(A0, -.013), (A0 + e * .3, -.0045), (A0 + e, 0), ((A0 + A1) / 2, .003), (A1 - e, 0), (A1 - e * .3, -.0045), (A1, -.013)]
        F = [(0, -g), (0, -.010), (.010, 0)] + [(h, 0) for h in np.linspace(.06, H - .06, 6)] + [(H + q - .012, 0), (H + q - .003, -.004), (H + q, -.013), (H + q, -g + .008), (H + q - .008, -g), (H - .07, -g)]
        u = np.cumsum([0] + [math.hypot(F[i + 1][0] - F[i][0], F[i + 1][1] - F[i][1]) for i in range(len(F) - 1)])
        P = [[((r(h) + d + (c if d > -.02 else 0)) * math.cos(x), (r(h) + d + (c if d > -.02 else 0)) * math.sin(x), h) for x, c in C] for h, d in F]
        to = R.uniform(.78, 1.12); m.rejilla(P, lambda i, j: veta(t, u[-1], u[i], (C[j][0] - A0) / (A1 - A0)), MADERA, [to * (1.45 if (j in (1, 4) and 1 < i < len(F) - 5) or i in (len(F) - 6, len(F) - 5) else 1) for i in range(len(F) - 1) for j in range(len(C) - 1)])
    m.rejilla([[((r(h) - .022) * math.cos(2 * PI * j / 24), (r(h) - .022) * math.sin(2 * PI * j / 24), h) for j in range(24)] for h in (.02, .22, H / 2, H - .22, H - .007)], lambda i, j: (0, 0), NEGRO, 1., True)      # para que no se cuele la luz entre las tablas
    z = H - .045; q = r(z) - g + .003; y = -q                                                   # la tapa, hundida
    while y < q - .01:
        y1 = min(y + R.uniform(.085, .125), q)
        if q - y1 < .05: y1 = q
        ya, yb = y + .002, y1 - .002; X = lambda s: math.sqrt(max(q * q - s * s, 0)); S = np.linspace(ya, yb, 6)
        plancha(m, [(X(s), s, z) for s in S] + [(-X(s), s, z) for s in S[::-1]], (0, 0, 1), .02, (1, 0, 0)); y = y1
    m.pon([(q * math.cos(2 * PI * i / 24), q * math.sin(2 * PI * i / 24), z - .012) for i in range(24)], [tuple(range(24))], [[(0, 0)] * 24], NEGRO)
    for h, an in ((.095, .058), (.265, .064), (.545, .068), (.748, .060)):                      # aros
        P = [(-an / 2, -.004), (-an / 2, .008), (-an / 2 + .005, .0125), (an / 2 - .005, .0125), (an / 2, .008), (an / 2, -.004)]
        m.rejilla([[((r(h + k) + d) * math.cos(2 * PI * j / 32), (r(h + k) + d) * math.sin(2 * PI * j / 32), h + k) for j in range(32)] for k, d in P], lambda i, j: (j * .05, i * .02), HIERRO, 1., True)
        x0 = R.uniform(0, 1)
        for i in range(12): x = (i + x0) * PI / 6 + R.uniform(-.05, .05); m.remache(((r(h) + .012) * math.cos(x), (r(h) + .012) * math.sin(x), h), (math.cos(x), math.sin(x), 0), .0125)
    return m.objeto()

W, F_, H, G = .90, .60, .50, .042; SALE = .009        # el cofre: ancho, fondo, alto de la caja, grosor de la pared y lo que sobresalen los marcos
def cofre():
    m = Malla('Cofre'); bajo, alto, th = .080, .092, .010; hp = (H - bajo - alto) / 3; out = SALE + th
    for s in (-1, 1):
        y, x = s * (F_ / 2 - G / 2), s * (W / 2 - G / 2)
        m.caja((0, y + s * SALE / 2, bajo / 2), (W, G + SALE, bajo), b=.010, tuerce=.002); m.caja((0, y + s * SALE / 2, H - alto / 2), (W, G + SALE, alto), b=.012, tuerce=.002)
        m.caja((x + s * SALE / 2, 0, bajo / 2), (G + SALE, F_ - 2 * G, bajo), b=.010, tuerce=.002); m.caja((x + s * SALE / 2, 0, H - alto / 2), (G + SALE, F_ - 2 * G, alto), b=.012, tuerce=.002)
        for i in range(3):
            z = bajo + hp * (i + .5); m.caja((0, y, z), (W - .01, G, hp - .004), b=.009, tuerce=.003); m.caja((x, 0, z), (G, F_ - 2 * G + .01, hp - .004), b=.009, tuerce=.003)
        m.caja((0, y, H / 2), (W - .06, .012, H - .04), NEGRO, b=.001, seg=1); m.caja((x, 0, H / 2), (.012, F_ - .06, H - .04), NEGRO, b=.001, seg=1)
    n = 6; an = (W - 2 * G) / n
    for i in range(n): m.caja((-W / 2 + G + an * (i + .5), 0, .030), (an - .004, F_ - 2 * G + .01, .024), b=.006, eje=1)
    m.caja((0, 0, .012), (W - .06, F_ - .06, .012), NEGRO, b=.001, seg=1)
    for sx in (-1, 1):
        for sy in (-1, 1):                            # cantoneras: una escuadra de arriba abajo y dos refuerzos en las puntas
            X, Y = W / 2 + SALE, F_ / 2 + SALE; a, c, tc = .078, .104, .017
            m.escuadra(sx * (X + th), sy * (Y + th), sx, sy, a, th, .01, H - .01)
            m.escuadra(sx * (X + tc), sy * (Y + tc), sx, sy, c, tc, -.002, .090, .006); m.escuadra(sx * (X + tc), sy * (Y + tc), sx, sy, c, tc, H - .088, H + .014, .006)
            for z in (.044, H - .042):
                m.remache((sx * (X + tc - c * .55), sy * (Y + tc), z), (0, sy, 0), .0125); m.remache((sx * (X + tc), sy * (Y + tc - c * .55), z), (sx, 0, 0), .0125)
            m.caja((sx * (X + .002 - (c - tc) / 2), sy * (Y + .002 - (c - tc) / 2), H + .0055), (c - tc + .004, c - tc + .004, .016), HIERRO, b=.003)      # y la chapa de encima
            for i in range(3): z = .135 + i * .115; m.remache((sx * (X + th - a * .5), sy * (Y + th), z), (0, sy, 0), .0105); m.remache((sx * (X + th), sy * (Y + th - a * .5), z), (sx, 0, 0), .0105)
    for x in (-.195, .195):                           # flejes de delante, que doblan por encima del borde
        for sy in (-1, 1):
            m.caja((x, sy * (F_ / 2 + SALE + th / 2), H / 2), (.058, th, H + .006), HIERRO, b=.003); m.caja((x, sy * (F_ / 2 + SALE + th - .038), H + .004), (.058, .078, th), HIERRO, b=.003)
            for i in range(5): m.remache((x, sy * (F_ / 2 + SALE + th), .05 + i * .1), (0, sy, 0), .0105)
    y = -(F_ / 2 + SALE + .015)                       # cerradura, con su argolla
    plancha(m, [(-.062, y, H + .006), (.062, y, H + .006), (.056, y, H - .10), (.034, y, H - .135), (-.034, y, H - .135), (-.056, y, H - .10)], (0, -1, 0), .015, (1, 0, 0), HIERRO, canto=.005); m.caja((0, y + .042, H + .005), (.120, .084, .013), HIERRO, b=.004)
    ojo = lambda c, n: m.tubo([V(c) + V(n) * .026 * math.sin(t) + V((0, 0, .017)) * math.cos(t) for t in np.linspace(0, PI, 7)], .0075, 6, arriba=(-n[1], n[0], 0))
    ojo((0, y + .002, H - .070), (0, -1, 0)); m.aro((0, y - .022, H - .128), .050, .0095, (0, 1, .16))
    for s in (-1, 1):
        x = s * (W / 2 + .013); plancha(m, [(x, a, b) for a, b in ((-.030, .355), (.030, .355), (.034, .315), (.018, .285), (-.018, .285), (-.034, .315))], (s, 0, 0), .014, (0, 1, 0), HIERRO, canto=.004); ojo((x - s * .001, 0, .322), (s, 0, 0)); m.aro((x + s * .024, 0, .262), .058, .010, (1, 0, -s * .16))
    caja = m.objeto()

    t = Malla('Cofre_tapa'); z0 = H + .016; hr = .055; ay, az = F_ / 2, .225; zc = z0 + hr; E = lambda q, d=0: V((0, -(ay + d) * math.cos(q), zc + (az + d) * math.sin(q)))      # q: de 0 (delante) a pi (detrás)
    for s in (-1, 1): t.caja((0, s * (F_ / 2 - G / 2 + SALE / 2), z0 + hr / 2), (W, G + SALE, hr), b=.010); t.caja((s * (W / 2 - G / 2 + SALE / 2), 0, z0 + hr / 2), (G + SALE, F_ - 2 * G + .004, hr), b=.010)
    w = [R.uniform(.85, 1.15) for _ in range(8)]; q = np.cumsum([0] + w) / sum(w) * PI
    for a, b in zip(q, q[1:]):                        # la bóveda
        a, b = a + .006, b - .006; S = np.linspace(a, b, 5); f = (0, .25, .5, .75, 1); P = [E(x, -.005 if i in (0, 4) else 0) for i, x in enumerate(S)] + [E(x, -.032 if i in (0, 4) else -.036) for i, x in enumerate(S)][::-1]
        t.prisma([p + V((-W / 2 + .012, 0, 0)) for p in P], list(f) + list(f)[::-1], (W - .024, 0, 0))
    t.rejilla([[E(k, -.018) + V((x, 0, 0)) for x in (-W / 2 + .03, W / 2 - .03)] for k in np.linspace(.01, PI - .01, 14)], lambda i, j: (0, 0), NEGRO)      # para que no se cuele la luz
    for s in (-1, 1):
        n = 6
        for i in range(n):                            # los lados, de tablas de pie
            y0, y1 = -ay + .010 + (2 * ay - .020) * i / n + .0015, -ay + .010 + (2 * ay - .020) * (i + 1) / n - .0015; top = lambda y: zc + (az - .012) * math.sqrt(max(1 - (y / (ay - .008)) ** 2, 0)); S = np.linspace(y0, y1, 5)
            for x, k in ((s * (W / 2 - .004), s), (s * (W / 2 - .034), -s)): plancha(t, [(x, y0, z0 + hr - .004), (x, y1, z0 + hr - .004)] + [(x, y, max(top(y), z0 + hr)) for y in S[::-1]], (k, 0, 0), .015, (0, 0, 1))
        t.caja((s * (W / 2 - .019), 0, zc + az * .36), (.010, 2 * ay * .80, az * .70), NEGRO, b=.001, seg=1)
    Q = np.linspace(0, PI, 21)
    def fleje(x, an):                                 # tira de hierro por encima de la bóveda
        cam = [V((0, -ay - SALE, z0 + .004)), V((0, -ay - SALE, zc - .012))] + [E(k, .002) for k in Q[1:-1]] + [V((0, ay + SALE, zc - .012)), V((0, ay + SALE, z0 + .004))]
        N = [V((0, -1, 0))] * 2 + [(E(k, 1) - E(k)).normalized() for k in Q[1:-1]] + [V((0, 1, 0))] * 2; sec = [(-an / 2, -.004), (-an / 2, .007), (-an / 2 + .003, .010), (an / 2 - .003, .010), (an / 2, .007), (an / 2, -.004)]
        t.rejilla([[c + n * d + V((x + k, 0, 0)) for k, d in sec] for c, n in zip(cam, N)], lambda i, j: (i * .05, j * .02), HIERRO, 1.)
        for k in (.12, .28, .5, .72, .88): t.remache(E(k * PI, .011) + V((x, 0, 0)), E(k * PI, 1) - E(k * PI), .011)
        for s in (-1, 1): t.remache((x, s * (ay + SALE + .010), z0 + hr * .45), (0, s, 0), .011)
    for x in (-W / 2 + .022, 0, W / 2 - .022): fleje(x, .062)
    for s in (-1, 1):                                 # y por los lados, siguiendo el arco
        sec = [(.006, .0), (.006, .010), (-.044, .010), (-.044, .0)]; x = W / 2 + SALE * .3
        P = [[E(k, a) + V((s * (x + b), 0, 0)) for a, b in sec] for k in Q]; P = P if s > 0 else [r[::-1] for r in P]
        t.rejilla(P, lambda i, j: (i * .05, j * .02), HIERRO, 1.)
        for k in (.08, .24, .40, .60, .76, .92): t.remache(E(k * PI, -.019) + V((s * (x + .010), 0, 0)), (s, 0, 0), .0105)
        for sy in (-1, 1): t.escuadra(s * (W / 2 + SALE + .015), sy * (F_ / 2 + SALE + .014), s, sy, .104, .016, z0 - .001, z0 + hr + .001, .005)
    eje = (0, F_ / 2 + .016, H + .012); b = Malla('Cofre_bisagras')
    for x in (-.29, .29): b.tubo([(x - .065, *eje[1:]), (x + .065, *eje[1:])], .012, 8); b.caja((x, eje[1] - .020, H + .008), (.110, .040, .010), HIERRO, b=.003)
    tapa = t.objeto(eje); bis = b.objeto(); tapa.parent = bis.parent = caja; tapa.rotation_euler.x = math.radians(-107); return caja

def farol():
    m = Malla('Farol'); c = Malla('Farol_cristal'); h = .30; s = lambda z: .0905 + .024 * z / h; ESQ = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for x, y in ESQ: m.tubo([(x * s(0), y * s(0), -.004), (x * s(h), y * s(h), h + .004)], .0115, 4, arriba=(0, 1, 0))
    for i in range(4):
        a, b = V((*ESQ[i], 0)), V((*ESQ[(i + 1) % 4], 0)); n = ((a + b) / 2).normalized(); p = lambda k, z, o=0: (a.lerp(b, k)) * s(z) + V((0, 0, z)) + n * o
        for z, g in ((.010, .010), (h - .011, .011)): m.tubo([p(0, z), p(1, z)], .008, 4, ry=g)
        ola = [(.0, 0), (.16, .0), (.30, .018), (.45, -.006), (.62, .012), (.70, -.012), (.85, .004), (1, 0)]
        m.tubo([p(.5 + d, z * h, .008) for z, d in ola], .0062, 6)
        for z in (.31, .67): m.tubo([p(-.02, z * h, .012), p(1.02, z * h, .012)], .0062, 6)
        c.pon([p(0, 0, -.004), p(1, 0, -.004), p(1, h, -.004), p(0, h, -.004)], [(0, 1, 2, 3)], [[(0, 0), (1, 0), (1, 1), (0, 1)]], CRISTAL)
    cuadrado(m, [(.02, h), (.146, h), (.149, h + .003), (.149, h + .011), (.146, h + .015), (.026, h + .108), (.0, h + .108)])
    for x, y in ESQ: m.tubo([(x * .149, y * .149, h + .012), (x * .027, y * .027, h + .108)], .0055, 4)
    cuadrado(m, [(.0, h + .102), (.031, h + .102), (.032, h + .105), (.032, h + .114), (.029, h + .118), (.0, h + .118)]); m.torno([(.013, h + .116), (.013, h + .134), (.009, h + .139), (0, h + .140)], K=12); za = h + .158; m.aro((0, 0, za), .026, .0058, (0, 1, 0), K=20)
    cuadrado(m, [(.0, .002), (.101, .002), (.104, -.001), (.104, -.019), (.101, -.022), (.0, -.022)]); e = Malla('Farol_remate')      # el remate de abajo, aparte: sin él se apoya
    cuadrado(e, [(.092, -.0215), (.026, -.058), (.0, -.058)]); e.torno([(.0, -.055), (.019, -.055), (.019, -.064), (.011, -.069), (.011, -.074), (.021, -.082), (.0235, -.091), (.019, -.100), (.010, -.106), (.012, -.111), (.007, -.121), (0, -.124)], K=14)
    b = Malla('Farol_brazo'); zg = za + .026; g = .0095                                         # el brazo: placa en la pared (a la derecha), barra y gancho
    b.tubo([(.330, 0, zg + .058), (.085, 0, zg + .058), (.066, 0, zg + .050), (.046, 0, zg + .018), (.030, 0, zg - .002), (.006, 0, zg - .009), (-.018, 0, zg - .002), (-.033, 0, zg + .018), (-.037, 0, zg + .045)], g, 4, arriba=(0, 1, 0))
    x = .338; o = [(-.028, -.105), (-.016, -.112), (-.012, -.126), (.012, -.126), (.016, -.112), (.028, -.105)]; o = o + [(-a, -z) for a, z in o]
    plancha(b, [(x - .008, a, zg + .058 + z) for a, z in o], (-1, 0, 0), .012, (0, 0, 1), HIERRO, canto=.003)
    for z in (-.088, .088): b.remache((x - .008, 0, zg + .058 + z), (-1, 0, 0), .009)
    f = m.objeto()
    for q in (c, b, e): q.objeto().parent = f
    return f

b, c, f = barril(), cofre(), farol(); b.location = (-1.15, 0, 0); c.location = (0, 0, 0); f.location = (1.0, 0, .45)
for o in bpy.data.objects:
    o.data.calc_loop_triangles(); print(f'{o.name:16} {len(o.data.loop_triangles):6} triangulos', [round(x, 3) for x in o.dimensions])
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=D + '/piezas_taller.blend'); print('guardado')
