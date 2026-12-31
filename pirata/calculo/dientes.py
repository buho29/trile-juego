# Dentadura de dibujo: dos filas de dientes lisos sobre un arco, hechas a medida. Con cada gesto se ponen detrás de los labios que les tocan; los de abajo solo se ven en la risa, con rabia y con asombro
import numpy as np
from scipy.interpolate import PchipInterpolator
ARCO=dict(arriba=[(0,45.5),(10,44.2),(20,39.6),(28,31.5),(34,21),(38,9),(40,-6)],abajo=[(0,43),(9,41.2),(18,35.5),(25.5,26),(30.5,14),(33.5,2),(35,-12)])      # la cara de delante, en mm: a cada lado y hacia delante
ANCHO=dict(arriba=[11.2,9.0,8.6,8.4,8.6,9.0],abajo=[8.4,8.2,8.2,8.2,8.6,9.0]);LARGO=dict(arriba=[1.,.95,.98,.95,.92,.9],abajo=[1.,1.,1.02,.99,.97,.96])              # de cada diente, del centro hacia atrás
CUERPO=dict(arriba=17.,abajo=15.);GRUESO=5.2
FILO=lambda x:-68+9*(np.asarray(x)/40)**2;BAJOS=lambda x:-76.5+4*(np.asarray(x)/34)**2      # la altura del filo de cada fila, con la boca cerrada
def arco(cual):P=np.array(ARCO[cual],float);P=np.r_[P[:0:-1]*[-1,1],P];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];s-=s[-1]/2;fx,fy=PchipInterpolator(s,P[:,0]),PchipInterpolator(s,P[:,1]);return lambda t:np.c_[fx(t),fy(t)],lambda t:(lambda v:v/np.linalg.norm(v,axis=1,keepdims=True))(np.c_[fx(t,1),fy(t,1)])
def pastilla(ancho,alto,grueso,nu=16,nv=9):             # un diente: una caja con las esquinas redondas
    a=np.linspace(0,2*np.pi,nu,endpoint=False);b=np.linspace(-np.pi/2,np.pi/2,nv);pot=lambda x,e:np.sign(x)*np.abs(x)**e;ca,sa=pot(np.cos(a),2/5.5),pot(np.sin(a),2/2.6);cb,sb=pot(np.cos(b),2/6.),pot(np.sin(b),2/4.5);V=np.stack([cb[:,None]*ca[None]*ancho/2,cb[:,None]*sa[None]*grueso/2,np.repeat(sb[:,None],nu,1)*alto/2],-1)[1:-1].reshape(-1,3);m=nv-2;V=np.r_[V,[[0,0,-alto/2],[0,0,alto/2]]];F=[]
    for j in range(nu):
        k=(j+1)%nu;F+=[[len(V)-2,k,j],[len(V)-1,(m-1)*nu+j,(m-1)*nu+k]]
        for i in range(m-1):F+=[[i*nu+j,i*nu+k,(i+1)*nu+k],[i*nu+j,(i+1)*nu+k,(i+1)*nu+j]]
    return V,np.array(F)
def fila(cual,filo):                                 # puntos, caras, y dónde cae cada punto en el dibujo de un diente (de lado a lado, y del filo a la encía)
    c,t=arco(cual);d=1 if cual=='arriba' else -1;V,F,U,n=[],[],[],0
    for lado in(1,-1):
        s=0.
        for an,la in zip(ANCHO[cual],LARGO[cual]):
            m=np.array([(s+an/2)*lado]);s+=an;p,q=pastilla(an*1.05,CUERPO[cual],GRUESO);u=m+p[:,0];T=t(u);x=c(u)+np.c_[-T[:,1],T[:,0]]*(p[:,1:2]-GRUESO/2);V.append(np.c_[x,float(filo(c(m)[0,0]))+d*((1-la)*8+CUERPO[cual]/2)+p[:,2]]);U.append(np.c_[p[:,0]/(an*1.05)+.5,.5+d*p[:,2]/CUERPO[cual]]);F.append(q+n);n+=len(p)
    V,F=np.concatenate(V),np.concatenate(F);k=len(p);ce=V.reshape(-1,k,3).mean(1)[F[:,0]//k];nn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);F=np.where((((V[F].mean(1)-ce)*nn).sum(1)<0)[:,None],F[:,::-1],F);return V/1000,F,np.concatenate(U)
def dibujo(sal,tam=128):                             # un diente: blanco, más oscuro en las juntas y algo tostado hacia la encía. También da la luz propia: a la sombra del bigote se quedaban grises
    from uvtools import guarda
    u,v=np.meshgrid((np.arange(tam)+.5)/tam,1-(np.arange(tam)+.5)/tam);ss=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1));j=ss((.5-np.abs(u-.5)-.015)/.075)*(.55+.45*ss((v-.0)/.10));en=ss((v-.55)/.45)[...,None];c=np.array([.95,.925,.87])*(1-en)+np.array([.86,.76,.62])*en;guarda(c*(.34+.66*j[...,None])*np.array([1,1,1]),sal,92)
