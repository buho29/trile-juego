# Cabeza de la web, 6: textura de la cabeza (color, relieve y brillo) y todas sus piezas, ya giradas a su lado y puestas en su sitio. -> r/pz_*.npz
import numpy as np,pickle,json,sys
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from cine import S,B
from hornea_np import sangra,normal_img,normales3
from uvtools import tris,raster,por_pixel,guarda
from colores import aclara,lum,suave,PIEL,ORO,lineal_a
from web_cabeza import ESC,OJO,RO,E0,metros,media
from web_gestos import CE,R,NOM,ss
from web_corta import ojo_borde
from web_prep import textura,toma,lee
import marcas as M
from dientes import dibujo
K=1.07                                               # un poco más grande que en el modelo: la cabeza grande le sienta bien
TAM=2048
VIEJO=np.array([.74,.395,.095])                     # el oro del sombrero, como el de la hebilla
def nube():                                          # color y metal del busto: en sus puntos y en el medio de cada cara
    z=np.load(S+'/r/obj_wsonrisa.npz');V=metros(z['V']);F=z['F'];N=normales3(V,F);C=z['C'].copy();w=lee('sonrisa');T=textura('sonrisa',1);me=toma(T,w['U'].mean(1))[:,2]
    A=media(F,len(V),12,C);mota=(A[:,0]<.050)&(lum(C)>.055)&(V[:,2]<.05);C[mota]=A[mota]*.8                                  # motas claras de la barba y del pelo
    c=V[F].mean(1);n=N[F].mean(1);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);Cc=z['Cc'].astype(float).copy();Ac=A[F].mean(1);q=(Ac[:,0]<.050)&(lum(Cc)>.055)&(c[:,2]<.05);Cc[q]=Ac[q]*.8;mv=np.bincount(F.ravel(),np.repeat(me,3),len(V))/np.maximum(np.bincount(F.ravel(),minlength=len(V)),1)
    P=np.r_[V,c];return P,np.r_[N,n],np.r_[C,Cc],np.r_[mv,me]
def clase(c,P,me):                                    # oro, piel, tela, roja; por color y por sitio
    r,g,b=np.moveaxis(c,-1,0);Rr=np.maximum(r,1e-5);G,B_=g/Rr,b/Rr;x,y,z=np.moveaxis(P,-1,0);cara=(z<.0545)&(y>-.105)&(np.abs(x)<.118);roja=(r>.05)&(G<.20)&(z>.010)&(z<.085);oro=(me>.40)&(r>.10)&(G>.36)&(B_<.50)&(z>.018)&~roja&((z>.056)|(np.abs(x)>.10)|(y<-.10));piel=cara&~roja&~oro&(r>.085)&(G<.80);return oro,piel,np.zeros_like(oro),roja
