# Agarre y mano cerrada sobre la bola, con la misma muñeca: python conjunto.py Right|Left [comienzos] [vueltas]
import sys,json,time
sys.stdout.reconfigure(encoding='utf-8')
from mano_torch import *
lado=sys.argv[1];m=Mano(lado);np.set_printoptions(precision=1,suppress=True)
NOM={'Right':dict(R=[[-.183,-.849,-.496],[-.516,.512,-.687],[.837,.130,-.532]],p=(.110,0,.066),alto=(.046,.060,.044,.032,.020),ang0=[[0,0,0,10,15],[0,35,35,15,0],[0,35,35,15,0],[0,38,35,15,0],[0,40,30,15,0]],q=[[0,45,92,45],[0,45,88,45]]),
     'Left':dict(R=[[.370,-.890,-.266],[-.639,-.452,.622],[-.674,-.060,-.736]],p=(.092,0,.148),alto=(.084,.094,.082,.076,.072),ang0=[[20,10,30,20,5],[0,38,35,20,0],[0,38,35,20,0],[0,45,25,15,0],[0,50,20,12,0]],q=[[8,70,75,40],[5,65,75,40]])}[lado]
R0=T(NOM['R']);U,_,Vt=torch.linalg.svd(R0);R0=U@Vt;p0=T(NOM['p']);alto=T(NOM['alto']);a0=T(NOM['ang0']);RB=12.5
B=int(sys.argv[2]) if len(sys.argv)>2 else 24;its=int(sys.argv[3]) if len(sys.argv)>3 else 350;g=torch.Generator().manual_seed(7)
W=m.W;palma=torch.nonzero((W[:,0]>.5)&(m.V[:,1]>.01)&(m.N[:,2]>.1))[:,0];np_=m.N[palma]
gr=lambda f,js:sum(((W[:,1+3*f+j]>.4)&(m.N@m.A[f,j][:,2]>.45)) for j in js).bool()
ded=torch.nonzero(W[:,10:16].sum(1)>.6)[:,0];pad={f:torch.nonzero((W[:,1+3*f:4+3*f].sum(1)>.6)&gr(f,range(3)))[:,0] for f in(3,4)};pad2={f:torch.nonzero((W[:,2+3*f:4+3*f].sum(1)>.8)&gr(f,(1,2)))[:,0] for f in(3,4)}
rn=lambda *s:torch.randn(*s,generator=g)
p=(p0+rn(B,3)*T([.012,.012,.005])).requires_grad_();d=(rn(B,3)*.2).requires_grad_();a=(a0[None]+rn(B,5,5)*T([12,12,12,12,8])).requires_grad_();q=(T(NOM['q'])[None]+rn(B,2,4)*T([4,14,12,12])).requires_grad_();c=(T([-24.*m.sg,62,32])/1000+rn(B,3)*.005).requires_grad_()
LO=T([[-45,-45,-45,-8,-12]]+[[-12,-12,2,0,0]]*4);HI=T([[45,45,45,48,60]]+[[14,85,85,58,0]]*4);LQ=T([[-10,-5,0,0]]*2);HQ=T([[16,95,108,78]]*2)
h=lambda x:torch.where(x.abs()<4,x**2/4,2*x.abs()-4);sm=lambda x,t=.7:-torch.logsumexp(-x/t,1)*t
def coste(p,d,a,q,c,det=False):
    n=len(p);Rh=R0@exp(d);V,J,R=m.piel(p,Rh,a);D=dvaso(V)*1000;C={}
    dentro=torch.relu(-D-.6);C['vaso']=(dentro**2).sum(1)*.35+dentro.amax(1)**2*1.5;C['mesa']=(torch.relu(3.-V[...,2]*1000)**2).sum(1)*.02
    y=torch.stack([sm(D[:,m.yemas[f]],1.)+1.39 for f in range(5)],1);ms=torch.stack([sm(D[:,m.medias[f]],1.5)+2.08 for f in range(5)],1);k=y+.3
    C['yemas']=(T([3,2.2,2.2,1.6,.7])*h(k)).sum(1)*2.2;C['medias']=(T([.0,.5,.5,.4,.15])*torch.relu(ms-2.).clamp(max=25)).sum(1)*.5
    tip=J[:,:,3];e_=tip[...,:2]/tip[...,:2].norm(dim=2,keepdim=True);fm=e_[:,1]+e_[:,2];fm=fm/(fm.norm(dim=1,keepdim=True)+1e-6);C['opone']=((e_[:,0]*fm).sum(1)+.96).clamp(min=0)*70
    C['alto']=(T([1.,1.,1.,.7,.4])*((tip[...,2]-alto)*1000/6)**2).sum(1)*.35
    nn=[]
    for f in range(5):z=torch.einsum('bij,bj->bi',Rh,(R[f][2]).expand(n,3,3)[:,:,2]);w=J[:,f,2:].mean(1);nn.append((z*torch.cat([-w[:,:2]/w[:,:2].norm(dim=1,keepdim=True),torch.zeros(n,1)],1)).sum(1))
    C['cara']=(T([1.6,1,1,.8,.4])*torch.relu(.93-torch.stack(nn,1))).sum(1)*26
    C['muneca']=((d/.22)**2).sum(1)*1.2+(((p-p0)*1000/T([14,12,6]))**2).sum(1)*.8;C['huecos']=huecos(m,J)*.9
    fl=a[:,1:];C['natural']=(((fl[:,:,3]-.62*fl[:,:,2]-2)/10)**2).sum(1)*.7+(((fl[:,1:,1:4]-fl[:,:-1,1:4])/T([11.,13.,11.]))**2).sum((1,2))*.55+((fl[:,:,0]/6)**2).sum(1)*.5+((a[:,0,:3]/T([24.,16.,24.]))**2).sum(1)*.8+(((a[:,0,3]-14)/16)**2+((a[:,0,4]-20)/18)**2)*.5
    C['lim']=((torch.relu(LO-a)+torch.relu(a-HI))/3).pow(2).sum((1,2))
    # ---- cerrada, con la bola
    a2=torch.cat([a[:,:3],torch.cat([q,torch.zeros(n,2,1)],2)],1);w,J2,_=m.piel(p,Rh,a2);D2=dvaso(w)*1000;cw=torch.einsum('bij,bj->bi',Rh,c)+p;loc=torch.einsum('bji,bnj->bni',Rh,w-p[:,None])
    db=(w-cw[:,None]).norm(dim=2)*1000;C['2 bola en piel']=(torch.relu(12.2-db)**2).sum(1)*.6
    C['2 toca']=(h(sm(db[:,palma])-RB+.6)*2.5+h(sm(db[:,pad[3]])-RB+.6)*2+h(sm(db[:,pad[4]])-RB+.6)*1.4)*1.6
    e=0
    for f in(3,4):v=loc[:,pad2[f]];X=torch.cdist(v,m.V[palma][None].expand(n,-1,-1));k2=X.argmin(2);s=((v-m.V[palma][k2])*np_[k2]).sum(2)*1000;e=e+((torch.relu(.8-s)*(X.gather(2,k2[...,None])[...,0]<.02))**2).sum(1)
    C['2 palma']=e*.12
    X=torch.cdist(c[:,None],m.V[palma][None].expand(n,-1,-1))[:,0];kk=X.topk(8,dim=1,largest=False).indices;sb=((c[:,None]-m.V[palma][kk])*np_[kk]).sum(2)*1000;C['2 bola en palma']=(torch.relu(11.5-sb)**2).mean(1)*2
    C['2 vaso']=(torch.relu(.6-D2[:,ded])**2).sum(1)*.12;C['2 bola en vaso']=torch.relu(13.-dvaso(cw)*1000)**2*2;C['2 mesa']=(torch.relu(2.-w[:,ded,2]*1000)**2).sum(1)*.03+torch.relu(13-cw[:,2]*1000)**2
    C['2 huecos']=huecos(m,J2)*.7
    C['2 natural']=(((q[:,0]-q[:,1])/T([8,12,12,12]))**2).sum(1)*.8+((q[:,:,0]/7)**2).sum(1)*.4+(torch.relu(80-q[:,:,2])/14).pow(2).sum(1)*1.2+((q[:,:,3]-40)/18).pow(2).sum(1)*.5
    C['2 lim']=((torch.relu(LQ-q)+torch.relu(q-HQ))/3).pow(2).sum((1,2));C['2 sitio']=torch.relu(c[:,1]*1000-68)**2*.08+torch.relu(-(c[:,0]*m.sg)*1000-34)**2*.05
    t=sum(C.values());return (t,C,V,w,y,D,cw,D2) if det else t
