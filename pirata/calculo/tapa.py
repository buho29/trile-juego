# Cierra el hueco por el que se veía la bola desde la silla del jugador: vuelve a resolver anular, meñique y sitio de la bola, con la muñeca y los demás dedos quietos.
# tapa.py Right|Left [peso de lo que se ve]. Necesita miradas_<lado>.json (miradas.mjs): cómo está girada la mano en el juego
import sys,json,time,shutil,os
sys.stdout.reconfigure(encoding='utf-8')
from mano_torch import *
from scipy.spatial.transform import Rotation as Rot
lado=sys.argv[1];LV=float(sys.argv[2]) if len(sys.argv)>2 else 260.;f0=S+f'/r/conj_{lado}_0.json'
if not os.path.exists(f0):shutil.copy(S+f'/r/conj_{lado}.json',f0)
G=json.load(open(f0));m=Mano(lado);p,Rh,A,q0,c0=[T(G[k]) for k in('p','Rh','ang','puno','bola')];RB=12.5;g=torch.Generator().manual_seed(3);rn=lambda *s:torch.randn(*s,generator=g);np.set_printoptions(precision=1,suppress=True)
# hacia dónde queda el jugador, visto desde la mano
Q=[x for x in json.load(open(S+f'/r/miradas_{lado}.json')) if not('roba' in x['c'] and int(x['c'].split('@')[1])<8)];D=[];Pw=[]
for x in Q:
    R=Rot.from_quat(x['q']).as_matrix()
    for a,al,w in((0,20,1.),(0,12,.8),(-15,20,.6),(15,20,.6),(-28,14,.35),(28,14,.35),(0,32,.4)):a,z=np.radians(a),np.radians(al);D.append(R.T@[np.sin(a)*np.cos(z),np.sin(z),-np.cos(a)*np.cos(z)]);Pw.append(w)
D=np.array(D);Pw=np.array(Pw);print(lado,len(Q),'posturas,',len(D),'miradas')
# las miradas parecidas, juntas
gr=[]
for d,w in zip(D,Pw):
    for e in gr:
        if d@(e[0]/np.linalg.norm(e[0]))>np.cos(np.radians(9)):e[0]+=d*w;e[1]+=w;break
    else:gr.append([d*w,w])
gr=sorted(gr,key=lambda e:-e[1])[:8];DV=T([e[0]/np.linalg.norm(e[0]) for e in gr]);WV=T([e[1] for e in gr]);WV=WV/WV.sum();print('  grupos de miradas',len(gr))
U1=torch.linalg.cross(DV,T([.31,.52,.79])[None].expand(len(DV),3));U1=U1/U1.norm(dim=1,keepdim=True);U2=torch.linalg.cross(DV,U1)
i=np.arange(24)+.5;rr=np.sqrt(i/24)*.94;th=np.pi*(1+5**.5)*i;disco=T(np.c_[rr*np.cos(th),rr*np.sin(th),np.sqrt(1-rr**2)]);PB=(disco[None,:,0,None]*U1[:,None]+disco[None,:,1,None]*U2[:,None]+disco[None,:,2,None]*DV[:,None])*RB/1000        # (miradas, puntos, 3)
F_=np.asarray(m.F);F_=np.concatenate([F_[:,:3],F_[F_[:,3]>=0][:,[0,2,3]]]) if F_.shape[1]==4 else F_;w_=m.W.numpy();fuera=(m.V.numpy()[:,1]<.030)|(w_[:,1:4].sum(1)>.5)|(w_[:,5:7].sum(1)>.6);F_=torch.tensor(F_[~fuera[F_].any(1)].astype(np.int64));print('  triángulos que tapan',len(F_))
def visto(v,c,b=.0011,exacto=False):                 # parte de la bola que no tapa la mano: v (B,n,3) y c (B,3) en el marco de la mano
    s=0;pts=c[:,None,None]+PB[None]
    for k in range(len(DV)):
        vu=torch.stack([v@U1[k],v@U2[k]],-1)[:,F_];vd=(v@DV[k])[:,F_].mean(2);pu=torch.stack([pts[:,k]@U1[k],pts[:,k]@U2[k]],-1);pd=pts[:,k]@DV[k]      # (B,T,3,2) (B,T) (B,P,2) (B,P)
        a=vu;e=torch.roll(a,-1,2)-a;ar=e[:,:,0,0]*e[:,:,1,1]-e[:,:,0,1]*e[:,:,1,0];L=e.norm(dim=-1)+1e-9;r=pu[:,:,None,None]-a[:,None]                                  # (B,P,T,3,2)
        d=(e[:,None,:,:,0]*r[...,1]-e[:,None,:,:,1]*r[...,0])/L[:,None]*torch.sign(ar)[:,None,:,None];d=d.amin(-1);d=torch.where(vd[:,None]>pd[:,:,None]+.0005,d,d.new_full((),-.05));m_=d.amax(-1)
        s=s+WV[k]*((m_<0).float().mean(1) if exacto else torch.sigmoid(-m_/b).mean(1))
    return s
