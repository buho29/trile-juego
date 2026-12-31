# El cuello, el pecho y la camisa, tal como los trae el busto que sonríe, en una pieza con la cabeza. Antes se tiraban y se hacía un cuello liso: se notaba la cabeza pegada. Lo lanza cuello.ps1, por pasos:
#   separa: los corta del busto, los asienta sobre la ropa y añade lo que falta (la tela que sigue bajo la correa y el galón, y la vuelta por detrás) -> r/cu_denso.npz; y la ropa, con ellos encima -> r/ro_puesto.npz
#   cose: el cuello ligero, unido punto a punto al filo de la cabeza ligera -> r/li_cuello.npz
#   viste: su textura -> ../texturas/cuello*.jpg
#   une: los pesos, y una sola malla con la cabeza, en la postura de reposo -> r/pz_Cabeza.npz
import numpy as np,sys,json,time
import scipy.sparse as sp
from scipy.sparse.linalg import splu,spsolve
from scipy.sparse.csgraph import connected_components,maximum_flow,breadth_first_order
from scipy.spatial import cKDTree
from cine import S
from cartas import vecinas
from detalle import Fuente,normales_punto,toma
from web_cabeza import metros
from web_piezas import K,HACIA,EJE,de_pie
from web_prep import textura,lee
from web_risa import lazos
from colores import dentro_de,lum
ss=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
def piezas_de(a,b,k):
    q=k[a]&k[b];_,c=connected_components(sp.coo_matrix((np.ones(q.sum()),(a[q],b[q])),(len(k),)*2),False);c=c.copy();c[~k]=-1;return c,np.bincount(c[k],minlength=c.max()+1)
def recorta():
    """Qué caras del busto son piel del cuello o tela de la camisa: el corte más barato entre lo que tiene su color y lo que no, que prefiere ir por los pliegues"""
    z=np.load(S+'/r/obj_wsonrisa.npz');X=metros(z['V'].astype(float))*[-1,1,1]*K;F=z['F'][:,::-1];C=z['Cc'].astype(float);cab=np.zeros(len(X),bool);cab[np.load(S+'/r/wc_sonrisa.npz')['ids']]=True
    x,y,h=X.T;q=((h<-.045)&(np.abs(x)<.135)&(y>-.115))[F].all(1)&~cab[F].all(1);f=F[q];us=np.unique(f);re=np.full(len(X),-1);re[us]=np.arange(len(us));P,T,C,cab,U=X[us],re[f],C[q],cab[us],lee('sonrisa')['U'][q]
    r=np.maximum(C[:,0],1e-5);g=C[:,1]/r;b=C[:,2]/r;s=b/np.maximum(g,1e-5);tela=ss((g-.50)/.10)*ss((s-.46)/.08)*ss((C[:,0]-.16)/.14);piel=ss((.60-g)/.06)*ss((s-.38)/.05)*ss((C[:,0]-.27)/.08);p=np.clip(np.maximum(tela,piel),.02,.98)
    c=P[T].mean(1);n=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);ar=np.linalg.norm(n,axis=1);n/=ar[:,None]+1e-15;m=len(T);a,b_,e=vecinas(T);largo=np.linalg.norm(P[e[:,0]]-P[e[:,1]],axis=1);hondo=np.maximum(((c[b_]-c[a])*n[a]).sum(1)/np.maximum(np.linalg.norm(c[b_]-c[a],axis=1),1e-9),0)
    lo=np.log(p/(1-p));w=largo/largo.mean()*np.exp(-(hondo/.12)**2)*np.exp(-((lo[a]-lo[b_])/2)**2)+.02;u=lo*ar/ar.mean()*.55
    u[(cKDTree(P[cab&(y[us]>-.080)&(np.abs(x[us])<.088)]).query(c,distance_upper_bound=.008)[0]<.0075)&(c[:,1]>-.080)&(np.abs(c[:,0])<.088)]=6      # el filo de la barba y lo que tiene pegado
    ax=np.abs(c[:,0]);u[(ax>.050)&(ax<.090)&(c[:,1]>-.105)&(c[:,1]<-.015)&(c[:,2]>-.170)&(c[:,2]<-.080)&(C[:,0]>.04)&(g<.36)&(s<.62)]=3       # el fondo del pliegue entre el cuello y la camisa, que está a oscuras
    u[(c[:,2]<-.262)&(p<.5)]=-3;fondo=(c[:,2]<-.284)|((c[:,2]<-.262)&(n[:,2]<-.55));u[fondo]=-9                      # la tapa plana de debajo del busto
    E=2000;W=(w*E*.9).astype(np.int32);cap=lambda v:(np.clip(v,0,60)*E).astype(np.int32);i=np.arange(m);A=sp.csr_matrix((np.r_[W,W,cap(u),cap(-u)],(np.r_[a,b_,np.full(m,m),i],np.r_[b_,a,i,np.full(m,m+1)])),(m+2,)*2,dtype=np.int32);R=A-maximum_flow(A,m,m+1).flow;R.data=np.maximum(R.data,0);R.eliminate_zeros();N=np.zeros(m+2,bool);N[breadth_first_order(R,m,return_predecessors=False)]=True;N=N[:m]
    co,t=piezas_de(a,b_,N);N=co==t.argmax();co,t=piezas_de(a,b_,~N&~fondo);N|=(co>=0)&(t[np.maximum(co,0)]<900)&~fondo;N&=~((np.abs(c[:,0])<.03)&(c[:,1]<.03)&(c[:,2]>-.19)&(c[:,2]<-.12)&(C[:,0]<.33)&~cab[T].any(1)&(c[:,2]<c[cab[T].any(1)&(np.abs(c[:,0])<.03)][:,2].min()-.006));co,t=piezas_de(a,b_,N);N=co==t.argmax()          # solo el trozo grande, sin agujeros y sin la mota de la punta de la barba, que en el busto toca el pecho
    f=T[N];us=np.unique(f);re=np.full(len(P),-1);re[us]=np.arange(len(us));k=np.bincount(f.ravel(),minlength=len(P));tel=np.bincount(f.ravel(),np.repeat(tela[N],3),len(P))/np.maximum(k,1);return P[us]+HACIA+EJE,re[f],U[N],cab[us],tel[us]
def tapa_huecos(V,F,U,tope=400):                       # los agujeros de dentro (la punta de la barba, que tocaba el pecho, y motas): un abanico a su centro
    L=lazos(F);uv=np.zeros((len(V),2));uv[F.ravel()]=U.reshape(-1,2);n=len(V);nv,nf,nu=[],[],[]
    for l in L[1:]:
        if len(l)<3 or len(l)>tope:continue
        c=V[l].mean(0);j=np.r_[l[1:],l[:1]];nv.append(c);nf.append(np.c_[j,l,np.full(len(l),n)]);cu=uv[l[0]];nu.append(np.repeat(cu[None,None],len(l),0).repeat(3,1));n+=1
    print('huecos tapados',[len(l) for l in L[1:] if 3<=len(l)<=tope]);return np.r_[V,np.array(nv).reshape(-1,3)],np.concatenate([F]+nf),np.concatenate([U]+nu)
