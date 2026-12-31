# Tono de las texturas: aclara lo oscuro (en el juego hay poca luz), iguala la piel, y saca qué es metal y qué brilla
import numpy as np,sys
from cine import S
from uvtools import guarda
from hornea_np import sangra,normal_img
from scipy.ndimage import gaussian_filter
PIEL=np.array([.630,.252,.152]);PIEL_TE1=np.array([.470,.205,.122]);ORO=np.array([.80,.52,.17])
lum=lambda c:c@np.array([.2126,.7152,.0722])
def aclara(c,p=.72,k=.85,gris=.18):
    L=np.maximum(lum(c),1e-5);n=k*L**p;o=c*(n/L)[...,None];w=(gris*np.exp(-n/.08))[...,None];return o*(1-w)+n[...,None]*np.array([1.06,.98,.92])*w
def clases(c):
    r,g,b=np.moveaxis(c,-1,0);R=np.maximum(r,1e-5);oro=(r>.07)&(g/R>.40)&(b/R<.33);piel=(r>.10)&(g/R<.44)&(g/R>.16)&(b/R>.08);tela=(r>.07)&(b/R>.42);roja=(r>.03)&(g/R<.08);return oro,piel,tela,roja
def clases_b(c):                                    # las del busto, que trae otros tonos
    r,g,b=np.moveaxis(c,-1,0);R=np.maximum(r,1e-5);G,B_=g/R,b/R;oro=(r>.045)&(G>.47)&(G<.82)&(B_<.285);roja=(r>.03)&(G<.15);tela=(r>.07)&(B_>.50);piel=(r>.10)&~oro&~roja&~tela&(G<.70)&(B_>.12);return oro,piel,tela,roja
def clases_w(c):                                    # las de los modelos de la web; la piel se decide por el sitio
    r,g,b=np.moveaxis(c,-1,0);R=np.maximum(r,1e-5);G,B_=g/R,b/R;tela=(r>.16)&(B_>.42);roja=(r>.05)&(G<.17);oro=(r>.135)&(G>.33)&(G<.76)&(B_<.42)&~tela&~roja;return oro,np.zeros_like(oro),tela,roja
def dentro_de(pol,x,y):                            # puntos dentro de un polígono
    o=np.zeros(len(x),bool);n=len(pol)
    for i in range(n):(x1,y1),(x2,y2)=pol[i],pol[(i+1)%n];o^=((y1>y)!=(y2>y))&(x<(x2-x1)*(y-y1)/((y2-y1) or 1e-12)+x1)
    return o
def suave(m,s=1.2):return gaussian_filter(m.astype(float),s)
def ropa(c,piel=True,cl=None):
    oro,pi,tela,roja=(cl or clases)(c);o=aclara(c);o=np.where(tela[...,None],aclara(c,.86,.97,0),o);R=aclara(c,.80,.92,.04)+lum(c)[...,None]*np.array([0,.05,.05]);o=np.where(roja[...,None],R,o)
    if piel:q=lum(c)/lum(PIEL_TE1);q=np.clip(q,0,1.25)**.8;a=c/PIEL_TE1*PIEL;b=PIEL*q[...,None];o=np.where(pi[...,None],np.clip((.35*a+.65*b)*1.06,0,1),o)
    w=suave(oro)[...,None];L=lum(c)[...,None];o=o*(1-w)+np.clip(ORO*(L/.26)**.8,0,1)*w
    cuero=~(oro|pi|tela|roja);rug=.60*suave(cuero)+.40*suave(oro)+.90*suave(tela)+.86*suave(roja)+.56*suave(pi);s=suave(cuero)+suave(oro)+suave(tela)+suave(roja)+suave(pi);orm=np.stack([np.ones_like(rug),rug/np.maximum(s,1e-6),.80*suave(oro)],-1);return o,orm
def lineal_a(img,f,q=90):
    from PIL import Image
    Image.fromarray((np.clip(img,0,1)*255+.5).astype(np.uint8)).save(f,quality=q,subsampling=0)
if __name__=='__main__':                              # las piernas; el tronco lo pinta viste.py
    z=np.load(f'{S}/r/ho_piernas_mapas.npz');c,r,m=z['c'].astype(float),z['r'].astype(float),z['m'];cl=lambda q:(lambda o,p,t_,r:(o&False,p,t_,r))(*clases_w(q));o,orm=ropa(c,False,cl);guarda(sangra(o,m),f'{S}/../texturas/piernas.jpg',90);normal_img(sangra(r,m),f'{S}/../texturas/piernas_relieve.jpg',90);lineal_a(sangra(orm,m)[::2,::2],f'{S}/../texturas/piernas_orm.jpg',88)
