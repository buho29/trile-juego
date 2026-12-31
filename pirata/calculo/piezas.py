# Todas las piezas con sus pesos y sus materiales, listas para montar.py
import json,pickle,os,shutil,numpy as np
from ropa import *
ESP=[('Hips',-.556),('Spine',-.466),('Spine1',-.360),('Spine2',-.234)]
def pesos_tronco(V):                          # por altura, la columna; cerca de la sisa, algo de clavícula y de la mitad del giro del brazo
    z=V[:,2];o={k:np.zeros(len(V)) for k,_ in ESP};c=[-.53,-.42,-.30];w=[ss((z-a+.05)/.10) for a in c]
    o['Hips']=1-w[0];o['Spine']=w[0]*(1-w[1]);o['Spine1']=w[1]*(1-w[2]);o['Spine2']=w[2]*1.
    for l,s in(('Right',1),('Left',-1)):
        a=(V[:,0]-CX)*s;sub=ss((a-.085)/.10)*ss((z+.27)/.13);h=.50*ss((a-.150)/.062)*ss((z+.285)/.09);cl=.40*sub*(1-h)
        for k in o:
            if not k.startswith(('aux','Left','Right')):o[k]=o[k]*(1-h-cl)
        o[l+'Shoulder']=cl;o[f'aux_{l}Hombro']=h
    return o
def pesos_manga(V,l,s):                       # sale de la sisa con los pesos del chaleco y enseguida va con el brazo
    a=(V[:,0]-CX)*s;t=ss((a-.205)/.050);u_=ss((a-.215)/.085);b=pesos_tronco(V);o={k:v*(1-t) for k,v in b.items()};o[f'aux_{l}Hombro']+=t*(1-u_);o[f'aux_{l}Brazo']=t*u_;return o
def guarda_pz(n,V,F,U,W,**mas):K=[k for k in W if W[k].max()>1e-4];np.savez_compressed(f'{S}/r/pz_{n}.npz',V=V,F=F,U=U,K=np.array(K),W=np.stack([W[k] for k in K],1),**mas)
MAL=[];MATS={}
def ropa():
    z=np.load(S+'/r/ho_tronco.npz');guarda_pz('Ropa',z['V'],z['F'],z['U'],pesos_tronco(z['V']));MATS['ropa']=dict(imagen_='../texturas/tronco.jpg',relieve='../texturas/tronco_relieve.jpg',orm='../texturas/tronco_orm.jpg',dos=True);MAL.append(dict(nombre='Ropa',npz='pz_Ropa.npz',material='ropa'))
    z=np.load(S+'/r/ho_piernas.npz');guarda_pz('Piernas',z['V'],z['F'],z['U'],{'Hips':np.ones(len(z['V']))});MATS['piernas']=dict(imagen_='../texturas/piernas.jpg',relieve='../texturas/piernas_relieve.jpg',orm='../texturas/piernas_orm.jpg',dos=True);MAL.append(dict(nombre='Piernas',npz='pz_Piernas.npz',material='piernas'))
    for l,s in(('Right',1),('Left',-1)):z=np.load(f'{S}/r/manga_{l}.npz');guarda_pz('Manga'+l,z['V'],z['F'],z['U'],pesos_manga(z['V'],l,s));MATS['manga'+l]=dict(imagen_=f'../texturas/manga_{l}.jpg',relieve=f'../texturas/manga_{l}_relieve.jpg',rug=.92);MAL.append(dict(nombre='Manga'+l,npz=f'pz_Manga{l}.npz',material='manga'+l))
