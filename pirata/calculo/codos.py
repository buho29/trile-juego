# Elige el giro del codo (y unos grados de giro de cada mano alrededor de su vaso) para que los brazos gordos no toquen vasos, mesa ni el otro brazo
import pickle,time
from scipy.ndimage import gaussian_filter1d as gf
from brazos import *
from sobra_f import dv
RT=np.array([.05,.2,.35,.5,.65,.8,.92,1.]);RR=np.array([.047,.047,.045,.042,.038,.034,.032,.031]);HT=np.array([.03,.06,.09]);HR=np.array([.033,.034,.033])
PHI=np.radians(np.arange(-30,101,5.));YAW=np.radians(np.arange(-20,21,4.));M2=.002
def polos(e,sg):
    o=np.zeros_like(e);o[...,0]=sg;o=o-e*(o*e).sum(-1,keepdims=True);o/=np.linalg.norm(o,axis=-1,keepdims=True);d=np.zeros_like(e);d[...,2]=-1;d=d-e*(d*e).sum(-1,keepdims=True);d-=o*(d*o).sum(-1,keepdims=True);d/=np.linalg.norm(d,axis=-1,keepdims=True);return o,d
def codos_de(So,W,sg):                       # So (n,3), W (n,k,3) -> E (n,k,p,3)
    v=W-So[:,None];L=np.minimum(np.linalg.norm(v,axis=-1),(LA+LF)*.999);e=v/np.linalg.norm(v,axis=-1,keepdims=True);ca=(LA**2+L**2-LF**2)/(2*LA*L);o,d=polos(e,sg);r=LA*np.sqrt(np.maximum(1-ca**2,0))
    return So[:,None,None]+(e*(LA*ca)[...,None])[:,:,None]+(o[:,:,None]*np.cos(PHI)[None,None,:,None]+d[:,:,None]*np.sin(PHI)[None,None,:,None])*r[:,:,None,None]
def puntos(E,W,H):                           # puntos del antebrazo y de la mano, con su radio
    W=np.broadcast_to(W[...,None,:],E.shape);y=np.broadcast_to(H[...,None,:],E.shape);a=E[...,None,:]+(W-E)[...,None,:]*RT[:,None];b=W[...,None,:]+y[...,None,:]*HT[:,None];return np.concatenate([a,b],-2)
RAD_=np.r_[RR,HR]
def coste(l,o,ks,yaws,otro=None):
    T=o['T'];sg=SG[l];So=T['P'][l+'Arm'][ks];n=len(ks);W=np.zeros((n,len(yaws),3));Hy=np.zeros_like(W)
    for j,k in enumerate(ks):
        v=o[l]['hold'][k]
        for m,y in enumerate(yaws):
            if v>=0 and y!=0:Q=Rz(y);c=o['pos'][k][v];C=q2m(o['rot'][k][v]);X=C@Q@C.T;W[j,m]=c+X@(o[l]['P'][k]-c);Hy[j,m]=X@o[l]['R'][k][:,1]
            else:W[j,m]=o[l]['P'][k];Hy[j,m]=o[l]['R'][k][:,1]
    E=codos_de(So,W,sg);P=puntos(E,W,Hy);f=(W[:,:,None]-E);f/=np.linalg.norm(f,axis=-1,keepdims=True);be=np.degrees(np.arccos(np.clip((f*Hy[:,:,None]).sum(-1),-1,1)))
    c=(be/16)**2*.8+(np.maximum(be-25,0)/4)**2
    z=E[...,2]-ZT;c+=(np.maximum(.052-z,0)/.004)**2+(np.maximum(z-.13,0)/.05)**2
    up=np.radians(35);c+=((PHI-np.radians(45))/np.radians(45))[None,None]**2*.5
    # mesa
    h=P[...,2]-ZT-RAD_;en=P[...,1]>.19;c+=((np.maximum(.001-h,0)*en/.003)**2).sum(-1)
    # tronco
    q=((P[...,0]+.019)/.215)**2+((P[...,1]-.03)/.165)**2;c+=((np.maximum(1.12-q,0)/.12)**2*(np.arange(P.shape[-2])<8)).sum(-1)
    for j,k in enumerate(ks):
        for v in range(3):
            d=dv(P[j].reshape(-1,3),o['pos'][k][v],o['rot'][k][v]).reshape(P[j].shape[:-1])-RAD_-M2
            if o[l]['hold'][k]==v:d=np.where(np.arange(len(RAD_))>=5,9,d)          # el suyo: solo cuenta el antebrazo
            c[j]+=(np.minimum(d,0)/.003).__pow__(2).max(-1)*1.5
        if otro is not None:
            a=P[j][...,None,:];D=np.linalg.norm(a-otro[j][None,None,None],axis=-1)-RAD_[:,None]-RAD_[None]-M2;c[j]+=(np.minimum(D,0)/.003).__pow__(2).max((-1,-2))*1.5
    return c,W,E,P,be
def camino(c,yaws):                          # programación dinámica en (giro de la mano, giro del codo)
    n,Y,F=c.shape;g=np.degrees;dy=(g(yaws)[:,None]-g(yaws)[None])/4;dp=(g(PHI)[:,None]-g(PHI)[None])/5;tr=(dy**2*3)[:,None,:,None]+(dp**2*.55)[None,:,None,:];tr=np.where(np.abs(dy)[:,None,:,None]>1.01,1e6,tr);tr=np.where(np.abs(dp)[None,:,None,:]>3.01,1e6,tr).reshape(Y*F,Y*F)
    ac=c[0].ravel().copy();bk=np.zeros((n,Y*F),int);yy=np.repeat(g(yaws)/20,F)**2*.05
    for i in range(1,n):t=ac[:,None]+tr;bk[i]=t.argmin(0);ac=t.min(0)+c[i].ravel()+yy
    k=ac.argmin();s=[k]
    for i in range(n-1,0,-1):k=bk[i,k];s.append(k)
    s=np.array(s[::-1]);return s//F,s%F,ac.min()
if __name__=='__main__':
    res=pickle.load(open(S+'/r/retarget.pkl','rb'));t0=time.time();sal={}
    for k,o in res.items():
        n=o['n'];ks=np.arange(n);mv=np.abs(np.diff(o['pos'],axis=0)).max((1,2))>2e-4;fr=np.flatnonzero(mv);ini,fin=(fr[0],fr[-1]+1) if len(fr) else (0,0);el={};P={}
        for vuelta in range(3):
            for l in LADOS:
                ot=P.get('Left' if l=='Right' else 'Right');yw=YAW if (o[l]['hold']>=0).any() else np.zeros(1);c,W,E,X,be=coste(l,o,ks,yw,ot);iy,ip,tot=camino(c,yw);el[l]=(iy,ip,yw);P[l]=X[ks,iy,ip];el[l+'c']=(tot,be[ks,iy,ip].max(),W[ks,iy],E[ks,iy,ip])
        sal[k]={}
        for l in LADOS:
            iy,ip,yw=el[l];y=gf(yw[iy],2.5);p=gf(PHI[ip],2.5);sal[k][l]=dict(yaw=y,phi=p);u_=slice(ini,fin+1)
            print(f"{k:11s} {l:5s} coste {el[l+'c'][0]:6.0f} | giro mano {np.degrees(y[u_]).min():4.0f}..{np.degrees(y[u_]).max():4.0f} codo {np.degrees(p[u_]).min():4.0f}..{np.degrees(p[u_]).max():4.0f} | muñeca hasta {el[l+'c'][1]:3.0f}")
    pickle.dump(sal,open(S+'/r/codos.pkl','wb'));print(f'{time.time()-t0:.0f}s')
