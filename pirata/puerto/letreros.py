# Prepara las piezas de la interfaz del pirata: les quita el fondo gris, les pone su sombra y las deja en juego/ejemplo_web/arte/pirata/ al tamaño que hace falta.
# Las piezas están en interfaz/. Las hizo FLUX.3 Klein en ComfyUI a partir de guia/referencia_interfaz.jpeg; con qué texto se pidió cada una, en interfaz/textos.json.
#   letreros.py [nombre...]      con un Python que tenga numpy, scipy y Pillow. Sin nombres, todas: letrero perlas rojo tablero contador icono pergamino monedas rotulo calavera
# El navegador las estira como un marco: las puntas no se deforman. Por dónde se corta cada una se dice en pirata.css (y en cartel.js, la del tablero).
import sys, os
import numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion, binary_fill_holes, binary_opening, distance_transform_edt, gaussian_filter, label
D = os.path.dirname(os.path.abspath(__file__)); PIEZAS = D + '/interfaz/'; SAL = os.path.normpath(D + '/../../juego/ejemplo_web/arte/pirata') + '/'
AIRE = 14                                             # lo que se deja alrededor para la sombra, en píxeles de la imagen final

# ---------- Quitar el fondo ----------
# El gris se alcanza desde los bordes, así que los brillos blancos de dentro no se tocan. En el filo, el color sale de más adentro: si no, quedaría un hilo gris.
# huecos: de qué parte a qué parte del ancho se buscan también trozos de fondo encerrados (los del pie roto del pergamino)
def recorta(nombre, huecos=None, tope=38, borde=3):
    C = np.asarray(Image.open(PIEZAS + nombre + '.png').convert('RGB'), np.float32); h, w, _ = C.shape; y, x = np.mgrid[0:h, 0:w] / max(h, w)
    marco = np.ones((h, w), bool); marco[14:-14, 14:-14] = False; A = np.stack([np.ones_like(x), x, y, x * x, y * y, x * y], -1); F = np.stack([A @ np.linalg.lstsq(A[marco], C[marco][:, c], rcond=None)[0] for c in range(3)], -1)      # el fondo, con su degradado
    d = C - F; lejos = np.sqrt(((d - d.mean(2, keepdims=True) * .62) ** 2).sum(2)); L, _ = label(lejos < tope); b = np.unique(np.concatenate([L[0], L[-1], L[:, 0], L[:, -1]])); fondo = np.isin(L, b[b > 0])
    if huecos:
        gris = (np.abs(d).max(2) < 26) & (C.max(2) - C.min(2) < 16) & (x * max(h, w) > w * huecos[0]) & (x * max(h, w) < w * huecos[1]) & ~fondo; L, _ = label(gris); n = np.bincount(L.ravel()); n[0] = 0; fondo |= np.isin(L, np.flatnonzero(n > 25))
    L, _ = label(~fondo); n = np.bincount(L.ravel()); n[0] = 0; pieza = np.isin(L, np.flatnonzero(n > n.max() * .02))              # fuera las motas sueltas
    dentro = distance_transform_edt(pieza); a = gaussian_filter(np.clip((dentro - .6) / 1.8, 0, 1), .6) * (dentro > 0)
    _, (i, j) = distance_transform_edt(~binary_erosion(pieza, iterations=3), return_indices=True); parte = np.where(dentro > 1.5, .4, 0) * (dentro < 4) + (dentro >= 4); C = C[i, j] * (1 - parte[..., None]) + C * parte[..., None]
    f, c = np.where(a > .02); return np.dstack([C, a * 255])[max(f.min() - borde, 0):f.max() + borde + 1, max(c.min() - borde, 0):c.max() + borde + 1]

# ---------- Tamaño, sombra y a guardar ----------
def escala(R, k):
    P = np.dstack([R[..., :3] * R[..., 3:] / 255, R[..., 3:]]); im = Image.fromarray(np.clip(P, 0, 255).astype(np.uint8), 'RGBA').resize((round(R.shape[1] * k), round(R.shape[0] * k)), Image.LANCZOS)
    A = np.asarray(im, np.float32); return np.dstack([np.clip(A[..., :3] * 255 / np.maximum(A[..., 3:], 1), 0, 255), A[..., 3:]])
def sombra(R, baja=5, borrosa=5, fuerza=.55, aire=AIRE):
    h, w = R.shape[:2]; P = np.zeros((h + 2 * aire, w + 2 * aire, 4), np.float32); P[aire:aire + h, aire:aire + w] = R; a = P[..., 3] / 255
    s = gaussian_filter(np.roll(a, baja, 0), borrosa) * fuerza * (1 - a); n = a + s; C = P[..., :3] * a[..., None] + np.array([28, 13, 5.]) * s[..., None]; return np.dstack([C / np.maximum(n, 1e-4)[..., None], n * 255])
def guarda(R, nombre, calidad=88):
    im = Image.fromarray(np.clip(R, 0, 255).astype(np.uint8), 'RGBA'); im.save(SAL + nombre + '.webp', quality=calidad, method=6); print(f'{nombre:16} {im.width}x{im.height}  {os.path.getsize(SAL + nombre + ".webp") / 1024:.0f} KB')