def pinta(X,F,U,k):
    T,Q=tris(F,U);N=normales3(X,F);I,Ba=raster(Q,TAM);m=I>=0;p=por_pixel(X,T,I,Ba)[m];n=por_pixel(N,T,I,Ba)[m];I2,B2=raster(Q[::-1],TAM);p2=por_pixel(X,T[::-1],I2,B2)[m];pi_=np.linalg.norm(p-p2,axis=1)>.0025;print('textura solapada: %d píxeles, %d de ellos en la cara'%(pi_.sum(),(pi_&(p[:,1]>0)&(p[:,2]<.045)&(n[:,1]>.1)).sum()));n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);P,Np,C,Me=nube()
    # el globo del ojo del busto no vale: su color no es de la piel
    a,b=ojo_borde();cur=np.r_[a,b[::-1]];from colores import dentro_de;cz=np.linalg.norm(P-CE,axis=1)<R+.0045;ojo=np.zeros(len(P),bool);ojo[cz]=dentro_de([tuple(q) for q in cur],P[cz,0],P[cz,2])|(np.linalg.norm(P[cz]-CE,axis=1)<R+.0004);P,Np,C,Me=P[~ojo],Np[~ojo],C[~ojo],Me[~ojo]
    d,i=cKDTree(np.c_[P,Np*.006]).query(np.c_[p,n*.006],k=5,workers=8);w=1/(d+1.5e-4)**2;w/=w.sum(1,keepdims=True);c=(C[i]*w[...,None]).sum(1);me=(Me[i]*w).sum(1)
    V0=np.load(S+'/r/obj_wsonrisa.npz');Vd=metros(V0['V']);Nd=normales3(Vd,V0['F']);dn,j=cKDTree(np.c_[Vd,Nd*.006]).query(np.c_[p,n*.006],k=4,workers=8);w=1/(dn+2e-4)**2;w/=w.sum(1,keepdims=True);nd=(Nd[j]*w[...,None]).sum(1);nd/=np.maximum(np.linalg.norm(nd,axis=1,keepdims=True),1e-9)
    # alrededor del ojo: piel limpia, y una línea oscura en el filo
    da=cKDTree(X[k['oarr']]).query(p)[0];db=cKDTree(X[k['oaba']]).query(p)[0];de=np.minimum(da,db);del_=(p[:,1]>0)&(np.linalg.norm(p-CE,axis=1)<.045);an=del_&(de>.0050)&(de<.0095)&(c[:,0]>.12);Tz=cKDTree(p[an]);co=c[an];z_=np.flatnonzero(del_&(de<.0062));dd,jj=Tz.query(p[z_],k=400);ww=np.exp(-(dd-dd[:,:1])/.0025);ww/=ww.sum(1,keepdims=True);limpia=(co[jj]*ww[...,None]).sum(1);limpia=.55*limpia+.45*np.median(co,0)*lum(limpia)[:,None]/lum(np.median(co,0));q=(1-ss((de[z_]-.0036)/.0026))[:,None];c[z_]=c[z_]*(1-q)+limpia*q;nq=(1-ss((de[z_]-.0030)/.0030))[:,None];nd[z_]=nd[z_]*(1-nq)+n[z_]*nq;nd/=np.maximum(np.linalg.norm(nd,axis=1,keepdims=True),1e-9)
    # entre la ceja y la correa el busto trae pelos sueltos, y al fruncir se estiran: piel limpia
    x_,z_=p[:,0]*1000,p[:,2]*1000;cj=lambda k:np.interp(x_,*np.array(M.NORMAL[k],float).T);q=ss((z_-cj('d_arriba')-1.2)/.8)*ss((cj('correa_a')-z_-.1)/.8)*ss((x_-13)/3)*ss((62-x_)/4)*(p[:,1]>0);fre=(p[:,1]>0)&(np.abs(x_)<9)&(z_>40)&(z_<46)&(c[:,0]>.2);c=c*(1-q[:,None])+np.median(c[fre],0)*.86*q[:,None];nd=nd*(1-q[:,None])+n*q[:,None];nd/=np.maximum(np.linalg.norm(nd,axis=1,keepdims=True),1e-9)
    lin=np.maximum((1-ss((da-.00095)/.00055))*del_,.55*(1-ss((db-.00030)/.00045))*del_)[:,None]
    # el relieve, en el marco de la UV
    q=Q[I[m]];t=X[T[I[m]]];e1,e2=t[:,1]-t[:,0],t[:,2]-t[:,0];u1,u2=q[:,1]-q[:,0],q[:,2]-q[:,0];A=np.cross(e2,n);Bb=np.cross(n,e1);tx=A*u1[:,:1]+Bb*u2[:,:1];ty=A*u1[:,1:]+Bb*u2[:,1:];s=1/np.sqrt(np.maximum(np.maximum((tx*tx).sum(1),(ty*ty).sum(1)),1e-30))[:,None];fl=np.sign((np.cross(e1,e2)*n).sum(1))[:,None];v=np.c_[(nd*tx*s*fl).sum(1),(nd*ty*s*fl).sum(1),(nd*n).sum(1)];v[:,2]=np.maximum(v[:,2],.25);v/=np.linalg.norm(v,axis=1,keepdims=True)
    # tonos
    im=np.zeros((TAM,TAM,3));im[m]=c;Pi=np.zeros((TAM,TAM,3));Pi[m]=p;Me_=np.zeros((TAM,TAM));Me_[m]=me;oro,piel,tela,roja=[a&m for a in clase(im,Pi,Me_)];med=np.median(im[piel],0);print('piel media',med.round(3));o=aclara(im,.72,.85,.10);ro=np.clip(aclara(im,.80,.92,.02),0,1)
    ps=suave(piel,1.2)[...,None];pc=np.clip(im*(PIEL/med)**.9,0,.92);o=o*(1-ps)+pc*ps;rs=suave(roja,1.)[...,None];o=o*(1-rs)+ro*rs;w=suave(oro,1.)[...,None];L=lum(im)[...,None];o=o*(1-w)+np.clip(VIEJO*(L/.24)**.85,0,1)*w
    # el pelo, la barba, las cejas y el parche, negros; el sombrero, de cuero
    pelo=m&~oro&~piel&~roja;zz=Pi[...,2];pm=gaussian_filter(pelo.astype(float),5);cl_=gaussian_filter(im[...,0]*pelo,5)/np.maximum(pm,1e-3);cuero=pelo&((zz>.0545)|((zz>.0)&(cl_>.041)&((Pi[...,1]<-.002)|(np.abs(Pi[...,0])>.088)))|((np.abs(Pi[...,0])>.107)&(zz>-.013))|((Pi[...,1]<-.125)&(zz>-.006)));cu=suave(pelo&~cuero,1.)[...,None];ne=lum(im)[...,None];ne=(1.15*np.maximum(ne,1e-5)**.95)*np.array([1.10,1.,.98]);o=o*(1-cu)+np.clip(ne,.004,.11)*cu
    li=np.zeros((TAM,TAM,1));li[m]=lin;o=o*(1-li)+np.array([.022,.011,.009])*li
    rug=np.where(oro,.38,np.where(piel,.58,np.where(roja,.86,np.where(cuero,.62,.70))));rug=gaussian_filter(np.where(m,rug,.7),1.);orm=np.stack([np.ones_like(rug),rug,.70*suave(oro,1.)],-1)
    re=np.zeros((TAM,TAM,3));re[...,2]=1;re[m]=v;D=S+'/../texturas/';guarda(sangra(o,m),D+'cabeza.jpg',91);normal_img(sangra(re,m),D+'cabeza_relieve.jpg',90);lineal_a(sangra(orm,m)[::2,::2],D+'cabeza_orm.jpg',88);return med
