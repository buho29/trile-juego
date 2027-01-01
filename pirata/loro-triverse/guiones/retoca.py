# Retoques en la textura: lunares del pañuelo, rayas de la cola, pico de abajo y la raya crema de la franja roja. h/t*.png -> h/loro*.png
import numpy as np, sys, shutil
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import binary_dilation, white_tophat, gaussian_filter, label, distance_transform_edt as dt
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
L = 2048; A = np.asarray(Image.open('h/t.png').convert('RGB')).astype(np.float32); hay = np.load('h/p_P_hay.npy', mmap_mode='r')[1::2, 1::2][::-1]; P = np.load('h/p_P.npy', mmap_mode='r')[1::2, 1::2][::-1].astype(np.float32); N = np.load('h/p_N.npy', mmap_mode='r')[1::2, 1::2][::-1].astype(np.float32); hay = np.asarray(hay)
yy, xx = np.nonzero(hay); p, n, c = P[yy, xx], N[yy, xx], A[yy, xx].copy(); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6); x, y, h = p.T; R, G, B = c.T; c0 = c.copy()
q = np.load('h/piel.npz'); pes = np.load('h/pesos.npz'); nom = list(pes['nombres']); W = pes['W']; cer = cKDTree(q['V']).query(p, k=3); w3 = 1 / (cer[0] + 1e-4); w3 /= w3.sum(1, keepdims=True); peso = lambda b: (W[:, nom.index(b)][cer[1]] * w3).sum(1)
def rellena(mal, bien, k=12, peso_n=.03, sua=0.):     # lo que está mal, con el color de lo bueno más cercano que mire al mismo lado
    i, j = np.flatnonzero(mal), np.flatnonzero(bien); t = cKDTree(np.c_[p[j], n[j] * peso_n]); d, m = t.query(np.c_[p[i], n[i] * peso_n], k=k, workers=-1); w = 1 / (d + .002) ** 2; w /= w.sum(1, keepdims=True); c[i] = (c[j[m]] * w[..., None]).sum(1)
def grupos(m, r=.0035):                               # los puntos de m, por trozos que se tocan en el espacio
    i = np.flatnonzero(m); t = cKDTree(p[i]); par = t.query_pairs(r, output_type='ndarray'); g = connected_components(coo_matrix((np.ones(len(par)), par.T), (len(i), len(i))), False)[1]; return i, g
dens = 1 / (np.sqrt(hay.sum()) and 1)
V, F = q['V'].astype(float), q['F']; area = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1).sum() / 2; cab = h > .44; tex = area / len(p); print('puntos', len(p), 'cada uno de', round(np.sqrt(tex) * 1000, 2), 'milesimas')

# 1. El pañuelo: rojo liso y lunares redondos
pan = (h > .974 - (y + .176) * .844 + .004) & (h > .60) & (B < G + 25); rojo = pan & (G < 62) & (B < 62) & (R > 172); crema = pan & (G > 168) & (B > 120); i, g = grupos(crema); cen = []
for k, m in zip(*np.unique(g, return_counts=True)):
    s = i[g == k]; e = p[s]
    if m * tex * .6 < .00035 or np.ptp(e, 0).max() > .075: continue
    cen.append((m, p[s].mean(0), np.sqrt(m * tex * .6 / np.pi)))
cen.sort(key=lambda a: -a[0]); print('lunares', len(cen)); buenos = []
for m, ce, r in cen:
    junto = any(np.linalg.norm(ce - b) < .062 for b, _ in buenos); print('  ', ce.round(3), 'radio', r.round(4), '(repetido)' if junto else '')
    if not junto: buenos.append((ce, r))
if 'mira' not in sys.argv:
    limpio = rojo & ~binary_dilation(np.zeros(1, bool))[0]; malo = pan & ~rojo & (B > 62) & (G - B < 42) & (R > G - 4) & (R > 110); rellena(malo, rojo, 24); rm = .0205
    ba = pan & (R > 95); q3 = gaussian_filter(np.zeros(1), 1); bl = np.array([238, 222, 196], np.float32)
    for ce, r in buenos: d = np.linalg.norm(p - ce, axis=1); t = np.clip((rm - d) / .0022 + .5, 0, 1) * pan; c = c * (1 - t[:, None]) + (bl * (1 - .10 * np.clip(d / rm, 0, 1) ** 3)[:, None]) * t[:, None]

