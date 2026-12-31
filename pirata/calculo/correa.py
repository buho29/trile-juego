# Lo que el pelo tapaba en el modelo de la web: la correa al pasar por encima del hombro, y el cuero del chaleco a su alrededor. Con la textura original, sin emborronarla.
# La correa se desenrolla por la espalda, donde se ve entera, y con ese trozo se hace el que falta. -> r/ro_vestido.npz: la ropa densa, cada cara con su textura (0: la del modelo; 1: correa; 2: cuero)
import numpy as np,sys
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter,gaussian_filter1d
from scipy.spatial import cKDTree
from cine import S
from detalle import Fuente,toma,normales_punto
from ropa import sitio,CX
from web_prep import textura,lee
from web_risa import lazos
ss=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
mm=lambda *p:np.array(p,float)/1000
def recorrido(P,n):                                    # curva suave por unos puntos, a paso igual -> puntos y largo
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];c=CubicSpline(d,P);x=c(np.linspace(0,d[-1],n*4));l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(x,axis=0),axis=1))];return np.stack([np.interp(np.linspace(0,l[-1],n),l,x[:,k]) for k in range(P.shape[1])],1),l[-1]
def original():                                        # la ropa recortada, con la UV del modelo de la web en cada esquina
    z=np.load(S+'/r/obj_cuerpo.npz');w=lee('cuerpo');F,U=z['F'],w['U'];a=np.load(S+'/r/ro_tronco.npz');l=np.load(S+'/r/ro_tronco_l.npz');d,i=cKDTree(sitio(z['V'])).query(a['V'],workers=-1);assert d.max()<1e-7
    k=lambda f:(lambda f:(f[:,0]*600000+f[:,1])*600000+f[:,2])(np.sort(f,1).astype(np.int64));t=k(F);o=np.argsort(t);A=i[a['F'][:,:3]];j=o[np.searchsorted(t[o],k(A))];Q=np.stack([U[j,(F[j]==A[:,c:c+1]).argmax(1)] for c in range(3)],1);return l['V'],a['F'][:,:3],Q.astype(np.float32),z['C'][i]
