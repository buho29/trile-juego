# Mano relajada sobre la mesa (la derecha; la izquierda es su reflejo) y manos abiertas para coger y soltar el vaso
import sys,json,time
sys.stdout.reconfigure(encoding='utf-8')
from mano_torch import *
np.set_printoptions(precision=1,suppress=True);m=Mano('Right');B=16;its=260;g=torch.Generator().manual_seed(2);rn=lambda *s:torch.randn(*s,generator=g)
# palma hacia abajo, dedos hacia delante (y): ejes x=y×z con z=(0,0,-1)
R0=torch.stack([T([-1.,0,0]),T([0,1.,0]),T([0,0,-1.])],1);R0=torch.linalg.qr(R0)[0]*1.;R0=torch.stack([torch.linalg.cross(T([0,1.,0]),T([0,0,-1.])),T([0,1.,0]),T([0,0,-1.])],1)
h0=T([.040]);z=(h0+rn(B)*.004).requires_grad_();d=(rn(B,2)*.1).requires_grad_();a=(T([[12,-8,8,12,14],[2,14,24,12,0],[0,14,26,13,0],[-1,16,26,13,0],[-3,18,26,12,0]])[None]+rn(B,5,5)*6).requires_grad_()
LO=T([[-45,-45,-45,-8,-12]]+[[-12,-12,2,0,0]]*4);HI=T([[45,45,45,48,60]]+[[14,85,85,58,0]]*4);sm=lambda x,t=1.:-torch.logsumexp(-x/t,1)*t+1.39*t
def coste(z,d,a,det=False):
    n=len(z);Rh=exp(torch.cat([d,torch.zeros(n,1)],1))@R0;p=torch.stack([torch.zeros(n),torch.zeros(n),z],1);V,J,R=m.piel(p,Rh,a);h=V[...,2]*1000;C={}
    C['mesa']=(torch.relu(.3-h)**2).sum(1)*.5;y=torch.stack([sm(h[:,m.yemas[f]]) for f in range(5)],1);C['yemas']=((y-.4)**2*T([.5,1,1,1,1])).clamp(max=200).sum(1)*.6
    t=torch.nonzero((m.W[:,0]>.6)&(m.V[:,1]<.035)&(m.V[:,1]>.0))[:,0];C['talon']=(sm(h[:,t])-3.)**2*.12
    fl=a[:,1:];C['natural']=(((fl-T([0,16,27,13,0]))/T([5.,12.,14.,10.,9.]))**2).sum((1,2))*.8+(((fl[:,1:,1:4]-fl[:,:-1,1:4]-T([1.5,0,0]))/T([6.,8.,8.]))**2).sum((1,2))*.8+((a[:,0,:3]/T([20.,16.,20.]))**2).sum(1)+(((a[:,0,3]-12)/12)**2+((a[:,0,4]-14)/14)**2)
    C['huecos']=huecos(m,J);C['giro']=((d/.2)**2).sum(1);C['alto']=((z*1000-41)/5)**2;C['lim']=((torch.relu(LO-a)+torch.relu(a-HI))/3).pow(2).sum((1,2));t=sum(C.values());return (t,C,V,y,Rh) if det else t
op=torch.optim.Adam([dict(params=[z]),dict(params=[d]),dict(params=[a])]);sch=torch.optim.lr_scheduler.OneCycleLR(op,[.001,.02,2.],total_steps=its,pct_start=.2);t0=time.time()
for i in range(its):op.zero_grad();t=coste(z,d,a);t.sum().backward();op.step();sch.step()
with torch.no_grad():t,C,V,y,Rh=coste(z,d,a,True)
b=int(t.argmin());print('mesa',t.sort()[0][:5].numpy(),{k:round(float(v[b]),1) for k,v in C.items()},'muñeca a',round(float(z[b])*1000,1),'giro',np.degrees(d[b].detach().numpy()),'yemas',y[b].numpy(),f'{time.time()-t0:.0f}s');print(a[b].detach().numpy().round().tolist())
json.dump(dict(z=float(z[b]),Rh=Rh[b].tolist(),ang=a[b].tolist()),open(S+'/r/mesa.json','w'));np.savez(S+'/r/mesa_a.npz',V=V[b].numpy(),F=m.F)
mallas=[dict(npz=S+'/r/mesa_a.npz',nombre='mesa_a',color=(.85,.60,.46)),dict(npz=S+'/r/mesa_v.npz',nombre='mesa',color=(.05,.2,.13)),dict(npz=S+'/r/vaso_v.npz',nombre='vaso',color=(.55,.04,.03),rug=.35)];vistas=[dict(cam=[.25*np.sin(np.radians(k))*1.9,.07+.25*np.cos(np.radians(k))*1.9,.20],mira=[0,.07,.02],fov=26,nombre=f'mesa {k}',ver=['mesa_a','mesa']) for k in(0,60,-60,150)]
# manos abiertas: desde el agarre, los dedos se estiran y el pulgar se aparta; se ve con la muñeca donde la separa el enlace
for lado in('Right','Left'):
    M=Mano(lado);G=json.load(open(S+f'/r/conj_{lado}.json'));A=np.array(G['ang']);O=A.copy();O[1:,1]-=[32,34,40,42];O[1:,2]-=[22,12,2,0];O[1:,3]-=[12,6,0,0];O[1:,1:4]=np.maximum(O[1:,1:4],[-6,8,4]);O[1:,0]*=.4
    # el pulgar: el giro en la base que más lo aleja del vaso
    best=None;p=T(G['p'])[None];Rh=T(G['Rh'])[None]
    for ax in np.vstack([np.eye(3),-np.eye(3),(np.array(np.meshgrid([-1,1],[-1,1],[-1,1])).reshape(3,-1).T)/3**.5]):
        o=O.copy();o[0,:3]=A[0,:3]+ax*38;o[0,3]=max(A[0,3]-4,0);o[0,4]=max(A[0,4],4)
        with torch.no_grad():V,J,_=M.piel(p,Rh,T(o)[None]);D=dvaso(V)*1000;i=M.W[:,1:4].sum(1)>.6;e=float(D[0,i].min());s=float((J[0,0,3]-J[0,1,0]).norm()*1000)
        if best is None or e>best[0]:best=(e,o,V,s)
    e,o,V,s=best;print(lado,'abierta: pulgar a',round(e,1),'mm del vaso; los demás a',round(float(D[0,M.W[:,4:16].sum(1)>.6].min()),1));json.dump(dict(ang=o.tolist()),open(S+f'/r/abierta_{lado}.json','w'));np.savez(S+f'/r/abierta_{lado}.npz',V=V[0].numpy(),F=M.F);mallas.append(dict(npz=S+f'/r/abierta_{lado}.npz',nombre='ab_'+lado,color=(.85,.60,.46)))
    vistas+=[dict(cam=[.55*np.cos(np.radians(k)),.55*np.sin(np.radians(k)),.2],mira=[.02,0,.06],fov=28,nombre=f'abierta {lado} {k}',ver=['ab_'+lado,'vaso','mesa']) for k in((110,-55) if lado=='Right' else (-110,55))]
json.dump(dict(sal='me',ancho=380,alto=330,muestras=8,escala=.4,centro=[0,.05,.03],mallas=mallas,vistas=vistas),open(S+'/r/me_t.json','w'),default=float)
