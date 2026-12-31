# Mangas remangadas: de los mapas de radio y color a una malla limpia, de la sisa del chaleco a un poco antes del codo
import numpy as np,sys
from ropa import *
from hornea_np import hornea,sangra,normal_img,normales3
from uvtools import guarda
from retarget import LA
from detalle import Fuente,toma
from web_prep import textura,lee
from scipy.ndimage import map_coordinates
SG={'Right':1.,'Left':-1.}
HOMBRO=.177;FIN=HOMBRO+LA-.047;ANCHO=.80;TAM=1024            # hasta dónde llega el puño (desde el centro) y cuánto se estrecha la manga
def ribete(l,R,n=44,m=8,g=.0080):                    # cordón dorado alrededor de la sisa, algo aplastado: tapa la junta del chaleco, que tiene el borde irregular, con la manga
    KM=len(R);a=np.arange(n)/n*2*np.pi-np.pi;r=np.interp(((a/(2*np.pi)+.5)*KM)%KM,np.arange(KM+1),np.r_[R,R[0]])+.0040;b=np.arange(m)/m*2*np.pi;x=CX+SG[l]*(E_*.1445-.0028+g*1.2*np.cos(b));V=np.stack([np.repeat(x[None],n,0),YB-ATRAS+(r[:,None]+g*np.sin(b)[None])*np.cos(a)[:,None],ZB+(r[:,None]+g*np.sin(b)[None])*np.sin(a)[:,None]],-1);c=V.mean(1,keepdims=True);i=np.arange(n)[:,None];j=np.arange(m)[None];q=lambda i,j:(i%n)*m+j%m;F=np.stack([q(i,j),q(i+1,j),q(i+1,j+1),q(i,j+1)],-1).reshape(-1,4);d=(V-c).reshape(-1,3);V=V.reshape(-1,3);nn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
    if (nn*d[F].mean(1)).sum()<0:F=F[:,::-1]
    i=np.repeat(np.arange(n),m);j=np.tile(np.arange(m),n);U=np.stack([np.stack([i,j],1),np.stack([i+1,j],1),np.stack([i+1,j+1],1),np.stack([i,j+1],1)],1)/[n/14,m];U=U[:,::-1] if F[0,0]!=0 else U;np.savez(f'{S}/r/ribete_{l}.npz',V=V,F=F,U=U.reshape(-1,2))
