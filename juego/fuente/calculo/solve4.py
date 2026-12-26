import json,numpy as np
from scipy.optimize import least_squares
from scipy.ndimage import gaussian_filter1d as gf
from scipy.spatial.transform import Rotation as Rot, Slerp
z=np.load('/tmp/tj/trile_cruce/vidihand_take.npz');T=z['tracked'];HC=z['hand_camera'].astype(float)[:,:,[0,13,14,15,16,1,2,3,17,4,5,6,18,10,11,12,19,7,8,9,20]];K=z['K'][0].astype(float)
D=json.load(open('/tmp/tj/trile_cruce/remy_rig.json'));cf=json.load(open('cupfit.json'))
PRE=12;NV=120;POST=16;N=PRE+NV+POST
S=.171/325;Y0=.43;ZT=-.3413;CU,CV=476.5,310.;RC=.171/2
unit=lambda v:v/np.linalg.norm(v)
ss=lambda u:(lambda u:u*u*(3-2*u))(np.clip(u,0,1))
# ---------- esqueleto
W=np.array(D['W']);SC=np.linalg.norm(W[:3,0]);WR=W[:3,:3]/SC;B={}
for n in D['order']:
    b=D['bones'][n];r=np.array(b['rest']);p=np.array(b['pose']);k=n.split(':')[1]
    B[k]=dict(par=b['parent'].split(':')[1] if b['parent'] else None,R=WR@r[:3,:3],P=(W@r)[:3,3],L=b['len']*SC,pR=WR@(p[:3,:3]/np.linalg.norm(p[:3,0])),pP=(W@p)[:3,3])
SHIFT=0.038
for _n in('Left','Right'):
    _h,_e=B[_n+'Hand'],B[_n+'ForeArm'];_h['P']=_h['P']+unit(_h['P']-_e['P'])*SHIFT
FN=['Thumb','Index','Middle','Ring','Pinky']
MJ={'Thumb':[1,2,3,4],'Index':[5,6,7,8],'Middle':[9,10,11,12],'Ring':[13,14,15,16],'Pinky':[17,18,19,20]}
def frame(w,i,m,r,p):
    y=unit((i+m+r+p)/4-w);x=i-p;x=unit(x-y*(x@y));return np.c_[x,y,np.cross(x,y)]
SIDE={'R':('Right',1),'L':('Left',0)}
RF={}
for s,(nm,k) in SIDE.items():
    h=B[nm+'Hand'];F=frame(h['P'],*[B[f'{nm}Hand{f}1']['P'] for f in FN[1:]])
    RF[s]=dict(F=F,h=h,base={f:F.T@(B[f'{nm}Hand{f}1']['P']-h['P']) for f in FN},dir={f:[F.T@unit(B[f'{nm}Hand{f}{j+1}']['P']-B[f'{nm}Hand{f}{j}']['P']) for j in(1,2,3)] for f in FN},
      len={f:[np.linalg.norm(B[f'{nm}Hand{f}{j+1}']['P']-B[f'{nm}Hand{f}{j}']['P']) for j in(1,2,3)] for f in FN})
CAMR=np.diag([1.,-1.,-1.])
M={}
for s,(nm,k) in SIDE.items():
    idx=np.flatnonzero(T[:,k]);P=HC[idx,k]@CAMR
    Fr=np.array([frame(q[0],q[5],q[9],q[13],q[17]) for q in P])
    q=Rot.from_matrix(Fr).as_quat()
    for i in range(1,len(q)):
        if q[i]@q[i-1]<0:q[i]*=-1
    q=gf(q,1.5,axis=0);Fr=Rot.from_quat(q).as_matrix()
    dirs={f:gf(np.array([[Fr[i].T@unit(P[i][MJ[f][j+1]]-P[i][MJ[f][j]]) for j in range(3)] for i in range(len(P))]),1.5,axis=0) for f in FN}
    pc=HC[idx,k,0]@K.T;uv=gf(pc[:,:2]/pc[:,2:]*(1280/960),1.,axis=0)
    M[s]=dict(idx=idx,F=Fr,dirs=dirs,uv=uv)
