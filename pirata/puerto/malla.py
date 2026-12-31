# Herramientas para modelar las piezas del puerto con números: tablas, hierros, remaches, aros. Todo en metros; x a la derecha, el frente en -y, z arriba.
# La madera sale de una foto de las tablas de la mesa (vetas.png), así que cofre, barril y mesa llevan la misma: cada tabla coge una tira distinta.
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix
V = Vector; R = random.Random(7); PI = math.pi
MADERA, HIERRO, CRISTAL, ORO, NEGRO = 'Madera', 'Hierro', 'Cristal', 'Oro', 'Hueco'
TIRAS = [(.5, .6)]; LARGO, ANCHO = 1.8, 1.0           # tiras de vetas.png: de qué altura a qué altura (0 a 1); lo que mide la foto. Las pone piezas.py
UTIL = (.13, .87)                                     # parte del ancho de la foto en la que hay tablas a lo largo

def nueva_tira():
    a, b = R.choice(TIRAS); return a, b, R.uniform(0, 1), R.choice((1, -1))
def veta(t, largo, u, v):                             # u: metros a lo largo; v: de 0 a 1 a lo ancho
    a, b, q, s = t; hueco = max((UTIL[1] - UTIL[0]) - largo / LARGO, 0); x = UTIL[0] + q * hueco + min(max(u, 0), largo) / LARGO
    v = min(max(v, 0), 1) * .84 + .08; return (min(x, UTIL[1]), a + (b - a) * (v if s > 0 else 1 - v))

def hacia_fuera(P):                                   # un perfil [(radio, altura)] recorrido de abajo arriba por fuera, para que las caras miren hacia fuera
    Q = [(0, P[0][1])] + list(P) + [(0, P[-1][1])]; return P if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(Q, Q[1:] + Q[:1])) >= 0 else P[::-1]
