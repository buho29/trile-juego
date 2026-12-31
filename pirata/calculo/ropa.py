# Saca la ropa del cuerpo generado: tronco (chaleco, camisa, correa, fajín), mangas y piernas, a la medida del esqueleto
import sys,json,time,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from cine import S,B,u
from mapa import rellena,cuadricula,borde
E_=1.5;CX=(B['LeftArm']['p'][0]+B['RightArm']['p'][0])/2;YB,ZB=B['LeftArm']['p'][1],B['LeftArm']['p'][2];YA,ZA=-.124,.096;ATRAS=.022
ss=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
_t=np.linspace(-.2,.4,1201);_s=np.interp(_t,[-.2,.055,.085,.155,.185,.4],[1.5,1.45,.75,.70,.84,.84]);_f=np.cumsum(_s)*(_t[1]-_t[0]);_f-=np.interp(0,_t,_f)       # fondo del cuerpo: se aplasta entre la axila y el pecho
def fondo(y):return YB-ATRAS+np.interp(y-YA,_t,_f)
def alto(z):h=ZB+E_*(z-ZA);k=ZB+E_*(-.15-ZA);return np.where(z<-.15,k+(z+.15)*E_*1.3,h)
def sitio(P):return np.c_[CX+E_*P[:,0],fondo(P[:,1]),alto(P[:,2])]
def pieza(V,F,k):f=F[k[F].all(1)];us=np.unique(f);re=np.full(len(V),-1);re[us]=np.arange(len(us));return us,re[f]
def grande(V,F,minimo=400):                              # quita las migas sueltas
    n=len(V);g=coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),(n,n));_,c=connected_components(g,False);t=np.bincount(c);return t[c]>=minimo
def escote(V,F,C):                                       # la piel del pecho y del cuello: la que llega desde el medio del escote sin cruzar ropa ni barba
    x,y,h=V.T;r=np.maximum(C[:,0],1e-5);p=(r>.045)&(C[:,1]/r<.58)&(C[:,1]/r>.12)&(C[:,2]/r<.50)&(C[:,2]/r>.06)&(np.abs(x)<.085)&(h>.02)&(h<.24)&(y>-.09);e=F[p[F].all(1)]
    _,c=connected_components(coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,2]])),(len(V),)*2),False);s=np.flatnonzero(p&(np.abs(x)<.006)&(np.abs(h-.13)<.006));return p&(c==c[s[y[s].argmax()]])
