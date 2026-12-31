# Junta el esqueleto nuevo, los 13 movimientos y las manos en datos para Blender y para el juego
import pickle,json,sys
from piel_brazo import *
from codos import polos
from recoge import locales
CABEZA=json.load(open(S+'/r/cabeza_sitio.json')) if __import__('os').path.exists(S+'/r/cabeza_sitio.json') else None     # dónde van la cabeza y los ojos
def codo_phi(l,So,W,phi):
    v=W-So;L=min(np.linalg.norm(v),(LA+LF)*.999);e=u(v);ca=(LA**2+L**2-LF**2)/(2*LA*L);o,d=polos(e[None],SG[l]);return So+e*LA*ca+(o[0]*np.cos(phi)+d[0]*np.sin(phi))*LA*np.sqrt(max(1-ca*ca,0)),So+e*L
def esqueleto():
    E={}
    def pon(k,padre,p,R,largo):E[k]=dict(padre=padre,p=np.array(p,float),R=np.array(R,float),largo=float(largo))
    for k in('Hips','Spine','Spine1','Spine2','Neck','Head'):pon(k,B[k]['padre'],B[k]['p'],B[k]['R'],B[k]['largo'])
    if CABEZA:E['Neck']['p']=np.array(CABEZA['Neck']);E['Head']['p']=np.array(CABEZA['Head'])
    for l in LADOS:pon(l+'Eye','Head',CABEZA[l+'Eye'] if CABEZA else B[l+'Eye']['p'],B['Head']['R'],.03)
    for l in LADOS:
        m=BR[l];pon(l+'Shoulder','Spine2',B[l+'Shoulder']['p'],B[l+'Shoulder']['R'],B[l+'Shoulder']['largo']);pon(l+'Arm',l+'Shoulder',m['S0'],m['Rt'],LA);pon(l+'ForeArm',l+'Arm',m['E0'],m['Rf'],LF);pon(l+'Hand',l+'ForeArm',m['W0'],m['R0'],.085)
        for f,n in enumerate(DEDOS):
            for j in range(4):pon(f'{l}Hand{n}{j+1}',l+'Hand' if j==0 else f'{l}Hand{n}{j}',m['J'][f,j],m['A'][f,min(j,2)],np.linalg.norm(m['J'][f,j+1]-m['J'][f,j]) if j<3 else .012)
        q=log(m['Rt'].T@m['Rf']);pon(f'aux_{l}Hombro',l+'Shoulder',m['S0'],m['Rt'],.05);pon(f'aux_{l}Brazo',l+'Shoulder',m['S0'],m['Rt'],.08);pon(f'aux_{l}Codo',l+'Arm',m['E0'],m['Rt']@exp(q/2),.05)
        for k,x in dict(Ante1=.42,Ante2=.80).items():pon(f'aux_{l}{k}',l+'ForeArm',m['E0']+(m['W0']-m['E0'])*x,m['Rf'],.05)
    return E
def mueve(E,res,co):
    sal={}
    for k,o in res.items():
        n=o['n'];T=o['T'];Rw={b:np.zeros((n,3,3)) for b in E};Pw={}
        for b in('Hips','Spine','Spine1','Spine2','Neck','Head','LeftShoulder','RightShoulder'):Rw[b]=T['R'][b].copy()
        for l in LADOS:
            Rw[l+'Eye']=Rw['Head'];yw,ph=co[k][l]['yaw'],co[k][l]['phi']
            hold=o[l]['hold'];h=np.flatnonzero(hold>=0);A0=E[l+'Shoulder']['R'].T@E[l+'Arm']['R'];y0=A0[:,1]
            for i in range(n):
                So=T['P'][l+'Arm'][i];W,H=o[l]['P'][i].copy(),o[l]['R'][i].copy()
                if len(h):                    # el giro extra de la mano alrededor de su vaso; fuera del agarre se va perdiendo
                    a=min(max(i,h[0]),h[-1]);v=hold[a];y=yw[a] if len(yw)==n else 0;q=1. if a==i else ss(1-abs(i-a)/14);c=o['pos'][a][v];C=q2m(o['rot'][a][v]);X=exp(log(C@Rz(y)@C.T)*q);W=(o['pos'][i][v] if a==i else c)+X@(W-(o['pos'][i][v] if a==i else c));H=X@H
                El,W2=codo_phi(l,So,W,ph[i]);Hs,d=huesos(l,So,El,W,H,falanges(l,o[l]['A'][i]))
                for b,x in Hs.items():Rw[b][i]=x[0]
                for f in DEDOS:Rw[f'{l}Hand{f}4'][i]=Rw[f'{l}Hand{f}3'][i]
                Rs=Rw[l+'Shoulder'][i];d1=Rs.T@Hs[l+'Arm'][0][:,1];ax=np.cross(y0,d1);s=np.linalg.norm(ax);Qm=exp(ax/s*np.arctan2(s,y0@d1)) if s>1e-9 else np.eye(3);Rw[f'aux_{l}Brazo'][i]=Rs@Qm@A0;Rw[f'aux_{l}Hombro'][i]=Rs@A0@exp(log(A0.T@Qm@A0)/2)
        q={}
        for b,e in E.items():
            p=e['padre']
            if p is None:L=np.einsum('ij,njk->nik',e['R'].T,Rw[b])
            else:L=np.einsum('ji,njk->nik',E[p]['R'].T@e['R'],np.einsum('nji,njk->nik',Rw[p],Rw[b]))
            x=m2q(L)
            for i in range(1,n):
                if x[i]@x[i-1]<0:x[i]=-x[i]
            if x[0,0]<0:x=-x
            q[b]=x[:1] if np.abs(x-x[0]).max()<1e-6 else x
        sal[k]=dict(q=q,pos=o['pos'],rot=o['rot'])
    return sal