O=np.array([-.0205,0,-.20])                            # el centro del pecho: desde aquí se mide qué queda por encima de qué
GR=360/np.pi/2                                         # celdas por radián: medio grado, unos dos milímetros
def polar(P):q=P-O;r=np.linalg.norm(q,axis=-1);u=q/r[...,None];return u,r,np.arctan2(u[...,0],u[...,1]),np.arcsin(np.clip(u[...,2],-1,1))
class Fuera:                                           # hasta dónde llega una superficie en cada dirección
    def __init__(s,P,fino=2.):
        s.g=GR*fino;_,r,a,e=polar(P);s.H,s.K=int(np.pi*s.g)+2,int(2*np.pi*s.g)+2;i=((e+np.pi/2)*s.g).astype(int);j=((a+np.pi)*s.g).astype(int);R=np.full(s.H*s.K,-1.);np.maximum.at(R,i*s.K+j,r);s.R=R.reshape(s.H,s.K)
    def __call__(s,P,ancho=0):                          # -1 donde no hay nada
        _,_,a,e=polar(P);i=((e+np.pi/2)*s.g).astype(int);j=((a+np.pi)*s.g).astype(int);o=np.full(len(P),-1.)
        for u in range(-ancho,ancho+1):
            for v in range(-ancho,ancho+1):o=np.maximum(o,s.R[np.clip(i+u,0,s.H-1),(j+v)%s.K])
        return o
def tronco():                                           # hasta dónde llega la ropa sobre la que se asienta: chaleco, correa, hebilla y galón; la camisa, no
    from relleno import reparte
    from correa import clase
    z=np.load(S+'/r/ro_vestido.npz');V,F,tex=z['V'].astype(float),z['F'],z['tex'];C=np.zeros((len(F),3));k=tex==0;C[k]=toma(textura('cuerpo'),z['U'][k].mean(1).astype(float));tela=k&clase(C)[1];c=V[F].mean(1);q=(c[:,2]>-.30)&((c[:,1]>.02)|(c[:,2]>-.10));return Fuera(reparte(V,F[q&~tela],.0009))
def laplaciana(n,F):
    e=np.unique(np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1),axis=0);A=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr();return sp.identity(n)-sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A,A
def corta(V,F,A,U,f):                                   # se queda con lo que tiene f>0, cortando las caras justo por la línea. A: datos por punto; U: la UV de cada esquina
    A=dict(A);num={};fs=[];us=[];corta_=(f[F]>0).any(1)&(f[F]<0).any(1);dentro_=(f[F]>=0).all(1)&(f[F]>0).any(1);ca=[F[dentro_]];cu=[U[dentro_]];m=len(V);nuevos=[];datos={k:[] for k in A}
    def medio(a,b):
        k=(min(a,b),max(a,b))
        if k not in num:a_,b_=k;t=f[a_]/(f[a_]-f[b_]);num[k]=(m+len(nuevos),t);nuevos.append(V[a_]*(1-t)+V[b_]*t);[datos[q].append(A[q][a_]*(1-t)+A[q][b_]*t) for q in A]
        i,t=num[k];return i,(t if a<b else 1-t)
    for q in np.flatnonzero(corta_):
        i=[];w=[]
        for j in range(3):
            a,b=int(F[q,j]),int(F[q,(j+1)%3]);ua,ub=U[q,j],U[q,(j+1)%3]
            if f[a]>=0:i.append(a);w.append(ua)
            if f[a]*f[b]<0:e,t=medio(a,b);i.append(e);w.append(ua*(1-t)+ub*t)
        for j in range(1,len(i)-1):fs.append((i[0],i[j],i[j+1]));us.append((w[0],w[j],w[j+1]))
    F=np.r_[ca[0],np.array(fs,int).reshape(-1,3)];U=np.r_[cu[0],np.array(us).reshape(-1,3,2)];V=np.r_[V,np.array(nuevos).reshape(-1,3)];A={k:np.r_[A[k],np.array(datos[k]).reshape(-1,A[k].shape[1])] for k in A};c,t=piezas_de(*vecinas(F)[:2],np.ones(len(F),bool));k=c==t.argmax();F,U=F[k],U[k];us=np.unique(F);re=np.full(len(V),-1);re[us]=np.arange(len(us));return V[us],re[F],{k:a[us] for k,a in A.items()},U
