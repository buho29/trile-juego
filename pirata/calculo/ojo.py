# Dibuja el iris: ojo.jpg (se proyecta de frente sobre el globo del ojo)
import numpy as np
from uvtools import guarda
from cine import S
def ojo(tam=512,iris=.46,pupila=.23,sal=None,semilla=3):
    y,x=np.mgrid[0:tam,0:tam];x=(x+.5)/tam*2-1;y=1-(y+.5)/tam*2;r=np.hypot(x,y);a=np.arctan2(y,x);rng=np.random.default_rng(semilla);ss=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
    bl=np.array([.80,.76,.70])*(1-.25*ss((r-.45)/.55))[...,None]+np.array([.10,.02,.01])*(.5*ss((r-.6)/.4))[...,None]      # blanco cálido, con la sombra de los párpados hacia el borde
    f=sum(np.cos(a*k+rng.uniform(0,6.28))*w for k,w in((9,.5),(17,.6),(31,.7),(53,.6),(83,.4)))/2.8;t=np.clip((r-pupila)/(iris-pupila),0,1)
    osc,cla,oro=np.array([.050,.014,.003]),np.array([.36,.125,.020]),np.array([.62,.27,.045])
    col=cla*(1-t)[...,None]+osc*2.2*t[...,None]+(oro-cla)*(np.exp(-((t-.22)/.20)**2)*.55)[...,None];col=col*(1+.38*f*(.35+.65*np.sin(np.pi*np.clip(t,0,1))))[...,None];col=col*(1+.55*ss((-y/iris+.1)/1.2)*(1-t*.5))[...,None]      # más claro abajo, como si le entrara la luz
    e=1.6/tam*2;m=ss((iris+e-r)/(2*e))[...,None];an=ss((r-iris*.84)/(iris*.16))[...,None]*.85;col=col*(1-an)+osc*.35*an;im=bl*(1-m)+col*m;p=ss((pupila+e-r)/(2*e))[...,None];im=im*(1-p)+np.array([.004,.003,.003])*p
    guarda(im,sal or S+'/../texturas/ojo.jpg',93);return im
if __name__=='__main__':ojo()
