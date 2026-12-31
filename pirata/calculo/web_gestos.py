# Cabeza de la web, 5: todos los gestos (con las marcas de marcas.py), el canto de los párpados, el interior de la boca y la lengua. -> r/web_gestos.pkl
import numpy as np,pickle
from scipy.spatial import cKDTree
from scipy.ndimage import median_filter
import scipy.sparse as sp,scipy.sparse.linalg as sl
from cine import S
from hornea_np import normales3
from ajusta import aristas,laplaciana
from visible import crece
from bordes import alisa_bordes
from web_cabeza import ESC,OJO,RO,carga,media,trozos
from web_corta import met
from web_risa import prepara,lazos,cadenas,ss,curva,ARR,ABA
from web_lineas import Lineas,morro
import marcas as M
CE=np.array([OJO[0],0,0])*ESC;R=RO*ESC;EJE=np.array([0,-.055,-.030])          # el globo del ojo; el eje de la mandíbula, delante de las orejas
NOM=('cierraL','cierraR','guina','cejaL','cejaR','ceno','sonrieL','sonrieR','abre','dientes','morros','rie',
 'seriaL','seriaR','triste','rabia','recelo','asombro','infla','pena','ojazo','frunce','cae')        # los de la segunda fila solo los trae él (mira vida.js): bocas enteras; mofletes; ceja de pena; ojo muy abierto; y el párpado, bajo por dentro (enfado) o por fuera (pena)
