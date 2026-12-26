import sys
_a=sys.argv;sys.argv=['x','lib']
exec(open('fin3b.py').read().split("Hd,q,bR,bL=todo")[0])
sys.argv=_a
H3=manos([4,8,-14,-20]);C3=C.copy();own3={s:own[s].copy() for s in own}
# ---------- primer video
I1=np.load('i1w.npz')['w'][:,:,[0,13,14,15,16,1,2,3,17,4,5,6,18,10,11,12,19,7,8,9,20]]
MI={}
for s,(nm,k) in SIDE.items():
    p=I1[:,k];Fr=np.array([frame(q[0],q[5],q[9],q[13],q[17]) for q in p]);q=Rot.from_matrix(Fr).as_quat()
    for i in range(1,len(q)):
        if q[i]@q[i-1]<0:q[i]*=-1
    Fr=Rot.from_quat(gf(q,2.,axis=0)).as_matrix()
    MI[s]=dict(P=gf(p[:,0],2.,axis=0),F=Fr,d={f:gf(np.array([[Fr[i].T@unit(p[i][MJ[f][j+1]]-p[i][MJ[f][j]]) for j in range(3)] for i in range(len(p))]),2.,axis=0) for f in FN})
def at(a,t):x=t*30;i=int(np.clip(np.floor(x),0,838));w=np.clip(x-i,0,1);return a[i]*(1-w)+a[i+1]*w
# ---------- guion (fotogramas de escena, base 0)
SH=68;T0=.9
G1,S1=36,78                    # coge centro / suelta centro
SA=346;RB=376;AP=390;G2=413    # suelta rojo, reposo, sale, coge izquierda
DUR2=40;S2=G2+DUR2;G3=S2+21;NN=G3+76
LIFT=[(G1,S1,1,2.42,4.12),(G2,S2,2,18.45,20.5),(G3,NN-1,1,22.62,None)]
YS=[.62,.35,.62]
def lift(k,n):
    a,b,c,t0,t1=LIFT[k];m=MI['R']
    if t1 is None:t=min(t0+(n-a)/24.,23.42);dr=0;D=at(m['P'],t)-at(m['P'],t0);Q=Rot.from_matrix(at_F(m['F'],t)@at_F(m['F'],t0).T).as_rotvec()
    else:
        u=(n-a)/(b-a);t=t0+u*(t1-t0);D=at(m['P'],t)-at(m['P'],t0)-(at(m['P'],t1)-at(m['P'],t0))*u
        Q=Rot.from_matrix(at_F(m['F'],t)@at_F(m['F'],t0).T).as_rotvec();Q=Q-Rot.from_matrix(at_F(m['F'],t1)@at_F(m['F'],t0).T).as_rotvec()*u
    return D,Q
def at_F(F,t):i=int(np.clip(round(t*30),0,839));return F[i]
def lifts(k):
    a,b,c,t0,t1=LIFT[k];D=[];Q=[]
    for n in range(a,b+1):d,q=lift(k,n);D.append(d);Q.append(q)
    D=gf(np.array(D),1.5,axis=0,mode='nearest');Q=gf(np.array(Q),2.,axis=0,mode='nearest');x=np.arange(len(D));e=ss((x-1)/6.);
    if t1 is not None:e=e*ss((len(D)-2-x)/6.)
    D=D*e[:,None];D[:,2]=np.maximum(D[:,2],0);D[:,:2]*=ss((D[:,2]-[.004,.02,.004][k])/[.05,.07,.05][k])[:,None];D[:,1]*=YS[k]
    Q=Q*(ss((D[:,2]-.012)/.06))[:,None]*.8;Q[:,2]*=.4;return D,Q
C=np.zeros((NN,3,3));CQ=np.tile([1.,0,0,0],(NN,3,1))
for n in range(NN):C[n]=C3[int(np.clip(n-SH,0,309))]
BOLA=C[:,1].copy();LQ={}
own={s:np.full(NN,-1) for s in 'RL'}
own['R'][32+SH:SA+1]=own3['R'][32:SA+1-SH];own['L'][50+SH:SA+1]=own3['L'][50:SA+1-SH]
CB=C.copy();LF=[]
for k,(a,b,c,_,_) in enumerate(LIFT):
    own['R'][a:b+1]=c;D_,Q_=lifts(k);LF.append((D_,Q_));C[a:b+1,c]+=D_
    q=Rot.from_rotvec(Q_).as_quat();CQ[a:b+1,c]=q[:,[3,0,1,2]]
