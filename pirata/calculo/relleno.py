# Quita del tronco las puntas de su cuello de camisa (las de verdad las trae el busto) y rellena lo que había debajo. Se trabaja de frente, en milímetros (x, altura):
# en su izquierda, el chaleco y su galón, que se repiten en la dirección en que siguen. En su derecha lo tapan la correa y la camisa del busto
import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve
from scipy.ndimage import distance_transform_edt as dt,map_coordinates,gaussian_filter,binary_dilation
from scipy.spatial import cKDTree
from colores import dentro_de
from detalle import toma
ss=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
# por dónde va cada punta del cuello viejo, un par de milímetros por fuera, y la ventana en la que se trabaja
PUNTAS=dict(
 Right=dict(pol=[(101,-121),(105,-116),(100,-86),(103,-62),(103,-52),(99,-38),(95,-26),(87,-14),(77,-6),(69,-6),(63,-20),(55,-36),(45,-50),(31,-71),(35,-78),(45,-77),(58,-87),(79,-107),(92,-118)],caja=(-20,112,-165,0)),
 Left=dict(pol=[(-134,-123),(-149,-125),(-150,-100),(-150,-78),(-156,-71),(-157,-47),(-143,-39),(-133,-27),(-121,-9),(-114,-1),(-105,-5),(-106,-27),(-95,-42),(-79,-61),(-69,-77),(-84,-77),(-92,-78),(-107,-96),(-120,-106.5)],caja=(-166,-60,-140,0)))
GALON=np.array([-96.,-104.]);SIGUE=np.array([-.768,.640])      # el brazo de arriba del galón: un punto de su medio y hacia dónde va
def dentro(pol,x,z,mas=0.):                            # dentro de un polígono, o a menos de «mas» milímetros
    P=np.array(pol,float);Q=np.roll(P,-1,0);e=Q-P;q=np.stack([x,z],-1)[...,None,:]-P;t=np.clip((q*e).sum(-1)/(e*e).sum(-1),0,1);return dentro_de(pol,x,z)|(np.linalg.norm(q-e*t[...,None],axis=-1).min(-1)<mas)
def galon(x,z):return (x-GALON[0])*SIGUE[0]+(z-GALON[1])*SIGUE[1],(x-GALON[0])*SIGUE[1]-(z-GALON[1])*SIGUE[0]      # a lo largo del brazo del galón, y de lado (menos: hacia el chaleco)
def en_brazo(a,e):return (a>8.5)&(a<22)&(np.abs(e)<7.5)      # su punta, que el cuello viejo dejaba a oscuras
def puntas(V,mas=4.6):                                 # qué puntos del tronco son del cuello viejo, con la raya de sombra que tiene alrededor
    o=np.zeros(len(V),bool);x,z=V[:,0]*1000,V[:,2]*1000
    for p in PUNTAS.values():k=np.flatnonzero((V[:,1]>.03)&(x>p['caja'][0]-5)&(x<p['caja'][1]+5)&(z>p['caja'][2]));o[k]|=dentro(p['pol'],x[k],z[k],mas)
    a,e=galon(x,z);return o|((V[:,1]>.03)&en_brazo(a,e))
def reparte(V,F,paso=.00035):                          # puntos repartidos por las caras
    p=V[F];n=np.clip(np.ceil(np.max([np.linalg.norm(p[:,i]-p[:,j],axis=1) for i,j in((0,1),(1,2),(2,0))],0)/paso).astype(int),1,40);P=[]
    for m in np.unique(n):i=np.flatnonzero(n==m);g=np.array([(a,b) for a in range(m+1) for b in range(m+1-a)])/m;P.append(np.einsum('gk,nkd->ngd',np.c_[1-g.sum(1),g],p[i]).reshape(-1,3))
    return np.concatenate(P)
