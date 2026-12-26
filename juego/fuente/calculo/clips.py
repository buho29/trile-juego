import sys;sys.argv=['x','lib']
import io,contextlib,time
with contextlib.redirect_stdout(io.StringIO()):exec(open('seq5.py').read())
ENT,SAL_,PAU=17,17,56
# clip: (nombre, tipo, datos) ; tomas en fotogramas de H3
TOM={'cruce_AB':dict(gR=43,gL=48,e=108,cR=0,cL=1),'cruce_AC':dict(gR=130,gL=136,e=197,cR=1,cL=2),'cruce_BC':dict(gR=218,gL=224,e=OFFS[2]+98,cR=0,cL=1)}
SLOT={0:0,1:1,2:2}
LEV={'levantar_A':0,'levantar_B':1,'levantar_C':2};EL_,UP=17,24
WE={'R0':[(.35,(0,-.05,.15)),(.78,'a',(.06,-.03,.125))],'R1':[(.4,(.03,-.06,.14)),(.8,'a',(.07,-.05,.115))],'R2':[(.5,(.03,-.05,.10)),(.8,'a',(.05,-.05,.07))],
    'L1':[(.4,(-.03,-.10,.10)),(.8,'a',(-.07,-.05,.06))],'L2':[(.4,(-.02,-.10,.13)),(.8,'a',(-.07,-.05,.08))]}
WS={'R':[(.28,'s',.05,.035),(.65,(0,0,.05))],'L':[(.22,'s',.09,.03),(.5,(.03,-.12,.08)),(.78,(0,-.07,.06))]}
E0L={'cruce_AB':3,'cruce_AC':7,'cruce_BC':3}
WSK={'cruce_ABR':[(.16,'b',(.014,-.010,.028)),(.36,'b',(.02,-.045,.10)),(.62,(0,-.09,.13)),(.83,(0,-.06,.08))]}
CL=[];off=PAU
seqC=[('reposo',72)]
for k in ('cruce_AB','cruce_AC','cruce_BC'):t=TOM[k];seqC.append((k,ENT+t['e']-t['gR']+SAL_+(6 if 0 else 0)))
for k in LEV:seqC.append((k,EL_+UP))
INI={}
for k,L in seqC:
    INI[k]=(off,off+L);off+=L+PAU
    if k.startswith('lev'):off+=EL_+UP      # vuelta (espejo temporal) antes de la siguiente pausa
