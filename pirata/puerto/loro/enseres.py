# enseres.py (Blender) : el catalejo del loro y la percha de la repetición, hechos con números -> trabajo/enseres.blend, y su dibujo en ../texturas/enseres*.jpg
# Después, monta.py (rehaz.ps1 -monta hace los dos). Las medidas, en las del modelo del loro (1,43 de las patas a la cabeza). El catalejo nace en el ocular y mira hacia -y, que es hacia donde mira el loro;
# la percha va de lado a lado, y su parte de arriba, donde se apoyan las patas, está en z = 0
from comun import *
L = 1024                                               # lado del dibujo. Arriba, el catalejo desplegado; abajo, el tronco, sus puntas, la cuerda y los cristales
rng = np.random.default_rng(5); ss = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
def ruido(al, an, escala, da=(False, True), octavas=4):    # manchas suaves, de 0 a 1. da: si empalma a lo alto y a lo ancho
    s = np.zeros((al, an)); f = 1.
    for _ in range(octavas):
        h, w = max(int(al / escala[0]), 2), max(int(an / escala[1]), 2); g = rng.random((h + 1, w + 1)); g[-1] = g[0] if da[0] else g[-1]; g[:, -1] = g[:, 0] if da[1] else g[:, -1]
        y, x = np.linspace(0, h, al, endpoint=False), np.linspace(0, w, an, endpoint=False); i, j = y.astype(int), x.astype(int); v, u = (y - i)[:, None], (x - j)[None]; v, u = v * v * (3 - 2 * v), u * u * (3 - 2 * u)
        s += f * ((g[i][:, j] * (1 - u) + g[i][:, j + 1] * u) * (1 - v) + (g[i + 1][:, j] * (1 - u) + g[i + 1][:, j + 1] * u) * v); f *= .5; escala = (escala[0] / 2, escala[1] / 2)
    return (s - s.min()) / np.ptp(s)
C = np.zeros((L, L, 3)); R, M, H = np.full((L, L), .6), np.zeros((L, L)), np.zeros((L, L))      # color (0 a 255), rugosidad, metal y altura, con la fila 0 arriba
mez = lambda a, b, t: np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * np.clip(t, 0, 1)[..., None]
V, F, UV = [], [], []
def mete(P, caras, uv, fuera):                         # fuera: hacia dónde da la cara en cada punto; si sale al revés, se le da la vuelta
    P = np.array(P, float); cen = np.array([P[list(c)].mean(0) for c in caras]); nor = np.array([np.cross(P[c[1]] - P[c[0]], P[c[2]] - P[c[0]]) for c in caras]); al_reves = sum(n @ fuera(x) for n, x in zip(nor, cen)) < 0
    o = len(V); V.extend(map(tuple, P)); UV.extend(map(tuple, uv)); F.extend(tuple(i + o for i in (c[::-1] if al_reves else c)) for c in caras)
def reja(na, nb): return [(i * nb + j, i * nb + j + 1, (i + 1) * nb + j + 1, (i + 1) * nb + j) for i in range(na - 1) for j in range(nb - 1)]
def objeto(n):
    me = bpy.data.meshes.new(n); me.from_pydata(V, [], F); me.update(); me.uv_layers.new(name='UVMap'); me.uv_layers.active.data.foreach_set('uv', np.array([UV[l.vertex_index] for l in me.loops], np.float32).ravel()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.validate()
    o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o); print(n, len(V), 'puntos', sum(len(f) - 2 for f in F), 'triángulos'); V.clear(), F.clear(), UV.clear(); return o
bpy.ops.wm.read_factory_settings(use_empty=True)

