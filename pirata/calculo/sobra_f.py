import numpy as np
from cine import q2m
RCx,RCy=np.array([0,.018,.049,.080,.102]),np.array([.0385,.0355,.0327,.0292,.0275])
def dv(p,pos,rot):                           # distancia de puntos a un vaso
    l=(p-pos)@q2m(rot);r=np.hypot(l[:,0],l[:,1])-np.interp(l[:,2],RCx,RCy);h=l[:,2]-.1022;return np.where((r>0)&(h>0),np.hypot(np.maximum(r,0),np.maximum(h,0)),np.maximum(r,h))