# ---------- vasos
fr=np.arange(NV);C0=np.array([CU,CV])
def ang(c,lo,hi,sgn):
    a=np.array([np.degrees(np.arctan2(-(cf[i][c][1]-CV),cf[i][c][0]-CU))%360 for i in range(NV)]);return a
ab=ang('azul',0,180,1);ab[ab>270]-=360
ar=ang('rojo',180,360,1)-180;ar[ar<-90]+=360
ph=ab.copy();ph[:42]=0;ph[88:]=180
phr=ar.copy();phr[:43]=0;phr[88:]=180
phr=np.where((fr>=54)&(fr<=62),np.nan,phr);g=~np.isnan(phr);phr=np.interp(fr,fr[g],phr[g])
def clean(a):
    a=np.maximum.accumulate(np.clip(gf(a,2.),0,180));a=(a-a[38])/(a[94]-a[38])*180;a[:39]=0;a[94:]=180;return np.maximum.accumulate(np.clip(a,0,180))
ph=clean(ph);phr=clean(phr);print('desfase max entre vasos (grados)',round(float(abs(ph-phr).max()),1))
Xc=-.171/2
def cup(c,i):
    a=np.radians(ph[i] if c=='azul' else phr[i]+180);return np.array([Xc+RC*np.cos(a),Y0+RC*np.sin(a),ZT])
def rc(h):return np.interp(h,[0,.018,.049,.080,.102],[.0385,.0355,.0327,.0292,.0275])
# ---------- agarre rigido
HOLD={'R':(20,98,'rojo'),'L':(38,98,'azul')};ZW={'R':(.040,.066),'L':(.088,.152)}
def chain(s,f,dirs):
    p=[RF[s]['base'][f]]
    for d,l in zip(dirs,RF[s]['len'][f]):p.append(p[-1]+d*l)
    return np.array(p)
def bend(s,f,dirs,x):
    # x: curvatura base, media, punta, apertura
    out=[];R=np.eye(3)
    for j in range(3):
        ax=np.array([1.,0,0]) if f!='Thumb' else unit(np.cross(dirs[0],dirs[2]) if np.linalg.norm(np.cross(dirs[0],dirs[2]))>.05 else np.array([0,0,1.]))
        if s=='R' and f!='Thumb': pass
        r=Rot.from_rotvec(ax*x[j]).as_matrix()
        if j==0:r=Rot.from_rotvec(np.array([0,0,1.])*x[3]).as_matrix()@r
        R=R@r if False else r@R
        out.append(R@dirs[j])
    return out
GR={}
for s in 'RL':
    a,b,c=HOLD[s];m=M[s];sel=(m['idx']>=a+2)&(m['idx']<=b-2)
    yaw=np.arctan2(m['F'][:,1,1],m['F'][:,0,1])
    F0=Rot.from_matrix(np.array([Rot.from_euler('z',-t).as_matrix()@F for t,F in zip(yaw[sel],m['F'][sel])])).mean().as_matrix()
    d0={f:[unit(v) for v in m['dirs'][f][sel].mean(0)] for f in FN}
    zt,zw=ZW[s]
    def geo(x):
        c=x[:2];w=x[2];ds={f:bend(s,f,d0[f],x[3+4*i:7+4*i]) for i,f in enumerate(FN)}
        Fz=Rot.from_rotvec([x[23],x[24],0]).as_matrix()@F0;P={f:chain(s,f,ds[f])@Fz.T+[0,0,w] for f in FN};return c,w,ds,P,Fz
    def res(x):
        c,w,ds,P,_=geo(x);e=[]
        for f in FN:
            p=P[f];dd=np.hypot(p[:,0]-c[0],p[:,1]-c[1])-rc(p[:,2])
            e.append(((dd[3]-.0075)*(400 if f!='Pinky' else 150)))
            pts=np.r_[p,(p[1:]+p[:-1])/2];q=np.hypot(pts[:,0]-c[0],pts[:,1]-c[1])-rc(pts[:,2])
            e+=list(np.minimum(q-.0085,0)*400)
            e+=list(np.minimum(p[:,2]-.012,0)*400);e.append((p[3,2]-zt)*(40 if f!='Pinky' else 15))
        th=P['Thumb'][3,:2]-c;mi=(P['Middle'][3,:2]+P['Index'][3,:2])/2-c
        e.append((unit(th)@unit(mi)+.9)*3);e.append((w-zw)*120);e.append(max(P['Thumb'][3,2]-.088,0)*400);e+=list(x[23:]*3.)
        # muneca (origen) fuera del vaso, palma cerca
        e+=list(x[3:23]*np.tile([1.,1.2,1.5,2.5],5)*.8)
        return np.array(e,float)
    best=None
    for r0 in(.09,.11,.13):
        for t0 in(-.5,0,.5):
            x0=np.zeros(25);x0[:2]=[r0,t0*.05];x0[2]=zw
            o=least_squares(res,x0,bounds=(np.r_[-.2,-.2,.03,np.full(20,-1.1),[-.6,-.6]],np.r_[.2,.2,.2,np.full(20,1.1),[.6,.6]]))
            if best is None or o.cost<best.cost:best=o
    c_,w_,ds,P,Fz=geo(best.x);print('giro extra',np.degrees(best.x[23:]).round());GR[s]=dict(F0=Fz,c=c_,w=w_,ds=ds)
    print(s,'coste',round(best.cost,3),'vaso rel',c_.round(3),'altura muneca',round(w_,3));
    for f in FN:p=P[f];print('   ',f,'hueco punta mm',round(1000*(np.hypot(*(p[3,:2]-c_))-rc(p[3,2])),1),'z',p[3,2].round(3),'min mm',round(1000*min(np.hypot(*(q[:2]-c_))-rc(q[2]) for q in p),1))
