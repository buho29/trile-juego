import pickle,json,numpy as np
d=pickle.load(open('r1.pkl','rb'));Z,C,CQ,INI,H0=(d[k] for k in('Z','C','CQ','INI','H0'))
OFF=np.array([[-.171,.43,-.3413],[0,.43,-.3413],[.171,.43,-.3413]]);out={};L='ABC'
def ad(k,q,pos,rot,meta):
    out[k]=dict(q={b:np.round(v,6).tolist() for b,v in q.items()},pos=np.round(pos,6).tolist(),rot=np.round(rot,6).tolist(),**meta)
def cont(q):
    q=q.copy()
    for j in range(1,len(q)):
        if q[j]@q[j-1]<0:q[j]*=-1
    return q
for k,(a,b) in INI.items():
    P=C[a:b+1].copy();R=CQ[a:b+1].copy();n=b-a
    if k=='reposo':ad(k,Z[k],P,R,dict(tipo='reposo'))
    elif k[0]=='c':
        x,y=k[-2:];g,_,e=[v-a for v in H0[k]];mv=np.linalg.norm(np.diff(P,axis=0),axis=2).max(1)>2e-4;f=np.flatnonzero(mv);m=dict(tipo='cruce',de=x,a=y)
        fin=[int(np.argmin(np.linalg.norm(OFF-P[-1,c],axis=1))) for c in range(3)];err=max(np.linalg.norm(OFF[fin[c]]-P[-1,c]) for c in range(3));print(k,'inicio',np.abs(P[0]-OFF).max().round(5),'fin',fin,'err',round(float(err),5),'mov',f[0],f[-1]+1)
        for c in range(3):P[-1,c]=OFF[fin[c]];P[0,c]=OFF[c]
        ad(k,Z[k],P,R,dict(m,mueve=[int(f[0]),int(f[-1]+1)],coge=int(g),suelta=int(e)))
        # inverso: cada sitio empieza en su casa
        Pi=P[::-1][:,[fin.index(c) for c in range(3)]]
        # vaso que en el inverso arranca en el sitio c es el que acababa en c
        ad('cruce_'+y+x,{b_:cont(v[::-1]) for b_,v in Z[k].items()},Pi,R[::-1],dict(m,de=y,a=x,mueve=[n-int(f[-1]+1),n-int(f[0])],coge=n-int(e),suelta=n-int(g)))
    else:
        g=H0[k][0]-a;ad(k,Z[k],P,R,dict(tipo='levantar',vaso=k[-1],coge=int(g)));ad('bajar_'+k[-1],{b_:cont(v[::-1]) for b_,v in Z[k].items()},P[::-1],R[::-1],dict(tipo='bajar',vaso=k[-1],suelta=n-int(g)))
orden=['reposo','cruce_AB','cruce_BA','cruce_BC','cruce_CB','cruce_AC','cruce_CA']+[p+x for x in L for p in('levantar_','bajar_')]
json.dump({k:out[k] for k in orden},open('/sessions/rcw-01fdp5dq6t5cxdo7tl4ax9sg/mnt/trile juego/juego/fuente/movimientos.json','w'));print({k:len(out[k]['pos']) for k in orden})
