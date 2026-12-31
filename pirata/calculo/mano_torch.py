# Resuelve posturas de la mano nueva sobre el vaso (muñeca y cinco dedos a la vez), con la piel de verdad. Muchos comienzos a la vez.
import numpy as np,torch,json,sys,time
from manos_ver import S
torch.set_num_threads(6);torch.manual_seed(1)
Z=np.load(S+'/r/mano_nueva.npz');DEDOS=('Thumb','Index','Middle','Ring','Pinky');T=lambda a:torch.tensor(np.asarray(a),dtype=torch.float32)
RAD=np.pi/180
def exp(v):                                    # vector de giro -> matriz (…,3) -> (…,3,3)
    t=torch.sqrt((v*v).sum(-1)+1e-12);k=v/t[...,None];c,s=torch.cos(t),torch.sin(t);x,y,z=k.unbind(-1);C=1-c
    return torch.stack([torch.stack([c+x*x*C,x*y*C-z*s,x*z*C+y*s],-1),torch.stack([y*x*C+z*s,c+y*y*C,y*z*C-x*s],-1),torch.stack([z*x*C-y*s,z*y*C+x*s,c+z*z*C],-1)],-2)
def eje(a,i):v=torch.zeros(a.shape+(3,));v[...,i]=1;return exp(v*a[...,None])
class Mano:
    def __init__(m,lado):
        s=lado;m.lado=lado;m.sg=1. if lado=='Right' else -1.
        g=lambda k:Z[f'{s}_{k}'];m.V=T(g('V'));m.W=T(g('W'));m.J=T(g('J'));m.A=T(g('A'));m.r=T(g('r'));m.F=g('F');m.N=T(g('N'));m.n=len(m.V)
        m.A0=torch.eye(3)                      # la mano
        # reposo de cada falange respecto a su padre, solo para saber cómo está la mano relajada
        m.yemas=[];m.medias=[]
        for f in range(5):
            for j,l in((2,m.yemas),(1,m.medias)):
                w=m.W[:,1+3*f+j];z=m.A[f,j][:,2];l.append(torch.nonzero((w>(.75 if j==2 else .6))&(m.N@z>.55))[:,0])
        # bisagras: el eje x de la primera falange en la mano; las otras dos doblan sobre el mismo
        # dirección de cada dedo con la mano abierta y recta: en el plano de la palma, con su abertura natural
        m.base=[]
        for f in range(1,5):
            d=m.J[f,3]-m.J[f,0];a=torch.atan2(d[0],d[1]);m.base.append(a)
        m.base=torch.stack(m.base)
    # x: (B,D). Devuelve giros de la mano y de las falanges
    def pose(m,x):
        B=x.shape[0];p=x[:,:3];Rh=x['Rh'] if isinstance(x,dict) else None
    def falanges(m,ang):                       # ang: (B,5,4) grados; pulgar: tres giros en la base + 2; los demás: abre, dobla1, dobla2, dobla3
        a=ang*RAD;R=[]
        for f in range(5):
            if f==0:
                R1=m.A[0,0]@exp(a[:,0,:3]);q2=a[:,0,3];q3=a[:,0,4]
                y12=m.rel(0,1);y23=m.rel(0,2);R2=R1@y12@eje(q2,0);R3=R2@y23@eje(q3,0);R.append([R1,R2,R3])
            else:
                ab=-(m.base[f-1])+a[:,f,0]*m.sg*-1     # abertura en el plano de la palma: positiva, hacia el pulgar
                R1=eje(ab,2)@eje(a[:,f,1],0);R2=R1@eje(a[:,f,2],0);R3=R2@eje(a[:,f,3],0);R.append([R1,R2,R3])
        return R
    def rel(m,f,j):return m.A[f,j-1].T@m.A[f,j]
    def piel(m,p,Rh,ang,ids=None):
        R=m.falanges(ang);B=p.shape[0];V=m.V if ids is None else m.V[ids];W=m.W if ids is None else m.W[ids]
        out=(W[:,0]+W[:,16])[None,:,None]*V[None];Js=[];Rs=[]
        for f in range(5):
            o=m.J[f,0].expand(B,3);js=[o]
            for j in range(3):
                G=R[f][j]@m.A[f,j].T;w=W[:,1+3*f+j];i=torch.nonzero(w>1e-4)[:,0];d=torch.einsum('bij,nj->bni',G,V[i]-m.J[f,j])+o[:,None]
                out=out.expand(B,-1,-1).clone() if out.shape[0]!=B else out
                out=out.index_add(1,i,d*w[i][None,:,None]);o=o+torch.einsum('bij,j->bi',G,m.J[f,j+1]-m.J[f,j]);js.append(o)
            Js.append(torch.stack(js,1))
        J=torch.stack(Js,1)
        return torch.einsum('bij,bnj->bni',Rh,out)+p[:,None],torch.einsum('bij,bfkj->bfki',Rh,J)+p[:,None,None],R
RC=(T([0,.018,.049,.080,.102]),T([.0385,.0355,.0327,.0292,.0275]))
def radio(h):
    h=h.clamp(0,.102);i=torch.bucketize(h.detach().contiguous(),RC[0]).clamp(1,4);a,b=RC[0][i-1],RC[0][i];return RC[1][i-1]+(RC[1][i]-RC[1][i-1])*(h-a)/(b-a)
def dvaso(p):                                  # distancia con signo al vaso (dentro, negativa)
    r=torch.sqrt(p[...,0]**2+p[...,1]**2+1e-12);a=(r-radio(p[...,2]))*.99;b=p[...,2]-.1022
    return torch.where((a>0)&(b>0),torch.sqrt(a.clamp(min=0)**2+b.clamp(min=0)**2+1e-14),torch.maximum(a,b))
def huecos(m,J):                               # entre falanges de dedos vecinos: lo que falta para no meterse uno en otro
    e=0
    for f,g in((1,2),(2,3),(3,4)):
        for i in range(1,3):
            for k in range(1,3):
                t=torch.linspace(0,1,5);P=J[:,f,i,None]+(J[:,f,i+1]-J[:,f,i])[:,None]*t[None,:,None];a=J[:,g,k];b=J[:,g,k+1]-a;s=(((P-a[:,None])*b[:,None]).sum(-1)/(b*b).sum(-1,keepdim=True)).clamp(0,1);d=(P-a[:,None]-b[:,None]*s[...,None]).norm(dim=-1)
                e=e+(torch.relu(m.r[f,i]+m.r[g,k]-.0008-d)*1000).pow(2).sum(1)
    return e