W=m.W;palma=torch.nonzero((W[:,0]>.5)&(m.V[:,1]>.01)&(m.N[:,2]>.1))[:,0];np_=m.N[palma];gr_=lambda f,js:sum(((W[:,1+3*f+j]>.4)&(m.N@m.A[f,j][:,2]>.45)) for j in js).bool()
ded=torch.nonzero(W[:,10:16].sum(1)>.6)[:,0];pad={f:torch.nonzero((W[:,1+3*f:4+3*f].sum(1)>.6)&gr_(f,range(3)))[:,0] for f in(3,4)};pad2={f:torch.nonzero((W[:,2+3*f:4+3*f].sum(1)>.8)&gr_(f,(1,2)))[:,0] for f in(3,4)}
LQ=T([[-14,-5,0,0],[-12,-5,0,0]]);HQ=T([[16,95,108,78],[24,95,108,78]]);h=lambda x:torch.where(x.abs()<4,x**2/4,2*x.abs()-4);sm=lambda x,t=.7:-torch.logsumexp(-x/t,1)*t;I=torch.eye(3)
def coste(q,c,det=False):
    n=len(q);a2=torch.cat([A[None,:3].expand(n,-1,-1),torch.cat([q,torch.zeros(n,2,1)],2)],1);v,J2,_=m.piel(torch.zeros(n,3),I[None].expand(n,3,3),a2);w=torch.einsum('ij,bnj->bni',Rh,v)+p;D2=dvaso(w)*1000;cw=c@Rh.T+p;C={}
    db=(v-c[:,None]).norm(dim=2)*1000;C['bola en piel']=(torch.relu(12.-db)**2).sum(1)*.45;C['toca']=(h(sm(db[:,palma])-RB+.6)*1.2+h(sm(db[:,pad[3]])-RB+.6)*1.6+h(sm(db[:,pad[4]])-RB+.6)*1.4)*1.2;e=0
    for f in(3,4):u=v[:,pad2[f]];X=torch.cdist(u,m.V[palma][None].expand(n,-1,-1));k2=X.argmin(2);s=((u-m.V[palma][k2])*np_[k2]).sum(2)*1000;e=e+((torch.relu(.8-s)*(X.gather(2,k2[...,None])[...,0]<.02))**2).sum(1)
    C['palma']=e*.12;X=torch.cdist(c[:,None],m.V[palma][None].expand(n,-1,-1))[:,0];kk=X.topk(8,dim=1,largest=False).indices;sb=((c[:,None]-m.V[palma][kk])*np_[kk]).sum(2)*1000;C['bola en palma']=(torch.relu(11.-sb)**2).mean(1)*2
    C['vaso']=(torch.relu(.6-D2[:,ded])**2).sum(1)*.12;C['bola en vaso']=torch.relu(13.-dvaso(cw)*1000)**2*2;C['mesa']=(torch.relu(2.-w[:,ded,2]*1000)**2).sum(1)*.03+torch.relu(13-cw[:,2]*1000)**2;C['huecos']=huecos(m,J2)*.7
    C['natural']=(((q[:,0]-q[:,1])/T([14,16,16,16]))**2).sum(1)*.8+((q[:,:,0]/12)**2).sum(1)*.3+(torch.relu(60-q[:,:,2])/14).pow(2).sum(1)*.8+((q[:,:,3]-42)/18).pow(2).sum(1)*.5;C['lim']=((torch.relu(LQ-q)+torch.relu(q-HQ))/3).pow(2).sum((1,2))*2;C['vista']=visto(v,c)*LV
    t=sum(C.values());return (t,C,v,w,D2,cw) if det else t
