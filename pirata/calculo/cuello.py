# El cuello y el pecho, de una sola piel: sube desde el escote hasta debajo de la barba. De paso abre el cuello de la camisa lo justo para que la barba quepa.
# -> r/pz_Cuello.npz y r/ropa_abierta.npz (los puntos de la ropa, ya apartados)
import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve
from scipy.ndimage import binary_dilation,gaussian_filter,distance_transform_edt
from scipy.spatial import cKDTree
from cine import S,B
from colores import PIEL
from hornea_np import normales3
from piezas import pesos_tronco
from visible import direcciones
from web_piezas import NUCA
X0,YC=-.0225,.055                                    # el eje del cuello, de pie: todo se mide a su alrededor (vuelta, 0 = delante; radio; altura)
BASE=np.array([X0,.0425,-.0934])                       # donde se dobla el cuello
K_,H_,Z0,Z1=144,125,-.205,.043                         # la rejilla con la que se calcula
FI=(np.arange(K_)/K_*2-1)*np.pi;ZS=np.linspace(Z0,Z1,H_)
ss=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
tri=lambda F:F if F.shape[1]==3 else np.r_[F[:,:3],F[F[:,3]>=0][:,[0,2,3]]]
def polar(P):return np.arctan2(P[:,0]-X0,P[:,1]-YC),np.hypot(P[:,0]-X0,P[:,1]-YC)
def celda(f,z):return np.clip(np.round((z-Z0)/(Z1-Z0)*(H_-1)).astype(int),0,H_-1),np.round((f/np.pi+1)/2*K_).astype(int)%K_
def muestras(V,F,paso=.0016):                          # puntos repartidos por las caras
    T=tri(F);p=V[T];n=np.clip(np.ceil(np.max([np.linalg.norm(p[:,i]-p[:,j],axis=1) for i,j in((0,1),(1,2),(2,0))],0)/paso).astype(int),1,60);o=[];c=[]
    for m in np.unique(n):i=np.flatnonzero(n==m);g=np.array([(a,b) for a in range(m+1) for b in range(m+1-a)])/m;w=np.c_[1-g.sum(1),g];o.append(np.einsum('gk,nkd->ngd',w,p[i]).reshape(-1,3));c.append(np.repeat(i,len(g)))
    return np.concatenate(o),np.concatenate(c)
def eje(u,a):u=np.asarray(u,float);U=np.array([[0,-u[2],u[1]],[u[2],0,-u[0]],[-u[1],u[0],0]]);return np.eye(3)+np.sin(a)*U+(1-np.cos(a))*U@U
def postura(V,W,baja=0,gira=0):                        # lo que hace el juego al mover la cabeza: el cuello pone 0,4 y la cabeza lo demás (vida.js)
    R=B['Head']['R'];g=lambda a,b:eje(R[:,1],np.radians(b))@eje(R[:,0],np.radians(a));N=g(baja*.4,gira*.42);T=N@g(baja*.6,gira*.58);Hn=BASE+N@(NUCA-BASE);return ((V-NUCA)@T.T+Hn)*W['Head'][:,None]+((V-BASE)@N.T+BASE)*W['Neck'][:,None]+V*W['Spine2'][:,None]
def carga():
    z=np.load(S+'/r/pz_Cabeza.npz',allow_pickle=True);Vc,Fc=z['V'].astype(float),z['F'][z['M']==0];W={str(k):z['W'][:,i] for i,k in enumerate(z['K'])};t=np.load(S+'/r/ho_tronco.npz');return Vc,Fc,W,t['V'].astype(float),t['F']
