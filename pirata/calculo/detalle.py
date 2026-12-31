# Lo que hay justo en cada punto de una malla con textura: la cara más cercana que mire al mismo lado, y en ella, su color, su brillo y su normal.
# Sirve para llevar la textura original (4096) a una malla ligera sin emborronarla: antes se llevaba un color por punto y se perdía el detalle.
import numpy as np
from scipy.spatial import cKDTree
def normales_punto(V,F):
    f=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);n=np.stack([sum(np.bincount(F[:,i],f[:,k],len(V)) for i in range(3)) for k in range(3)],1);return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-15)
def cerca(P,A,B,C):                                   # el punto de cada triángulo más cercano a P, en baricéntricas
    ab,ac,ap=B-A,C-A,P-A;d=lambda a,b:(a*b).sum(-1);d1,d2=d(ab,ap),d(ac,ap);bp=P-B;d3,d4=d(ab,bp),d(ac,bp);cp=P-C;d5,d6=d(ab,cp),d(ac,cp);va,vb,vc=d3*d6-d5*d4,d5*d2-d1*d6,d1*d4-d3*d2;q=lambda a,b:a/np.where(np.abs(b)<1e-20,1e-20,b)
    s=1/np.maximum(va+vb+vc,1e-20);v,w=vb*s,vc*s
    m=(va<=0)&(d4-d3>=0)&(d5-d6>=0);t=q(d4-d3,(d4-d3)+(d5-d6));v,w=np.where(m,1-t,v),np.where(m,t,w);m=(vb<=0)&(d2>=0)&(d6<=0);t=q(d2,d2-d6);v,w=np.where(m,0,v),np.where(m,t,w);m=(vc<=0)&(d1>=0)&(d3<=0);t=q(d1,d1-d3);v,w=np.where(m,t,v),np.where(m,0,w)
    m=(d6>=0)&(d5<=d6);v,w=np.where(m,0,v),np.where(m,1,w);m=(d3>=0)&(d4<=d3);v,w=np.where(m,1,v),np.where(m,0,w);m=(d1<=0)&(d2<=0);v,w=np.where(m,0,v),np.where(m,0,w);return np.stack([1-v-w,v,w],-1)
class Fuente:
    def __init__(s,V,F,N=None,peso=.004):s.V,s.F=V.astype(float),F;s.N=normales_punto(s.V,F) if N is None else N;c=s.V[F].mean(1);n=s.N[F].mean(1);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);s.peso=peso;s.a=cKDTree(np.c_[c,n*peso])
    def busca(s,P,N,k=10,trozo=250000):               # -> cara, baricéntricas, distancia
        I,W,D=[],[],[]
        for a in range(0,len(P),trozo):
            p,n=P[a:a+trozo],N[a:a+trozo];_,j=s.a.query(np.c_[p,n*s.peso],k=k,workers=-1);t=s.V[s.F[j]];b=cerca(p[:,None],t[:,:,0],t[:,:,1],t[:,:,2]);q=(b[...,None]*t).sum(2);m=(b[...,None]*s.N[s.F[j]]).sum(2);d=np.linalg.norm(q-p[:,None],axis=2);g=(d+s.peso*.7*(1-(m*n[:,None]).sum(2))).argmin(1);r=np.arange(len(p));I.append(j[r,g]);W.append(b[r,g]);D.append(d[r,g])
        return np.concatenate(I),np.concatenate(W),np.concatenate(D)
    def normal(s,i,w):n=(s.N[s.F[i]]*w[...,None]).sum(1);return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
def toma(T,u):                                        # bilineal; u de 0 a 1, con el origen abajo
    H,W=T.shape[:2];x=np.clip(u[:,0]*W-.5,0,W-1.001);y=np.clip((1-u[:,1])*H-.5,0,H-1.001);i,j=y.astype(int),x.astype(int);f,g=(y-i)[:,None].astype(np.float32),(x-j)[:,None].astype(np.float32);return (T[i,j]*(1-g)+T[i,j+1]*g)*(1-f)+(T[i+1,j]*(1-g)+T[i+1,j+1]*g)*f