def liso(Y,peso,rig):                                   # la superficie más lisa que pasa cerca de Y donde peso>0
    H,K=Y.shape;n=H*K;id_=np.arange(n).reshape(H,K);L=[]
    for a,b,c in((id_[:,:-2],id_[:,1:-1],id_[:,2:]),(id_[:-2],id_[1:-1],id_[2:])):a,b,c=a.ravel(),b.ravel(),c.ravel();r=np.arange(len(a));L.append(sp.coo_matrix((np.r_[np.ones(len(a)),-2*np.ones(len(a)),np.ones(len(a))],(np.r_[r,r,r],np.r_[a,b,c])),(len(a),n)))
    L=sp.vstack(L).tocsr();return spsolve((L.T@L*rig+sp.diags(peso.ravel()+1e-9)).tocsc(),(peso*Y).ravel()).reshape(H,K)
def rejas(va,GX,GZ,Y,p=1):                               # malla con las celdas que valen, una de cada p
    H,K=va.shape;u,v=[q.ravel() for q in np.meshgrid(np.arange(0,H-p,p),np.arange(0,K-p,p),indexing='ij')];k=va[u,v]&va[u+p,v]&va[u,v+p]&va[u+p,v+p];u,v=u[k],v[k];q=np.stack([u*K+v,u*K+v+p,(u+p)*K+v+p,(u+p)*K+v],-1);us=np.unique(q);re=np.full(H*K,-1);re[us]=np.arange(len(us));q=re[q];V=np.stack([GX/1000,Y,GZ/1000],-1).reshape(-1,3)[us];F=np.r_[q[:,[0,1,2]],q[:,[0,2,3]]];n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);return V,(F if n[:,1].sum()>0 else F[:,::-1]),us
