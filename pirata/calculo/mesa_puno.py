# La mano cerrada con la bola, apoyada en la mesa: los otros tres dedos relajados. Da la muñeca respecto a la de la mano abierta
import sys,json,time
sys.stdout.reconfigure(encoding='utf-8')
from mano_torch import *
np.set_printoptions(precision=1,suppress=True);ME=json.load(open(S+'/r/mesa.json'));mallas=[];vistas=[]
for lado in('Right','Left'):
    m=Mano(lado);CJ=json.load(open(S+f'/r/conj_{lado}.json'));puno=T(CJ['puno']);bola=T(CJ['bola']);B=20;its=300;g=torch.Generator().manual_seed(4);rn=lambda *s:torch.randn(*s,generator=g);E_=torch.diag(T([m.sg*1.,1,1])) if lado=='Left' else torch.eye(3)
    R0=T([[1.,0,0],[0,1,0],[0,0,-1]]).T;y=T([0,1.,0]);z_=T([0,0,-1.]);R0=torch.stack([torch.linalg.cross(y,z_),y,z_],1)
    h=(T([.056])+rn(B)*.006).requires_grad_();d=(rn(B,2)*T([.12,.12])).requires_grad_();a=(T([[8*1.,-8*m.sg,8*m.sg,18,22],[2,28,34,18,0],[0,30,36,18,0]])[None]+rn(B,3,5)*7).requires_grad_();LO=T([[-45,-45,-45,-8,-12]]+[[-12,-12,2,0,0]]*2);HI=T([[45,45,45,48,60]]+[[14,85,95,62,0]]*2);sm=lambda x,t=1.:-torch.logsumexp(-x/t,1)*t+1.39*t;I3=torch.nonzero(m.W[:,10:16].sum(1)>.6)[:,0]
    def coste(h,d,a,det=False):
        n=len(h);Rh=exp(torch.cat([d,torch.zeros(n,1)],1))@R0;p=torch.stack([torch.zeros(n),torch.zeros(n),h],1);A=torch.cat([a,torch.cat([puno[None].expand(n,-1,-1),torch.zeros(n,2,1)],2)],1);V,J,R=m.piel(p,Rh,A);k=V[...,2]*1000;C={};c=torch.einsum('bij,j->bi',Rh,bola)+p
        C['mesa']=(torch.relu(.3-k)**2).sum(1)*.5;C['bola']=torch.relu(12.8-c[:,2]*1000)**2*2;y_=torch.stack([sm(k[:,m.yemas[f]]) for f in range(3)],1);C['yemas']=((y_-.4)**2*T([.4,1,1])).clamp(max=300).sum(1)*.4;C['nudillos']=(sm(k[:,I3])-.6)**2*.25
        f=a[:,1:];C['natural']=(((f-T([0,26,34,18,0]))/T([6.,16.,18.,12.,9.]))**2).sum((1,2))*.8+(((f[:,1]-f[:,0])/T([8.,7.,8.,8.,9.]))**2).sum(1)+((a[:,0,:3]/T([22.,18.,22.]))**2).sum(1)+(((a[:,0,3]-16)/14)**2+((a[:,0,4]-18)/16)**2);C['huecos']=huecos(m,J);C['giro']=((d/T([.22,.20]))**2).sum(1)*1.2;C['alto']=(torch.relu(h*1000-46)/8)**2*.6;C['lim']=((torch.relu(LO-a)+torch.relu(a-HI))/3).pow(2).sum((1,2));t=sum(C.values());return (t,C,V,y_,Rh,c) if det else t
    op=torch.optim.Adam([dict(params=[h]),dict(params=[d]),dict(params=[a])]);sch=torch.optim.lr_scheduler.OneCycleLR(op,[.0012,.02,2.],total_steps=its,pct_start=.2);t0=time.time()
    for i in range(its):op.zero_grad();t=coste(h,d,a);t.sum().backward();op.step();sch.step()
    with torch.no_grad():t,C,V,y_,Rh,c=coste(h,d,a,True)
    b=int(t.argmin());A=np.zeros((5,5));A[:3]=a[b].detach().numpy();A[3:,:4]=CJ['puno'];print(lado,'coste',round(float(t[b]),1),{k:round(float(v[b]),1) for k,v in C.items()},'muñeca a',round(float(h[b].detach())*1000,1),'inclina',np.degrees(d[b].detach().numpy()),'yemas',y_[b].numpy(),'| bola a',round(float(c[b,2])*1000,1),f'{time.time()-t0:.0f}s');json.dump(dict(z=float(h[b].detach()),Rh=Rh[b].tolist(),ang=A.tolist()),open(S+f'/r/puno_mesa_{lado}.json','w'))
    np.savez(S+f'/r/pm_{lado}.npz',V=V[b].numpy(),F=m.F);bo=np.load(S+f'/r/bola_{lado}.npz');q=bo['V']-bo['V'].mean(0)+c[b].numpy();np.savez(S+f'/r/pmb_{lado}.npz',V=q,F=bo['F']);mallas+=[dict(npz=S+f'/r/pm_{lado}.npz',nombre='m'+lado,color=(.85,.60,.46)),dict(npz=S+f'/r/pmb_{lado}.npz',nombre='b'+lado,color=(.9,.9,.85))];vistas+=[dict(cam=[.48*np.sin(np.radians(k)),.07+.48*np.cos(np.radians(k)),.17],mira=[0,.07,.025],fov=26,nombre=f'{lado} {k}',ver=['m'+lado,'b'+lado,'mesa']) for k in(0,70,-70)]
mallas.append(dict(npz=S+'/r/mesa_v.npz',nombre='mesa',color=(.05,.2,.13)));json.dump(dict(sal='pm',ancho=420,alto=330,muestras=8,escala=.4,centro=[0,.05,.03],mallas=mallas,vistas=vistas),open(S+'/r/pm_t.json','w'),default=float)
