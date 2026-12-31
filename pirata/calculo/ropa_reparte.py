# Junta la ropa ligera (tronco, correa, relleno y remiendo) y dice cuánta textura merece cada cara: lo de delante, toda; lo que casi no se ve, menos. -> r/li_ropa.npz
import numpy as np
from cine import S
from detalle import normales_punto
z=[np.load(f'{S}/r/li_{n}.npz') for n in('tronco','correa','relleno','parche')];n=np.cumsum([0]+[len(q['V']) for q in z]);V=np.concatenate([q['V'] for q in z]);F=np.concatenate([q['F'][:,:3]+a for q,a in zip(z,n)]);N=normales_punto(V.astype(float),F)[F].mean(1);c=V[F].mean(1)
peso=np.where((N[:,1]>.10)|((N[:,2]>.35)&(c[:,1]>-.03)),1.,np.where(np.abs(N[:,0])>.6,.80,.62));peso=np.where(c[:,2]<-.375,.42,peso);peso[sum(len(q['F']) for q in z[:3]):]=.5;np.savez(S+'/r/li_ropa.npz',V=V,F=F,peso=peso);print('ropa ligera:',len(F),'caras')
