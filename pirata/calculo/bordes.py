# Quita los dientes de sierra de los bordes abiertos de una malla densa, antes de aligerarla
import numpy as np,sys
import scipy.sparse as sp
def alisa_bordes(V,F,it=60,anillos=5,dentro=12):
    V=V.astype(float).copy();n=len(V);E=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]];E=np.sort(E,1);u_,c=np.unique(E,axis=0,return_counts=True);b=u_[c==1];mb=np.zeros(n,bool);mb[b.ravel()]=True
    A=sp.coo_matrix((np.ones(len(b)*2),(np.r_[b[:,0],b[:,1]],np.r_[b[:,1],b[:,0]])),(n,n)).tocsr();g=np.asarray(A.sum(1)).ravel();ib=np.flatnonzero(g>0);A=sp.diags(1/np.maximum(g,1))@A;Ab=A[ib]
    for _ in range(it):V[ib]=V[ib]+.5*(Ab@V-V[ib])
    G=sp.coo_matrix((np.ones(len(u_)*2),(np.r_[u_[:,0],u_[:,1]],np.r_[u_[:,1],u_[:,0]])),(n,n)).tocsr();gr=np.asarray(G.sum(1)).ravel();G=sp.diags(1/np.maximum(gr,1))@G;m=mb.copy()
    for _ in range(anillos):m=m|(np.asarray((G@m.astype(float)))>0)
    k=np.flatnonzero(m&~mb);Gk=G[k]
    for _ in range(dentro):V[k]=V[k]+.6*(Gk@V-V[k])
    return V,mb
if __name__=='__main__':
    for f in sys.argv[1:]:
        z=dict(np.load(f));V,mb=alisa_bordes(z['V'],z['F'][:,:3]);d=np.linalg.norm(V-z['V'],axis=1);z['V']=V;np.savez(f,**z);print(f,'borde',mb.sum(),'puntos, movido hasta',round(float(d.max()*1000),1),'mm')
