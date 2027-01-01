# suelda.py : el color del original en cada punto -> color_v.npy, y el modelo sin las costuras de la textura, que lo parten en trozos -> soldada.npz
from comun import *
from PIL import Image
z = np.load('original.npz'); V, F, U = z['V'], z['F'], z['U']; T = np.asarray(Image.open('tex0.webp').convert('RGB')); H, W = T.shape[:2]
C = T[np.clip(((1 - U[:, 1]) * H).astype(int), 0, H - 1), np.clip((U[:, 0] * W).astype(int), 0, W - 1)]; np.save('color_v.npy', C)
_, inv = np.unique(np.round(V.astype(float) * 2e5).astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel(); n = inv.max() + 1; P, K = np.zeros((n, 3)), np.zeros((n, 3)); P[inv] = V; K[inv] = C; np.savez('soldada.npz', V=P, F=inv[F], C=K, inv=inv); dice('soldada', n, 'puntos')