class Malla:
    def __init__(s, nombre): s.nombre = nombre; s.v = []; s.f = []; s.uv = []; s.m = []; s.t = []; s.mats = []
    def pon(s, P, F, UV, mat, tono=1., M=None, cerrada=False):
        P = [V(p) for p in P]
        if cerrada:                                   # que las caras miren hacia fuera
            vol = sum(P[f[0]].dot(P[f[i]].cross(P[f[i + 1]])) for f in F for i in range(1, len(f) - 1))
            if vol < 0: F = [tuple(reversed(f)) for f in F]; UV = [list(reversed(u)) for u in UV]
        if M is not None:
            P = [M @ p for p in P]
            if M.to_3x3().determinant() < 0: F = [tuple(reversed(f)) for f in F]; UV = [list(reversed(u)) for u in UV]
        if mat not in s.mats: s.mats.append(mat)
        n = len(s.v); s.v += [tuple(p) for p in P]; s.f += [tuple(i + n for i in f) for f in F]; s.uv += UV; s.m += [s.mats.index(mat)] * len(F); s.t += list(tono) if isinstance(tono, (list, tuple)) else [tono] * len(F)
    # Caja con los cantos matados. De madera, la veta va por su lado más largo (o por eje)
    def caja(s, c, d, mat=MADERA, b=.006, M=None, tono=None, eje=None, seg=None, tuerce=0.):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=d, verts=bm.verts); b = min(b, min(d) * .45)
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=seg or (2 if mat == MADERA else 1), profile=.6, affect='EDGES', clamp_overlap=True); bm.verts.index_update()
        e = eje if eje is not None else max(range(3), key=lambda i: d[i]); o = sorted((i for i in range(3) if i != e), key=lambda i: -d[i]); t = nueva_tira(); UV = []
        for f in bm.faces:
            n = max(range(3), key=lambda i: abs(f.normal[i])); w = o[0] if n != o[0] else o[1]
            UV.append([veta(t, d[e], q.co[e] + d[e] / 2, q.co[w] / d[w] + .5) if mat == MADERA else (q.co[(n + 1) % 3] * 3, q.co[(n + 2) % 3] * 3) for q in f.verts])
        T = Matrix.Translation(c) @ Matrix.Rotation(R.uniform(-tuerce, tuerce), 4, 'XYZ'[o[1]])
        tono = tono or (R.uniform(.8, 1.12) if mat == MADERA else 1.); claro = {MADERA: 1.5, HIERRO: 1.55}.get(mat, 1.)      # los cantos, gastados
        s.pon([q.co.copy() for q in bm.verts], [tuple(q.index for q in f.verts) for f in bm.faces], UV, mat, [tono * (1 if max(abs(x) for x in f.normal) > .999 else claro) for f in bm.faces], (M @ T) if M is not None else T); bm.free()
    # Escuadra de hierro para una esquina, de una pieza: dos chapas en ángulo. (x, y): el pico de fuera; sx, sy: hacia dónde da; a: lo que mide cada lado; g: grosor; b: los cantos, matados.
    # arriba, abajo: si se matan también los cantos de arriba y los de abajo
    def escuadra(s, x, y, sx, sy, a, g, z0, z1, b=.004, arriba=True, abajo=True):
        L = [(0, 0), (-a, 0), (-a, -g), (-g, -g), (-g, -a), (0, -a)]; bm = bmesh.new(); f = bm.faces.new([bm.verts.new((p, q, z0)) for p, q in L])
        r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0, z1 - z0), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        fuera = lambda v: v.co.x > -1e-6 or v.co.y > -1e-6; tapa = lambda e: all(v.co.z > z1 - 1e-6 for v in e.verts); base = lambda e: all(v.co.z < z0 + 1e-6 for v in e.verts)
        E = [e for e in bm.edges if all(fuera(v) for v in e.verts) and (arriba or not tapa(e)) and (abajo or not base(e))]
        bmesh.ops.bevel(bm, geom=E, offset=min(b, g * .45), segments=1, profile=.6, affect='EDGES', clamp_overlap=True); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.verts.index_update(); UV = []
        for f in bm.faces: n = max(range(3), key=lambda i: abs(f.normal[i])); UV.append([(q.co[(n + 1) % 3] * 3, q.co[(n + 2) % 3] * 3) for q in f.verts])
        M = Matrix.Translation((x, y, 0)) @ Matrix.Diagonal((sx, sy, 1, 1)); s.pon([q.co.copy() for q in bm.verts], [tuple(q.index for q in f.verts) for f in bm.faces], UV, HIERRO, [1 if max(abs(k) for k in f.normal) > .999 else 1.55 for f in bm.faces], M); bm.free()
    # Rejilla de puntos P[i][j]: mira hacia donde apunta j x i
    def rejilla(s, P, U, mat, tono=1., cierra=False, M=None):
        n, k = len(P), len(P[0]); F = []; UV = []
        for i in range(n - 1):
            for j in range(k if cierra else k - 1):
                q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; F.append(tuple(a * k + b % k for a, b in q)); UV.append([U(a, b) for a, b in q])
        s.pon([p for r in P for p in r], F, UV, mat, tono, M)
    # Polígono (puntos con su v) estirado a lo largo de d
    def prisma(s, P, vs, d, mat=MADERA, tono=None, M=None):
        n = len(P); d = V(d); L = d.length; t = nueva_tira(); Q = [V(p) for p in P] + [V(p) + d for p in P]; F = []; UV = []
        for i in range(n):
            k = (i + 1) % n; F.append((i, k, k + n, i + n)); UV.append([veta(t, L, 0, vs[i]), veta(t, L, 0, vs[k]), veta(t, L, L, vs[k]), veta(t, L, L, vs[i])] if mat == MADERA else [(vs[i], 0), (vs[k], 0), (vs[k], L * 3), (vs[i], L * 3)])
        F += [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]; UV += [[veta(t, L, .02 * j, vs[j]) for j in range(n)], [veta(t, L, .02 * j, vs[j]) for j in range(n - 1, -1, -1)]]
        s.pon(Q, F, UV, mat, tono or (R.uniform(.8, 1.12) if mat == MADERA else 1.), M, cerrada=True)
    # Tablas planas con la forma de un contorno: cada una es una tira del contorno, con grosor. borde(x) da de qué a qué llega
    def remache(s, p, n, r=.010, M=None):
        n = V(n).normalized(); q = n.to_track_quat('Z', 'Y').to_matrix(); K = 7; P = []
        for a, h in ((1, 0), (.74, .48)): P += [V(p) + q @ V((a * r * math.cos(2 * PI * i / K), a * r * math.sin(2 * PI * i / K), h * r)) for i in range(K)]
        P.append(V(p) + n * r * .68); F = [(a * K + i, a * K + (i + 1) % K, (a + 1) * K + (i + 1) % K, (a + 1) * K + i) for a in range(1) for i in range(K)] + [(K + i, K + (i + 1) % K, 2 * K) for i in range(K)]
        s.pon(P, F, [[(0, 0)] * len(f) for f in F], HIERRO, 1.12, M)
    # Tubo a lo largo de unos puntos. lados: 4 es una barra cuadrada
    def tubo(s, P, r, lados=8, mat=HIERRO, cierra=False, arriba=(0, 0, 1), M=None, ry=None):
        P = [V(p) for p in P]; n = len(P); A = []; ry = ry or r; giro = PI / 4 if lados == 4 else 0; f = math.sqrt(2) if lados == 4 else 1
        for i, p in enumerate(P):
            t = (P[(i + 1) % n] - P[i - 1]) if cierra else (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]); t.normalize(); x = V(arriba).cross(t)
            if x.length < .05: x = V((1, 0, 0)).cross(t)
            x.normalize(); y = t.cross(x); A.append([p + x * r * f * math.cos(giro + 2 * PI * k / lados) + y * ry * f * math.sin(giro + 2 * PI * k / lados) for k in range(lados)])
        if cierra: A.append(A[0])
        s.rejilla(A, lambda i, j: (i * .1, j / lados), mat, 1., True, M)
        if not cierra:
            for q, o in ((A[0], -1), (A[-1], 1)): s.pon(q, [tuple(range(lados))[::o]], [[(0, 0)] * lados], mat, 1., M)
    def aro(s, c, r, g, eje=(0, 1, 0), K=18, lados=7, M=None):
        q = V(eje).normalized().to_track_quat('Z', 'Y').to_matrix(); s.tubo([V(c) + q @ V((r * math.cos(2 * PI * i / K), r * math.sin(2 * PI * i / K), 0)) for i in range(K)], g, lados, cierra=True, arriba=eje, M=M)
    # Superficie de revolución: perfil [(radio, altura)]
    def torno(s, P, c=(0, 0, 0), K=16, mat=HIERRO, M=None):
        P = hacia_fuera(P)
        s.rejilla([[V(c) + V((r * math.cos(2 * PI * j / K), r * math.sin(2 * PI * j / K), z)) for j in range(K)] for r, z in P], lambda i, j: (j / K, i * .1), mat, 1., True, M)
    def objeto(s, origen=(0, 0, 0), liso=38):
        me = bpy.data.meshes.new(s.nombre); o = V(origen); me.from_pydata([tuple(V(p) - o) for p in s.v], [], s.f); me.update()
        for m in s.mats: me.materials.append(material(m))
        me.polygons.foreach_set('material_index', s.m); u = me.uv_layers.new(name='veta'); u.data.foreach_set('uv', [x for f in s.uv for q in f for x in q])
        c = me.color_attributes.new('tono', 'FLOAT_COLOR', 'CORNER'); c.data.foreach_set('color', [x for f, t in zip(s.f, s.t) for _ in f for x in (t, t, t, 1)])
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        for f in bm.faces: f.smooth = True
        for e in bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < math.radians(liso)
        bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(s.nombre, me); ob.location = o; bpy.context.scene.collection.objects.link(ob); return ob

