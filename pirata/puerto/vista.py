# La vista del puerto en 360° (juego/assets/puerto.jpg): junta la vista de frente con lo que sigue por los dos lados, y rellena lo demás con mar y cielo.
# Con el Python de ComfyUI: python vista.py [ancho]     Lee arte/placa.png, arte/derecha.png y arte/izquierda.png (las tres, de la misma cámara; las de los lados repiten 600 píxeles)
# y arte/lejos.png, la costa que se ve al girar hacia la derecha, de una cámara girada GIRO grados. Por la izquierda no hace falta: la tapa el muro.
#   vista.py lienzo             deja arte/lienzo.png: lo ya hecho, visto desde esa cámara, con lo que falta en gris. Es lo que se le da a FLUX.3 Klein para que lo continúe (arte/textos.json)
import sys, os, numpy as np
from PIL import Image
from scipy import ndimage as nd
D = os.path.dirname(os.path.abspath(__file__)) + '/'; LIENZO = sys.argv[1:] == ['lienzo']; W = 6144 if LIENZO else int(sys.argv[1]) if len(sys.argv) > 1 else 4096; H = W // 2; RAD = np.pi / 180
lee = lambda f: np.asarray(Image.open(D + 'arte/' + f).convert('RGB'), np.float32) / 255; P = lee('placa.png'); h, w = P.shape[:2]; SOLAPE = 600
# 1. Una sola imagen plana, muy ancha. Las de los lados se igualan de color en la parte que repiten y se funden ahí
def junta(A, B, k):                                   # B sigue a A por la derecha; las últimas k columnas de A son las primeras de B
    a, b = A[:, -k:], B[:, :k]; m = lambda I: np.stack([nd.gaussian_filter(I[..., c], (40, 60), mode='nearest') for c in range(3)], -1); g = np.clip(m(a) / np.maximum(m(b), .02), .75, 1.33); G = np.concatenate([g, np.repeat(g[:, -1:], B.shape[1] - k, 1)], 1); d = np.arange(B.shape[1] - k, dtype=np.float32) / 500; G[:, k:] = 1 + (G[:, k:] - 1) * np.exp(-d)[None, :, None]; B = np.clip(B * G, 0, 1)
    t = np.clip((np.arange(k, dtype=np.float32) - k * .30) / (k * .5), 0, 1); t = (t * t * (3 - 2 * t))[None, :, None]; return np.concatenate([A[:, :-k], a * (1 - t) + B[:, :k] * t, B[:, k:]], 1)
hay = lambda f: os.path.exists(D + 'arte/' + f); T = P; x0 = 0
if hay('derecha.png'):
    T = junta(T, lee('derecha.png'), SOLAPE)
