# Hace un gesto a partir de sus marcas (marcas.py): lleva cada línea de la cara adonde está en la expresión, y el resto de la piel detrás, sin tirones
import numpy as np
from scipy.spatial import cKDTree
import scipy.sparse.linalg as sl
import marcas as M
ss=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
def linea(P,n):P=np.array(P,float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];t=np.linspace(0,s[-1],n);return np.c_[np.interp(t,s,P[:,0]),np.interp(t,s,P[:,1])]
def campo(P,D,Y,suave=2.):                           # el campo más liso, en el plano de la cara, que vale D en los puntos P
    _,i=np.unique(np.round(P,2),axis=0,return_index=True);P,D=P[i],D[i];f=lambda r2:.5*r2*np.log(np.maximum(r2,1e-9));n=len(P);A=np.zeros((n+3,n+3));A[:n,:n]=f(((P[:,None]-P[None])**2).sum(-1))+suave*np.eye(n);A[:n,n]=A[n,:n]=1;A[:n,n+1:]=P;A[n+1:,:n]=P.T;w=np.linalg.solve(A,np.r_[D,np.zeros((3,D.shape[1]))]);o=np.zeros((len(Y),D.shape[1]))
    for j in range(0,len(Y),4000):y=Y[j:j+4000];o[j:j+4000]=f(((y[:,None]-P[None])**2).sum(-1))@w[:n]+w[n]+y@w[n+1:]
    return o
dos=lambda L:np.array([(s*x,z) for x,z in L for s in((1,-1) if x else (1,))],float)
QUIETO=dos([(0,-20),(12,-18),(26,-20),(25,-29),(0,-38),(10,-36),(34,-6),(20,-4),(50,-5),(70,-8),(85,-10),(88,-30),(90,-50),(90,-70),(88,-90)]);MENTON=dos([(0,-118),(22,-116),(45,-112),(82,-110),(66,-124),(45,-135),(22,-142),(0,-145)])
QUIETO_O=np.array([(19,0),(25,9.5),(30,12.5),(35,13.5),(40,12.5),(45,8.5),(50,1),(35,18),(43,17),(50,10),(35,-4),(25,-6),(45,-6),(58,2),(66,2),(78,15),(80,35),(0,-6),(14,-14),(28,-14),(60,-14),(-14,-10),(-30,-20),(-45,-20),(-60,-10),(-72,0),
 (0,72),(20,72),(-20,72),(40,69),(-40,69),(58,61),(-58,61),(72,50),(-72,50),(82,30),(-82,30)],float);PANUELO=np.array([(0,50),(10,51),(-10,49.5),(-20,48.5),(-35,46),(-50,42),(-62,36)],float)
