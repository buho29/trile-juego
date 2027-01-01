import numpy as np
z=np.load('h/ligera.npz'); V,F,k=z['V'],z['F'],z['canto']
def saca(f): u,g=np.unique(f,return_inverse=True); return V[u],g.reshape(-1,3)
a,b=saca(F[~k]); c,d=saca(F[k]); np.savez('h/piel.npz',V=a,F=b); np.savez('h/canto.npz',V=c,F=d); print('piel',len(a),len(b),'canto',len(c),len(d))