if hay('izquierda.png'): I = lee('izquierda.png'); T = junta(T[:, ::-1], I[:, ::-1], SOLAPE)[:, ::-1]; x0 = w - SOLAPE
n = T.shape[1]; print('tira', T.shape[1], 'x', T.shape[0])
# 2. La cámara de la imagen: su horizonte y su campo de visión, los del juego
HOR = 110; f = 1500.; cab = np.arctan((h / 2 - HOR) / f); CX = x0 + w / 2; GIRA, SUBE = 5.0 * RAD, .6 * RAD      # la giro 5° para que el barco no caiga debajo de las fichas de apostar
yy, xx = np.mgrid[:H, :W].astype(np.float32); az = ((xx + .5) / W - .5) * 2 * np.pi + GIRA; el = (.5 - (yy + .5) / H) * np.pi - SUBE      # az: hacia la derecha; 0, detrás del pirata
dx, dy, dz = np.sin(az) * np.cos(el), np.sin(el), np.cos(az) * np.cos(el); c, s = np.cos(-cab), np.sin(-cab); zc = dz * c + dy * s; yc = dy * c - dz * s
with np.errstate(divide='ignore', invalid='ignore'): u, v = CX + f * dx / zc, h / 2 - f * yc / zc
vale = (zc > .05); u = np.where(vale, u, -1e4); v = np.where(vale, v, -1e4)
# 3. Mar y cielo para todo lo demás, con los colores de los bordes de la tira
B = 420 if n > w else 60; col = lambda x: np.stack([nd.gaussian_filter1d(T[:, max(x - B, 0):x + B].mean(1)[:, k], 5) for k in range(3)], -1); izq, der = T[:, 8:B].mean(1), T[:, -B:-8].mean(1)
e_fila = np.arctan((h / 2 - np.arange(h)) / f) - cab       # elevación de cada fila de la tira, en su centro
def de_lado(q, e): e = np.clip(e, e_fila[-1], e_fila[0]); return np.stack([np.interp(e, e_fila[::-1], nd.gaussian_filter1d(q[:, k], 7)[::-1]) for k in range(3)], -1).astype(np.float32)
mar = T[HOR + 6:HOR + 168, x0 + 430:x0 + 640]; mar_f = mar.mean(1); fila_e = e_fila[HOR + 6:HOR + 168]
def color_mar(e): e = np.clip(e, fila_e[-1], fila_e[0]); return np.stack([np.interp(e, fila_e[::-1], nd.gaussian_filter1d(mar_f[:, k], 5)[::-1]) for k in range(3)], -1).astype(np.float32)
cielo0 = np.array([.965, .79, .60], np.float32); N = lee('nubes.png').copy(); nh, nw = N.shape[:2]; hn = 322
for a, b, y in ((905, 1035, 222), (852, 892, 300)): q = np.linspace(0, 1, b - a, dtype=np.float32)[None, :, None]; N[y:, a:b] = N[y:, a - 14:a].mean(1, keepdims=True) * (1 - q) + N[y:, b:b + 14].mean(1, keepdims=True) * q      # fuera los mástiles
k = nw // 6; q = np.linspace(0, 1, k, dtype=np.float32)[None, :, None]; N = np.concatenate([N[:, nw - k:] * (1 - q) + N[:, :k] * q, N[:, k:nw - k]], 1); nw = N.shape[1]      # el cielo de nubes, cerrado en redondo
C = np.stack([nd.map_coordinates(N[..., q], [np.clip(hn - np.abs(el) / RAD * 5.4, 0, hn), ((az / (2 * np.pi) + .30) % 1) * (nw - 1)], order=1, mode='grid-wrap') for q in range(3)], -1); C = C + (np.array([.50, .60, .78], np.float32) - C) * (np.clip((el / RAD - 44) / 16, 0, 1) ** 1.)[..., None]
az2 = np.arctan2(np.sin(az), np.cos(az)); M = color_mar(np.minimum(el, 0)); hondo = np.clip((-el - 12 * RAD) / (40 * RAD), 0, 1)[..., None]; M = M * (1 - hondo * .35); rng = np.random.default_rng(2); r = rng.standard_normal((H, W)).astype(np.float32); ola = nd.gaussian_filter(r, (1.0 * W / 4096, 9 * W / 4096), mode='wrap'); ola /= ola.std(); ola2 = nd.gaussian_filter(r, (3 * W / 4096, 26 * W / 4096), mode='wrap'); ola2 /= ola2.std(); M = M * (1 + (.022 * ola + .016 * ola2)[..., None] * np.clip(-el / (7 * RAD), .15, 1)[..., None])
SOL = 58 * RAD; ds = np.abs(np.arctan2(np.sin(az2 - SOL), np.cos(az2 - SOL))); luz = np.exp(-(ds / (34 * RAD)) ** 2)[..., None]; C = C + luz * np.exp(-np.maximum(el, 0) / (16 * RAD))[..., None] * np.array([.16, .10, .02], np.float32); M = M + luz * np.exp(el / (15 * RAD))[..., None] * np.array([.34, .20, .04], np.float32) * np.clip(.75 + .35 * ola, 0, 2)[..., None]
E = np.where((el > 0)[..., None], C, M); k = np.clip(1 - np.abs(el) / (.5 * RAD), 0, 1)[..., None]; E = E * (1 - k * .5) + cielo0 * k * .5
# 4. Encima, la costa que se ve al girar hacia la derecha, y sobre ella, la tira
suave = lambda d, k: (lambda q: q * q * (3 - 2 * q))(np.clip(d / k, 0, 1))
GIRO, FL, HL, wl, hl = 64, 1000., 200, 1376, 768; cl = np.arctan((hl / 2 - HL) / FL)      # cuánto está girada su cámara, su campo de visión y en qué fila tiene el horizonte
toma = lambda I, v, u: np.stack([nd.map_coordinates(I[..., q], [np.clip(v, 0, I.shape[0] - 1), np.clip(u, 0, I.shape[1] - 1)], order=1) for q in range(3)], -1)
def pon(E, I, u, v, ok, izq, der, sombra):            # la pone fundida por los bordes; por debajo de donde acaba, se refleja: queda detrás de la barandilla
    h, w = I.shape[:2]; lados = suave(u - 2, izq) * suave(w - 3 - u, der) * ok; R = toma(np.stack([nd.gaussian_filter(I[..., q], 3) for q in range(3)], -1), np.clip(2 * (h - 1) - v, h * .55, h - 1), u)
    m = (lados * ((v > h - 3) & (el < 0)))[..., None]; E = E * (1 - m) + R * sombra * m; m = (lados * suave(v - 1, 60) * np.clip((h - 2 - v) / 3, 0, 1))[..., None]; return E * (1 - m) + toma(I, v, u) * m
