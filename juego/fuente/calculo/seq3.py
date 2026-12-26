import sys
exec(open('solve4.py').read())
from scipy.interpolate import PchipInterpolator as Pch
# ---------- toma 2
def toma(fn):
    z2=np.load(fn);T2=z2['tracked'];H2=z2['hand_camera'].astype(float)[:,:,[0,13,14,15,16,1,2,3,17,4,5,6,18,10,11,12,19,7,8,9,20]];M2={}
    for s,(nm,k) in SIDE.items():
        idx=np.flatnonzero(T2[:,k]);P=H2[idx,k]@CAMR;Fr=np.array([frame(q[0],q[5],q[9],q[13],q[17]) for q in P]);q=Rot.from_matrix(Fr).as_quat()
        for i in range(1,len(q)):
            if q[i]@q[i-1]<0:q[i]*=-1
        Fr=Rot.from_quat(gf(q,1.5,axis=0)).as_matrix();M2[s]=dict(idx=idx,F=Fr,yaw=gf(np.unwrap(np.arctan2(Fr[:,1,1],Fr[:,0,1])),2.))
    return M2
MS=[None,toma('/tmp/tj/trile_cruce_AC/vidihand_take.npz'),toma('/tmp/tj/trile_cruce_BC/vidihand_take.npz')]
c2=json.load(open('cupAC.json'));RY=205*S
def fase(c,flip):
    a=np.array([np.degrees(np.arctan2(-(c2[i][c][1]-309)/205,(c2[i][c][0]-637)/320)) for i in range(120)])-flip
    a=(a+90)%360-90
    if c=='rojo':a[53:63]=np.nan
    g=~np.isnan(a);a=np.interp(np.arange(120),np.flatnonzero(g),a[g]);a[:41]=0;a[96:]=180
    a=np.maximum.accumulate(np.clip(gf(a,2.),0,180));a=(a-a[38])/(a[98]-a[38])*180;a[:39]=0;a[98:]=180;return np.clip(a,0,180)
pY,pR=fase('amarillo',0),fase('rojo',180)
c3=json.load(open('cupBC.json'))
def fase3():
    f=np.arange(120);O=np.array([800,313.]);ya=np.array([np.degrees(np.arctan2(-(c3[i]['amarillo'][1]-O[1])/155,(c3[i]['amarillo'][0]-O[0])/162)) for i in f]);az=np.array([np.degrees(np.arctan2(-(c3[i]['azul'][1]-O[1])/219,(c3[i]['azul'][0]-O[0])/157))+180 for i in f])
    o=[]
    for a in(ya,az):
        a=(a+90)%360-90
        if a is not ya and len(o)==1:a=np.where((f>=41)&(f<66),np.nan,a)
        g=~np.isnan(a);a=np.interp(f,f[g],a[g]);a[:47]=0;a[96:]=180
        if len(o)==1:a[47:66]=o[0][47:66]
        a=np.maximum.accumulate(np.clip(gf(a,2.),0,180));a=(a-a[44])/(a[97]-a[44])*180;a[:45]=0;a[97:]=180;o.append(np.clip(a,0,180))
    return o
pF,pN=fase3()
OFFS=[None,98,181];NN=310;J0=[None,41,47]
HOLDS={'R':[(PRE+20,108,0),(129,197,1),(215,OFFS[2]+98,0)],'L':[(PRE+38,108,1),(136,197,2),(224,OFFS[2]+98,1)]}   # vaso: 0 rojo,1 azul,2 amarillo
OFF=98
C=np.zeros((NN,3,3))
for n in range(NN):
    i=int(np.clip(n-PRE,0,NV-1));C[n,0]=cup('rojo',i);C[n,1]=cup('azul',i);C[n,2]=[.171,Y0,ZT]
    j=n-OFF
    if j>0:
        j=min(j,119);a=np.radians(pR[j]+180);C[n,1]=[.171*np.cos(a),Y0+RY*np.sin(a),ZT];a=np.radians(pY[j]);C[n,2]=[.171*np.cos(a),Y0+RY*np.sin(a),ZT]
    j=n-OFFS[2]
    if j>=45:
        j=min(j,119);a=np.radians(pN[j]+180);C[n,0]=[.0855+.0855*np.cos(a),Y0+.0855*np.sin(a),ZT];a=np.radians(pF[j]);C[n,1]=[.0855+.0855*np.cos(a),Y0+.0855*np.sin(a),ZT]
own={s:np.full(NN,-1) for s in 'RL'}
for s in HOLDS:
    for a,b,c in HOLDS[s]:own[s][a:b+1]=c