def letrero(): guarda(sombra(escala(recorta('letrero'), .52)), 'letrero')
def perlas(): guarda(sombra(escala(recorta('letrero_perlas'), .52)), 'letrero-perlas')
def rojo(): guarda(sombra(escala(recorta('letrero_rojo'), .52)), 'letrero-rojo')
def contador(): guarda(sombra(escala(recorta('contador'), .74)), 'contador', 90)
def icono(): guarda(sombra(escala(recorta('icono'), .30), 4, 3, .6, 10), 'boton-icono', 90)
def calavera(): guarda(sombra(escala(recorta('calavera'), .30), 3, 3, .6, 8), 'calavera', 90)
def rotulo(): guarda(sombra(escala(recorta('rotulo'), .98), 9, 8), 'logo', 88)
def pergamino(): guarda(sombra(recorta('pergamino', huecos=(.245, .765)), 8, 7), 'pergamino', 86)
# El tablero va en dos imágenes: el marco (cuerda, nudos y palos, con el medio transparente) y la tabla de debajo, de una pieza, que se estira entera. Así la veta no se repite.
# El marco crece a lo alto repitiendo un trozo de cuerda. Se funde el final de ese trozo con lo que hay antes de su principio, para que siga sin salto; con el pie, igual
ASOMA = 64, 71, 73                                    # por dónde se mete la tabla debajo del marco: arriba, abajo y a los lados. Lo mismo que en pirata.css y en cartel.js
def tablero():
    R = recorta('tablero_liso'); h, w = R.shape[:2]; C = R[..., :3]; L = C @ np.array([.3, .59, .11]); y, x = np.mgrid[0:h, 0:w]
    lejos = np.abs(C / np.maximum(C.sum(2, keepdims=True), 1) - np.median((C / np.maximum(C.sum(2, keepdims=True), 1))[h // 3:2 * h // 3, w // 3:2 * w // 3], (0, 1))).sum(2)        # el tono de la madera: la cuerda es más amarilla
    madera = (lejos < .085) & (R[..., 3] > 250); y0, y1, x0, x1 = 84, h - 95, 70, w - 70; madera[:y0] = madera[y1:] = False; madera[:, :x0 - 26] = madera[:, x1 + 26:] = False
    M, _ = label(binary_opening(madera, iterations=2)); madera = binary_fill_holes(M == M[h // 2, w // 2])
    # la tabla: la luz de los bordes, fuera; debajo de la cuerda sigue igual
    d = distance_transform_edt(madera); bien = d > 26; i = distance_transform_edt(~bien, return_indices=True)[1]; T = C[i[0], i[1]]; T = np.where(bien[..., None], C, gaussian_filter(T, (0, 7, 0)))[ASOMA[0]:h - ASOMA[1], ASOMA[2]:w - ASOMA[2]]
    # en el marco, de la madera solo queda la sombra que le hacen la cuerda y los palos
    ref = gaussian_filter(np.where(bien, L, 0), 40) / np.maximum(gaussian_filter(bien.astype(float), 40), 1e-3); som = np.clip(1 - gaussian_filter(L, 1.2) / np.maximum(ref, 1), 0, .85) * np.clip((40 - d) / 14, 0, 1); m = gaussian_filter(madera.astype(float), .8)
    a = R[..., 3] / 255; n = a * (1 - m) + som * m; F = np.dstack([(C * (a * (1 - m))[..., None] + np.array([38, 16, 6.]) * (som * m)[..., None]) / np.maximum(n, 1e-4)[..., None], n * 255])
    c0, trozo, funde = 210, 242, 26; r = np.linspace(0, 1, funde)[:, None, None]; pie = min(range(h - 262, h - 178), key=lambda q: np.abs(R[q - 10:q + 10, :70, :3] - R[c0 - 10:c0 + 10, :70, :3]).mean() + np.abs(R[q - 10:q + 10, -70:, :3] - R[c0 - 10:c0 + 10, -70:, :3]).mean())            # donde la cuerda va igual que en c0
    Z = F[c0:c0 + trozo].copy(); Z[-funde:] = Z[-funde:] * (1 - r) + F[c0 - funde:c0] * r; P = F[pie:].copy(); P[:funde] = F[c0:c0 + funde] * (1 - r) + P[:funde] * r
    S = sombra(np.concatenate([R[:c0], R[c0:c0 + trozo], R[pie:]]), 8, 7); N = sombra(np.concatenate([F[:c0], Z, P]), 0, 1, 0); fuera = S[..., 3] - np.pad(np.concatenate([R[:c0], R[c0:c0 + trozo], R[pie:]])[..., 3], AIRE)       # la sombra de fuera, la de la pieza maciza
    N = np.where((fuera > 2)[..., None], S, N); print('tablero: cortes a', c0 + AIRE, 'de arriba y a', P.shape[0] + AIRE, 'de abajo'); guarda(N, 'tablero', 86); guarda(np.dstack([T, np.full(T.shape[:2], 255.)]), 'tabla', 86)
def monedas():
    R = recorta('monedas'); L, _ = label(R[..., 3] > 128); n = np.bincount(L.ravel()); n[0] = 0; cuatro = sorted(np.argsort(n)[-4:], key=lambda i: np.where(L == i)[1].mean())      # de izquierda a derecha
    for i, metal in zip(cuatro, ('cobre', 'plata', 'oro', 'negra')):
        f, c = np.where(L == i); im = Image.fromarray(np.clip(R[f.min():f.max() + 1, c.min():c.max() + 1], 0, 255).astype(np.uint8), 'RGBA').resize((168, 168), Image.LANCZOS); guarda(np.asarray(im), 'moneda-' + metal, 90)

if __name__ == '__main__':
    for n in sys.argv[1:] or 'letrero perlas rojo tablero contador icono pergamino monedas rotulo calavera'.split(): globals()[n]()