if not LIENZO:
    I = lee('lejos.png'); a = az - GIRO * RAD; dx, dz = np.sin(a) * np.cos(el), np.cos(a) * np.cos(el); c, s = np.cos(-cl), np.sin(-cl); zc = dz * c + dy * s; yc = dy * c - dz * s; ok = zc > .05      # en qué punto de esa vista cae cada punto del 360°
    with np.errstate(divide='ignore', invalid='ignore'): ul, vl = np.where(ok, wl / 2 + FL * dx / zc, -1e4), np.where(ok, hl / 2 - FL * yc / zc, -1e4)
    # el mar de más allá empieza con el color que tiene la vista en su borde, y vuelve al suyo poco a poco
    j = np.flatnonzero((az[0] > (GIRO + 20) * RAD) & (az[0] < (GIRO + 31) * RAD)); q = np.flatnonzero((el[:, 0] < -.4 * RAD) & (el[:, 0] > -25 * RAD)); r = np.ones((H, 3), np.float32)
    r[q] = toma(I, vl[q][:, j], ul[q][:, j]).mean(1) / np.maximum(E[q][:, j].mean(1), .02); r[q[-1]:] = r[q[-40:]].mean(0); r[:q[0]] = r[q[:12]].mean(0); r = nd.gaussian_filter1d(r, 14 * W / 4096, axis=0); r[el[:, 0] > 0] = 1
    lejos = (1 - suave(az[0] - (GIRO + 34) * RAD, 95 * RAD)) * (az[0] > GIRO * RAD); E = pon(E * (1 + (r[:, None] - 1) * lejos[None, :, None]), I, ul, vl, ok, 230, 520, .95)
R = pon(E, T, u, v, vale, 260, 260, .8)
if LIENZO:
    Y, X = np.mgrid[:hl, :wl].astype(np.float32); x, y, z = (X - wl / 2) / FL, -(Y - hl / 2) / FL, np.ones_like(X); c, s = np.cos(cl), np.sin(cl); z, y = z * c + y * s, y * c - z * s
    a = np.arctan2(x, z) + GIRO * RAD; e = np.arctan2(y, np.hypot(x, z)); px = ((a - GIRA) / (2 * np.pi) + .5) * W - .5; py = (.5 - (e + SUBE) / np.pi) * H - .5
    dura = vale & (u > n / 2) & (u < n - 8) & (v > 2) & (v < h - 3) & (el < .004); Q = np.where(dura[..., None], toma(T, v, u), R)      # la tira, hasta su borde y sin fundir; el cielo ya está
    I = np.stack([nd.map_coordinates(Q[..., q], [py, px], order=1, mode='grid-wrap') for q in range(3)], -1); k = nd.map_coordinates((dura | (el > .004)).astype(np.float32), [py, px], order=1, mode='grid-wrap')[..., None] > .5
    Image.fromarray((np.clip(np.where(k, I, .5), 0, 1) * 255 + .5).astype(np.uint8)).save(D + 'arte/lienzo.png'); print('arte/lienzo.png'); sys.exit()
z = np.clip((-el / RAD - 40) / 12, 0, 1)[..., None]; R = R * (1 - z) + np.array([.50, .41, .32], np.float32) * z      # y más abajo, el color de las losas: solo sirve para los reflejos
R = np.stack([nd.gaussian_filter(R[..., q], .8 * W / 4096, mode=('nearest', 'wrap')) for q in range(3)], -1)      # un pelo desenfocada
S = os.path.normpath(D + '../../juego/assets/puerto.jpg'); Image.fromarray((np.clip(R, 0, 1) * 255 + .5).astype(np.uint8)).save(S, quality=84, subsampling=0); print(S, W, 'x', H, round(os.path.getsize(S) / 1024), 'KB')