# 2. Las puntas del nudo: sus garabatos blancos, lunares pequeños
nu = (peso('nudo') > .12) & (R > G - 5); bl_ = nu & (c0.min(1) > 105); i, g = grupos(bl_, .004); cn = [(m, p[i[g == k]].mean(0)) for k, m in zip(*np.unique(g, return_counts=True)) if m * tex * .6 > .00002]; cn.sort(key=lambda a: -a[0]); print('garabatos', len(cn), [np.round(a[1], 3).tolist() for a in cn[:8]])
rj = nu & (c0[:, 0] > 90) & (c0[:, 1] < 60); gris = nu & ~rj & (c0.min(1) > 62); rellena(gris, rj, 16); pues = []
for m, ce in cn:
    if any(np.linalg.norm(ce - b) < .040 for b in pues): continue
    pues.append(ce); d = np.linalg.norm(p - ce, axis=1); t = np.clip((.0125 - d) / .0020 + .5, 0, 1) * nu; c = c * (1 - t[:, None]) + np.array([232, 214, 188], np.float32) * t[:, None]

# 3. Las rayas blancas de la cola y de las alas
im = np.zeros((L, L), np.float32); dd, (a, b) = dt(~hay, return_indices=True); mi = A.min(2)[a, b]; top = white_tophat(mi, size=(15, 15)); ry = (top > 42) & (mi > 78) & hay; ry = binary_dilation(ry, iterations=2)[yy, xx]; cola = (peso('cola1') + peso('cola2') + peso('cola3')) > .5; ala = sum(peso(f'ala{k}.{s}') for k in (1, 2, 3) for s in 'LR') > .6
ra = ry & (cola | (ala & (h < .15))); rellena(ra, (cola | ala) & ~ry, 10, .05); print('rayas: %.2f %% de la cola' % ((ra & cola).sum() / cola.sum() * 100))

# 4. El pico de abajo, todo del mismo color. Se sabe qué es pico por el brillo: la piel y las plumas son mates
orm = np.asarray(Image.open('h/t_orm.png').convert('RGB'))[..., 1].repeat(2, 0).repeat(2, 1)[yy, xx].astype(np.float32); pw = peso('pico') + peso('lengua'); cerca_ = (pw > .12) & (h > .452) & (h < .66) & (y < -.135); pi = cerca_ & (orm < 150); print('brillo en el pico', np.percentile(orm[(pw > .95) & (y < -.2)], [5, 50, 95]), 'en la garganta', np.percentile(orm[(h > .38) & (h < .44) & (y < -.15)], [5, 50, 95]), 'en la mejilla', np.percentile(orm[(h > .55) & (h < .62) & (np.abs(x) > .17) & (y < -.05)], [5, 50, 95]))
rg, gb = c0[:, 0] - c0[:, 1], c0[:, 1] - c0[:, 2]; mar = (pw > .5) & (h > .462) & (y < -.150) & (c0[:, 0] < 125) & (c0[:, 1] < 62); ros = (pw > .03) & (h > .455) & (h < .64) & (y < -.125) & (c0[:, 0] > 95) & (rg > 24) & (rg < 118) & (gb < 80) & ~mar; jj = np.flatnonzero(ros & (gb >= 50)); ros[jj] = cKDTree(p[mar]).query(p[jj])[0] < .0062
i, g = grupos(mar | ros, .0062); gm = np.unique(g[mar[i]]); cla = np.zeros(len(p), bool); cla[i[np.isin(g, gm)]] = True; cla &= ros; cand = np.flatnonzero((pw > .02) & (h > .455) & (h < .64) & (y < -.120) & ~mar & ~cla); vec_ = cKDTree(p).query(p[cand], k=60)[1]
for _ in range(6): pi_ = mar | cla; cla[cand[pi_[vec_].mean(1) > .56]] = True
print('pico: mancha clara', cla.sum(), 'puntos'); rellena(cla, mar & (c0[:, 0] > 38), 40, .01)

