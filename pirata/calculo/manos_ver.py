import numpy as np,json,sys,os
S=os.path.dirname(os.path.abspath(__file__));u=lambda v:v/np.linalg.norm(v)
def lee(n):
    z=dict(np.load(f'{S}/r/{n}.npz',allow_pickle=True));g=json.load(open(f'{S}/r/{n}_grupos.json'));b=np.zeros(len(z['X']),bool);b[g['body']]=True;F=z['F4'];k=np.array([all(b[i] for i in f if i>=0) for f in F]);return z,g,b,F[k]
if __name__=='__main__':
    mallas=[];vistas=[];dx=0
    for i,n in enumerate(sys.argv[2:]):
        z,g,b,F=lee(n);K=list(z['K']);H,T=z['H'],z['T'];w=H[K.index('wrist.L')];m=H[K.index('finger3-1.L')];p=H[K.index('finger5-1.L')];d=H[K.index('finger2-1.L')]
        y=u(m-w);x=u(d-p);x=u(x-y*(x@y));nz=np.cross(x,y);R=np.c_[x,y,nz]
        V=(z['X']-w)@R;print(n,'dorso',nz.round(2),'largo mano',round(float(V[np.array(g['fingernails'])][:,1].max())*1000),'mm; ancho nudillos',round(float(np.linalg.norm(d-p))*1000))
        for f in(1,2,3,4,5):print('   dedo',f,[round(float(np.linalg.norm(T[K.index(f'finger{f}-{j}.L')]-H[K.index(f'finger{f}-{j}.L')]))*1000,1) for j in(1,2,3)])
        c=V[F.max(1)];kk=np.array([V[f[f>=0]].mean(0) for f in F]);sel=(kk[:,1]>-.10)&(np.abs(kk[:,0])<.2)&(np.abs(kk[:,2])<.15);np.savez(f'{S}/r/mano_{n}.npz',V=V+[i*.17,0,0],F=F[sel]);mallas.append(dict(npz=f'{S}/r/mano_{n}.npz',nombre=n,color=(.85,.60,.46)))
    k=len(sys.argv)-3;cx=.17*k/2
    json.dump(dict(sal=sys.argv[1],ancho=1100,alto=520,muestras=12,escala=.35,centro=[cx,.08,0],mallas=mallas,vistas=[dict(cam=[cx,.06,.9],mira=[cx,.06,0],orto=.2+.17*k,nombre='dorso'),dict(cam=[cx,.06,-.9],mira=[cx,.06,0],orto=.2+.17*k,nombre='palma'),dict(cam=[cx+.35,-.25,.6],mira=[cx,.06,0],orto=.2+.17*k,nombre='tres cuartos')]),open(f'{S}/r/{sys.argv[1]}_t.json','w'))
