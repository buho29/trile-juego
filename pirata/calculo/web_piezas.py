# Cabeza de la web, 6: textura de la cabeza (color, relieve y brillo), copiada píxel a píxel de la original, y todas sus piezas, ya giradas a su lado y puestas en su sitio. -> r/pz_*.npz
import numpy as np,pickle,json,sys
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from scipy.spatial.transform import Rotation as Rot
from cine import S,B
from hornea_np import sangra,normal_img,normales3
from uvtools import tris,raster,por_pixel,guarda
from colores import aclara,lum,PIEL,lineal_a
from web_cabeza import ESC,OJO,RO,E0,metros,media
from web_gestos import CE,R,NOM,ss
from web_corta import ojo_borde
from web_prep import textura,toma,lee
from detalle import Fuente,normales_punto
from viste import tangente,puntos,ORO_CLARO
import marcas as M
from dientes import dibujo
K=1.07                                               # un poco más grande que en el modelo: la cabeza grande le sienta bien
TAM=2048
def fuente():                                        # el busto denso: su superficie, la UV de cada esquina, y el color a grandes rasgos de cada punto
    z=np.load(S+'/r/obj_wsonrisa.npz');V=metros(z['V']);F=z['F'];return Fuente(V,F),lee('sonrisa')['U'],media(F,len(V),12,z['C'].astype(float))
def clase(c,P,me):                                    # oro, piel, tela, roja; por color y por sitio
    r,g,b=np.moveaxis(c,-1,0);Rr=np.maximum(r,1e-5);G,B_=g/Rr,b/Rr;x,y,z=np.moveaxis(P,-1,0);cara=(z<.0545)&(y>-.105)&(np.abs(x)<.118);roja=(r>.05)&(G<.20)&(z>.010)&(z<.085);oro=(me>.40)&(r>.10)&(G>.36)&(B_<.50)&(z>.018)&~roja&((z>.056)|(np.abs(x)>.10)|(y<-.10));piel=cara&~roja&~oro&(r>.085)&(G<.80);return oro,piel,np.zeros_like(oro),roja
def cuero_o_pelo(X,F,col):                              # qué caras de lo oscuro son del sombrero: crecen desde la copa y se paran en el pliegue con el pelo
    from cartas import vecinas
    from scipy.sparse.csgraph import breadth_first_order,maximum_flow,connected_components
    import scipy.sparse as sp
    c=X[F].mean(1);n=np.cross(X[F[:,1]]-X[F[:,0]],X[F[:,2]]-X[F[:,0]]);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-15;a,b,e=vecinas(F);d=c[b]-c[a];d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-12;hondo=np.maximum((d*n[a]).sum(1),0);la=np.linalg.norm(X[e[:,0]]-X[e[:,1]],axis=1);w=la/la.mean()*np.exp(-(hondo/.25)**2)+.02;C=col[F].mean(1);r=np.maximum(C[:,0],1e-5);m=len(F)
    z=c[:,2];ax=np.abs(c[:,0]);piel=(z<.056)&(ax<.120)&(c[:,1]>-.100)&(r>.20)&(C[:,1]/r>.16)&(C[:,1]/r<.62);cara=((z<.054)&(ax<.090)&(c[:,1]>.0))|piel;ala=(n[:,2]<-.40)&(z>-.060)&((c[:,1]<-.050)|(ax>.100));u=ss((z-.030)/.030)*3-1.4+np.clip((C[:,0]-.045)/.02,-1.2,1.5);u=np.where(ala,2.5,u);u=np.where((ax>.135)&(z>-.02),6,u);u=np.where((c[:,1]<-.215)&(z>-.045),6,u);u=np.where((z<-.065)|((z<.0)&~ala&(ax<.135)&(c[:,1]>-.215)),-3,u);u=np.where((C[:,1]/r<.22)&(r>.05),.5,u);u=np.where(z>.075,6,np.where(cara,-6,u));E=1000;q=lambda v:(np.clip(v,0,60)*E).astype(np.int32);i=np.arange(m);W=q(w*1.6);A=sp.csr_matrix((np.r_[W,W,q(u),q(-u)],(np.r_[a,b,np.full(m,m),i],np.r_[b,a,i,np.full(m,m+1)])),(m+2,)*2,dtype=np.int32);R=A-maximum_flow(A,m,m+1).flow;R.data=np.maximum(R.data,0);R.eliminate_zeros();o=np.zeros(m+2,bool);o[breadth_first_order(R,m,return_predecessors=False)]=True;o=o[:m];k=o[a]&o[b];_,z=connected_components(sp.coo_matrix((np.ones(k.sum()),(a[k],b[k])),(m,m)),False);return o&(z==np.bincount(z[o]).argmax())
