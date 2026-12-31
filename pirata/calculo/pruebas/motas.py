# Con cada cara del juego (las lee de vida.js): puntos de piel o de pelo (p), por delante, cuya normal, mezclada como lo hace la gráfica, no casa con la superficie: en el juego salen como motas negras.
# python pruebas/motas.py [cara...]. Lo normal son unas decenas, en las esquinas de la boca y del ojo, que no se ven; si una cara sale con una mota, aquí dice de qué punto es
import sys,os,pickle,re,numpy as np
C_=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace(os.sep,'/');sys.path.insert(0,C_)
from hornea_np import normales3
k=pickle.load(open(C_+'/r/web_gestos.pkl','rb'));X,F,D=k['X'],k['F'],k['D'];piel=k['col'][:,0]>.1;js=open(C_+'/../../juego/ejemplo_web/vida.js',encoding='utf8').read()
b=js[js.index('export const CARAS = {'):];b=b[:b.index('\n};')];C={m[0]:{a:float(v) for a,v in re.findall(r'(\w+): ([\d.]+)',m[1])} for m in re.findall(r'^  (\w+): \{ (.*?) \}',b,re.M)}
C.update(susto=dict(asombro=1,ojazo=1,cejaL=1,cejaR=1),encoge=dict(triste=.55,cejaL=1,cejaR=1),resopla=dict(morros=.9,infla=1,cejaL=.5,cejaR=.5),sopla=dict(morros=1,infla=1),a=dict(abre=1),risa=dict(rie=1,guina=.8,cejaL=.35,cejaR=.35),guino=dict(cierraL=1,guina=.35,sonrieL=1.1,sonrieR=.3,dientes=.55,cejaL=.8))
CAM={'cierraL':'cierraR','cierraR':'cierraL','cejaL':'cejaR','cejaR':'cejaL','sonrieL':'sonrieR','sonrieR':'sonrieL','seriaL':'seriaR','seriaR':'seriaL'}
def angulo(P):                                        # como Blender: cada cara cuenta lo que mide su esquina
    o=np.zeros_like(P);f=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);f/=np.maximum(np.linalg.norm(f,axis=1,keepdims=True),1e-15)
    for i in range(3):
        a,b=P[F[:,(i+1)%3]]-P[F[:,i]],P[F[:,(i+2)%3]]-P[F[:,i]];w=np.arccos(np.clip((a*b).sum(1)/np.maximum(np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1),1e-15),-1,1))
        for c in range(3):o[:,c]+=np.bincount(F[:,i],w*f[:,c],len(P))
    return o/np.maximum(np.linalg.norm(o,axis=1,keepdims=True),1e-15)
import scipy.sparse as sp
_r=np.r_[F[:,0],F[:,1],F[:,2],F[:,1],F[:,2],F[:,0]];_c=np.r_[F[:,1],F[:,2],F[:,0],F[:,0],F[:,1],F[:,2]];VE=(sp.coo_matrix((np.ones(len(_r)),(_r,_c)),(len(X),)*2).tocsr()>0).astype(float)
def lisa(N):N=N+VE@N;return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-15)
N0=angulo(X);N={n:angulo(X+D[n]) for n in D if np.abs(D[n]).max()>1e-6}
def mira(n,ver=10):
    w={CAM.get(g,g):v for g,v in C[n].items()};P=X+sum(v*D[g] for g,v in w.items());Ng=N0+sum(v*(N[g]-N0) for g,v in w.items() if g in N);l=np.linalg.norm(Ng,axis=1);Ng/=np.maximum(l,1e-9)[:,None];Nr=lisa(normales3(P,F));m=(Nr[:,1]>.2)&(P[:,1]>.005)&((Ng*Nr).sum(1)<.35);    from scipy.spatial import cKDTree
    # tapados: hay algo delante en el mismo sitio
    fr=np.flatnonzero(P[:,1]>0);T=cKDTree(P[fr][:,[0,2]]);tap=np.zeros(len(X),bool);q=np.flatnonzero(m)
    for i,v in zip(q,T.query_ball_point(P[q][:,[0,2]],.0022)):tap[i]=P[fr[v],1].max()>P[i,1]+.004
    m&=~tap;print(f'{n:12s} {m.sum():3d} |',' '.join('(%d,%d→%d,%d)%s'%(X[i,0]*1e3,X[i,2]*1e3,P[i,0]*1e3,P[i,2]*1e3,'' if piel[i] else 'p') for i in np.flatnonzero(m)[:ver]));return m
if __name__=='__main__':
    for n in(sys.argv[1:] or C):mira(n)
