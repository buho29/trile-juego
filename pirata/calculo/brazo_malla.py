# Piel de los brazos y las manos, en la pose de reposo del esqueleto nuevo (brazos en T), con pesos para los huesos de ayuda
import numpy as np,json
from cine import S,u,B,ZT,m2q
from manos_ver import lee
from mano_datos import FORMA,DEDOS,normales
from mano import deforma
LA,LF=.251,.270;SG={'Right':1.,'Left':-1.};ss=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
RT=np.array([0,.2,.35,.5,.65,.8,.92,1.]);RR=np.array([.0500,.0510,.0490,.0455,.0408,.0362,.0332,.0316])     # grosor del antebrazo, del codo a la muñeca
def bisagra(So,E,W,l):
    y=u(E-So);yf=u(W-E);h=u(np.cross(y,yf))*SG[l];z=-h;return np.c_[np.cross(y,z),y,z],np.c_[np.cross(yf,z),yf,z],np.degrees(np.arccos(np.clip(y@yf,-1,1)))
def brazos(base='baseB',ver=False):
    z,g,b,F=lee(base);X,H,T=deforma(z,**FORMA);M=np.array([-1.,-1.,1.]);X,H,T=X*M,H*M,T*M;K=list(z['K']);W=z['W']/np.maximum(z['W'].sum(1,keepdims=True),1e-9);Z=np.load(S+'/r/mano_nueva.npz');o={}
    ul=z['U'];ini=np.cumsum([0]+[int((f>=0).sum()) for f in z['F4']]);ok=np.array([all(b[i] for i in f if i>=0) for f in z['F4']])
    F4=z['F4'][ok];U4=[ul[ini[i]:ini[i+1]] for i in np.flatnonzero(ok)]
    for lc,l in(('L','Left'),('R','Right')):
        ix=lambda n:K.index(f'{n}.{lc}');So,E=H[ix('upperarm01')],H[ix('lowerarm01')];Wm=H[ix('wrist')];Rh=Z[l+'_Rh']
        Ra,Rf,fl=bisagra(So,E,Wm,l)
        wu=W[:,[ix('upperarm01'),ix('upperarm02'),ix('shoulder01')]].sum(1);wf=W[:,[ix('lowerarm01'),ix('lowerarm02')]].sum(1);dd=[ix(f'finger{f}-{j}') for f in range(1,6) for j in(1,2,3)];wh=W[:,ix('wrist')]+sum(W[:,ix(f'metacarpal{m}')] for m in(1,2,3,4));wd=W[:,dd]
        S0=B[l+'Arm']['p'].copy();ax=np.array([SG[l],0,0]);Rt=np.c_[np.cross(ax,[0,0,-1.]),ax,[0,0,-1.]];a=np.radians(fl);yf=np.array([SG[l]*np.cos(a),np.sin(a),0]);Rft=np.c_[np.cross(yf,[0,0,-1.]),yf,[0,0,-1.]];E0=S0+ax*LA;W0=E0+yf*LF      # brazo hacia el lado, con la bisagra vertical y el codo doblado como en este cuerpo
        la,lf=np.linalg.norm(E-So),np.linalg.norm(Wm-E);Q0=Rf.T@Rh                                                   # la mano respecto al antebrazo, como la tiene este cuerpo
        # grosor del antebrazo
        q=(X-E)@Rf;t=q[:,1]/lf;r=np.hypot(q[:,0],q[:,2]);bn=np.linspace(0,1,11);rm=np.array([np.median(r[(np.abs(t-c)<.06)&(wf>.35)&b]) for c in bn]);k=np.interp(np.clip(t,0,1),RT,RR)/np.interp(np.clip(t,0,1),bn,rm)
        if ver:print(l,'codo doblado en reposo',round(fl),'° | radio antes mm',(rm*1000).round(),'| largo',round(la,3),round(lf,3),'| torsión de la mano',np.degrees(2*np.arctan2(m2q(Q0)[2],m2q(Q0)[0])).round())
        k=1+(k-1)*(1-.75*ss((t-.90)/.16));k=np.where(t<0,1+(k-1)*(1-ss(-t/.35)),k)
        # cada parte, rígida a su sitio
        def af(P,Rm,Om,Rn,On,esc):return ((P-Om)@Rm*esc)@Rn.T+On
        gr=np.c_[k,np.ones(len(X)),k]
        Vu=af(X,Ra,So,Rt,S0,np.array([1.,LA/la,1.])*np.c_[np.where(t<0,k,1),np.ones(len(X)),np.where(t<0,k,1)]);Vf=af(X,Rf,E,Rft,E0,np.array([1.,LF/lf,1.])*gr);R0=Rft@Q0;kh=1+(k-1)*(1-ss((t-.90)/.16));Vh=((X-Wm)@Rh)@R0.T+W0
        s=np.maximum(wu+wf+wh+wd.sum(1),1e-9);V=(Vu*wu[:,None]+Vf*wf[:,None]+Vh*(wh+wd.sum(1))[:,None])/s[:,None]
        # pesos: brazo, codo (medio giro), antebrazo, dos de torsión, mano y dedos
        tt=np.clip(((V-E0)@yf)/LF,-1,2);P={}
        wb,wc,wa=wu/s,0*wu,wf/s
        c=1-np.abs(2*wa/np.maximum(wa+wb,1e-9)-1);c=ss(c)*(wa+wb);P[l+'Arm']=np.where(wa<wb,wa+wb-c,0);P[l+'ForeArm']=np.where(wa<wb,0,wa+wb-c);P['aux_'+l+'Codo']=c
        f=P.pop(l+'ForeArm');a1=np.interp(tt,[.12,.50,.88],[0,1,0]);a2=np.interp(tt,[.50,.88],[0,1]);P[l+'ForeArm']=f*(1-a1-a2);P['aux_'+l+'Ante1']=f*a1;P['aux_'+l+'Ante2']=f*a2
        P[l+'Hand']=wh/s
        for i,(f_,j) in enumerate((f_,j) for f_ in DEDOS for j in(1,2,3)):P[f'{l}Hand{f_}{j}']=wd[:,i]/s
        # solo lo que se ve: del borde de la manga para abajo
        d=(V-S0)@ax;vis=(s>.5)&(d>LA*.55);fv=np.array([all(vis[i] for i in f if i>=0) for f in F4]);us=np.unique(F4[fv][F4[fv]>=0]);re=-np.ones(len(X),int);re[us]=np.arange(len(us));Fs=np.where(F4[fv]>=0,re[F4[fv]],-1)
        o[l]=dict(V=V[us],F=Fs,U=np.concatenate([U4[i] for i in np.flatnonzero(fv)]),W={k_:v[us] for k_,v in P.items()},S0=S0,E0=E0,W0=W0,Rt=Rt,Rf=Rft,R0=R0,Q0=Q0,flex=a,J=((Z[l+'_J'])@R0.T+W0),A=np.einsum('ij,fpjk->fpik',R0,Z[l+'_A']),una=np.isin(us,g['fingernails']))
    return o
if __name__=='__main__':
    np.set_printoptions(suppress=True);o=brazos(ver=True)
    for l,m in o.items():print(l,len(m['V']),'puntos',len(m['F']),'caras; caja',m['V'].min(0).round(3),m['V'].max(0).round(3),'peso total',sum(m['W'].values()).min().round(3),sum(m['W'].values()).max().round(3))
    import pickle;pickle.dump(o,open(S+'/r/brazos.pkl','wb'))
