# Prepara las texturas de la terraza (texturas/). Con el Python de ComfyUI: python texturas.py [cuáles...]   Las que salen de una imagen generada la leen de arte/
import sys, os, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
D = os.path.dirname(os.path.abspath(__file__)) + '/'; T = D + 'texturas/'; A = D + 'arte/'; os.makedirs(T, exist_ok=True); cual = sys.argv[1:]; toca = lambda n: not cual or n in cual
lee = lambda f: np.asarray(Image.open(f).convert('RGB'), np.float32) / 255; az = np.random.default_rng(5)
def guarda(I, f, q=88): Image.fromarray((np.clip(I, 0, 1) * 255 + .5).astype(np.uint8)).save(T + f, quality=q); print(f, I.shape[1], 'x', I.shape[0], round(os.path.getsize(T + f) / 1024), 'KB')
gris = lambda I: I @ np.array([.3, .59, .11], np.float32)
def relieve(h, fuerza, gira=True):                    # de alturas (en píxeles) a mapa de normales, y hacia arriba en la imagen. gira: la textura se repite
    m = 'wrap' if gira else 'nearest'; dx = nd.sobel(h, 1, mode=m) / 8 * fuerza; dy = nd.sobel(h, 0, mode=m) / 8 * fuerza; n = np.stack([-dx, dy, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5
def ruido(n, k, m=None):                              # manchas que se repiten sin corte
    r = az.standard_normal((m or n, n)).astype(np.float32); r = nd.gaussian_filter(r, k, mode='wrap'); return (r - r.mean()) / r.std()
def sin_corte(I, p=.26):                              # la hace repetible: pega un borde con el otro por donde menos se nota (suele ser por las juntas)
    for _ in range(2):
        n = I.shape[1]; k = int(n * p); a, b = I[:, n - k:], I[:, :k]; e = nd.gaussian_filter(((a - b) ** 2).sum(-1), 1.2) + .002; c = e.copy()
        for y in range(1, len(c)): q = np.pad(c[y - 1], 1, constant_values=1e9); c[y] += np.minimum(np.minimum(q[:-2], q[1:-1]), q[2:])
        x = int(c[-1].argmin()); w = np.zeros(c.shape, np.float32)
        for y in range(len(c) - 1, -1, -1):
            w[y, x:] = 1
            if y: l = max(x - 1, 0); x = l + int(c[y - 1, l:x + 2].argmin())
        w = nd.gaussian_filter(w, (0, 1.6))[..., None]; I = np.concatenate([a * (1 - w) + b * w, I[:, k:n - k]], 1).transpose(1, 0, 2)
    return I
def pareja(I, k=90, cuanto=.75): m = np.stack([nd.gaussian_filter(I[..., c], k, mode='nearest') for c in range(3)], -1); return np.clip(I * ((m.mean((0, 1)) / m) ** cuanto), 0, 1)      # quita las zonas más claras o más oscuras
def piedras(f, sale, lado, tinte=(1, 1, 1), fuerza=5.):
    I = pareja(lee(A + f)); I = sin_corte(I); I = np.asarray(Image.fromarray((I * 255).astype(np.uint8)).resize((lado, lado), Image.LANCZOS), np.float32) / 255; g = gris(I); junta = np.clip((nd.gaussian_filter(g, 1.) - np.percentile(g, 4)) / (np.percentile(g, 40) - np.percentile(g, 4)), 0, 1); h = nd.gaussian_filter(junta, 5, mode='wrap') * 3.2 + nd.gaussian_filter(junta, 1.4, mode='wrap') * 1.4 + (nd.gaussian_filter(g, .8, mode='wrap') - nd.gaussian_filter(g, 14, mode='wrap')) * 3.5
    guarda(I * np.array(tinte, np.float32), sale + '.jpg'); guarda(relieve(h, fuerza), sale + '_relieve.jpg', 86)

if toca('tablero'):                                   # el tablero de la mesa: la foto de sus tablas, y las juntas en relieve
    B = Image.open(D + 'vetas.png').convert('RGB'); I = np.asarray(B.resize((2048, 1142), Image.LANCZOS), np.float32) / 255; g = gris(I); h = np.ones_like(g); n, m = g.shape; L = nd.gaussian_filter(g, .8)
    fila = L[:, int(.2 * m):int(.8 * m)].mean(1); S = nd.median_filter(fila, 61); ys = [y for y in range(8, n - 8) if fila[y] < S[y] * .84 and fila[y] == fila[y - 8:y + 9].min()]; col = L[int(.1 * n):int(.9 * n)].mean(0); S = nd.median_filter(col, 81); xs = [x for x in list(range(150, 420)) + list(range(m - 420, m - 150)) if col[x] < S[x] * .86 and col[x] == col[x - 12:x + 13].min()]
    a, b = (min(xs), max(xs)) if len(xs) > 1 else (int(.108 * m), int(.892 * m)); print('juntas', ys, xs); yy, xx = np.mgrid[:n, :m]
    for y in ys: h -= np.exp(-((yy - y) / 3.2) ** 2) * ((xx > a) & (xx < b))
    for x in (a, b): h -= np.exp(-((xx - x) / 3.2) ** 2)
    guarda(I, 'tablero.jpg', 86); guarda(relieve(np.clip(h, 0, 1) * 5 + (nd.gaussian_filter(g, .7) - nd.gaussian_filter(g, 9)) * 9, 2.2, False), 'tablero_relieve.jpg', 84)

if toca('piedra'):                                    # piedra lisa, para la barandilla y la columna
    n = 512; g = ruido(n, 26) * .035 + ruido(n, 7) * .022 + ruido(n, 1.6) * .020 + ruido(n, .6) * .012; c = np.array([.74, .635, .515], np.float32) * (1 + g)[..., None]; poros = nd.gaussian_filter((az.random((n, n)) > .9985).astype(np.float32), 1.3, mode='wrap'); c *= (1 - np.clip(poros * 3.5, 0, .28))[..., None]; c[..., 2] *= 1 - ruido(n, 40) * .03; guarda(c, 'piedra.jpg', 88)

if toca('bandera'):                                   # tela roja con dos huesos cruzados y el bajo roto
    W, H, k = 512, 690, 3; M = Image.new('L', (W * k, H * k), 0); d = ImageDraw.Draw(M)
    def hueso(a, b, g):
        ax, ay, bx, by = [v * k for v in (*a, *b)]; g *= k; d.line([(ax, ay), (bx, by)], fill=255, width=int(g)); t = math.atan2(by - ay, bx - ax)
        for x, y, s in ((ax, ay, -1), (bx, by, 1)):
            for l in (-1, 1): cx, cy = x + math.cos(t) * s * g * .25 + math.cos(t + PI2) * l * g * .52, y + math.sin(t) * s * g * .25 + math.sin(t + PI2) * l * g * .52; r = g * .62; d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    PI2 = math.pi / 2; hueso((138, 215), (374, 395), 40); hueso((374, 215), (138, 395), 40); M = np.asarray(M.resize((W, H), Image.LANCZOS), np.float32) / 255
    yy, xx = np.mgrid[:H, :W].astype(np.float32); pl = .5 + .5 * np.sin(xx / W * 21 + yy / H * 2.2 + .6 * np.sin(yy / 90)); C = np.array([.60, .062, .055], np.float32) * (.70 + .42 * pl[..., None]) * (1 + ruido(W, 1.1, H) * .035)[..., None]; hu = np.array([.89, .80, .62], np.float32) * (.80 + .26 * pl[..., None]) * (1 + ruido(W, 5, H) * .03)[..., None]; C = C * (1 - M[..., None]) + hu * M[..., None]; C *= (1 - .25 * nd.gaussian_filter(M, 6) * (1 - M))[..., None]
    x = np.arange(W); bajo = H - 26 - np.abs(((x / 58.) % 2) - 1) * 88 - np.abs(((x / 23. + .4) % 2) - 1) * 26 - ruido(W, 5, 1)[0] * 5; a = np.clip(bajo[None] - yy, 0, 1); a *= np.clip(xx - 3, 0, 1) * np.clip(W - 4 - xx, 0, 1); C *= (.72 + .28 * np.clip((bajo[None] - yy) / 9, 0, 1))[..., None]; Image.fromarray((np.clip(np.dstack([C, a]), 0, 1) * 255).astype(np.uint8)).save(T + 'bandera.png', optimize=True); print('bandera.png')

if toca('muro') and os.path.exists(A + 'muro.png'): piedras('muro.png', 'muro', 1024)
if toca('losas') and os.path.exists(A + 'losas.png'): piedras('losas.png', 'losas', 1024)
if toca('fachada') and os.path.exists(A + 'fachada.png'): I = lee(A + 'fachada.png'); guarda(np.asarray(Image.fromarray((I * 255).astype(np.uint8)).resize((1536, 768), Image.LANCZOS), np.float32) / 255, 'fachada.jpg', 86)