ATRAS=.036                                             # más atrás de aquí (y) el pelo lo tapaba todo: el cuello de la camisa se acaba con una vuelta hecha aquí
# por dónde van la doblez del cuello y el borde de fuera de cada punta, de delante atrás (x, altura, mm): lo primero no se mueve, lo segundo descansa en la ropa
DOBLEZ={1:[(43,-50),(50,-37),(56,-22),(62,-5),(65,8),(66,18)],-1:[(-86,-51),(-92,-37),(-98,-22),(-103,-5),(-106,8),(-107,18)]}
PUNTA={1:[(43,-50),(70,-83),(97,-117),(101,-124),(112,-120),(110,-60),(106,20),(84,30),(66,24),(62,-5),(52,-36)],-1:[(-86,-51),(-112,-81),(-139,-117),(-143,-124),(-154,-120),(-154,-60),(-148,20),(-124,30),(-106,24),(-102,-5),(-93,-36)]}      # las dos puntas del cuello, vistas de frente (mm)
def lleva(P,Q,lam,X):                                  # deformación suave que lleva P a Q; lam: cuánto se le deja fallar a cada punto
    K_=np.linalg.norm(P[:,None]-P[None],axis=2);n=len(P);A=np.zeros((n+4,n+4));A[:n,:n]=K_-np.diag(lam);A[:n,n]=A[n,:n]=1;A[:n,n+1:]=P;A[n+1:,:n]=P.T;w=np.linalg.solve(A,np.r_[Q-P,np.zeros((4,3))]);return np.concatenate([x+np.linalg.norm(x[:,None]-P[None],axis=2)@w[:n]+w[n]+x@w[n+1:] for x in np.array_split(X,max(1,len(X)//4000))])
def bordes_punta(V,F):                                  # en el lazo del borde, el trozo que va del corte de atrás al pico de cada punta (la primera, la de su derecha)
    l=lazos(F)[0];n=len(l);x,y,z=V[l].T*1000;o=[]
    for g in(1,-1):
        k=np.flatnonzero((x+20.3)*g>112);pico=k[np.argmin(z[k])];k=np.flatnonzero(((x+20.3)*g>60)&(np.abs(y-ATRAS*1000)<1.));atras=k[np.argmin(z[k])];a=(atras-pico)%n;i=(pico+np.arange(a+1))%n if a<n/2 else (pico-np.arange((-a)%n+1))%n;o.append(l[i])
    return o
def toda_tela(V,F,tel):                                 # lo que queda por fuera de la doblez es tela, aunque el pelo que la tocaba la dejara oscura; y las motas sueltas en medio de la tela, también
    N=normales_punto(V,F);de=(N*polar(V)[0]).sum(1)>.1;o=tel.copy();x,z=V[:,0]*1000,V[:,2]*1000
    for g in(1,-1):a=np.array(DOBLEZ[g],float);o[de&dentro_de(PUNTA[g],x,z)&((x-np.interp(z,a[:,1],a[:,0]))*g>5)]=1
    e=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]];k=o<.5;c,t=piezas_de(e[:,0],e[:,1],k);o[k&(t[np.maximum(c,0)]<60)]=1;return o
def cerca_del_borde(V,F):                               # de 0 a 1: cuánto es de cada punto el borde de fuera de las puntas, sin contar el pico ni el corte de atrás
    o=np.zeros(len(V))
    for b in bordes_punta(V,F):o=np.maximum(o,ss((.012-cKDTree(V[b]).query(V)[0])/.005)*ss((np.linalg.norm(V-V[b[0]],axis=1)-.010)/.008))
    return o*ss((V[:,1]-ATRAS-.004)/.008)
def sin_picos(V,F,A,U,r=.004):                           # quita de ese borde lo que sobresale: lo que no cabe en una tira de 2r de ancho
    d=cKDTree(V[np.concatenate(lazos(F)[:1])]).query(V)[0];q=cerca_del_borde(V,F)>.6;f=np.where(q,r+.0005-cKDTree(V[d>r]).query(V)[0],1.);f[np.abs(f)<2e-5]=0;print('picos del borde:',(f<0).sum(),'puntos');return corta(V,F,A,U,f)
def asienta(V,F,cab,tel):
    """Mueve la camisa lo justo para que las puntas descansen en el chaleco y en la correa, y su corte de abajo en la camisa del tronco. Donde la punta quedaría hundida, una parte la sube ella y lo demás lo cede la ropa (cede)"""
    from scipy.ndimage import gaussian_filter1d,median_filter
    duro=tronco();u,r,_,_=polar(V);N=normales_punto(V,F);fuera=(N*u).sum(1);P,Q,W=[],[],[]
    def pon(p,q,w):P.append(np.atleast_2d(p));Q.append(np.atleast_2d(q));W.append(np.full(len(P[-1]),w))
    for g,b in zip((1,-1),bordes_punta(V,F)):
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(V[b],axis=0),axis=1))];i=np.searchsorted(s,np.arange(0,s[-1],.0035));b=b[i];rt=duro(V[b],1);h=np.where(rt>0,rt-r[b],0);h=gaussian_filter1d(median_filter(h,7,mode='nearest'),1.5,mode='nearest');m=np.where(h>0,np.minimum(h*.65,.0065),np.maximum(h,-.009));pon(V[b],V[b]+u[b]*m[:,None],.004);print('punta',g,'a su borde le faltan de %.1f a %.1f mm; se mueve de %.1f a %.1f'%(h.min()*1000,h.max()*1000,m.min()*1000,m.max()*1000))
        for a,c in DOBLEZ[g]:k=np.flatnonzero(fuera>.2);j=k[np.argsort(np.hypot(V[k,0]*1000-a,V[k,2]*1000-c))[:30]];j=j[V[j,1].argmax()];pon(V[j],V[j],.004)
    niv=nivel_camisa();l=lazos(F)[0];x,y,z=V[l].T;h=(niv(np.stack([z,x],1))+.0006-y)*ss((-.082-z)/.02);i=np.flatnonzero((x<-.045)&(z<-.082)&(z>-.195)&(x>-.106)&(y>.09)&(np.abs(h)<.02));i=i[::max(1,len(i)//60)];pon(V[l[i]],V[l[i]]+h[i][:,None]*[0,1,0],.003);print('pechera, junto al galón y abajo: de %.1f a %.1f mm'%(h[i].min()*1000,h[i].max()*1000))
    x,y,z=V.T;i=np.flatnonzero((tel>.6)&(np.abs(x+.0203)<.05)&(z<-.112)&(N[:,1]>.3));i=i[::max(1,len(i)//90)];h=-np.maximum(y[i]-niv(np.stack([z[i],x[i]],1))-.0030,0)*ss((-.112-z[i])/.045);pon(V[i],V[i]+h[:,None]*[0,1,0],.004);print('y junto a la hebilla: hasta %.1f mm'%(h.min()*1000))
    for k in((tel<.3)|cab,(np.abs(V[:,0]+.0203)<.055)&(V[:,2]<-.070)&(V[:,2]>-.108)&(tel>.5)):i=np.flatnonzero(k&(V[:,2]>-.112));i=i[::max(1,len(i)//170)];pon(V[i],V[i],.002)      # la piel y la pechera, quietas
    P,Q,W=np.concatenate(P),np.concatenate(Q),np.concatenate(W);_,i=np.unique(P.round(5),axis=0,return_index=True);X=lleva(P[i],Q[i],W[i],V);d=np.linalg.norm(X-V,axis=1);print('la camisa se mueve hasta %.1f mm, media %.1f'%(d.max()*1000,d.mean()*1000));return X
def cede(Vt,V,F,tel,aire=.0013,ancho=.013):              # la ropa, donde la pisan las puntas: se hunde lo que haga falta, y alrededor, poco a poco
    from relleno import reparte
    N=normales_punto(V,F);u,r,_,_=polar(V);pu=np.zeros(len(V),bool)
    for p in PUNTA.values():pu|=dentro_de(p,V[:,0]*1000,V[:,2]*1000)
    k=pu&(tel>.4)&((N*u).sum(1)>.12);R=Fuera(reparte(V,F[k[F].all(1)],.0009));u,r,_,_=polar(Vt);rn=R(Vt);e=np.where((rn>0)&(r>rn-.0013)&(r<rn+.035),r-rn+aire,0);e=np.where(Vt[:,2]>-.135,e,0);q=np.flatnonzero(e>0);D=np.zeros(len(Vt))
    if len(q):
        T=cKDTree(Vt[q]);c=np.flatnonzero(T.query(Vt,distance_upper_bound=3*ancho)[0]<9);q=q[:: max(1,len(q)//2500)]
        for a in np.array_split(c,max(1,len(c)//4000)):D[a]=(e[q][None]*np.exp(-(np.linalg.norm(Vt[a][:,None]-Vt[q][None],axis=2)/ancho)**2/2)).max(1)
    D=np.maximum(D,e);print('la ropa cede en %d puntos, hasta %.1f mm'%((D>2e-4).sum(),D.max()*1000));return Vt-u*D[:,None]
# ---- lo que se añade: la tela que sigue por debajo de la correa y del galón, y la vuelta por detrás del cuello, que en el busto tapaba el pelo
def cremallera(V,a,b):                                  # cose dos filas de puntos que van en el mismo sentido: avanza por donde la diagonal sea más corta
    i=j=0;o=[]
    while i<len(a)-1 or j<len(b)-1:
        u=np.linalg.norm(V[a[i+1]]-V[b[j]]) if i<len(a)-1 else 9;v=np.linalg.norm(V[a[i]]-V[b[j+1]]) if j<len(b)-1 else 9
        if u<=v:o.append((a[i],b[j],a[i+1]));i+=1
        else:o.append((a[i],b[j],b[j+1]));j+=1
    return np.array(o)
def nivel_camisa():                                      # a qué altura está la camisa del tronco: liso, también por debajo de la correa y del galón -> y(x,z) en metros
    from relleno import reparte,liso
    from correa import clase
    from scipy.interpolate import RegularGridInterpolator
    z=np.load(S+'/r/ro_vestido.npz');k=z['tex']==0;F=z['F'][k];C=toma(textura('cuerpo'),z['U'][k].mean(1).astype(float));c=z['V'][F].mean(1);q=clase(C)[1]&(c[:,1]>.10)&(c[:,2]<-.05)&(c[:,2]>-.24)&(np.abs(c[:,0]+.01)<.105);P=reparte(z['V'].astype(float),F[q],.0009);h=.0015;xs=np.arange(-.125,.105,h);zs=np.arange(-.235,-.025,h);i=np.round((P[:,2]-zs[0])/h).astype(int);j=np.round((P[:,0]-xs[0])/h).astype(int);k=(i>=0)&(i<len(zs))&(j>=0)&(j<len(xs));n=np.zeros((len(zs),len(xs)));Y=np.zeros_like(n);np.add.at(n,(i[k],j[k]),1);np.add.at(Y,(i[k],j[k]),P[k,1]);Y=liso(Y/np.maximum(n,1),(n>0).astype(float),40.);return RegularGridInterpolator((zs,xs),Y,bounds_error=False,fill_value=None)
def cadena(l,k):                                        # el trozo seguido más largo de un lazo que cumple k
    n=len(l);k=np.asarray(k);i=np.flatnonzero(~k)
    if len(i) in(0,n):return l[:n-len(i)]
    l,k=np.roll(l,-i[0]),np.roll(k,-i[0]);d=np.diff(np.r_[0,k.astype(int),0]);a,b=np.flatnonzero(d>0),np.flatnonzero(d<0);m=(b-a).argmax();return l[a[m]:b[m]]
def arco(V,l,a,b):                                      # el trozo de lazo que va del punto más cercano a a al más cercano a b (mm), por el camino corto
    i,j=[int(np.linalg.norm(V[l]*1000-np.array(q,float),axis=1).argmin()) for q in(a,b)];n=len(l);k=(j-i)%n;return l[(i+np.arange(k+1))%n] if k<n/2 else l[(i-np.arange((-k)%n+1))%n]
def encima(XZ,r=.0028):                                 # a qué distancia hacia el jugador queda la cara de delante de la ropa
    z=np.load(S+'/r/ro_vestido.npz');k=z['tex']<=1;c=z['V'][z['F'][k]].astype(float);n=np.cross(c[:,1]-c[:,0],c[:,2]-c[:,0]);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-15;c=c.mean(1);q=(n[:,1]>.35)&(c[:,1]>.05);c=c[q];return np.array([np.median(c[i,1]) for i in cKDTree(c[:,[0,2]]).query_ball_point(XZ,r)])
def debajo(XZ,hondo=.0035):                              # a qué distancia hacia el jugador queda un punto metido bajo el cuero del chaleco
    duro=tronco();y=np.arange(.02,.17,.0008);o=[]
    for x,z in XZ:P=np.c_[np.full(len(y),x),y,np.full(len(y),z)];rt=duro(P,1);k=np.flatnonzero((rt>0)&(polar(P)[1]<rt-hondo));o.append(y[k.max()] if len(k) else np.nan)
    return np.array(o)
def hasta(V,b,L,filas_):                                # filas que van de los puntos b a una línea L (metros), repartidas a lo largo
    s=lambda P:(lambda c:c/c[-1])(np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]);L=np.array(L,float);u=s(V[b]);w=s(L);E=np.stack([np.interp(u,w,L[:,k]) for k in range(3)],1);t_=np.linspace(0,1,filas_+1)[1:,None,None];return V[b]*(1-t_)+E*t_
def filas(V,F,b,R,vuelta):                             # añade las filas R (r,n,3) a partir de los puntos b
    r,n=len(R),len(b);i=np.concatenate([b[None],len(V)+np.arange(r*n).reshape(r,n)]);a,c,d,e=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel();f=np.r_[np.c_[a,c,d],np.c_[a,d,e]];return np.r_[V,R.reshape(-1,3)],np.r_[F,f if vuelta else f[:,::-1]],i
def signo(F,b):                                     # si las caras nuevas siguen el mismo sentido que las que ya tocan esa fila
    e=set(map(tuple,np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]].tolist()));return (int(b[1]),int(b[0])) in e
def perfil(V,c):                                       # por dónde va cada punto del corte: 0, la piel; .2, el fondo del pliegue; .4, la doblez; 1, el borde de fuera
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(V[c],axis=0),axis=1))];z=V[c,2];d=np.argmax(np.where(s>.010,z,-9));h=np.argmin(np.where(np.arange(len(c))<d,z,9));return np.interp(s,[0,s[h],s[d],s[-1]],[0,.2,.4,1])
def por_detras(X,F,V0,r=44,k=.95):                       # la vuelta del cuello por detrás, de corte a corte: el borde de fuera, sobre los hombros
    duro=tronco();l=lazos(F)[0];n=len(l);c=np.abs(V0[l,1]-ATRAS)<1e-5;C=[]
    for g in(1,-1):q=np.flatnonzero(c&((V0[l,0]-EJE[0])*g>0));j=np.flatnonzero(np.diff(q)>n/2);q=np.r_[q[j[0]+1:],q[:j[0]+1]] if len(j) else q;q=l[q];C.append(q if X[q[0],2]>X[q[-1],2] else q[::-1])
    a,b=C;ua,ub=perfil(X,a),perfil(X,b);en=lambda c,u,w,f:np.interp(w,u,f(X[c]));ra,za=np.abs(X[a,0]-EJE[0]),X[a,2];rb,zb=en(b,ub,ua,lambda P:np.abs(P[:,0]-EJE[0])),en(b,ub,ua,lambda P:P[:,2]);R=[]
    h=np.arange(-.12,.08,.0008)
    def suelo(x,y):P=np.c_[np.full(len(h),x),np.full(len(h),y),h];rt=duro(P,1);q=np.flatnonzero((rt>0)&(polar(P)[1]<rt));return h[q.max()] if len(q) else np.nan
    T=np.linspace(0,1,r+2)[1:-1];fondo=[]
    for t_ in T:ro=ra[-1]*(1-t_)+rb[-1]*t_;fondo.append(suelo(EJE[0]+ro*np.cos(np.pi*t_),ATRAS-k*ro*np.sin(np.pi*t_)))
    from scipy.ndimage import gaussian_filter1d
    fondo=np.array(fondo);q=np.isfinite(fondo);fondo=gaussian_filter1d(np.interp(T,T[q],fondo[q]),1.5,mode='nearest')+.0004
    for t_,f in zip(T,fondo):
        ro=ra*(1-t_)+rb*t_;z=za*(1-t_)+zb*t_;w=ss(min(t_,1-t_)/.12);m=np.interp(ua,[0,.4,1],[0,-.010*np.sin(np.pi*t_),(f-z[-1])]);R.append(np.stack([EJE[0]+ro*np.cos(np.pi*t_),(X[a,1]*(1-t_)+np.interp(ua,ub,X[b,1])*t_)-k*ro*np.sin(np.pi*t_),z+m*w],1))
    return a,b,np.array(R),T,ua,ub
# ---- la tela, del tono de la camisa del tronco y de las mangas. En el busto va a manchas (blanca, crema y con sombras del pelo): se iguala lo grande y se deja el dibujo
ABAJO,ARRIBA=np.array([.675,.490,.335]),np.array([.735,.565,.420])      # junto a la camisa del tronco, y en las puntas
def tono_tela(V,F,C,tel,cara):
    """C: color por punto. Por cuánto se multiplica en cada punto, y su color a grandes rasgos una vez igualado"""
    n=len(V);k=tel>.5;_,A=laplaciana(n,F);M=sp.diags(k.astype(float));A=M@A@M;g=np.maximum(np.asarray(A.sum(1)).ravel(),1e-9);A=sp.diags(1/g)@A;b=C.copy()
    for i in range(70):q=(k&(g>.5)&(~cara|(i<26)))[:,None];b=np.where(q,.3*b+.7*(A@b),b)
    L=lum(b);L0=np.median(L[cara]);al=np.where(cara|((V[:,2]<-.085)&k),.30,.85)
    for _ in range(25):al=np.where(k&(g>.5),.4*al+.6*(A@al),al)
    al=al*(1-cara*ss((.104-V[:,1])/.018)*.9)              # por detrás el pelo dejó manchas
    q=ss((V[:,2]+.165)/.045)[:,None];ref=ABAJO*(1-q)+ARRIBA*q;s=np.clip((L/L0)**al,.12,1.10)[:,None];hu=b/np.maximum(L[:,None],1e-4);h0=ref/lum(ref)[:,None];w=np.clip(al,0,1)[:,None]*.45;h=h0*(1-w)+hu*w;m=h/np.maximum(lum(h)[:,None],1e-4)*lum(ref)[:,None]*s;return np.where(k[:,None],np.clip(m/np.maximum(b,1e-4),.1,8),1.),m
def separa():
    t0=time.time();V,F,U,cab,tel=recorta();n0=len(V);print('cuello y camisa:',n0,'puntos',len(F),'caras',f'{time.time()-t0:.0f}s')
    V,F,U=tapa_huecos(V,F,U);cab=np.r_[cab,np.zeros(len(V)-n0,bool)];tel=np.r_[tel,np.zeros(len(V)-n0)];print('lazos',[len(l) for l in lazos(F)][:6])
    # por detrás se corta recto; abajo, por donde lo tapaba la hebilla del busto
    A=dict(cab=cab[:,None].astype(float),tel=tel[:,None])
    for g in(lambda P:P[:,1]-ATRAS,lambda P:P[:,2]+.1665+.6*np.maximum(np.abs(P[:,0]+.021)-.012,0)):
        fi=g(V);fi[np.abs(fi)<2e-5]=0;V,F,A,U=corta(V,F,A,U,fi)
    V,F,A,U=sin_picos(V,F,A,U);cab,te0=A['cab'][:,0]>.99,A['tel'][:,0];tel=toda_tela(V,F,te0);print('lazos',[len(l) for l in lazos(F)][:6]);X=asienta(V,F,cab,tel);print(f'{time.time()-t0:.0f}s')
    # los bordes que no van cosidos a la cabeza, sin dientes de sierra
    from bordes import alisa_bordes
    Y,mb=alisa_bordes(X,F,14,3,4);cerca=cKDTree(X[cab]).query(X)[0];q=ss((cerca-.004)/.006)[:,None];corte=(np.abs(V[:,1]-ATRAS)<1e-5);q[corte]=0;w=cerca_del_borde(X,F)[:,None];X=X*(1-q)+Y*q;X=X*(1-w)+alisa_bordes(X,F,60,4,8)[0]*w
    # ---- la tela, por debajo de la correa y del galón
    l=lazos(F)[0];niv=nivel_camisa();mm=lambda *p:np.array(p,float)/1000;der=arco(X,l,(66,78,-42),(-9,168,-164));izq=arco(X,l,(-88,152,-190),(-86,100,-60));print('bordes: junto a la correa',(X[der[[0,-1]]]*1000).round().tolist(),'y al galón',(X[izq[[0,-1]]]*1000).round().tolist())
    La=mm((80,79,-51),(76,97,-65),(68,112,-80),(57,122,-96),(46,0,-113),(34,0,-124),(24,0,-133),(13,0,-150),(4,0,-163),(-1,0,-169));k=La[:,1]==0;La[k,1]=encima(La[k][:,[0,2]])-.0035;Lb=mm((-106,0,-195),(-103,0,-180),(-100,0,-155),(-95,0,-125),(-98,0,-109),(-107,0,-101),(-115,-1,-95),(-124,-1,-88),(-133,-1,-77),(-135,-1,-62),(-126,-1,-46));k=Lb[:,1]==0;Lb[k,1]=niv(Lb[k][:,[2,0]])+.0012;Lb[~k,1]=debajo(Lb[~k][:,[0,2]])
    n1=len(X);W,G=X,F;tr=[];baj=arco(X,l,(-9,168,-164),(-88,152,-190));Lc=mm((-4,161,-200),(-20,161,-204),(-40,159,-208),(-52,0,-209),(-90,0,-206));k=Lc[:,1]==0;Lc[k,1]=niv(Lc[k][:,[2,0]])-.0022      # y por abajo, detrás de la hebilla y de la camisa del tronco
    for b,L,r in((der,La,9),(izq,Lb,6),(baj,Lc,4)):R=hasta(X,b,L,r);tr.append((b,R));W,G,_=filas(W,G,b,R,signo(G,b))
    # ---- la vuelta por detrás
    a,b_atras,R,T_,ua,ub=por_detras(X,F,V);W,G,i=filas(W,G,a,R,signo(G,a));f=cremallera(W,i[-1],b_atras);G=np.r_[G,f if signo(G,b_atras) else f[:,::-1]]
    # y un dobladillo que se mete por debajo de su borde: de lado, entre la correa y el cuello se veía el mar
    fa=lazos(G)[0];fa=cadena(fa,W[fa,1]<ATRAS+.035);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(W[fa],axis=0),axis=1))];m=(.05+.95*ss(np.minimum(s,s[-1]-s)/.012))[:,None];q=(W[fa]-[EJE[0],.045,0])*[1,1,0];q/=np.linalg.norm(q,axis=1,keepdims=True);W,G,_=filas(W,G,fa,(W[fa]-m*(q*.004+[0,0,.014]))[None],signo(G,fa))
    print('caras de más',len(G)-len(F),'| lazos del conjunto',[len(q) for q in lazos(G)][:6])
    # ---- colores: a lo de antes, el suyo, igualado; a lo de más, el de la tela de al lado
    T=textura('sonrisa');C=np.zeros((n1,3));k=np.maximum(np.bincount(F.ravel(),minlength=n1),1);c=toma(T,U.reshape(-1,2));C=np.stack([np.bincount(F.ravel(),c[:,j],n1) for j in range(3)],1)/k[:,None];u,r,_,_=polar(X);N=normales_punto(X,F);cara=(tel>.6)&((N*u).sum(1)>.2)&(X[:,2]>-.125)&(np.abs(X[:,0]-EJE[0])>.07)
    mo=(te0<.5)&(tel>.99);bu=np.flatnonzero((tel>.6)&~mo);C[mo]=np.median(C[bu][cKDTree(X[bu]).query(X[mo],k=40)[1]],1)
    i=np.flatnonzero(cara);j=cKDTree(X[i]).query(X[i],k=300)[1];m_=np.median(C[i][j],1);su=lum(C[i])<.6*lum(m_);C[i[su]]=m_[su];su=i[su]
    zo=np.flatnonzero((cKDTree(X[su]).query(X)[0]<.0045)&(cKDTree(X[lazos(F)[0]]).query(X)[0]>.0022));A_=laplaciana(n1,F)[1];A_=sp.diags(1/np.maximum(np.asarray(A_.sum(1)).ravel(),1))@A_;X0=X.copy()
    for _ in range(25):X[zo]=.4*X[zo]+.6*(A_[zo]@X)
    W[:n1]=X;print('tela manchada de pelo: %d puntos; los bultos que dejó bajan hasta %.1f mm'%(len(su),np.linalg.norm(X-X0,axis=1).max()*1000))
    ton,med=tono_tela(X,F,C,tel,cara);print('tela del busto: de',np.median(C[cara],0).round(3),'a',np.median((C*ton)[cara],0).round(3));Cw=np.r_[C*ton,np.zeros((len(W)-n1,3))];tw=np.r_[tel,np.ones(len(W)-n1)]
    raya=cKDTree(X[np.r_[der,izq]]).query(X)[0];pe=np.flatnonzero((tel>.85)&~cara&(X[:,2]<-.045)&(X[:,1]>.085)&(N[:,1]>.0)&(raya>.0045));K3=cKDTree(X[pe]);o=n1;raya=np.where((tel>.05)|(lum(C)<.22),1-ss((raya-.0022)/.0030),0)*(~cara);i=np.flatnonzero(raya>0);dd,j=K3.query(X[i],k=24);w=np.exp(-(dd/.005)**2)+1e-6;limpia=np.zeros((n1,3));limpia[i]=((C*ton)[pe][j]*w[...,None]).sum(1)/w.sum(1)[:,None];Cw[i]=Cw[i]*(1-raya[i,None])+limpia[i]*raya[i,None]
    for b,R in tr:Q=(2*X[b][None]-R).reshape(-1,3);d,j=K3.query(Q,k=24);w=np.exp(-(d/.004)**2)+1e-6;Cw[o:o+len(Q)]=((C*ton)[pe][j]*w[...,None]).sum(1)/w.sum(1)[:,None];o+=len(Q)
    li=lambda c,u:np.where((u>.36)[:,None],np.median((C*ton)[c][u>.45],0),(C*ton)[c]);ca,cb=li(a,ua),li(b_atras,ub);cb=np.stack([np.interp(ua,ub,cb[:,j]) for j in range(3)],1);q=(ua<.17).astype(float)
    for t_ in T_:Cw[o:o+len(ca)]=ca*(1-t_)+cb*t_;tw[o:o+len(ca)]=1-q;o+=len(ca)
    q=np.median(Cw[fa],0);Cw[fa],Cw[o:o+len(fa)]=.55*q,.28*q;o+=len(fa)      # el dobladillo, a la sombra
    assert o==len(W);np.savez(S+'/r/cu_denso.npz',V=W,F=G,U=U.astype(np.float32),n=len(F),C=Cw,tono=ton,tela=tw,cab=np.r_[cab,np.zeros(len(W)-n1,bool)],cara=cara,medio=med,raya=raya,limpia=limpia)
    ropa_puesta(X,F,tel)
    # ---- lo que se aligera: todo menos una tira junto a la cabeza, que se cose después
    lejos=cKDTree(W[:n1][cab]).query(W)[0]>.0036;f=G[lejos[G].all(1)];us=np.unique(f);re=np.full(len(W),-1);re[us]=np.arange(len(us));np.savez(S+'/r/li_cuello0.npz',V=W[us],F=re[f]);print('para aligerar',len(f),'caras; lazos',[len(q) for q in lazos(re[f])][:6],f'{time.time()-t0:.0f}s')
# ---- la costura con la cabeza ligera
def sin_enanas(V,F,n):                                  # un triángulo enano y torcido tuerce la normal de sus puntos, y se ve una mancha: se allana lo que tiene alrededor, y un poco la piel junto a la costura. De n en adelante, los puntos de la cabeza, que no se tocan
    V=V.copy();_,A=laplaciana(len(V),F);A=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A;libre=np.ones(len(V),bool);libre[n:]=False;libre[np.concatenate(lazos(F))]=False;cerca=libre&(cKDTree(V[n:]).query(V)[0]<.006);V0=V.copy()
    for i in range(6):P=V[F];ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2;q=np.zeros(len(V),bool);q[F[ar<4e-7]]=True;q&=libre;q|=cerca&(i<2);q=np.flatnonzero(q);V[q]=.4*V[q]+.6*(A[q]@V);d=np.linalg.norm(V-V0,axis=1);V=V0+(V-V0)*np.minimum(1,.0009/np.maximum(d,1e-9))[:,None]
    print('triángulos enanos: se allanan',(d>0).sum(),'puntos');return V
def cose():
    import pickle
    k=pickle.load(open(S+'/r/web_gestos.pkl','rb'));H=de_pie(k['X']);Fh=k['F'][:,::-1];z=np.load(S+'/r/li_cuello1.npz');V,F=z['V'].astype(float),z['F'][:,:3];d=np.load(S+'/r/cu_denso.npz');filo=d['V'][d['cab']];l=lazos(Fh)[0]
    # el filo de la cabeza, de corte a corte, por delante; y el del cuello, el que le queda cerca
    a=cadena(l,(H[l,1]>ATRAS+.0015)&(np.abs(H[l,0]-EJE[0])<.095)&(cKDTree(filo).query(H[l])[0]<.012));T=cKDTree(H[a]);L=lazos(F);b=max((cadena(q,(T.query(V[q])[0]<.0085)&(V[q,1]>ATRAS)) for q in L),key=len)
    if np.linalg.norm(H[a[0]]-V[b[0]])>np.linalg.norm(H[a[0]]-V[b[-1]]):b=b[::-1]
    print('se cosen',len(a),'puntos de la cabeza, de',(H[a[0]]*1000).round().tolist(),'a',(H[a[-1]]*1000).round().tolist(),'con',len(b),'del cuello; separados %.1f mm (hasta %.1f)'%(T.query(V[b])[0].mean()*1000,T.query(V[b])[0].max()*1000));n=len(V);W=np.r_[V,H[a]];f=cremallera(W,n+np.arange(len(a)),b);f=f if signo(F,b)==((int(b[0]),int(b[1])) in set(map(tuple,np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]].tolist()))) else f[:,::-1];G=np.r_[F,f];W=sin_enanas(W,G,n);ar=np.linalg.norm(np.cross(W[G[:,1]]-W[G[:,0]],W[G[:,2]]-W[G[:,0]]),axis=1);print('caras',len(G),'de ellas sin área',(ar<1e-11).sum(),'| lazos',[len(q) for q in lazos(G)][:6])
    c=W[G].mean(1);peso=np.where(c[:,1]<.02,.35,np.where(c[:,2]<-.186,.4,1.));np.savez(S+'/r/li_cuello.npz',V=W,F=G,peso=peso,cabeza=a,n=n)