DE_FRENTE=lambda n:np.tile([0,1.,0],(n,1))
def chaleco(V,F,Q,fu,T,Mr,clase,mas,h=.5):
    """mas: el remiendo de cuero de los hombros. Devuelve la punta del galón (malla, UV por punto e imagen: color y brillo) y el cuero de alrededor (malla)"""
    x0,x1,z0,z1=PUNTAS['Left']['caja'];pol=PUNTAS['Left']['pol'];GX,GZ=np.meshgrid(np.arange(x0,x1+h/2,h),np.arange(z0,z1+h/2,h));H,K=GX.shape;f=F[V[F][:,:,1].min(1)>.0];c=V[f].mean(1)*1000;f=f[(c[:,0]>x0-3)&(c[:,0]<x1+3)&(c[:,2]>z0-3)&(c[:,2]<z1+3)]
    def alturas(V,f):P=reparte(V,f);i=np.round((P[:,2]*1000-z0)/h).astype(int);j=np.round((P[:,0]*1000-x0)/h).astype(int);k=(i>=0)&(i<H)&(j>=0)&(j<K);Y=np.full(H*K,-9.);np.maximum.at(Y,i[k]*K+j[k],P[k,1]);return Y.reshape(H,K)      # lo que se ve de frente en cada celda
    Y=alturas(V,f);ok=Y>-1;Ym=alturas(*mas);a,e=galon(GX,GZ)
    hueco=(dentro(pol,GX.ravel(),GZ.ravel(),10.5).reshape(H,K)|en_brazo(a,e))&~ok&(e<7.5);P=np.stack([GX/1000,Y,GZ/1000],-1);col=np.zeros((H,K,3));I,W,_=fu.busca(P[ok],DE_FRENTE(ok.sum()),k=12);col[ok]=toma(T,(Q[I]*W[...,None]).sum(1));cuero=clase(col)[0]&ok
    # la superficie de fondo: la del cuero de alrededor y la del remiendo
    m=(Ym>-1)&~ok&(GZ>-62);w=np.where(cuero&~binary_dilation(~cuero&ok,iterations=2),1.,np.where(m,.35,0));y=np.where(cuero,Y,np.where(m,Ym,0));q=4;hq,kq=H//q,K//q;red=lambda A:A[:hq*q,:kq*q].reshape(hq,q,kq,q).sum((1,3));wq=red(w);B=liso(red(w*y)/np.maximum(wq,1e-9),wq/q**2,60.);B=map_coordinates(B,np.meshgrid((np.arange(H)-1.5)/q,(np.arange(K)-1.5)/q,indexing='ij'),order=3,mode='nearest')
    # la punta del galón repite lo que tiene detrás; el cuero de alrededor va liso
    brazo=(np.abs(e)<7.5)&(a>4)&(a<37);va=binary_dilation(hueco,iterations=10);firme=ok&~binary_dilation(~ok,iterations=2);dx,dz=np.zeros((H,K)),np.zeros((H,K));falta=va&brazo;cel=lambda x,z:(np.round((z-z0)/h).astype(int),np.round((x-x0)/h).astype(int))
    for n in range(1,4):
        u,v=-SIGUE*n*17;i,j=cel(GX+u,GZ+v);k=(i>=0)&(i<H)&(j>=0)&(j<K);b=np.zeros((H,K),bool);b[k]=firme[i[k],j[k]];b&=falta;dx[b]=u;dz[b]=v;falta&=~b
    j=dt(falta|~(va&brazo),return_indices=True)[1];dx,dz=np.where(va&brazo,dx[j[0],j[1]],0),np.where(va&brazo,dz[j[0],j[1]],0);i,j=cel(GX+dx,GZ+dz);i,j=np.clip(i,0,H-1),np.clip(j,0,K-1);D=np.where(ok,Y-B,0);Dn=gaussian_filter(np.where(brazo&ok[i,j],D[i,j],0),.8);borde=va&ok&binary_dilation(hueco,iterations=5);dif=np.where(borde&~binary_dilation(ok&(e>7),iterations=3),D-Dn,0);dist,j=dt(~borde,return_indices=True);Yn=np.where(ok,Y-.0003,B+Dn+np.clip(gaussian_filter(dif[j[0],j[1]],3),-.004,.004)*np.exp(-(dist*h/7)**2));va&=ok|hueco      # sin escalón: lo que falte en el borde se reparte hacia dentro
    print('relleno del chaleco: %d celdas, escalón de hasta %.1f mm repartido'%(hueco.sum(),np.abs(dif).max()*1000));Vn,Fn,us=rejas(va&brazo,GX,GZ,Yn,1);cu=rejas(va&~(brazo&~binary_dilation(~brazo,iterations=3))&(e<7.5),GX,GZ,Yn-np.where(brazo,.0008,0),2)
    # la imagen, a cuatro píxeles por milímetro
    EX,EZ=np.meshgrid(np.arange(x0,x1+h/2,h/2),np.arange(z0,z1+h/2,h/2));i,j=cel(EX,EZ);i,j=np.clip(i,0,H-1),np.clip(j,0,K-1);k=va[i,j];s=~ok[i,j];PX,PZ=EX+dx[i,j]*s,EZ+dz[i,j]*s;y=map_coordinates(np.where(ok,Y,B),[(PZ-z0)/h,(PX-x0)/h],order=1,mode='nearest');P=np.stack([PX/1000,y,PZ/1000],-1)[k];I,W,_=fu.busca(P,DE_FRENTE(len(P)),k=12);uv=(Q[I]*W[...,None]).sum(1);im,mr=np.zeros((2,)+EX.shape+(3,),np.float32);im[k]=toma(T,uv);mr[k]=toma(Mr,uv);j=dt(~k,return_indices=True)[1];im,mr=im[j[0],j[1]],mr[j[0],j[1]]
    return Vn,Fn,np.stack([(Vn[:,0]*1000-x0+h/4)/(EX.shape[1]*h/2),1-(Vn[:,2]*1000-z0+h/4)/(EX.shape[0]*h/2)],-1),im,mr,cu[0],cu[1]
