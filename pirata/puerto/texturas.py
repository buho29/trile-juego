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

if toca('bandera') and os.path.exists(A + 'bandera.png'):                                   # la bandera, de arte/bandera.png (sobre un fondo gris liso): se le quita el fondo y se le endereza el borde de arriba, que va envuelto en el palo
    I = lee(A + 'bandera.png'); H, W = I.shape[:2]; yy, xx = np.mgrid[:H, :W].astype(np.float32); u, v = xx / W, yy / H
    borde = np.zeros((H, W), bool); borde[:14] = borde[-14:] = True; borde[:, :14] = borde[:, -14:] = True; B = np.stack([u, v, u * u, v * v, u * v, np.ones_like(u)], -1); F = np.stack([B @ np.linalg.lstsq(B[borde], I[borde][:, c], rcond=None)[0] for c in range(3)], -1)      # el fondo tiene un degradado: se calcula con los bordes
    hay = nd.binary_fill_holes(nd.binary_closing(nd.gaussian_filter(np.abs(I - F).max(-1), 1) > .07, iterations=3)); l, n = nd.label(hay); hay = nd.binary_erosion(l == np.argmax(nd.sum(hay, l, range(1, n + 1))) + 1, iterations=3)
    xs, ys = np.where(hay.any(0))[0], np.where(hay.any(1))[0]; x0, x1, y0, y1 = xs[0], xs[-1] + 1, ys[0], ys[-1] + 1; i = nd.distance_transform_edt(~hay, return_distances=False, return_indices=True); C = np.dstack([I[i[0], i[1]], hay.astype(np.float32)])
    lado = lambda y: (np.where(hay[y])[0][[0, -1]] if hay[y].any() else np.array([x0, x1])); k = np.arange(y0, y1); iz, de = (nd.gaussian_filter1d(np.array([lado(y)[q] for y in k], np.float32), 30, mode='nearest') for q in (0, 1)); iz[int(.72 * len(k)):], de[int(.72 * len(k)):] = iz[int(.72 * len(k))], de[int(.72 * len(k))]      # los lados, también derechos; por abajo mandan los jirones
    h, w = y1 - y0, int(np.median(de - iz)); Y, X = np.mgrid[:h, :w].astype(np.float32); SX = iz[:, None] + 2 + X / (w - 1) * (de - iz - 4)[:, None]; arriba = np.array([hay[:, int(c)].argmax() for c in np.linspace(iz[0] + 4, de[0] - 4, w)], np.float32); arriba = nd.gaussian_filter1d(arriba, 8, mode='nearest') - y0 + 3; baja = np.clip(1 - Y / (.34 * h), 0, 1); SY = y0 + Y + arriba[None] * baja * baja * (3 - 2 * baja)
    S = np.stack([nd.map_coordinates(C[..., c], [SY, SX], order=1, mode='nearest') for c in range(4)], -1); S[..., 3] = np.clip((nd.gaussian_filter(S[..., 3], .8) - .25) * 2, 0, 1); S[:4, :, 3] = 1
    S = Image.fromarray((np.clip(S, 0, 1) * 255).astype(np.uint8)); S.save(T + 'bandera.webp', quality=88, method=6); print('bandera.webp', S.size, 'proporción', round(w / h, 3), round(os.path.getsize(T + 'bandera.webp') / 1024), 'KB')

if toca('muro') and os.path.exists(A + 'muro.png'): piedras('muro.png', 'muro', 1024)
if toca('losas') and os.path.exists(A + 'losas.png'): piedras('losas.png', 'losas', 1024)
if toca('fachada') and os.path.exists(A + 'fachada.png'): I = lee(A + 'fachada.png'); guarda(np.asarray(Image.fromarray((I * 255).astype(np.uint8)).resize((1536, 768), Image.LANCZOS), np.float32) / 255, 'fachada.jpg', 86)

