# Limpia y aligera una malla densa: aligera.py entrada.npz(V,F) salida.npz caras [voxel mm; 0 = no remallar] [suaviza]
import bpy,sys,numpy as np
en,sal,car=sys.argv[1],sys.argv[2],int(sys.argv[3]);vx=float(sys.argv[4])/1000 if len(sys.argv)>4 else 0;su=int(sys.argv[5]) if len(sys.argv)>5 else 0
for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
z=np.load(en);V,F=z['V'].astype(float),z['F'][:,:3].astype(np.int32);me=bpy.data.meshes.new('m');me.vertices.add(len(V));me.vertices.foreach_set('co',V.ravel());me.loops.add(len(F)*3);me.loops.foreach_set('vertex_index',F.ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,len(F)*3,3,dtype=np.int32));me.update(calc_edges=True);me.validate();o=bpy.data.objects.new('m',me);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
if vx:r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=vx;r.adaptivity=0
if su:s=o.modifiers.new('s','SMOOTH');s.factor=.5;s.iterations=su
dg=bpy.context.evaluated_depsgraph_get();n=len(o.evaluated_get(dg).data.polygons);tri=sum(len(p.vertices)-2 for p in o.evaluated_get(dg).data.polygons)
d=o.modifiers.new('d','DECIMATE');d.ratio=min(1,car/max(tri,1));d.use_collapse_triangulate=True
dg.update();e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;Vn=np.empty(len(e.vertices)*3);e.vertices.foreach_get('co',Vn);Fn=np.array([list(p.vertices) for p in e.polygons]);np.savez(sal,V=Vn.reshape(-1,3),F=Fn);print('de',len(F),'a',len(Fn),'caras',len(Vn)//3,'puntos')