CAM={'cierraL':'cierraR','cierraR':'cierraL','cejaL':'cejaR','cejaR':'cejaL','sonrieL':'sonrieR','sonrieR':'sonrieL','seriaL':'seriaR','seriaR':'seriaL'};M_=np.array([-1.,1,1])
NUCA=np.array([-.0225,.075,.028]);HACIA=np.array([0,.062,.062])      # dónde gira la cabeza, y desde ahí el medio de los ojos
QH=B['Head']['R']@np.array([[-1.,0,0],[0,0,1],[0,1,0]])              # la cara mira adonde mira su hueso, que en reposo va 16° hacia abajo: si se monta recta, el juego le levanta la nariz y le hunde el iris
def mundo(V):return (V*M_*K+HACIA)@QH.T+NUCA
def recta(V):return V*M_*K+HACIA+NUCA
def gestos(G):return {'G_'+n:G[CAM.get(n,n)]*M_*K@QH.T for n in NOM if CAM.get(n,n) in G}
def vuelta(F,U=None):return (F[:,::-1],None if U is None else U.reshape(len(F),-1,2)[:,::-1].reshape(-1,2))
def guarda_pz(n,V,F,W,U=None,**mas):Kn=[k for k in W if W[k].max()>1e-4];mas={k:v for k,v in mas.items() if not k.startswith('G_') or np.abs(v).max()>2e-5};d=dict(V=V,F=F,K=np.array(Kn),W=np.stack([W[k] for k in Kn],1),**mas);d.update({} if U is None else dict(U=U));np.savez_compressed(f'{S}/r/pz_{n}.npz',**d);print(n,len(V),'puntos',len(F),'caras')
def cabeza(k,U):
    X,F=k['X'],k['F'];uv=np.zeros((len(X),2));uv[F.ravel()]=U;V=[X];Fs=[F];Us=[U.reshape(-1,3,2)];Ms=[np.zeros(len(F),int)];G={n:[k['D'][n]] for n in NOM};n=len(X)
    for q,m in((k['canto'],0),(k['boca'],None)):
        V.append(q['V']);Fs.append(q['F']+n);Us.append(uv[q['de']][q['F']]);n+=len(q['V']);Ms.append(np.zeros(len(q['F']),int) if m==0 else (q['anillo'][q['F']].max(1)>1).astype(int))
        for g in NOM:G[g].append(q['G'][g])
    from web_risa import lazos
    for l in lazos(F):                                 # la punta de la barba y dos rizos están abiertos: se cierran
        if len(l)>=60:continue
        j=np.r_[l[1:],l[0]];V.append(X[l].mean(0,keepdims=True));Fs.append(np.c_[j,l,np.full(len(l),n)]);Us.append(uv[l][:,None]+np.array([[0,0],[2e-4,0],[0,2e-4]]));Ms.append(np.zeros(len(l),int));n+=1
        for g in NOM:G[g].append(k['D'][g][l].mean(0,keepdims=True))
    V,F,U,Ma=np.concatenate(V),np.concatenate(Fs),np.concatenate(Us),np.concatenate(Ms);G={g:np.concatenate(d) for g,d in G.items()};q=ss((-.075-V[:,2])/.10)*ss((-.03-V[:,1])/.03);F,U=vuelta(F,U.reshape(-1,2));h=np.maximum(.50*q,.45*ss((-.035-V[:,2])/.05)*ss((.012-V[:,1])/.03))[:,None]      # los rizos cuelgan: no se inclinan tanto como la cabeza
    guarda_pz('Cabeza',mundo(V)*(1-h)+recta(V)*h,F,{'Head':1-.50*q,'Neck':.22*q,'Spine2':.28*q},U,M=Ma,**gestos(G))
