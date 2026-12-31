# Aligera una malla densa por zonas: aligera_z.py entrada.npz(V,F,zona) salida.npz caras [caras de la zona 1] ... La zona de más número se aligera menos.
# Cada pasada solo toca su zona (grupo de vértices), así que las piezas siguen cosidas. La zona 4, si la hay (alrededor de la boca, que se estira mucho), acaba con los triángulos parejos
import bpy,sys,numpy as np
en,sal=sys.argv[1:3];metas=[int(a) for a in sys.argv[3:]]
for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
z=np.load(en);V,F,Z=z['V'].astype(float),z['F'].astype(np.int32),z['zona'].ravel().astype(int);me=bpy.data.meshes.new('m');me.vertices.add(len(V));me.vertices.foreach_set('co',V.ravel());me.loops.add(len(F)*3);me.loops.foreach_set('vertex_index',F.ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,len(F)*3,3,dtype=np.int32));me.update(calc_edges=True);o=bpy.data.objects.new('m',me);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
at=me.attributes.new('zona','INT','POINT');at.data.foreach_set('value',Z.astype(np.int32));bpy.ops.object.mode_set(mode='EDIT');bpy.context.tool_settings.mesh_select_mode=(True,False,False)
import bmesh
for k,meta in enumerate(metas):
    if meta<=0:continue
    bm=bmesh.from_edit_mesh(me);l=bm.verts.layers.int['zona']
    for v in bm.verts:v.select=False
    for f in bm.faces:f.select=False
    n=0
    for f in bm.faces:
        if all(v[l]==k for v in f.verts):f.select=True;n+=1
    bm.select_flush_mode();bmesh.update_edit_mesh(me)
    if n>meta:bpy.ops.mesh.decimate(ratio=meta/n)
    print('zona',k,'de',n,'caras a',meta)
pareja=len(metas)>4
if pareja:
    bm=bmesh.from_edit_mesh(me);l=bm.verts.layers.int['zona']
    for v in bm.verts:v.select=False
    for f in bm.faces:f.select=False
    for f in bm.faces:f.select=all(v[l]==4 for v in f.verts)
    bm.select_flush_mode();bmesh.update_edit_mesh(me);bpy.ops.mesh.quads_convert_to_tris();bpy.ops.mesh.beautify_fill(angle_limit=.7)
bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.quads_convert_to_tris();bpy.ops.object.mode_set(mode='OBJECT')
Vn=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',Vn);Fn=np.empty(len(me.polygons)*3,np.int32);me.loops.foreach_get('vertex_index',Fn);Vn,Fn=Vn.reshape(-1,3),Fn.reshape(-1,3)
if pareja:                                             # los puntos se reparten resbalando por la superficie de verdad
    from mathutils.bvhtree import BVHTree
    q=(Z[F]>=2).any(1)&(V[F,1].mean(1)>-.02);us,ix=np.unique(F[q],return_inverse=True);T=BVHTree.FromPolygons(V[us].tolist(),ix.reshape(-1,3).tolist());zo=np.empty(len(Vn),np.int32);me.attributes['zona'].data.foreach_get('value',zo);a=np.r_[Fn[:,0],Fn[:,1],Fn[:,2],Fn[:,1],Fn[:,2],Fn[:,0]];b=np.r_[Fn[:,1],Fn[:,2],Fn[:,0],Fn[:,0],Fn[:,1],Fn[:,2]];n=np.maximum(np.bincount(a,minlength=len(Vn)),1);fuera=np.bincount(a,zo[b]!=4,len(Vn))>0;i=np.flatnonzero((zo==4)&~fuera)
    for _ in range(14):
        m=np.stack([np.bincount(a,Vn[b,c],len(Vn))/n for c in range(3)],1);P=Vn[i]+.6*(m[i]-Vn[i]);Vn[i]=[T.find_nearest(p,.004)[0] or p for p in P.tolist()]
    print('emparejados',len(i),'puntos')
np.savez(sal,V=Vn,F=Fn);print('de',len(F),'a',len(me.polygons),'caras',len(Vn),'puntos')