json.dump({s:dict(F0=GR[s]['F0'].tolist(),c=GR[s]['c'].tolist(),w=GR[s]['w'],ds={f:[list(v) for v in GR[s]['ds'][f]] for f in FN}) for s in GR},open('grip.json','w'))


DEL={}
def dl(s,i):
    a,b=DEL[s];return a+(b-a)*ss((i-40)/24.)
def build_hands(D_):
    DEL.update(D_)
    # ---------- trayectorias de mano por fotograma de escena
    def wm(uv,h):return np.array([Xc+(uv[0]-CU)*S,Y0-(uv[1]-CV)*S,h])
    REST={'R':(np.array([.315,.26,ZT+.05]),92.),'L':(np.array([-.31,.27,ZT+.05]),83.)}
    def restF(s,yaw):
        y=np.array([np.cos(np.radians(yaw)),np.sin(np.radians(yaw)),-.06]);y=unit(y);x=np.array([y[1],-y[0],0])*(-1 if s=='R' else 1);x=unit(x);return np.c_[x,y,np.cross(x,y)]
    flat={f:[unit(np.array([v[0],v[1],v[2]-.12*(j+1)])) if f!='Thumb' else v for j,v in enumerate(RF['R']['dir'][f])] for f in FN}
    OUT=[]
    Hd={}
    for s in 'RL':
        a,b,c=HOLD[s];m=M[s];g=GR[s];idx=m['idx']
        yaw=np.unwrap(np.arctan2(m['F'][:,1,1],m['F'][:,0,1]));yaw=gf(yaw,2.);Y=lambda i:np.interp(i,idx,yaw)+dl(s,i)
        def grip(i):
            Rz=Rot.from_euler('z',Y(i)).as_matrix();cu=cup(c,int(np.clip(i,0,NV-1)))
            return cu+np.r_[(Rz@np.r_[-g['c'],0])[:2],g['w']],Rz@g['F0']
        Pg0,_=grip(a);Pg1,_=grip(b)
        off0=Pg0-wm(m['uv'][list(idx).index(a)],Pg0[2]);off1=Pg1-wm(m['uv'][list(idx).index(b)],Pg1[2])
        i0,i1=idx[0]+2,idx[-1]-2;P=np.zeros((N,3));F=np.zeros((N,3,3));dd={f:np.zeros((N,3,3)) for f in FN}
        RP,ry=REST[s];RFm=restF(s,ry)
        dr={f:[unit(np.array([v[0],v[1],v[2]-(.03*(j+1) if f!='Thumb' else .05)])) for j,v in enumerate(RF[s]['dir'][f])] for f in FN}
        for n in range(N):
            i=n-PRE
            ii=int(np.clip(i,i0,i1));j=list(idx).index(ii)
            if a<=i<=b:p,Fm=grip(i);d=g['ds']
            else:
                before=i<a;k0=a if before else b;off=off0 if before else off1
                t=abs(ii-k0)/abs((i0 if before else i1)-k0)
                lift=.035*np.sin(np.pi*min(t,1))+(.03*np.sin(np.pi*min(t,1)) if (s=='L' and before) else 0)
                pm=wm(m['uv'][j],0)+off*(1-ss(min(abs(ii-k0)/14,1)));pm[2]=ZT+g['w']+lift
                if before and s=='R':
                    pm[2]+=-lift+.078*ss(abs(i-k0)/7.5)*(1-ss((abs(i-k0)-13)/7));cu=cup(c,k0);o_=unit((Pg0-cu)*[1,1,0]);e_=ss(abs(i-k0)/7)*(1-ss((abs(i-k0)-10)/8))
                    base=Pg0+o_*.03*ss((abs(i-k0)-1)/6);pm=pm*(1-e_)+np.r_[base[:2],pm[2]]*e_ if abs(i-k0)>7 else np.r_[base[:2],pm[2]]
                w=ss(min(abs(i-k0)/6,1))      # 0 = agarre, 1 = mocap
                _,Fg=grip(k0)
                Fm=Slerp([0,1],Rot.from_matrix([Fg,Rot.from_euler('z',dl(s,k0)*(1-ss(abs(i-k0)/16))).as_matrix()@m['F'][j]]))(w).as_matrix();p=pm
                d={f:[unit((1-w)*g['ds'][f][q]+w*(m['dirs'][f][j][q])) for q in range(3)] for f in FN}
                # abrir la mano en el acercamiento / retirada
                o=w*.0
                r=ss((i0-i)/(i0+PRE)) if before else ss((i-i1)/(NV+POST-1-i1))
                if r>0:
                    p=p*(1-r)+RP*r+([.02*np.sin(np.pi*r),-.07*np.sin(np.pi*r),(.13 if s=='R' else .03)*np.sin(np.pi*r)] if before else [0,0,.03*np.sin(np.pi*r)]);Fm=Slerp([0,1],Rot.from_matrix([Fm,RFm]))(r).as_matrix()
                    d={f:[unit((1-r)*d[f][q]+r*dr[f][q]) for q in range(3)] for f in FN}
            P[n]=p;F[n]=Fm
            for f in FN:dd[f][n]=np.array(d[f])
        # suavizado fuera del agarre (dentro ya es rigido)
        hold=np.zeros(N,bool);hold[PRE+a:PRE+b+1]=True
        Ps=gf(P,2.,axis=0);wt=gf((~hold).astype(float),1.2);wt[hold]=0;P=P*(1-wt[:,None])+Ps*wt[:,None]
        Hd[s]=dict(P=P,F=F,d=dd)
    # ninguna falange por debajo de la mesa
    for s in 'RL':
        a,b,_=HOLD[s];up=np.zeros(N)
        for n in range(N):
            lo=min((Hd[s]['P'][n]+chain(s,f,Hd[s]['d'][f][n])@Hd[s]['F'][n].T)[:,2].min() for f in FN)-ZT
            if not(PRE+a<=n<=PRE+b):up[n]=max(0,.009-lo)
        Hd[s]['P'][:,2]+=np.maximum(up,gf(up,2.)*((np.arange(N)<PRE+a-3)|(np.arange(N)>PRE+b+3)))

    return Hd