# ---- la textura, copiada de la del busto; lo que se ha añadido, de su color
TAM=2048
def viste():                                           # por detrás, debajo del pelo, a la sombra: se ve por el hueco que queda junto a la oreja
    from viste import puntos,tangente
    from hornea_np import sangra,normal_img
    from uvtools import guarda
    from colores import lineal_a,suave
    from web_piezas import tono,M_
    z=np.load(S+'/r/ho_cuello.npz');V,F=z['V'].astype(float),z['F'];d=np.load(S+'/r/cu_denso.npz');n=int(d['n']);m,I,Q,p,no=puntos(V,F,z['U'],TAM);fu=Fuente(d['V'],d['F']);j,w,di=fu.busca(p,no);f=d['F'][j];e=j<n;print('píxeles %d; al busto, %.2f mm de media, el 99 %% a menos de %.1f'%(len(p),di.mean()*1000,np.quantile(di,.99)*1000));en=lambda A:(A[f]*w[...,None]).sum(1)
    c=en(d['C']);me=np.zeros(len(p));uv=(d['U'][j[e]]*w[e][...,None]).sum(1).astype(float);to=(d['tono'][f[e]]*w[e][...,None]).sum(1);crudo=toma(textura('sonrisa'),uv).astype(float);te=en(d['tela'][:,None])[:,0]
    # en la costura, los pelos sueltos que caen en la piel
    pe,pi=p[e],np.flatnonzero(te[e]<.5)[::6];s=np.flatnonzero((F[I[e]]>=int(np.load(S+'/r/li_cuello.npz')['n'])).any(1)&(te[e]<.5));cerca=np.median(crudo[pi][cKDTree(pe[pi]).query(pe[s],k=60)[1]],1);q=(ss((.80-lum(crudo[s])/np.maximum(lum(cerca),1e-4))/.2)*(lum(cerca)>.15))[:,None];crudo[s]=crudo[s]*(1-q)+cerca*q
    c[e]=crudo*to;me[e]=toma(textura('sonrisa',1),uv)[:,2];ti=np.zeros(len(p));ti[e]=(d['cara'][f[e]]*w[e]).sum(1)
    # las manchas que dejó el pelo en la tela, y la raya oscura del pico
    md=np.zeros((len(p),3));md[e]=(d['medio'][f[e]]*w[e][...,None]).sum(1);atras=ti*ss((.106-p[:,1])/.020);L=lum(c);osc=np.maximum(ti*(p[:,2]<-.03),(te>.6)*(p[:,2]<-.055)*(p[:,1]>.085))*ss((.70-L/np.maximum(lum(md),1e-4))/.12)*e;q=np.maximum(atras,osc)[:,None];c=np.where(e[:,None],c*(1-q)+md*q,c);L=lum(c);liso=md*np.clip(L/np.maximum(lum(md),1e-4),.80,1.14)[:,None];c=c*(1-ti[:,None])+liso*ti[:,None]
    ra=np.zeros(len(p));ra[e]=(d['raya'][f[e]]*w[e]).sum(1);lm=np.zeros((len(p),3));lm[e]=(d['limpia'][f[e]]*w[e][...,None]).sum(1);ra=ra*(lum(lm)>.02);c=c*(1-ra[:,None])+lm*ra[:,None];te=np.maximum(te,ra)
    pon=lambda x:(lambda A:(A.__setitem__(m,x),A)[1])(np.zeros((TAM,TAM)+np.shape(x)[1:]));med=np.array(json.load(open(S+'/r/piel_med.json')));crudo_=c.copy();crudo_[e]=crudo;Pm=(p-HACIA-EJE)/K*M_;o,rug,_=tono(pon(crudo_),m,pon(Pm),pon(0*me),np.zeros((TAM,TAM),bool),med,TAM/2048)
    k=suave(pon((te>.5).astype(float)),1.2*TAM/2048)[...,None]/np.maximum(suave(m,1.2*TAM/2048),.05)[...,None];k=np.clip(k,0,1);o=o*(1-k)+pon(c)*k;rug=rug*(1-k[...,0])+.92*k[...,0];o*=(1-pon(.72*ss((ATRAS-.002-p[:,1])/.026)))[...,None];v=pon(tangente(fu.normal(j,w),no,V,F,Q,I));D=S+'/../texturas/';guarda(sangra(o,m),D+'cuello.jpg',90);normal_img(sangra(v,m),D+'cuello_relieve.jpg',88);lineal_a(sangra(np.stack([np.ones_like(rug),rug,0*rug],-1),m)[::4,::4],D+'cuello_orm.jpg',88)
