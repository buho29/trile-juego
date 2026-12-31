# Paso intermedio para cerrar anular y meñique con el vaso cogido, sin atravesarlo (como lo hace trampa.js: dos mezclas seguidas)
import json,sys,itertools
from mano_torch import *
from scipy.spatial.transform import Rotation as Rot
sys.stdout.reconfigure(encoding='utf-8')
def locales(m,ang):                         # ángulos (4) de los cuatro últimos dedos -> giros respecto al padre, como cuaterniones
    R=m.falanges(torch.tensor(np.asarray(ang,float)[None],dtype=torch.float32));o=[]
    for f in(3,4):
        a=np.eye(3)
        for j in range(3):b=R[f][j].expand(1,3,3)[0].numpy();o.append(Rot.from_matrix(a.T@b).as_quat());a=b
    return np.array(o)                       # (6,4) xyzw
def slerp(a,b,t):
    d=(a*b).sum(-1,keepdims=True);b=np.where(d<0,-b,b);d=np.clip(np.abs(d),0,1);w=np.arccos(d);s=np.sin(w);return np.where(s<1e-5,a,(np.sin((1-t)*w)*a+np.sin(t*w)*b)/np.maximum(s,1e-9))
suave=lambda x:(lambda x:x**3*(10-15*x+6*x*x))(np.clip(x,0,1))
def cadena(q):                               # (…,6,4) -> giros en el marco de la mano, por dedo
    R=Rot.from_quat(q.reshape(-1,4)).as_matrix().reshape(q.shape[:-1]+(3,3));o=[]
    for f in range(2):a=R[:,3*f];b=a@R[:,3*f+1];c=b@R[:,3*f+2];o.append([a,b,c])
    return o
if __name__=='__main__':
    for lado in('Right','Left'):
        m=Mano(lado);G=json.load(open(S+f'/r/conj_{lado}.json'));p=T(G['p']);Rh=T(G['Rh']);A=np.array(G['ang']);C=A.copy();C[3:,:4]=G['puno'];qa,qc=locales(m,A),locales(m,C);ded=torch.nonzero(m.W[:,10:16].sum(1)>.6)[:,0]
        U=np.linspace(0,1,17);g1,g2=suave((U-.12)/.45),suave((U-.55)/.42)
        def peor(qr):                        # penetración máxima en el vaso a lo largo del gesto
            q=slerp(slerp(qa[None],qr[None],g1[:,None,None]),qc[None],g2[:,None,None]);R=cadena(q);V=m.V[ded];W=m.W[ded];n=len(U);out=(W[:,:10].sum(1)+W[:,16])[None,:,None]*V[None];out=out.expand(n,-1,-1).clone()
            for k,f in enumerate((3,4)):
                o=m.J[f,0].expand(n,3)
                for j in range(3):Gm=T(R[k][j])@m.A[f,j].T;out=out+torch.einsum('bij,nj->bni',Gm,V-m.J[f,j]).add(o[:,None])*W[:,1+3*f+j][None,:,None];o=o+torch.einsum('bij,j->bi',Gm,m.J[f,j+1]-m.J[f,j])
            w=torch.einsum('ij,bnj->bni',Rh,out)+p;D=dvaso(w)*1000;mesa=(-w[...,2]*1000).amax(1);return torch.relu(-D).amax(1).numpy(),mesa.numpy()
        best=None
        for f1,f2,f3,g in itertools.product((-10,5,20,35),(40,60,80,95),(20,40,60),(0,-10)):
            R_=A.copy();R_[3,:4]=[0,f1,f2,f3];R_[4,:4]=[0,f1+g,f2,f3];e,me=peor(locales(m,R_));c=e.max()+.15*e.mean()+max(me.max(),0)
            if best is None or c<best[0]:best=(c,R_,e,me.max())
        d,_=peor(qa) if False else peor(locales(m,A));print(lado,'recto',round(float(d.max()),1),'mm; con paso intermedio',np.round(best[2].max(),1),'mm; mesa',round(float(best[3]),1),'|',best[1][3:].tolist());json.dump(dict(recoge=best[1].tolist()),open(S+f'/r/recoge_{lado}.json','w'))
