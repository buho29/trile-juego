# comprobacion real: piel deformada muestreada en toda la superficie
import numpy as np
from scipy.spatial import cKDTree
_m=np.load('/tmp/tj/trile_cruce/malla.npz');V0,T0,wi0,ww0,G0=_m['V'],_m['T'],_m['wi'],_m['ww'].copy(),_m['g']
class Malla:
    def __init__(s,B,shift=0.,old=None):
        s.B=B;s.ww=ww0/ww0.sum(1,keepdims=True);s.wi=wi0;gi={n:i for i,n in enumerate(G0)}
        if shift:
            W=np.zeros((len(V0),len(G0)));np.add.at(W,(np.arange(len(V0))[:,None],wi0),s.ww)
            for nm in('Left','Right'):
                h=B[nm+'Hand']['P'];e=B[nm+'ForeArm']['P'];ax=(h-e)/np.linalg.norm(h-e);d=(V0-h)@ax;a,b=gi[nm+'ForeArm'],gi[nm+'Hand'];t=W[:,a]+W[:,b]
                k=(t>.05)&(d<.045)&(d>-.12);u=np.clip((d+.026)/.052,0,1);f=u*u*(3-2*u);W[k,b]=(t*f)[k];W[k,a]=(t*(1-f))[k]
            o=np.argsort(-W,1)[:,:8];s.wi=o;s.ww=np.take_along_axis(W,o,1);s.ww/=s.ww.sum(1,keepdims=True)
        dom=G0[s.wi[:,0]];sd=np.array([(1 if n.startswith('Left') else 2) if('ForeArm' in n or 'Hand' in n or n.endswith('Arm')) else 0 for n in dom])
        s.vid=np.flatnonzero(sd>0);t=T0[(sd[T0]>0).all(1)];s.side=sd[t[:,0]];s.t=t;s.dom=dom
        L=[];n=4
        for i in range(n+1):
            for j in range(n+1-i):L.append((i/n,j/n,1-i/n-j/n))
        s.bc=np.array(L)
        s.kids={n:B[n]['par'] for n in B}
    def pose(s,q):
        # q: dict hueso->quat wxyz (basis)
        from scipy.spatial.transform import Rotation as Rot
        B=s.B;R,P={},{}
        for n in B:
            b=B[n];p=b['par']
            if n in q:R[n]=R[p]@B[p]['R'].T@b['R']@Rot.from_quat(np.array(q[n])[[1,2,3,0]]).as_matrix();P[n]=P[p]+R[p]@B[p]['R'].T@(b['P']-B[p]['P'])
            elif any(k in n for k in('ForeArm','Hand')):R[n]=R[p]@B[p]['R'].T@b['R'];P[n]=P[p]+R[p]@B[p]['R'].T@(b['P']-B[p]['P'])
            else:R[n]=b['pR'];P[n]=b['pP']
        A=np.array([R[n]@B[n]['R'].T for n in G0]);t=np.array([P[n]-R[n]@B[n]['R'].T@B[n]['P'] for n in G0])
        v=np.zeros((len(V0),3));X=V0[s.vid]
        v[s.vid]=sum(s.ww[s.vid,k][:,None]*(np.einsum('nij,nj->ni',A[s.wi[s.vid,k]],X)+t[s.wi[s.vid,k]]) for k in range(8))
        return v
    def check(s,q,cups,ZT,full=True):
        v=s.pose(q);tr=v[s.t];pts=np.einsum('kb,tbc->tkc',s.bc,tr);out={}
        for sd,n in((1,'I'),(2,'D')):
            p=pts[s.side==sd].reshape(-1,3);h=p[:,2]-ZT;out['mesa'+n]=max(0,-h.min())
            for c,cn in cups.items():
                r=np.hypot(p[:,0]-cn[0],p[:,1]-cn[1]);d=np.minimum(np.interp(h,[0,.018,.049,.080,.102],[.0385,.0355,.0327,.0292,.0275])-r,.102-h);d=d[(h>0)];out[c+n]=max(0,d.max())
        if full:
            nr=np.cross(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0]);nr/=np.linalg.norm(nr,axis=1)[:,None]+1e-12
            c=tr.mean(1);far=lambda sd:pts[(s.side==sd)].reshape(-1,3)
            a,b=far(1),far(2);nb=np.repeat(nr[s.side==2],len(s.bc),0);d,i=cKDTree(b).query(a,distance_upper_bound=.05);k=np.isfinite(d)
            sg=((a[k]-b[i[k]])*nb[i[k]]).sum(1) if k.any() else np.array([.05]);deep=-sg[(d[k]<.03)] if k.any() else np.array([0]);out['brazos']=max(0,deep.max()) if len(deep) else 0;out['sep']=d[k].min() if k.any() else .05
        return out
def informe(M,A,ZT):
    R={}
    for n in range(A['N']):
        o=M.check({b:q[n] for b,q in A['q'].items()},{'A':A['red'][n],'B':A['blue'][n],'C':A['yellow']},ZT)
        for k,v in o.items():R.setdefault(k,[]).append(v*1000)
    for k,v in R.items():
        v=np.array(v)
        if k=='sep':print('  separacion minima brazos mm',v.min().round(1),'f',v.argmin()+1);continue
        f=np.flatnonzero(v>1)+1
        if len(f):print('  ',k,'max mm',v.max().round(1),'en f',v.argmax()+1,'| frames',len(f),f.min(),'-',f.max(),'| >6mm:',(np.flatnonzero(v>6)+1).tolist()[:40])
    return R