def superficie(l,H,K,dentro=True):
    z=np.load(f'{S}/r/ro_manga_{l}.npz');M,fin,s0,s1=z['M'],int(z['fin']),float(z['s0']),float(z['s1']);HM,KM=M.shape[:2];sf=s0+(fin+.2)/HM*(s1-s0)
    # la raíz, hasta el ribete de la sisa: por dentro de él, sin dejar hueco
    d=np.load(S+'/r/de_tronco.npz');P=d['V'];q=(np.abs((P[:,0]-CX)*SG[l]-E_*.1445)<.0065)&(P[:,2]>ZB-.16);an=np.arctan2(P[q,2]-ZB,P[q,1]-(YB-ATRAS));rr=np.hypot(P[q,2]-ZB,P[q,1]-(YB-ATRAS))/E_;jj=((an/(2*np.pi)+.5)*KM).astype(int)%KM;Rm=np.full(KM,9.);np.minimum.at(Rm,jj,rr);bien=Rm<.085;ce=(jj*48//KM);Rc=np.array([np.quantile(rr[ce==c],.80) if (ce==c).sum()>5 else 0 for c in range(48)]);Rc=rellena(np.repeat(Rc[None,:,None],4,0),np.repeat((Rc>0)[None],4,0))[0,:,0];Rc=np.interp(np.arange(KM)/KM*48-.5,np.arange(-1,49),np.r_[Rc[-1],Rc,Rc[0]]);Rm=rellena(np.repeat(Rm[None,:,None],4,0),np.repeat(bien[None],4,0))[0,:,0];Rm=gaussian_filter(Rm,3,mode='wrap');ribete(l,gaussian_filter(np.maximum(Rc-.0022,Rm),KM/52,mode='wrap')*E_)      # el cordón, a la altura de la parte de fuera del borde
    M=M.copy();sm=s0+(np.arange(HM)+.5)/HM*(s1-s0);w=(1-ss((sm-.1455)/.016))[:,None];den=1-ss((sm-.1440)/.004)[:,None];M[...,0]=np.maximum(M[...,0],np.maximum(Rm+.0010,gaussian_filter(Rc,KM/52,mode='wrap')-.0030)[None])*w*(1-den)+(Rm[None]-.0040)*den+M[...,0]*(1-w)*(1-den);M[...,0]=gaussian_filter(M[...,0],(.8,1.),mode=('nearest','wrap'))
    v=np.linspace(0,1,H);sv=s0+v*(sf-s0);a=np.arange(K)/K*2*np.pi-np.pi;i=np.clip((sv-s0)/(s1-s0)*HM-.5,0,fin-.5);j=((a/(2*np.pi)+.5)*KM-.5)%KM
    i0=np.floor(i).astype(int);i1=np.minimum(i0+1,fin);j0=np.floor(j).astype(int);j1=(j0+1)%KM;fi=(i-i0)[:,None,None];fj=(j-j0)[None,:,None];Q=(M[i0][:,j0]*(1-fj)+M[i0][:,j1]*fj)*(1-fi)+(M[i1][:,j0]*(1-fj)+M[i1][:,j1]*fj)*fi
    R=Q[...,0]*E_;xm=np.interp(sv,[s0,.1443,sf],[E_*s0,E_*.1443,FIN]);t=ss((xm-E_*.1443)/.055);k=1-(1-ANCHO)*t;yc=YB-ATRAS*(1-t);R=R*k[:,None]
    P=np.stack([np.repeat((CX+SG[l]*xm)[:,None],K,1),yc[:,None]+R*np.cos(a)[None],ZB+R*np.sin(a)[None]],-1);return P,Q[...,1:],xm
def malla(l,H,K,remate):
    P,C,xm=superficie(l,H,K);ext=[];ce=[]
    if remate:                                      # el puño, vuelto hacia dentro, para que no se vea hueco
        fin=P[-1];c=np.array([fin[0,0],YB,ZB]);d=fin-c
        for q,dx,o in((.93,.006,1.),(.80,.004,.7),(.66,-.006,.35),(.60,-.050,.05)):ext.append(c+d*q*[0,1,1]+[SG[l]*dx,0,0]);ce.append(C[-1]*o)
        P=np.concatenate([P,np.array(ext)]);C=np.concatenate([C,np.array(ce)])
    H=len(P);v=np.linspace(0,1,H)
    if remate:v=np.r_[np.linspace(0,.90,H-4),.92,.94,.965,.995]
    P2=np.concatenate([P,P[:,:1]],1);C2=np.concatenate([C,C[:,:1]],1);K1=K+1;V=P2.reshape(-1,3);id_=np.arange(H*K1).reshape(H,K1);a,b=id_[:-1,:-1].ravel(),id_[:-1,1:].ravel();c,d=id_[1:,1:].ravel(),id_[1:,:-1].ravel();F=np.c_[a,b,c,d] if SG[l]>0 else np.c_[a,d,c,b]
    U=np.stack(np.meshgrid(np.linspace(0,1,K1),1-v),-1).reshape(-1,2);return V,F,U[F].reshape(-1,2),C2.reshape(-1,3),U
def hacia_fuera(V,F):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);c=V[F].mean(1);return ((c-[0,YB,ZB])*[0,1,1]*n).sum()>0
def lino(l,m,H=20):                                    # el color de cada píxel, de la textura del modelo: así se ve la trama de la tela
    z=np.load(f'{S}/r/ro_manga_{l}.npz');M,fin,s0,s1=z['M'][...,0],int(z['fin']),float(z['s0']),float(z['s1']);HM,KM=M.shape;sf=s0+(fin+.2)/HM*(s1-s0);v,u=(np.argwhere(m)+.5).T/TAM;c=np.maximum(np.interp(v,[.90,.92,.94,.965,.995],[1,1,.7,.35,.05]),.05);s=s0+np.minimum(v/.90,1)*(sf-s0);a=u*2*np.pi-np.pi
    r=map_coordinates(np.c_[M,M[:,:1]],[np.clip((s-s0)/(s1-s0)*HM-.5,0,fin-.5),((a/(2*np.pi)+.5)*KM-.5)%KM],order=1);n=np.stack([np.zeros(len(a)),np.cos(a),np.sin(a)],1);P=np.c_[s*SG[l],YA+r*n[:,1],ZA+r*n[:,2]]
    o=np.load(S+'/r/obj_cuerpo.npz');V,F,C=o['V'],o['F'],o['C'];U=lee('cuerpo')['U'];k=(V[:,0]*SG[l]>.125)&(V[:,0]*SG[l]<.305)&(C[:,0]>.10)&(C[:,1]>C[:,0]*.55)&(C[:,2]>C[:,0]*.35);f=k[F].all(1);fu=Fuente(V,F[f]);j,w,_=fu.busca(P,n,k=8);t=toma(textura('cuerpo'),(U[f][j]*w[...,None]).sum(1));h=np.median(t,0);L=t.sum(1,keepdims=True)/h.sum();k=np.clip((.80-t[:,1:2]/np.maximum(t[:,:1],1e-5))/.10,0,1);t=t*(1-k)+h*np.maximum(L,.55)*k;x=np.zeros(m.shape+(3,));x[m]=t*c[:,None];return x      # en los pliegues trae el tono de la piel
if __name__=='__main__':
    for l in('Right','Left'):
        Vd,Fd,_,Cd,_=malla(l,150,360,True);V,F,U,_,_=malla(l,20,36,True)
        if not hacia_fuera(V[:20*37],F[:19*36]):
            F=F[:,::-1];U=U.reshape(-1,4,2)[:,::-1].reshape(-1,2);Fd=Fd[:,::-1]
        # normales sin costura
        n=normales3(V,np.concatenate([F[:,:3],F[:,[0,2,3]]]));q=n.reshape(-1,37,3);m=q[:,0]+q[:,-1];q[:,0]=q[:,-1]=m/np.linalg.norm(m,axis=1,keepdims=True)
        _,r,m,_=hornea(Vd,Fd,Cd,V,F,U,TAM,peso=.004,Nl=q.reshape(-1,3));guarda(sangra(lino(l,m)*1.05,m),f'{S}/../texturas/manga_{l}.jpg',90);normal_img(sangra(r,m),f'{S}/../texturas/manga_{l}_relieve.jpg',90);np.savez(f'{S}/r/manga_{l}.npz',V=V,F=F,U=U);print(l,len(V),'puntos',len(F)*2,'triángulos; de',round(V[:,0].min(),3),'a',round(V[:,0].max(),3))