def denta(k,lengua,gira):
    """Las dos filas y la lengua, cada una con lo que se mueve en cada gesto. lengua: la del busto que ríe, con la boca cerrada, y sus gestos «rie» y «abre»"""
    X,D=k['X']*1000,{n:d*1000 for n,d in k['D'].items()};a,fa,ua=fila('arriba',FILO);b,fb,ub=fila('abajo',BAJOS);o=dict(arriba=dict(V=a,F=fa,U=ua,G={}),abajo=dict(V=b,F=fb,U=ub,G={}),lengua=dict(V=lengua['V'],F=lengua['F'],G={g:v for g,v in lengua['G'].items() if g in('rie','abre')}));xa,xb=np.abs(a[:,0])*1000,np.abs(b[:,0])*1000
    def labio(n,l):                                    # el filo de un labio en ese gesto: a cada lado del medio, su altura y lo que sale
        P=X[l]+D[n][l];h=[P[(P[:,0]*s>=-1)] for s in(1,-1)];x=np.linspace(0,min(q[:,0].max() if i==0 else -q[:,0].min() for i,q in enumerate(h))-1,25);r=[]
        for q in h:i=np.argsort(np.abs(q[:,0]));r.append(np.stack([np.interp(x,np.abs(q[i,0]),q[i,c]) for c in(2,1)],1))
        r=np.mean(r,0);return lambda t:np.interp(t,x,r[:,0]),lambda t:np.interp(t,x,r[:,1])
    mm=lambda V,dy,dz:np.c_[0*V[:,0],np.broadcast_to(dy,len(V)),np.broadcast_to(dz,len(V))]/1000;ya,yb=[PchipInterpolator(*np.array(ARCO[c],float).T) for c in('arriba','abajo')]
    A,B_,L=o['arriba']['G'],o['abajo']['G'],o['lengua']['G']
    for n,alto in(('rie',7.),('asombro',3.)):         # los de abajo asoman eso por encima de su labio
        z,y=labio(n,k['aba']);t=np.minimum(xb,31);B_[n]=mm(b,np.minimum(y(xb)-4.5-yb(np.minimum(xb,35)),0),z(t)+alto+(xb-t)*1.2-BAJOS(xb))-(n=='asombro')*.3*b*[1,0,0]
    z,y=labio('rie',k['arr']);A['rie']=mm(a,np.clip(y(xa)-5-ya(np.minimum(xa,40)),-9,4),0)
    B_['rabia']=mm(b,0.,FILO(xb*1.12)+1.2-BAJOS(xb))+.12*b*[1,0,0];B_['abre']=gira(b,np.full(len(b),np.radians(10)))-b
    A['morros']=mm(a,-9.,9.);B_['morros']=mm(b,-14.,-16.);L['morros']=mm(lengua['V'],-22.,-12.);L['asombro']=.8*L['rie']-[0,0,.032]
    for n,c in(('arriba',[.95,.92,.86]),('abajo',[.92,.89,.83]),('lengua',[.62,.20,.17])):o[n]['C']=np.tile(c,(len(o[n]['V']),1));o[n]['G'].update({g:np.zeros_like(o[n]['V']) for g in D if g not in o[n]['G']})
    return o
