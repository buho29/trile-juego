import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
z=np.load('original.npz'); V=z['V'].astype(float); F=z['F']; C=np.load('color_v.npy').astype(int)
# soldar por posición
_,inv=np.unique(np.round(V*2e5).astype(np.int64),axis=0,return_inverse=True); inv=inv.ravel(); n=inv.max()+1; W=np.zeros((n,3)); W[inv]=V; K=np.zeros((n,3)); K[inv]=C; T=inv[F]; np.savez('soldada.npz',V=W,F=T,C=K,inv=inv); print('soldada',n)
def trozos(m):
    f=T[m[T].all(1)]; i=np.r_[f[:,0],f[:,1]]; j=np.r_[f[:,1],f[:,2]]; c=connected_components(coo_matrix((np.ones(len(i)),(i,j)),(n,n)),False)[1]; u,k=np.unique(c[m],return_counts=True); return [np.flatnonzero((c==a)&m) for a in u[np.argsort(-k)] if (c[m]==a).sum()>150]
gris=(W[:,2]<-.24)&(K.max(1)-K.min(1)<62)&(K.max(1)<190)&(np.abs(W[:,0])<.42)&(W[:,1]<.25)
for s in (-1,1):
    k=gris&(W[:,0]*s>.03); q=W[k]; print('pata',s,len(q),q.min(0).round(3),q.max(0).round(3))
    for nom,m in (('unas',k&(W[:,1]<-.146)&(W[:,2]<-.33)),('talon',k&(W[:,1]>.10))):
        for g in trozos(m): p=W[g]; print('  ',nom,len(g),'de',p.min(0).round(3),'a',p.max(0).round(3),'medio',p.mean(0).round(3))
    for zz in (-.27,-.285,-.30,-.315,-.33): p=q[np.abs(q[:,2]-zz)<.004]; p=p[p[:,1]<.09]; print('   corte z',zz,'x',p[:,0].min().round(3),p[:,0].max().round(3),'y',p[:,1].min().round(3),p[:,1].max().round(3)) if len(p) else None
# la pluma azul del pañuelo
az=(K[:,2]>K[:,0]+25)&(K[:,1]>K[:,0]+15)&(W[:,2]>.55)&(W[:,2]<.80)&(W[:,1]>.10)
for g in trozos(az)[:5]: p=W[g]; print('azul',len(g),'de',p.min(0).round(3),'a',p.max(0).round(3),'medio',p.mean(0).round(3))