# ---- los pesos, y una sola malla con la cabeza
def pesos_cuello(V,F,arr,d):
    """Con qué hueso va cada punto: junto a la barba, con la cabeza; en el pliegue, a medias con el cuello; las puntas, la pechera y el pecho, con el tronco, como el chaleco que tienen debajo"""
    from piezas import pesos_tronco
    n=len(V);L,A=laplaciana(n,F);T=cKDTree(d['V']);dd,i=T.query(V,k=6);w=1/(dd+3e-4);w/=w.sum(1,keepdims=True);te=(d['tela'][i]*w).sum(1);x,y,z=V.T;fi=np.arctan2(x-EJE[0],y-.045);cel=((fi/np.pi+1)*30).astype(int)%60;tz=np.full(60,-9.);k=te>.5;np.maximum.at(tz,cel[k],z[k]);alto=np.maximum.reduce([np.roll(tz,s) for s in(-1,0,1)])[cel]
    peso=np.zeros(n);meta=np.zeros(n)
    def pon(k,v,w):peso[k]=w;meta[k]=v
    N=normales_punto(V,F);fuera=(N[:,:2]*np.stack([x-EJE[0],y-.045],1)).sum(1)>0
    pon((te<.5)&(z<-.108),0,5.);pon((te>.5)&(z<alto-.012)&fuera,0,5.);pon((te>.5)&(z<-.075),0,5.);pon((te>.5)&(z>alto-.003)&(z>-.06),.24,1.);pon((np.abs(te-.5)<.32)&(z>-.080)&(z<alto-.002),.42,1.);pon((y<.036)&(te<.4)&(z>alto+.004),.95,5.);pon(arr,1,1e3)
    t=np.clip(spsolve((L.T@L*.3+sp.diags(peso+1e-7)).tocsc()+(L*.05).tocsc(),(peso*meta)),0,1);h=ss((t-.45)/.55);s=1-ss(t/.80);c=1-h-s;o={k:v*s for k,v in pesos_tronco(V).items()};o['Neck']=c;o['Head']=h;return o,t
