import numpy as np; from PIL import Image
z=np.load('original.npz'); U=z['U']; T=np.asarray(Image.open('tex0.webp').convert('RGB')); H,W=T.shape[:2]
x=np.clip((U[:,0]*W).astype(int),0,W-1); y=np.clip(((1-U[:,1])*H).astype(int),0,H-1); C=T[y,x]; np.save('color_v.npy',C); V=z['V']; print(V.shape,C.shape)
# el ojo: lo muy oscuro y lo naranja alrededor de la pupila
for s in (1,-1):
    k=(V[:,0]*s>.08)&(V[:,0]*s<.26)&(V[:,2]>.66)&(V[:,2]<.84)&(V[:,1]<-.05); c=C[k].astype(int); v=V[k]
    osc=c.max(1)<45; q=v[osc]; print('pupila',s,len(q),q.mean(0).round(3),q.min(0).round(3),q.max(0).round(3))
    bl=(c.min(1)>190); q=v[bl]; print('  blanco',len(q),q.mean(0).round(3))
