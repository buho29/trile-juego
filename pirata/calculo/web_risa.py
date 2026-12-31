# Cabeza de la web, 4: la risa. Lleva la cabeza que sonríe (ya aligerada) a la forma del busto que ríe; la diferencia es el gesto. -> r/risa_web.npz
import numpy as np,json
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator
from cine import S
from hornea_np import normales3
from ajusta import aristas,laplaciana,tps
import scipy.sparse as sp,scipy.sparse.linalg as sl
from web_cabeza import ESC,OJO,carga,media
from web_corta import met
ss=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
W=.36;foto=lambda p:np.array(met(-(p[0]-500)/1000*W,.02-(p[1]-500)/1000*W));zoom=lambda p:np.array(met(-(p[0]-500)/1000*.2,-.045-(p[1]-500)/1000*.2))
# lo mismo en las dos caras, sobre las fotos con cuadrícula (rg_sonrisa0 y rg_risa0)
PARES=[((495,735),(503,985)),((497,603),(503,580)),((437,648),(417,620)),((555,648),(578,620)),((225,570),(205,548)),((772,570),(795,548)),((267,531),(267,510)),((733,531),(733,508)),((170,700),(167,741)),((828,697),(830,720)),((263,613),(237,600)),((736,613),(765,600)),((267,720),(250,790)),((727,720),(748,790)),((320,787),(290,930)),((680,790),(708,930)),((495,716),(497,977)),((372,490),(372,477)),((627,490),(628,477)),((500,566),(500,548)),((500,470),(500,452))]
ARR=[(62,335),(100,341),(150,352),(220,372),(300,388),(400,398),(450,407),(500,411),(550,409),(600,402),(650,393),(720,383),(800,365),(870,345),(925,330)]
ABA=[(62,335),(75,420),(100,500),(140,590),(185,690),(230,770),(280,840),(330,920),(380,945),(420,962),(500,972),(560,967),(610,950),(660,925),(700,890),(760,815),(810,725),(850,650),(890,560),(915,450),(925,330)]
def curva(P,t):P=np.array([zoom(p) for p in P]);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];s/=s[-1];return np.c_[PchipInterpolator(s,P[:,0])(t),PchipInterpolator(s,P[:,1])(t)]
def delante(P,N,q,r=.0014,cos=.05):                     # el punto de la superficie que se ve ahí de frente
    k=np.flatnonzero((N[:,1]>cos)&(P[:,1]>-.03));T=cKDTree(P[k][:,[0,2]]);o=[]
    for a in q:
        i=T.query_ball_point(a,r) or [T.query(a)[1]];i=k[i];o.append(P[i[P[i,1].argmax()]])
    return np.array(o)
def prepara():
    z=np.load(S+'/r/wl_sonrisa.npz');X,F=z['V'],z['F'];d=np.load(S+'/r/wk_sonrisa.npz');T=cKDTree(d['V']);co=media(d['F'],len(d['V']),3,d['C'])
    ln=d['linea'];L_=lazos(F);boca=min(L_,key=lambda l:cKDTree(ln).query(X[l][:,[0,2]])[0].mean()+9*(X[l,1].min()<0));arr,aba=cadenas(X,F,boca);return X,F,co[T.query(X)[1]],ln,arr,aba
def lazos(F):                                         # bordes abiertos de la malla, cada uno en orden
    e=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]];c=np.sort(e,1);cod=c[:,0]*(F.max()+1)+c[:,1];_,ix,n=np.unique(cod,return_index=True,return_counts=True);sig={};[sig.setdefault(int(a),[]).append(int(b)) for a,b in e[ix[n==1]]];o=[]
    while sig:
        a=next(iter(sig));l=[a];b=sig[a].pop()
        if not sig[a]:del sig[a]
        while b!=a and b in sig:
            l.append(b);q=sig[b].pop()
            if not sig[b]:del sig[b]
            b=q
        o.append(np.array(l))
    return sorted(o,key=len,reverse=True)