# ---- 1. la camisa: por donde pasa la barba al agacharse, hacia dentro
def abre(Vc,Fc,W,Vr,Fr,margen=.0025,tope=.022):
    barba=(Vc[:,1]>.085)&(Vc[:,2]<.045)&(np.abs(Vc[:,0]-X0)<.115);f=Fc[barba[Fc].all(1)];lim=np.full((H_,K_),9.)
    for baja,gira in((0,0),(3,0),(6,0),(4,20),(4,-20),(2,38),(2,-38)):          # por fuera de la barba, en estas posturas
        P,_=muestras(postura(Vc,W,baja,gira),f,.0022);fi,r=polar(P);k=(P[:,2]>Z0)&(P[:,2]<Z1)&(np.abs(fi)<1.9);i,j=celda(fi[k],P[k,2]);m=np.zeros((H_,K_));np.maximum.at(m,(i,j),r[k]);lim=np.where(m>0,np.minimum(lim,m),lim)
    fi,r=polar(Vr);i,j=celda(fi,Vr[:,2]);d=r-(lim[i,j]-margen);d=np.where((lim[i,j]<9)&(Vr[:,2]>-.15)&(Vr[:,1]>.05)&(d>0)&(d<.045),np.minimum(d,tope),0);q=np.flatnonzero(d>0)
    print('camisa:',len(q),'puntos estorban a la barba, hasta %.0f mm'%(d.max()*1000));cerca=np.linalg.norm(Vr-[X0,.11,-.06],axis=1)<.16;D=np.zeros(len(Vr))
    if len(q):
        c=np.flatnonzero(cerca);D[c]=(d[q][None]*np.exp(-(np.linalg.norm(Vr[c][:,None]-Vr[q][None],axis=2)/.020)**2/2)).max(1);e=np.unique(np.sort(np.r_[Fr[:,[0,1]],Fr[:,[1,2]],Fr[:,[2,0]]],1),axis=0);A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(len(Vr),)*2).tocsr();A=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
        for _ in range(6):D=np.maximum(d,.5*D+.5*(A@D))
    u=np.c_[Vr[:,0]-X0,Vr[:,1]-YC]/np.maximum(r,1e-6)[:,None];V=Vr.copy();V[:,:2]-=u*D[:,None];V[:,2]-=.25*D;return V
def filo(Vc,Fc):                                       # por dónde acaba la cabeza en cada vuelta: la barba por delante y la piel de debajo de las orejas por los lados (radio y altura)
    from web_risa import lazos
    P=Vc[max(lazos(Fc),key=len)];fi,r=polar(P);k=(r<.10)&(np.abs(fi)<np.radians(106));fi,r,z=fi[k],r[k],P[k,2];de=ss((np.abs(FI)-np.radians(60))/.12)[:,None]
    w=np.exp(-((FI[:,None]-fi[None])/.055)**2/2+de*r[None]/.0016)+1e-12*np.exp(de*r[None]/.0016);w/=w.sum(1,keepdims=True);return gaussian_filter(w@r,1.,mode='wrap'),w@z      # por los lados, lo más de fuera
def color_cabeza():                                    # de la textura a sus puntos
    from PIL import Image
    z=np.load(S+'/r/pz_Cabeza.npz',allow_pickle=True);im=np.asarray(Image.open(S+'/../texturas/cabeza.jpg').convert('RGB')).astype(float)/255;im=np.where(im<=.04045,im/12.92,((im+.055)/1.055)**2.4);h,w=im.shape[:2];U=z['U'];c=im[np.clip(((1-U[:,1])*h).astype(int),0,h-1),np.clip((U[:,0]*w).astype(int),0,w-1)];f=z['F'].ravel();n=np.maximum(np.bincount(f,minlength=len(z['V'])),1);return np.stack([np.bincount(f,c[:,i],len(z['V'])) for i in range(3)],1)/n[:,None]
