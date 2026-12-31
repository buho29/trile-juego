# Hace los vasos como los barriles: duelas, un aro de acero arriba y otro abajo, con sus remaches, y la tapa hundida. Los modela con todo el detalle, lo hornea en una forma ligera
# (texturas/vaso*.jpg), los cambia en juego_piezas.blend y crea otra vez juego/assets/puerto.glb. Lo llama juego_piezas.py al acabar; para tocar solo el vaso, basta con ejecutar este.
import bpy, os, sys, math, json
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); import malla
from malla import Malla, V, R, PI, MADERA, HIERRO, NEGRO, veta, nueva_tira
T = D + '/texturas/'; E = 8.4                          # se trabaja al tamaño de un barril, para que la veta, los remaches y las sombras sean como los suyos
bpy.ops.wm.open_mainfile(filepath=D + '/juego_piezas.blend'); sc = bpy.context.scene; O = bpy.data.objects; R.seed(23)
for m in list(bpy.data.materials):
    if m.name.split('.')[0] in ('Vaso', MADERA, HIERRO, NEGRO): bpy.data.materials.remove(m)
if 'Vaso' in O: O.remove(O['Vaso'])
im = bpy.data.images.get('vetas.png') or bpy.data.images.load(D + '/vetas.png'); im.name = 'vetas.png'; malla.TIRAS = [tuple(t) for t in json.load(open(D + '/vetas.json'))]

# La forma es la del vaso rojo, porque los dedos están calculados para ella: los aros llegan a su superficie y las duelas quedan un pelo por dentro
PERFIL = [(0, .0378), (.018, .0355), (.049, .0327), (.080, .0292), (.1022, .0272)]; H = .1022 * E; HUNDE, SALE, GRUESO = .0008, .0005, .0026; AROS = [(.0055, .0165), (.0800, .0905)]; TAPA = .0982
CLARO = (3.5, 2.95, 2.4), (4.2, 4.3, 4.5)              # cuánto se aclaran la madera y el acero: del tono de un barril, sobre la mesa oscura no destacaban
r = lambda h: float(np.interp(h / E, *zip(*PERFIL))) * E - HUNDE * E

def detallado():
    m = Malla('Vaso (detalle)'); g = GRUESO * E; w = [R.uniform(.80, 1.22) for _ in range(13)]; a = np.cumsum([0] + w) / sum(w) * 2 * PI
    for a0, a1 in zip(a, a[1:]):                       # las duelas, como en el barril
        t = nueva_tira(); q = R.uniform(-.003, .001); A0, A1 = a0 + .0070, a1 - .0070; e = .045
        C = [(A0, -.013), (A0 + e * .3, -.0045), (A0 + e, 0), ((A0 + A1) / 2, .003), (A1 - e, 0), (A1 - e * .3, -.0045), (A1, -.013)]
        F = [(0, -g), (0, -.010), (.010, 0)] + [(h, 0) for h in np.linspace(.06, H - .06, 6)] + [(H + q - .012, 0), (H + q - .003, -.004), (H + q, -.012), (H + q, -g + .005), (H + q - .006, -g), (H - .06, -g)]
        u = np.cumsum([0] + [math.hypot(F[i + 1][0] - F[i][0], F[i + 1][1] - F[i][1]) for i in range(len(F) - 1)]); P = [[((r(h) + d + (c if d > -.02 else 0)) * math.cos(x), (r(h) + d + (c if d > -.02 else 0)) * math.sin(x), h) for x, c in C] for h, d in F]
        to = R.uniform(.86, 1.16); m.rejilla(P, lambda i, j: veta(t, u[-1], u[i], (C[j][0] - A0) / (A1 - A0)), MADERA, [to * (1.4 if (j in (1, 4) and 1 < i < len(F) - 5) or i in (len(F) - 6, len(F) - 5) else 1) for i in range(len(F) - 1) for j in range(len(C) - 1)])
    m.rejilla([[((r(h) - .016) * math.cos(2 * PI * j / 24), (r(h) - .016) * math.sin(2 * PI * j / 24), h) for j in range(24)] for h in (.01, H / 2, H - .012)], lambda i, j: (0, 0), NEGRO, 1., True)
    z = TAPA * E; q = r(z) - g + .003; n = 4; an = 2 * q / n                                      # la tapa, de cuatro tablas
    for i in range(n):
        ya, yb = -q + an * i + .002, -q + an * (i + 1) - .002; X = lambda s: math.sqrt(max(q * q - s * s, 0)); S = np.linspace(ya, yb, 9); P = [(-X(s), s) for s in S] + [(X(s), s) for s in S[::-1]]; t = nueva_tira(); k = len(P)
        for d, dz, f in ((.002, 0, 1), (0, -.003, 1.35)): m.pon([(x * (1 - d / q), min(max(y, ya + d), yb - d), z + dz) for x, y in P], [tuple(range(k))[::-1]], [[veta(t, 2 * q, x + q, (y - ya) / (yb - ya)) for x, y in P][::-1]], MADERA, R.uniform(.85, 1.1) * f)
    m.pon([(q * math.cos(2 * PI * i / 24), q * math.sin(2 * PI * i / 24), z - .010) for i in range(24)], [tuple(range(24))], [[(0, 0)] * 24], NEGRO)
    for z0, z1 in AROS:
        an = (z1 - z0) * E; c = (z0 + z1) / 2 * E; s = (HUNDE + SALE) * E; P = [(-an / 2, -.004), (-an / 2, s - .0045), (-an / 2 + .006, s), (an / 2 - .006, s), (an / 2, s - .0045), (an / 2, -.004)]
        m.rejilla([[((r(c + k) + d) * math.cos(2 * PI * j / 64), (r(c + k) + d) * math.sin(2 * PI * j / 64), c + k) for j in range(64)] for k, d in P], lambda i, j: (j * .05, i * .02), HIERRO, 1.25, True); x0 = R.uniform(0, 1)
        for i in range(10): x = (i + x0) * PI / 5; m.remache(((r(c) + s - .001) * math.cos(x), (r(c) + s - .001) * math.sin(x), c), (math.cos(x), math.sin(x), 0), .0165)
    return m.objeto()

