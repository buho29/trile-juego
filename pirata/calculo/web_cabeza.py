# Cabeza de la web, 1: de los dos bustos (en metros, desde el medio de los ojos, y en espejo) separa la cabeza de la ropa. -> r/wc_<nombre>.npz
import numpy as np,json,sys,scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
from cine import S
from hornea_np import normales3
from visible import crece
ESC=.59;OJO=np.array([.054,.1006,.0653]);RO=.0321;E0=np.array([-.0225,.115,.080])     # escala; centro y radio del globo del ojo (esfera ajustada al busto: 0,04 mm de error); dónde va el medio de los ojos
def metros(V):return (V-[0,OJO[1],OJO[2]])*ESC
def media(F,n,it,A):                                  # color suavizado por la superficie
    r=np.r_[F[:,0],F[:,1],F[:,2],F[:,1],F[:,2],F[:,0]];c=np.r_[F[:,1],F[:,2],F[:,0],F[:,0],F[:,1],F[:,2]];M=sp.coo_matrix((np.ones(len(r)),(r,c)),(n,n)).tocsr();M=sp.diags(1/np.maximum(np.asarray(M.sum(1)).ravel(),1))@M
    for _ in range(it):A=.3*A+.7*(M@A)
    return A
def trozos(F,m):f=F[m[F].all(1)];_,c=connected_components(sp.coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),(len(m),)*2),False);c=c.copy();c[~m]=-1;return c
def mayor(F,m):c=trozos(F,m);return c==np.bincount(c[c>=0]).argmax()
def carga(n):
    z=np.load(f'{S}/r/obj_w{n}.npz');return metros(z['V']),z['F'],z['C'],z['Cc']
def separa(P,F,C,g_=.475):
    """Lo que es cabeza: todo menos la camisa, el chaleco y la correa. El pelo es más oscuro que el cuero; la piel del cuello se queda hasta el escote"""
    x,y,z=P.T;A=media(F,len(P),14,C);r=np.maximum(A[:,0],1e-5);bajo=z<-.055
    pelo=(A[:,0]<.040)&(A[:,2]/r>.30);N=normales3(P,F);from visible import se_ven,direcciones;fu=np.hypot(x,y+.045)            # distancia al eje del cuello
    piel=(A[:,0]>.10)&(A[:,1]/r<g_)&(A[:,2]/r<.34)&(np.abs(x)<.085)&(y>-.09)
    delante=(y>-.035)&(np.abs(x)<.125)&(z>-.175)                # la barba y la cara
    cab=~bajo|pelo|(piel&(z>-.225))|(delante&(A[:,0]<.055));cab&=~((z<-.19)&(y>.0)&~piel)
    cab=mayor(F,cab);ropa=~cab;c=trozos(F,ropa);n=np.bincount(c[c>=0]);cab|=(c>=0)&(n[np.maximum(c,0)]<4000)      # las motas claras del pelo y de la barba también son cabeza
    # el chaleco que queda a la sombra del pelo
    # (la altura de los hombros se sabe por lo que asoma; debajo del pelo se rellena, y lo que quede pegado a ella mirando arriba sobra)
    from mapa import rellena;from scipy.ndimage import gaussian_filter
    Ns=media(F,len(P),5,N);h=.0025;i=((x+.26)/h).astype(int);j=((y+.30)/h).astype(int);v=(z<-.10)&(y<.03)&(A[:,0]>.043)&(Ns[:,2]>.05)&(A[:,2]/r<.75)&(A[:,1]/r<.75)&(np.abs(x)<.225);Z=np.full((210,150),-9.);np.maximum.at(Z,(i[v],j[v]),z[v]);ok=Z>-1;Zv=gaussian_filter(rellena(np.where(ok,Z,0)[...,None],ok,ciclo=False)[...,0],2.)
    gx,gy=np.gradient(Zv,h);Nv=np.stack([-gx,-gy,np.ones_like(gx)],-1);Nv/=np.linalg.norm(Nv,axis=-1,keepdims=True);i,j=np.clip(i,0,209),np.clip(j,0,149);nv=Nv[i,j];sep=(z-Zv[i,j])*nv[:,2]
    sobra=(z<-.10)&(y<.02)&((Ns*nv).sum(1)>np.where(y<-.17,.55,.76))&(np.abs(sep)<np.where(y<-.17,.030,.014));quita=~cab&(z<-.11)&(y<.03)
    for _ in range(80):quita=quita|(crece(F,quita,1)&sobra)      # crece desde lo que asoma y se para donde empiezan los rizos
    cab&=~crece(F,quita&(z<-.11),2);cab=mayor(F,cab)
    cuello=(A[:,0]>.075)&(np.abs(x)<.10)&(y>-.115)&(((z<-.093)&(y<.02))|((z<-.125)&(y<.06)))&~pelo;cab&=~crece(F,cuello,3);cab&=~((z<-.176)&(y<.0))
    return mayor(F,cab)
if __name__=='__main__':
    P,F,C,Cc=carga('sonrisa');m=separa(P,F,C);f=F[m[F].all(1)];us=np.unique(f);re=np.full(len(P),-1);re[us]=np.arange(len(us));np.savez(S+'/r/wc_sonrisa.npz',V=P[us],F=re[f],C=C[us],ids=us);print('cabeza',len(us),'puntos',len(f),'caras',P[us].min(0).round(3),P[us].max(0).round(3))
    json.dump(dict(sal='wc',ancho=640,alto=640,muestras=5,escala=.45,centro=[0,0,0],mallas=[dict(npz=S+'/r/wc_sonrisa.npz',nombre='o',C='C',rug=.8)],vistas=[dict(cam=[1.5*np.sin(a),1.5*np.cos(a),h],mira=[0,-.05,-.05],orto=.52,nombre=t) for t,a,h in(('frente',0,0),('su derecha',1.57,0),('su izquierda',-1.57,0),('detras',3.14,.1),('medio bajo',.7,-.6),('medio bajo 2',-.7,-.6))]),open(S+'/r/wc_t.json','w'))