def tono(im,m,P,me,cuero,med,s=1.):                     # de los colores del modelo a los del juego, que tiene menos luz: piel, pañuelo, cuero, pelo y oro (el oro y el cuero, como en la ropa: viste.py)
    suave=lambda q,r:np.where(m,gaussian_filter(q*1.*m,r)/np.maximum(gaussian_filter(m*1.,r),.05),0)      # sin contar lo de fuera de cada zona: si no, por las costuras asomaba una raya
    r,g,b=np.moveaxis(im,-1,0);R=np.maximum(r,1e-5);_,piel,_,roja=[a&m for a in clase(im,P,me)];roja&=~((g/R>.16)&cuero);piel&=~cuero;metal=ss((me-.30)/.30)*(cuero&~roja&(g/R>.33)&(r>.06));metal=suave(metal,1.*s);ro=np.clip(aclara(im,.80,.92,.02),0,1);o=aclara(im,.72,.85,.10)
    ps=suave(piel,1.2*s)[...,None];pc=np.clip(im*(PIEL/med)**.9,0,.92);o=o*(1-ps)+pc*ps;rs=suave(roja,1.*s)[...,None];o=o*(1-rs)+ro*rs;w=metal[...,None];o=o*(1-w)+np.clip(im*ORO_CLARO,0,1)*w;pelo=m&~piel&~roja&~cuero;cu=suave(pelo,1.*s)[...,None];L=lum(im)[...,None];h=np.clip(im/np.maximum(L,1e-4),.5,2.)**.85;h/=np.maximum(lum(h)[...,None],1e-4);o=o*(1-cu)+np.clip(1.10*np.minimum(np.maximum(L,1e-5),.045)**.96*h,.003,.09)*cu
    rug=np.where(piel,.58,np.where(roja,.86,np.where(pelo,.70,.62)))*(1-metal)+metal*.38;return o,gaussian_filter(np.where(m,rug,.7),1.*s),.85*metal