# ---------- El catalejo: tres tubos que entran uno en otro, con sus aros, y la boca acampanada. (a lo largo, radio, de qué es) ----------
LATON, CUERO, NEGRO = 0, 1, 2
PERFIL = [(.016, .0245, NEGRO), (.004, .030, LATON), (.000, .037, LATON), (.002, .046, LATON), (.010, .0505, LATON), (.021, .0495, LATON), (.032, .0415, LATON), (.043, .0365, LATON),
          (.060, .0355, LATON), (.166, .0355, LATON), (.168, .0450, LATON), (.173, .0500, LATON), (.181, .0510, LATON), (.188, .0490, LATON), (.192, .0450, LATON), (.196, .0490, LATON), (.204, .0505, LATON), (.211, .0480, LATON),
          (.214, .0460, LATON), (.316, .0460, LATON), (.319, .0570, LATON), (.325, .0625, LATON), (.336, .0640, LATON), (.346, .0620, LATON), (.351, .0585, CUERO),
          (.353, .0590, CUERO), (.410, .0610, CUERO), (.468, .0630, CUERO), (.470, .0690, LATON), (.476, .0735, LATON), (.486, .0735, LATON), (.492, .0700, LATON), (.500, .0695, LATON), (.530, .0790, LATON), (.551, .0875, LATON),
          (.555, .0930, LATON), (.562, .0965, LATON), (.571, .0965, LATON), (.577, .0925, LATON), (.578, .0870, LATON), (.573, .0820, NEGRO), (.556, .0795, NEGRO)]
LADOS, AIRE = 28, 6
p = np.array([(a, r) for a, r, _ in PERFIL]); largo = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; alto_cat = L // 2 - 2 * AIRE; fila = AIRE + largo / largo[-1] * alto_cat       # fila del dibujo de cada punto del perfil
an = np.linspace(0, 2 * np.pi, LADOS + 1); pts = [(r * math.cos(t), -a, r * math.sin(t)) for a, r in p for t in an]; uv = [(j / LADOS, 1 - f / L) for f in fila for j in range(LADOS + 1)]
mete(pts, reja(len(p), LADOS + 1), uv, lambda x: np.array((x[0], 0, x[2])))
DISCO = {'cristal': (L - 110, L - 110, 96), 'ocular': (L - 110, L - 300, 60), 'punta': (L - 330, L - 130, 112)}      # columna, fila y radio de cada dibujo redondo
def disco(cual, centro, eje, radio, abomba, anillos, lados, gira=0.):      # un círculo; eje: hacia dónde da la cara
    x0, y0, r0 = DISCO[cual]; e = np.array(eje, float); a = np.array((1, 0, 0.)) if abs(e[0]) < .5 else np.array((0, 1, 0.)); b = np.cross(e, a); P, u = [np.array(centro) + e * abomba], [(x0 / L, 1 - y0 / L)]
    for k in range(1, anillos + 1):
        q = k / anillos
        for j in range(lados): t = 2 * np.pi * j / lados + gira; P.append(np.array(centro) + e * abomba * (1 - q * q) + radio * q * (a * math.cos(t) + b * math.sin(t))); u.append(((x0 + r0 * .97 * q * math.cos(t)) / L, 1 - (y0 + r0 * .97 * q * math.sin(t)) / L))
    mete(P, [(0, 1 + j, 1 + (j + 1) % lados) for j in range(lados)] + [(1 + (k - 1) * lados + j, 1 + k * lados + j, 1 + k * lados + (j + 1) % lados, 1 + (k - 1) * lados + (j + 1) % lados) for k in range(1, anillos) for j in range(lados)], u, lambda x: e)
disco('cristal', (0, -.556, 0), (0, -1, 0), .0800, .009, 3, LADOS); disco('ocular', (0, -.016, 0), (0, 1, 0), .0250, .003, 1, LADOS)
catalejo = objeto('Catalejo')

