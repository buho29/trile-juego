# Lo que el pelo y el cuello tapaban en el modelo de la web: la correa, desde la trabilla hasta la espalda; el cuero del chaleco a su alrededor; y lo que había debajo de las puntas de su cuello
# de camisa, que se quitan (relleno.py): las buenas las trae el busto (cuello.py). Con la textura original, sin emborronarla. La correa se desenrolla por la espalda, donde se ve entera, y con ese
# trozo se hace de una pieza. -> r/ro_vestido.npz: la ropa densa, cada cara con su textura (0: la del modelo; 1: correa; 2: cuero; 3: relleno)
import numpy as np,sys
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter,gaussian_filter1d
from scipy.spatial import cKDTree
from cine import S
from detalle import Fuente,toma,normales_punto
from ropa import sitio,CX
from web_prep import textura,lee
from web_risa import lazos
from relleno import puntas,chaleco
ss=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
mm=lambda *p:np.array(p,float)/1000
def clase(c):r,g,b=np.moveaxis(c,-1,0);tela=(r>.10)&(g>.55*r)&(b>.35*r);return (r<.14)&(g>.30*r)&~tela,tela,(r>.12)&(g>.40*r)&(b<.35*r)       # cuero, tela, oro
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
# ---- por dónde va, desde debajo de la trabilla hasta la espalda, por encima del hombro (x, hacia el jugador, altura): los bordes de fuera y de dentro
HF=mm((100,149,-146),(115,135,-121),(131,121,-94),(142,110,-74),(150,88,-51),(157,55,-33),(160,20,-29),(158,-20,-33),(152,-52,-43),(141,-80,-56),(127,-97,-76));HD=mm((39,141,-114),(52,127,-92),(64,119,-72),(75,114,-54),(84,80,-40),(90,50,-30),(89,18,-25),(88,-18,-27),(83,-52,-36),(70,-80,-54),(53,-96,-74))
O=np.array([CX,.0,-.20])                               # desde dónde se mide el radio
class Radio:                                           # hasta dónde llega el chaleco en cada dirección
    def __init__(s,P):q=P-O;s.r=np.linalg.norm(q,axis=1);s.a=cKDTree(q/s.r[:,None])
    def __call__(s,P,ancho=.022,k=60):
        q=P-O;u=q/np.linalg.norm(q,axis=-1,keepdims=True);d,i=s.a.query(u.reshape(-1,3),k=k,workers=-1);w=np.exp(-(d/ancho)**2/2)+1e-9;r=(s.r[i]*w).sum(1)/w.sum(1);return u,r.reshape(P.shape[:-1])
def ajusta(Vp,Fp,V,F,cuero):                           # el remiendo, a ras del chaleco: en el corte empieza a su misma altura, y donde queda tapado, un poco por debajo
    pol=lambda P:(lambda q,r:(q/r[:,None],r))(P-O,np.linalg.norm(P-O,axis=1));up,rp=pol(Vp);k=cuero&(V[:,2]>-.19);uv,rv=pol(V[k]);d,i=cKDTree(uv).query(up,k=6,workers=-1);tapado=d[:,0]*rp<.0022;b=np.zeros(len(V),bool)
    for l in lazos(F):
        if len(l)>=90:b[l]=True
    b=b[k]&(cKDTree(Vp).query(V[k])[0]<.012);ub,rb=uv[b],rv[b];dd,j=cKDTree(up).query(ub,k=4);dif=rb-rp[j].mean(1);dd,j=cKDTree(ub).query(up,k=40,workers=-1);x=dd*rp[:,None];w=np.exp(-(x/.006)**2)+1e-9*np.exp(-x[:,:1]/.05);sube=(dif[j]*w).sum(1)/w.sum(1)*np.exp(-(x[:,0]/.030)**2)
    r=np.where(tapado,rv[i].min(1)-.0018*ss(x[:,0]/.005),rp+np.clip(sube,-.006,.008));A=[np.unique(np.sort(np.r_[Fp[:,[0,1]],Fp[:,[1,2]],Fp[:,[2,0]]],1),axis=0)][0];g=np.maximum(np.bincount(A.ravel(),minlength=len(Vp)),1)
    for _ in range(14):r=.5*r+.5*(np.bincount(A[:,0],r[A[:,1]],len(Vp))+np.bincount(A[:,1],r[A[:,0]],len(Vp)))/g
    r=np.where(tapado,np.minimum(r,rv[i].min(1)-.0006*ss(x[:,0]/.003)),r);print('remiendo: sube %.1f mm de media donde no hay chaleco'%((r-rp)[~tapado].mean()*1000));V2=O+up*r[:,None];np.savez(S+'/r/ro_parche4.npz',V=V2,F=Fp[sin_migas(V2,Fp)]);return V2
