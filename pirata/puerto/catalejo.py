# Prepara lo que se ve en la repetición: el aro del catalejo y el loro que lo ha visto todo, mirando (loro-mira) y contándotelo (loro-cuenta). Los deja en juego/ejemplo_web/arte/pirata/
#   catalejo.py [nombre...]      con un Python que tenga numpy, scipy y Pillow. Sin nombres, los tres: aro mira cuenta
# Los originales están en catalejo/, cada uno con la máscara de su fondo. Los hizo Krea 2 en ComfyUI; el aro, ampliado después al doble con SeedVR2, y las máscaras, BiRefNet.
# Con qué texto se pidió cada uno, en catalejo/textos.json. Dónde va cada cosa en la pantalla lo dice juego/ejemplo_web/catalejo.js, con los números que escribe este guion.
import sys, os
import numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion, distance_transform_edt, gaussian_filter, label, sum as suma
D = os.path.dirname(os.path.abspath(__file__)); FOTOS = D + '/catalejo/'; SAL = os.path.normpath(D + '/../../juego/ejemplo_web/arte/pirata') + '/'
AIRE = 44                                             # lo que se deja alrededor del loro para su sombra, en píxeles

# El color, de 0 a 255, y cuánto tapa cada punto, de 0 a 1. En el filo, el color sale de más adentro: si no, quedaría un hilo gris del fondo
def sin_fondo(foto, mascara):
    C = np.asarray(Image.open(FOTOS + foto).convert('RGB'), np.float32); m = np.asarray(Image.open(FOTOS + mascara).convert('L'), np.float32) / 255
    L, n = label(m > .3)                              # fuera las motas sueltas
    if n > 1: m = m * (L == 1 + np.argmax(suma(m > .3, L, range(1, n + 1))))
    m = np.clip((m - .12) / .8, 0, 1)
    dentro = binary_erosion(m > .98, iterations=2, border_value=1); y, x = distance_transform_edt(~dentro, return_distances=False, return_indices=True)
    k = m[..., None] ** 3; return C * k + gaussian_filter(C[y, x], (1, 1, 0)) * (1 - k), m
def guarda(C, a, nombre, calidad):
    i = Image.fromarray(np.dstack([C, a * 255]).round().clip(0, 255).astype(np.uint8), 'RGBA'); i.save(SAL + nombre + '.webp', quality=calidad, method=6); print(nombre, i.size, os.path.getsize(SAL + nombre + '.webp') // 1024, 'KB')

# El aro, con el cristal abierto: RADIO es lo que mide el hueco. La imagen queda cuadrada y con el centro del cristal en medio, para poder girarla
RADIO, MITAD = 532, 860
def aro():
    C, m = sin_fondo('aro.jpg', 'aro_mascara.png'); h, w = m.shape; y, x = np.mgrid[0:h, 0:w] + .5 - h / 2
    m = m * np.clip((np.hypot(x, y) - RADIO) / 4, 0, 1); c = slice(h // 2 - MITAD, h // 2 + MITAD)
    guarda(C[c, c], m[c, c], 'aro', 84); print('  el hueco mide', round(RADIO / (2 * MITAD), 4), 'del ancho')

# El loro, con su sombra. Si llega hasta abajo, ahí no lleva margen: sigue por fuera de la pantalla
def loro(nombre):
    C, m = sin_fondo(f'loro_{nombre}.png', f'loro_{nombre}_mascara.png'); h, w = m.shape; corta = m[-1].max() > .5
    C = np.pad(C, ((AIRE, AIRE), (AIRE, AIRE), (0, 0)), mode='edge'); m = np.pad(m, ((AIRE, 0), (AIRE, AIRE))); m = np.pad(m, ((0, AIRE), (0, 0)), mode='edge' if corta else 'constant')
    s = gaussian_filter(np.pad(m, ((16, 0), (0, 0)))[:-16], 11) * .62 * (1 - m); a = m + s; C = (C * m[..., None] + np.array([6, 3, 2.]) * s[..., None]) / np.maximum(a, 1e-4)[..., None]
    ys, xs = np.where(a > .02); y0, y1, x0, x1 = ys.min(), h + AIRE if corta else ys.max() + 1, xs.min(), xs.max() + 1
    guarda(C[y0:y1, x0:x1], a[y0:y1, x0:x1], 'loro-' + nombre, 86); print('  en su original de', (w, h), 'va de', (int(x0) - AIRE, int(y0) - AIRE), 'a', (int(x1) - AIRE, int(y1) - AIRE))

for n in sys.argv[1:] or ['aro', 'mira', 'cuenta']: aro() if n == 'aro' else loro(n)
