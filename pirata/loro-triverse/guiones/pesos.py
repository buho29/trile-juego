# Cuánto tira cada hueso de cada punto de la piel -> h/pesos.npz. Cada miembro se separa de su padre por un corte, con una franja de paso: así las alas no arrastran el pecho
import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.csgraph import connected_components, dijkstra
from esqueleto import HUESOS, NOMBRES
z = np.load('h/piel.npz'); V, F = z['V'].astype(float), z['F']; n = len(V); x, y, h = V.T
ss = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); pu = lambda b, i=1: np.array(HUESOS[b][i], float)
E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); le = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1)
def grafo(m, largo=True): k = m[E].all(1); a, b = E[k].T; w = le[k] if largo else np.ones(k.sum()); return coo_matrix((np.r_[w, w], (np.r_[a, b], np.r_[b, a])), (n, n)).tocsr()
def trozo(m, cerca): c = connected_components(grafo(m), False)[1]; i = np.flatnonzero(m)[np.argmin(np.linalg.norm(V[m] - cerca, axis=1))]; return (c == c[i]) & m
W = {b: np.zeros(n) for b in NOMBRES}; libre = np.ones(n)                                 # libre: lo que queda por repartir en cada punto

# las patas: de la raíz. Entre el cuerpo y el pie, la caña se estira y se encoge
for L, s in (('L', 1), ('R', -1)):
    eje = pu('pie.' + L); m = trozo(h < -.285, [eje[0] - .03 * s, .19, -.40]); r = np.hypot(x - eje[0], y - eje[1]); w = np.where(m, 1, ss((-.200 - h) / .085) * (1 - ss((r - .085) / .05)) * (y < .17)); d = w * ss((-.01 - y) / .07) * (h < -.27); W['dedos.' + L] += libre * d; W['pie.' + L] += libre * (w - d); libre = libre * (1 - w)

# la cola: desde la rabadilla
e = pu('cola1', 2) - pu('cola1'); e /= np.linalg.norm(e); t = (V - pu('cola1')) @ e; m = trozo((h < -.02) & (y > .175 - .35 * np.clip(-.15 - h, 0, .15)), [.05, .37, -.95]); w = m * ss((t + .02) / .17); l1 = np.linalg.norm(pu('cola1', 2) - pu('cola1')); l2 = l1 + np.linalg.norm(pu('cola2', 2) - pu('cola2')); w2, w3 = ss((t - l1 + .08) / .16), ss((t - l2 + .08) / .16)
W['cola1'] += libre * w * (1 - w2); W['cola2'] += libre * w * w2 * (1 - w3); W['cola3'] += libre * w * w2 * w3; libre = libre * (1 - w)

# las alas
for L, s in (('L', 1), ('R', -1)):
    f = x * s - (.235 + (.42 - h) * .119); m = trozo((f > -.006) & (h < .46), [.85 * s, .3, -.25]); w = m * ss((f + .004) / .075); d = pu('ala3.' + L, 2) - pu('ala1.' + L); d /= np.linalg.norm(d); t = (V - pu('ala1.' + L)) @ d; w2, w3 = ss((t - .18) / .15), ss((t - .49) / .16)
    W['ala1.' + L] += libre * w * (1 - w2); W['ala2.' + L] += libre * w * w2 * (1 - w3); W['ala3.' + L] += libre * w * w2 * w3; libre = libre * (1 - w)

# el pico de abajo, con la lengua: lo que queda suelto al cortar por la comisura y por la garganta. Alrededor, la piel lo sigue tanto menos cuanto más cerca del gozne
m = trozo((y < -.170) & (h > .470) & (h < .66), [0, -.285, .54]); g = pu('pico'); arriba = trozo((y < -.170) & (h > .470), [0, -.38, .66]) & ~m; dist = dijkstra(grafo(~arriba), False, np.flatnonzero(m), min_only=True); r = np.hypot(y - g[1], h - g[2]); ancho = np.clip(.42 * r, .010, .075); w = np.where(m, 1, 1 - ss(np.where(np.isfinite(dist), dist, 9) / ancho)) * (h < .655); m_pico = m.copy(); print('pico', m.sum(), 'puntos, y a medias', ((w > .01) & (w < .99)).sum())
N = np.zeros((n, 3)); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
for i in range(3): np.add.at(N, F[:, i], fn)
N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
m2 = m & (h > .533 + (y + .282) * .918 - .03); len_ = trozo(m2 & (np.abs(x) < .052) & (h > .5635), [0, -.265, .58]); len_ |= m & (np.abs(x) < .046) & (y > -.212) & (h > .583) & (N[:, 2] > .5); print('lengua', len_.sum(), V[len_].min(0).round(3), V[len_].max(0).round(3)); wl = len_ * ss((-.180 - y) / .045)
W['lengua'] += libre * w * wl; W['pico'] += libre * w * (1 - wl); libre = libre * (1 - w)

# el nudo del pañuelo
f = y - (.262 + (.66 - h) * .29); m = (f > .002) & (h > .50) & (h < .70) & (x > -.06) & (x < .21); w = m * ss(f / .030); W['nudo'] += libre * w; libre = libre * (1 - w)

# el tronco, de abajo arriba
r = np.hypot(x, y - .02); hc = h - 1.1 * np.clip(r - .215, 0, None); a = ss((h + .05) / .24); b = ss((hc + .10 * y - .285) / .125); c = ss((hc - .16 * y - .420) / .085)
c = np.where(arriba | ((y < -.19) & (h > .485)), 1, c); b = np.where(c >= 1, 1, b); a = np.where(c >= 1, 1, a); W['cabeza'] += libre * a * b * c; W['cuello'] += libre * a * b * (1 - c); W['pecho'] += libre * a * (1 - b); W['cuerpo'] += libre * (1 - a)

P = np.stack([W[k] for k in NOMBRES], 1); A = grafo(np.ones(n, bool), False); A = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A; fijo = m_pico | (h > .62) | arriba
for _ in range(2): Q = .5 * P + .5 * (A @ P); P = np.where(fijo[:, None], P, Q)
o = np.argsort(-P, 1); k4 = np.zeros_like(P); np.put_along_axis(k4, o[:, :4], np.take_along_axis(P, o[:, :4], 1), 1); print('se pierde con cuatro huesos por punto: %.4f' % (1 - k4.sum(1)).max()); k4[k4 < .004] = 0; k4 /= k4.sum(1, keepdims=True)
np.savez('h/pesos.npz', W=k4.astype(np.float32), nombres=NOMBRES, lengua=len_)
for i, b in enumerate(NOMBRES): print('%-10s %5d' % (b, (k4[:, i] > .5).sum()), end='  ' if i % 5 != 4 else '\n')
print()
