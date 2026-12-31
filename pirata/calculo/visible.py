import numpy as np
def direcciones(n=70,bajo=-.45):                # repartidas por la esfera, sin las que miran desde muy abajo
    i=np.arange(n)+.5;z=1-2*i/n;a=np.pi*(1+5**.5)*i;d=np.c_[np.cos(a)*np.sqrt(1-z*z),np.sin(a)*np.sqrt(1-z*z),z];return d[d[:,2]>bajo]
def se_ven(V,N,px=.0028,tol=.0035,tapan=None,D=None,cos=.12):
    """Qué puntos (con su normal) se ven desde fuera; tapan: más puntos que solo estorban"""
    P=V if tapan is None else np.r_[V,tapan];n=len(V);ve=np.zeros(n,bool);c0=P.min(0)-.05;L=np.linalg.norm(np.ptp(P,axis=0))+.2
    for d in(direcciones() if D is None else D):
        a=np.cross(d,[0,0,1.] if abs(d[2])<.9 else [0,1.,0]);a/=np.linalg.norm(a);b=np.cross(d,a);W=int(2*L/px);u=(((P-c0)@a+L)/px).astype(np.int64);v=(((P-c0)@b+L)/px).astype(np.int64);h=P@d;id_=u*W+v;Z=np.full(W*W,-9.);np.maximum.at(Z,id_,h)
        Zg=Z.reshape(W,W);Z2=np.maximum.reduce([Zg,np.roll(Zg,1,0),np.roll(Zg,1,1),np.roll(Zg,-1,0),np.roll(Zg,-1,1)]).ravel() if False else Z
        c=N@d;ve|=(c>cos)&(h[:n]>Z2[id_[:n]]-tol)
    return ve
def crece(F,m,n=2):
    for _ in range(n):q=np.zeros(len(m),bool);q[F[m[F].any(1)].ravel()]=True;m=m|q
    return m
