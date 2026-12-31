# UV para una malla: desdobla.py entrada.npz(V,F) salida.npz [margen] [ángulo]
import bpy,sys,numpy as np,math
en,sal=sys.argv[1:3];marg=float(sys.argv[3]) if len(sys.argv)>3 else .0025;ang=float(sys.argv[4]) if len(sys.argv)>4 else 62
for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
z=np.load(en);me=bpy.data.meshes.new('m');me.from_pydata(z['V'].astype(float).tolist(),[],[[int(i) for i in f if i>=0] for f in z['F']]);me.update();o=bpy.data.objects.new('m',me);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(ang),island_margin=marg,area_weight=.2,correct_aspect=True,scale_to_bounds=False);bpy.ops.object.mode_set(mode='OBJECT')
U=np.empty(len(me.loops)*2);me.uv_layers.active.data.foreach_get('uv',U);np.savez(sal,V=z['V'],F=z['F'],U=U.reshape(-1,2));print('desdoblada',len(me.polygons),'caras')
