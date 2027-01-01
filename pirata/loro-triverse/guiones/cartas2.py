# cartas_loro.py entrada salida zonas : reparte la malla en zonas que miran cada una a un lado, las despliega y las coloca
import sys; sys.path.insert(0, 'trabajo')
from comun import *
import heapq, bmesh
ent, sal, K = sys.argv[1], sys.argv[2], int(sys.argv[3]); z = np.load(D + ent + '.npz'); V, F = z['V'].astype(float), z['F'].astype(int); sc = vacia(); n = len(F)
E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); gr = np.bincount(E.ravel(), minlength=len(V))[:, None]; S = V.copy()
for i in range(10):
    for f in (.55, -.57): m = np.stack([np.bincount(E[:, 0], S[E[:, 1], k], len(V)) + np.bincount(E[:, 1], S[E[:, 0], k], len(V)) for k in range(3)], 1) / np.maximum(gr, 1); S = S + f * (m - S)
T = S[F]; c = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(c, axis=1); N = c / np.maximum(a, 1e-12)[:, None]; C = V[F].mean(1); A = np.linalg.norm(np.cross(V[F][:, 1] - V[F][:, 0], V[F][:, 2] - V[F][:, 0]), axis=1) / 2
dic = {}; vec = [[] for _ in range(n)]
for i, f in enumerate(F):
    for k in range(3): u, v = sorted((f[k], f[(k + 1) % 3])); dic.setdefault((u, v), []).append(i)
for g in dic.values():
    if len(g) == 2: vec[g[0]].append(g[1]); vec[g[1]].append(g[0])
LEJOS = .9                                            # lo que cuesta alejarse del centro de la zona, frente a torcerse
def reparte(sem, NP, CP):
    L = np.full(n, -1); q = []; co = lambda i, p: float(((N[i] - NP[p]) ** 2).sum() + LEJOS * ((C[i] - CP[p]) ** 2).sum())
    for p, s in enumerate(sem): heapq.heappush(q, (-1., p, s))
    while q:
        _, p, i = heapq.heappop(q)
        if L[i] >= 0: continue
        L[i] = p
        for j in vec[i]:
            if L[j] < 0: heapq.heappush(q, (co(j, p), p, j))
    return L
def ajusta(L, k):
    NP = np.stack([np.bincount(L, N[:, d] * A, k) for d in range(3)], 1); NP /= np.maximum(np.linalg.norm(NP, axis=1, keepdims=True), 1e-9); w = np.maximum(np.bincount(L, A, k), 1e-12)[:, None]; CP = np.stack([np.bincount(L, C[:, d] * A, k) for d in range(3)], 1) / w
    e = ((N - NP[L]) ** 2).sum(1) + LEJOS * ((C - CP[L]) ** 2).sum(1); o = np.lexsort((e, L)); sem = o[np.searchsorted(L[o], np.arange(k))]; return sem, NP, CP, e