def manos():
    o=dict(puno={},recoge={},palma={},tuerto='R',bocas=1,tope=dict(cabeza=.05,sube=.28,baja=.14,parpado=.30),baja=.085,enLaMano=dict(Right=[-180,3,.25,.038,-.299,-.012],Left=[90,-2,.25,-.160,-.309,.085]))                       # tuerto: en qué ojo lleva el parche, y el guiño se hace de otra manera; bocas: trae una boca entera para cada cara, y el juego usa las suyas; tope: hasta dónde agacha la cabeza (con el sombrero, si la baja más se queda a oscuras) y suben y bajan los ojos (son grandes: si no, el iris se esconde)
    for l in LADOS:
        A=np.array(CJ[l]['ang']);C=A.copy();C[3:,:4]=CJ[l]['puno'];R_=np.array(json.load(open(f'{S}/r/recoge_{l}.json'))['recoge']);nom=[f'{l}Hand{d}{j}' for d in('Ring','Pinky') for j in(1,2,3)]
        for k,a in(('puno',C),('recoge',R_)):o[k][l]={n:np.round(q,5).tolist() for n,q in zip(nom,locales(MANO[l],a))}
        o['palma'][l]=np.round(CJ[l]['bola'],5).tolist()
    # cómo enseña las manos: medidas de la derecha, en los ejes del juego (x a su derecha, y arriba, z hacia él)
    o['muestra']=dict(va=[.300,-.215,-.330],sitio=[.262,-.150,-.385],vuelve=[.295,-.205,-.355],canto=[[-.30,.05,-.95],[-.90,-.35,.20]],arriba=[[-.36,-.12,-.93],[-.20,.78,-.58]],gira=0,baja=1,abre=.15)
    o['abierta']={}
    for l in LADOS:F=falanges(l,AB[l]);o['abierta'][l]={h:np.round(Rot.from_matrix(R).as_quat(),5).tolist() for h,R in F.items()}
    f=S+'/r/forma.json'
    if __import__('os').path.exists(f):o['forma']=json.load(open(f))
    # con la mano abierta, la bola se posa en el hueco de la palma
    o['posada']={}
    for l in LADOS:
        m=MANO[l];V=m.V.numpy();N=m.N.numpy();w=m.W[:,0].numpy();c=np.array([-.008*SG[l],.060]);k=(w>.5)&(N[:,2]>.4)&(np.hypot(V[:,0]-c[0],V[:,1]-c[1])<.016);z=V[k,2];o['posada'][l]=[round(float(c[0]),5),round(float(c[1]),5),round(float(np.sort(z)[-3:].mean()+.0118),5)]
    o['mesa']={}
    for l in LADOS:
        x=json.load(open(f'{S}/r/puno_mesa_{l}.json'));Ro=np.array(ME['Rh']);Ro=Ro if l=='Right' else np.diag([-1.,1,1])@Ro@np.diag([-1.,1,1]);F=falanges(l,np.array(x['ang']));o['mesa'][l]=dict(sube=round(x['z']-ME['z'],5),giro=np.round(Rot.from_matrix(Ro.T@np.array(x['Rh'])).as_quat(),5).tolist(),dedos={h:np.round(Rot.from_matrix(R).as_quat(),5).tolist() for h,R in F.items()})
    f=S+'/r/pesca.json'
    if __import__('os').path.exists(f):x=json.load(open(f));o['pesca']=x['pesca'];o['lejos']=dict(Right=.068,Left=x['lejos'])
    if CABEZA:E_h=np.array(CABEZA['Head']);Rh=B['Head']['R'];bo=json.load(open(S+'/r/boca.json')) if __import__('os').path.exists(S+'/r/boca.json') else None;o['boca']=dict(sitio=np.round(Rh.T@(np.array(bo)-E_h),4).tolist() if bo else [0,.0,.12],lado=.155)
    return o
if __name__=='__main__':
    E=esqueleto();res=pickle.load(open(S+'/r/retarget.pkl','rb'));co=pickle.load(open(S+'/r/codos.pkl','rb'));M=mueve(E,res,co);peor=(0.,'','')
    for k,m in M.items():
        for b,x in m['q'].items():
            if len(x)>1:peor=max(peor,(float(np.degrees(2*np.arccos(np.clip(np.abs((x[1:]*x[:-1]).sum(1)),0,1))).max()),k,b))
    print('huesos',len(E),'| mayor giro entre fotogramas',peor)
    r=lambda a,n=6:np.round(np.asarray(a,float),n).tolist()
    json.dump(dict(esqueleto={k:dict(padre=e['padre'],p=r(e['p']),R=r(e['R'],7),largo=e['largo']) for k,e in E.items()},suyo=manos()),open(S+'/r/pirata_datos.json','w'));json.dump({k:dict(q={b:r(x,5) for b,x in m['q'].items()},pos=r(m['pos'],5),rot=r(m['rot'],5)) for k,m in M.items()},open(S+'/r/pirata_mov.json','w'));print('escrito')

