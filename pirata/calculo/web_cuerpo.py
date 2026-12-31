# El cuerpo de la web, puesto donde ropa.py espera el cuerpo: el eje de los brazos, en su sitio. -> r/obj_cuerpo.npz
import numpy as np
from cine import S
from web_prep import textura,toma,lee
z=np.load(S+'/r/obj_wcuerpo.npz');V,F,C=z['V'].copy(),z['F'],z['C'];x,y,h=V.T;c=[]
for s in(1,-1):
    k=(x*s>.20)&(x*s<.27);c.append([(np.quantile(y[k],.02)+np.quantile(y[k],.98))/2,(np.quantile(h[k],.02)+np.quantile(h[k],.98))/2])
c=np.mean(c,0);print('eje de los brazos',c.round(4),'-> -.124, .096');V[:,1]+=-.124-c[0];V[:,2]+=.096-c[1]
w=lee('cuerpo');T=textura('cuerpo',1);me=np.zeros(len(V));n=np.zeros(len(V))
for i in range(3):q=toma(T,w['U'][:,i])[:,2];me+=np.bincount(w['F'][:,i],q,len(V));n+=np.bincount(w['F'][:,i],minlength=len(V))
np.savez(S+'/r/obj_cuerpo.npz',V=V,F=F,C=C,metal=me/n);print(V.min(0).round(3),V.max(0).round(3),'delante, a la altura del pecho',V[(abs(V[:,0])<.05)&(V[:,2]>-.05)&(V[:,2]<.08),1].max().round(3))