# su dibujo
yy, xx = np.mgrid[0:L // 2, 0:L]; a_ = np.interp(yy[:, 0], fila, p[:, 0]); r_ = np.interp(yy[:, 0], fila, p[:, 1]); que = np.array([q for *_, q in PERFIL])[np.clip(np.searchsorted(fila, yy[:, 0], 'right') - 1, 0, len(p) - 1)]; cerca = np.array([max(np.interp(a + d, p[:39, 0], p[:39, 1]) for d in np.linspace(-.016, .016, 17)) for a in a_]); hondo = np.clip((cerca - r_) / .020, 0, 1); filo = np.clip((r_ - np.array([min(np.interp(a + d, p[:39, 0], p[:39, 1]) for d in np.linspace(-.006, .006, 9)) for a in a_])) / .008, 0, 1)
man, fino = ruido(L // 2, L, (90, 120)), ruido(L // 2, L, (7, 46), octavas=3); raya = ruido(L // 2, L, (3, 300), octavas=2); viejo = ss(.42, .80, man + .30 * (fino - .5) + .55 * hondo[:, None])
c = mez(mez((206, 156, 76), (168, 116, 52), fino), (88, 60, 34), .78 * viejo); c = mez(c, (246, 208, 132), .55 * filo[:, None] * (1 - .6 * viejo)); c = mez(c, (52, 32, 18), .85 * np.broadcast_to(ss(.25, 1, hondo)[:, None], man.shape)); rug = .25 + .30 * viejo + .12 * raya; alt = .16 * raya + .5 * fino * viejo
# las marcas del borde, como las del aro de la repetición
ang = (xx / L * 28) % 1; largas = (np.floor(xx / L * 28) % 4 == 0); m = (np.abs(ang - .5) < .10) & (a_[:, None] > np.where(largas, .506, .518)) & (a_[:, None] < .541); c[m] = c[m] * .28; alt[m] -= 1.4
cu = np.broadcast_to((que == CUERO)[:, None], man.shape); grano = ruido(L // 2, L, (6, 9), octavas=3); u_ = xx / L; cue = mez(mez((122, 62, 34), (74, 36, 22), grano), (48, 24, 16), .7 * np.broadcast_to(ss(.1, .9, hondo)[:, None], man.shape)); cue = mez(cue, (164, 92, 52), .35 * ss(.55, .9, man)); cost = np.abs(u_ - .5) * L; cue = mez(cue, (36, 17, 12), (cost < 3.2).astype(float)); pes = (np.abs(cost - 11) < 2.2) & ((yy % 15) < 9); cue[pes] = (222, 184, 128)
c = np.where(cu[..., None], cue, c); rug = np.where(cu, .50 + .25 * grano, rug); alt = np.where(cu, 1.5 * grano - 1.2 * (cost < 3.2) + 1.0 * pes, alt); ne = np.broadcast_to((que == NEGRO)[:, None], man.shape); c[ne] = (22, 15, 12); rug = np.where(ne, .7, rug)
C[:L // 2], R[:L // 2], M[:L // 2], H[:L // 2] = c, rug, np.where(cu | ne, 0, 1 - .25 * viejo), alt
Y, X = np.mgrid[0:L, 0:L]
def en(cual): x0, y0, r0 = DISCO[cual]; q = np.hypot(X - x0, Y - y0) / r0; return q < 1.12, q, np.arctan2(Y - y0, X - x0)
k, q, t = en('cristal'); g = mez(mez((96, 92, 168), (28, 30, 74), ss(0, .85, q)), (150, 120, 190), .5 * ss(.35, .95, -(X - DISCO['cristal'][0]) / 96 * .7 - (Y - DISCO['cristal'][1]) / 96 * .7)); g = mez(g, (12, 10, 18), ss(.80, .99, q)); C[k], R[k], M[k] = g[k], .05, 0
k, q, t = en('ocular'); g = mez((40, 40, 74), (10, 9, 14), ss(.2, .95, q)); C[k], R[k], M[k] = g[k], .06, 0

# ---------- La percha: un tronco cortado, con cuerda ----------
RT, LT, NL = .098, .74, 22; xs = np.r_[-LT / 2, -LT / 2 + .006, -LT / 2 + .020, np.linspace(-LT / 2 + .07, LT / 2 - .07, 9), LT / 2 - .020, LT / 2 - .006, LT / 2]; rs = np.full(len(xs), RT); rs[[0, -1]] -= .016; rs[[1, -2]] -= .007; rs[[2, -3]] -= .001; an = np.linspace(0, 2 * np.pi, NL + 1)
bulto = lambda x, t: .0045 * np.sin(3 * t + 7 * x) + .0035 * np.sin(5 * t - 11 * x + 1) + .003 * np.sin(9 * x + 2 * t)
Z0 = -RT + .004; pts = [(x, (r + bulto(x, t)) * math.sin(t), Z0 + (r + bulto(x, t)) * math.cos(t)) for x, r in zip(xs, rs) for t in an]; TR = (0, L // 2 + 8, 560, L - 8)                       # columnas y filas del tronco en el dibujo
uv = [((TR[0] + 6 + (TR[2] - 12) * (x + LT / 2) / LT) / L, 1 - (TR[1] + (TR[3] - TR[1]) * j / NL) / L) for x in xs for j in range(NL + 1)]; mete(pts, reja(len(xs), NL + 1), uv, lambda x: np.array((0, x[1], x[2] - Z0)))
for s in (-1, 1): disco('punta', (s * LT / 2, 0, Z0), (s, 0, 0), RT - .016 + .002, .004, 3, NL)
# la cuerda: unas vueltas bien juntas, que nacen y mueren metidas en el tronco
RC, VUELTAS, CU = .0175, ((0., 3), (-.305, 2), (.305, 2)), (L - 444, L - 430, L - 8, L - 366)                                                       # su radio; dónde van y cuántas; y su trozo del dibujo
for x0, n in VUELTAS:
    N = 20 * n; P, u = [], []; fin = lambda k: -.030 * (1 - ss(0, .05, k / N)) - .030 * (1 - ss(0, .05, 1 - k / N))
    for k in range(N + 1):
        t = 2 * np.pi * k / 20 + 2.6; x = x0 + (k / N - .5) * n * RC * 1.92; r = RT + RC * .72 + bulto(x, t) + fin(k); c0 = np.array((x, r * math.sin(t), Z0 + r * math.cos(t))); fuera = np.array((0, math.sin(t), math.cos(t)))
        for j in range(7): b = 2 * np.pi * j / 6; P.append(c0 + RC * (math.cos(b) * fuera + math.sin(b) * np.array((1., 0, 0)))); u.append(((CU[0] + (CU[2] - CU[0]) * (k % 20 if k % 20 or not k else 20) / 20) / L, 1 - (CU[1] + 2 + (CU[3] - CU[1] - 4) * j / 6) / L))
    # donde acaba una vuelta empieza el dibujo otra vez: el anillo de puntos va doble
    for v in range(n):
        o = v * 20 * 7; Q = P[o:o + 21 * 7]; w = [((CU[0] + (CU[2] - CU[0]) * (i // 7) / 20) / L, 1 - (CU[1] + 2 + (CU[3] - CU[1] - 4) * (i % 7) / 6) / L) for i in range(len(Q))]; eje = [np.mean(Q[i * 7:i * 7 + 6], 0) for i in range(21)]; mete(Q, reja(21, 7), w, lambda x: x - min(eje, key=lambda c: np.sum((c - x) ** 2)))
percha = objeto('Percha')

# su dibujo
al, an_ = TR[3] - TR[1] + 16, TR[2]; y_, x_ = np.mgrid[0:al, 0:an_]; veta = ruido(al, an_, (9, 260), (True, False), 4); gorda = ruido(al, an_, (60, 300), (True, False), 3); hil = np.sin(2 * np.pi * (veta * 5 + y_ / al * 26)); w = mez(mez((196, 128, 76), (132, 76, 42), veta), (98, 54, 30), .55 * ss(.55, .9, gorda)); w = mez(w, (70, 36, 20), .50 * ss(.72, .99, hil)); xm = (x_ - 6) / (an_ - 12) * LT - LT / 2; borde = np.abs(xm) > LT / 2 - .020; w = mez(w, (226, 166, 108), .40 * ss(LT / 2 - .03, LT / 2 - .008, np.abs(xm)))
som = np.zeros_like(xm)
for x0, n in VUELTAS: som = np.maximum(som, 1 - ss(n * RC * .96 - .004, n * RC * .96 + .030, np.abs(xm - x0)))
w = mez(w, (38, 19, 11), .80 * som); k = slice(TR[1] - 8, TR[3] + 8), slice(0, an_); C[k], R[k], H[k] = w[:al], .62 + .22 * veta, 1.6 * veta - .9 * ss(.72, .99, hil)
k, q, t = en('punta'); on = ruido(L, L, (90, 90), (False, False), 3); an_r = np.sin(2 * np.pi * (q * 7.5 + .5 * on)); g = mez(mez((224, 170, 112), (176, 118, 68), .5 + .5 * an_r), (110, 62, 34), ss(.86, 1.0, q)); g = mez(g, (96, 54, 30), .8 * (1 - ss(.0, .10, q))); gri = np.abs(((t / (2 * np.pi) * 5 + .13 * on) % 1) - .5) < .012 * ss(.15, .7, q); g[gri] *= .5; C[k], R[k], H[k] = g[k], .72, (.8 * an_r)[k]
al, an_ = CU[3] - CU[1], CU[2] - CU[0]; y_, x_ = np.mgrid[0:al, 0:an_]; f = (x_ / an_ * 15 + y_ / al * 2) % 1; hebra = np.sin(np.pi * f); fib = ruido(al, an_, (3, 14), (True, True), 2); w = mez(mez((120, 78, 40), (224, 178, 112), hebra ** .7), (250, 216, 156), .35 * fib * hebra); w = mez(w, (70, 42, 22), .75 * (1 - ss(.0, .30, hebra))); k = slice(CU[1], CU[3]), slice(CU[0], CU[2]); C[k], R[k], H[k] = w, .88, 5 * hebra ** .6 + .8 * fib
# el margen de la cuerda, para que no se cuele lo de al lado
for d in range(1, 7): C[CU[1] - d, CU[0]:CU[2]], C[CU[3] - 1 + d, CU[0]:CU[2]] = C[CU[1], CU[0]:CU[2]], C[CU[3] - 1, CU[0]:CU[2]]; R[CU[1] - d, CU[0]:CU[2]] = R[CU[3] - 1 + d, CU[0]:CU[2]] = .88

# ---------- Las tres imágenes, y el material ----------
gy, gx = np.gradient(H); n = np.dstack([-gx * .9, gy * .9, np.ones_like(H)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
def guarda(nombre, A, dato):
    i = bpy.data.images.new(nombre, L, L); i.colorspace_settings.name = 'Non-Color' if dato else 'sRGB'; i.pixels.foreach_set(np.dstack([np.clip(A, 0, 1), np.ones((L, L))])[::-1].astype(np.float32).ravel()); f = TEXTURAS + nombre + '.jpg'; i.filepath_raw = f; i.file_format = 'JPEG'; i.save(quality=90); bpy.data.images.remove(i); i = bpy.data.images.load(f); i.colorspace_settings.name = 'Non-Color' if dato else 'sRGB'; print(nombre, os.path.getsize(f) // 1024, 'KB'); return i
im = guarda('enseres', C / 255, False), guarda('enseres_orm', np.dstack([np.ones_like(R), R, M]), True), guarda('enseres_relieve', n * .5 + .5, True)
m = bpy.data.materials.new('Enseres'); m.use_nodes = True; m.use_backface_culling = True; N, K = m.node_tree.nodes, m.node_tree.links; b = next(x for x in N if x.type == 'BSDF_PRINCIPLED')
def tex(i, y): t = N.new('ShaderNodeTexImage'); t.image = i; t.location = (-640, y); return t.outputs[0]
K.new(tex(im[0], 300), b.inputs['Base Color']); s = N.new('ShaderNodeSeparateColor'); s.location = (-300, 0); K.new(tex(im[1], 0), s.inputs[0]); K.new(s.outputs[1], b.inputs['Roughness']); K.new(s.outputs[2], b.inputs['Metallic']); g = N.new('ShaderNodeNormalMap'); g.location = (-300, -300); K.new(tex(im[2], -300), g.inputs['Color']); K.new(g.outputs[0], b.inputs['Normal'])
for o in (catalejo, percha): o.data.materials.append(m)
percha.location = (0, 0, -.388)                        # donde apoya las patas el loro
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=D + 'enseres.blend', compress=True)

