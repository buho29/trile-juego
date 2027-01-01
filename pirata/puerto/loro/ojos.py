# ojos.py : los ojos del original son esferas casi perfectas. Ajusta una a cada uno, mira cuánto se aparta de ella la cabeza en cada dirección y saca el borde del párpado -> ojos.npz: centro, radio y las direcciones del borde
from comun import *
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from scipy.ndimage import label, binary_closing, binary_opening, binary_fill_holes, gaussian_filter1d, median_filter
z=np.load('original.npz'); V=z['V'].astype(float); N=z['N'].astype(float); C=np.load('color_v.npy').astype(int); M={}
for s in (1,-1):
    p0=np.array([.145*s,-.135,.750]); k=np.linalg.norm(V-p0,axis=1)<.13; v,n,c=V[k],N[k],C[k]
    cl=(c.min(1)>150)&(c.max(1)-c.min(1)<60); d0=np.array([.55*s,-.8,0.]); d0/=np.linalg.norm(d0)
    cer=np.linalg.norm(v-p0,axis=1)<.075; q=v[cer&(n@d0>.3)]; w=np.ones(len(q)); best=None; rng=np.random.default_rng(1)
    for _ in range(4000):                              # por cuatro puntos, la esfera que más puntos tiene encima
        a=q[rng.choice(len(q),4,False)]; A=np.c_[2*a,np.ones(4)]
        try: x=np.linalg.solve(A,(a*a).sum(1))
        except np.linalg.LinAlgError: continue
        r=np.sqrt(max(x[3]+x[:3]@x[:3],0))
        if not .06<r<.16: continue
        h=(np.abs(np.linalg.norm(q-x[:3],axis=1)-r)<.0015).sum()
        if best is None or h>best[0]: best=(h,x[:3],r)
    h,ce,r=best; m=np.abs(np.linalg.norm(q-ce,axis=1)-r)<.0025; f=least_squares(lambda x:np.linalg.norm(q[m]-x[:3],axis=1)-x[3],np.r_[ce,r],loss='soft_l1',f_scale=.0008); ce,r=f.x[:3],f.x[3]; print('ojo',s,'centro',ce.round(4),'radio',round(r,4),'encima',h,'de',len(q))
    # mapa: direcciones alrededor de la que mira hacia fuera; en cada una, lo más lejos que llega la superficie
    u=np.array([.62*s,-.78,0.]); u/=np.linalg.norm(u); der=np.cross(u,[0,0,1]); der/=np.linalg.norm(der); arr=np.cross(der,u); G=241; a=np.linspace(-1.5,1.5,G); X,Y=np.meshgrid(a,a[::-1]); th=np.hypot(X,Y); D=np.cos(th)[...,None]*u+np.where(th>1e-9,np.sin(th)/np.maximum(th,1e-9),1)[...,None]*(X[...,None]*der+Y[...,None]*arr)
    w=V-ce; L=np.linalg.norm(w,axis=1); k=(L>r*.6)&(L<r*2.2); W=w[k]/L[k][:,None]; out=(N[k]*W).sum(1)>-.2; W,Lk,Ck=W[out],L[k][out],C[k][out]; t=cKDTree(W); d,i=t.query(D.reshape(-1,3),k=24); R=np.where(d<.03,Lk[i],0).max(1); j=np.where(d<.03,Lk[i],0).argmax(1); R=R.reshape(G,G); col=Ck[i[np.arange(len(i)),j]].reshape(G,G,3)
    L='L' if s>0 else 'R'; M[L]=dict(c=ce,r=r,u=u,der=der,arr=arr,a=a,R=R)
# el borde de cada uno
sal={}; n=60
for L in 'LR':
    z=M[L]; R,r,a,u,der,arr,c=z['R'],float(z['r']),z['a'],z['u'],z['der'],z['arr'],z['c']; m=binary_closing(R<r+.0020,iterations=1); m=binary_opening(m,iterations=2); la,_=label(m); G=len(a); X,Y=np.meshgrid(a,a[::-1]); m=binary_fill_holes(la==la[G//2,G//2]); cx,cy=X[m].mean(),Y[m].mean(); th=np.arange(n)*2*np.pi/n; rad=np.zeros(n); pa=a[1]-a[0]
    for i,t in enumerate(th):
        q=np.arange(0,1.8,pa/3); x=cx+q*np.cos(t); y=cy+q*np.sin(t); j=np.clip(((x-a[0])/pa).round().astype(int),0,G-1); k=np.clip(((a[-1]-y)/pa).round().astype(int),0,G-1); d=m[k,j]; rad[i]=q[np.flatnonzero(d)[-1]]
    rad=median_filter(rad,3,mode="wrap"); sua=gaussian_filter1d(rad,1.0,mode='wrap'); pico=np.abs((th-np.pi+np.pi)%(2*np.pi)-np.pi)<0; rad=np.where(np.abs(rad-sua)>.06,.65*rad+.35*sua,sua); x,y=cx+rad*np.cos(th),cy+rad*np.sin(th); t=np.hypot(x,y); D=np.cos(t)[:,None]*u+(np.sin(t)/t)[:,None]*(x[:,None]*der+y[:,None]*arr); print(L,'centro del hueco',cx.round(3),cy.round(3),'de x',x.min().round(2),x.max().round(2),'y',y.min().round(2),y.max().round(2),'celdas',m.sum())
    t=np.hypot(cx,cy); D0=np.cos(t)*u+(np.sin(t)/t)*(cx*der+cy*arr); sal|={L+'_c':c,L+'_r':r,L+'_borde':D,L+'_medio':D0,L+'_u':u,L+'_der':der,L+'_arr':arr,L+'_xy':np.c_[x,y]}
np.savez('ojos.npz',**sal)
