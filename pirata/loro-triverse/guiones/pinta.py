# pinta.py entrada salida lado : pinta la malla ligera con el original. Manda lo que se ve desde fuera (el rayo); donde el rayo da en otra pieza, la cara más cercana que mire al mismo lado
import sys, time, numpy as np; from PIL import Image; from concurrent.futures import ThreadPoolExecutor
from scipy.ndimage import distance_transform_edt as dt
sys.path.insert(0, 'pirata/calculo'); sys.dont_write_bytecode = True
from detalle import Fuente, toma
ent, sal, L = sys.argv[1], sys.argv[2], int(sys.argv[3]); t0 = time.time(); import os; C0 = os.environ.get('CARPETA', ''); dice = lambda *a: print(f'{time.time() - t0:5.1f} s', *a, flush=True)
ca = lambda n: np.load(C0 + f'p_{n}.npy', mmap_mode='r'); hay = np.load(C0 + 'p_P_hay.npy'); da = np.load(C0 + 'p_pos_hay.npy') & hay; k = np.flatnonzero(hay); saca = lambda n: np.asarray(ca(n).reshape(-1, 3)[k], np.float32)
with ThreadPoolExecutor(8) as ex: P, N, T, H, C, M, B = ex.map(saca, ('P', 'N', 'T', 'pos', 'color', 'nor', 'varios'))
uni = lambda v: v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9); N, M = uni(N), uni(M); hit = da.ravel()[k]; d = np.where(hit, np.linalg.norm(H - P, axis=1), 9.); rug = B[:, 0].copy(); atras = B[:, 1] > .5; dice(len(k), 'puntos; sin rayo %.2f %%, por detras %.2f %%, a mas de 3 milesimas %.1f %%' % ((~hit).mean() * 100, atras.mean() * 100, (d > .003).mean() * 100))
z = np.load('h/alta.npz' if C0 else 'original.npz'); fu = Fuente(z['V'], z['F'], z['N'].astype(float), peso=.02); dice('original listo')
duda = np.flatnonzero(~hit | atras | (d > .003) | ((M * N).sum(1) < .2)); trozos = np.array_split(duda, max(1, len(duda) // 120000)); R = [fu.busca(P[q].astype(float), N[q].astype(float), k=12) for q in trozos]; I, W, E = (np.concatenate(x) for x in zip(*R)); dice(len(duda), 'dudosos mirados')
enc = ((H - P) * N).sum(1) > 0; n2 = fu.normal(I, W); mal = ~hit[duda] | atras[duda] | (enc[duda] & (d[duda] > 1.6 * E + .0015)) | (enc[duda] & ((M[duda] * N[duda]).sum(1) < .0) & ((n2 * N[duda]).sum(1) > .3) & (E < d[duda] + .002)); q = duda[mal]; I, W = I[mal], W[mal]; dice('se cambian %.2f %%' % (len(q) / len(k) * 100))
uv = (z['U'][z['F'][I]] * W[..., None]).sum(1).astype(np.float32); alb = np.asarray(Image.open('tex0.webp').convert('RGB')); mr = np.asarray(Image.open('tex1.webp').convert('RGB')); lin = lambda s: np.where(s <= .04045, s / 12.92, ((s + .055) / 1.055) ** 2.4)
C[q] = lin(toma(alb, uv) / 255); rug[q] = toma(mr, uv)[:, 1] / 255; M[q] = n2[mal]
Bt = np.cross(N, T); T = uni(T); Bt = uni(Bt); v = np.stack([(M * T).sum(1), (M * Bt).sum(1), (M * N).sum(1)], 1); print('      relieve: miran hacia dentro %.2f %%' % ((v[:, 2] < .05).mean() * 100)); v[:, 2] = np.maximum(v[:, 2], .12); v = uni(v); dice('relieve')
S = hay.shape[0]; f = S // L; i = (k // S) // f * L + (k % S) // f; w = np.bincount(i, minlength=L * L).astype(np.float32); junta = lambda A: np.stack([np.bincount(i, A[:, c], L * L) for c in range(A.shape[1])], 1).astype(np.float32) / np.maximum(w, 1)[:, None]
m = (w > 0).reshape(L, L); far, (a, b) = dt(~m, return_indices=True); alarga = lambda A: A.reshape(L, L, -1)[a, b][::-1]; far = far[::-1]
c = np.clip(alarga(junta(C)), 0, 1); c = np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055); r = alarga(junta(v)); r /= np.maximum(np.linalg.norm(r, axis=2, keepdims=True), 1e-6); r[far > 24] = (0, 0, 1); g = alarga(junta(rug[:, None])); im = lambda A: Image.fromarray((np.clip(A, 0, 1) * 255 + .5).astype(np.uint8))
im(c).save(sal + '.png'); im(r * .5 + .5).save(sal + '_relieve.png'); g2 = im(g[..., 0]).resize((L // 2, L // 2), Image.BOX); Image.merge('RGB', (Image.new('L', g2.size, 255), g2, Image.new('L', g2.size, 0))).save(sal + '_orm.png'); dice('guardado')
