# Desdobla cada zona de cartas.py por separado y las coloca en la textura: desdobla_z.py entrada.npz salida.npz [margen]. peso: cuánto más grande se quiere cada cara
import bpy,sys,numpy as np,bmesh
en,sal=sys.argv[1:3];marg=float(sys.argv[3]) if len(sys.argv)>3 else .003
for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
z=np.load(en);V,F,C,W=z['V'].astype(float),z['F'],z['carta'].copy(),z['peso'];me=bpy.data.meshes.new('m');me.from_pydata(V.tolist(),[],F.tolist());me.update();o=bpy.data.objects.new('m',me);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
me.uv_layers.new(name='UVMap');P=V[F];nn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);A3=np.linalg.norm(nn,axis=1)/2+1e-14;n=len(me.loops);cr=lambda a,b:a[...,0]*b[...,1]-a[...,1]*b[...,0]
def pisadas(u,p):                                    # sitios en los que una zona, ya plana, se pisa a sí misma: devuelve los dos trozos (puntos en 3D), o nada
    g=np.array([(i,j,6-i-j) for i in range(7) for j in range(7-i)],float)/6;q=np.einsum('gk,nkd->ngd',g,u).reshape(-1,2);w=np.einsum('gk,nkd->ngd',g,p).reshape(-1,3);lado=np.sqrt(np.abs(cr(u[:,1]-u[:,0],u[:,2]-u[:,0])).sum()/2)/110;c=((q-q.min(0))/lado).astype(int);k=c[:,0]*100000+c[:,1];o=np.lexsort((w[:,2],w[:,1],w[:,0],k));k,w=k[o],w[o];j=np.flatnonzero(np.r_[True,k[1:]!=k[:-1]]);f=np.r_[j[1:],len(k)]-1;m=np.linalg.norm(w[j]-w[f],axis=1)>.006;return m.mean(),w[j][m],w[f][m]
for vuelta in range(6):
    bm=bmesh.new();bm.from_mesh(me);bm.faces.ensure_lookup_table()
    for e in bm.edges:e.seam=bool(len(e.link_faces)!=2 or C[e.link_faces[0].index]!=C[e.link_faces[1].index])
    bm.to_mesh(me);bm.free();bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.unwrap(method='ANGLE_BASED',fill_holes=True,margin=.001);bpy.ops.object.mode_set(mode='OBJECT')
    U=np.empty(n*2);uv=me.uv_layers.active.data;uv.foreach_get('uv',U);U=U.reshape(-1,3,2);partidas=0
    for k in range(C.max()+1):                       # cada zona, a su tamaño de verdad; si el desdoblado ha salido mal, vale una foto de frente a la zona; y si se pisa, se parte en dos
        i=np.flatnonzero(C==k)
        if not len(i):continue
        u=U[i];s=cr(u[:,1]-u[:,0],u[:,2]-u[:,0])/2;s=s*(np.sign(s.sum()) or 1);r=np.abs(s)/A3[i];med=np.median(r)+1e-15;mal=A3[i][(s<=0)|(r>25*med)|(r<med/25)].sum()/A3[i].sum();x=nn[i].sum(0);d=x/np.linalg.norm(x);x=np.cross([0,0,1.] if abs(d[2])<.8 else [0,1.,0],d);x/=np.linalg.norm(x);y=np.cross(d,x);v=np.stack([P[i]@x,P[i]@y],-1);s=cr(v[:,1]-v[:,0],v[:,2]-v[:,0])/2
        if mal>.03 or r.max()>400*med:u=v
        q,a,b=pisadas(u,P[i])
        if q>.004 and vuelta<5:                      # las dos semillas, en los trozos que se pisan
            a,b=np.median(a,0),np.median(b,0);c=P[i].mean(1);t=np.linalg.norm(c-b,axis=1)<np.linalg.norm(c-a,axis=1)
            if 20<t.sum()<len(t)-20:C[i[t]]=C.max()+1;partidas+=1
        e=np.sqrt(np.average(W[i],weights=A3[i])**2*A3[i].sum()/max(np.abs(cr(u[:,1]-u[:,0],u[:,2]-u[:,0])).sum()/2,1e-15));U[i]=(u-u.reshape(-1,2).mean(0))*e+[k*3,0]
    print('vuelta',vuelta,'zonas',len(np.unique(C)),'partidas',partidas)
    if not partidas:break
uv.foreach_set('uv',U.ravel())
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.pack_islands(rotate=True,margin=marg,shape_method='CONCAVE');bpy.ops.object.mode_set(mode='OBJECT')
U=np.empty(n*2);me.uv_layers.active.data.foreach_get('uv',U);U=U.reshape(-1,3,2);s=cr(U[:,1]-U[:,0],U[:,2]-U[:,0]);a=np.abs(s)/2;np.savez(sal,V=z['V'],F=z['F'],U=U.reshape(-1,2));print('desdoblada',len(F),'caras; ocupa %.0f %%; del revés %d'%(a.sum()*100,min((s>0).sum(),(s<0).sum())))
