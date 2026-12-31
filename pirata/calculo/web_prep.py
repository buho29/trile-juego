# De los modelos de la web a lo que usan los demás guiones (r/obj_<nombre>.npz): color por punto sacado de su textura, y cada uno puesto en su sitio y a su tamaño
import numpy as np,json,struct,io,sys
from PIL import Image
from cine import S
def textura(n,cual=0):                                # 0: color (lineal); 1: verde = rugosidad, azul = metal
    b=open(f'{S}/arte/web/{n}.glb','rb').read();k=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+k]);v=j['bufferViews'][j['images'][cual]['bufferView']];o=20+k+8+v.get('byteOffset',0);a=np.asarray(Image.open(io.BytesIO(b[o:o+v['byteLength']])).convert('RGB')).astype(np.float32)/255
    return a if cual else np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).astype(np.float32)
def toma(T,uv):                                       # bilineal
    H,W=T.shape[:2];x=np.clip(uv[:,0]*W-.5,0,W-1.001);y=np.clip((1-uv[:,1])*H-.5,0,H-1.001);i,j=y.astype(int),x.astype(int);f,g=(y-i)[:,None],(x-j)[:,None];return (T[i,j]*(1-g)+T[i,j+1]*g)*(1-f)+(T[i+1,j]*(1-g)+T[i+1,j+1]*g)*f
def lee(n):return np.load(f'{S}/r/web_{n}.npz')
if __name__=='__main__':
    M={n:(m['e'],np.array(m['R']),np.array(m['t'])) for n,m in json.load(open(S+'/r/web_sitio.json')).items()}      # escala, giro y sitio de cada uno: los dos bustos, uno encima del otro
    for n,(e,R,t) in M.items():
        w=lee(n);F=w['F'];U=w['U'];V=e*w['V']@R.T+t;T=textura(n);C=np.zeros((len(V),3));k=np.zeros(len(V))
        for i in range(3):
            q=toma(T,U[:,i])
            for a in range(3):C[:,a]+=np.bincount(F[:,i],q[:,a],len(V))
            k+=np.bincount(F[:,i],minlength=len(V))
        # los bustos se trabajan en espejo, con el parche a su izquierda, como espera el resto; web_piezas.py les da la vuelta al acabar
        if n!='cuerpo':V=V*[-1,1,1];F=F[:,::-1]
        np.savez(f'{S}/r/obj_w{n}.npz',V=V,F=F,C=C/k[:,None],Cc=toma(T,U.mean(1)).astype(np.float32));lo,hi=V.min(0),V.max(0);c=(lo+hi)/2;an=np.ptp(V,axis=0).max()*1.04
        json.dump(dict(sal='ob_w'+n,ancho=900,alto=900,muestras=5,escala=1.2,centro=c.tolist(),ambiente=1.,mallas=[dict(npz=f'{S}/r/obj_w{n}.npz',nombre='o',C='C',rug=.7)],vistas=[dict(cam=[c[0],c[1]+3,c[2]],mira=c.tolist(),orto=an,nombre=n)]),open(f'{S}/r/ob_w{n}_t.json','w'));print(n,lo.round(3),hi.round(3))