# ---------- reposo vivo
def reposo(s,n,tv):
    RP,ry=REST[s];F=restF(s,ry);m=MI[s];o={}
    for f in FN:
        b=[unit(np.array([v[0],v[1],v[2]-(.03*(q+1) if f!='Thumb' else .05)])) for q,v in enumerate(RF[s]['dir'][f])];mm=m['d'][f][5:40].mean(0);dv=at(m['d'][f],tv)-mm
        o[f]=np.array([unit(.55*b[q]+.45*unit(mm[q])+np.clip(dv[q],-.25,.25)) for q in range(3)])
    dp=np.clip(at(m['P'],tv)-m['P'][5:40].mean(0),-.012,.012);return RP+dp*[1,1,.5],F,o
def tv(s,n):   # instante del video usado para el micromovimiento en reposo
    t=T0+n/24.
    if s=='L':return t if t<9 else 14.5+((n-216)/24.)%12 if False else (t if t<9.2 else 14.2+min((n-200)/24.,13.4))
    return t if n<G1 else (14.4+(n-RB)/24.)
W1=dict(lsal=[(.22,'s',.09,.03),(.5,(.03,-.15,.08)),(.78,(.0,-.08,.07))],ls=(.6,(0,-.10,.07)),r2c=[(.3,(.0,-.03,.075)),(.68,(.045,-.03,.085))],c2l=WAYS[1]['R'],r2l=[(.3,(.0,-.03,.10)),(.7,(.04,-.05,.12))],l2c=[(.22,(.055,-.03,.075)),(.5,(.06,-.05,.10)),(.8,(.05,-.05,.075))],sal=[np.array([0,0,.035]),np.array([.0,-.03,.05])])
FRZ=.6
def grab(s,n,k=None):
    # agarre rigido en un vaso apoyado: yaw segun toma
    pass