# ---- 2. la piel: radio en cada vuelta y altura, a partir del escote del modelo y de un cuello redondo que llega justo al filo de la cabeza, unidos sin arista
def piel(Vr,Fr,rf,zf):
    e=np.load(S+'/r/ro_escote.npz')['V'];fi,r=polar(e);k=(e[:,2]>Z0+.004)&(e[:,2]<-.055)&(np.abs(e[:,0]-X0)<.062)&(np.abs(fi)<1.1);i,j=celda(fi[k],e[k,2]);n=np.zeros((H_,K_));R=np.zeros((H_,K_));np.add.at(n,(i,j),1);np.add.at(R,(i,j),r[k]);dato=n>0;R[dato]/=n[dato]
    lleno=binary_dilation(dato,iterations=2);peso=np.where(dato,1.,0.);dentro=distance_transform_edt(lleno);peso*=np.where(dentro>2.5,1.,.15)      # el filo del escote se dobla hacia la camisa: cuenta menos
    F_,Z_=np.meshgrid(FI,ZS);co,se=np.cos(F_),np.abs(np.sin(F_));lado=ss((np.abs(F_)-.95)/.55)
    # el cuello: por delante queda justo detrás de la barba; por los lados tapa por fuera, un pelo, el final de la piel de la cabeza, y luego se mete dentro. Abajo se ensancha hacia los hombros, por debajo del chaleco
    af=np.abs(F_);de=ss((af-np.radians(64))/.12);cab=1-ss((af-np.radians(98))/.20);ext=rf[None]+(.0036*de-.003);den=1/np.sqrt((se/.066)**2+(co/np.where(co>0,.0515,.0610))**2);dz_=Z_-zf[None]
    col=den+(np.minimum(ext,ext-.007*ss((dz_-.007)/.010))-den)*cab*(1-ss((dz_-.010)/.030));bajo=.012*ss((-.030-Z_)/.030)+.030*ss((-.056-Z_)/.034);col=col+bajo*lado*(1-cab*.6)
    wc=np.where((np.abs(dz_)<.005)&(cab>.5),2.,0.)*np.where(af<.6,.25,1.);wc=np.maximum(wc,np.where(Z_>np.where(cab>.5,zf[None]+.006,-.028),.5,0.));wc=np.maximum(wc,.03*lado*(Z_<=-.045))
    # la ropa: la piel va siempre por debajo
    P,_=muestras(Vr,Fr);f2,r2=polar(P);k=(np.abs(f2)<1.25)&(P[:,2]>Z0)&(P[:,2]<-.02)&(P[:,1]>.075)&(r2>.045)&(r2<.125);i,j=celda(f2[k],P[k,2]);T=np.full((H_,K_),9.);np.minimum.at(T,(i,j),r2[k]);T=np.minimum.reduce([T]+[np.roll(np.roll(T,a,0),b,1) for a in(-1,0,1) for b in(-1,0,1)]);T=T-.0028
    N=H_*K_;id_=np.arange(N).reshape(H_,K_);dz=(ZS[1]-ZS[0]);dx=.07*2*np.pi/K_;fil,cl,v=[],[],[];m=0
    for d,h in((1,dx),(0,dz)):                       # segundas diferencias, a lo ancho y a lo alto
        a=np.roll(id_,1,1) if d else np.r_[id_[:1],id_[:-1]];b=np.roll(id_,-1,1) if d else np.r_[id_[1:],id_[-1:]];q=np.ones((H_,K_),bool)
        if not d:q[[0,-1]]=False
        L=sp.coo_matrix((np.r_[np.ones(q.sum()),np.ones(q.sum()),-2*np.ones(q.sum())]/h**2*1e-4,(np.tile(np.arange(q.sum()),3),np.r_[a[q],b[q],id_[q]])),(q.sum(),N));fil.append(L)
    L=sp.vstack(fil).tocsr();Q=(L.T@L);x=None;pt=np.zeros((H_,K_));Rt=np.zeros((H_,K_))
    for vuelta in range(7):
        w=(peso*3+wc+pt*30).ravel();y=(peso*3*R+wc*col+pt*30*Rt).ravel();x=spsolve((Q+sp.diags(w+1e-6)).tocsc(),y+1e-6*col.ravel()).reshape(H_,K_);mal=x>T+.0004
        if vuelta<6:Rt=np.where(mal|(pt>0),np.minimum(T,9),0);pt=np.where(mal|(pt>0),1.,0.)
    print('piel: se queda del escote a %.1f mm (media); la ropa la toca en %d celdas, y se mete en ella hasta %.1f mm'%(np.abs(x-R)[dentro>2.5][dato[dentro>2.5]].mean()*1000,(pt>0).sum(),max(0,(x-T-.0004)[mal].max()*1000 if mal.any() else 0)));return x,lleno
def rejilla(x,lleno):                                  # la malla de verdad: más fina por delante
    a=np.radians(62);f=np.r_[np.linspace(-a,a,29),np.linspace(a,2*np.pi-a,23)[1:-1]];f=(f+np.pi)%(2*np.pi)-np.pi;z=np.r_[np.linspace(Z0+.004,-.03,38),np.linspace(-.03,Z1,13)[1:]];z=np.sort(z);fj=(f/np.pi+1)/2*K_;zi=(z-Z0)/(Z1-Z0)*(H_-1);j0=np.floor(fj).astype(int);i0=np.clip(np.floor(zi).astype(int),0,H_-2);u,v=(fj-j0)[None],(zi-i0)[:,None];g=lambda A:(A[i0][:,j0%K_]*(1-u)+A[i0][:,(j0+1)%K_]*u)*(1-v)+(A[i0+1][:,j0%K_]*(1-u)+A[i0+1][:,(j0+1)%K_]*u)*v
    r=g(gaussian_filter(x,(.7,.7),mode=('nearest','wrap')));V=np.stack([X0+r*np.sin(f)[None],YC+r*np.cos(f)[None],np.repeat(z[:,None],len(f),1)],-1);ve=g(binary_dilation(lleno,iterations=7).astype(float))>.3;ve|=(z[:,None]>-.092);n=len(f);id_=np.arange(len(z)*n).reshape(-1,n);b=np.roll(id_,-1,1);F=np.stack([id_[:-1],b[:-1],b[1:],id_[1:]],-1).reshape(-1,4);F=F[ve.ravel()[F].any(1)];V=V.reshape(-1,3);us=np.unique(F);re=np.full(len(V),-1);re[us]=np.arange(len(us));V,F=V[us],re[F]
    c=V[F].mean(1);nn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);return V,(F if ((c-[X0,YC,0])*[1,1,0]*nn).sum()>0 else F[:,::-1])
