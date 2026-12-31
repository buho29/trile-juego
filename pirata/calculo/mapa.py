# Mapas de una superficie vista desde un eje: a cada (vuelta, altura) su radio y su color. Los huecos se rellenan con lo de alrededor
import numpy as np
from scipy.ndimage import gaussian_filter,median_filter
def rellena(A,ok,ciclo=True,niveles=12):               # pirámide: cada hueco, con la media de lo más cercano que haya
    A=np.where(ok[...,None],A,0.);W=ok.astype(float);P=[(A,W)]
    while min(P[-1][1].shape)>2 and len(P)<niveles:
        a,w=P[-1];h,k=w.shape;h2,k2=(h+1)//2,(k+1)//2;aa=np.zeros((h2*2,k2*2,A.shape[2]));ww=np.zeros((h2*2,k2*2));aa[:h,:k]=a;ww[:h,:k]=w
        aw=(aa*ww[...,None]).reshape(h2,2,k2,2,-1).sum((1,3));s=ww.reshape(h2,2,k2,2).sum((1,3));P.append((aw/np.maximum(s,1e-9)[...,None],np.minimum(s,1.)))
    out=P[-1][0]
    for a,w in P[-2::-1]:
        h,k=w.shape;y=(np.arange(h)-.5)/2;x=(np.arange(k)-.5)/2;H,K=out.shape[:2];y0=np.clip(np.floor(y).astype(int),0,H-1);y1=np.minimum(y0+1,H-1);x0=np.floor(x).astype(int);x1=x0+1
        if ciclo:x0,x1=x0%K,x1%K
        else:x0,x1=np.clip(x0,0,K-1),np.clip(x1,0,K-1)
        fy=np.clip(y-np.floor(y),0,1)[:,None,None];fx=(x-np.floor(x))[None,:,None];u=(out[y0][:,x0]*(1-fx)+out[y0][:,x1]*fx)*(1-fy)+(out[y1][:,x0]*(1-fx)+out[y1][:,x1]*fx)*fy
        w_=np.clip(w,0,1)[...,None];out=a*w_+u*(1-w_)
    return out
def cuadricula(i,j,r,extra,forma,modo='max',tol=None):  # por celda, el punto más de fuera (y la media de lo que esté a su altura)
    H,K=forma;id_=i*K+j;Z=np.full(H*K,-1e9);np.maximum.at(Z,id_,r);k=r>Z[id_]-(tol or 1e9);n=np.bincount(id_[k],minlength=H*K);A=np.stack([np.bincount(id_[k],e[k],H*K) for e in [r]+list(extra)],1)/np.maximum(n,1)[:,None];return A.reshape(H,K,-1),(n>0).reshape(H,K)
def borde(M,n):                                          # crece una máscara n celdas (cíclica en horizontal)
    for _ in range(n):M=M|np.roll(M,1,1)|np.roll(M,-1,1)|np.r_[M[:1],M[:-1]]|np.r_[M[1:],M[-1:]]
    return M
def malla_de(P,ciclo=True):                              # (H,K,3) -> puntos, caras y UV (con la costura repetida)
    H,K=P.shape[:2]
    if ciclo:P=np.concatenate([P,P[:,:1]],1);K+=1
    V=P.reshape(-1,3);a=(np.arange(H-1)[:,None]*K+np.arange(K-1)[None]).ravel();F=np.c_[a,a+1,a+K+1,a+K];U=np.stack(np.meshgrid(np.linspace(0,1,K),np.linspace(0,1,H)),-1).reshape(-1,2);return V,F,U