def manos5():
    O={}
    for s in 'RL':
        g=GR[s];op=ABRE[s];P=np.zeros((NN,3));F=np.zeros((NN,3,3));dd={f:np.zeros((NN,3,3)) for f in FN};G=lambda n,p,Fm,d:(P.__setitem__(n,p),F.__setitem__(n,Fm),[dd[f].__setitem__(n,np.array(d[f])) for f in FN])
        a0=32 if s=='R' else 50
        for n in range(a0+SH,SA+1):G(n,H3[s]['P'][n-SH],H3[s]['F'][n-SH],{f:H3[s]['d'][f][n-SH] for f in FN})
        def trans(e1,a,W,close=(1,1),oa=None,ob=None):
            tt=[e1]+[e1+(a-e1)*w[0] for w in W]+[a];ug=lambda n:unit((P[n]-CB[n,own[s][n]])*[1,1,0]) if own[s][n]>=0 else np.zeros(3);pp=[P[e1]]+[(P[a]+np.array(w[2]) if isinstance(w[1],str) and w[1]=='a' else P[e1]+np.array(w[2]) if isinstance(w[1],str) and w[1]=='b' else P[e1]+ug(e1)*w[2]+[0,0,w[3]] if isinstance(w[1],str) and w[1]=='s' else P[a]+ug(a)*w[2]+[0,0,w[3]] if isinstance(w[1],str) else P[e1]*(1-w[0])+P[a]*w[0]+np.array(w[1])) for w in W]+[P[a]];cur=Pch(tt,np.array(pp));SL=Slerp([0,1],Rot.from_matrix([F[e1],F[a]]))
            da={f:dd[f][e1].copy() for f in FN};db={f:dd[f][a].copy() for f in FN};oa=oa or op;ob=ob or op
            for n in range(e1+1,a):
                u=(n-e1)/(a-e1);uu=u-FRZ*np.sin(2*np.pi*u)/(2*np.pi);P[n]=cur(e1+uu*(a-e1));F[n]=SL(float(ss(u))).as_matrix();w=ss((u-.28)/.44);x=ss(u/.3);y=ss((1-u)/.3)
                for f in FN:dd[f][n]=np.array([unit((1-w)*((1-x)*da[f][q]+x*oa[f][q])+w*((1-y)*db[f][q]+y*ob[f][q])) for q in range(3)])
        if s=='R':
            for k,(a,b,c,_,_) in enumerate(LIFT):
                y=np.radians({1:114.,2:np.degrees(np.interp(31,MS[1]['R']['idx'],MS[1]['R']['yaw']))+4}[c]);Rz=Rot.from_euler('z',y).as_matrix();r=np.r_[(Rz@np.r_[-g['c'],0])[:2],g['w']]
                for n in range(a,b+1):
                    Q=Rot.from_rotvec(LF[k][1][n-a]).as_matrix();G(n,C[n,c]+Q@r,Q@Rz@g['F0'],g['ds'])
            q0=11
            for n in list(range(0,q0+1))+list(range(RB,AP+1)):G(n,*reposo(s,n,tv(s,n)))
            rd={f:dd[f][q0] for f in FN};trans(q0,G1,W1['r2c']);trans(S1,32+SH,W1['c2l']);trans(AP,G2,W1['r2l']);trans(S2,G3,W1['l2c'])
            fw=unit((P[SA]-CB[SA,0])*[1,1,0]);trans(SA,RB,[(.28,fw*.05+[0,0,.035]),(.65,(.0,0,.05))],ob={f:dd[f][RB] for f in FN})
        else:
            # entrada de la izquierda: reposo vivo -> aproximacion de la toma 1, frenando al llegar
            aa,bb=24,50
            for n in range(0,bb+SH):
                m_=n-SH;p,Fm,d=reposo(s,n,tv(s,n))
                if m_>0:
                    if m_>aa:u=(m_-aa)/(bb-aa);x=aa+(bb-aa)*(u+.55*np.sin(np.pi*u)*u*(1-u)*1.6) if False else aa+(bb-aa)*(1-(1-u)**1.45*(1+.45*u))
                    else:x=float(m_)
                    x=min(x,49.99);i=int(x);w=x-i;h=H3[s];pp=h['P'][i]*(1-w)+h['P'][i+1]*w;FF=Slerp([0,1],Rot.from_matrix(h['F'][i:i+2]))(w).as_matrix();r=ss(m_/16.)
                    d={f:np.array([unit((1-r)*d[f][q]+r*(h['d'][f][i][q]*(1-w)+h['d'][f][i+1][q]*w)) for q in range(3)]) for f in FN};p=p*(1-r)+pp*r;Fm=Slerp([0,1],Rot.from_matrix([Fm,FF]))(float(r)).as_matrix()
                G(n,p,Fm,d)
            RL=SA+34
            for n in range(RL,NN):G(n,*reposo(s,n,tv(s,n)))
            fw=unit((P[SA]-CB[SA,1])*[1,1,0]);trans(SA,RL,W1['lsal'],ob={f:dd[f][RL] for f in FN})
        for n in range(NN):
            if own[s][n]<0:
                lo=min((P[n]+chain(s,f,dd[f][n])@F[n].T)[:,2].min() for f in FN)-ZT;P[n,2]+=max(0,.010-lo)
        fr_=(own[s]<0).astype(float);w=gf(fr_,1.2);w[own[s]>=0]=0;P=P*(1-w[:,None])+gf(P,1.3,axis=0)*w[:,None]
        O[s]=dict(P=P,F=F,d=dd)
    return O
