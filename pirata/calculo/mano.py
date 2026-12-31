# Mano de dibujo animado: parte de la de MPFB (ya con dedos cortos y gordos) y la acorta, la ensancha y le da grosor
import numpy as np,json,sys
from manos_ver import lee,S,u
ss=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
def marco(z,l):
    K=list(z['K']);H=z['H'];g=lambda n:H[K.index(n+'.'+l)];w,m,p,d=g('wrist'),g('finger3-1'),g('finger5-1'),g('finger2-1');y=u(m-w);x=u(d-p);x=u(x-y*(x@y));return w,np.c_[x,y,np.cross(x,y)]
def deforma(z,sx,sy,sz,grueso,largo=(1,1,1,1,1),ini=-.035,fin=.030):
    """z: malla y esqueleto; devuelve malla y articulaciones nuevas (las dos manos)"""
    X=z['X'].copy();H=z['H'].copy();T=z['T'].copy();K=list(z['K']);W=z['W']/np.maximum(z['W'].sum(1,keepdims=True),1e-9)
    # 1) grosor de cada dedo, alrededor de su hueso
    for l in 'LR':
        for f in range(1,6):
            for j in(1,2,3):
                k=K.index(f'finger{f}-{j}.{l}');w=W[:,k];i=np.flatnonzero(w>1e-4);a,b=H[k],T[k];ax=u(b-a);r=X[i]-a;r=r-np.outer(r@ax,ax);X[i]+=r*(w[i]*(grueso[j-1]-1))[:,None]
    # 2) largo de cada dedo: las falanges se encogen o se estiran a lo largo de su hueso, encadenadas
    X0=X.copy();D=np.zeros_like(X)
    for f,e in enumerate(largo):
        if e==1:continue
        for l in 'LR':
            ks=[K.index(f'finger{f+1}-{j}.{l}') for j in(1,2,3)];tr=np.zeros(3);N=[]
            for k in ks:
                a,b=H[k].copy(),T[k].copy();ax=u(b-a);w=W[:,k];i=np.flatnonzero(w>1e-4);t=(X0[i]-a)@ax;D[i]+=w[i][:,None]*(tr+np.outer(t*(e-1),ax));N.append((k,a+tr,b+tr+ax*np.linalg.norm(b-a)*(e-1)));tr=tr+ax*np.linalg.norm(b-a)*(e-1)
            for k,a,b in N:H[k],T[k]=a,b
    X+=D
    # 3) toda la mano: más corta, más ancha y más gruesa, sin escalón en la muñeca
    n=600;ys=np.linspace(ini,.30,n);yy=np.cumsum(1+(sy-1)*ss((ys-ini)/(fin-ini)))*(ys[1]-ys[0]);yy=yy-np.interp(0,ys,yy)
    for l in 'LR':
        w,R=marco(z,l);manos=[i for i,k in enumerate(K) if k.endswith('.'+l) and ('finger' in k or 'metacarpal' in k or k.startswith('wrist') or k.startswith('lowerarm'))]
        def f(P):
            q=(P-w)@R;t=ss((q[:,1]-ini)/(fin-ini));q2=np.c_[q[:,0]*(1+(sx-1)*t),np.where(q[:,1]>ini,np.interp(q[:,1],ys,yy),q[:,1]+np.interp(ini,ys,yy)-ini),q[:,2]*(1+(sz-1)*t)];return q2@R.T+w
        s=W[:,manos].sum(1);i=np.flatnonzero(s>1e-4);X[i]+=(f(X[i])-X[i])*s[i][:,None]
        k=[i for i in manos if not K[i].startswith('lowerarm')];H[k]=f(H[k]);T[k]=f(T[k])
    return X,H,T
if __name__=='__main__':
    mallas=[];cfg=[('baseB',(1,1,1),(1,1,1),(1,)*5),('baseB',(1.10,.90,1.18),(1.05,1.08,1.10),(.92,1,1,1,1)),('baseB',(1.16,.86,1.26),(1.10,1.16,1.20),(.88,1,1,1,1))]
    for i,(n,s,g,p) in enumerate(cfg):
        z,gr,b,F=lee(n);X,H,T=deforma(z,*s,g,p);w,R=marco(z,'L');V=(X-w)@R;K=list(z['K']);H2=(H-w)@R;T2=(T-w)@R
        kk=np.array([V[f[f>=0]].mean(0) for f in F]);sel=(kk[:,1]>-.10)&(np.abs(kk[:,0])<.2)&(np.abs(kk[:,2])<.15);np.savez(f'{S}/r/mano_v{i}.npz',V=V+[i*.17,0,0],F=F[sel]);mallas.append(dict(npz=f'{S}/r/mano_v{i}.npz',nombre=f'v{i}',color=(.85,.60,.46)))
        print(i,'largo',round(V[np.array(gr['fingernails'])][:,1].max()*1000),'| dedos',[[round(float(np.linalg.norm(T2[K.index(f'finger{f}-{j}.L')]-H2[K.index(f'finger{f}-{j}.L')]))*1000) for j in(1,2,3)] for f in(1,2,3,4,5)])
    cx=.17
    json.dump(dict(sal='hv',ancho=1100,alto=520,muestras=12,escala=.35,centro=[cx,.08,0],luces=[[[-.3,.5,.6],8,.4,[1,.95,.88]],[[.6,.3,-.6],6,.5,[.95,.95,1]],[[.2,-.6,.5],4,.4,[1,1,1]],[[-.3,.4,-.6],5,.4,[1,.95,.9]]],mallas=mallas,vistas=[dict(cam=[cx,.05,.9],mira=[cx,.05,0],orto=.54,nombre='dorso'),dict(cam=[cx,.05,-.9],mira=[cx,.05,0],orto=.54,nombre='palma'),dict(cam=[cx+.55,-.1,.55],mira=[cx,.05,0],orto=.54,nombre='tres cuartos')]),open(f'{S}/r/hv_t.json','w'))

