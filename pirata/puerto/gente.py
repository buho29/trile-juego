# Prepara la gente del puerto y la deja en juego/ejemplo_web/arte/pirata/: los retratos de quienes se acercan a chivarte dónde está la bola y, en una sola imagen,
# los mismos cuatro por detrás (espaldas.webp), que son los mirones que te tapan los vasos (estorbos.js)
#   gente.py [nombre...]      con un Python que tenga numpy, scipy y Pillow. Sin nombres, todo: paco juani rizos anselmo espaldas
# Los originales están en gente/, cada uno con su máscara. Los retratos los hizo Krea 2 en ComfyUI; las espaldas, FLUX.3 Klein a partir de ellos, y las máscaras, BiRefNet.
# Con qué texto se pidió cada uno, en gente/textos.json.
import sys, os
import numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion, distance_transform_edt, gaussian_filter, label, sum as suma
D = os.path.dirname(os.path.abspath(__file__)); FOTOS = D + '/gente/'; SAL = os.path.normpath(D + '/../../juego/ejemplo_web/arte/pirata') + '/'
ALTO = 640                                            # píxeles de alto de cada retrato

# El color, de 0 a 255, y cuánto tapa cada punto, de 0 a 1
def sin_fondo(nombre):
    C = np.asarray(Image.open(FOTOS + nombre + '.png').convert('RGB'), np.float32); m = np.asarray(Image.open(FOTOS + nombre + '_mascara.png').convert('L'), np.float32) / 255
    L, n = label(m > .3)                              # solo la figura: fuera las motas sueltas
    if n > 1: m = m * (L == 1 + np.argmax(suma(m > .3, L, range(1, n + 1))))
    m = np.clip((m - .12) / .8, 0, 1)
    # En el filo y en los pelos sueltos, el color sale de más adentro: si no, quedaría un hilo gris del fondo
    dentro = binary_erosion(m > .98, iterations=2, border_value=1); y, x = distance_transform_edt(~dentro, return_distances=False, return_indices=True)
    k = m[..., None] ** 3; return C * k + gaussian_filter(C[y, x], (1, 1, 0)) * (1 - k), m

def retrato(nombre):
    C, m = sin_fondo(nombre)
    ys, xs = np.where(m > .05); i = Image.fromarray(np.dstack([C, m * 255]).round().clip(0, 255).astype(np.uint8), 'RGBA').crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))
    i = i.resize((round(i.width * ALTO / i.height), ALTO), Image.LANCZOS); i.save(SAL + nombre + '.webp', quality=88, method=6); print(nombre, i.size, os.path.getsize(SAL + nombre + '.webp') // 1024, 'KB')

# Las espaldas, cada una en su cuarto de la imagen: la coronilla a la misma altura y la cabeza centrada, que es con lo que cuenta estorbos.js.
# Van desenfocadas, porque pasan muy cerca de la cámara. Se mezcla luz y no números de color, y el color sigue por fuera de la figura para que el filo no salga oscuro
CELDA, CORONILLA, DESENFOQUE = 512, 18, 2.4           # en píxeles
def espalda(nombre):
    C, m = sin_fondo(nombre + '_espalda'); e = C.shape[0] // CELDA
    baja = lambda q: q.reshape(CELDA, e, CELDA, e, -1).mean((1, 3))
    a, p = baja(m), baja((C / 255) ** 2.2 * m[..., None]); hay = a[..., 0] > .5
    alto = int(np.argmax(hay.any(1))); ancho = np.flatnonzero(hay[alto + 40:alto + 110].any(0)); dy, dx = CORONILLA - alto, round((CELDA - ancho[0] - ancho[-1] - 1) / 2)
    Y, X = np.arange(CELDA) - dy, np.arange(CELDA) - dx; mueve = lambda q: q[Y.clip(0, CELDA - 1)][:, X.clip(0, CELDA - 1)] * ((Y >= 0)[:, None, None] & ((X >= 0) & (X < CELDA))[None, :, None])      # por abajo sigue la ropa
    a, p = (gaussian_filter(mueve(q), (DESENFOQUE, DESENFOQUE, 0), mode='nearest') for q in (a, p))
    y, x = distance_transform_edt(a[..., 0] < .02, return_distances=False, return_indices=True); c = (p / np.maximum(a, 1e-4))[y, x].clip(0, 1) ** (1 / 2.2)
    return np.dstack([c, a]) * 255
def espaldas():
    p, j, r, a = map(espalda, ['paco', 'juani', 'rizos', 'anselmo']); i = Image.fromarray(np.vstack([np.hstack([p, j]), np.hstack([r, a])]).round().clip(0, 255).astype(np.uint8), 'RGBA')
    i.save(SAL + 'espaldas.webp', quality=86, method=6, exact=True); print('espaldas', i.size, os.path.getsize(SAL + 'espaldas.webp') // 1024, 'KB')

for n in sys.argv[1:] or ['paco', 'juani', 'rizos', 'anselmo', 'espaldas']: espaldas() if n == 'espaldas' else retrato(n)