def pesos_piel(V,zf):                                  # abajo va con el pecho, como la camisa que tiene al lado; hacia arriba, con el cuello, y por los lados llega ya con la cabeza, que ahí tiene su piel
    z=V[:,2];fi,_=polar(V);l=ss((np.abs(fi)-.85)/.32);m=np.interp(fi,FI,zf);m=np.where(np.abs(fi)>np.radians(100),-.005,m);a=ss((z+.082)/.062)*(1-l)+ss((z+.112)/.060)*l;b=ss((z+.022)/.050)*(1-l)+ss((z-m+.052)/.044)*l;o={k:v*(1-a) for k,v in pesos_tronco(V).items()};o['Neck']=a*(1-b);o['Head']=a*b;return o
def sombra(V,N,tapan,n=64,px=.0032,tol=.008):          # parte del cielo que ve cada punto, con lo que haya alrededor
    P=np.r_[V,tapan];s=np.zeros(len(V));w=np.zeros(len(V));c0=P.mean(0);L=np.linalg.norm(P-c0,axis=1).max()+.01;m=int(2*L/px)+1
    for d in direcciones(n,-.75):
        a=np.cross(d,[0,0,1.] if abs(d[2])<.9 else [0,1.,0]);a/=np.linalg.norm(a);b=np.cross(d,a);q=P-c0;id_=((q@a+L)/px).astype(int)*m+((q@b+L)/px).astype(int);h=q@d;Z=np.full(m*m,-9.);np.maximum.at(Z,id_,h);c=np.maximum(N@d,0);s+=c*(h[:len(V)]>Z[id_[:len(V)]]-tol);w+=c
    return s/np.maximum(w,1e-9)
def main():
    Vc,Fc,W,V0,Fr=carga();Vr=abre(Vc,Fc,W,V0,Fr);np.savez_compressed(S+'/r/ropa_abierta.npz',V=Vr);print('camisa: se aparta hasta %.0f mm'%(np.linalg.norm(Vr-V0,axis=1).max()*1000))
    rf,zf=filo(Vc,Fc);x,lleno=piel(Vr,Fr,rf,zf);V,F=rejilla(x,lleno);N=normales3(V,tri(F));tapa=np.r_[muestras(Vr,Fr[Vr[Fr][:,:,2].max(1)>-.26],.003)[0],muestras(Vc,Fc,.003)[0]];ao=sombra(V,N,tapa);e=np.unique(np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]],1),axis=0);A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(len(V),)*2).tocsr();A=sp.diags(1/np.asarray(A.sum(1)).ravel())@A
    for _ in range(3):ao=.5*ao+.5*(A@ao)
    ao=.64+.36*np.clip(ao*1.25,0,1);C=PIEL*np.stack([ao**.8,ao,ao**1.05],1);Wp=pesos_piel(V,zf)
    # junto a las orejas, del color que trae la cabeza
    cc=color_cabeza();fi,r=polar(Vc);k=np.flatnonzero((cc[:,0]>.10)&(cc[:,1]<.62*cc[:,0])&(cc[:,2]<.45*cc[:,0])&(Vc[:,2]<.012)&(r>.072)&(np.abs(fi)>np.radians(62))&(np.abs(fi)<np.radians(108)));d,i=cKDTree(Vc[k]).query(V,k=8);w=1/(d+.003)**2;w/=w.sum(1,keepdims=True);q=np.exp(-(d[:,0]/.022)**2)[:,None];C=C*(1-q)+(cc[k][i]*w[...,None]).sum(1)*q
    K=[k for k in Wp if Wp[k].max()>1e-4];np.savez_compressed(S+'/r/pz_Cuello.npz',V=V,F=F,K=np.array(K),W=np.stack([Wp[k] for k in K],1),C=C,M=np.zeros(len(F),int));print('cuello:',len(V),'puntos,',len(F)*2,'triángulos; sombra media',ao.mean().round(2))
if __name__=='__main__':main()