def cinta(n,m,R,V,quedan,alto,largo,tex_n):           # la correa entera, de una pieza, sobre lo que tenga debajo -> puntos (n,m,3), por dónde va de su dibujo y su largo
    a,la=recorrido(HF,n);b,lb=recorrido(HD,n);L=(la+lb)/2;s=np.linspace(0,L,n)[:,None];t=np.linspace(0,1,m);G=a[:,None]*(1-t)[None,:,None]+b[:,None]*t[None,:,None];u,r=R(G);g=lambda q,x,y:gaussian_filter(q,(max(x*n/520,.1),max(y*m/152,.1)),mode='nearest');base=g(r,18,8)+.0046
    # donde asoma la del modelo, a su altura; un pelo por encima
    q=V[quedan]-O;rv=np.linalg.norm(q,axis=1);d,i=cKDTree(q/rv[:,None]).query(u.reshape(-1,3),k=8,workers=-1);ro=np.quantile(rv[i],.75,axis=1).reshape(n,m);hay=(d[:,0]*r.ravel()<.0030).reshape(n,m);w=hay*(1-ss((s-.060)/.030)*(1-ss((s-L+.060)/.020)));sube=g(np.where(hay,ro-base,0)*w,16,9)/np.maximum(g(w,16,9),1e-3);x=np.linspace(0,L,n)/largo+.06;x=.03+.94*np.abs(x%2-1);al=gaussian_filter(alto,(6,1.5))[(x*(tex_n-1)).astype(int)][:,(t*(alto.shape[1]-1)).astype(int)]
    r=base+sube*np.clip(g(w,10,6)*1.5,0,1)+.0006+al*.7
    # por delante sale de debajo de la trabilla, y en la espalda se mete debajo de la melena
    for k,e in((1-ss((s-.004)/.012),.0010),(ss((s-L+.022)/.022),.0012)):r=r*(1-k)+(ro-e)*k
    P=O+u*r[...,None];lado=lambda c:(O+u[:,c]*(r[:,c]-.0065)[:,None])[:,None];return np.concatenate([lado(0),P,lado(-1)],1),1-x,np.r_[0,t,1],L
def caras(n,m,V):
    i=np.arange(n*m).reshape(n,m);a,b,c,d=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel();f=np.r_[np.c_[a,b,c],np.c_[a,c,d]];return f if (normales_punto(V,f)*(V-O)).sum()>0 else f[:,::-1]
