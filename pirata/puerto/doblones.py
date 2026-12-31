# Dibuja los doblones de la mesa: su color (monedas.webp) y su relieve (monedas_relieve.webp), en juego/ejemplo_web/arte/pirata/. Los de los botones y el marcador los pone letreros.py.
# Todo sale de un mapa de alturas dibujado con números: el borde, las perlas y la figura (ancla, cruz o calavera).
#   doblones.py      con un Python que tenga numpy, scipy y Pillow
import os, math
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, distance_transform_edt
SAL = os.path.normpath(os.path.dirname(os.path.abspath(__file__)) + '/../../juego/ejemplo_web/arte/pirata') + '/'; os.makedirs(SAL, exist_ok=True)
N = 1024; M = 1.03; az = np.random.default_rng(5)       # lado del mapa; el radio de la moneda es 1 y la imagen llega a M
y, x = np.mgrid[0:N, 0:N]; X = ((x + .5) / N * 2 - 1) * M; Y = -((y + .5) / N * 2 - 1) * M; RA = np.hypot(X, Y); TE = np.arctan2(Y, X)
suave = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))

# ---------- Las figuras: blanco sobre negro, en un cuadro de -1 a 1 ----------
def dibuja(f):
    im = Image.new('L', (N * 2, N * 2)); d = ImageDraw.Draw(im); k = N / M; p = lambda q: (N + q[0] * k, N - q[1] * k)
    class L:
        def disco(s, a, b, r, c=255, ry=None): ry = ry or r; u = p((a, b)); d.ellipse((u[0] - r * k, u[1] - ry * k, u[0] + r * k, u[1] + ry * k), fill=c)
        def forma(s, P, c=255): d.polygon([p(q) for q in P], fill=c)
        def raya(s, a, b, g, c=255): d.line([p(a), p(b)], fill=c, width=int(g * k)); s.disco(*a, g / 2, c); s.disco(*b, g / 2, c)
        def arco(s, a, b, r, g, t0, t1, c=255): P = [(a + r * math.cos(t), b + r * math.sin(t)) for t in np.linspace(t0, t1, 60)]; [s.raya(u, v, g, c) for u, v in zip(P, P[1:])]
    f(L()); return np.asarray(im.resize((N, N), Image.LANCZOS), np.float32) / 255
def calavera(l):
    for s in (-1, 1):                                 # las tibias, cruzadas por detrás
        a, b = (-.56 * s, -.44), (.56 * s, .30); l.raya(a, b, .115); u = np.array(b) - a; u = u / np.hypot(*u); n = np.array((-u[1], u[0]))
        for e, k in ((a, -1), (b, 1)):
            for q in (-1, 1): l.disco(*(np.array(e) + u * k * .035 + n * q * .068), .078)
    l.disco(0, .15, .43, 0, .41); l.forma([(-.29, -.05), (.29, -.05), (.25, -.44), (-.25, -.44)], 0); l.disco(0, .16, .385, ry=.37); l.forma([(-.25, -.02), (.25, -.02), (.205, -.38), (-.205, -.38)]); l.disco(-.23, -.03, .12); l.disco(.23, -.03, .12)
    for s in (-1, 1): l.disco(.158 * s, .10, .115, 0, .105)
    l.forma([(0, -.015), (.052, -.125), (-.052, -.125)], 0)
    for q in (-.105, 0, .105): l.raya((q, -.235), (q, -.40), .026, 0)
def cruz(l):
    for a in range(4):
        c, s = math.cos(a * PI2), math.sin(a * PI2); g = lambda u, v: (u * c - v * s, u * s + v * c)
        l.forma([g(-.02, -.062), g(.56, -.062), g(.56, .062), g(-.02, .062)]); l.forma([g(.50, -.21), g(.615, -.21), g(.615, .21), g(.50, .21)]); q = g(.31, .31); l.forma([(q[0] - .105, q[1] - .032), (q[0] + .105, q[1] - .032), (q[0] + .105, q[1] + .032), (q[0] - .105, q[1] + .032)]); l.forma([(q[0] - .032, q[1] - .105), (q[0] + .032, q[1] - .105), (q[0] + .032, q[1] + .105), (q[0] - .032, q[1] + .105)])
