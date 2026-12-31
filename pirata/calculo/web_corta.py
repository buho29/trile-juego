# Cabeza de la web, 2: abre el ojo y la boca. Corta la malla justo por el filo de los párpados y por la línea de los labios. -> r/wk_sonrisa.npz
import numpy as np,json
from scipy.interpolate import PchipInterpolator,splprep,splev,griddata
from scipy.spatial import cKDTree
from cine import S
from hornea_np import normales3
from colores import dentro_de
from web_cabeza import ESC,OJO,RO
W=.36
def met(x,z):return (np.asarray(x,float)-0)*ESC,(np.asarray(z,float)-OJO[2])*ESC
def ojo_borde():                                     # la abertura del ojo, en (x, z) de frente: arriba de fuera adentro y abajo de vuelta
    CF=json.load(open(S+'/r/refs_wsonrisa.json'));q=lambda P:np.array([met(-(p[0]-500)/1000*W,.02-(p[1]-500)/1000*W) for p in P]);a,b=q(CF['ojo_arriba']),q(CF['ojo_abajo'])
    def fina(P,n=60):s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];t=np.linspace(0,s[-1],n);return np.c_[PchipInterpolator(s,P[:,0])(t),PchipInterpolator(s,P[:,1])(t)]
    a,b=fina(a),fina(b);return a,b
LABIO=[(100,352),(150,390),(200,412),(250,427),(300,440),(350,455),(400,468),(450,477),(495,480),(540,478),(590,468),(650,452),(700,440),(750,428),(800,415),(850,392),(895,357)]      # la línea de la boca, sobre la foto rg_sonrisa3
def labio_linea(P,N):
    x,z=met([-(p-500)/1000*.2 for p,_ in LABIO],[-.045-(q-500)/1000*.2 for _,q in LABIO]);o=np.argsort(x);x,z=x[o],z[o];f=PchipInterpolator(x,z);k=(N[:,1]>-.2)&(np.abs(P[:,0])<.05)&(P[:,2]>z.min()-.012)&(P[:,2]<z.max()+.012)&(P[:,1]>.0)
    # el fondo del surco entre los labios, buscado cerca de la línea marcada
    xs=np.linspace(x[0],x[-1],90);ds=np.linspace(-.0028,.0028,29);G=np.stack([np.repeat(xs[:,None],29,1),f(xs)[:,None]+ds],-1);y=griddata(P[k][:,[0,2]],P[k][:,1],G.reshape(-1,2)).reshape(90,29);y=y+np.abs(ds)*.12;d=ds[np.nanargmin(np.where(np.isnan(y),9,y),1)]
    from scipy.ndimage import gaussian_filter1d,median_filter
    d=gaussian_filter1d(median_filter(d,9),3)*np.clip(np.minimum(xs-xs[0],xs[-1]-xs)/.006,0,1);return PchipInterpolator(xs,f(xs)+d),xs[0],xs[-1],np.abs(d).max()
def distancia(P2,cur):                                # con signo a una curva cerrada: positiva fuera; y hacia dónde crece
    d,i=cKDTree(cur).query(P2);m=len(cur);a,b=cur[i],cur[(i+1)%m];c=cur[(i-1)%m];best=np.full(len(P2),9.);pt=np.zeros_like(P2)
    for p,q in((a,b),(c,a)):
        e=q-p;t=np.clip(((P2-p)*e).sum(1)/np.maximum((e*e).sum(1),1e-18),0,1);h=p+e*t[:,None];dd=np.linalg.norm(P2-h,axis=1);k=dd<best;best[k]=dd[k];pt[k]=h[k]
    s=np.where(dentro_de([tuple(q) for q in cur],P2[:,0],P2[:,1]),-1.,1.);return best*s,pt
def parte(V,F,A,fi,vale):
    """Parte las aristas por donde fi cambia de signo (vale: aristas en las que se puede, por sus dos puntos y dónde cae). A: datos por punto. Devuelve también fi, con ceros en el corte"""
    E=np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1);cod=E[:,0]*len(V)+E[:,1];u_,ix,inv=np.unique(cod,return_index=True,return_inverse=True);inv=inv.ravel();e=E[ix];a,b=e.T;cr=fi[a]*fi[b]<0;t=np.where(cr,fi[a]/np.where(cr,fi[a]-fi[b],1),0);Q=V[a]*(1-t[:,None])+V[b]*t[:,None];cr&=vale(Q);n=len(V);num=np.full(len(e),-1);num[cr]=n+np.arange(cr.sum());V=np.r_[V,Q[cr]];A={k:np.r_[v,v[a[cr]]*(1-t[cr,None])+v[b[cr]]*t[cr,None]] for k,v in A.items()};fi=np.r_[fi,np.zeros(cr.sum())]
    m=len(F);M=np.c_[num[inv[:m]],num[inv[m:2*m]],num[inv[2*m:]]];k=(M>=0).sum(1);out=[F[k==0]]
    for r in range(3):
        f=np.roll(F,-r,1);q=np.roll(M,-r,1);s=(k==1)&(q[:,0]>=0);out+=[np.c_[f[s,0],q[s,0],f[s,2]],np.c_[q[s,0],f[s,1],f[s,2]]]
        s=(k==2)&(q[:,1]<0);out+=[np.c_[f[s,0],q[s,0],q[s,2]],np.c_[q[s,0],f[s,1],f[s,2]],np.c_[q[s,0],f[s,2],q[s,2]]]
    assert (k<3).all();return V,np.concatenate(out),A,fi