def pesos_cabeza(V):                                    # los rizos cuelgan: arriba van con la cabeza, y las puntas se quedan con los hombros; los de delante, menos, que son cortos y se retorcían
    x,y,z=((V-HACIA-EJE)/K).T;q=ss((-.040-z)/.110)*ss((-.018-y)/.012);d=.52+.48*ss((-.062-y)/.040);q=q*d;return {'Head':1-.90*q,'Neck':.20*q,'Spine2':.70*q}
# ---- la ropa, con el cuello encima. Lo que ocupaba la camisa del tronco a cada lado de la abertura, visto de frente (mm): entre la correa y el cuello, y entre el cuello y el galón
VIEJA=[[(87,-34),(83,-41),(74,-55),(63,-73),(51,-93),(39,-112.5),(23,-131),(7,-149),(-3,-160),(-12,-163),(-24,-170),(-24,-100),(10,-60),(40,-34)],[(-83,-114),(-107,-93.5),(-114,-88),(-110,-58),(-80,-36),(-40,-50),(-14,-100),(-14,-162),(-28,-170),(-44,-186),(-52,-178),(-60,-179),(-70,-182),(-98.5,-182),(-92,-155),(-87,-135),(-82.5,-119)]]
def corte_de_abajo(x):return np.maximum(-.193,-.1665-.6*np.maximum(np.abs(x+.021)-.012,0))
def ropa_puesta(X,F,tel):
    """La ropa densa con el cuello encima: cede donde la pisan las puntas, y pierde la parte de arriba de su camisa, que ahora la hace el busto. -> r/ro_puesto.npz y lo que se aligera"""
    from correa import clase
    from ropa import grande
    from bordes import alisa_bordes
    z=dict(np.load(S+'/r/ro_vestido.npz'));V=z['V'].astype(float);G=z['F'];tex=z['tex'];N=normales_punto(V,G);c=V[G].mean(1);n=N[G].mean(1);niv=nivel_camisa();y=c[:,1]-niv(c[:,[2,0]]);C=np.ones((len(G),3));t=tex==0;C[t]=toma(textura('cuerpo'),z['U'][t].mean(1).astype(float));cu,te,oro=clase(C);x_,z_=c[:,0],c[:,2];vieja=np.zeros(len(G),bool)
    # su camisa: lo que es tela, y lo que está a oscuras pero a su altura y rodeado de tela
    k=np.flatnonzero(t&(np.abs(x_+.022)<.095)&(z_>corte_de_abajo(x_)+.004)&~((x_<-.074)&(z_<-.183))&(c[:,1]>.07)&(z_<-.035)&(y>-.05)&(y<.012));mucha=te[k][cKDTree(c[k]).query(c[k],k=30)[1]].mean(1);vieja[k]=(mucha>.45)&(te[k]|(y[k]<.0035)&~oro[k])
    for P,h_ in zip(VIEJA,(.0035,.0062)):                  # y dentro de esas dos zonas, todo; junto al filo, solo lo que no es correa, hebilla ni galón
        k=np.flatnonzero(((tex==0)|(tex==3))&(c[:,1]>.05)&(z_>-.19)&(np.abs(x_)<.12));q=np.array(P,float);r=np.roll(q,-1,0)-q;h=np.stack([x_[k],z_[k]],1)[:,None]*1000-q;h=np.linalg.norm(h-r*np.clip((h*r).sum(-1)/(r*r).sum(-1),0,1)[...,None],axis=-1).min(1);d=dentro_de(P,x_[k]*1000,z_[k]*1000);vieja[k[d&((h>3.2)|te[k]|(~oro[k]&(y[k]<h_)))]]=True
    vieja&=te|(cKDTree(c[t&oro&(y>.005)&(z_<-.150)]).query(c,distance_upper_bound=.0045)[0]>.0045)      # la pared de la hebilla y la del galón, aunque estén a oscuras, se quedan
    # la correa del modelo, donde ya va la nueva encima
    m=154;a=np.flatnonzero(tex==1);i0=G[a].min();Pc=V[i0:G[a].max()+1];la=float(z['largo']);s=np.arange(len(Pc))//m/(len(Pc)//m-1)*la;u=np.arange(len(Pc))%m/(m-1);d,j=cKDTree(Pc).query(c,distance_upper_bound=.0075);k=np.flatnonzero((tex==0)&(d<.0075));s,u=s[j[k]],u[j[k]];q=(s>.017)&(s<la-.027)&(u>.12)&((u<.88)|((s<.075)&(u<.985)))&(((c[k]-Pc[j[k]])*n[k]).sum(1)<.0022);vieja[k[q]]=True
    # del remiendo de los hombros, lo que se metía por el hueco del cuello
    vieja|=(tex==2)&(c[:,1]>.040)&(np.abs(x_+.020)<.088)&(z_<-.015)
    # y los flecos que quedan en el filo del corte
    zf=np.flatnonzero(t&(cKDTree(c[vieja&t&(z_>-.19)&(c[:,1]>.06)&(np.abs(x_+.02)<.11)]).query(c,distance_upper_bound=.009)[0]<.009));L=lambda k:np.sort(np.r_[G[k][:,[0,1]],G[k][:,[1,2]],G[k][:,[2,0]]],1).astype(np.int64)@np.array([len(V),1])
    for _ in range(12):k=zf[~vieja[zf]];u_,q=np.unique(L(np.flatnonzero(~vieja)),return_counts=True);vieja[k[(q[np.searchsorted(u_,L(k))]==1).reshape(3,-1).sum(0)>=2]]=True
    W=cede(V,X,F,tel);k=~vieja;print('ropa: fuera %d caras densas de la camisa y la correa viejas'%vieja.sum())
    for nom,q,mi in(('ro_tronco_q',tex==0,500),('ro_relleno',tex==3,150),('ro_parche5',tex==2,300)):f=G[q&k];f=f[grande(W,f,mi)[f[:,0]]];us=np.unique(f);r=np.full(len(V),-1);r[us]=np.arange(len(us));Y=W[us];Z,_=alisa_bordes(Y,r[f],22,2,3);W[us]=np.where(((Y[:,2]>-.20)&(np.abs(Y[:,0]+.02)<.185))[:,None],Z,Y);np.savez(f'{S}/r/{nom}.npz',V=W[us],F=r[f])      # los bordes, sin dientes de sierra
    z.update(V=W,F=G[k],U=z['U'][k],tex=tex[k]);np.savez(S+'/r/ro_puesto.npz',**z);q=np.load(S+'/r/li_correa0.npz');np.savez(S+'/r/li_correa.npz',V=cede(q['V'].astype(float),X,F,tel),F=q['F'])