def ojo():
    r=R*K;c=mundo(CE[None])[0];iris=.0083;Hz=B['Head']['R'];th=np.linspace(0,np.radians(112),21);ph=np.linspace(0,2*np.pi,41);s,co=np.sin(th)[:,None],np.cos(th)[:,None];ab=1+.016*np.exp(-(np.degrees(th)/20)**4)[:,None];P=np.stack([r*ab*s*np.cos(ph)[None],r*ab*s*np.sin(ph)[None],np.repeat(r*ab*co,len(ph),1)],-1);H,N_=P.shape[:2];a=(np.arange(H-1)[:,None]*N_+np.arange(N_-1)[None]).ravel();F=np.c_[a,a+N_,a+N_+1,a+1];esc=.46/(iris/r)*.5;U=np.clip(np.stack([.5+P[...,0]/r*esc,.5+P[...,1]/r*esc],-1).reshape(-1,2),.01,.99);V=P.reshape(-1,3)@Hz.T
    if (V[F].mean(1)*np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])).sum()<0:F=F[:,::-1]
    G={'G_'+n:np.zeros_like(V) for n in NOM};G['G_cierraL']=-V/r*.0030;G['G_guina']=-V/r*.0010;guarda_pz('Ojos',V+c,F,{'LeftEye':np.ones(len(V))},U[F].reshape(-1,2),**G);return c      # al cerrarse el párpado, el globo se hunde un pelo: así no asoma a medio camino
def dientes(dt):
    V,F,G,n,U=[],[],{g:[] for g in NOM},0,[]
    for p in(dt['arriba'],dt['abajo']):
        V.append(p['V']);U.append(p['U'][p['F']]);F.append(p['F']+n);n+=len(p['V']);[G[g].append(p['G'][g]) for g in NOM]
    V,F=np.concatenate(V),np.concatenate(F);dibujo(S+'/../texturas/diente.jpg');F,U=vuelta(F,np.concatenate(U).reshape(-1,2));guarda_pz('Dientes',mundo(V),F,{'Head':np.ones(len(V))},U,**gestos({g:np.concatenate(d) for g,d in G.items()}));p=dt['lengua'];guarda_pz('Lengua',mundo(p['V']),vuelta(p['F'])[0],{'Head':np.ones(len(p['V']))},**gestos(p['G']))
if __name__=='__main__':
    k=pickle.load(open(S+'/r/web_gestos.pkl','rb'));z=np.load(S+'/r/uv_wcabeza.npz');X,F,U=k['X'],k['F'],z['U'];assert len(F)==len(z['F'])
    if 'solo' not in sys.argv:json.dump(pinta(X,F,U,k).tolist(),open(S+'/r/piel_med.json','w'))
    from web_ver import encaje
    cabeza(k,U);ojo();dientes(encaje(k))
    li=mundo(X[np.r_[k['arr'],k['aba']]]);json.dump([E0[0],float(np.percentile(li[:,1],85)),float(li[:,2].mean())],open(S+'/r/boca.json','w'));json.dump(dict(Neck=[E0[0],.0425,-.0934],Head=NUCA.tolist(),RightEye=mundo(CE*[-1,1,1]).tolist(),LeftEye=mundo(CE).tolist()),open(S+'/r/cabeza_sitio.json','w'))