NN=N=off
def montar():
    global C,CQ,CB,own
    C=np.zeros((NN,3,3));C[:]=[[-.171,Y0,ZT],[0,Y0,ZT],[.171,Y0,ZT]];CQ=np.tile([1.,0,0,0],(NN,3,1));own={s:np.full(NN,-1) for s in 'RL'};O={}
    REP={s:reposo(s,0,1.5) for s in 'RL'}
    A={s:dict(P=np.zeros((NN,3)),F=np.zeros((NN,3,3)),d={f:np.zeros((NN,3,3)) for f in FN}) for s in 'RL'}
    def G(s,n,p,Fm,d):
        A[s]['P'][n]=p;A[s]['F'][n]=Fm
        for f in FN:A[s]['d'][f][n]=np.array(d[f])
    for n in range(NN):
        for s in 'RL':G(s,n,*REP[s])
    a,b=INI['reposo']
    for n in range(a,b+1):
        w=float(ss((n-a)/12.)*ss((b-n)/12.))
        for s in 'RL':
            p,F_,d=reposo(s,0,1.5+(n-a)/24.);p0,_,d0=REP[s];G(s,n,p0+w*(p-p0),F_,{f:np.array([unit((1-w)*d0[f][q]+w*d[f][q]) for q in range(3)]) for f in FN})
    TR=[]
    H0={}
    for k,t in TOM.items():
        a,b=INI[k];o=a+ENT-t['gR']           # fotograma global = h + o
        i0=t['gR']
        sl=sorted(range(3),key=lambda c:C3[i0,c,0]);  # vaso fisico en cada sitio
        for h in range(t['gR'],b-o+1):C[h+o]=C3[min(h,t['e'])][sl]
        for s,g0 in(('R',t['gR']),('L',t['gL'])):
            c=sl.index(own3[s][t['gR']+10 if s=='R' else t['gL']+4]);own[s][g0+o:t['e']+o+1]=c
            for h in range(g0,t['e']+1):G(s,h+o,H3[s]['P'][h],H3[s]['F'][h],{f:H3[s]['d'][f][h] for f in FN})
            e0=a+(0 if s=='R' else E0L[k]);TR.append((s,e0,g0+o,WE[s+str(c)]));TR.append((s,t['e']+o,b,WSK.get(k+s,WS[s])))
        C[b+1:]=C[b+1:]  # tras el clip los sitios vuelven a su lugar
        H0[k]=(t['gR']+o,t['gL']+o,t['e']+o)
    D_,Q_=lifts(2);w=ss(np.arange(UP+1)/UP);D_=D_[1:UP+2];Q_=Q_[1:UP+2]
    fin=(D_[-1],Q_[-1]);r=float(1);y9=np.radians(np.interp(98,MS[1]['R']['idx'],np.degrees(MS[1]['R']['yaw']))+YC);YAW={1:np.radians(114.),0:np.interp(31,MS[1]['R']['idx'],MS[1]['R']['yaw'])+np.radians(4),2:y9}
    g=GR['R'];CB=C.copy()
    for k,c in LEV.items():
        a,b=INI[k];ga=a+EL_
        for m in range(0,2*UP+1):
            i=min(m,2*UP-m);n=ga+m;u=i/UP;q=float(ss(u));u5=u**3*(10-15*u+6*u*u);D=np.array([0,.045*float(ss((u-.42)/.58)),.112*u5]);Q=np.array([.30*float(ss((u-.45)/.55)),0,0])
            Rq=Rot.from_rotvec(Q).as_matrix();C[n,c]=CB[n,c]+D;CQ[n,c]=Rot.from_rotvec(Q).as_quat()[[3,0,1,2]];own['R'][n]=c
            Rz=Rot.from_euler('z',YAW[c]).as_matrix();r=np.r_[(Rz@np.r_[-g['c'],0])[:2],g['w']];G('R',n,C[n,c]+Rq@r,Rq@Rz@g['F0'],g['ds'])
        TR.append(('R',a,ga,WE['R'+str(c)]));H0[k]=(ga,b)
    for s,e1,a,W in TR:
        if s=='R' and any(a==INI[k][0]+EL_ for k in LEV):vuelta=a+2*UP
        else:vuelta=None
        P,F,dd=A[s]['P'],A[s]['F'],A[s]['d'];op=ABRE[s];ug=lambda n:unit((P[n]-CB[n,own[s][n]])*[1,1,0]) if own[s][n]>=0 else np.zeros(3)
        tt=[e1]+[e1+(a-e1)*w[0] for w in W]+[a];pp=[P[e1]]
        for w in W:pp.append(P[a]+np.array(w[2]) if w[1]=='a' else P[e1]+np.array(w[2]) if w[1]=='b' else P[e1]+ug(e1)*w[2]+[0,0,w[3]] if isinstance(w[1],str) else P[e1]*(1-w[0])+P[a]*w[0]+np.array(w[1]))
        cur=Pch(tt,np.array(pp+[P[a]]));SL=Slerp([0,1],Rot.from_matrix([F[e1],F[a]]));da={f:dd[f][e1].copy() for f in FN};db={f:dd[f][a].copy() for f in FN};ra=own[s][e1]<0;rb=own[s][a]<0
        for n in range(e1+1,a):
            u=(n-e1)/(a-e1);uu=u-FRZ*np.sin(2*np.pi*u)/(2*np.pi);P[n]=cur(e1+uu*(a-e1));F[n]=SL(float(ss(u))).as_matrix();w=ss((u-.28)/.44);x=ss(u/.3);y=ss((1-u)/.3)
            for f in FN:
                oa=da[f] if ra else op[f];ob=db[f] if rb else op[f];dd[f][n]=np.array([unit((1-w)*((1-x)*da[f][q]+x*oa[q])+w*((1-y)*db[f][q]+y*ob[q])) for q in range(3)])
    for s in 'RL':
        P,F,dd=A[s]['P'],A[s]['F'],A[s]['d']
        for n in range(NN):
            if own[s][n]<0:
                lo=min((P[n]+chain(s,f,dd[f][n])@F[n].T)[:,2].min() for f in FN)-ZT;P[n,2]+=max(0,.010-lo)
        w=gf((own[s]<0).astype(float),1.2);w[own[s]>=0]=0;A[s]['P']=P*(1-w[:,None])+gf(P,1.3,axis=0)*w[:,None]
    for k in LEV:     # vuelta = ida al reves
        a,b=INI[k]
        for m in range(1,EL_+1):
            for s in 'RL':
                for z_ in(A[s]['P'],A[s]['F'],*A[s]['d'].values()):z_[b+UP+m]=z_[b-UP-m]
    return A,H0