def oro(n=256):                                        # oro viejo, martillado: del tono de la hebilla
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    a=np.random.default_rng(4);f=lambda k:(lambda r:(r-r.mean())/r.std())(gaussian_filter(a.standard_normal((n,n)),k,mode='wrap'));h=f(9)*.9+f(3.5)*.45;m=np.clip(.5+.22*f(22)+.16*f(5),0,1)[...,None];c=np.array([.36,.150,.034])*(1-m)+np.array([.76,.395,.085])*m;c=np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055);Image.fromarray((c*255+.5).astype(np.uint8)).save(S+'/../texturas/oro.jpg',quality=88);dx,dy=np.gradient(h,axis=1),np.gradient(h,axis=0);v=np.stack([-dx*.38,dy*.38,np.ones_like(h)],-1);v/=np.linalg.norm(v,axis=-1,keepdims=True);Image.fromarray(((v*.5+.5)*255+.5).astype(np.uint8)).save(S+'/../texturas/oro_relieve.jpg',quality=88)
def ribetes():
    z=[np.load(f'{S}/r/ribete_{l}.npz') for l in('Right','Left')];V=np.r_[z[0]['V'],z[1]['V']];F=np.r_[z[0]['F'],z[1]['F']+len(z[0]['V'])];K=[k for k in pesos_tronco(V)];W=pesos_tronco(V);oro();np.savez_compressed(S+'/r/pz_Ribetes.npz',V=V,F=F,U=np.r_[z[0]['U'],z[1]['U']],K=np.array(K),W=np.stack([W[k] for k in K],1));MATS['oro']=dict(imagen_='../texturas/oro.jpg',relieve='../texturas/oro_relieve.jpg',rug=.42,metal=.70);MAL.append(dict(nombre='Ribetes',npz='pz_Ribetes.npz',material='oro'))
def brazos():
    o=pickle.load(open(S+'/r/brazos_c.pkl','rb'));V=[];F=[];U=[];C=[];M=[];K=sorted({k for m in o.values() for k in m['W']});W=[];n=0
    for l,m in o.items():C.append(m['C']);M.append(m['M']);V.append(m['V']);F.append(np.where(m['F']>=0,m['F']+n,-1));U.append(m['U']);W.append(np.stack([m['W'].get(k,np.zeros(len(m['V']))) for k in K],1));n+=len(m['V'])
    mas={}
    if not os.path.exists(S+'/r/pz_Cabeza.npz'):mas={'G_'+g:np.eye(3)[2]*1e-4*(np.arange(n)==0)[:,None] for g in('cierraL','cierraR','guina','cejaL','cejaR','ceno','sonrieL','sonrieR','abre','dientes','morros')}
    np.savez_compressed(S+'/r/pz_Body.npz',V=np.concatenate(V),F=np.concatenate(F),U=np.concatenate(U),K=np.array(K),W=np.concatenate(W),C=np.concatenate(C),M=np.concatenate(M),**mas);MATS['piel']=dict(vertices=True,rug=.62);MATS['una']=dict(color=[.66,.36,.27],rug=.32);MAL.append(dict(nombre='Body',npz='pz_Body.npz',material=['piel','una'],suaviza=1))
def cabeza():
    MATS['cabeza']=dict(imagen_='../texturas/cabeza.jpg',relieve='../texturas/cabeza_relieve.jpg',orm='../texturas/cabeza_orm.jpg',dos=True);MATS['cuello']=dict(imagen_='../texturas/cuello.jpg',relieve='../texturas/cuello_relieve.jpg',orm='../texturas/cuello_orm.jpg',dos=True);MATS['boca']=dict(color=[.055,.009,.008],rug=1.,dos=True);MATS['ojos']=dict(imagen_='../texturas/ojo.jpg',rug=.12);MATS['dientes']=dict(imagen_='../texturas/diente.jpg',rug=.30,brillo=.34);MATS['lengua']=dict(color=[.62,.20,.17],rug=.5)
    MAL.extend([dict(nombre='Cabeza',npz='pz_Cabeza.npz',material=['cabeza','boca','cuello']),dict(nombre='Ojos',npz='pz_Ojos.npz',material='ojos'),dict(nombre='Dientes',npz='pz_Dientes.npz',material='dientes'),dict(nombre='Lengua',npz='pz_Lengua.npz',material='lengua')])
if __name__=='__main__':
    ropa();ribetes();brazos()
    if os.path.exists(S+'/r/pz_Cabeza.npz'):cabeza()
    json.dump(dict(materiales=MATS,mallas=MAL),open(S+'/r/piezas.json','w'),indent=1);print([m['nombre'] for m in MAL])