def poledir(u,phi,sg):
    # phi=0: codo hacia fuera en horizontal; phi>0: hacia abajo
    o=np.array([sg*1.,0,0]);o=unit(o-u*(o@u));d=np.array([0,0,-1.]);d=d-u*(d@u);d=unit(d-o*(d@o));return o*np.cos(phi)+d*np.sin(phi)
GRID=np.radians(np.arange(-40,121,4.))
def elbows(s,Hd):
    nm='Right' if s=='R' else 'Left';sg=1 if s=='R' else -1;S0=B[nm+'Arm']['pP'];la=np.linalg.norm(B[nm+'ForeArm']['P']-B[nm+'Arm']['P']);lf=np.linalg.norm(B[nm+'Hand']['P']-B[nm+'ForeArm']['P'])
    E=np.zeros((N,len(GRID),3))
    for n in range(N):
        v=Hd[s]['P'][n]-S0;L=min(np.linalg.norm(v),(la+lf)*.999);u=unit(v);ca=(la**2+L**2-lf**2)/(2*la*L)
        for g,p in enumerate(GRID):E[n,g]=S0+u*la*ca+poledir(u,p,sg)*la*np.sqrt(max(1-ca*ca,0))
    return S0,E
def segs(p,q,r,t,m=9):
    x=np.linspace(0,1,m)[:,None];return np.linalg.norm((p+(q-p)*x)[:,None]-(r+(t-r)*x)[None],axis=2).min()