B,its=int(sys.argv[3]) if len(sys.argv)>3 else 14,int(sys.argv[4]) if len(sys.argv)>4 else 160;q=(q0[None]+rn(B,2,4)*T([6,16,14,12])).clone();c=c0[None]+rn(B,3)*.006;q[1:,1,0]+=torch.linspace(4,26,B-1);q[1::2,1,1]+=12;q[2::3,0,1]-=10;q[0]=q0;c[0]=c0;q.requires_grad_();c.requires_grad_()
with torch.no_grad():t,C,*_=coste(q[:1],c[:1],True);print('  antes',{k:round(float(x[0]),1) for k,x in C.items()},'se ve',round(float(visto(v_:=_[0],c[:1],exacto=True))*100),'%')
op=torch.optim.Adam([dict(params=[q]),dict(params=[c])]);sch=torch.optim.lr_scheduler.OneCycleLR(op,[2.4,.0012],total_steps=its,pct_start=.15);t0=time.time()
for i in range(its):
    op.zero_grad();t=coste(q,c);t.sum().backward();op.step();sch.step()
    if i==its//2:
        with torch.no_grad():
            o=t.argsort();b=o[:B//3];r=o[B//3:];s=b[torch.randint(len(b),(len(r),),generator=g)]
            for x,k in((q,5.),(c,.002)):x[r]=x[s]+torch.randn(x[r].shape,generator=g)*k
with torch.no_grad():t,C,v,w,D2,cw=coste(q,c,True)
o=t.argsort();b=int(o[0]);print('  costes',t[o[:5]].numpy(),f'{time.time()-t0:.0f}s');print('  ahora',{k:round(float(x[b]),1) for k,x in C.items()},'se ve',round(float(visto(v[b:b+1],c[b:b+1],exacto=True))*100),'% | en el vaso',round(float(-D2[b].min()),1),'mm');print('  dedos',q[b].detach().numpy().round().tolist(),'bola',c[b].detach().numpy()*1000)
G.update(puno=q[b].tolist(),bola=c[b].tolist());json.dump(G,open(S+f'/r/conj_{lado}.json','w'))
n_=lambda x:x[b].detach().numpy();th=np.linspace(0,np.pi,13);ph=np.linspace(0,2*np.pi,25)[:-1];BV=np.array([[np.sin(x)*np.cos(z),np.sin(x)*np.sin(z),np.cos(x)] for x in th for z in ph])*RB/1000;BF=np.array([[i*24+j,(i+1)*24+j,(i+1)*24+(j+1)%24,i*24+(j+1)%24] for i in range(12) for j in range(24)])
np.savez(S+f'/r/conj_{lado}_b.npz',V=n_(w),F=m.F);np.savez(S+f'/r/bola_{lado}.npz',V=BV+n_(cw),F=BF)
mir=[(Rh.numpy()@DV[k].numpy()) for k in range(min(3,len(DV)))];ce=n_(cw);vis=[dict(cam=(ce+d*.5).tolist(),mira=ce.tolist(),fov=15,nombre=f'mirada {k}') for k,d in enumerate(mir)]+[dict(cam=(ce+np.array(d)*.5).tolist(),mira=ce.tolist(),fov=15,nombre=n) for n,d in dict(lado=[.3,.9*m.sg,.3],detras=[.95,-.2,.2],abajo=[.3,.3,-.9]).items()]
json.dump(dict(sal='ta_'+lado,ancho=380,alto=350,muestras=8,escala=.4,centro=[0,0,.06],mallas=[dict(npz=S+f'/r/conj_{lado}_b.npz',nombre='mano',color=(.85,.60,.46)),dict(npz=S+f'/r/bola_{lado}.npz',nombre='bola',color=(.9,.05,.8)),dict(npz=S+'/r/vaso_v.npz',nombre='vaso',color=(.55,.04,.03),rug=.35)],vistas=vis),open(S+f'/r/ta_{lado}_t.json','w'),default=float)
