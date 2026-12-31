# Cabeza de la web: qué partes de la textura van más grandes, y cuáles no debe cruzar una costura. -> r/wcab.npz
import pickle,numpy as np
from visible import crece
k=pickle.load(open('r/web_gestos.pkl','rb'));X,F=k['X'],k['F'];c=X[F].mean(1);cara=(c[:,1]>-.03)&(c[:,2]<.053)&(c[:,2]>-.15)&(abs(c[:,0])<.10)
n=np.cross(X[F[:,1]]-X[F[:,0]],X[F[:,2]]-X[F[:,0]]);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-15;parche=(c[:,0]<-.006)&(c[:,0]>-.060)&(c[:,2]>-.036)&(c[:,2]<.032)&(c[:,1]>.0)&(n[:,1]>.05)&(k['col'][F][:,:,0].max(1)<.080)&(c[:,2]>-.031);np.savez('r/wcab.npz',V=X,F=F,peso=np.where(cara,1.7,1.),frente=parche)