def pinta(X,F,U,k):
    m,I,Q,p,n=puntos(X,F,U,TAM);T,Q2=F,Q;J,Ba=raster(Q[::-1],TAM);p2=por_pixel(X,F[::-1],J,Ba)[m];pi_=np.linalg.norm(p-p2,axis=1)>.0025;print('textura solapada: %d píxeles, %d de ellos en la cara'%(pi_.sum(),(pi_&(p[:,1]>0)&(p[:,2]<.045)&(n[:,1]>.1)).sum()))
    fu,Uo,A=fuente()
    # el globo del ojo del busto no vale: su color no es de la piel
    a,b=ojo_borde();cur=np.r_[a,b[::-1]];from colores import dentro_de;cc=fu.V[fu.F].mean(1);cz=np.linalg.norm(cc-CE,axis=1)<R+.0045;ojo=np.zeros(len(cc),bool);ojo[cz]=dentro_de([tuple(q) for q in cur],cc[cz,0],cc[cz,2])|(np.linalg.norm(cc[cz]-CE,axis=1)<R+.0004);Fo=fu.F[~ojo];Uo=Uo[~ojo];fu=Fuente(fu.V,Fo,fu.N);j,w,d=fu.busca(p,n);uv=(Uo[j]*w[...,None]).sum(1);c=toma(textura('sonrisa'),uv).astype(float);me=toma(textura('sonrisa',1),uv)[:,2];nd=fu.normal(j,w);med_=(A[Fo[j]]*w[...,None]).sum(1);print('píxeles %d; distancia al modelo: media %.2f mm, el 99 %% a menos de %.1f'%(len(p),d.mean()*1000,np.quantile(d,.99)*1000));mota=(med_[:,0]<.050)&(lum(c)>.075)&(p[:,2]<.05);c[mota]=med_[mota]*.8;mota=(med_[:,0]<.085)&(lum(c)>2.*lum(med_))&(p[:,2]>.0)&(p[:,2]<.052)&(p[:,1]>.02);c[mota]=med_[mota]      # motas claras de la barba, del pelo y de la correa del parche
    # alrededor del ojo: piel limpia, y una línea oscura en el filo
    da=cKDTree(X[k['oarr']]).query(p)[0];db=cKDTree(X[k['oaba']]).query(p)[0];de=np.minimum(da,db);del_=(p[:,1]>0)&(np.linalg.norm(p-CE,axis=1)<.045);an=del_&(de>.0050)&(de<.0095)&(c[:,0]>.12);Tz=cKDTree(p[an]);co=c[an];z_=np.flatnonzero(del_&(de<.0062));dd,jj=Tz.query(p[z_],k=min(400,len(co)));ww=np.exp(-(dd-dd[:,:1])/.0025);ww/=ww.sum(1,keepdims=True);limpia=(co[jj]*ww[...,None]).sum(1);limpia=.55*limpia+.45*np.median(co,0)*lum(limpia)[:,None]/lum(np.median(co,0));q=(1-ss((de[z_]-.0036)/.0026))[:,None];c[z_]=c[z_]*(1-q)+limpia*q;nq=(1-ss((de[z_]-.0030)/.0030))[:,None];nd[z_]=nd[z_]*(1-nq)+n[z_]*nq;nd/=np.maximum(np.linalg.norm(nd,axis=1,keepdims=True),1e-9)
    # entre la ceja y la correa el busto trae pelos sueltos, y al fruncir se estiran: piel limpia
    x_,z_=p[:,0]*1000,p[:,2]*1000;cj=lambda k:np.interp(x_,*np.array(M.NORMAL[k],float).T);q=ss((z_-cj('d_arriba')-1.2)/.8)*ss((cj('correa_a')-z_-.1)/.8)*ss((x_-13)/3)*ss((62-x_)/4)*(p[:,1]>0);fre=(p[:,1]>0)&(np.abs(x_)<9)&(z_>40)&(z_<46)&(c[:,0]>.2);c=c*(1-q[:,None])+np.median(c[fre],0)*.86*q[:,None];nd=nd*(1-q[:,None])+n*q[:,None];nd/=np.maximum(np.linalg.norm(nd,axis=1,keepdims=True),1e-9)
    lin=np.maximum((1-ss((da-.00095)/.00055))*del_,.55*(1-ss((db-.00030)/.00045))*del_)[:,None];v=tangente(nd,n,X,F,Q,I)
    # tonos
    im=np.zeros((TAM,TAM,3));im[m]=c;Pi=np.zeros((TAM,TAM,3));Pi[m]=p;Me_=np.zeros((TAM,TAM));Me_[m]=me;piel=clase(im,Pi,Me_)[1]&m;med=np.median(im[piel],0);print('piel media',med.round(3));cu=np.zeros((TAM,TAM),bool);cu[m]=cuero_o_pelo(X,F,k['col'])[I];o,rug,met=tono(im,m,Pi,Me_,cu,med,TAM/2048)
    li=np.zeros((TAM,TAM,1));li[m]=lin;o=o*(1-li)+np.array([.022,.011,.009])*li;orm=np.stack([np.ones_like(rug),rug,met],-1)
    re=np.zeros((TAM,TAM,3));re[...,2]=1;re[m]=v;D=S+'/../texturas/';guarda(sangra(o,m),D+'cabeza.jpg',91);normal_img(sangra(re,m),D+'cabeza_relieve.jpg',90);lineal_a(sangra(orm,m)[::2,::2],D+'cabeza_orm.jpg',88);return med
