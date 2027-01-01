# Una esfera para cada ojo, y cuánto se aparta de ella la superficie de la cabeza en cada dirección
import numpy as np
from PIL import Image
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
z=np.load('original.npz'); V=z['V'].astype(float); N=z['N'].astype(float); C=np.load('color_v.npy').astype(int); res={}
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
    h,ce,r=best; m=np.abs(np.linalg.norm(q-ce,axis=1)-r)<.0025; f=least_squares(lambda x:np.linalg.norm(q[m]-x[:3],axis=1)-x[3],np.r_[ce,r],loss='soft_l1',f_scale=.0008); ce,r=f.x[:3],f.x[3]; print('ojo',s,'centro',ce.round(4),'radio',round(r,4),'encima',h,'de',len(q)); res[s]=(ce,r)
    # mapa: direcciones alrededor de la que mira hacia fuera; en cada una, lo más lejos que llega la superficie
    u=np.array([.62*s,-.78,0.]); u/=np.linalg.norm(u); der=np.cross(u,[0,0,1]); der/=np.linalg.norm(der); arr=np.cross(der,u); G=241; a=np.linspace(-1.5,1.5,G); X,Y=np.meshgrid(a,a[::-1]); th=np.hypot(X,Y); D=np.cos(th)[...,None]*u+np.where(th>1e-9,np.sin(th)/np.maximum(th,1e-9),1)[...,None]*(X[...,None]*der+Y[...,None]*arr)
    w=V-ce; L=np.linalg.norm(w,axis=1); k=(L>r*.6)&(L<r*2.2); W=w[k]/L[k][:,None]; out=(N[k]*W).sum(1)>-.2; W,Lk,Ck=W[out],L[k][out],C[k][out]; t=cKDTree(W); d,i=t.query(D.reshape(-1,3),k=24); R=np.where(d<.03,Lk[i],0).max(1); j=np.where(d<.03,Lk[i],0).argmax(1); R=R.reshape(G,G); col=Ck[i[np.arange(len(i)),j]].reshape(G,G,3)
    im=np.zeros((G,G,3)); e=(R-r)*1000; im[...,0]=np.clip(128+e*8,0,255); im[...,1]=np.clip(255-np.abs(e)*25,0,255); im[...,2]=np.clip(128-e*8,0,255); Image.fromarray(np.concatenate([im.astype(np.uint8),col.astype(np.uint8)],1)).resize((G*6,G*3),0).save(f'ojo_{"L" if s>0 else "R"}.png'); np.savez(f'ojo_{"L" if s>0 else "R"}.npz',c=ce,r=r,u=u,der=der,arr=arr,a=a,R=R,col=col)
a=Image.open('ojo_L.png'); b=Image.open('ojo_R.png'); H=Image.new('RGB',(a.width,a.height*2)); H.paste(a,(0,0)); H.paste(b,(0,a.height)); H.save('ojos_mapa.png')
