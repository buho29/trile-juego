# Pasa los 13 movimientos a las manos y los brazos nuevos. Todo en coordenadas de Blender.
import json,sys,numpy as np
from scipy.spatial.transform import Rotation as Rot
from cine import *
import mano_torch as MT
DEDOS=('Thumb','Index','Middle','Ring','Pinky');LADOS=('Right','Left');SG={'Right':1.,'Left':-1.}
ss=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1));RAD=np.pi/180
LA,LF=.251,.270;CODO_MIN=ZT+.051
exp=lambda v:Rot.from_rotvec(v).as_matrix();log=lambda R:Rot.from_matrix(R).as_rotvec()
Rz=lambda a:np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1.]])
MANO={l:MT.Mano(l) for l in LADOS}
CJ={l:json.load(open(f'{S}/r/conj_{l}.json')) for l in LADOS};AB={l:np.array(json.load(open(f'{S}/r/abierta_{l}.json'))['ang']) for l in LADOS};ME=json.load(open(f'{S}/r/mesa.json'))
ESP=np.diag([-1.,1,1])                                                      # reflejo de la mano derecha en la izquierda (en su marco: x cambia de lado)
def espejo_ang(a):a=np.array(a).copy();a[0,:3]*=[1,-1,-1];return a           # la base del pulgar, al otro lado; lo demás es igual
def falanges(l,ang):                                                         # giro de cada falange respecto a su padre (mano o falange anterior)
    import torch
    R=MANO[l].falanges(torch.tensor(np.asarray(ang,float)[None],dtype=torch.float32));o={}
    for f,d in enumerate(DEDOS):
        a=np.eye(3)
        for j in range(3):b=R[f][j].expand(1,3,3)[0].numpy().astype(float);b=Rot.from_matrix(b).as_matrix();o[f'{l}Hand{d}{j+1}']=a.T@b;a=b
    return o
def slerp_ang(a,b,w):return a*(1-w)+b*w
GR={l:dict(p=np.array(CJ[l]['p']),R=np.array(CJ[l]['Rh']),a=np.array(CJ[l]['ang'])) for l in LADOS}
REP={'Right':dict(a=np.array(ME['ang'])),'Left':dict(a=espejo_ang(ME['ang']))}
def reposo_mano(l,Wold,Rold):                                                # la muñeca, a su altura sobre la mesa; los dedos, hacia donde apuntaban
    y=Rold[:,1]*[1,1,0];y/=np.linalg.norm(y);yaw=np.arctan2(-y[0],y[1]);R=np.array(ME['Rh']);R=R if l=='Right' else np.diag([-1.,1,1])@R@np.diag([-1.,1,1])
    tip=Wold+Rold[:,1]*.150+[.022*SG[l],-.032,0];p=tip-(Rz(yaw)@[0,.118,0]);return np.array([p[0],p[1],ZT+ME['z']]),Rz(yaw)@R