def cadenas(X,F,l):                                   # parte un borde por sus dos esquinas: la fila de arriba y la de abajo, las dos de menos a más x, con las esquinas en ambas
    i,j=X[l,0].argmin(),X[l,0].argmax();r=np.roll(l,-i);j=(j-i)%len(l);p,q=r[:j+1],np.r_[r[j:],r[:1]][::-1];zm=lambda c:np.interp(np.linspace(-1,1,9)[1:-1]*.8,np.linspace(-1,1,len(c)),X[c,2]).mean()
    # la de arriba es la que tiene su piel por encima
    def lado(c):s=set(c[1:-1].tolist());f=F[np.array([len(s&set(t))==2 for t in F.tolist()])];return (X[f].mean(1)[:,2]-X[f][:,:,2].min(1)).mean() if len(f) else 0,f
    def piel(c):_,f=lado(c);m=np.isin(f,c);return np.mean([X[t[~k],2].mean()-X[t[k],2].mean() for t,k in zip(f,m) if k.sum()==2])
    return (p,q) if piel(p)>piel(q) else (q,p)
if __name__=='__main__':
    X,F,col,ln,arr,aba=prepara();esq=np.array([arr[0],arr[-1]]);arr,aba=arr[1:-1],aba[1:-1];N=normales3(X,F);print('filo de arriba',len(arr),'de abajo',len(aba),'esquinas',(X[esq]*1000).round(1).tolist())
    P,Fr,Cr,_=carga('risa');Nr=normales3(P,Fr);Ar=media(Fr,len(P),3,Cr)
    # dentro de la boca no se busca
    t=np.linspace(0,1,200);a,b=curva(ARR,t),curva(ABA,t);from colores import dentro_de;din=dentro_de([tuple(q) for q in np.r_[a,b[::-1]]],P[:,0],P[:,2])&(P[:,1]>-.04);vale=~din&(P[:,1]>-.09)&(P[:,2]<.06)
    x0,x1=ln[0,0],ln[-1,0];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ln,axis=0),axis=1))];s/=s[-1];par=lambda i:np.interp(X[i,0],ln[:,0],s)      # ln va de menos a más x: del lado izquierdo de él al derecho
    haz=lambda C,i:curva(C[::-1],par(i))
    sup=P[vale];Ns=Nr[vale];piel_r=Ar[vale][:,0]>.10
    I=[];D=[]
    for i,C,mm in((arr,ARR,1),(aba,ABA,-1)):
        q=haz(C,i);n=np.gradient(np.zeros(1)) if False else None;d=delante(sup,Ns,q+[0,.0006*mm],r=.0012,cos=-.3);d[:,[0,2]]=q;I+=i.tolist();D+=d.tolist()
    for i in esq:q=haz(ARR,[i]);d=delante(sup,Ns,q,r=.0022,cos=-.3);d[:,[0,2]]=q;I.append(i);D+=d.tolist()
    kn=np.flatnonzero(N[:,1]>.0);TX=cKDTree(X[kn][:,[0,2]])
    for p,q in PARES:
        a_=foto(p);i=kn[TX.query(a_,k=6)[1]];i=i[X[i,1].argmax()];d=delante(sup,Ns,[foto(q)])[0];I.append(int(i));D.append((d+(X[i]-np.r_[a_[0],X[i,1],a_[1]])*[1,0,1]).tolist())
    for (xa,za),(xb,zb) in [((.0127,-.0855),(.0112,-.144)),((-.0134,-.0855),(-.0168,-.144)),((.0244,-.0920),(.0200,-.146)),((-.0234,-.0920),(-.0260,-.146))]:
        i=kn[TX.query([xa,za],k=6)[1]];i=i[X[i,1].argmax()];d=delante(sup,Ns,[(xb,zb)])[0];I.append(int(i));D.append((d+(X[i]-[xa,X[i,1],za])).tolist())
    tip=lambda P_:P_[(abs(P_[:,0])<.02)&(P_[:,1]>.02)][np.argmin(P_[(abs(P_[:,0])<.02)&(P_[:,1]>.02)][:,2])]
    ca=np.flatnonzero((np.abs(X[:,0])<.02)&(X[:,1]>.02));i=ca[X[ca,2].argmin()];Ps=P[(Ar[:,0]<.07)&vale&(P[:,2]>-.24)];d=tip(Ps[(Ps[:,1]>.015)]);print('punta de la barba',X[i].round(4),'->',d.round(4));I.append(int(i));D.append(d.tolist())
    I,D=np.array(I),np.array(D)
    # lo que no se mueve: del ojo para arriba, orejas, pelo y sombrero
    wz=ss((.004-X[:,2])/.030);wy=ss((X[:,1]+.060)/.045);ce=np.array([OJO[0],0,0])*ESC;quieto=(wz*wy<.02);print('se mueven',int((~quieto).sum()),'puntos')
    fi=np.flatnonzero(quieto);an=np.r_[I[::1],fi[::max(1,len(fi)//700)]];Dq=np.r_[D,X[fi[::max(1,len(fi)//700)]]];u_,j=np.unique(an,return_index=True);Y=tps(X[u_],Dq[j],X,2e-4);Y[quieto]=X[quieto]
    L=laplaciana(len(X),aristas(F));LL=(L.T@L).tocsr();n=len(X);piel=col[:,0]>.10;TT=[cKDTree(sup[piel_r]),cKDTree(sup[~piel_r])];Q_=[sup[piel_r],sup[~piel_r]];Nq=[Ns[piel_r],Ns[~piel_r]];wm=np.zeros(n);wm[I[:len(arr)+len(aba)+len(esq)]]=60.;wm[I[len(arr)+len(aba)+len(esq):]]=4.;dm=np.zeros((n,3));dm[I]=D-X[I]
    base=X.copy();bl=np.zeros((n,3))
    # se parte de la forma de las referencias, y se afina pegándola a la superficie; se conserva el detalle de la diferencia (suave)
    for rig,mx,ws in[(30.,.012,.5),(12.,.010,1.),(6.,.008,1.),(4.,.006,1.)]:
        Ny=normales3(Y,F);w=np.zeros(n);Q=np.zeros((n,3));M=np.zeros((n,3))
        for k,g in((0,piel),(1,~piel)):
            i=np.flatnonzero(g&~quieto);dd,j=TT[k].query(Y[i]);q,nq=Q_[k][j],Nq[k][j];ok=(dd<mx)&((nq*Ny[i]).sum(1)>.35);w[i[ok]]=ws*(1-(dd[ok]/mx)**2);Q[i]=q;M[i]=nq
        w*=wz*wy;A=np.einsum('n,ni,nj->nij',w,M,M)+np.einsum('n,ij->nij',w*.06+wm+np.where(quieto,1e4,0)+1e-6+(1-wz*wy)**2*3,np.eye(3));r=np.repeat(np.arange(3*n).reshape(n,3)[:,:,None],3,2).ravel();cc=np.repeat(np.arange(3*n).reshape(n,3)[:,None,:],3,1).ravel();G=sp.kron(LL*rig,sp.identity(3),format='csr')+sp.coo_matrix((A.ravel(),(r,cc)),(3*n,3*n)).tocsr()
        rhs=np.einsum('n,ni,nj,nj->ni',w,M,M,Q-base)+(w*.06)[:,None]*(Q-base)+wm[:,None]*dm;U=sl.splu(G.tocsc()).solve(rhs.ravel()).reshape(n,3);Y=base+U;print(f'rigidez {rig:5.1f} pegados {int((w>0).sum())} a {np.average(np.linalg.norm(Q-Y,axis=1),weights=w)*1000:.2f} mm; filo de la boca a {np.linalg.norm(Y[I]-D,axis=1)[:len(arr)+len(aba)].mean()*1000:.2f} mm; mayor movimiento {np.linalg.norm(U,axis=1).max()*1000:.0f} mm')
    np.savez(S+'/r/risa_web.npz',D=Y-X,arr=arr,aba=aba,esq=esq);np.savez(S+'/r/_ri.npz',V=Y,F=F,C=col);np.savez(S+'/r/_ri0.npz',V=X,F=F,C=col);np.savez(S+'/r/_rb.npz',V=P,F=Fr,C=Cr)
    v=[('frente',[0,1.5,-.05],[0,0,-.05],.28),('medio',[.9,1.1,.1],[0,0,-.05],.30),('lado',[1.5,.1,-.05],[0,0,-.05],.30)];json.dump(dict(sal='ri',ancho=700,alto=700,muestras=5,escala=.45,centro=[0,0,0],mallas=[dict(npz=S+f'/r/_{k}.npz',nombre=k,C='C',rug=.8) for k in('rb','ri')],vistas=[dict(cam=a,mira=b,orto=o,nombre=t+' '+k,ver=[k]) for k in('rb','ri') for t,a,b,o in v]),open(S+'/r/ri_t.json','w'))