def gira(P,ang,c=EJE):q=P-c;s,k=np.sin(ang),np.cos(ang);return np.c_[q[:,0],q[:,1]*k+q[:,2]*s,q[:,2]*k-q[:,1]*s]+c      # baja lo de delante
class Campos:
    def __init__(g):
        g.X,g.F,g.col,g.ln,g.arr,g.aba=prepara();X=g.X;n=len(X);g.N=normales3(X,g.F);L=laplaciana(n,aristas(g.F));g.L=L;g.LL=(L.T@L).tocsr()+sp.identity(n)*1e-8
        l=min(lazos(g.F),key=lambda l:np.abs(np.linalg.norm(X[l]-CE,axis=1)-R).mean());g.oarr,g.oaba=cadenas(X,g.F,l);g.ojo=l;print('ojo: filo de',len(l),'puntos; boca',len(g.arr),len(g.aba));g.D={}
        g.fijo=(X[:,1]<-.060)|(X[:,2]>.055)|((X[:,2]>.030)&(g.col[:,0]>.1)&(g.col[:,1]<.2*g.col[:,0]))          # orejas, pelo, sombrero y pañuelo
    def suave(g,pin,val):                             # lo más suave posible que vale val en los puntos pin
        n=len(g.X);p,i=np.unique(pin,return_index=True);val=np.asarray(val,float)[i];libre=np.setdiff1d(np.arange(n),p);A=g.LL.tocsc();y=np.zeros((n,)+val.shape[1:]);y[p]=val;b=-(A[libre][:,p]@val);y[libre]=sl.splu(A[libre][:,libre].tocsc()).solve(b);return y
    def cerca(g,x,z,r,mas=None):k=(np.hypot(g.X[:,0]-x,g.X[:,2]-z)<r)&(g.N[:,1]>.0)&(g.X[:,1]>-.03);return np.flatnonzero(k if mas is None else k&mas)
    # ---- párpados
    def bordes(g):
        o=[]
        for c in(g.oarr,g.oaba):q=g.X[c]-CE;o.append((q[:,0],np.arctan2(q[:,2],q[:,1])))
        (xa,ta),(xb,tb)=o;xs=np.linspace(max(xa.min(),xb.min()),min(xa.max(),xb.max()),60);from scipy.ndimage import gaussian_filter1d as gf;f=lambda x,t:gf(np.interp(xs,x[np.argsort(x)],t[np.argsort(x)]),1.5,mode='nearest');return xs,f(xa,ta),f(xb,tb)
    def parpado(g,baja,sube,grueso=.0013,lejos=.0085):   # cuánto baja el de arriba y cuánto sube el de abajo (si es negativo, se abre): un número, o según el sitio (-1, junto a la nariz; 1, por fuera)
        X=g.X;xs,ta,tb=g.bordes();h=np.maximum(ta-tb,0);q=X-CE;zona=np.flatnonzero((np.linalg.norm(q,axis=1)<.034)&(X[:,1]>.0));p=q[zona];x=p[:,0];H=np.interp(x,xs,h,left=0,right=0);da=cKDTree(X[g.oarr]).query(X[zona])[0];db=cKDTree(X[g.oaba]).query(X[zona])[0];an=np.arctan2(p[:,2],p[:,1]);de_arr=(da<db)|np.isin(zona,g.oarr);de_arr&=~np.isin(zona,g.oaba[1:-1]);D=np.zeros_like(X)
        r=np.clip(x/.0155,-1,1);cb,cs=[np.asarray(f(r) if callable(f) else np.full(len(r),float(f))) for f in(baja,sube)];wa=np.where(de_arr,1-ss((da-.0009)/.0062),0)*(cb!=0);wb=np.where(~de_arr,1-ss((db-.0006)/lejos),0)*(cs!=0);w=np.maximum(wa,wb);wa,wb=wa*cb,wb*cs;ang=an-wa*H+wb*H;s0=np.hypot(p[:,1],p[:,2]);rho=np.linalg.norm(p,axis=1)
        m=R+grueso;meta=np.sqrt(np.maximum(m*m-x*x,1e-8));lleno=np.clip(wa+wb,0,1)*np.clip(H/.25,0,1);s1=np.where(rho<m,np.maximum(s0,meta),s0);s1=s1*(1-lleno)+meta*lleno;s1=np.where(w>.02,np.maximum(s1,meta*np.clip(w*1.6,0,1)),s0);D[zona]=np.c_[x,s1*np.cos(ang),s1*np.sin(ang)]-p;return D
    def todos(g):
        X=g.X;D=g.D;fijo=np.flatnonzero(g.fijo);xc=g.ln[-1,0];ar,ab=g.arr,g.aba
        # la risa, del busto que ríe. En dos sitios el filo del labio se fue muy adentro: se endereza; y por los lados se hundía demasiado y dejaba una rendija
        d=np.load(S+'/r/risa_web.npz')['D'].copy();y=X[ab,1]+d[ab,1];me=median_filter(y,21,mode='nearest');mal=np.abs(y-me)>.008;d[ab[mal],1]=me[mal]-X[ab[mal],1];fi=np.r_[ar,ab];P=X[ab]+d[ab];hondo=np.maximum(morro(P[:,0]*1000)/1000-.009-P[:,1],0);hondo[[0,-1]]=0;le=np.flatnonzero(cKDTree(X[fi]).query(X)[0]>.022);d[:,1]+=np.maximum(g.suave(np.r_[ab,ar[1:-1],le],np.r_[hondo,np.zeros(len(ar)-2+len(le))]),0);d0=d[fi].copy();lib=np.minimum(cKDTree(X[fi]).query(X)[0]/.006,1)[:,None]
        for _ in range(14):d=d-.6*lib*(g.L@d);d[fi]=d0
        rie=d;c=Lineas(X,g.F,g.N,g.L,ar,ab,rie)
        # párpados
        D['cierraR']=g.parpado(.90,.10);D['cierraL']=np.zeros_like(X);D['guina']=g.parpado(.20,.30);D['ojazo']=g.parpado(-.17,-.42,lejos=.016);D['frunce']=g.parpado(lambda r:.30-.26*r,.12);D['cae']=g.parpado(lambda r:.20+.22*r,0)
        k=g.cerca(.044,-.026,.010);p=np.r_[fijo,g.cerca(.034,.0,.030,X[:,2]>-.012),ar,ab,k,np.flatnonzero(X[:,0]<.012)];v=np.zeros((len(p),3));i=len(p)-len(np.flatnonzero(X[:,0]<.012));v[i-len(k):i]=[.0005,.0010,.0022];D['guina']+=g.suave(p,v)
        # cejas: arrastran la correa, el parche y un poco el pañuelo
        D['cejaR']=c.ojo(M.CEJA,(28.,5.));D['cejaL']=c.ojo(M.CEJA_I);D['ceno']=c.ojo(M.CENO);D['pena']=c.ojo(M.PENA,(8.,6.))
        # bocas
        for n,B,m in(('sonrie',M.RISUENA,[(60,-20,19,17,9.)]),('seria',M.SERIA,[])):s=c.boca(B,mejilla=m);D[n+'R'],D[n+'L']=c.lado(s,1),c.lado(s,-1)
        D['triste']=c.boca(M.TRISTE,baja=12.,sale=lambda x,z:3*np.exp(-(x/30)**2-((z+71)/7)**2));D['rabia']=c.boca(M.RABIA,baja=5.);D['recelo']=c.boca(M.RECELO,otro=M.RECELO_I);D['asombro']=c.boca(M.ASOMBRO,cae=.8);D['abre']=c.boca(M.HABLA,cae=.33)
        def anillo(x,z):r=np.hypot(x/16,(z+72)/17.5);return 14*np.exp(-((r-.62)/np.where(r>.62,.42,.62))**2)
        D['morros']=c.boca(M.SOPLA,baja=7.,sale=anillo,labios=M.LABIOS);D['infla']=c.hincha([(58,-36,21,25,9.)])/1000
        # labios separados, enseñando los dientes
        xx=np.clip(np.abs(X[ar,0])/xc,0,1);sa=np.c_[0*xx,.0006*(1-xx**2),.0042*(1-xx**4)];xx=np.clip(np.abs(X[ab,0])/xc,0,1);sb=np.c_[0*xx,.0004*(1-xx**2),-.0046*(1-xx**3)];lejos=np.flatnonzero((X[:,2]>-.028)|(X[:,2]<-.098)|(np.abs(X[:,0])>.058)|(X[:,1]<0));lejos=np.setdiff1d(lejos,np.r_[ar,ab]);D['dientes']=g.suave(np.r_[lejos,ar,ab[1:-1]],np.r_[np.zeros((len(lejos),3)),sa,sb[1:-1]])
        D['rie']=rie
        for n in('seriaL','seriaR','sonrieL','sonrieR','triste','rabia','recelo','asombro','abre','ceno','pena','cejaL','cejaR','rie'):D[n]=c.desdobla(D[n],fijo=g.ojo)
        for n in D:D[n]=np.where(np.linalg.norm(D[n],axis=1,keepdims=True)<6e-5,0,D[n])
        return D
    # ---- piezas que salen del filo
    def canto(g):                                     # el canto de los párpados: del filo hacia el globo
        l=np.r_[g.oarr,g.oaba[1:-1][::-1]];f=lambda P:CE+(P-CE)/np.linalg.norm(P-CE,axis=1,keepdims=True)*(R-.0011);B=g.X[l];n=len(l);V=np.r_[B,f(B)];G={}
        for k,d in g.D.items():Y=B+d[l];G[k]=np.r_[d[l],f(Y)-f(B)] if np.abs(d[l]).max()>1e-5 else np.zeros((2*n,3))
        i=np.arange(n);j=(i+1)%n;T=np.r_[np.c_[i,j,j+n],np.c_[i,j+n,i+n]];c=V[T].mean(1);nn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);ce=B.mean(0)
        if ((ce-c)*nn).sum()<0:T=T[:,::-1]
        return dict(V=V,F=T,G=G,de=np.r_[l,l],sup=np.r_[np.arange(n)<len(g.oarr),np.arange(n)<len(g.oarr)])
    def boca(g):                                      # el interior: anillos que salen del filo de los labios hacia atrás
        l=np.r_[g.arr,g.aba[1:-1][::-1]];n=len(l);up=np.where(np.arange(n)<len(g.arr),1.,-1.);xc=g.ln[-1,0];up=up*np.sqrt(np.clip(1-(g.X[l,0]/xc)**2,0,1));B=g.X[l];cb=np.array([0,B[:,1].min()-.012,B[:,2].mean()])
        an=[(0.,0.,1.,1.),(.0022,.0016,1.,1.),(.0060,.0030,.985,1.),(.016,.0070,.95,.96),(.034,.0090,.80,.80),(.052,.0060,.50,.50)]      # hacia atrás, separa arriba y abajo, estrecha, y cuánto sigue al gesto
        V=[];G={k:[] for k in g.D}
        for at,se,es,si in an:
            V.append(np.c_[B[:,0]*es,B[:,1]-at if at<.01 else (B[:,1]*(1-ss(at/.04))+(B[:,1].max()-.012)*ss(at/.04))-at,B[:,2]*es+cb[2]*(1-es)+up*se])
            for k,d in g.D.items():G[k].append(d[l]*si)
        V=np.concatenate(V);m=len(an);V=np.r_[V,[V[-n:].mean(0)-[0,.004,0]]];G={k:np.r_[np.concatenate(v),[v[-1].mean(0)]] for k,v in G.items()};T=[]
        i=np.arange(n);j=(i+1)%n
        for r in range(m-1):T+=[np.c_[r*n+i,r*n+j,r*n+n+j],np.c_[r*n+i,r*n+n+j,r*n+n+i]]
        T.append(np.c_[(m-1)*n+i,(m-1)*n+j,np.full(n,m*n)]);T=np.concatenate(T);Y=V+G['rie'];c=Y[T].mean(1);nn=np.cross(Y[T[:,1]]-Y[T[:,0]],Y[T[:,2]]-Y[T[:,0]]);ce=Y.mean(0)+[0,.01,0]
        if ((ce-c)*nn).sum()<0:T=T[:,::-1]
        return dict(V=V,F=T,G=G,de=np.r_[np.tile(l,m),l[0]],anillo=np.r_[np.repeat(np.arange(m),n),m],n=n)