def procesa(nombre):
    (R,P),pos,rot,n=clip(B,nombre);Rc=q2m(rot);out=dict(n=n,pos=pos,rot=rot);T=dict(R=R,P=P)
    for l in LADOS:
        W=P[l+'Hand'];H=R[l+'Hand'];hold=np.full(n,-1);yaw=np.zeros(n);ref=REFG[l]
        for i in range(n):
            for v in range(3):
                r=Rc[i,v].T@(W[i]-pos[i,v]);a=np.arctan2(r[1],r[0]);q=Rz(-a)@Rc[i,v].T@H[i]
                if abs(np.hypot(r[0],r[1])-ref[0])<.0012 and abs(r[2]-ref[1])<.0008 and np.degrees(np.linalg.norm(log(q@ref[2].T)))<1.2:hold[i],yaw[i]=v,a
        NP=np.zeros((n,3));NR=np.zeros((n,3,3));A=np.zeros((n,5,5));rp,rR=reposo_mano(l,P0[l],R0[l]);ar,ao,ag=REP[l]['a'],AB[l],GR[l]['a'];h=np.flatnonzero(hold>=0)
        dg=lambda i:(pos[i,hold[i]]+Rc[i,hold[i]]@Rz(yaw[i])@GR[l]['p'],Rc[i,hold[i]]@Rz(yaw[i])@GR[l]['R'])
        if len(h):
            a0,a1=h[0],h[-1]
            for i in range(a0,a1+1):
                if hold[i]<0:hold[i]=hold[i-1];yaw[i]=yaw[i-1]
            mv=np.linalg.norm(np.diff(W,axis=0),axis=1)+.05*np.linalg.norm(np.diff(H,axis=0),axis=(1,2));m0=np.flatnonzero(mv[:a0]>4e-4);b0=m0[0] if len(m0) else a0;m1=np.flatnonzero(mv[a1:]>4e-4);b1=a1+m1[-1]+1 if len(m1) else a1
            for i in range(n):
                if a0<=i<=a1:NP[i],NR[i]=dg(i);A[i]=ag;continue
                k=a0 if i<a0 else a1;s=np.clip((i-b0)/max(a0-b0,1),0,1) if i<a0 else np.clip((b1-i)/max(b1-a1,1),0,1);w=ss(s);pk,Rk=dg(k)
                NP[i]=W[i]+(rp-P0[l])*(1-w)+(pk-W[k])*w;Ar=R0[l].T@rR;Ag=H[k].T@Rk;NR[i]=H[i]@Ar@exp(log(Ar.T@Ag)*w)
                w2=ss((s-.28)/.44);y=ss((1-s)/.3);A[i]=(1-w2)*ar+w2*((1-y)*ag+y*ao)
        else:
            for i in range(n):NP[i]=W[i]+rp-P0[l];NR[i]=H[i]@R0[l].T@rR;A[i]=ar
        out[l]=dict(P=NP,R=NR,A=A,hold=hold,W=W,H=H)
    out['T']=T;return out
def nudos():
    (R,P),*_=clip(B,'reposo');return {l:P[l+'Hand'][0].copy() for l in LADOS},{l:R[l+'Hand'][0].copy() for l in LADOS}
def referencia():
    o={}
    for l,k,f in(('Right','cruce_AB',50),('Left','cruce_AB',50)):
        (R,P),pos,rot,n=clip(B,k);c=(P[l+'HandMiddle4'][f]+P[l+'HandThumb4'][f])/2;v=np.hypot(*(c[:2]-pos[f][:,:2]).T).argmin();Rc=q2m(rot[f][v]);r=Rc.T@(P[l+'Hand'][f]-pos[f][v]);a=np.arctan2(r[1],r[0]);o[l]=(np.hypot(r[0],r[1]),r[2],Rz(-a)@Rc.T@R[l+'Hand'][f])
    return o
P0,R0=nudos();REFG=referencia()
def codo(So,Eo,Wo,Wn,la=LA,lf=LF):                                           # el codo, girado alrededor de la línea hombro-muñeca igual que antes
    e=u(Wn-So);L=min(np.linalg.norm(Wn-So),(la+lf)*.999);eo=u(Wo-So);po=(Eo-So)-eo*((Eo-So)@eo);p=u(po-e*(po@e));ca=(la*la+L*L-lf*lf)/(2*la*L);c=So+e*la*ca;r=la*np.sqrt(max(1-ca*ca,0));q=np.cross(e,p);falta=(CODO_MIN-c[2])/r;m=np.hypot(p[2],q[2])
    if p[2]<falta<m:g=np.arctan2(q[2],p[2]);k=g-np.sign(g)*np.arccos(falta/m);p=p*np.cos(k)+q*np.sin(k)
    return c+p*r,So+e*L
if __name__=='__main__':
    np.set_printoptions(precision=1,suppress=True);res={}
    for k in MOV:
        o=res[k]=procesa(k);s=[]
        for l in LADOS:
            h=np.flatnonzero(o[l]['hold']>=0);v=np.linalg.norm(np.diff(o[l]['P'],axis=0),axis=1)*1000;va=np.linalg.norm(np.diff(o[l]['W'],axis=0),axis=1)*1000;s.append(f"{l} coge {h[0] if len(h) else '-'}-{h[-1] if len(h) else '-'}; salto máx {v.max():.1f} (antes {va.max():.1f}) mm")
        print(k,' | '.join(s))
    print('reposo nuevo',{l:res['reposo'][l]['P'][0].round(3).tolist() for l in LADOS},'antes',{l:P0[l].round(3).tolist() for l in LADOS})
    import pickle;pickle.dump(res,open(S+'/r/retarget.pkl','wb'))