# 4b. La lengua, más viva, y el fondo de la boca sin gris
zr = .533 + (y + .282) * .918; le = pes['lengua'][cer[1]].sum(1) >= 2; lu = c0.mean(1); c[le] = np.array([196, 66, 72], np.float32) * (.55 + .45 * np.clip(lu[le] / 62, 0, 1.3))[:, None]; np.savez('h/lengua.npz', p=p[le][::20]); gr = (y < -.09) & (h > .52) & (h < .67) & (np.abs(x) < .115) & (c0.max(1) - c0.min(1) < 22) & (c0.max(1) < 120) & ~le; c[gr] = np.stack([lu[gr] * .75 + 30, lu[gr] * .42, lu[gr] * .46], 1); print('lengua', le.sum(), 'gris', gr.sum())
# 6. El borde de los ojos: piel lisa y una raya oscura
ojos = np.load('h/ojos.npz')
for s_ in 'LR':
    ce, ra_, bo = ojos[s_ + '_c'], float(ojos[s_ + '_r']), ojos[s_ + '_borde']; dv = p - ce; di = np.linalg.norm(dv, axis=1); k = np.flatnonzero(di < ra_ * 1.55); u_ = dv[k] / di[k][:, None]; fino = np.concatenate([bo + (np.roll(bo, -1, 0) - bo) * t for t in np.linspace(0, 1, 12, endpoint=False)]); fino /= np.linalg.norm(fino, axis=1, keepdims=True); g_ = cKDTree(fino).query(u_)[0] * ra_; anillo = np.zeros(len(p), bool); anillo[k] = g_ < .0135; fuera = np.zeros(len(p), bool); fuera[k] = (g_ > .0135) & (g_ < .034);  cr_ = (c0[:, 1] > 172) & (c0[:, 0] > 212) & (c0[:, 1] - c0[:, 2] > 12); rellena(anillo, fuera & cr_, 30, .0); t = np.zeros(len(p)); t[k] = np.clip((.0042 - g_) / .0026, 0, 1) * np.clip((ra_ + .016 - di[k]) / .004, 0, 1); c = c * (1 - t[:, None]) + np.array([74, 26, 20], np.float32) * t[:, None]

# 5. La raya crema en la franja roja de entre el pico y el ojo
z5 = (np.abs(x) > .045) & (np.abs(x) < .15) & (y < -.13) & (y > -.32) & (h > .63) & (h < .90); cr = z5 & (c0[:, 1] > 120); i, g = grupos(cr, .0030); u, k = np.unique(g, return_counts=True); rj = z5 & (c0[:, 0] > 110) & (c0[:, 1] < 60)
for a_, m in zip(u, k):
    s = i[g == a_]; e = p[s]
    if 60 < m < 5200: print('  trozo crema', m, e.min(0).round(3), e.max(0).round(3))
np.savez('h/retoque.npz', i=i, g=g)
for a_, m in zip(u, k):
    s = i[g == a_]; e = p[s]; t = cKDTree(p[rj]).query(e[::5])[0]
    if m < 5200 and np.median(t) < .012: b_ = np.zeros(len(p), bool); b_[s] = True; rellena(b_ | (z5 & (cKDTree(e).query(p, distance_upper_bound=.0045)[0] < .0045) & ~rj), rj, 16)

O = A.copy(); O[yy, xx] = np.clip(c, 0, 255); O = O[a, b] if True else O; Image.fromarray((O + .5).clip(0, 255).astype(np.uint8)).save('h/loro.png'); cam = np.abs(c - c0).max(1) > 12; print('cambiado el %.1f %%' % (cam.mean() * 100))
r_ = np.asarray(Image.open('h/t_relieve.png').convert('RGB')).copy(); mask = np.zeros((L, L), bool); mask[yy, xx] = cam & pan; shutil.copy('h/t_orm.png', 'h/loro_orm.png'); Image.fromarray(r_).save('h/loro_relieve.png')
