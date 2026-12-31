# Aristas y alisado de una malla, y una deformación suave que lleva unos puntos a otros
import numpy as np,scipy.sparse as sp
from mano_datos import normales
def aristas(F):
    e=set()
    for f in F:
        q=[int(i) for i in f if i>=0]
        for a,b in zip(q,q[1:]+q[:1]):e.add((min(a,b),max(a,b)))
    return np.array(sorted(e))
def laplaciana(n,e):
    A=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr();d=np.asarray(A.sum(1)).ravel();return sp.identity(n)-sp.diags(1/np.maximum(d,1))@A
def tps(P,Q,X,lam=1e-6):                    # deformación suave que lleva P a Q, aplicada a X
    K=np.linalg.norm(P[:,None]-P[None],axis=2);n=len(P);A=np.zeros((n+4,n+4));A[:n,:n]=K+lam*np.eye(n);A[:n,n]=1;A[:n,n+1:]=P;A[n,:n]=1;A[n+1:,:n]=P.T;b=np.r_[Q-P,np.zeros((4,3))];w=np.linalg.solve(A,b);return X+np.linalg.norm(X[:,None]-P[None],axis=2)@w[:n]+w[n]+X@w[n+1:]