def aparta(H,Fh,V,te,h=.0015,ancho=.019,tope=.028):       # al abrir mucho la boca baja la barba: las puntas de la camisa se abren para que no la tapen. H: la cabeza ya con el gesto; visto de frente
    from relleno import reparte
    c=H[Fh].mean(1);f=Fh[(c[:,2]<.0)&(c[:,1]>.030)&(np.abs(c[:,0]-EJE[0])<.105)];P=reparte(H,f,.0012);xs,zs=-.16,-.20;W_,A_=int(.28/h),int(.24/h);i=((P[:,2]-zs)/h).astype(int);j=((P[:,0]-xs)/h).astype(int);k=(i>=0)&(i<A_)&(j>=0)&(j<W_);Y=np.full(A_*W_,-9.);np.maximum.at(Y,i[k]*W_+j[k],P[k,1]);Y=Y.reshape(A_,W_);Y=np.maximum.reduce([Y]+[np.roll(np.roll(Y,a,0),b,1) for a in(-1,0,1) for b in(-1,0,1)]);tapa=lambda x,y,z:(lambda q:(q>-1)&(y>q-.003))(Y[np.clip(((z-zs)/h).astype(int),0,A_-1),np.clip(((x-xs)/h).astype(int),0,W_-1)])
    s=np.sign(V[:,0]-EJE[0]);q=np.flatnonzero((te>.5)&(V[:,2]>-.105)&(V[:,1]>.03));e=np.zeros(len(V));pend=q[tapa(V[q,0],V[q,1],V[q,2])]
    for d in np.arange(.001,tope,.001):e[pend]=d;pend=pend[tapa(V[pend,0]+s[pend]*d,V[pend,1],V[pend,2])]
    m=np.flatnonzero(e>0);D=np.zeros(len(V))
    if len(m):
        for g in(1,-1):
            k=np.flatnonzero((s==g)&(te>.25));b=m[s[m]==g]
            if len(b):D[k]=(e[b][None]*np.exp(-(np.linalg.norm(V[k][:,None]-V[b][None],axis=2)/ancho)**2/2)).max(1)
    D*=ss((V[:,2]+.150)/.035);return np.stack([s*D,0*D,-.25*D],1)