TINTE = (1.44, 2.44, 2.80)                            # la madera de cofres y barriles es más clara y menos rojiza que la de la mesa
def material(n):
    m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; b = N['Principled BSDF']; m.use_backface_culling = False
    def nodo(t, **k):
        x = N.new(t)
        for a, v in k.items(): setattr(x, a, v)
        return x
    def mezcla(modo, a, c, f=1.):
        x = nodo('ShaderNodeMix', data_type='RGBA', blend_type=modo); x.inputs[0].default_value = f if isinstance(f, float) else 1.
        if not isinstance(f, float): L.new(f, x.inputs[0])
        for i, v in ((6, a), (7, c)):
            if isinstance(v, tuple): x.inputs[i].default_value = (*v, 1)
            else: L.new(v, x.inputs[i])
        return x.outputs[2]
    def rampa(e, *p):
        x = nodo('ShaderNodeValToRGB'); r = x.color_ramp; L.new(e, x.inputs[0])
        for i, (q, v) in enumerate(p):
            c = r.elements[i] if i < 2 else r.elements.new(q); c.position = q; c.color = (*v, 1) if isinstance(v, tuple) else (v, v, v, 1)
        return x.outputs[0]
    if n in (MADERA, HIERRO):
        g = nodo('ShaderNodeNewGeometry'); canto = rampa(g.outputs['Pointiness'], (.50, 0.), (.58, 1.)); ao = nodo('ShaderNodeAmbientOcclusion', samples=8); ao.inputs['Distance'].default_value = .06; hondo = rampa(ao.outputs['AO'], (.15, .30), (.85, 1.))
    if n == MADERA:
        i = nodo('ShaderNodeTexImage', image=bpy.data.images['vetas.png']); u = nodo('ShaderNodeUVMap', uv_map='veta'); L.new(u.outputs[0], i.inputs[0]); t = nodo('ShaderNodeVertexColor', layer_name='tono')
        ga = nodo('ShaderNodeGamma'); ga.inputs[1].default_value = 1.25; L.new(i.outputs[0], ga.inputs[0]); c = mezcla('MULTIPLY', ga.outputs[0], TINTE); c = mezcla('MULTIPLY', c, t.outputs[0]); clara = mezcla('MULTIPLY', c, (1.75, 1.6, 1.4)); f = nodo('ShaderNodeMath', operation='MULTIPLY'); L.new(canto, f.inputs[0]); f.inputs[1].default_value = .75
        c = mezcla('MIX', c, clara, f.outputs[0]); L.new(mezcla('MULTIPLY', c, hondo), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .62
        z = nodo('ShaderNodeBump'); z.inputs['Strength'].default_value = .35; z.inputs['Distance'].default_value = .004; L.new(i.outputs[0], z.inputs['Height']); L.new(z.outputs[0], b.inputs['Normal'])
    elif n == HIERRO:
        x = nodo('ShaderNodeTexCoord'); r = nodo('ShaderNodeTexNoise'); r.inputs['Scale'].default_value = 16; r.inputs['Detail'].default_value = 5; L.new(x.outputs['Object'], r.inputs['Vector'])
        c = rampa(r.outputs[0], (.30, (.022, .021, .020)), (.72, (.066, .063, .059))); f = nodo('ShaderNodeMath', operation='MULTIPLY'); L.new(canto, f.inputs[0]); f.inputs[1].default_value = .55
        c = mezcla('MIX', c, (.16, .155, .148), f.outputs[0]); t = nodo('ShaderNodeVertexColor', layer_name='tono'); c = mezcla('MULTIPLY', c, t.outputs[0]); L.new(mezcla('MULTIPLY', c, hondo), b.inputs['Base Color']); b.inputs['Metallic'].default_value = .55; L.new(rampa(r.outputs[0], (.3, .62), (.75, .42)), b.inputs['Roughness'])
    elif n == CRISTAL:
        b.inputs['Base Color'].default_value = (.95, .62, .28, 1); b.inputs['Roughness'].default_value = .35; b.inputs['Emission Color'].default_value = (1, .40, .07, 1); b.inputs['Emission Strength'].default_value = 1.0
    elif n == ORO:
        t = nodo('ShaderNodeVertexColor', layer_name='tono'); ao = nodo('ShaderNodeAmbientOcclusion', samples=8); ao.inputs['Distance'].default_value = .05; L.new(mezcla('MULTIPLY', mezcla('MULTIPLY', (.80, .47, .09), t.outputs[0]), rampa(ao.outputs['AO'], (.1, .25), (.8, 1.))), b.inputs['Base Color']); b.inputs['Metallic'].default_value = .85; b.inputs['Roughness'].default_value = .36
    else: b.inputs['Base Color'].default_value = (.012, .008, .006, 1); b.inputs['Roughness'].default_value = 1
    return m