N=NN
# ---------- cuerpo vivo
BOD=['Spine','Spine1','Spine2','Neck','Head','LeftShoulder','RightShoulder']
def torso(Hd):
    LA={s:np.linalg.norm(B[SIDE[s][0]+'ForeArm']['P']-B[SIDE[s][0]+'Arm']['P'])+np.linalg.norm(B[SIDE[s][0]+'Hand']['P']-B[SIDE[s][0]+'ForeArm']['P']) for s in 'RL'}
    r={s:np.linalg.norm(Hd[s]['P']-B[SIDE[s][0]+'Arm']['pP'],axis=1)/LA[s] for s in 'RL'};t=np.arange(N)
    sm=lambda x,k=7.:gf(gf(x,k,mode='nearest'),k*.6,mode='nearest')
    tw=sm(np.clip(26*(r['R']-r['L']),-6.5,6.5));le=sm(np.clip(16*(np.maximum(r['R'],r['L'])-.78),-1,4.))+.3*np.sin(2*np.pi*t/92.);xm=sm((Hd['R']['P'][:,0]+Hd['L']['P'][:,0])/2);si=np.clip(xm*22,-2.5,2.5)
    cl={s:sm(np.clip(60*(r[s]-.80),0,9.),5.) for s in 'RL'}
    # foco de la mirada: vasos que se mueven
    fo=np.zeros((N,2))
    for n in range(N):
        w={s:(1. if own[s][n]>=0 else .25) for s in 'RL'}
        if own['R'][n]>=0 and own['L'][n]<0:w['L']=.0
        X=[(Hd[s]['P'][n]+Hd[s]['F'][n]@np.array([0,.10,0]))[:2] if own[s][n]<0 else CB[n,own[s][n],:2] for s in 'RL'];fo[n]=(X[0]*w['R']+X[1]*w['L'])/(w['R']+w['L']+1e-9)
    j=np.clip(t+4,0,N-1);fx=sm(np.clip(fo[j,0],-.18,.18),6.);fy=sm(np.clip(fo[j,1]-.40,-.12,.12),6.)
    yaw=-np.degrees(np.arctan2(fx,.55))*.42;nod=fy*22
    TB=[]
    for n in range(N):
        G=lambda k:Rot.from_euler('zyx',[tw[n]*k,si[n]*k,-le[n]*k],degrees=True).as_matrix()
        W_={'Spine':G(.34),'Spine1':G(.68),'Spine2':G(1.)};W_['Head']=Rot.from_euler('zyx',[yaw[n]+tw[n]*.25,si[n]*.4,nod[n]-le[n]*.35],degrees=True).as_matrix();W_['Neck']=Rot.from_rotvec((Rot.from_matrix(W_['Head']).as_rotvec()+Rot.from_matrix(W_['Spine2']).as_rotvec())/2).as_matrix()
        W_['RightShoulder']=Rot.from_euler('z',cl['R'][n],degrees=True).as_matrix()@W_['Spine2'];W_['LeftShoulder']=Rot.from_euler('z',-cl['L'][n],degrees=True).as_matrix()@W_['Spine2']
        R_,P_,q={},{},{}
        for b in ['Hips']+BOD+['LeftArm','RightArm']:
            p=B[b]['par'];x=B[b]
            if b=='Hips':R_[b]=x['pR'];P_[b]=x['pP'];continue
            P_[b]=P_[p]+R_[p]@B[p]['pR'].T@(x['pP']-B[p]['pP'])
            if b in W_:R_[b]=W_[b]@x['pR'];v=Rot.from_matrix((R_[p]@B[p]['R'].T@x['R']).T@R_[b]).as_quat()[[3,0,1,2]];q[b]=(v if v[0]>=0 else -v).tolist()
        TB.append((R_,P_,q))
    return TB,dict(tw=tw,le=le,si=si,yaw=yaw)
TB=None
def elbows(s,Hd):
    nm='Right' if s=='R' else 'Left';sg=1 if s=='R' else -1;la=np.linalg.norm(B[nm+'ForeArm']['P']-B[nm+'Arm']['P']);lf=np.linalg.norm(B[nm+'Hand']['P']-B[nm+'ForeArm']['P']);E=np.zeros((N,len(GRID),3))
    for n in range(N):
        S0=TB[n][1][nm+'Arm'];v=Hd[s]['P'][n]-S0;L=min(np.linalg.norm(v),(la+lf)*.999);u=unit(v);ca=(la**2+L**2-lf**2)/(2*la*L)
        for g,p in enumerate(GRID):E[n,g]=S0+u*la*ca+poledir(u,p,sg)*la*np.sqrt(max(1-ca*ca,0))
    return None,E
