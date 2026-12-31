# Dobla la piel de los brazos con los huesos de ayuda, como hará el juego
import pickle,numpy as np,json
from retarget import *
from brazos import marco_brazo,torsion
BR=pickle.load(open(S+'/r/brazos.pkl','rb'))
def huesos(l,So,E,W,Rh,fal,m=None):          # hueso -> (giro, origen, giro en reposo, origen en reposo)
    m=m or BR[l];Ra,Rf,_=marco_brazo(l,So,E,W);A0,F0=m['Rt'],m['Rf'];H={l+'Arm':(Ra,So,A0,m['S0']),l+'ForeArm':(Rf,E,F0,m['E0']),l+'Hand':(Rh,W,m['R0'],m['W0'])}
    q=log(A0.T@F0);qn=log(Ra.T@Rf);H['aux_'+l+'Codo']=(Ra@exp(qn/2),E,A0@exp(q/2),m['E0'])
    t0=torsion(F0,m['R0']);t=torsion(Rf,Rh);d=(t-t0+np.pi)%(2*np.pi)-np.pi
    c=SG[l]*np.pi/2*-1                         # el centro del recorrido, hacia la palma arriba
    for k,(f,x) in dict(Ante1=(.5,.42),Ante2=(.92,.80)).items():Ry=exp(np.array([0,d*f,0]));H['aux_'+l+k]=(Rf@Ry,E+(W-E)*x,F0,m['E0']+(m['W0']-m['E0'])*x)
    R,p=Rh,W
    for f,n in enumerate(DEDOS):
        R=Rh;o=W+Rh@(m['R0'].T@(m['J'][f,0]-m['W0']))
        for j in range(3):R=R@fal[f'{l}Hand{n}{j+1}'];H[f'{l}Hand{n}{j+1}']=(R,o,m['A'][f,j],m['J'][f,j]);o=o+R@(m['A'][f,j].T@(m['J'][f,j+1]-m['J'][f,j]))
    return H,np.degrees(d)
def piel(l,H,m=None):
    m=m or BR[l];o=np.zeros_like(m['V'])
    for k,w in m['W'].items():
        i=np.flatnonzero(w>1e-5);R,p,R0,p0=H[k];o[i]+=w[i][:,None]*((m['V'][i]-p0)@(R@R0.T).T+p)
    return o
