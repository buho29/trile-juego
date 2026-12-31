# Color de la piel de brazos y manos, punto a punto: nudillos, yemas y codo más rojos, palma más clara, y sombra donde se esconde la luz
import pickle,numpy as np
from cine import S
from colores import PIEL
from mano_datos import normales,DEDOS
from visible import direcciones
from ajusta import aristas,laplaciana
ss=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
def sombra(V,F,N,n=60):                                   # parte del cielo que ve cada punto
    T=np.concatenate([F[:,:3],F[F[:,3]>=0][:,[0,2,3]]]);P=np.r_[V,V[T].mean(1)];s=np.zeros(len(V));w=np.zeros(len(V));px=.0030
    for d in direcciones(n,-1.1):
        a=np.cross(d,[0,0,1.] if abs(d[2])<.9 else [0,1.,0]);a/=np.linalg.norm(a);b=np.cross(d,a);L=1.2;W=int(2*L/px);u=((P@a+L)/px).astype(int);v=((P@b+L)/px).astype(int);h=P@d;Z=np.full(W*W,-9.);np.maximum.at(Z,u*W+v,h);c=np.maximum(N@d,0);id_=(u*W+v)[:len(V)];s+=c*(h[:len(V)]>Z[id_]-.0075);w+=c
    return s/np.maximum(w,1e-9)
def color():
    o=pickle.load(open(S+'/r/brazos.pkl','rb'))
    for l,m in o.items():
        V,F=m['V'],m['F'];N=normales(V,F);L=laplaciana(len(V),aristas(F));R0,W0=m['R0'],m['W0'];q=(V-W0)@R0;n=N@R0;dorso=ss((-n[:,2]+.1)/.7);palma=ss((n[:,2]-.05)/.6);enm=ss((q[:,1]-.0)/.03);rojo=np.zeros(len(V))
        for f in range(5):
            for j,(r,k) in enumerate(((.013,.62),(.0095,.50),(.008,.42))):d=np.linalg.norm(V-m['J'][f,j],axis=1);lado=np.einsum('nj,j->n',N,-m['A'][f,j][:,2]);rojo=np.maximum(rojo,k*np.exp(-(d/(r*1.25))**2)*ss((lado+.2)/.8))
            d=np.linalg.norm(V-m['J'][f,3],axis=1);rojo=np.maximum(rojo,.55*np.exp(-(d/.011)**2))
        d=np.linalg.norm(V-m['E0'],axis=1);fuera=ss(((V-m['E0'])@(-np.array([m['Rf'][0,1]+0,m['Rf'][1,1],0])+np.array([m['Rt'][0,1],0,0]))/.05+.2));rojo=np.maximum(rojo,.40*np.exp(-(d/.040)**2)*fuera)
        C=np.tile(PIEL,(len(V),1));C=C*(1-rojo[:,None])+np.array([.60,.190,.115])*rojo[:,None];C=C*(1-(.5*palma*enm)[:,None])+np.array([.62,.30,.205])*(.5*palma*enm)[:,None]
        ao=sombra(V,F,N);ao=.50+.50*np.clip(ao*1.15,0,1);C=C*np.stack([ao**.75,ao,ao**1.05],1)
        for _ in range(2):C=C-.35*(L@C)
        m['C']=np.clip(C,0,1);u_=m['una'];m['M']=np.array([int(all(u_[i] for i in f if i>=0)) for f in F]);print(l,'uñas',m['M'].sum(),'caras; sombra media',ao.mean().round(2))
    pickle.dump(o,open(S+'/r/brazos_c.pkl','wb'));return o
if __name__=='__main__':color()