def rigido(A,B):a,b=A.mean(0),B.mean(0);U,_,Vt=np.linalg.svd((A-a).T@(B-b));D=np.diag([1,1,np.sign(np.linalg.det(Vt.T@U.T))]);Q=Vt.T@D@U.T;return Q,b-Q@a
def lengua():                                          # la lengua del busto que ríe
    P,F,C,_=carga('risa');t=np.linspace(0,1,200);a,b=curva(ARR,t),curva(ABA,t);from colores import dentro_de;din=dentro_de([tuple(q) for q in np.r_[a,b[::-1]]],P[:,0],P[:,2])&(P[:,1]>-.03);A=media(F,len(P),1,C);diente=din&(A.mean(1)>.055)&(A[:,2]/A[:,0]>.50)&(A[:,1]/A[:,0]>.58);m=crece(F,din&~diente&(A[:,0]>.035)&(A[:,1]/A[:,0]<.45)&(P[:,2]<-.075)&(P[:,1]<.040),3)&din&(P[:,1]>-.03)
    co=trozos(F,m);t_=np.bincount(co[co>=0]);m=(co>=0)&(t_[np.maximum(co,0)]>900);f=F[m[F].all(1)];us=np.unique(f);re=np.full(len(P),-1);re[us]=np.arange(len(us));V,_=alisa_bordes(P[us],re[f],20);print('lengua',len(us),'puntos');np.savez(S+'/r/dt_lengua.npz',V=V,F=re[f],C=C[us])
if __name__=='__main__':
    g=Campos();g.todos()
    for n,d in g.D.items():print(f'{n:8s} {int((np.abs(d).max(1)>0).sum()):5d} puntos, hasta {np.linalg.norm(d,axis=1).max()*1000:.1f} mm')
    lengua();pickle.dump(dict(X=g.X,F=g.F,col=g.col,ln=g.ln,arr=g.arr,aba=g.aba,oarr=g.oarr,oaba=g.oaba,D=g.D,canto=g.canto(),boca=g.boca()),open(S+'/r/web_gestos.pkl','wb'))