def morro(x):return 30+24*np.exp(-(x/27)**2)            # lo que sale la cara hacia delante, a cada lado del medio: al moverse de lado, la piel resbala por ahí
class Lineas:
    def __init__(g,X,F,N,L,arr,aba,rie):
        g.X=X;g.F=F;g.L=L;g.filo=np.r_[arr,aba];g.Y=X[:,[0,2]]*1000;y=X[:,1]*1000;g.ma=ss((y+45)/40);n=len(X);x,z=g.Y.T;g.rie=rie*1000;g.N=N.copy()
        for _ in range(12):g.N-=.5*(L@g.N)
        # de quién es cada punto: 0, del labio de arriba; 1, del de abajo
        m1=(z<-77)|((z<-60)&(np.abs(x)>66));p=np.r_[arr[1:-1],aba[1:-1],np.flatnonzero(z>-44),np.flatnonzero(m1)];v=np.r_[np.zeros(len(arr)-2),np.ones(len(aba)-2),np.zeros((z>-44).sum()),np.ones(m1.sum())];p,i=np.unique(p,return_index=True);v=v[i];li=np.setdiff1d(np.arange(n),p);A=L.tocsc();u=np.zeros(n);u[p]=v;u[li]=sl.splu(A[li][:,li].tocsc()).solve(-(A[li][:,p]@v));g.m=np.clip((u-.5)*6+.5,0,1);g.m[arr[1:-1]]=0;g.m[aba[1:-1]]=1
        fr=np.flatnonzero((N[:,1]>.1)&(y>0));g.id=[fr[g.m[fr]<.5],fr[g.m[fr]>=.5]];g.T=[cKDTree(g.Y[i]) for i in g.id]
    def _campo(g,B,base,labio,cae,n,B2,LA,baja=0.):             # labio 0: con las marcas que van con el de arriba; 1: con el de abajo; None: con todas
        P,Q=[],[]
        for k in M.SONRISA:
            if (labio==0 and k=='bajo') or (labio==1 and k=='bigote'):continue
            de=lambda T:T.get('labio2',T['labio']) if k=='labio' and labio==1 else T[k]
            if k=='labio' and LA is not None:p,q=np.array(LA,float),np.array(de(B),float)
            else:p,q=linea(M.SONRISA[k],n),linea(de(B),n)
            v=np.ones(len(p),bool)
            if k=='barba' and labio==0:v=(p[:,1]>-80)&(p[:,0]>40)
            if k=='encima' and labio==1:v=p[:,1]<-42
            P+=[p[v],p[v]*[-1,1]];Q+=[q[v],(q if B2 is None else linea(de(B2),n))[v]*[-1,1]]
        P,Q=np.concatenate(P),np.concatenate(Q);f=QUIETO if labio!=1 else QUIETO[(np.abs(QUIETO[:,0])>60)|(QUIETO[:,1]>-12)];s=labio or 0;D=np.r_[Q-P,0*f];P=np.r_[P,f];cerca=lambda q,s:base[g.id[s][g.T[s].query(q)[1]]][:,[0,2]]
        if labio!=0:P=np.r_[P,MENTON];D=np.r_[D,cerca(MENTON,1) if cae else np.c_[0*MENTON[:,0],-baja*np.where(MENTON[:,1]>-125,1,.5)*np.exp(-(MENTON[:,0]/75)**4)]]
        return campo(P,D-cerca(P,s),g.Y)
    def boca(g,B,cae=0.,sale=None,mejilla=(),n=11,otro=None,labios=None,baja=0.):
        """cae: cuánto baja la mandíbula, en partes de la risa; sale(x,z): cuánto se adelanta, en el sitio al que va; mejilla: (x, z, ancho, alto, cuánto se hincha); baja: cuánto baja la barba (mm), si no se abre la boca"""
        base=g.rie*g.m[:,None]*cae;abre='labio2' in B or cae>0;U=g._campo(B,base,0 if abre else None,cae,n,otro,labios,baja);W=g._campo(B,base,1,cae,n,otro,labios,baja) if abre else U;m=g.m[:,None];d=U*(1-m)+W*m;x,z=g.Y.T;w=g.ma*ss((-z-2)/10)*ss((95-np.abs(x))/12)*(1 if cae or baja else ss((z+152)/20));t=np.c_[d[:,0],0*x,d[:,1]]*w[:,None]+base;x2,z2=x+t[:,0],z+t[:,2];t[:,1]+=(morro(x2)-morro(x)+(0 if sale is None else sale(x2,z2)*(g.X[:,1]>0)))*w
        return (t+g.hincha(mejilla))/1000
    def hincha(g,L):x,z=g.Y.T;return sum(((h*w)[:,None]*g.N for a,b,sx,sz,h in L for w in[g.ma*(np.exp(-((x-a)/sx)**2-((z-b)/sz)**2)+np.exp(-((x+a)/sx)**2-((z-b)/sz)**2))]),np.zeros_like(g.X))
    def torcidas(g,P):                                   # puntos cuya normal, como la calcula Blender (por el ángulo de cada esquina), no casa con la de alrededor: en el juego salen como motas negras
        F=g.F;f=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);l=np.maximum(np.linalg.norm(f,axis=1,keepdims=True),1e-15);A,B=np.zeros_like(P),np.zeros_like(P)
        for i in range(3):
            a,b=P[F[:,(i+1)%3]]-P[F[:,i]],P[F[:,(i+2)%3]]-P[F[:,i]];w=np.arccos(np.clip((a*b).sum(1)/np.maximum(np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1),1e-15),-1,1))
            for c in range(3):A[:,c]+=np.bincount(F[:,i],w*f[:,c]/l[:,0],len(P));B[:,c]+=np.bincount(F[:,i],f[:,c],len(P))
        u=lambda N:N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-15);B=u(B);B=u(B+(g.L!=0).astype(float)@B);return (B[:,1]>.2)&(g.X[:,1]>.005)&((u(A)*B).sum(1)<.45)
    def desdobla(g,d,veces=60,fijo=()):                  # donde la piel, al apretarse, se da la vuelta, se alisa hasta que deja de hacerlo
        X,F=g.X,g.F;T=lambda P:np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);n0=T(X);a0=np.linalg.norm(n0,axis=1);fr=(n0[:,1]>.2*a0)&(X[F,1].mean(1)>.003);d=d.copy();A=(g.L!=0).astype(float);mejor=(9.,d)
        for _ in range(veces):
            n1=T(X+d);m=fr&((n0*n1).sum(1)<.25*a0*np.linalg.norm(n1,axis=1));mal=g.torcidas(X+d);malo=a0[m].sum()+a0[mal[F].any(1)&(X[F,1].mean(1)>.003)].sum()
            if malo<mejor[0]*.98:mejor=(malo,d.copy())
            if malo==0:break
            w=mal.astype(float);w[F[m].ravel()]=1;w=np.maximum(w,.6*((A@w)>0));w[g.filo]*=.3;w[np.asarray(fijo,int)]=0;d-=.7*w[:,None]*(g.L@d)
        return mejor[1]
    def lado(g,d,s,a=12.):return d*ss((g.Y[:,0]*s+a)/(2*a))[:,None]       # solo un lado de la cara; los dos juntos suman el gesto entero
    def ojo(g,B,sube=(0.,0.)):
        """sube: dónde y cuánto levanta el filo del pañuelo"""
        P=np.concatenate([linea(M.NORMAL[k],11) for k in M.NORMAL]);Q=np.concatenate([linea(B.get(k,M.NORMAL[k]),11) for k in M.NORMAL]);b=PANUELO;D=np.r_[Q-P,0*QUIETO_O,np.c_[0*b[:,0],sube[1]*np.exp(-((b[:,0]-sube[0])/30)**2)]];d=campo(np.r_[P,QUIETO_O,b],D,g.Y);x,z=g.Y.T;w=g.ma*ss((z+16)/10)*ss((76-z)/8)*ss((90-np.abs(x))/10);return np.c_[d[:,0],0*x,d[:,1]]*w[:,None]/1000