if toca('botellas'):                                  # todo lo que llevan las botellas del cajón, en una lámina: etiquetas, barro, cobre, corcho, lacre, lo de dentro... Cada cosa, en su sitio de SITIO, en botellas.py
    from PIL import ImageFont
    L = Image.new('RGB', (1024, 1024), (40, 28, 20)); pon = lambda I, x, y: L.paste(Image.fromarray((np.clip(I, 0, 1) * 255).astype(np.uint8)) if isinstance(I, np.ndarray) else I, (x, y)); letra = lambda n: ImageFont.truetype(D + '../../juego/ejemplo_web/arte/pirata/LilitaOne.ttf', n)
    def liso(c, w, h, grano=.04, k=2.): n = max(w, h); g = ruido(n, k)[:h, :w] * grano + ruido(n, .6)[:h, :w] * grano * .6; return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32) * (1 + g)[..., None]
    def papel(f, w, h):                               # una etiqueta generada, sin el fondo gris de alrededor
        I = Image.open(A + f).convert('RGB'); a = np.asarray(I, np.float32) / 255; fondo = np.median(np.concatenate([a[:12].reshape(-1, 3), a[-12:].reshape(-1, 3)]), 0); hay = nd.binary_opening(np.abs(a - fondo).max(-1) > .10, iterations=4); ys, xs = np.where(hay); q = 10; return I.crop((xs.min() + q, ys.min() + q, xs.max() - q, ys.max() - q)).resize((w, h), Image.LANCZOS)
    pon(papel('etiqueta_ron.png', 400, 320), 0, 0); pon(papel('etiqueta_absenta.png', 400, 320), 400, 0)
    S = Image.new('RGB', (640 * 2, 160 * 2), '#f3e9d2'); d = ImageDraw.Draw(S); d.rectangle((0, 24, 1280, 296), fill='#22305f'); cx = 470; d.ellipse((cx - 92, 68, cx + 92, 252), fill='#ffe9a8'); d.ellipse((cx - 40, 52, cx + 128, 220), fill='#22305f')      # la del somnífero, como la del frasco que sirve (copas.js)
    for t, x, y, n in (('Z', 610, 70, 150), ('z', 715, 50, 124), ('z', 795, 34, 96)): d.text((x, y), t, font=letra(n), fill='#ffe9a8')
    pon(S.resize((640, 160), Image.LANCZOS), 0, 320)
    w, h = 384, 320; yy, xx = np.mgrid[:h, :w].astype(np.float32); u = xx / w * 2 * np.pi; cae = 112 + 16 * np.sin(u * 3 + .6) + 12 * np.sin(u * 7 + 2) + 7 * np.sin(u * 13); k = np.clip((cae - yy) / 2.5, 0, 1)[..., None]      # la garrafa: barro claro, bañado en marrón por arriba
    B = liso('#d9b98a', w, h, .05) * (1 - k) + liso('#5a2c12', w, h, .05) * k; B *= (1 + .55 * np.exp(-((yy - cae + 6) / 4) ** 2))[..., None]; X = Image.new('L', (w * 2, h * 2), 0); d = ImageDraw.Draw(X); f = letra(132); q = d.textlength('XXX', font=f); d.text((w - q / 2, 290), 'XXX', font=f, fill=255); X = np.asarray(X.resize((w, h), Image.LANCZOS), np.float32)[..., None] / 255 * .92; pon(B * (1 - X) + np.array([.10, .05, .03]) * X, 640, 320)
    w, h = 320, 160; M = np.zeros((h, w), np.float32); yy, xx = np.mgrid[:h, :w].astype(np.float32); v = 1 - yy / h; C = liso('#8a35c8', w, h, .03) * (.62 + .62 * (1 - v))[..., None]      # el sombrero de las setas: morado con lunares, estirados cerca de la punta para que salgan redondos
    for a, b, r in ((.08, .34, 12), (.30, .40, 14), (.55, .33, 11), (.80, .40, 13), (.18, .62, 11), (.43, .66, 12), (.68, .61, 10), (.92, .66, 11)):
        for o in (-1, 0, 1): M = np.maximum(M, np.clip((1 - np.hypot((xx / w - a - o) * w / (r * 1.0 / math.sin(.15 + (1 - b) * 1.6)), (v - b) * h / r)) * 6, 0, 1))
    pon(C * (1 - M[..., None]) + np.array([1, .94, .82]) * M[..., None], 0, 480)
    g = np.zeros((h, w), np.float32); c = az.random((150, 2)) * (w, h); dist = np.min([np.hypot(xx - x - o, yy - y) for x, y in c for o in (0,)], 0); pon(liso('#c56a34', w, h, .03, 9) * (.93 + .12 * np.clip(dist / 11, 0, 1))[..., None], 320, 480)      # cobre batido a martillo
    co = liso('#c69a63', 112, 112, .07); po = nd.gaussian_filter((az.random((112, 112)) > .985).astype(np.float32), 1.1); pon(co * (1 - np.clip(po * 2.2, 0, .28))[..., None], 800, 0); pon(liso('#9c1a14', 112, 112, .05, 5), 912, 0); pon(liso('#2f5a1c', 112, 96, .05, 5), 912, 224); pon(liso('#efe0c4', 112, 96, .02), 800, 224)
    yy, xx = np.mgrid[:112, :112].astype(np.float32); pon(liso('#b8894e', 112, 112, .06) * (.62 + .42 * np.abs(np.sin((xx * 1.0 + yy * .6) / 112 * np.pi * 7)))[..., None], 800, 112); pon(liso('#6b3a1c', 112, 112, .04) * (.86 + .2 * np.sin(yy / 5 + ruido(112, 6) * 1.2))[..., None], 912, 112)
    for x, a, b in ((0, '#200902', '#8a420a'), (64, '#2f6a0a', '#8fc045')):      # el ron y la absenta: más oscuros por el fondo
        t = np.linspace(1, 0, 384)[:, None, None] ** 1.3; c = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32); pon(np.repeat(c(a) * (1 - t) + c(b) * t, 64, 1), x, 640)
    for x, c in ((128, '#ff5fa2'), (224, '#35c9c0'), (320, '#ffc53d'), (416, '#2f6be0'), (512, '#f6f1e4')):      # las pastillas, con su carita, y los dos colores de las cápsulas
        I = Image.fromarray((np.clip(liso(c, 96, 96, .012), 0, 1) * 255).astype(np.uint8)).resize((384, 384))
        if x < 400: d = ImageDraw.Draw(I); o = tuple(int(v * .55) for v in I.getpixel((5, 5))); d.ellipse((130, 110, 162, 166), fill=o); d.ellipse((222, 110, 254, 166), fill=o); d.arc((104, 110, 280, 286), 25, 155, fill=o, width=20)
        pon(I.resize((96, 96), Image.LANCZOS), x, 640)
    L.save(T + 'botellas.jpg', quality=90); print('botellas.jpg', round(os.path.getsize(T + 'botellas.jpg') / 1024), 'KB')