def sin_retales(a):                                     # detrás de cada oreja, la cabeza trae un retal del doblez de la camisa, que ya hace el cuello: asomaba entre los rizos
    import pickle
    a={k:a[k] for k in a.files};F=a['F'];col=pickle.load(open(S+'/r/web_gestos.pkl','rb'))['col'][:,0];x,y,z=a['V'][F].mean(1).T;q=(F<int(a['n'])).all(1)&(a['M']==0)&(np.abs(x-EJE[0])>.0795)&(y>.024)&(y<.0365)&(z>.004)&(z<.016);q[q]&=col[F[q]].mean(1)>.12;print('retales de la camisa en la cabeza: fuera',q.sum(),'caras');a.update(F=F[~q],M=a['M'][~q],U=a['U'].reshape(-1,3,2)[~q].reshape(-1,2));return a
def une():
    from web_piezas import reposo,guarda_pz,NOM
    a=sin_retales(np.load(S+'/r/cabeza_recta.npz'));b=np.load(S+'/r/ho_cuello.npz');l=np.load(S+'/r/li_cuello.npz');d=np.load(S+'/r/cu_denso.npz');n=int(l['n']);rim=l['cabeza'];V,F=b['V'].astype(float),b['F'];Wc,t=pesos_cuello(V,F,np.arange(n,len(V)),d);Wh=pesos_cabeza(a['V']);H=a['V'].copy();nh=len(H);dd,i=cKDTree(d['V']).query(V,k=6);w=1/(dd+3e-4);te=(d['tela'][i]*w).sum(1)/w.sum(1)
    # los gestos que mueven el filo de la barba arrastran la piel que tiene pegada, cada vez menos
    L,_=laplaciana(len(V),F);fijo=np.flatnonzero((t<.30)|(cKDTree(V[n:]).query(V)[0]>.060));fijo=np.setdiff1d(fijo,np.arange(n,len(V)));libre=np.setdiff1d(np.arange(len(V)),np.r_[fijo,np.arange(n,len(V))]);lu=splu(L[libre][:,libre].tocsc());G={}
    for g in NOM:
        k='G_'+g;D=a[k] if k in a else np.zeros_like(H);e=np.zeros_like(V);e[n:]=D[rim];e[libre]=lu.solve(-(L[libre][:,n:]@e[n:]))
        if g in('rie','asombro','abre','triste','rabia','recelo','morros'):x=aparta(H+D,a['F'][a['M']==0],V+e,te);x[n:]=0;e+=x;print(g,'abre la camisa hasta %.0f mm'%(np.abs(x[:,0]).max()*1000))
        G[k]=np.r_[D,e[:n]]
    # la misma malla: los puntos de la costura son los de la cabeza
    re=np.r_[nh+np.arange(n),rim];W={k:np.r_[Wh.get(k,np.zeros(nh)),Wc.get(k,np.zeros(len(V)))[:n]] for k in dict.fromkeys(list(Wh)+list(Wc))};X=np.r_[H,V[:n]];K_=list(W);A=np.stack([W[k] for k in K_],1);s=np.argsort(-A,1)[:,4:];np.put_along_axis(A,s,0,1);A/=A.sum(1,keepdims=True);W={k:A[:,i] for i,k in enumerate(K_)};R,Gr=reposo(X,W,G);f=re[F];U=np.r_[a['U'],b['U']];Fr=np.r_[a['F'],f];M=np.r_[a['M'],np.full(len(f),2)];guarda_pz('Cabeza',R,Fr,W,U,M=M,**Gr);np.savez(S+'/r/cabeza_unida.npz',V=X,F=Fr,M=M)
if __name__=='__main__':
    dict(separa=separa,cose=cose,viste=viste,une=une)[sys.argv[1]]()
