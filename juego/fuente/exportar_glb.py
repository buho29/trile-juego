# Crea trile.blend y trile.glb a partir de trile_completo.blend y movimientos.json (no modifica los originales)
import bpy,json,os,numpy as np
AQ=os.path.dirname(os.path.abspath(__file__));BASE=os.path.dirname(AQ);AS=os.path.join(BASE,"assets")
bpy.ops.wm.open_mainfile(filepath=os.path.join(os.path.dirname(BASE),"trile_completo","trile_completo.blend"),load_ui=False)
D=json.load(open(os.path.join(AQ,"movimientos.json")));sc=bpy.context.scene;sc.frame_set(1);O=bpy.data.objects;rig=O["Remy.rig"]
pose={pb.name:(pb.location.copy(),pb.rotation_quaternion.copy() if pb.rotation_mode=='QUATERNION' else pb.matrix_basis.to_quaternion(),pb.scale.copy()) for pb in rig.pose.bones}
for o in list(O):
    if o.type in('CAMERA','LIGHT'):O.remove(o,do_unlink=True)
for o in O:
    o.animation_data_clear()
    for m in list(o.modifiers):
        if m.type=='MASK':o.modifiers.remove(m)
for a in list(bpy.data.actions):bpy.data.actions.remove(a)
for n,(l,q,s) in pose.items():pb=rig.pose.bones[n];pb.rotation_mode='QUATERNION';pb.location=l;pb.rotation_quaternion=q;pb.scale=s
# ---- texturas ligeras: color y relieve
TX=os.path.join(AQ,"texturas");os.makedirs(TX,exist_ok=True)
def pix(src,tam):
    im=bpy.data.images[src].copy();im.pixels[0];im.scale(tam,tam);im.update();p=np.empty(tam*tam*4,np.float32);im.pixels.foreach_get(p);return im,p
def img(src,tam,alfa=None,jpg=True):
    im,p=pix(src,tam)
    if alfa:
        p[3::4]=pix(alfa,tam)[1][0::4];im=bpy.data.images.new(src+"_a",tam,tam,alpha=True);im.alpha_mode='CHANNEL_PACKED';im.pixels.foreach_set(p);im.update()
    r=os.path.join(TX,src+(".jpg" if jpg else ".png"));im.filepath_raw=r;im.file_format='JPEG' if jpg else 'PNG';im.save()
    x=bpy.data.images.load(r,check_existing=False);x.name=src+"_juego"
    if alfa:x.alpha_mode='CHANNEL_PACKED'
    return x
def mat(m,dif,nor,tam,rug,alfa=None,corte=None):
    nt=m.node_tree;nt.nodes.clear();N=nt.nodes.new;out=N('ShaderNodeOutputMaterial');p=N('ShaderNodeBsdfPrincipled');nt.links.new(p.outputs[0],out.inputs[0])
    t=N('ShaderNodeTexImage');t.image=img(dif,tam,alfa,alfa is None);nt.links.new(t.outputs[0],p.inputs['Base Color'])
    if corte:
        c=N('ShaderNodeMath');c.operation='GREATER_THAN';c.inputs[1].default_value=corte;nt.links.new(t.outputs[1],c.inputs[0]);nt.links.new(c.outputs[0],p.inputs['Alpha'])
    elif alfa:nt.links.new(t.outputs[1],p.inputs['Alpha'])
    if nor:
        tn=N('ShaderNodeTexImage');tn.image=img(nor,tam);tn.image.colorspace_settings.name='Non-Color';nm=N('ShaderNodeNormalMap');nt.links.new(tn.outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],p.inputs['Normal'])
    p.inputs['Roughness'].default_value=rug;p.inputs['Metallic'].default_value=0