def arrima(V,N,fi,pt,zona,h):                          # los puntos casi encima del corte se llevan a él, para no dejar astillas
    k=zona&(np.abs(fi)<h);d=pt[k]-V[k][:,[0,2]];n=N[k];dy=-(n[:,0]*d[:,0]+n[:,2]*d[:,1])/np.maximum(n[:,1],.35);V[k]+=np.c_[d[:,0],np.clip(dy,-.001,.001),d[:,1]];fi[k]=0;return V,fi
if __name__=='__main__':
    z=np.load(S+'/r/wc_sonrisa.npz');V,F=z['V'].copy(),z['F'];A=dict(C=z['C']);N=normales3(V,F)
    # ojo
    a,b=ojo_borde();cur=np.r_[a[:-1],b[::-1][:-1]];ce=np.array([OJO[0],0,0])*ESC;r=RO*ESC;zona=(np.linalg.norm(V-ce,axis=1)<.030)&(V[:,1]>.004);fi=np.full(len(V),9.);fi[zona],pt_=distancia(V[zona][:,[0,2]],cur);pt=np.zeros((len(V),2));pt[zona]=pt_;V,fi=arrima(V,N,fi,pt,zona&(N[:,1]>.2),.00016)
    V,F,A,fi=parte(V,F,A,fi,lambda Q:(np.linalg.norm(Q-ce,axis=1)<.030)&(Q[:,1]>.004));f=fi[F];fuera=(f<=0).all(1);V0=V;F=F[~fuera];A['ojo']=np.where(fi==0,1.,0.)[:,None];print('ojo: caras quitadas',fuera.sum(),'puntos en el filo',int((fi==0).sum()),'separados del globo, mm',np.quantile((np.linalg.norm(V[fi==0]-ce,axis=1)-r)*1000,[0,.1,.5,.9,1]).round(2))
    # boca
    N=normales3(V,F);g,x0,x1,mv=labio_linea(V,N);print('boca de',round(x0,4),'a',round(x1,4),'surco movido hasta',round(mv*1000,2),'mm')
    zona=(np.abs(V[:,0])<.05)&(np.abs(V[:,2]-g(np.clip(V[:,0],x0,x1)))<.008)&(V[:,1]>.0)&(N[:,1]>-.3);fi=np.full(len(V),9.);fi[zona]=(V[:,2]-g(np.clip(V[:,0],x0,x1)))[zona];lejos=(V[:,0]<x0)|(V[:,0]>x1);pt=np.c_[V[:,0],g(np.clip(V[:,0],x0,x1))];V,fi=arrima(V,N,fi,pt,zona&~lejos&(N[:,1]>.2),.00016);fi=np.where(zona,fi,np.where(V[:,2]>g(np.clip(V[:,0],x0,x1)),9.,-9.))
    V,F,A,fi=parte(V,F,A,fi,lambda Q:(Q[:,0]>x0)&(Q[:,0]<x1)&(Q[:,1]>.0)&(np.abs(Q[:,2]-g(np.clip(Q[:,0],x0,x1)))<1e-3))
    co=np.flatnonzero((fi==0)&(V[:,1]>0));dentro=co[(V[co,0]>x0+.0009)&(V[co,0]<x1-.0009)];baja=V[F].mean(1)[:,2]<g(np.clip(V[F].mean(1)[:,0],x0,x1));re=np.arange(len(V));re[dentro]=len(V)+np.arange(len(dentro));F=np.where(baja[:,None],re[F],F);V=np.r_[V,V[dentro]];A={k:np.r_[v,v[dentro]] for k,v in A.items()};lab=np.zeros(len(V));lab[dentro]=1;lab[re[dentro]]=-1;A['labio']=lab[:,None]      # 1: filo del labio de arriba; -1: del de abajo
    us=np.unique(F);re=np.full(len(V),-1);re[us]=np.arange(len(us));V,F=V[us],re[F];A={k:v[us] for k,v in A.items()}
    e=np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1);u_,n=np.unique(e,axis=0,return_counts=True);bo=u_[n==1];q=np.unique(bo);cerca=(V[q,1]>0)&(V[q,2]>-.09);print('aristas de borde en la cara',int(((V[bo[:,0],1]>0)&(V[bo[:,0],2]>-.09)).sum()),'raras',int((n>2).sum()),'| labio',int((A['labio']>0).sum()),int((A['labio']<0).sum()),'| ojo',int((A['ojo']>0).sum()))
    np.savez(S+'/r/wk_sonrisa.npz',V=V,F=F,**A,boca=np.array([x0,x1]),linea=np.c_[np.linspace(x0,x1,120),g(np.linspace(x0,x1,120))],filo=cur);print(len(V),'puntos',len(F),'caras')
    json.dump(dict(sal='wk',ancho=900,alto=900,muestras=6,escala=.45,centro=[0,0,0],mallas=[dict(npz=S+'/r/wk_sonrisa.npz',nombre='o',C='C',rug=.8)],vistas=[dict(cam=[.034,1.5,0],mira=[.034,0,0],orto=.055,nombre='ojo'),dict(cam=[.9,1.1,.2],mira=[.034,.02,0],orto=.06,nombre='ojo de lado'),dict(cam=[0,1.5,-.065],mira=[0,0,-.065],orto=.12,nombre='boca')]),open(S+'/r/wk_t.json','w'))