if toca('farol'):                                     # lo que se ve por los cristales de un farol encendido: la llama y su resplandor
    w, h = 256, 384; yy, xx = np.mgrid[:h, :w].astype(np.float32); x = (xx - w / 2) / (w / 2); y = (yy - h * .60) / (h / 2)
    lejos = np.hypot(x * .95, y * .80); I = np.array([.96, .36, .05], np.float32) * (1 - .52 * np.clip(lejos, 0, 1.3) ** 1.4)[..., None]; I += np.array([.34, .36, .10], np.float32) * np.exp(-(lejos / .55) ** 2)[..., None]
    t = (yy - h * .36) / (h * .33); an = .30 * np.clip(np.sin(np.clip(t, 0, 1) ** .62 * np.pi), 0, 1) ** .9; ll = np.clip((an - np.abs(x)) / .07, 0, 1) * ((t > 0) & (t < 1)); ll = nd.gaussian_filter(ll, 3.); I = I * (1 - ll[..., None]) + np.array([1, .80, .36], np.float32) * ll[..., None]; nu = nd.gaussian_filter(np.clip((an * .55 - np.abs(x)) / .06, 0, 1) * (t > .3) * (t < .97), 4); I += np.array([.15, .25, .42], np.float32) * nu[..., None]
    guarda(I * (1 + ruido(h, 9)[:, :w] * .03)[..., None], 'farol_luz.jpg', 90)