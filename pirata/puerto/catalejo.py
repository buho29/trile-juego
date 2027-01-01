# Prepara el aro del catalejo por el que se ve la repetición. Lo deja en juego/ejemplo_web/arte/pirata/aro.webp
#   catalejo.py      con un Python que tenga numpy, scipy y Pillow
# El original está en catalejo/, con la máscara de su fondo. Lo hizo Krea 2 en ComfyUI; después se amplió al doble con SeedVR2, y la máscara es de BiRefNet. Con qué texto se pidió, en catalejo/textos.json.
# Cuánto ocupa en la pantalla lo dice juego/ejemplo_web/catalejo.js, con el número que escribe este guion. El loro que sale al lado está en loro/
import os
import numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion, distance_transform_edt, gaussian_filter, label, sum as suma
D = os.path.dirname(os.path.abspath(__file__)); FOTOS = D + '/catalejo/'; SAL = os.path.normpath(D + '/../../juego/ejemplo_web/arte/pirata') + '/'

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

# Con el cristal abierto: RADIO es lo que mide el hueco. La imagen queda cuadrada y con el centro del cristal en medio, para poder girarla
RADIO, MITAD = 532, 860
C, m = sin_fondo('aro.jpg', 'aro_mascara.png'); h, w = m.shape; y, x = np.mgrid[0:h, 0:w] + .5 - h / 2
m = m * np.clip((np.hypot(x, y) - RADIO) / 4, 0, 1); c = slice(h // 2 - MITAD, h // 2 + MITAD)
guarda(C[c, c], m[c, c], 'aro', 84); print('  el hueco mide', round(RADIO / (2 * MITAD), 4), 'del ancho')