# ---------- La forma ligera. En la textura: arriba, el costado; abajo a la izquierda, la tapa vista desde encima; abajo a la derecha, el interior ----------
K = 48; CORTE = .44; CX, CY, CR = .20, .22, .19; DE = [(.0955, .0002), (.0955, .0235), (.0940, .0250), (.0800, .0266), (.0490, .0301), (.0180, .0330), (.0060, .0347), (.0004, .0356)]
def ligero():
    v = Malla('Vaso'); aro = lambda q, z: [V((q * math.cos(2 * PI * j / K), q * math.sin(2 * PI * j / K), z)) for j in range(K)]; g = GRUESO * E
    F = [(0, -.004), (.006, 0)]
    for z0, z1 in AROS: s = (HUNDE + SALE) * E; F += [(z0 * E - .001, 0), (z0 * E, s - .003), (z0 * E + .005, s), (z1 * E - .005, s), (z1 * E, s - .003), (z1 * E + .001, 0)]
    F = F[:8] + [(.049 * E, 0)] + F[8:] + [(H - .010, 0), (H - .001, -.007)]; u = np.cumsum([0] + [math.hypot(b[0] - a[0], (b[1] - a[1]) * .4) for a, b in zip(F, F[1:])]); u = u / u[-1]
    v.rejilla([aro(r(h) + d, h) for h, d in F], lambda i, j: (j / K, CORTE + .004 + (.992 - CORTE) * u[i]), 'Vaso', 1., True)
    G = [(r(H) - .007, H - .001), (r(H) - g, H - .003), (r(H) - g, TAPA * E - .001), (r(H) * .5, TAPA * E), (.001, TAPA * E)]; esc = [1, .84, .80, .42, .001]      # la tapa y el borde, desde arriba
    v.rejilla([aro(q, z) for q, z in G], lambda i, j: (CX + CR * esc[i] * math.cos(2 * PI * j / K), CY + CR * esc[i] * math.sin(2 * PI * j / K)), 'Vaso', 1., True)
    v.rejilla([aro(q * E, z * E) for z, q in DE] + [aro(r(0) - .004, 0)], lambda i, j: (.44 + j / K * .55, .40 - .37 * i / len(DE)), 'Vaso', 1., True); return v.objeto(liso=42)

alto, vaso = detallado(), ligero(); u = vaso.data.uv_layers[0]; u.name = 'horno'; LADO = 1024
# ---------- Al horno ----------
def activa(*o):
    bpy.ops.object.select_all(action='DESELECT')
    for x in o: x.select_set(True)
    bpy.context.view_layer.objects.active = o[0]