def path(s,Hd,other=None,full=True):
    S0,E=elbows(s,Hd);C=np.zeros(E.shape[:2]);sg=1 if s=='R' else -1;BD=np.zeros(E.shape[:2]+(2,))
    for n in range(N):
        P=Hd[s]['P'][n];F=Hd[s]['F'][n];d=(P-E[n])@F;d/=np.linalg.norm(d,axis=1)[:,None]
        fl=np.degrees(np.arctan2(d[:,2],d[:,1]));dv=np.degrees(np.arctan2(d[:,0],d[:,1]));BD[n]=np.c_[fl,dv]
        z=E[n][:,2]-ZT;C[n]=(fl/14)**2+(dv/11)**2+(np.maximum(z-.10,0)/.025)**2+(np.maximum(.056-z,0)/.005)**2
        C[n]+=(np.maximum(.24-sg*E[n][:,0],0)/.03)**2*(E[n][:,1]<.16)
        if full:
            i=int(np.clip(n-PRE,0,NV-1))
            for g in range(len(GRID)):
                x=np.linspace(0,1,15)[:,None];A=E[n,g]+(P-E[n,g])*x
                for cn in(cup('rojo',i),cup('azul',i),np.array([.171,Y0,ZT])):
                    own=(cn[:2]==cup('rojo' if s=='R' else 'azul',i)[:2]).all()
                    if own:continue
                    r=np.hypot(A[:,0]-cn[0],A[:,1]-cn[1]);h=A[:,2]-ZT;pen=np.minimum(np.maximum(.074-r,0),np.maximum(.142-h,0)).max();C[n,g]+=(pen/.004)**2
                if other is not None:
                    O,PO=other[n];kn=PO+Hd['R']['F'][n]@np.array([0,.085,0]);m=min(segs(E[n,g],P,O,PO),segs(E[n,g],P,PO,kn));C[n,g]+=(max(.082-m,0)/.003)**2
    G=len(GRID);dg=(GRID[:,None]-GRID[None])/np.radians(4);W2=dg**2*.6;cost=C[0].copy();bk=np.zeros((N,G),int)
    for n in range(1,N):
        t=cost[:,None]+W2;bk[n]=t.argmin(0);cost=t.min(0)+C[n]
    k=int(cost.argmin());tot=cost.min();ks=[k]
    for n in range(N-1,0,-1):k=bk[n,k];ks.append(k)
    ks=np.array(ks[::-1]);return tot,gf(GRID[ks],2.5),E[np.arange(N),ks],BD[np.arange(N),ks]

