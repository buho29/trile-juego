# Cinemática común: las medidas del esqueleto con el que se captaron los movimientos, y los movimientos. Coordenadas de Blender: x su derecha, y hacia el jugador, z arriba
import json,numpy as np,os
S=os.path.dirname(os.path.abspath(__file__));P=os.path.abspath(S+'/../..').replace(os.sep,'/')+'/'
u=lambda v:v/np.linalg.norm(v)
def q2m(q):
    w,x,y,z=np.moveaxis(np.asarray(q,float)/np.linalg.norm(q,axis=-1,keepdims=True),-1,0)
    return np.stack([np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],-1),np.stack([2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],-1),np.stack([2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1)],-2)
def m2q(R):
    from scipy.spatial.transform import Rotation as Rot
    q=Rot.from_matrix(R).as_quat();return q[...,[3,0,1,2]]
MED=json.load(open(S+'/medidas.json'));MOV=json.load(open(P+'juego/fuente/movimientos.json'))
B={k:dict(padre=b['padre'],p=np.array(b['p'],float),R=np.array(b['R'],float),largo=b['largo']) for k,b in MED.items()}
ZT=-.3413
def mundo(E,Q,n):          # Q: hueso -> (n,4) basis; devuelve R,P por hueso (n,3,3),(n,3)
    R,P={},{}
    for k,b in E.items():
        g=np.broadcast_to(b['R'],(n,3,3))
        if k in Q:g=g@q2m(np.asarray(Q[k]))
        p=b['padre']
        if p is None:R[k],P[k]=g,np.broadcast_to(b['p'],(n,3))
        else:L=R[p]@E[p]['R'].T;R[k]=L@g;P[k]=P[p]+L@(b['p']-E[p]['p'])
    return R,P
def clip(E,nombre):
    d=MOV[nombre];n=len(d['pos']);Q={k:np.array([v[min(i,len(v)-1)] for i in range(n)]) for k,v in d['q'].items()};return mundo(E,Q,n),np.array(d['pos']),np.array(d['rot']),n
if __name__=='__main__':
    print(list(MOV),[len(d['pos']) for d in MOV.values()])
    for k in MOV:
        (R,Pp),pos,rot,n=clip(B,k);mv=np.abs(np.diff(pos,axis=0)).max((1,2))>2e-4;fr=np.flatnonzero(mv);ini,fin=(fr[0],fr[-1]+1) if len(fr) else (0,0)
        for l in('Right','Left'):
            W=Pp[l+'Hand'];c=(Pp[l+'HandMiddle4']+Pp[l+'HandThumb4'])/2;d=np.linalg.norm((c[:,None]-pos)[...,:2],axis=2);v=d.argmin(1);h=d.min(1)<.035
            Rc=q2m(rot);out=[]
            for i in np.flatnonzero(h):
                r=Rc[i,v[i]].T@(W[i]-pos[i,v[i]]);yaw=np.degrees(np.arctan2(r[1],r[0]));out.append([i,v[i],np.hypot(r[0],r[1])*1000,r[2]*1000,yaw])
            o=np.array(out)
            if len(o):
                m=(o[:,0]>=ini)&(o[:,0]<=fin);s=o[m] if m.any() else o
                print(f"{k:11s} {l:5s} mueve {ini}-{fin} de {n}; coge {int(o[0,0])}-{int(o[-1,0])} vasos {sorted(set(o[:,1].astype(int)))} | radio {s[:,2].min():.1f}-{s[:,2].max():.1f} alto {s[:,3].min():.1f}-{s[:,3].max():.1f} yaw {s[:,4].min():.0f}..{s[:,4].max():.0f}")
            else:print(f"{k:11s} {l:5s} libre, muñeca",W.min(0).round(3),W.max(0).round(3))
