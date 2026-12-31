# Color y relieve de una malla densa en la textura de otra ligera, buscando el punto más cercano que mire al mismo lado
import numpy as np,sys,time
from scipy.spatial import cKDTree
from scipy.ndimage import binary_dilation
from uvtools import tris,raster,por_pixel,guarda
from mapa import rellena
def normales3(V,T):
    n=np.zeros_like(V);f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]])
    for i in range(3):
        for k in range(3):n[:,k]+=np.bincount(T[:,i],f[:,k],len(V))
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-15)
def hornea(Vd,Fd,Cd,V,F,U,tam,peso=.02,k=6,Nl=None):
    """Devuelve color (tam,tam,3) lineal, relieve (tangente, -1..1), máscara y los datos del ráster"""
    T,Q=tris(F,U);N=normales3(V,T) if Nl is None else Nl;I,Ba=raster(Q,tam);m=I>=0;P=por_pixel(V,T,I,Ba)[m];Np=por_pixel(N,T,I,Ba)[m];Np/=np.maximum(np.linalg.norm(Np,axis=1,keepdims=True),1e-12)
    Td=Fd if Fd.shape[1]==3 else np.concatenate([Fd[:,:3],Fd[Fd[:,3]>=0][:,[0,2,3]]]);Nd=normales3(Vd,Td);ar=cKDTree(np.c_[Vd,Nd*peso]);d,i=ar.query(np.c_[P,Np*peso],k=k,workers=6);w=1/(d+2e-4)**2;w/=w.sum(1,keepdims=True)
    c=np.zeros((tam,tam,3));c[m]=(Cd[i]*w[...,None]).sum(1);nd=(Nd[i]*w[...,None]).sum(1);nd/=np.maximum(np.linalg.norm(nd,axis=1,keepdims=True),1e-12)
    # marco tangente como el de three.js: a partir de cómo crece la UV en cada triángulo
    q=Q[I[m]];p=V[T[I[m]]];e1,e2=p[:,1]-p[:,0],p[:,2]-p[:,0];u1,u2=q[:,1]-q[:,0],q[:,2]-q[:,0];a=np.cross(e2,Np);b=np.cross(Np,e1);tx=a*u1[:,:1]+b*u2[:,:1];ty=a*u1[:,1:]+b*u2[:,1:];s=1/np.sqrt(np.maximum(np.maximum((tx*tx).sum(1),(ty*ty).sum(1)),1e-30))[:,None]
    fl=np.sign((np.cross(e1,e2)*Np).sum(1))[:,None];tx=tx*s*fl;ty=ty*s*fl;r=np.zeros((tam,tam,3));r[...,2]=1;v=np.c_[(nd*tx).sum(1),(nd*ty).sum(1),(nd*Np).sum(1)];v[:,2]=np.maximum(v[:,2],.25);v/=np.linalg.norm(v,axis=1,keepdims=True);r[m]=v
    return c,r,m,(T,Q,I,Ba,P,Np)
def sangra(A,m,cerca=10):                             # alrededor de cada isla, primero su propio borde (si no, por las costuras asoma el color de otra) y lejos, una mezcla
    from scipy.ndimage import distance_transform_edt as dt
    d,i=dt(~m,return_indices=True);B=np.where((d<=cerca)[...,None],A[i[0],i[1]],0);k=d<=cerca;return np.where(k[...,None],B,rellena(B,k,ciclo=False))
def normal_img(r,f,calidad=92):
    from PIL import Image
    Image.fromarray(np.clip((r*.5+.5)*255+.5,0,255).astype(np.uint8)).save(f,quality=calidad,subsampling=0)
if __name__=='__main__':
    den,lig,sal,tam=sys.argv[1:4]+[int(sys.argv[4])];t0=time.time();a,b=np.load(den),np.load(lig);c,r,m,_=hornea(a['V'],a['F'],a['C'],b['V'].astype(float),b['F'],b['U'],tam);np.savez_compressed(sal+'_mapas.npz',c=c.astype(np.float32),r=r.astype(np.float32),m=m);guarda(sangra(c,m),sal+'_color.png');normal_img(sangra(r,m),sal+'_relieve.png');print('horneado',sal,f'{m.mean()*100:.0f} % usado, {time.time()-t0:.0f}s')
