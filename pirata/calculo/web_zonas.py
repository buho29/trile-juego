# Cabeza de la web, 3: qué se aligera y cuánto. zona 0: sombrero y pelo; 1: barba; 2: ojo y labios (casi sin tocar); 3: piel; 4: alrededor de la boca, que es lo que más se estira. -> r/wz_sonrisa.npz
import numpy as np
from cine import S
from scipy.spatial import cKDTree
from web_cabeza import ESC,OJO
z=np.load(S+'/r/wk_sonrisa.npz');V,F=z['V'],z['F'];ln=z['linea'];ce=np.array([OJO[0],0,0])*ESC;from hornea_np import normales3
N=normales3(V,F);cara=(V[:,1]>-.055)&(np.abs(V[:,0])<.105)&(V[:,2]<.052)&(V[:,2]>-.19);dl=cKDTree(ln).query(V[:,[0,2]])[0];fino=((np.linalg.norm(V-ce,axis=1)<.027)&(V[:,1]>.0))|((dl<.0065)&(V[:,1]>.0)&(N[:,1]>-.4));from web_cabeza import media;A=media(F,len(V),4,z['C']);piel=cara&(A[:,0]>.10);boca=(V[:,1]>.004)&(np.abs(V[:,0])<.061)&(V[:,2]>-.104)&(V[:,2]<-.030)&(N[:,1]>-.35);Z=np.where(fino,2,np.where(boca,4,np.where(piel,3,np.where(cara,1,0))))
np.savez(S+'/r/wz_sonrisa.npz',V=V,F=F,zona=Z);print([int((Z[F].min(1)==k).sum()) for k in range(5)])