# ---- la correa, desenrollada por la espalda. Sus bordes, en milímetros (x, altura), y cuánto se apartan de esa línea, medido sobre la imagen
FUERA=mm((-90,-318),(-50,-284),(44.5,-183),(111,-95.5),(130,-74));DENTRO=mm((-145,-262),(-102,-232),(-15,-155),(32,-99),(50,-76))
AF=np.array([(0,.035),(100,.060),(200,.094),(300,.105),(450,.094),(560,.066),(650,.038),(760,-.013),(930,-.064),(1100,-.027)]);AD=np.array([(0,.972),(120,1.03),(250,1.081),(500,1.148),(650,1.17),(800,1.163),(950,1.118),(1100,1.084)])
def desenrolla(fu,V,T,U,Mr,n=900,m=300):
    x=np.linspace(130,990,n);a,la=recorrido(FUERA,1101);b,_=recorrido(DENTRO,1101);i=x.astype(int);f=np.interp(x,*AF.T);d=np.interp(x,*AD.T);f,d=gaussian_filter1d(f,30),gaussian_filter1d(d,30);t=np.linspace(-.02,1.02,m)[None]*(d-f)[:,None]+f[:,None];G=a[i][:,None]*(1-t[...,None])+b[i][:,None]*t[...,None]
    at=V[:,1]<-.03;ar=cKDTree(V[at][:,[0,2]]);_,j=ar.query(G.reshape(-1,2),k=40,workers=-1);y=np.quantile(V[at][:,1][j],.1,axis=1).reshape(n,m);y=gaussian_filter(y,4)
    P=np.stack([G[...,0],y,G[...,1]],-1).reshape(-1,3);I,W,_=fu.busca(P,np.tile([0,-.98,.2],(len(P),1)));uv=(U[I]*W[...,None]).sum(1);q=(fu.V[fu.F[I]]*W[...,None]).sum(1).reshape(n,m,3)
    alto=-(q[...,1]-gaussian_filter(q[...,1],(30,45)));base=np.quantile(alto[:,m//4:3*m//4],.5,axis=1)[:,None];alto=gaussian_filter(alto-base,1.5);ancho=np.linalg.norm(q[:,3]-q[:,-4],axis=1);print('correa: %.0f mm de ancho, %.0f de largo; su ribete sube %.1f mm'%(np.median(ancho)*1000,np.linalg.norm(np.diff(q[:,m//2],axis=0),axis=1).sum()*1000,np.quantile(alto,.97)*1000))
    c=toma(T,uv).reshape(n,m,3);l=gaussian_filter1d(c[:,60:240].mean(1),45,axis=0,mode='nearest');c=c*(l.mean(0)/l)[:,None]      # sin zonas más claras: el tono se lo pone cada extremo
    return c,alto,toma(Mr,uv).reshape(n,m,3),float(np.median(ancho)),float(np.linalg.norm(np.diff(gaussian_filter(q[:,m//2],(4,0)),axis=0),axis=1).sum())
# ---- por dónde va en el hombro (x, hacia el jugador, altura): el borde de fuera se ve en el modelo hasta arriba; el de dentro queda debajo del cuello de la camisa y del pelo
HF=mm((139,130,-95),(146,112,-75),(152,88,-52),(158,55,-34),(160,20,-30),(158,-20,-34),(152,-52,-44),(141,-80,-57),(126,-98,-77));HD=mm((104,128,-84),(103,108,-64),(99,82,-42),(91,50,-30),(89,18,-25),(88,-18,-27),(83,-52,-36),(70,-80,-54),(52,-96,-75))
O=np.array([CX,.0,-.20])                               # desde dónde se mide el radio
class Radio:                                           # hasta dónde llega el chaleco en cada dirección
    def __init__(s,P):q=P-O;s.r=np.linalg.norm(q,axis=1);s.a=cKDTree(q/s.r[:,None])
    def __call__(s,P,ancho=.022,k=60):
        q=P-O;u=q/np.linalg.norm(q,axis=-1,keepdims=True);d,i=s.a.query(u.reshape(-1,3),k=k,workers=-1);w=np.exp(-(d/ancho)**2/2)+1e-9;r=(s.r[i]*w).sum(1)/w.sum(1);return u,r.reshape(P.shape[:-1])
def de_frente(V,cx):                                   # el cuello de la camisa, visto como lo ve el jugador: x e y a 0,09 mm, y cuánto se acerca
    d=np.array([.12,.94,.32]);d/=np.linalg.norm(d);a=np.cross([0,0,1.],d);a/=np.linalg.norm(a);b=np.cross(d,a);q=V-[cx,.10,-.055];return 550+(q@a)/.00009,550-(q@b)/.00009,q@d
def ajusta(Vp,Fp,V,F,cuero):                           # el remiendo, a ras del chaleco: en el corte empieza a su misma altura, y donde queda tapado, un poco por debajo
    pol=lambda P:(lambda q,r:(q/r[:,None],r))(P-O,np.linalg.norm(P-O,axis=1));up,rp=pol(Vp);k=cuero&(V[:,2]>-.19);uv,rv=pol(V[k]);d,i=cKDTree(uv).query(up,k=6,workers=-1);tapado=d[:,0]*rp<.0022;b=np.zeros(len(V),bool)
    for l in lazos(F):
        if len(l)>=90:b[l]=True
    b=b[k]&(cKDTree(Vp).query(V[k])[0]<.012);ub,rb=uv[b],rv[b];dd,j=cKDTree(up).query(ub,k=4);dif=rb-rp[j].mean(1);dd,j=cKDTree(ub).query(up,k=40,workers=-1);x=dd*rp[:,None];w=np.exp(-(x/.006)**2)+1e-9*np.exp(-x[:,:1]/.05);sube=(dif[j]*w).sum(1)/w.sum(1)*np.exp(-(x[:,0]/.030)**2)
    r=np.where(tapado,rv[i].min(1)-.0018*ss(x[:,0]/.005),rp+np.clip(sube,-.006,.008));A=[np.unique(np.sort(np.r_[Fp[:,[0,1]],Fp[:,[1,2]],Fp[:,[2,0]]],1),axis=0)][0];g=np.maximum(np.bincount(A.ravel(),minlength=len(Vp)),1)
    for _ in range(14):r=.5*r+.5*(np.bincount(A[:,0],r[A[:,1]],len(Vp))+np.bincount(A[:,1],r[A[:,0]],len(Vp)))/g
    r=np.where(tapado,np.minimum(r,rv[i].min(1)-.0006*ss(x[:,0]/.003)),r);print('remiendo: sube %.1f mm de media donde no hay chaleco'%((r-rp)[~tapado].mean()*1000));V2=O+up*r[:,None];z=dict(np.load(S+'/r/ro_parche3.npz'));np.savez(S+'/r/ro_parche4.npz',V=V2,F=z['F']);return V2
def main():
    V,F,Q,C=original();T=textura('cuerpo');Mr=textura('cuerpo',1);fu=Fuente(V,F);p=np.load(S+'/r/ro_parche3.npz');Vp,Fp=p['V'],p['F']
    tex,alto,mr,ancho,largo=desenrolla(fu,V,T,Q,Mr)
    crema=(C[:,0]>.10)&(C[:,1]>C[:,0]*.55)&(C[:,2]>C[:,0]*.35);oro=(C[:,0]>.12)&(C[:,1]>.40*C[:,0])&~crema;cuero=~crema&~oro&(C[:,0]<.14);Vp=ajusta(Vp,Fp,V,F,cuero);R=Radio(np.r_[V[cuero&(V[:,2]>-.2)],Vp])
    def correa(n,m,falda=True):                        # -> puntos (n,m,3): s de delante atrás, t de fuera adentro
        a,la=recorrido(HF,n);b,lb=recorrido(HD,n);L=(la+lb)/2;s=np.linspace(0,1,n);t=np.linspace(0,1,m);G=a[:,None]*(1-t)[None,:,None]+b[:,None]*t[None,:,None];u,r=R(G);r=gaussian_filter(r,(max(n*.012/L,.1),max(m*.05,.1)),mode='nearest')
        ce=ss(np.minimum(s,1-s)*L/.030)[:,None];x=(1-s)*L/largo*(tex.shape[0]-1);x=np.abs((x+tex.shape[0]-1)%(2*(tex.shape[0]-1))-(tex.shape[0]-1));al=gaussian_filter(alto,(6,1.5))[x.astype(int)][:,(t*(alto.shape[1]-1)).astype(int)]
        return G,u,r+.0006+ce*(.0046+al*1.0),x/(tex.shape[0]-1),t,L
    n,m=460,150;G,u,r,x,t,L=correa(n,m);P=O+u*r[...,None];print('hombro: %.0f mm de correa'%(L*1000))
    # los lados bajan hasta el chaleco
    bajo=lambda k:O+u[:,k]*(R(G[:,[k]])[1][:,0]-.002)[:,None];P=np.concatenate([bajo(0)[:,None],P,bajo(-1)[:,None]],1);tt=np.r_[0,t,1];m+=2;id_=np.arange(n*m).reshape(n,m);a,b,c,d=id_[:-1,:-1].ravel(),id_[:-1,1:].ravel(),id_[1:,1:].ravel(),id_[1:,:-1].ravel();Fc=np.r_[np.c_[a,b,c],np.c_[a,c,d]];Vc=P.reshape(-1,3);uv=np.stack([np.repeat(tt[None],n,0),np.repeat(1-x[:,None],m,1)],-1).reshape(-1,2)
    nn=normales_punto(Vc,Fc)
    if (nn*(Vc-O)).sum()<0:Fc=Fc[:,::-1]
    de=(np.abs(V[:,0]-.128)<.022)&(np.abs(V[:,2]+.092)<.014)&(V[:,1]>.09)&(C[:,1]<.42*C[:,0])&cuero;q=ss((np.linspace(0,1,n)-.30)/.45)[:,None];tc=np.median(C[de],0)/np.median(tex[:,60:240].reshape(-1,3),0);print('correa: delante,',np.median(C[de],0).round(3),'de',de.sum(),'puntos;',tc.round(2),'veces la de atrás');at=(np.abs(V[:,0]-.075)<.030)&(np.abs(V[:,2]+.092)<.016)&(V[:,1]<-.05)&(C[:,1]<.43*C[:,0])&cuero;ta=np.median(C[at],0)/np.median(tex[:,60:240].reshape(-1,3),0);tc=np.repeat((np.clip(tc,.4,1.6)*(1-q)+np.clip(ta,.4,1.6)*q)[:,None],m,1);tj=(tt*(tex.shape[1]-1)).astype(int)
    for e,d in((0,np.linspace(0,L,n)),(-1,np.linspace(L,0,n))):      # y en las puntas, el de la correa que tiene debajo: así no se ve dónde empieza
        k=np.flatnonzero(cuero&(C[:,1]<.45*C[:,0]));_,j=cKDTree(V[k]).query(P[e],k=90);x0=gaussian_filter1d(C[k][j].mean(1),9,axis=0);i=int(round(x[e]*(tex.shape[0]-1)));x1=gaussian_filter1d(np.median(tex[max(i-12,0):i+13],0)[tj],9,axis=0);w=(1-ss((d-.004)/.034))[:,None,None];tc=tc*(1-w)+np.clip(x0/np.maximum(x1,1e-4),.3,1.8)[None]*w
    tc=tc.reshape(-1,3)
    # ---- el cuero: un trozo limpio de la espalda, que se repite en espejo; el tono, el del chaleco de alrededor
    gx,gz=np.meshgrid(np.linspace(-.205,-.135,560),np.linspace(-.080,-.135,440));at=V[:,1]<-.03;_,j=cKDTree(V[at][:,[0,2]]).query(np.c_[gx.ravel(),gz.ravel()],k=20,workers=-1);y=gaussian_filter(np.quantile(V[at][:,1][j],.1,axis=1).reshape(gx.shape),6);I,W,_=fu.busca(np.stack([gx,y,gz],-1).reshape(-1,3),np.tile([0,-.98,.2],(gx.size,1)));k=toma(T,(Q[I]*W[...,None]).sum(1)).reshape(*gx.shape,3);g=gaussian_filter(k,(35,35,0),mode='mirror');cu=np.clip(k/np.maximum(g,1e-4),.3,2.5)
    cu=np.concatenate([cu,cu[::-1]],0);cu=np.concatenate([cu,cu[:,::-1]],1);mk=np.median(toma(Mr,(Q[I]*W[...,None]).sum(1)),0)
    rj=C[:,1]/np.maximum(C[:,0],1e-5);z=lazos(F);hueco=np.zeros(len(V),bool)
    for l in z:
        if len(l)>=90:hueco[l]=True
    borde=V[hueco&(V[:,2]>-.10)];limpio=cuero&(V[:,2]>-.13)&(V[:,2]<-.055)&(rj>.42)&(cKDTree(borde).query(V)[0]>.016);A=cKDTree(V[limpio]);med=np.median(C[limpio],0);print('chaleco: tono medio',med.round(4),'de',limpio.sum(),'puntos')
    def tono(P):d,i=A.query(P,k=1500,workers=-1);w=np.exp(-(d/.035)**2)+1e-9;q=(np.minimum(C[limpio][i],med*1.6)*w[...,None]).sum(1)/w.sum(1)[:,None];return .5*q+.5*med
    pp=lambda P,s=.140:np.stack([P[:,0]/s,(P[:,1]+.6*P[:,2])/.110],-1)
    # donde el chaleco del modelo trae sombras del pelo, cerca del corte: el mismo tono
    c=np.flatnonzero(~crema&(C[:,0]<.20)&(C[:,1]<.62*C[:,0])&(V[:,2]>-.105));db=cKDTree(borde).query(V[c])[0];q=np.maximum(1-ss((db-.004)/.016),ss((V[c,2]+.085)/.022))*ss((V[c,2]+.105)/.025);y=V[c,1];so=np.interp(np.abs(y),[0,.055,.088,.112,.13],[.162,.160,.156,.150,.143]);q=q*np.maximum(ss((V[c,0]-so-.001)/.004),1-ss((V[c,0]-.030)/.010));cc=c[q>.02];tn=np.ones((len(V),3));l=gaussian_punto(V,F,C,cc);tn[cc]=1+(np.clip(tono(V[cc])/np.maximum(l,1e-4),.4,4)-1)*q[q>.02][:,None]
    # el filo de la camisa, que trae el tono de la piel de al lado, y el cuello, que trae la sombra del pelo: del color de la camisa
    ta=np.median(C[crema&(V[:,2]<-.12)&(V[:,1]>.05)&(C[:,0]>.3)],0);da=cKDTree(np.load(S+'/r/ro_escote.npz')['V']).query(V,distance_upper_bound=.008)[0];cu2=crema&(V[:,2]>-.105);c=np.flatnonzero((da<.0072)|cu2);q=np.maximum(np.where(da[c]<1,1-ss((np.minimum(da[c],1)-.0040)/.0030),0),np.where(cu2[c],ss((V[c,2]+.105)/.025),0));l=gaussian_punto(V,F,C,c,.0035);tn[c]=1+(np.clip(ta*.93/np.maximum(l,1e-4),.7,6)-1)*q[:,None];print('camisa: tono',ta.round(3),len(c),'puntos')
    # donde las puntas del cuello tocan el pelo, el dibujo del modelo se sale: a un lado de su filo, tela; al otro, correa o chaleco
    sin=np.ones(len(V))
    for cx,s,fx,fy,de in((.09,1,(478,470,505,512,508),(470,560,680,850,1100),np.median(C[(np.abs(V[:,0]-.128)<.022)&(np.abs(V[:,2]+.092)<.014)&(V[:,1]>.09)&(C[:,1]<.42*C[:,0])&cuero],0)),(-.13,-1,(622,630,645,672,710),(455,540,650,850,1100),med)):
        x_,y_,h_=de_frente(V,cx);k=(np.abs(x_-500)<500)&(y_>440)&(y_<1100)&(h_>-.06);lado=(np.interp(y_,fy,fx)-x_)*s;c=np.flatnonzero(k&(lado>-6)&(lado<150)&(C.sum(1)>1.25*de.sum()));l=gaussian_punto(V,F,C,c,.0016);q=ss((lado[c]+6)/10)*(1-ss((lado[c]-110)/40));tn[c]=1+(np.clip(de/np.maximum(l,1e-4),.05,3)-1)*q[:,None];sin[c]=1-q
        c=np.flatnonzero(k&(lado<4)&(lado>-70)&(y_<720)&(C[:,0]<.30));l=gaussian_punto(V,F,C,c,.0016);tn[c]=np.clip(ta*.85/np.maximum(l,1e-4),1,14);sin[c]=0;print('cuello:',len(c),'puntos de tela a oscuras')
    print('sombras corregidas en',len(cc),'puntos')
    np.savez(S+'/r/ro_vestido.npz',V=np.r_[V,Vc,Vp],F=np.r_[F,Fc+len(V),Fp+len(V)+len(Vc)],U=np.r_[Q,uv[Fc],(pp(Vp))[Fp]].astype(np.float32),tex=np.r_[np.zeros(len(F),int),np.ones(len(Fc),int),np.full(len(Fp),2)],tono=np.r_[tn,tc,tono(Vp)].astype(np.float32),metal=np.r_[sin,np.ones(len(Vc)+len(Vp))].astype(np.float32),correa=tex.astype(np.float32)[...],correa_mr=mr.astype(np.float32),cuero=cu.astype(np.float32),cuero_mr=mk,partes=np.array([len(V),len(Vc),len(Vp)]))
    # la correa ligera
    n,m=40,9;t=np.array([0,.03,.10,.19,.5,.81,.90,.97,1]);G,u,r,x,_,_=correa(200,101);i=np.linspace(0,199,n).astype(int);j=(t*100).astype(int);P=O+(u*r[...,None])[i][:,j];b0,b1=bajo2(R,G[i],u[i]);P=np.concatenate([b0[:,None],P,b1[:,None]],1);m+=2;id_=np.arange(n*m).reshape(n,m);a,b,c,d=id_[:-1,:-1].ravel(),id_[:-1,1:].ravel(),id_[1:,1:].ravel(),id_[1:,:-1].ravel();f=np.r_[np.c_[a,b,c],np.c_[a,c,d]];Vl=P.reshape(-1,3)
    if (normales_punto(Vl,f)*(Vl-O)).sum()<0:f=f[:,::-1]
    np.savez(S+'/r/li_correa.npz',V=Vl,F=f);print('correa ligera:',len(f),'caras')
def bajo2(R,G,u):return [O+u[:,k]*(R(G[:,[k]])[1][:,0]-.002)[:,None] for k in(0,-1)]
def gaussian_punto(V,F,C,k,radio=.012):                 # el tono de alrededor de cada punto
    d,i=cKDTree(V).query(V[k],k=400,workers=-1);w=np.exp(-(d/radio)**2)+1e-9;return (C[i]*w[...,None]).sum(1)/w.sum(1)[:,None]
if __name__=='__main__':main()