M=bpy.data.materials
mat(M['Bodymat'],'Remy_Body_Diffuse','Remy_Body_Normal',1024,.6)
mat(M['Topmat'],'Remy_Top_Diffuse','Remy_Top_Normal',1024,.85);mat(M['Bottommat'],'Remy_Bottom_Diffuse','Remy_Bottom_Normal',512,.85);mat(M['Shoesmat'],'Remy_Shoes_Diffuse','Remy_Shoes_Normal',512,.6)
mat(M['Hairmat'],'Remy_Hair_Diffuse',None,1024,.7,'Remy_Hair_Opacity',.4);mat(M['Eyelashmat'],'Remy_Body_Diffuse',None,512,.8,'Remy_Body_Opacity1')
# ---- vasos iguales colgados de su sitio; la bola va aparte
CASA={"A":(-.171,.43,-.3413),"B":(0,.43,-.3413),"C":(.171,.43,-.3413)};ref=O["Vaso_A"].data
sit={}
for l,c in CASA.items():
    e=O.new("sitio_"+l,None);sc.collection.objects.link(e);e.location=c;e.rotation_mode='QUATERNION';sit[l]=e
    v=O["Vaso_"+l];v.data=ref;v.name="vaso_"+l;v.parent=e;v.matrix_parent_inverse.identity();v.location=(0,0,0);v.rotation_mode='QUATERNION';v.rotation_quaternion=(1,0,0,0)
ref.name="vaso";ref.materials[0].name="vaso"
b=O["Canica"];b.name="bola";b.location=(0,.43,-.3413+.0125);O["Mesa"].name="mesa"
rig.name="Remy"
# ---- un movimiento = una pista con el mismo nombre en el esqueleto y en los tres sitios
def accion(o,nombre,curvas,n):
    act=bpy.data.actions.new(nombre+"__"+o.name);sl=act.slots.new(o.id_type,o.name);cb=act.layers.new("Capa").strips.new(type='KEYFRAME').channelbag(sl,ensure=True)
    for path,V in curvas:
        V=np.asarray(V,float)
        for i in range(V.shape[1]):
            fc=cb.fcurves.new(path,index=i);u=1 if len(V)==1 else n
            fc.keyframe_points.add(u);co=np.empty(2*u);co[0::2]=np.arange(u);co[1::2]=V[:u,i];fc.keyframe_points.foreach_set("co",co)
            for k in fc.keyframe_points:k.interpolation='LINEAR'
            fc.update()
    ad=o.animation_data or o.animation_data_create();t=ad.nla_tracks.new();t.name=nombre;s=t.strips.new(nombre,0,act);s.action_slot=sl;s.action_frame_start=0;s.action_frame_end=n-1;s.frame_start=0;s.frame_end=n-1;s.extrapolation='NOTHING';t.mute=True
for k,d in D.items():
    n=len(d["pos"]);cu=[]
    for bn,(l,q,s) in pose.items():
        h=bn.split(":")[-1];pt=f'pose.bones["{bn}"].'
        cu.append((pt+"rotation_quaternion",d["q"][h] if h in d["q"] else [list(q)]))
        if l.length>1e-6:cu.append((pt+"location",[list(l)]))
    accion(rig,k,cu,n)
    for i,l in enumerate("ABC"):accion(sit[l],k,[("location",[p[i] for p in d["pos"]]),("rotation_quaternion",[r[i] for r in d["rot"]])],n)
sc.render.fps=24;sc.frame_start=0;sc.frame_end=101
bpy.data.orphans_purge(do_recursive=True)
for im in bpy.data.images:
    if im.filepath and not im.packed_file and im.name.endswith("_juego"):im.pack()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(AS,"trile.blend"),compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(AS,"trile.glb"),export_format='GLB',export_animations=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_frame_range=False,export_reset_pose_bones=False,export_optimize_animation_size=True,export_yup=True,export_apply=False,export_skins=True,export_all_influences=False,export_image_format='AUTO',export_cameras=False,export_lights=False,export_extras=False)
print("CK",os.path.getsize(os.path.join(AS,"trile.glb"))/1e6,"MB");print("CK FIN")
