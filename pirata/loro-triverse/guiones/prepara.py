# El original con sus fallos de forma arreglados: la pata de tres dedos en los dos lados, uña en el dedo de atrás y la pluma azul también en el otro lado -> h/alta.npz (para pintar) y h/piezas.npz (para cerrar)
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
z=np.load('original.npz'); V,F,N,U=z['V'].astype(float),z['F'],z['N'].astype(float),z['U']; s=np.load('soldada.npz'); W,T,K=s['V'],s['F'],s['C']; n=len(W)
def trozo(m,cerca):                                   # el trozo de la zona m que pasa por ahí, en triángulos
    f=np.flatnonzero(m[T].all(1)); t=T[f]; c=connected_components(coo_matrix((np.ones(2*len(t)),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),(n,n)),False)[1]; i=np.flatnonzero(m)[np.argmin(np.linalg.norm(W[m]-cerca,axis=1))]; return f[c[t[:,0]]==c[i]]
def di(t,f): p=W[np.unique(T[f])]; print('%-10s %6d triangulos, de'%(t,len(f)),p.min(0).round(3),'a',p.max(0).round(3)); return f
zona=lambda s_,zz:(W[:,2]<zz)&(W[:,0]*s_>.02)&(W[:,0]*s_<.36)&(W[:,1]<.215)
iz=di('pata -1',trozo(zona(-1,-.262),[-.178,-.19,-.42])); de=di('pata +1',trozo(zona(1,-.268),[.156,-.19,-.42]))
un=np.zeros(n,bool); un[np.unique(T[iz])]=True; un&=((W-np.array([-.178,-.152,-.356]))@np.array([0,-.72,-.694])>.021)&(np.abs(W[:,0]+.178)<.03)&(W[:,2]<-.325); un=di('una',trozo(un,[-.178,-.19,-.42]))
b=T[un]; e=np.sort(np.r_[b[:,[0,1]],b[:,[1,2]],b[:,[2,0]]],1); e,k=np.unique(e,axis=0,return_counts=True); aro=W[np.unique(e[k==1])]; p0=aro.mean(0); r0=np.linalg.norm(aro-p0,axis=1).mean(); print('base de la una',p0.round(4),'radio',r0.round(4))
t=W[np.unique(T[iz])]; f_=t[t[:,1]>.175]; p1=np.array([f_[:,0].mean(),.170,(f_[:,2].min()+f_[:,2].max())/2-.006]); r1=np.ptp(f_[:,0])/2; print('punta del talon',p1.round(4),'radio',r1.round(4)); E=1.08
az=di('pluma',trozo((K[:,2]>K[:,0]-22)&(K[:,1]>K[:,0]-30)&(W[:,0]>.040)&(W[:,2]>.640)&(W[:,2]>.55)&(W[:,2]<.80)&(W[:,1]>.10),[.146,.23,.672]))
giro=lambda P:np.c_[-P[:,0],-P[:,1],P[:,2]]; una=lambda P:p1+giro(P-p0)*E; espejo=lambda P,d=0.:np.c_[-P[:,0]+d,P[:,1],P[:,2]]; DX=.027; M=np.c_[1,1,1]
quita=np.ones(len(F),bool); quita[de]=False
P=[(F[quita],V,N,0)]
def copia(f,g,gn,vuelta): P.append((F[f][:,::-1] if vuelta else F[f],g(V),gn(N),1))
copia(un,una,giro,False); copia(iz,lambda p:espejo(p,DX),espejo,True); copia(un,lambda p:espejo(una(p),DX),lambda q:espejo(giro(q)),True); copia(az,lambda p:espejo(p)+[-.008,.014,.003],espejo,True)
VV,FF,NN,UU,Q=[],[],[],[],[]; o=0
for i,(f,v,m,_) in enumerate(P): u,g=np.unique(f,return_inverse=True); VV.append(v[u]); NN.append(m[u]); UU.append(U[u]); FF.append(g.reshape(-1,3)+o); Q+=[i]*len(f); o+=len(u)
VV,FF,NN,UU=map(np.concatenate,(VV,FF,NN,UU)); np.savez('h/alta.npz',V=VV.astype(np.float32),F=FF,N=NN.astype(np.float32),U=UU,pieza=np.array(Q)); print('alta',len(VV),len(FF))