t0=time.time();op=torch.optim.Adam([dict(params=[p]),dict(params=[d]),dict(params=[a]),dict(params=[q]),dict(params=[c])]);sch=torch.optim.lr_scheduler.OneCycleLR(op,[.0018,.03,2.4,2.6,.0014],total_steps=its,pct_start=.15)
for i in range(its):
    op.zero_grad();t=coste(p,d,a,q,c);t.sum().backward();op.step();sch.step()
    if i==its//2:
        with torch.no_grad():
            o=t.argsort();b=o[:B//3];r=o[B//3:];s=b[torch.randint(len(b),(len(r),),generator=g)]
            for x,k in((p,.004),(d,.07),(a,5.),(q,5.),(c,.002)):x[r]=x[s]+torch.randn(x[r].shape,generator=g)*k
with torch.no_grad():t,C,V,w,y,D,cw,D2=coste(p,d,a,q,c,True)
o=t.argsort();print(lado,'costes',t[o[:6]].numpy(),f'{time.time()-t0:.0f}s');b=int(o[0]);n_=lambda x:x[b].detach().numpy()
print('--',{k:round(float(v[b]),1) for k,v in C.items()});print('  muñeca mm',n_(p)*1000,'giro extra',np.degrees(n_(d)),'| dentro del vaso',round(float(-D[b].min()),1),'cerrada',round(float(-D2[b].min()),1));print('  ángulos',n_(a).round().tolist(),'yemas a',y[b].numpy());print('  cerrada',n_(q).round().tolist(),'bola',n_(c)*1000)
Rh=(R0@exp(d))[b];json.dump(dict(p=p[b].tolist(),Rh=Rh.tolist(),ang=a[b].tolist(),puno=q[b].tolist(),bola=c[b].tolist(),coste=float(t[b])),open(S+f'/r/conj_{lado}.json','w'))
th=np.linspace(0,np.pi,13);ph=np.linspace(0,2*np.pi,25)[:-1];BV=np.array([[np.sin(x)*np.cos(z),np.sin(x)*np.sin(z),np.cos(x)] for x in th for z in ph])*RB/1000;BF=np.array([[i*24+j,(i+1)*24+j,(i+1)*24+(j+1)%24,i*24+(j+1)%24] for i in range(12) for j in range(24)])
np.savez(S+f'/r/conj_{lado}_a.npz',V=n_(V),F=m.F);np.savez(S+f'/r/conj_{lado}_b.npz',V=n_(w),F=m.F);np.savez(S+f'/r/bola_{lado}.npz',V=BV+n_(cw),F=BF)
ce=[0,0,.06];cq=lambda az,al,r=.55:[r*np.cos(np.radians(az))*np.cos(np.radians(al)),r*np.sin(np.radians(az))*np.cos(np.radians(al)),.06+r*np.sin(np.radians(al))]
an=[(180,12),(110,18),(55,15),(-55,15)] if lado=='Right' else [(180,12),(-110,18),(-55,15),(55,15)]
json.dump(dict(sal='cj_'+lado,ancho=380,alto=350,muestras=8,escala=.4,centro=ce,mallas=[dict(npz=S+f'/r/conj_{lado}_{x}.npz',nombre='mano_'+x,color=(.85,.60,.46)) for x in 'ab']+[dict(npz=S+f'/r/bola_{lado}.npz',nombre='bola',color=(.9,.9,.85)),dict(npz=S+'/r/vaso_v.npz',nombre='vaso',color=(.55,.04,.03),rug=.35),dict(npz=S+'/r/mesa_v.npz',nombre='mesa',color=(.05,.2,.13))],vistas=[dict(cam=cq(k,l),mira=ce,fov=26,nombre=f'{lado} {x} {k}',ver=['mano_'+x,'vaso','mesa']+(['bola'] if x=='b' else [])) for x in 'ab' for k,l in an]),open(S+f'/r/cj_{lado}_t.json','w'))