_src=open('solve4.py').read();_c=_src[_src.index("def cuerpo(Hd,PHI):"):_src.index("YEL=[Xc")]
_c=_c.replace("S0=ua['pP'].copy()","S0=TB[n][1][nm+'Arm'].copy()").replace("Rs=sh['pR']","Rs=TB[n][0][nm+'Shoulder']")
assert "TB[n][1]" in _c and "TB[n][0]" in _c
exec(_c)
def resolver(Hd):
    global TB,INF
    TB,INF=torso(Hd);PHI={};PHI['R'],ER,bR=camino('R',Hd);PHI['L'],EL,bL=camino('L',Hd,[(ER[n],Hd['R']['P'][n]) for n in range(N)]);return PHI,ER,EL,bR,bL
def todo5(it=2,lim=13.,k=.8):
    Hd=manos5()
    for _ in range(it):
        PHI,ER,EL,bR,bL=resolver(Hd)
        for s,E in(('R',ER),('L',EL)):
            fw=Hd[s]['P']-E;y=Hd[s]['F'][:,:,1];a=np.degrees(np.arctan2(fw[:,1],fw[:,0])-np.arctan2(y[:,1],y[:,0]));a=(a+180)%360-180
            h=np.flatnonzero(own[s]>=0);dist=np.abs(np.arange(N)[:,None]-h[None]).min(1);ex=np.sign(a)*np.maximum(np.abs(a)-lim,0)*k*(own[s]<0);ex=gf(ex,3.)*ss(dist/8.)
            for n in np.flatnonzero(np.abs(ex)>.01):
                Rz=Rot.from_euler('z',ex[n],degrees=True).as_matrix();pv=Hd[s]['F'][n]@np.array([0,.05,0]);Hd[s]['F'][n]=Rz@Hd[s]['F'][n];Hd[s]['P'][n]+=pv-Rz@pv
    PHI,ER,EL,bR,bL=resolver(Hd);q=cuerpo(Hd,PHI)
    for b in BOD:q[b]=[TB[n][2][b] for n in range(N)]
    return Hd,q,bR,bL
def mide5(q,fr=None):
    R={}
    for n in (fr if fr is not None else range(N)):
        cu={}
        for c in range(3):
            z=C[n,c,2]-ZT
            if z>.004:continue
            cu[NOM[c]]=C[n,c]
        for k,v in MM.check({b:q[b][n] for b in q},cu,ZT).items():
            if k=='sep':continue
            mine=len(k)==2 and own['L' if k[1]=='I' else 'R'][n]==NOM.index(k[0]);R.setdefault(k,[]).append((n,round(float(max(0,v-(.0045 if mine else .0006))*1000),1)))
    return {k:[x for x in v if x[1]>.8] for k,v in R.items() if max(x[1] for x in v)>.8}
vel=lambda s:np.linalg.norm(np.diff(J[s][:,2],axis=0),axis=1)*100
def informe5(q,bR,bL,fr=None):
    for k,v in mide5(q,fr).items():
        m=max(v,key=lambda x:x[1]);print('  ',k,'max',m,'n',len(v),[x[0] for x in v][:26])
    print('   reach',round(max(reach),3),int(np.argmax(reach))//2,'vel',[(round(float(vel(s).max()),1),int(vel(s).argmax())) for s in 'RL'],'codo z',[round(float((J[s][:,1,2]-ZT).max()),3) for s in 'RL'],'flex/desv max R',[(int(np.abs(bR[:,i]).argmax()),float(np.abs(bR[:,i]).max().round())) for i in(0,1)],'L',[(int(np.abs(bL[:,i]).argmax()),float(np.abs(bL[:,i]).max().round())) for i in(0,1)],flush=True)
if __name__=='__main__' and len(sys.argv)<2:
    print('NN',NN,'lift max',[(D.max(0).round(3).tolist(),np.degrees(np.abs(Q).max(0)).round().tolist()) for D,Q in LF])
    Hd,q,bR,bL=todo5();informe5(q,bR,bL);print({k:(v.min().round(1),v.max().round(1)) for k,v in INF.items()})