sem = [int(np.argmin(C[:, 1])), int(np.argmax(C[:, 1]))]; NP, CP = N[sem], C[sem]; L = reparte(sem, NP, CP)
while len(sem) < K:                                   # una zona nueva donde peor encaja; de varias en varias
    sem, NP, CP, e = ajusta(L, len(sem)); peor = np.argsort(-np.bincount(L, e * A, len(sem)))[:max(1, len(sem) // 6)]
    for p in peor:
        if len(sem) >= K: break
        q = np.flatnonzero(L == p); s = int(q[np.argmax(e[q] * (A[q] > 1e-7))])
        if s not in list(sem): sem = np.r_[sem, s]; NP = np.r_[NP, N[s][None]]; CP = np.r_[CP, C[s][None]]
    L = reparte(sem, NP, CP)
for i in range(8): sem, NP, CP, e = ajusta(L, len(sem)); L = reparte(sem, NP, CP)
while True:                                           # las migas, a la zona de al lado con la que más borde comparten
    cu_ = np.bincount(L, minlength=len(sem)); mi = [p for p in np.argsort(cu_) if 0 < cu_[p] < 14]
    if not mi: break
    p = mi[0]; b = {}
    for i in np.flatnonzero(L == p):
        for j in vec[i]:
            if L[j] != p: b[L[j]] = b.get(L[j], 0) + 1
    L[L == p] = max(b, key=b.get)
L = np.unique(L, return_inverse=True)[1]; sem, NP, CP, e = ajusta(L, L.max() + 1)
dice(len(np.unique(L)), 'zonas; la menor de', np.bincount(L).min(), 'caras; torcidas de mas', int(((N * NP[L]).sum(1) < .17).sum()))
me = bpy.data.meshes.new('Ligera'); me.from_pydata(V.tolist(), [], F.tolist()); me.update(); o = bpy.data.objects.new('Ligera', me); sc.collection.objects.link(o); activa(o); me.uv_layers.new(name='UVMap')
bpy.context.tool_settings.mesh_select_mode = (False, False, True); U = np.empty(len(me.loops) * 2, np.float32); L = L.copy()
def costuras():
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    for e_ in bm.edges: e_.seam = bool(len(e_.link_faces) != 2 or L[e_.link_faces[0].index] != L[e_.link_faces[1].index])
    for f in bm.faces: f.smooth = True
    bm.to_mesh(me); bm.free()
def despliega(ps):
    me.polygons.foreach_set('select', np.isin(L, ps)); me.update(); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.unwrap(method='MINIMUM_STRETCH', fill_holes=True, iterations=25, correct_aspect=True); bpy.ops.object.mode_set(mode='OBJECT'); me.uv_layers.active.data.foreach_get('uv', U); return U.reshape(-1, 3, 2).astype(float)
area = lambda q: ((q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 2, 0] - q[:, 0, 0]) * (q[:, 1, 1] - q[:, 0, 1])) / 2
def pisa(q):                                          # cuánto se dobla una zona sobre sí misma: caras del revés y puntos que tapan dos
    s_ = area(q); q = (q - q.reshape(-1, 2).min(0)) / max(np.ptp(q.reshape(-1, 2), axis=0).max(), 1e-9) * 300; cu = np.zeros((302, 302), np.int16)
    for t, d_ in zip(q, area(q) * 2):
        if abs(d_) < 1e-9: continue
        x0, y0 = np.floor(t.min(0)).astype(int); x1, y1 = np.ceil(t.max(0)).astype(int); X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); v = ((X - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (Y - t[0, 1])) / d_; w = ((t[1, 0] - t[0, 0]) * (Y - t[0, 1]) - (X - t[0, 0]) * (t[1, 1] - t[0, 1])) / d_; cu[y0:y1, x0:x1][(v > 1e-5) & (w > 1e-5) & (v + w < 1 - 1e-5)] += 1
    return int((s_ <= 0).sum()), int((cu > 1).sum())
def parte(p):                                         # en dos, desde las dos caras que menos se parecen
    i = np.flatnonzero(L == p); cer = np.c_[N[i], C[i] * 2.5]; s1 = i[np.argmax(((cer - cer.mean(0)) ** 2).sum(1))]; s2 = i[np.argmax(((cer - np.r_[N[s1], C[s1] * 2.5]) ** 2).sum(1))]; nu = L.max() + 1; Z = {s1: p, s2: nu}; yo = set(i.tolist()); q = []; ma = {p: [N[s1], C[s1]], nu: [N[s2], C[s2]]}; h = {}
    for s_, e_ in ((s1, p), (s2, nu)): heapq.heappush(q, (-1., int(s_), int(e_)))
    while q:
        _, j, e_ = heapq.heappop(q)
        if j in h: continue
        h[j] = e_
        for v_ in vec[j]:
            if v_ in yo and v_ not in h: heapq.heappush(q, (float(((N[v_] - ma[e_][0]) ** 2).sum() + 4 * ((C[v_] - ma[e_][1]) ** 2).sum()), int(v_), e_))
    for j, e_ in h.items(): L[j] = e_
    return [p, nu]
costuras(); pend = list(range(L.max() + 1))
for vez in range(9):
    Q = despliega(pend); malas = [p for p in pend if (lambda r: r[0] > 0 or r[1] > 6)(pisa(Q[L == p])) and (L == p).sum() > 2]; dice('vuelta', vez, ':', len(malas), 'zonas dobladas de', L.max() + 1)
    if not malas or vez == 8: break
    pend = [x for p in malas for x in parte(p)]; costuras()
sem = np.arange(L.max() + 1); me.polygons.foreach_set('select', [True] * n); me.update(); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
me.uv_layers.active.data.foreach_get('uv', U); Q = U.reshape(-1, 3, 2); cab = np.bincount(L, C[:, 2] * A) / np.bincount(L, A) > .36
for p in np.flatnonzero(cab): q = L == p; m = Q[q].reshape(-1, 2).mean(0); Q[q] = (Q[q] - m) * 1.3 + m      # la cabeza, con más detalle
me.uv_layers.active.data.foreach_set('uv', Q.ravel()); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=.0025, rotate=True, margin_method='FRACTION', shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); me.uv_layers.active.data.foreach_get('uv', U); Q = U.reshape(-1, 3, 2).astype(float); dice('colocadas')
d = (Q[:, 1, 0] - Q[:, 0, 0]) * (Q[:, 2, 1] - Q[:, 0, 1]) - (Q[:, 2, 0] - Q[:, 0, 0]) * (Q[:, 1, 1] - Q[:, 0, 1]); A2 = np.abs(d) / 2; de = np.sqrt(A2 / np.maximum(A, 1e-12)) / np.where(cab[L], 1.3, 1); o_ = np.argsort(de); ac = np.cumsum(A[o_]) / A.sum(); q = lambda x: 2048 * de[o_][np.searchsorted(ac, x)]
R = 1024; cu = np.zeros((R, R), np.int16); ma = np.full((R, R), -1)
for k, t in enumerate(Q * R):
    x0, y0 = np.maximum(np.floor(t.min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(t.max(0)).astype(int), R); D_ = d[k] * R * R
    if abs(D_) < 1e-9 or x1 <= x0 or y1 <= y0: continue
    X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); v = ((X - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (Y - t[0, 1])) / D_; w = ((t[1, 0] - t[0, 0]) * (Y - t[0, 1]) - (X - t[0, 0]) * (t[1, 1] - t[0, 1])) / D_; m = (v > 1e-6) & (w > 1e-6) & (v + w < 1 - 1e-6); cu[y0:y1, x0:x1][m] += 1; ma[y0:y1, x0:x1][m] = L[k]
rev = np.array([min((d[L == p] > 0).sum(), (d[L == p] < 0).sum()) for p in range(len(sem))])
dice('%s: %d zonas | usado %.1f %% | se pisan %.2f %% | del reves %d | densidad a 2048: 5 %% %.0f, media %.0f, 95 %% %.0f px/unidad (cabeza x1,3)' % (sal, len(sem), (cu > 0).mean() * 100, (cu > 1).sum() / (cu > 0).sum() * 100, rev.sum(), q(.05), q(.5), q(.95)))
np.savez(D + sal + '.npz', V=V, F=F, U=Q.reshape(-1, 2), L=L); rng = np.random.default_rng(3).random((len(sem), 3)) * .8 + .2; im = np.where(ma[..., None] >= 0, rng[ma], .05); im[cu > 1] = 1
i = bpy.data.images.new('m', R, R); i.pixels = np.dstack([im, np.ones((R, R))]).astype(np.float32).ravel(); i.filepath_raw = D + sal + '_uv.png'; i.file_format = 'PNG'; i.save()
