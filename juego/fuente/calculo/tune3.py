import sys,time
exec(open('seq3.py').read())
for s in 'RL':m=MS[2][s];print(s,'idx',m['idx'][0],m['idx'][-1],len(m['idx']),'yaw',[(j,round(float(np.degrees(np.interp(j,m['idx'],m['yaw']))))) for j in(35,45,55,65,75,85,95)])
print('fases',[(j,round(float(pF[j])),round(float(pN[j]))) for j in range(44,100,6)])
def rep(p,q0=190):
    PG[2]=p;t=time.time();Hd,q,bR,bL=todo([4,8,-14,-20]);r=res(mide(q,1,q0));h=slice(215,280)
    print(p,'reach',round(max(reach[2*197:]),3),{k:(float(v[0]),v[1][0][0],v[1][-1][0],len(v[1])) for k,v in r.items()},'med',np.abs(np.r_[bR[h],bL[h]]).mean(0).round(1),'max R',np.abs(bR[198:]).max(0).round(),'L',np.abs(bL[198:]).max(0).round(),round(time.time()-t),flush=True);return Hd,q,bR,bL
if len(sys.argv)<2:
    B2={k:list(v) for k,v in WAYS[2].items()}
    for sal,l3,p in(
      ([(0,0,.035),(0,-.10,.07)],(-.075,-.05,.065),[8,10,-15,-20]),
      ([(0,-.01,.05),(.01,-.12,.08)],(-.08,-.055,.06),[8,10,-16,-18]),
      ([(-.01,-.01,.045),(.0,-.08,.10)],(-.075,-.06,.07),[8,10,-14,-16])):
        SAL=[np.array(x) for x in sal];WAYS[2]['R']=[(.24,(.07,-.05,.08)),(.5,(.045,-.055,.10)),(.78,(.05,-.06,.08))];WAYS[2]['L'][3]=(.84,l3);rep(p)
