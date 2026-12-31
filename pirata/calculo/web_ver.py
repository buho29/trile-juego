# Los dientes y la lengua, con lo que se mueven en cada gesto; y una vista previa de las caras: web_ver.py [cara,cara...]
import numpy as np,pickle,json,sys
from cine import S
from web_gestos import CE,R,gira,rigido
from dientes import denta
def encaje(k):                                         # la lengua se saca de la risa y se lleva a la boca cerrada con el giro de la mandíbula
    X,D=k['X'],k['D'];ab=k['aba'];c=ab[np.abs(X[ab,0])<.028];men=np.flatnonzero((X[:,2]<-.090)&(X[:,1]>.02)&(np.abs(X[:,0])<.035));i=np.r_[c,c,men[::3]];Q,t=rigido(X[i],X[i]+D['rie'][i]);z=np.load(S+'/r/dl_lengua.npz');A=z['V'].astype(float);V=(A-t)@Q-[0,.017,.044]
    return denta(k,dict(V=V,F=z['F'],G=dict(rie=A-V,abre=gira(V,np.full(len(V),np.radians(4)))-V)),gira)
def monta(k,dt,t):
    X=k['X'];mv=lambda V,G:V+sum((w*G[g] for g,w in t.items()),np.zeros_like(V));P=[];P.append((mv(X,k['D']),k['F'],k['col']))
    c=k['canto'];P.append((mv(c['V'],c['G']),c['F'],np.where(c['sup'][:,None],[.012,.008,.007],[.30,.11,.08])));b=k['boca'];co=np.where(b['anillo'][:,None]<2,[.33,.10,.07],np.where(b['anillo'][:,None]<3,[.12,.022,.018],[.03,.006,.005]));P.append((mv(b['V'],b['G']),b['F'],co))
    for n,p in dt.items():P.append((mv(p['V'],p['G']),p['F'],p['C']))
    th=np.linspace(0,np.pi,25);ph=np.linspace(0,2*np.pi,41)[:-1];r=R-.0028*t.get('cierraR',0)-.0010*t.get('guina',0);B=np.array([[np.sin(a)*np.cos(q),np.cos(a),np.sin(a)*np.sin(q)] for a in th for q in ph]);BF=np.array([[i*40+j,(i+1)*40+j,(i+1)*40+(j+1)%40,i*40+(j+1)%40] for i in range(24) for j in range(40)]);d=np.arccos(np.clip(B@np.array([.0,1,.0]),-1,1));P.append((CE+B*r,np.r_[BF[:,:3],BF[:,[0,2,3]]],np.where(d[:,None]<.19,[.01,.01,.01],np.where(d[:,None]<.42,[.30,.10,.02],[.8,.76,.72]))))
    n=0;V=[];F=[];C=[]
    for v,f,c in P:V.append(v);F.append(f+n);C.append(c);n+=len(v)
    return np.concatenate(V),np.concatenate(F),np.concatenate(C)
CARAS=dict(nada={},rie=dict(rie=1),contento=dict(rie=.3,sonrieL=.8,sonrieR=.8,dientes=.4),pillo=dict(sonrieR=1,seriaL=.7,cejaR=1),serio=dict(seriaL=.8,seriaR=.8,ceno=.35),enfadado=dict(rabia=1,ceno=1,frunce=1),recelo=dict(recelo=1,ceno=.35,cierraR=.4),triste=dict(triste=1,pena=1,cae=1),asombro=dict(asombro=.8,cejaR=1,cejaL=1,ojazo=1),a=dict(abre=1),o=dict(morros=.75,abre=.5),sopla=dict(morros=1,infla=1),cierra=dict(cierraR=1))
if __name__=='__main__':
    k=pickle.load(open(S+'/r/web_gestos.pkl','rb'));dt=encaje(k);pickle.dump(dt,open(S+'/r/web_dientes.pkl','wb'));M=[];v=[];cual=sys.argv[1].split(',') if len(sys.argv)>1 else list(CARAS)
    for i,n in enumerate(cual):V,F,C=monta(k,dt,CARAS[n]);np.savez(f'{S}/r/wv_{i}.npz',V=V,F=F,C=C);M.append(dict(npz=f'{S}/r/wv_{i}.npz',nombre=f'c{i}',C='C',rug=.7));v.append(dict(cam=[.35,1.5,.02],mira=[0,0,-.045],orto=.27,nombre=n,ver=[f'c{i}']))
    json.dump(dict(sal='wv',ancho=480,alto=480,muestras=4,escala=.45,centro=[0,0,0],mallas=M,vistas=v),open(S+'/r/wv_t.json','w'))
