# Brazos nuevos: codo como bisagra, y cuánto tiene que girar la muñeca respecto al codo
import pickle,sys
from retarget import *
def marco_brazo(l,So,E,W):                   # ejes de brazo y antebrazo: y a lo largo; z = -bisagra (hacia abajo con el brazo en T); el codo solo dobla
    y=u(E-So);yf=u(W-E);h=np.cross(y,yf);n=np.linalg.norm(h);h=h/n*SG[l]      # derecha: dobla sobre +arriba; izquierda, sobre -arriba
    z=-h;x=np.cross(y,z);Ra=np.c_[x,y,z];xf=np.cross(yf,z);return Ra,np.c_[xf,yf,z],np.degrees(np.arcsin(min(n,1))) if y@yf>0 else 180-np.degrees(np.arcsin(min(n,1)))
def torsion(Rf,Rh):                          # giro de la mano alrededor del antebrazo
    q=m2q(Rf.T@Rh);return 2*np.arctan2(q[2],q[0])
if __name__=='__main__':
    res=pickle.load(open(S+'/r/retarget.pkl','rb'));np.set_printoptions(precision=0,suppress=True)
    for k,o in res.items():
        T=o['T'];t=[]
        for l in LADOS:
            n=o['n'];tw=[];fl=[];al=[];mu=[];cz=[]
            for i in range(n):
                So=T['P'][l+'Arm'][i];E,W=codo(So,T['P'][l+'ForeArm'][i],T['P'][l+'Hand'][i],o[l]['P'][i]);Ra,Rf,f=marco_brazo(l,So,E,W);tw.append(np.degrees(torsion(Rf,o[l]['R'][i])));fl.append(f);al.append(np.linalg.norm(o[l]['P'][i]-So)/(LA+LF));mu.append(np.degrees(np.arccos(Rf[:,1]@o[l]['R'][i][:,1])));cz.append(E[2])
            tw=np.degrees(np.unwrap(np.radians(tw)));h=o[l]['hold']>=0;t.append(f"{l[0]}: torsión {tw.min():4.0f}..{tw.max():4.0f} (coge {tw[h].min() if h.any() else 0:4.0f}..{tw[h].max() if h.any() else 0:4.0f}) codo {min(fl):3.0f}-{max(fl):3.0f} alcance {max(al):.3f} muñeca doblada hasta {max(mu):3.0f} (coge {np.array(mu)[h].max() if h.any() else 0:3.0f})")
        print(f"{k:11s}",' | '.join(t))
