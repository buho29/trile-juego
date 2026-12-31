# Lee los modelos de la web (vienen comprimidos y con su textura) y los deja en r/web_<nombre>.npz: puntos, caras y UV por esquina, en los ejes del juego
import bpy,sys,os,numpy as np
S=os.path.dirname(os.path.abspath(__file__))
for n in sys.argv[1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f'{S}/arte/web/{n}.glb');o=next(x for x in bpy.data.objects if x.type=='MESH');bpy.context.view_layer.update();me=o.data;k=len(me.vertices);v=np.empty(k*3);me.vertices.foreach_get('co',v);W=np.array(o.matrix_world);v=v.reshape(-1,3)@W[:3,:3].T+W[:3,3]
    f=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',f);u=np.empty(len(me.loops)*2,np.float32);me.uv_layers[0].data.foreach_get('uv',u);assert len(f)==3*len(me.polygons)
    v=np.c_[-v[:,0],-v[:,1],v[:,2]]                    # x: su derecha; y: hacia el jugador; z: arriba
    q,inv=np.unique(np.round(v,6),axis=0,return_inverse=True);inv=inv.ravel();F=inv[f].reshape(-1,3);U=u.reshape(-1,3,2);ok=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]);np.savez(f'{S}/r/web_{n}.npz',V=q,F=F[ok],U=U[ok]);print(n,len(q),'puntos',ok.sum(),'caras; caja',q.min(0).round(3),q.max(0).round(3))
    for im in bpy.data.images:
        if im.size[0]>0:print('  imagen',im.name,im.size[:])