CAM={'cierraL':'cierraR','cierraR':'cierraL','cejaL':'cejaR','cejaR':'cejaL','sonrieL':'sonrieR','sonrieR':'sonrieL','seriaL':'seriaR','seriaR':'seriaL'};M_=np.array([-1.,1,1])
HACIA=np.array([0,.062,.062])                        # desde donde gira la cabeza, el medio de los ojos
EJE=np.array([-.0203,.061,.042])                      # dónde queda ese punto con la cabeza recta sobre el pecho, como la esculpió el busto; y dónde se dobla el cuello
BASE=np.array([E0[0],.0425,-.0934]);PARTE=.4          # el cuello pone 0,4 de lo que se agacha la cabeza (vida.js)
QH=B['Head']['R']@np.array([[-1.,0,0],[0,0,1],[0,1,0]])              # la cara mira adonde mira su hueso, que en reposo va 16° hacia abajo: si se monta recta, el juego le levanta la nariz y le hunde el iris
GN=Rot.from_rotvec(PARTE*Rot.from_matrix(QH.T).as_rotvec()).as_matrix();NUCA=BASE+GN.T@(EJE-BASE)      # lo que ha girado el cuello cuando la cabeza está recta, y dónde queda la nuca en reposo
RECTA={'Neck':(GN,BASE-GN@BASE),'Head':(QH.T,EJE-QH.T@NUCA)}          # de la postura de reposo a la de la cabeza recta: giro y traslado de cada hueso
def de_pie(V):return V*M_*K+HACIA+EJE
def mundo(V):return (V*M_*K+HACIA)@QH.T+NUCA
def reposo(V,W,G=None):                               # lo contrario de lo que hará el juego: dónde va cada punto en reposo para que, con la cabeza recta, quede en V. W: pesos por hueso
    n=len(V);A=np.zeros((n,3,3));t=np.zeros((n,3));s=np.zeros(n)
    for k,w in W.items():R,d=RECTA.get(k,(np.eye(3),np.zeros(3)));A+=w[:,None,None]*R;t+=w[:,None]*d;s+=w
    A/=s[:,None,None];t/=s[:,None];I=np.linalg.inv(A);q=lambda x:np.einsum('nij,nj->ni',I,x);return q(V-t),{g:q(d) for g,d in (G or {}).items()}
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
    V,F,U,Ma=np.concatenate(V),np.concatenate(Fs),np.concatenate(Us),np.concatenate(Ms);G={g:np.concatenate(d) for g,d in G.items()};F,U=vuelta(F,U.reshape(-1,2));np.savez_compressed(S+'/r/cabeza_recta.npz',V=de_pie(V),F=F,U=U,M=Ma,n=len(X),**{'G_'+g:G[CAM.get(g,g)]*M_*K for g in NOM if CAM.get(g,g) in G})      # de pie y sin pesos: los pone cuello.py, que la une a lo de abajo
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
    li=mundo(X[np.r_[k['arr'],k['aba']]]);json.dump([E0[0],float(np.percentile(li[:,1],85)),float(li[:,2].mean())],open(S+'/r/boca.json','w'));json.dump(dict(Neck=BASE.tolist(),Head=NUCA.tolist(),RightEye=mundo(CE*[-1,1,1]).tolist(),LeftEye=mundo(CE).tolist()),open(S+'/r/cabeza_sitio.json','w'))