if __name__=='__main__':
    t0=time.time();z=np.load(S+'/r/obj_cuerpo.npz');V,F,C=z['V'],z['F'],z['C'];x,y,h=V.T;ax=np.abs(x);r=np.hypot(y-YA,h-ZA)
    crema=(C[:,0]>.10)&(C[:,1]>C[:,0]*.55)&(C[:,2]>C[:,0]*.35)
    manga=((ax>.1478)&(r<.10)|((ax>.130)&crema&(r<.085)))&(h>.0)
    # pelo, barba y cabeza: lo negro que está pegado al pelo, y todo lo que queda por encima del cuello de la camisa
    negro=(C[:,0]<.022)&(h>.098)&(ax<.146);e=F[negro[F].all(1)];g=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,2]])),(len(V),)*2);_,co=connected_components(g,False);cu=np.bincount(co[negro],minlength=co.max()+1);pelo=negro&(co==cu.argmax())
    for _ in range(4):m=np.zeros(len(V),bool);m[F[pelo[F].any(1)].ravel()]=True;pelo|=m&(h>.108)&~crema       # un poco más, por el borde
    piel=(C[:,0]>.12)&(C[:,1]<C[:,0]*.5)&(C[:,2]>C[:,0]*.10);cabeza=(h>.152)&piel|(h>.200)|((h>.165)&(y>-.02)&~crema)|((h>.178)&~crema)
    from visible import se_ven,crece;from hornea_np import normales3
    N=normales3(V,F);fuera=pelo|cabeza;todo=np.flatnonzero(~fuera);ve=np.zeros(len(V),bool);ve[todo]=se_ven(V[todo],N[todo],px=.0021,tol=.0030);ve=crece(F,ve,2);reves=crema&(h>.098)&(ax<.10)&((N*(V-[0,-.09,.10])).sum(1)<0);ve&=~reves
    oc=~ve&~fuera&~reves;e=F[oc[F].all(1)];_,co=connected_components(coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,2]])),(len(V),)*2),False);cu=np.bincount(co[oc],minlength=co.max()+1);ve=crece(F,ve|(oc&(cu[co]<2200)),1)&~fuera&~reves      # los huecos pequeños, como el de debajo de las puntas del cuello, no se quitan: se veían agujeros
    print('se ven',ve.sum(),'de',len(todo))
    es=escote(V,F,C);np.savez(S+'/r/ro_escote.npz',V=sitio(V[es]),C=C[es])      # esa piel no va con la ropa: la hace cuello.py, de una pieza con el cuello
    # el filo de la camisa, que tenía el tono de la piel de al lado, del color de la camisa
    da=cKDTree(V[es]).query(V,distance_upper_bound=.0045)[0];fi=np.flatnonzero((da<.0045)&~es);li=np.flatnonzero(crema&(da>.0045)&(ax<.14)&(h>-.03)&(C[:,1]>.68*C[:,0]));q=(1-ss((da[fi]-.0022)/.0022))[:,None];C=C.copy();C[fi]=C[fi]*(1-q)+C[li][cKDTree(V[li]).query(V[fi],k=12)[1]].mean(1)*q
    cuerpo=ve&~manga&~pelo&~cabeza&~es&(ax<.175);pier=h<-.150
    # los restos de sombra del pelo en los hombros, del color del chaleco
    CH=np.array([.052,.0195,.0115]);neg=(ss((.046-C[:,0])/.026)*ss((h-.055)/.035)*(ax<.147))[:,None];C=C*(1-neg)+CH*(.80+.3*np.clip(C[:,:1]/.046,0,1))*neg
    us,f=pieza(V,F,cuerpo);k=grande(V[us],f,2500);us2,f2=pieza(V[us],f,k);T=us[us2];print('tronco y piernas',len(T),'puntos',f'{time.time()-t0:.0f}s')
    np.savez(S+'/r/ro_cuerpo.npz',V=V[T],F=f2,C=C[T])
    for n,k in(('tronco',V[T][:,2]>-.1525),('piernas',V[T][:,2]<-.149)):a,b=pieza(V[T],f2,k);c=grande(V[T][a],b,2500);d,e=pieza(V[T][a],b,c);a=a[d];np.savez(f'{S}/r/ro_{n}.npz',V=sitio(V[T][a]),F=e,C=C[T][a]);print(n,len(a),'puntos; caja m',sitio(V[T][a]).min(0).round(3),sitio(V[T][a]).max(0).round(3))
    # ---- remiendo de los hombros y la espalda, donde estaba el pelo: mapa desde el centro del pecho
    O=np.array([0,-.075,.03]);H_,K_=150,360;P=V[T];q=P-O;R=np.linalg.norm(q,axis=1);el=np.arcsin(np.clip(q[:,2]/R,-1,1));az=np.arctan2(q[:,0],q[:,1]);sel=(P[:,2]>.0);i=np.clip(((el+.35)/1.75*H_).astype(int),0,H_-1);j=((az/(2*np.pi)+.5)*K_).astype(int)%K_
    dark=(C[T,0]<.10)&(C[T,1]<.05);A,ok=cuadricula(i[sel],j[sel],R[sel],[C[T,0][sel],C[T,1][sel],C[T,2][sel],dark[sel].astype(float)],(H_,K_),tol=.012)
    ve=ok&(A[...,4]>.5);M=rellena(A[...,:4],ve);lis=gaussian_filter(M,(2.5,2.5,0),mode=('nearest','wrap','nearest'));w=gaussian_filter((~ve).astype(float),2.,mode=('nearest','wrap'))[...,None];M=M*(1-w)+lis*w
    hue=~ok;hue&=(np.arange(H_)[:,None]>int((.0+.35)/1.75*H_));hu=borde(hue,5);ele=(np.arange(H_)+.5)/H_*1.75-.35;azi=((np.arange(K_)+.5)/K_-.5)*2*np.pi;RR=M[...,0]-.0022
    G=O+RR[...,None]*np.stack([np.cos(ele)[:,None]*np.sin(azi)[None],np.cos(ele)[:,None]*np.cos(azi)[None],np.repeat(np.sin(ele)[:,None],K_,1)],-1)
    hu&=(G[...,2]>.09)&(G[...,2]<.195)&(np.abs(G[...,0])<.143)&((G[...,1]<-.075)|(np.abs(G[...,0])>.066));id_=np.arange(H_*K_).reshape(H_,K_);a,b=id_[:-1],id_[1:];ff=np.stack([a,np.roll(a,-1,1),np.roll(b,-1,1),b],-1).reshape(-1,4);ff=ff[hu.ravel()[ff].all(1)];gg=G.reshape(-1,3);nn=np.cross(gg[ff[:,1]]-gg[ff[:,0]],gg[ff[:,2]]-gg[ff[:,0]]);ff=ff if ((gg[ff[:,0]]-O)*nn).sum()>0 else ff[:,::-1];uu=np.unique(ff);re=np.full(H_*K_,-1);re[uu]=np.arange(len(uu));np.savez(S+'/r/ro_parche.npz',V=G.reshape(-1,3)[uu],F=re[ff],C=np.clip(M.reshape(-1,4)[uu,1:],[.040,.015,.0085],[.085,.034,.022]));np.savez(S+'/r/ro_parche_m.npz',V=sitio(G.reshape(-1,3)[uu]),F=re[ff],C=np.clip(M.reshape(-1,4)[uu,1:],[.040,.015,.0085],[.085,.034,.022]));print('remiendo',len(uu),'puntos')
    # ---- mangas: radio y color alrededor del brazo
    for l,s in(('Right',1),('Left',-1)):
        k=(x*s>.128)&(x*s<.300)&crema&(r<.09)&(h>.0);p=V[k];HM,KM=170,384;s0,s1=.134,.2905;i=((p[:,0]*s-s0)/(s1-s0)*HM).astype(int);an=np.arctan2(p[:,2]-ZA,(p[:,1]-YA));j=((an/(2*np.pi)+.5)*KM).astype(int)%KM;q=(i>=0)&(i<HM)
        A,ok=cuadricula(i[q],j[q],r[k][q],[C[k,0][q],C[k,1][q],C[k,2][q]],(HM,KM),tol=.006);fin=np.flatnonzero(ok.mean(1)>.55).max();M=rellena(A,ok);np.savez(f'{S}/r/ro_manga_{l}.npz',M=M,fin=fin,s0=s0,s1=s1);print('manga',l,'acaba en',round(s0+(fin+.5)/HM*(s1-s0),3),'radio',(M[::20,:,0].mean(1)*E_*1000).round())
    print(f'{time.time()-t0:.0f}s')
