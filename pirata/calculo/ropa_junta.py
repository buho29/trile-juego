# Junta tronco y remiendo (densos) y los aligera por separado
import numpy as np,sys
from cine import S
from bordes import alisa_bordes
from visible import crece
from hornea_np import normales3
from web_risa import lazos
a,b=[dict(np.load(f'{S}/r/ro_{n}.npz')) for n in('tronco','parche_m')];a['V'],_=alisa_bordes(a['V'],a['F'][:,:3],50)
np.savez(S+'/r/ro_tronco_l.npz',**a)
Fb=np.concatenate([b['F'][:,:3],b['F'][:,[0,2,3]]])
# el remiendo solo hace falta donde no hay chaleco: lo que queda por debajo de él, lejos de un borde, sobra (asomaba a trozos); y cerca del borde, un poco más hondo
from scipy.spatial import cKDTree
cerca=np.zeros(len(a['V']),bool)
for l in lazos(a['F'][:,:3]):
    if len(l)>=90:cerca[l]=True
cerca=crece(a['F'][:,:3],cerca,5);d,i=cKDTree(a['V']).query(b['V']);bajo=d<.0075;q=bajo&~cerca[i];N=normales3(b['V'],Fb);N*=np.sign((N*(b['V']-[-.0225,-.02,-.12])).sum(1))[:,None];b['V']=b['V']-N*(.0016*(bajo&cerca[i]))[:,None];n=len(Fb);Fb=Fb[~q[Fb].all(1)];us=np.unique(Fb);re=np.full(len(b['V']),-1);re[us]=np.arange(len(us));b['V'],b['C'],Fb=b['V'][us],b['C'][us],re[Fb];print('remiendo:',n,'->',len(Fb),'caras')
np.savez(S+'/r/de_tronco.npz',V=np.r_[a['V'],b['V']],F=np.r_[a['F'],Fb+len(a['V'])],C=np.r_[a['C'],b['C']])
np.savez(S+'/r/ro_parche3.npz',V=b['V'],F=Fb)
