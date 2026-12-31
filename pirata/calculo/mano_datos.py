# Datos de la mano nueva (las dos): puntos, pesos, articulaciones y ejes de cada falange, en el marco de su muñeca
import numpy as np,json,sys
from manos_ver import lee,S,u
from mano import deforma
DEDOS=('Thumb','Index','Middle','Ring','Pinky')
FORMA=dict(sx=1.12,sy=.89,sz=1.20,grueso=(1.07,1.10,1.12),largo=(.90,1.08,.98,.90,1.08))
def normales(V,F):
    n=np.zeros_like(V);a,b,c,d=F.T;q=d>=0
    f=np.cross(V[b]-V[a],V[c]-V[a])
    for i in(a,b,c):np.add.at(n,i,f)
    f=np.cross(V[c[q]]-V[a[q]],V[d[q]]-V[a[q]])
    for i in(a[q],c[q],d[q]):np.add.at(n,i,f)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
def ejes(y,z):y=u(y);z=u(z-y*(z@y));return np.c_[np.cross(y,z),y,z]
def mano(base='baseB',forma=FORMA):
    z,g,b,F=lee(base);X,H,T=deforma(z,**{k:v for k,v in forma.items()});M=np.array([-1.,-1.,1.]);X,H,T=X*M,H*M,T*M;K=list(z['K']);W=z['W']/np.maximum(z['W'].sum(1,keepdims=True),1e-9);N=normales(X,F);una=np.array(g['fingernails']);o={}
    for l,s in(('L','Left'),('R','Right')):
        ix=lambda n:K.index(f'{n}.{l}');w=H[ix('wrist')]
        nail=[]
        for f in range(1,6):
            t=T[ix(f'finger{f}-3')];i=una[np.linalg.norm(X[una]-t,axis=1)<.024];i=i[W[i,ix(f'finger{f}-3')]>.3];nail.append(u(N[i].mean(0)))
        ym=H[ix('finger3-1')]-w;dorso=u(sum(nail[1:]));Rh=ejes(ym,-dorso)       # y: hacia el nudillo del medio; z: hacia donde mira la palma
        J=np.zeros((5,4,3));A=np.zeros((5,3,3,3))
        for f in range(5):
            for j in(1,2,3):J[f,j-1]=H[ix(f'finger{f+1}-{j}')]
            J[f,3]=T[ix(f'finger{f+1}-3')]
            d=u(J[f,3]-J[f,0]);xf=u(np.cross(d,-nail[f]))                                  # bisagra del dedo: la misma en las tres falanges
            for j in range(3):y=u(J[f,j+1]-J[f,j]);x=u(xf-y*(xf@y));A[f,j]=np.c_[x,y,np.cross(x,y)]
        # pesos: mano (muñeca y metacarpianos), tres falanges por dedo y antebrazo
        P=np.zeros((len(X),17));P[:,0]=W[:,ix('wrist')]+sum(W[:,ix(f'metacarpal{m}')] for m in(1,2,3,4));P[:,16]=W[:,ix('lowerarm02')]+W[:,ix('lowerarm01')]
        for f in range(5):
            for j in range(3):P[:,1+3*f+j]=W[:,ix(f'finger{f+1}-{j+1}')]
        k=np.flatnonzero(P[:,:16].sum(1)>.02);re=-np.ones(len(X),int);re[k]=np.arange(len(k));f4=np.where(F>=0,re[F],-1);ok=((F<0)|(f4>=0)).all(1);f4=f4[ok]
        V=(X[k]-w)@Rh;Jl=(J-w)@Rh;Al=np.einsum('ji,fpjk->fpik',Rh,A)
        o[s]=dict(V=V,W=P[k]/P[k].sum(1,keepdims=True),F=f4,J=Jl,A=Al,N=N[k]@Rh,ids=k,w=w,Rh=Rh)
        r=np.zeros((5,3))
        for f in range(5):
            for j in range(3):
                a,c=Jl[f,j],Jl[f,j+1];ax=u(c-a);L=np.linalg.norm(c-a);i=P[k][:,1+3*f+j]>.6;q=V[i]-a;t=q@ax;m=(t>.15*L)&(t<.85*L);r[f,j]=np.median(np.linalg.norm(q[m]-np.outer(t[m],ax),axis=1)) if m.any() else 0
        o[s]['r']=r
    return o
if __name__=='__main__':
    np.set_printoptions(precision=1,suppress=True);o=mano()
    for s,m in o.items():
        print(s,len(m['V']),'puntos; largo',round(m['V'][:,1].max()*1000),'ancho nudillos',round(np.linalg.norm(m['J'][1,0]-m['J'][4,0])*1000),'ancho palma',np.ptp(m['V'][(m['V'][:,1]>.05)&(m['V'][:,1]<.075)][:,0]).round(3))
        for f,d in enumerate(DEDOS):print('  ',d,'nudillo',m['J'][f,0]*1000,'largos',np.linalg.norm(np.diff(m['J'][f],axis=0),axis=1)*1000,'radios',m['r'][f]*1000,'yema mira',m['A'][f,2][:,2].round(1))
    np.savez(S+'/r/mano_nueva.npz',**{f'{s}_{k}':v for s,m in o.items() for k,v in m.items()})