from malla import *
MM=Malla(B,SHIFT)
def cuerpo(Hd,PHI):
    global quats,J,reach,prevq
    # ---------- cuerpo: IK de dos huesos
    def aim(R,frm,to):
        r,_=Rot.align_vectors([to],[frm]);ax=np.cross(frm,to);n=np.linalg.norm(ax)
        if n<1e-9:return R
        return Rot.from_rotvec(ax/n*np.arctan2(n,frm@to)).as_matrix()@R
    CROSS=lambda n:ss((n-PRE-26)/10)*(1-ss((n-PRE-64)/14))
    quats={};J={s:[] for s in 'RL'};reach=[]
    prevq={}
    for n in range(N):
        for s,(nm,k) in SIDE.items():
            sh,ua,fa,ha=(B[nm+x] for x in('Shoulder','Arm','ForeArm','Hand'))
            Pw=Hd[s]['P'][n];Fm=Hd[s]['F'][n]
            S0=ua['pP'].copy();la=np.linalg.norm(fa['P']-ua['P']);lf=np.linalg.norm(ha['P']-fa['P'])
            v=Pw-S0;L=np.linalg.norm(v);reach.append(L/(la+lf));L_=min(L,(la+lf)*.999);u=v/L
            sg=1 if s=='R' else -1
            pole=poledir(u,PHI[s][n],sg);ca=(la**2+L_**2-lf**2)/(2*la*L_);E=S0+u*la*ca+pole*la*np.sqrt(max(1-ca*ca,0))
            de=unit(E-S0);dw=unit(Pw-E)
            # orientaciones con giro minimo respecto a la pose de reposo relativa al padre
            Rs=sh['pR'];R1=Rs@sh['R'].T@ua['R'];R1=aim(R1,R1@ua['R'].T@unit(fa['P']-ua['P']),de)
            R2=R1@ua['R'].T@fa['R'];R2=aim(R2,R2@fa['R'].T@unit(ha['P']-fa['P']),dw)
            Rh=Fm@RF[s]['F'].T@ha['R']
            # la mitad del giro de la mano la absorbe el antebrazo
            Rn=R2@fa['R'].T@ha['R'];q=Rot.from_matrix(Rh@Rn.T).as_quat();q=q if q[3]>=0 else -q
            tw=2*np.arctan2(q[:3]@dw,q[3]);tw=(tw+np.pi)%(2*np.pi)-np.pi;R2=Rot.from_rotvec(dw*tw*.5).as_matrix()@R2
            mats={nm+'Arm':(R1,Rs,sh),nm+'ForeArm':(R2,R1,ua),nm+'Hand':(Rh,R2,fa)}
            for f in FN:
                Rp,pb=Rh,ha
                for j in(1,2,3):
                    bn=f'{nm}Hand{f}{j}';b=B[bn];R=Rp@pb['R'].T@b['R'];nx=B[f'{nm}Hand{f}{j+1}']
                    R=aim(R,R@b['R'].T@unit(nx['P']-b['P']),unit(Fm@Hd[s]['d'][f][n][j-1]));mats[bn]=(R,Rp,pb);Rp,pb=R,b
            for bn,(R,Rp,pb) in mats.items():
                b=B[bn];q=Rot.from_matrix((Rp@pb['R'].T@b['R']).T@R).as_quat()[[3,0,1,2]]
                if bn in prevq and prevq[bn]@q<0:q=-q
                prevq[bn]=q;quats.setdefault(bn,[]).append(q.tolist())
            tips=[Pw+Fm@chain(s,f,Hd[s]['d'][f][n]).T[:,q] for f in FN for q in(1,2,3)]
            J[s].append([S0,E,Pw]+tips)

    J={s:np.array(J[s]) for s in J}
    return quats

YEL=[Xc+.171*1.5,Y0,ZT]
def sol(p):
    dR0,dR1,dL0,dL1=np.radians(p);Hd=build_hands({'R':(dR0,dR1),'L':(dL0,dL1)});PHI={}
    tR,PHI['R'],ER,bR=path('R',Hd);tL,PHI['L'],EL,bL=path('L',Hd,[(ER[n],Hd['R']['P'][n]) for n in range(N)])
    q=cuerpo(Hd,PHI);return Hd,PHI,q,bR,bL
def medir(q,step):
    R={}
    for n in range(0,N,step):
        i=int(np.clip(n-PRE,0,NV-1));o=MM.check({b:q[b][n] for b in q},{'A':cup('rojo',i),'B':cup('azul',i),'C':YEL},ZT)
        for k,v in o.items():R.setdefault(k,[]).append(v)
    return {k:np.array(v) for k,v in R.items()}
def nota(p,step=6):
    Hd,PHI,q,bR,bL=sol(p);R=medir(q,step);e=0
    for k in R:
        if k in('sep',):continue
        e+=(np.maximum(R[k]-(.004 if k in('AD','BI') else .0005),0)/.002).sum()
    h=slice(PRE+20,PRE+98);bend=np.abs(np.r_[bR[h],bL[h]]).mean(0);pk=np.abs(np.r_[bR[h],bL[h]]).max(0)
    return e*1.+bend.sum()*.8+pk.sum()*.25,e,bend.round(),pk.round(),{k:round(float(v.max()*1000),1) for k,v in R.items() if k!='sep' and v.max()>.001}