D1=json.load(open('del4.json'))
REST={'R':(np.array([.315,.26,ZT+.05]),92.),'L':(np.array([-.31,.27,ZT+.05]),83.)}
def restF(s,yaw):
    y=np.array([np.cos(np.radians(yaw)),np.sin(np.radians(yaw)),-.06]);y=unit(y);x=np.array([y[1],-y[0],0])*(-1 if s=='R' else 1);x=unit(x);return np.c_[x,y,np.cross(x,y)]
def manos(p2):
    global N
    # p2: giro (grados) R ini, R fin, L ini, L fin del segundo cambio
    N=148;H1=build_hands({'R':tuple(np.radians(D1[:2])),'L':tuple(np.radians(D1[2:]))});N=NN;O={}
    for s in 'RL':
        g=GR[s];op=ABRE[s];P=np.zeros((NN,3));F=np.zeros((NN,3,3));dd={f:np.zeros((NN,3,3)) for f in FN}
        e1=108;P[:e1+1]=H1[s]['P'][:e1+1];F[:e1+1]=H1[s]['F'][:e1+1]
        for f in FN:dd[f][:e1+1]=H1[s]['d'][f][:e1+1]
        for k in range(1,len(HOLDS[s])):
            m=MS[k][s];pk=PG[k] if k>1 else p2;d0,d1=np.radians(pk[:2] if s=='R' else pk[2:]);e1=HOLDS[s][k-1][1];a,b,c=HOLDS[s][k]
            for n in range(a,b+1):
                j=n-OFFS[k];y=np.interp(j,m['idx'],m['yaw'])+d0+(d1-d0)*ss((j-J0[k])/50.);Rz=Rot.from_euler('z',y).as_matrix()
                P[n]=C[n,c]+np.r_[(Rz@np.r_[-g['c'],0])[:2],g['w']];F[n]=Rz@g['F0']
                for f in FN:dd[f][n]=np.array(g['ds'][f])
            A_,B_=P[e1],P[a];W=WAYS[k][s];tt=[e1]+[e1+(a-e1)*w[0] for w in W]+[a];pp=[A_]+[A_*(1-w[0])+B_*w[0]+np.array(w[1]) for w in W]+[B_]
            cur=Pch(tt,np.array(pp));SL=Slerp([0,1],Rot.from_matrix([F[e1],F[a]]))
            for n in range(e1+1,a):
                u=(n-e1)/(a-e1);uu=u+FR*(u*(1-u)*(2*u-1))*-1 if False else u-FR*np.sin(2*np.pi*u)/(2*np.pi);P[n]=cur(e1+uu*(a-e1));F[n]=SL(float(ss(u))).as_matrix();w=ss(min(u,1-u)/.32)
                for f in FN:dd[f][n]=np.array([unit((1-w)*np.array(g['ds'][f][q])+w*op[f][q]) for q in range(3)])
        # salida a reposo
        RP,ry=REST[s];RFm=restF(s,ry);dr={f:[unit(np.array([v[0],v[1],v[2]-(.03*(q+1) if f!='Thumb' else .05)])) for q,v in enumerate(RF[s]['dir'][f])] for f in FN}
        RP=RP+[0,0,.0];fwd=(P[b]-C[b,c])*[1,1,0];fwd=unit(fwd);SL=Slerp([0,1],Rot.from_matrix([F[b],RFm]));L=NN-1-b
        cur=Pch([b,b+.3*L,b+.65*L,NN-1],np.array([P[b],P[b]+fwd*.06+[0,0,.035],(P[b]+RP)/2+fwd*.03+[0,0,.04],RP]) if s=='R' else np.array([P[b],P[b]+fwd*.06+SAL[0],P[b]*.42+RP*.58+SAL[1],RP]))
        for n in range(b+1,NN):
            u=(n-b)/L;P[n]=cur(n);F[n]=SL(float(ss((u-.15)/.85))).as_matrix();w=ss(u/.25);v=ss((u-.35)/.6)
            for f in FN:dd[f][n]=np.array([unit((1-v)*((1-w)*np.array(g['ds'][f][q])+w*op[f][q])+v*dr[f][q]) for q in range(3)])
        for n in range(NN):
            if own[s][n]<0:
                lo=min((P[n]+chain(s,f,dd[f][n])@F[n].T)[:,2].min() for f in FN)-ZT;P[n,2]+=max(0,.010-lo)
        fr_=(own[s]<0).astype(float);w=gf(fr_,1.2);w[own[s]>=0]=0;P=P*(1-w[:,None])+gf(P,1.3,axis=0)*w[:,None]
        O[s]=dict(P=P,F=F,d=dd)
    return O