def sin_migas(V,F,minimo=500):from ropa import grande;return grande(V,F,minimo)[F[:,0]]      # sin los trozos sueltos pequeños
def main():
    V,F,Q,C=original();T=textura('cuerpo');Mr=textura('cuerpo',1);fu=Fuente(V,F);p=np.load(S+'/r/ro_parche3.npz');Vp,Fp=p['V'],p['F']
    tex,alto,mr,ancho,largo=desenrolla(fu,V,T,Q,Mr)
    crema=(C[:,0]>.10)&(C[:,1]>C[:,0]*.55)&(C[:,2]>C[:,0]*.35);oro=(C[:,0]>.12)&(C[:,1]>.40*C[:,0])&~crema;cuero=~crema&~oro&(C[:,0]<.14);Vp=ajusta(Vp,Fp,V,F,cuero)
    # las puntas del cuello del modelo se van (las buenas son las del busto), y el filo sucio de donde estaba el pelo
    borde=np.zeros(len(V),bool)
    for l in lazos(F):
        if len(l)>=90:borde[l]=True
    borde&=V[:,2]>-.10;viejo=puntas(V);come=(cKDTree(V[borde]).query(V)[0]<.0050)&(V[:,2]>-.10)&(C[:,0]<.30);quedan=~viejo&~come&(V[:,2]>-.20);R=Radio(np.r_[V[cuero&quedan],Vp])
    n,m=520,152;P,x,tt,L=cinta(n,m,R,V,quedan,alto,largo,tex.shape[0]);m+=2;Vc=P.reshape(-1,3);Fc=caras(n,m,Vc);uv=np.stack([np.repeat(tt[None],n,0),np.repeat(1-x[:,None],m,1)],-1).reshape(-1,2);print('correa entera: %.0f mm'%(L*1000))
    # su tono: delante, el de la que se ve junto a la trabilla; detrás, el de la espalda, y en la punta, el de la que tiene debajo
    med=np.median(tex[:,60:240].reshape(-1,3),0);d=cuero&~viejo&(V[:,1]>.10)&(V[:,0]>.060)&(V[:,0]<.112)&(np.abs(V[:,2]+.112-(V[:,0]-.085)*-.6)<.016)&(C[:,1]<.45*C[:,0]);t0=C[d].mean(0);d=(np.abs(V[:,0]-.075)<.030)&(np.abs(V[:,2]+.092)<.016)&(V[:,1]<-.05)&(C[:,1]<.43*C[:,0])&cuero;t1=np.median(C[d],0);print('tono de la correa: delante',t0.round(3),'detrás',t1.round(3));q=ss((np.linspace(0,1,n)-.35)/.5)[:,None];tc=np.repeat((t0/med*(1-q)+t1/med*q)[:,None],m,1);tj=(tt*(tex.shape[1]-1)).astype(int)
    for e,d in((0,np.linspace(0,L,n)),(-1,np.linspace(L,0,n))):
        k=np.flatnonzero(cuero&~viejo&(C[:,1]<.45*C[:,0]));_,j=cKDTree(V[k]).query(P[e],k=90);x0=gaussian_filter1d(C[k][j].mean(1),9,axis=0);i=int(round((1-x[e])*(tex.shape[0]-1)));x1=gaussian_filter1d(np.median(tex[max(i-12,0):i+13],0)[tj],9,axis=0);w=(1-ss((d-.004)/.034))[:,None,None];tc=tc*(1-w)+np.clip(x0/np.maximum(x1,1e-4),.3,1.8)[None]*w
    tc=tc.reshape(-1,3)
    # ---- el cuero: un trozo limpio de la espalda, que se repite en espejo; el tono, el del chaleco de alrededor
    gx,gz=np.meshgrid(np.linspace(-.205,-.135,560),np.linspace(-.080,-.135,440));at=V[:,1]<-.03;_,j=cKDTree(V[at][:,[0,2]]).query(np.c_[gx.ravel(),gz.ravel()],k=20,workers=-1);y=gaussian_filter(np.quantile(V[at][:,1][j],.1,axis=1).reshape(gx.shape),6);I,W,_=fu.busca(np.stack([gx,y,gz],-1).reshape(-1,3),np.tile([0,-.98,.2],(gx.size,1)));k=toma(T,(Q[I]*W[...,None]).sum(1)).reshape(*gx.shape,3);g=gaussian_filter(k,(35,35,0),mode='mirror');cu=np.clip(k/np.maximum(g,1e-4),.3,2.5)
    cu=np.concatenate([cu,cu[::-1]],0);cu=np.concatenate([cu,cu[:,::-1]],1);mk=np.median(toma(Mr,(Q[I]*W[...,None]).sum(1)),0)
    rj=C[:,1]/np.maximum(C[:,0],1e-5);limpio=cuero&~viejo&(V[:,2]>-.13)&(V[:,2]<-.055)&(rj>.42)&(cKDTree(V[borde]).query(V)[0]>.016);A=cKDTree(V[limpio]);med=np.median(C[limpio],0);print('chaleco: tono medio',med.round(4),'de',limpio.sum(),'puntos')
    def tono(P):d,i=A.query(P,k=1500,workers=-1);w=np.exp(-(d/.035)**2)+1e-9;q=(np.minimum(C[limpio][i],med*1.6)*w[...,None]).sum(1)/w.sum(1)[:,None];return .5*q+.5*med
    pp=lambda P,s=.140:np.stack([P[:,0]/s,(P[:,1]+.6*P[:,2])/.110],-1)
    # donde el chaleco del modelo trae sombras del pelo, cerca del corte: el mismo tono
    c=np.flatnonzero(~crema&(C[:,0]<.20)&(C[:,1]<.62*C[:,0])&(V[:,2]>-.105));db=cKDTree(V[borde]).query(V[c])[0];q=np.maximum(1-ss((db-.004)/.016),ss((V[c,2]+.085)/.022))*ss((V[c,2]+.105)/.025);y=V[c,1];so=np.interp(np.abs(y),[0,.055,.088,.112,.13],[.162,.160,.156,.150,.143]);q=q*np.maximum(ss((V[c,0]-so-.001)/.004),1-ss((V[c,0]-.030)/.010));cc=c[q>.02];tn=np.ones((len(V),3));l=gaussian_punto(V,F,C,cc);tn[cc]=1+(np.clip(tono(V[cc])/np.maximum(l,1e-4),.4,4)-1)*q[q>.02][:,None];print('sombras corregidas en',len(cc),'puntos')
    # el filo de la camisa, que trae el tono de la piel de al lado: del color de la camisa
    ta=np.median(C[crema&(V[:,2]<-.12)&(V[:,1]>.05)&(C[:,0]>.3)],0);da=cKDTree(np.load(S+'/r/ro_escote.npz')['V']).query(V,distance_upper_bound=.008)[0];c=np.flatnonzero(da<.0072);q=1-ss((da[c]-.0040)/.0030);l=gaussian_punto(V,F,C,c,.0035);tn[c]=1+(np.clip(ta*.93/np.maximum(l,1e-4),.7,6)-1)*q[:,None];print('camisa: tono',ta.round(3),len(c),'puntos')
    # ---- se quita lo viejo, y se rellena
    k=~(viejo|come)[F].any(1);k[k]=sin_migas(V,F[k]);Fo,Qo=F[k],Q[k];fo=Fuente(V,Fo);partes=[(V,Fo,Qo,0,tn),(Vc,Fc,uv[Fc],1,tc),(Vp,Fp,pp(Vp)[Fp],2,tono(Vp))]
    a,b,c,im,mi,a2,b2=chaleco(V,Fo,Qo,fo,T,Mr,clase,(Vp,Fp));partes.append((a2,b2,np.stack([a2[:,0]/.140,(a2[:,2]-.5*a2[:,1])/.110],-1)[b2],2,tono(a2)));b=b[sin_migas(a,b,200)];us=np.unique(b);r=np.full(len(a),-1);r[us]=np.arange(len(us));a,b,c=a[us],r[b],c[us];partes.append((a,b,c[b],3,np.ones((len(a),3))))
    o=np.cumsum([0]+[len(q[0]) for q in partes]);np.savez(S+'/r/ro_vestido.npz',V=np.concatenate([q[0] for q in partes]),F=np.concatenate([q[1]+a for q,a in zip(partes,o)]),U=np.concatenate([q[2] for q in partes]).astype(np.float32),tex=np.concatenate([np.full(len(q[1]),q[3]) for q in partes]),tono=np.concatenate([q[4] for q in partes]).astype(np.float32),correa=tex.astype(np.float32),correa_mr=mr.astype(np.float32),largo=L,cuero=cu.astype(np.float32),cuero_mr=mk,partes=np.array([len(q[0]) for q in partes]),camisa=ta,relleno=im,relleno_mr=mi)
    # la correa ligera se hace ya con pocas caras; lo demás se aligera después, con la camisa puesta (cuello.py)
    n,m=65,13;P,_,_,_=cinta(4*(n-1)+1,101,R,V,quedan,alto,largo,tex.shape[0]);P=P[::4][:,[0]+[1+i for i in(0,4,9,17,28,39,50,61,72,83,91,96,100)]+[-1]];Vl=P.reshape(-1,3);f=caras(n,m+2,Vl);np.savez(S+'/r/li_correa0.npz',V=Vl,F=f);print('correa ligera:',len(f),'caras')
def gaussian_punto(V,F,C,k,radio=.012):                 # el tono de alrededor de cada punto
    d,i=cKDTree(V).query(V[k],k=400,workers=-1);w=np.exp(-(d/radio)**2)+1e-9;return (C[i]*w[...,None]).sum(1)/w.sum(1)[:,None]
if __name__=='__main__':main()