YC=8.
def torso_(Hd):
    TB_,I_=_torso(Hd);return TB_,I_
def anima(it=2,lim=13.,k=.8):
    global H0
    Hd,H0=montar()
    for _ in range(it):
        PHI,ER,EL,bR,bL=resolver(Hd)
        for s,E in(('R',ER),('L',EL)):
            fw=Hd[s]['P']-E;y=Hd[s]['F'][:,:,1];a=np.degrees(np.arctan2(fw[:,1],fw[:,0])-np.arctan2(y[:,1],y[:,0]));a=(a+180)%360-180
            h=np.flatnonzero(own[s]>=0);dist=np.abs(np.arange(N)[:,None]-h[None]).min(1);ex=np.sign(a)*np.maximum(np.abs(a)-lim,0)*k*(own[s]<0);ex=gf(ex,3.)*ss(dist/8.)
            for n in np.flatnonzero(np.abs(ex)>.01):
                Rz=Rot.from_euler('z',ex[n],degrees=True).as_matrix();pv=Hd[s]['F'][n]@np.array([0,.05,0]);Hd[s]['F'][n]=Rz@Hd[s]['F'][n];Hd[s]['P'][n]+=pv-Rz@pv
    PHI,ER,EL,bR,bL=resolver(Hd);q=cuerpo(Hd,PHI)
    for b in BOD:q[b]=[TB[n][2][b] for n in range(N)]
    return Hd,{b:np.array(v) for b,v in q.items()},bR,bL
DI={}
def fijar(q,K=10):
    # todos los clips empiezan y acaban exactamente en la misma postura
    n0=INI['cruce_AB'][0]-PAU//2;dif=0;Z={};DI.clear()
    def sl(a,b,w):
        if a@b<0:b=-b
        return Slerp([0,1],Rot.from_quat([a[[1,2,3,0]],b[[1,2,3,0]]]))(w).as_quat()[[3,0,1,2]]
    for k,(a,b) in INI.items():
        for bn,v in q.items():
            base=v[n0]/np.linalg.norm(v[n0]);o=v[a:b+1].copy();o/=np.linalg.norm(o,axis=1)[:,None]
            fines=[(0,1)]+([] if k.startswith('lev') else [(len(o)-1,-1)])
            for e,di in fines:
                x=o[e].copy();x=-x if x@base<0 else x;DI[k,e>0,bn]=2*np.degrees(np.arccos(min(1,abs(x@base))));dif=max(dif,2*np.degrees(np.arccos(min(1,x@base))));dl_=Rot.from_quat(base[[1,2,3,0]])*Rot.from_quat(x[[1,2,3,0]]).inv();rv=dl_.as_rotvec()
                for j in range(K):o[e+di*j]=(Rot.from_rotvec(rv*float(1-ss(j/K)))*Rot.from_quat(o[e+di*j][[1,2,3,0]])).as_quat()[[3,0,1,2]]
            if o[0]@base<0:o[0]=-o[0]
            for j in range(1,len(o)):
                if o[j]@o[j-1]<0:o[j]=-o[j]
            Z.setdefault(k,{})[bn]=o
    return Z,dif
def medir_clips(Z):
    for k,(a,b) in INI.items():
        R={}
        for n in range(a,b+1):
            cu={NOM[c]:C[n,c] for c in range(3) if C[n,c,2]-ZT<.004}
            for kk,v in MM.check({bn:Z[k][bn][n-a] for bn in Z[k]},cu,ZT).items():
                if kk=='sep':continue
                mine=len(kk)==2 and own['L' if kk[1]=='I' else 'R'][n]==NOM.index(kk[0]);R.setdefault(kk,[]).append((n-a,round(float(max(0,v-(.0045 if mine else .0006))*1000),1)))
        print(k,b-a+1,'fot',{kk:(max(x[1] for x in v),[x[0] for x in v if x[1]>.8]) for kk,v in R.items() if max(x[1] for x in v)>.8},flush=True)
