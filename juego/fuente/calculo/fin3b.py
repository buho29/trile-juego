import sys;sys.argv=['x','lib']
exec(open('tune3.py').read())
SAL=[np.array([0,0,.035]),np.array([0,-.10,.07])];WAYS[2]['R']=[(.24,(.07,-.05,.08)),(.5,(.045,-.055,.10)),(.78,(.05,-.06,.08))];WAYS[2]['L'][3]=(.84,(-.075,-.05,.065));PG[2]=[8,10,-15,-20]
WAYS[1]['R'][2]=(.78,(.035,-.04,.10));Hd,q,bR,bL=todo([4,8,-14,-20])
print('TOTAL',{k:[(a,float(b)) for a,b in v[1]] for k,v in res(mide(q)).items()})
vel=lambda s:np.linalg.norm(np.diff(J[s][:,2],axis=0),axis=1)*100
print('vel',[(round(float(vel(s).max()),1),int(vel(s).argmax())+1) for s in 'LR'],'codo',[round(float((J[s][:,1,2]-ZT).max()),3) for s in 'LR'],'reach',round(max(reach),3),'desv max L',int(np.abs(bL[:,1]).argmax())+1,float(np.abs(bL[:,1]).max().round()),'R',int(np.abs(bR[:,1]).argmax())+1,float(np.abs(bR[:,1]).max().round()))
for s_,a in(('R',30),('L',48),('R',128),('L',135),('R',214),('L',223)):print(s_,a,vel(s_)[a-9:a+4].round(1).tolist())
print('final',C[-1].round(3).tolist())
json.dump(dict(N=N,q=q,cups=C.tolist()),open('/tmp/trile3_anim.json','w'))