def hornea(tipo, sale=None):
    q = bpy.data.images.new('horno', LADO, LADO, alpha=True, float_buffer=True); q.colorspace_settings.name = 'Non-Color'; q.alpha_mode = 'CHANNEL_PACKED'; q.pixels = np.zeros(LADO * LADO * 4, np.float32); m = vaso.data.materials[0]; n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = q; m.node_tree.nodes.active = n; vuelve = []
    for a in alto.data.materials if tipo == 'EMIT' else ():
        N, L = a.node_tree.nodes, a.node_tree.links; p = next(x for x in N if x.type == 'BSDF_PRINCIPLED'); s = next(x for x in N if x.type == 'OUTPUT_MATERIAL'); e = N.new('ShaderNodeEmission'); i = p.inputs[sale] if sale else None
        if i is None: e.inputs[0].default_value = (1, 1, 1, 1) if a.name == HIERRO else (0, 0, 0, 1)      # dónde hay acero
        elif i.is_linked: L.new(i.links[0].from_socket, e.inputs[0])
        else: e.inputs[0].default_value = tuple(i.default_value)
        L.new(e.outputs[0], s.inputs[0]); vuelve.append((a, p, s, e))
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 16; sc.cycles.use_denoising = False; b = sc.render.bake; b.margin = 0; b.use_clear = False; b.use_selected_to_active = True; b.cage_extrusion = .02; b.max_ray_distance = .10; activa(vaso, alto); bpy.ops.object.bake(type=tipo, use_clear=False, margin=0)
    for a, p, s, e in vuelve: a.node_tree.links.new(p.outputs[0], s.inputs[0]); a.node_tree.nodes.remove(e)
    m.node_tree.nodes.remove(n); P = np.empty(LADO * LADO * 4, np.float32); q.pixels.foreach_get(P); bpy.data.images.remove(q); P = P.reshape(LADO, LADO, 4); C, hay = P[..., :3], P[..., 3] > .5
    for _ in range(10):                               # el borde de cada parte se alarga un poco
        S = np.zeros_like(C); k = np.zeros((LADO, LADO, 1), np.float32)
        for e, d in ((0, 1), (0, -1), (1, 1), (1, -1)): z = np.roll(hay, d, e)[..., None]; S += np.roll(C, d, e) * z; k += z
        nuevo = ~hay & (k[..., 0] > 0); C[nuevo] = (S / np.maximum(k, 1))[nuevo]; hay = hay | nuevo
    return C
def guarda(C, f, dato=False, calidad=90):
    a = np.clip(C, 0, 1); a = a if dato else np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-9) ** (1 / 2.4) - .055); q = bpy.data.images.new(f, LADO, LADO, alpha=False); q.colorspace_settings.name = 'Non-Color' if dato else 'sRGB'; q.pixels = np.dstack([a, np.ones((LADO, LADO))]).astype(np.float32).ravel(); q.filepath_raw = T + f; q.file_format = 'JPEG'; q.save(quality=calidad); bpy.data.images.remove(q); print(f, round(os.path.getsize(T + f) / 1024), 'KB')
c, n, a = hornea('EMIT', 'Base Color'), hornea('NORMAL'), hornea('EMIT')[..., :1]
# el interior, que apenas se ve: las mismas duelas, a oscuras
c = 1 - np.exp(-c * np.where(a > .5, CLARO[1], CLARO[0])); y0, y1, x0, x1 = 0, int(.42 * LADO), int(.42 * LADO), LADO; ys = np.linspace((CORTE + .16) * LADO, .84 * LADO, y1 - y0).astype(int); xs = (np.linspace(-.02, 1.01, x1 - x0) * LADO).astype(int) % LADO; hondo = (.16 + .34 * np.linspace(1, 0, y1 - y0) ** 1.5)[:, None, None]
c[y0:y1, x0:x1] = c[ys][:, xs] * hondo; n[y0:y1, x0:x1] = (.5, .5, 1); a[y0:y1, x0:x1] = 0
guarda(c, 'vaso.jpg'); guarda(n, 'vaso_relieve.jpg', True); g = c @ np.array([.3, .59, .11]); guarda(np.dstack([np.ones_like(g), np.where(a[..., 0] > .5, .36, .66), a[..., 0] * .80]), 'vaso_orm.jpg', True)

# ---------- El material del juego ----------
m = vaso.data.materials[0]; m.name = 'Vaso'; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); s = N.new('ShaderNodeOutputMaterial'); p = N.new('ShaderNodeBsdfPrincipled'); L.new(p.outputs[0], s.inputs[0]); m.use_backface_culling = True
def tex(f, dato):
    t = N.new('ShaderNodeTexImage'); v = bpy.data.images.get(f)
    if v: bpy.data.images.remove(v)
    t.image = bpy.data.images.load(T + f); t.image.colorspace_settings.name = 'Non-Color' if dato else 'sRGB'; return t.outputs[0]
L.new(tex('vaso.jpg', False), p.inputs['Base Color']); k = N.new('ShaderNodeNormalMap'); L.new(tex('vaso_relieve.jpg', True), k.inputs['Color']); L.new(k.outputs[0], p.inputs['Normal']); k = N.new('ShaderNodeSeparateColor'); L.new(tex('vaso_orm.jpg', True), k.inputs[0]); L.new(k.outputs[1], p.inputs['Roughness']); L.new(k.outputs[2], p.inputs['Metallic'])
O.remove(alto); vaso.data.transform(__import__('mathutils').Matrix.Scale(1 / E, 4))
for x in [x.name for x in vaso.data.color_attributes]: vaso.data.color_attributes.remove(vaso.data.color_attributes[x])
vaso.data.calc_loop_triangles(); print('vaso', len(vaso.data.loop_triangles), 'triángulos')
bpy.data.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=D + '/juego_piezas.blend')
import horno; horno.exporta()