PI2 = math.pi / 2
def ancla(l):
    l.arco(0, .50, .105, .065, 0, 6.3); l.raya((0, .38), (0, -.52), .12); l.raya((-.27, .24), (.27, .24), .095); l.arco(0, -.08, .46, .115, math.pi * 1.10, math.pi * 1.90)
    for s in (-1, 1): l.forma([(s * .31, -.17), (s * .56, -.27), (s * .52, .06)])

# ---------- La moneda: borde alto, perlas y la figura, abombada ----------
def alturas(fig=None, perlas=40, hondo=1.):
    h = .055 * suave((RA - .835) / .035) * suave((1.0 - RA) / .055)
    p = (2 * np.pi / perlas); a = (np.mod(TE, p) - p / 2) * .775; h = np.maximum(h, .040 * np.sqrt(np.clip(1 - (a ** 2 + (RA - .775) ** 2) / .033 ** 2, 0, 1)))
    if fig is not None: d = distance_transform_edt(fig > .5) / (N / 2 / M); h = np.maximum(h, hondo * .052 * np.sqrt(np.clip(d / .06, 0, 1)) * (RA < .73))
    h = gaussian_filter(h, 2.2); g = gaussian_filter(az.standard_normal((N, N)), 5); return h + .00035 * g / g.std() + .0016 * np.sin(RA * 9)      # algo gastada
def normal(h, f=1.): gy, gx = np.gradient(h, 2 * M / N); n = np.dstack([-gx * f, gy * f, np.ones_like(h)]); return n / np.linalg.norm(n, axis=2, keepdims=True)
def hueco(h, r=26, k=26): return np.clip(1 - k * np.clip(gaussian_filter(h, r) - h, 0, None), .25, 1)       # lo hondo, más oscuro
# De lo más hondo a lo más claro. El oro tira a naranja y la plata a crema porque el mar que reflejan los enfría
METAL = {'cobre': [(46, 17, 9), (128, 56, 27), (196, 103, 58), (238, 160, 108), (255, 226, 198)], 'plata': [(44, 40, 36), (112, 108, 102), (190, 184, 174), (226, 220, 210), (250, 246, 240)], 'oro': [(58, 20, 2), (156, 78, 8), (247, 150, 24), (255, 190, 60), (255, 224, 138)]}
def tinta(t, metal): t = np.clip(t, 0, 1); P = np.array(METAL[metal], np.float32); return np.dstack([np.interp(t, (0, .34, .60, .84, 1), P[:, c]) for c in range(3)])
FIG = {'calavera': dibuja(calavera), 'cruz': dibuja(cruz), 'ancla': dibuja(ancla)}
if __name__ == '__main__':
    # Una fila por valor, de menos (abajo) a más: el dibujo de la cara, a la izquierda; el canto, estriado, a la derecha
    TIPOS = [('cobre', 'ancla'), ('plata', 'cruz'), ('oro', 'ancla'), ('oro', 'cruz'), ('oro', 'calavera'), ('oro', 'calavera')]; S = 256; A = np.zeros((S * len(TIPOS), S * 4, 3), np.uint8); B = np.zeros_like(A); achica = lambda q: np.asarray(Image.fromarray(q).resize((S, S), Image.LANCZOS))
    for i, (m, f) in enumerate(TIPOS):
        h = alturas(FIG[f], 36); fila = slice(S * (len(TIPOS) - 1 - i), S * (len(TIPOS) - i)); t = .68 * hueco(h, 22, 30) + 2.2 * np.clip(h - .03, 0, None); C = tinta(t, m); C[RA > 1.0] = tinta(np.full((1, 1), .62), m)[0, 0]; A[fila, :S] = achica(np.clip(C, 0, 255).astype(np.uint8)); B[fila, :S] = achica(((normal(h, 1.5) * .5 + .5) * 255).astype(np.uint8))
        u = np.arange(S * 3) / (S * 3) * 2 * np.pi * 64; A[fila, S:] = np.clip(tinta((.56 + .14 * np.sin(u))[None], m), 0, 255).astype(np.uint8); n = np.stack([-.55 * np.cos(u), 0 * u, np.ones_like(u)], 1); n /= np.linalg.norm(n, axis=1, keepdims=True); B[fila, S:] = ((n * .5 + .5) * 255).astype(np.uint8)[None]
    for C, f, q in ((A, 'monedas.webp', 90), (B, 'monedas_relieve.webp', 92)): Image.fromarray(C).save(SAL + f, quality=q, method=6); print(f, C.shape[1], C.shape[0], round(os.path.getsize(SAL + f) / 1024), 'KB')
