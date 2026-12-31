# Reparte las caras de una malla en pocas zonas grandes, según hacia dónde miran: cartas.py entrada.npz(V,F) salida.npz [caras mínimas]. Luego las desdobla desdobla_z.py
import numpy as np,sys,scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
def vecinas(F):
    m=len(F);e=np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1);f=np.tile(np.arange(m),3);o=np.lexsort((e[:,1],e[:,0]));e,f=e[o],f[o];k=(e[1:]==e[:-1]).all(1);return f[:-1][k],f[1:][k],e[:-1][k]
def cartas(V,F,minimo=140,it=25,frente=None):          # frente: caras que van sí o sí con las que miran al frente, para que no las cruce una costura
    m=len(F);n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);ar=np.linalg.norm(n,axis=1)+1e-15;a,b,e=vecinas(F);largo=np.linalg.norm(V[e[:,0]]-V[e[:,1]],axis=1);W=sp.coo_matrix((np.r_[largo,largo],(np.r_[a,b],np.r_[b,a])),(m,m)).tocsr();N=n.copy();G=sp.diags(1/np.maximum(np.asarray(W.sum(1)).ravel(),1e-12))@W
    for _ in range(it):N=.4*N+.6*(G@N)
    N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-15);q=.7071;D=np.array([[0,1,0],[0,-1,0],[1,0,0],[-1,0,0],[0,0,1],[0,0,-1],[q,q,0],[-q,q,0]],float)*np.array([1.,1,1,1,1,1,.97,.97])[:,None];Fr=np.zeros((m,8));Fr[:,0]=0 if frente is None else frente*9.;c=(N@D.T+Fr).argmax(1)
    for _ in range(12):                               # cada cara, lo que sean sus vecinas
        Q=np.stack([np.asarray(W@(c==k).astype(float)).ravel() for k in range(8)],1)+(N@D.T)*largo.mean()*.9+Fr;c=Q.argmax(1)
    def comp():q=c[a]==c[b];_,z=connected_components(sp.coo_matrix((np.ones(q.sum()),(a[q],b[q])),(m,m)),False);return z
    for _ in range(200):
        z=comp();t=np.bincount(z);ch=t<minimo
        if not ch.any():break
        s=z[a]!=z[b];P=sp.coo_matrix((np.r_[largo[s],largo[s]],(np.r_[z[a[s]],z[b[s]]],np.r_[z[b[s]],z[a[s]]])),(len(t),)*2).tocsr();cz=np.zeros(len(t),int);cz[z]=c;nuevo=cz.copy();o=np.flatnonzero(ch)[np.argsort(t[ch])][:max(1,int(ch.sum()*.5))]
        for i in o:
            r=P.indices[P.indptr[i]:P.indptr[i+1]];p=P.data[P.indptr[i]:P.indptr[i+1]]
            if len(r):r_=r[np.argsort(-p*(t[r]>=t[i]))];nuevo[i]=cz[r_[0]] if cz[r_[0]]!=cz[i] else (cz[i]+1)%8
        c=nuevo[z]
    z=comp()
    while True:                                       # las que queden sueltas, a la vecina con la que más borde comparten
        t=np.bincount(z);ch=np.flatnonzero((t>0)&(t<minimo))
        if not len(ch):break
        i=ch[t[ch].argmin()];s=(z[a]==i)!=(z[b]==i);o=np.where(z[a[s]]==i,z[b[s]],z[a[s]])
        if not len(o):break
        z=np.where(z==i,np.bincount(o,largo[s]).argmax(),z)
    return np.unique(z,return_inverse=True)[1].ravel()
if __name__=='__main__':
    z=np.load(sys.argv[1]);c=cartas(z['V'],z['F'],int(sys.argv[3]) if len(sys.argv)>3 else 140,frente=z['frente'].astype(float) if 'frente' in z.files else None);np.savez(sys.argv[2],V=z['V'],F=z['F'],carta=c,peso=z['peso'] if 'peso' in z.files else np.ones(len(z['F'])));t=np.bincount(c);print('zonas',len(t),'de',t.min(),'a',t.max(),'caras')
