# Pinta la ropa ligera (r/ho_tronco.npz) con la textura original del modelo: color, relieve y brillo -> ../texturas/tronco*.jpg.      viste.py [solo_tono]
import numpy as np,sys,time
from scipy.ndimage import gaussian_filter
from cine import S
from detalle import Fuente,toma,normales_punto
from hornea_np import sangra,normal_img
from uvtools import raster,guarda
from colores import lum,lineal_a
from web_prep import textura
TAM=2048
def tangente(v,n,V,F,Q,I):                            # una dirección, en el marco de la UV que usa three.js
    q=Q[I];p=V[F[I]];e1,e2=p[:,1]-p[:,0],p[:,2]-p[:,0];u1,u2=q[:,1]-q[:,0],q[:,2]-q[:,0];a=np.cross(e2,n);b=np.cross(n,e1);tx=a*u1[:,:1]+b*u2[:,:1];ty=a*u1[:,1:]+b*u2[:,1:];s=1/np.sqrt(np.maximum(np.maximum((tx*tx).sum(1),(ty*ty).sum(1)),1e-30))[:,None];f=np.sign((np.cross(e1,e2)*n).sum(1))[:,None]
    o=np.c_[(v*tx*s*f).sum(1),(v*ty*s*f).sum(1),(v*n).sum(1)];o[:,2]=np.maximum(o[:,2],.25);return o/np.linalg.norm(o,axis=1,keepdims=True)
def puntos(V,F,U,tam):                                # qué punto de la malla toca a cada píxel
    Q=U.reshape(-1,3,2);I,B=raster(Q,tam);m=I>=0;i,b=I[m],B[m];N=normales_punto(V,F);P=(V[F[i]]*b[...,None]).sum(1);n=(N[F[i]]*b[...,None]).sum(1);return m,i,Q,P,n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
def hornea():
    t0=time.time();z=np.load(S+'/r/ro_puesto.npz');b=np.load(S+'/r/ho_tronco.npz');V,F=b['V'].astype(float),b['F'];m,i,Q,P,n=puntos(V,F,b['U'],TAM);print('píxeles',m.sum(),f'{time.time()-t0:.0f}s');fu=Fuente(z['V'],z['F']);j,w,d=fu.busca(P,n);uv=(z['U'][j]*w[...,None]).sum(1);t=z['tex'][j];to=(z['tono'][z['F'][j]]*w[...,None]).sum(1);c=np.zeros((len(P),3),np.float32);r=np.zeros((len(P),3),np.float32)
    for k,(T,M) in enumerate(((textura('cuerpo'),textura('cuerpo',1)),(z['correa'],z['correa_mr']),(z['cuero'],None),(z['relleno'],z['relleno_mr']))):
        q=t==k;u=uv[q]
        if k==2:u=u%1
        c[q]=toma(T,u);r[q]=toma(M,u) if M is not None else z['cuero_mr']
    c*=to;v=tangente(fu.normal(j,w),n,V,F,Q,i);np.savez(S+'/r/vestido_mapas.npz',m=m,c=c,r=r.astype(np.float32),v=v.astype(np.float32),P=P.astype(np.float32),t=t.astype(np.int8));print('distancia: media %.2f mm, el 99 %% a menos de %.1f; %.0f s'%(d.mean()*1000,np.quantile(d,.99)*1000,time.time()-t0))
ss=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
def tonos():
    z=np.load(S+'/r/vestido_mapas.npz');m,c,mr,v=z['m'],z['c'].astype(float),z['r'],z['v'];x,y,h=z['P'].T;k=(x>.052)&(x<.108)&(h>-.140)&(h<-.108)&(y>.125)&(c[:,0]>.14)&(c[:,1]>.50*c[:,0])&(c[:,2]>.30*c[:,0]);c[k]=np.array([.105,.036,.021])*np.clip(lum(c[k])/.35,.7,1.3)[:,None]      # junto a la trabilla quedaban motas de la camisa vieja
    L=lum(c);R=np.maximum(c[:,0],1e-5);G,B=c[:,1]/R,c[:,2]/R;pon=lambda x,f=0.:(lambda a:(a.__setitem__(m,x),a)[1])(np.full(m.shape+np.shape(x)[1:],f,float));sua=lambda q,s=1.:(gaussian_filter(pon(q.astype(float)),s)/np.maximum(gaussian_filter(m.astype(float),s),.05))[m]      # sin contar lo de fuera de cada zona: si no, sus bordes salían brillantes
    tela=(c[:,0]>.16)&(B>.40)&(G>.6);roja=(c[:,0]>.05)&(G<.20)&(mr[:,2]<.4)&(z['t']==0)&(z['P'][:,2]<-.33);metal=ss((mr[:,2]-.30)/.30)*(~tela)*(~roja);metal=sua(metal)
    o=c*ORO_CLARO[None]*metal[:,None]+c*(CUERO[None]*(1-sua(tela)[:,None])+TELA[None]*sua(tela)[:,None])*(1-metal[:,None])
    rug=mr[:,1]*(1-metal)*1.0+metal*np.clip(mr[:,1],.28,.55);rug=np.where(tela,.92,np.clip(rug,.28,.95));orm=np.stack([np.ones(len(L)),sua(rug,.7),metal*.85],-1)
    D=S+'/../texturas/';guarda(sangra(pon(o),m),D+'tronco.jpg',91);normal_img(sangra(pon(v),m),D+'tronco_relieve.jpg',90);lineal_a(sangra(pon(orm),m)[::2,::2],D+'tronco_orm.jpg',88);print('metal %.1f %%, tela %.1f %%'%((metal>.5).mean()*100,tela.mean()*100))
CUERO,TELA,ORO_CLARO=np.array([1.30,1.25,1.22]),np.array([1.05,1.05,1.05]),np.array([1.35,1.20,1.0])      # cuánto se aclara cada cosa
if __name__=='__main__':
    if 'solo_tono' not in sys.argv:hornea()
    tonos()