def abre(s,am=.27):
    g=GR[s];ds=g['ds'];cv=g['F0'].T@np.r_[g['c'],-g['w']+.07];o={}
    for f in FN:
        best=None
        for sg in(-1,1):
            x=[sg*am,sg*am*.3,0,0] if f!='Thumb' else [sg*am*.8,sg*am*.3,0,0]
            t=[unit(v) for v in bend(s,f,[np.array(v) for v in ds[f]],x)];p=chain(s,f,t)[3]@g['F0'].T;r=np.hypot(*(p[:2]-g['c']))
            if best is None or r>best[0]:best=(r,t)
        o[f]=best[1]
    return o
ABRE={s:abre(s) for s in 'RL'}
WAYS=[None,{'R':[(.16,(.03,-.015,.065)),(.5,(.02,-.055,.11)),(.78,(.028,-.05,.10))],'L':[(.18,(-.125,-.035,.035)),(.40,(-.185,-.125,.05)),(.62,(-.12,-.115,.085)),(.84,(-.07,-.045,.055))]},
 {'R':[(.2,(.06,-.03,.045)),(.5,(.045,-.05,.08)),(.8,(.035,-.035,.06))],'L':[(.18,(-.125,-.035,.035)),(.40,(-.185,-.125,.05)),(.62,(-.12,-.115,.085)),(.84,(-.07,-.045,.055))]}]
FR=.6
SAL=[np.array([0,0,.035]),np.array([.0,-.10,.05])]
PG=[None,None,[8,8,-14,-15]]
N=NN
def camino(s,Hd,other=None):
    S0,E=elbows(s,Hd);Co=np.zeros(E.shape[:2]);sg=1 if s=='R' else -1;BD=np.zeros(E.shape[:2]+(2,))
    for n in range(N):
        P=Hd[s]['P'][n];F=Hd[s]['F'][n];d=(P-E[n])@F;d/=np.linalg.norm(d,axis=1)[:,None];fl=np.degrees(np.arctan2(d[:,2],d[:,1]));dv=np.degrees(np.arctan2(d[:,0],d[:,1]));BD[n]=np.c_[fl,dv]
        zz=E[n][:,2]-ZT;Co[n]=(fl/14)**2+(dv/11)**2+(np.maximum(zz-.10,0)/.025)**2+(np.maximum(.056-zz,0)/.005)**2+(np.maximum(.24-sg*E[n][:,0],0)/.03)**2*(E[n][:,1]<.16)
        x=np.linspace(0,1,15)[:,None]
        for g in range(len(GRID)):
            A=E[n,g]+(P-E[n,g])*x
            for c in range(3):
                if c==own[s][n]:continue
                r=np.hypot(A[:,0]-C[n,c,0],A[:,1]-C[n,c,1]);h=A[:,2]-ZT;Co[n,g]+=(np.minimum(np.maximum(.074-r,0),np.maximum(.142-h,0)).max()/.004)**2
            if other is not None:
                O,PO=other[n];kn=PO+Hd['R']['F'][n]@np.array([0,.085,0]);Co[n,g]+=(max(.082-min(segs(E[n,g],P,O,PO),segs(E[n,g],P,PO,kn)),0)/.003)**2
    G=len(GRID);W2=((GRID[:,None]-GRID[None])/np.radians(4))**2*.6;cost=Co[0].copy();bk=np.zeros((N,G),int)
    for n in range(1,N):t=cost[:,None]+W2;bk[n]=t.argmin(0);cost=t.min(0)+Co[n]
    k=int(cost.argmin());ks=[k]
    for n in range(N-1,0,-1):k=bk[n,k];ks.append(k)
    ks=np.array(ks[::-1]);return gf(GRID[ks],2.5),E[np.arange(N),ks],BD[np.arange(N),ks]
def todo(p2):
    Hd=manos(p2);PHI={};PHI['R'],ER,bR=camino('R',Hd);PHI['L'],EL,bL=camino('L',Hd,[(ER[n],Hd['R']['P'][n]) for n in range(N)]);return Hd,cuerpo(Hd,PHI),bR,bL
NOM='ABC'
def mide(q,step=1,ini=0):
    R={}
    for n in range(ini,N,step):
        o=MM.check({b:q[b][n] for b in q},{NOM[c]:C[n,c] for c in range(3)},ZT)
        for k,v in o.items():
            if k=='sep':continue
            mine=len(k)==2 and own['L' if k[1]=='I' else 'R'][n]==NOM.index(k[0]);R.setdefault(k,[]).append((n+1,round(max(0,v-(.0045 if mine else .0006))*1000,1)))
    return R
def res(R):return {k:(max(x[1] for x in v),[x for x in v if x[1]>.5][:60]) for k,v in R.items() if max(x[1] for x in v)>.5}
