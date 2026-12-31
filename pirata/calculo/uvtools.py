# Texturas a partir de la malla: qué triángulo y qué punto toca a cada píxel
import numpy as np
from mapa import rellena
def tris(F,U):                                # caras de 3 o 4 con su UV por esquina -> triángulos (vértices, uv)
    ini=np.cumsum([0]+[int((f>=0).sum()) for f in F]);T=[];Q=[]
    for i,f in enumerate(F):
        n=ini[i+1]-ini[i];u=U[ini[i]:ini[i+1]]
        for a in range(1,n-1):T.append((f[0],f[a],f[a+1]));Q.append((u[0],u[a],u[a+1]))
    return np.array(T),np.array(Q)
def raster(Q,tam,margen=0.6):                 # Q (n,3,2) en 0..1 -> id de triángulo (-1 si nada) y coordenadas baricéntricas
    I=np.full((tam,tam),-1,int);B=np.zeros((tam,tam,3));P=np.c_[Q[...,0].reshape(-1)*tam-.5,(1-Q[...,1].reshape(-1))*tam-.5].reshape(-1,3,2)
    for k,p in enumerate(P):
        x0,y0=np.maximum(np.floor(p.min(0)-margen).astype(int),0);x1,y1=np.minimum(np.ceil(p.max(0)+margen).astype(int),tam-1)
        if x1<x0 or y1<y0:continue
        a,b,c=p;d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-9:continue
        X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1));v=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d;w=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d;u=1-v-w;e=margen/np.sqrt(abs(d));m=(u>-e)&(v>-e)&(w>-e)
        # dentro manda; el margen solo rellena lo vacío
        din=(u>=-1e-6)&(v>=-1e-6)&(w>=-1e-6);S=I[y0:y1+1,x0:x1+1];m&=din|(S<0)
        S[m]=k;B[y0:y1+1,x0:x1+1][m]=np.stack([u,v,w],-1)[m]
    return I,B
def por_pixel(A,T,I,B):                       # valor de cada vértice llevado a los píxeles
    o=np.zeros(I.shape+(A.shape[1],));k=I>=0;o[k]=np.einsum('nk,nkd->nd',B[k],A[T[I[k]]]);return o
def guarda(img,f,calidad=92):
    from PIL import Image
    a=np.clip(img,0,1);a=np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,1e-9)**(1/2.4)-.055);Image.fromarray((a*255+.5).astype(np.uint8)).save(f,quality=calidad)
