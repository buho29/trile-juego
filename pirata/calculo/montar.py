# Monta pirata.blend y pirata.glb con los datos ya calculados. montar.py carpeta_de_datos salida.blend. Al acabar llama a exportar.py, que está al lado del .blend
import bpy,json,os,sys,math,numpy as np
from mathutils import Vector
D,SALB=sys.argv[1:3];SALG=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(SALB)),'../juego/assets/pirata.glb'));C=json.load(open(D+'/pirata_datos.json'));MOV=json.load(open(D+'/pirata_mov.json'));PZ=json.load(open(D+'/piezas.json'));E={k:dict(padre=e['padre'],p=np.array(e['p']),R=np.array(e['R']),largo=e['largo']) for k,e in C['esqueleto'].items()}
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.name='Pirata';O=bpy.data.objects
def imagen(f):
    f=os.path.normpath(f if os.path.isabs(f) else os.path.join(os.path.dirname(os.path.abspath(D)),f))
    n=os.path.basename(f);x=bpy.data.images.get(n) or bpy.data.images.load(f);x.name=n;x.pack();x.filepath='//texturas/'+n;return x
def material(n,color=None,imagen_=None,relieve=None,rug=.6,metal=0,alfa=0,brillo=0,dos=False,fuerza=1.,orm=None,vertices=False):
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;p=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED');p.inputs['Roughness'].default_value=rug;p.inputs['Metallic'].default_value=metal
    if color:p.inputs['Base Color'].default_value=(*color,1);m.diffuse_color=(*color,1)
    if brillo and color:p.inputs['Emission Color'].default_value=(*color,1);p.inputs['Emission Strength'].default_value=brillo
    if imagen_:
        t=nt.nodes.new('ShaderNodeTexImage');t.image=imagen(imagen_);nt.links.new(t.outputs[0],p.inputs['Base Color'])
        if alfa:c=nt.nodes.new('ShaderNodeMath');c.operation='GREATER_THAN';c.inputs[1].default_value=alfa;nt.links.new(t.outputs[1],c.inputs[0]);nt.links.new(c.outputs[0],p.inputs['Alpha'])
        if brillo:nt.links.new(t.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=brillo
    if relieve:t=nt.nodes.new('ShaderNodeTexImage');t.image=imagen(relieve);t.image.colorspace_settings.name='Non-Color';k=nt.nodes.new('ShaderNodeNormalMap');k.inputs['Strength'].default_value=fuerza;nt.links.new(t.outputs[0],k.inputs['Color']);nt.links.new(k.outputs[0],p.inputs['Normal'])
    if orm:t=nt.nodes.new('ShaderNodeTexImage');t.image=imagen(orm);t.image.colorspace_settings.name='Non-Color';k=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(t.outputs[0],k.inputs[0]);nt.links.new(k.outputs[1],p.inputs['Roughness']);nt.links.new(k.outputs[2],p.inputs['Metallic'])
    if vertices:t=nt.nodes.new('ShaderNodeVertexColor');t.layer_name='Color';nt.links.new(t.outputs[0],p.inputs['Base Color'])
    if vertices and brillo:p.inputs['Emission Color'].default_value=(.86,.80,.68,1);p.inputs['Emission Strength'].default_value=brillo
    m.use_backface_culling=not dos;return m
MAT={n:material(n,**m) for n,m in PZ['materiales'].items()}
# esqueleto
ar=bpy.data.armatures.new('Pirata');rig=O.new('Pirata',ar);sc.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
for k,b in E.items():e=ar.edit_bones.new(k);e.head=b['p'];e.tail=b['p']+b['R'][:,1]*max(b['largo'],.01);e.align_roll(Vector(b['R'][:,2]));e.use_connect=False
for k,b in E.items():
    if b['padre']:ar.edit_bones[k].parent=ar.edit_bones[b['padre']]
bpy.ops.object.mode_set(mode='OBJECT');ar.display_type='STICK';print('ejes: diferencia mayor',max(np.abs(np.array(ar.bones[k].matrix_local)[:3,:3]-b['R']).max() for k,b in E.items()))
def malla(n,f,mat):
    mat=[mat] if isinstance(mat,str) else mat;z=np.load(f,allow_pickle=True);V,F=z['V'].astype(float),z['F'];me=bpy.data.meshes.new(n);me.from_pydata(V.tolist(),[],[[int(i) for i in q if i>=0] for q in F]);me.polygons.foreach_set('use_smooth',[True]*len(F))
    if 'U' in z.files:uv=me.uv_layers.new(name='UVMap');uv.data.foreach_set('uv',z['U'].astype(np.float32).ravel())
    if 'C' in z.files:c=z['C'].astype(np.float32);a=me.color_attributes.new('Color','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[c,np.ones(len(c),np.float32)].ravel());me.color_attributes.render_color_index=0
    if 'M' in z.files:
        for m in mat:me.materials.append(MAT[m])
        me.polygons.foreach_set('material_index',z['M'].astype(np.int32))
    else:me.materials.append(MAT[mat if isinstance(mat,str) else mat[0]])
    o=O.new(n,me);sc.collection.objects.link(o);o.parent=rig;o.modifiers.new('Esqueleto','ARMATURE').object=rig
    K,W=[str(k) for k in z['K']],z['W'].astype(float);s=np.argsort(-W,1)[:,4:];np.put_along_axis(W,s,0,1);W/=np.maximum(W.sum(1,keepdims=True),1e-9)
    for j,k in enumerate(K):
        i=np.flatnonzero(W[:,j]>1e-4)
        if len(i):
            g=o.vertex_groups.new(name=k)
            for a in i:g.add([int(a)],float(W[a,j]),'REPLACE')
    gs=[g for g in z.files if g.startswith('G_')]
    if gs:
        o.shape_key_add(name='Base',from_mix=False)
        for g in gs:d=z[g].astype(float);d=np.where(np.abs(d).max(1,keepdims=True)>2e-5,d,0);k=o.shape_key_add(name=g[2:],from_mix=False);k.data.foreach_set('co',(V+d).ravel());k.slider_min=-1.5;k.slider_max=1.5
    if 'filo' in z.files:                      # aristas marcadas
        s=set(map(tuple,np.sort(z['filo'],1).tolist()))
        for e in me.edges:
            if tuple(sorted(e.vertices)) in s:e.use_edge_sharp=True
    if me.validate(clean_customdata=False):print(n,'tenía caras repetidas o vacías: quitadas')
    me.update();return o
for p in PZ['mallas']:
    o=malla(p['nombre'],D+'/'+p['npz'],p['material'])
    if p.get('suaviza'):                       # las manos se ven de cerca: una subdivisión redondea los dedos (y reparte pesos y colores)
        s=o.modifiers.new('Redondea','SUBSURF');s.levels=s.render_levels=p['suaviza']
        with bpy.context.temp_override(object=o,active_object=o):bpy.ops.object.modifier_move_to_index(modifier=s.name,index=0);bpy.ops.object.modifier_apply(modifier=s.name)
    print(p['nombre'],len(o.data.vertices),'puntos',sum(len(q.vertices)-2 for q in o.data.polygons),'triángulos')
# mesa, vasos y bola
Z=-.3413
def torno(n,perfil,lados,mat):
    V=[(q*math.cos(2*math.pi*i/lados),q*math.sin(2*math.pi*i/lados),z) for q,z in perfil for i in range(lados)];L=lados;F=[(a*L+i,a*L+(i+1)%L,(a+1)*L+(i+1)%L,(a+1)*L+i) for a in range(len(perfil)-1) for i in range(L)]
    V.append((0,0,perfil[-1][1]));F+=[((len(perfil)-1)*L+i,(len(perfil)-1)*L+(i+1)%L,len(V)-1) for i in range(L)]
    me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.polygons.foreach_set('use_smooth',[True]*len(F));me.materials.append(mat);me.update();return me
FUERA=[(.0390,.0006),(.0390,.0050),(.0372,.0085),(.0355,.0180),(.0327,.0490),(.0292,.0800),(.0280,.0975),(.0272,.1015),(.0255,.1022)]
dentro=[(.0002,.0985),(.0245,.0985),(.0262,.0970),(.0274,.0800),(.0309,.0490),(.0336,.0180),(.0352,.0060),(.0360,.0004)]
vaso=torno('vaso',dentro+[(.0378,0)]+FUERA+[(.0245,.1010),(.0002,.1010)],48,material('vaso',(.42,.045,.035),rug=.38))
CASA={'A':(-.171,.43,Z),'B':(0,.43,Z),'C':(.171,.43,Z)};sit={}
for l,c in CASA.items():
    e=O.new('sitio_'+l,None);sc.collection.objects.link(e);e.empty_display_size=.03;e.location=c;e.rotation_mode='QUATERNION';sit[l]=e;v=O.new('vaso_'+l,vaso);sc.collection.objects.link(v);v.parent=e;v.rotation_mode='QUATERNION'
bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=.012,location=(0,.43,Z+.0125));b=bpy.context.object;b.name=b.data.name='bola';bpy.ops.object.shade_smooth();b.data.materials.append(material('bola',(.9,.9,.88),rug=.25))
x,y0,y1=1.3,.1967,1.41;me=bpy.data.meshes.new('mesa');me.from_pydata([(-x,y0,Z-.04),(x,y0,Z-.04),(x,y1,Z-.04),(-x,y1,Z-.04),(-x,y0,Z),(x,y0,Z),(x,y1,Z),(-x,y1,Z)],[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);me.uv_layers.new(name='UVMap');me.materials.append(material('mesa',(.2,.2,.2)));o=O.new('mesa',me);sc.collection.objects.link(o)
# el cajón al que se sube: es bajito, y la mesa le viene alta
import random;random.seed(5);ALTO=C.get('pies',-.973);BAJO=-1.5;cj=(-.02,.075);AN,FO=.60,.46;Vc,Fc,Mc=[],[],[]
def tabla(x0,x1,y0,y1,z0,z1,m):
    n=len(Vc);j=lambda:random.uniform(-.0025,.0025);g=j(),j(),j();Vc.extend((x+(g[0] if z>.5 else 0),y+g[1],z+g[2]) for z in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1)));Fc.extend([tuple(n+i for i in q) for q in((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]);Mc.extend([m]*6)
G_=.018;xa,xb,ya,yb=cj[0]-AN/2,cj[0]+AN/2,cj[1]-FO/2,cj[1]+FO/2;n_=5;pa=(ALTO-G_-BAJO)/n_
for i in range(n_):
    z0,z1=BAJO+i*pa+.004,BAJO+(i+1)*pa-.004
    for y0,y1 in((ya,ya+G_),(yb-G_,yb)):tabla(xa,xb,y0,y1,z0,z1,random.randrange(3))
    for x0,x1 in((xa,xa+G_),(xb-G_,xb)):tabla(x0,x1,ya+G_,yb-G_,z0,z1,random.randrange(3))
for x in(xa-.010,xb-.045):
    for y0,y1 in((ya-.014,ya),(yb,yb+.014)):tabla(x,x+.055,y0,y1,BAJO,ALTO-G_,random.randrange(3))
for i in range(6):w=AN/6;tabla(xa+i*w+.003,xa+(i+1)*w-.003,ya-.012,yb+.012,ALTO-G_,ALTO,random.randrange(3))
me=bpy.data.meshes.new('cajon');me.from_pydata(Vc,[],Fc);[me.materials.append(material('madera%d'%i,c,rug=.82)) for i,c in enumerate(((.20,.105,.045),(.245,.130,.058),(.165,.085,.036)))];me.polygons.foreach_set('material_index',Mc);me.update();o=O.new('cajon',me);sc.collection.objects.link(o);bv=o.modifiers.new('b','BEVEL');bv.width=.003;bv.segments=1
bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.modifier_apply(modifier='b');o.select_set(False)
# un movimiento = una pista con el mismo nombre en el esqueleto y en los tres sitios
def accion(o,nombre,curvas,n):
    act=bpy.data.actions.new(nombre+'__'+o.name);sl=act.slots.new(o.id_type,o.name);cb=act.layers.new('Capa').strips.new(type='KEYFRAME').channelbag(sl,ensure=True)
    for path,V in curvas:
        V=np.asarray(V,float)
        for i in range(V.shape[1]):
            fc=cb.fcurves.new(path,index=i);u=1 if len(V)==1 else n;fc.keyframe_points.add(u);co=np.empty(2*u);co[0::2]=np.arange(u);co[1::2]=V[:u,i];fc.keyframe_points.foreach_set('co',co)
            for k in fc.keyframe_points:k.interpolation='LINEAR'
            fc.update()
    ad=o.animation_data or o.animation_data_create();t=ad.nla_tracks.new();t.name=nombre;s=t.strips.new(nombre,0,act);s.action_slot=sl;s.action_frame_start=0;s.action_frame_end=n-1;s.frame_start=0;s.frame_end=n-1;s.extrapolation='NOTHING';t.mute=True
for pb in rig.pose.bones:pb.rotation_mode='QUATERNION'
for k,d in MOV.items():
    n=len(d['pos']);accion(rig,k,[(f'pose.bones["{b}"].rotation_quaternion',d['q'].get(b,[[1,0,0,0]])) for b in E],n)
    for i,l in enumerate('ABC'):accion(sit[l],k,[('location',[p[i] for p in d['pos']]),('rotation_quaternion',[q[i] for q in d['rot']])],n)
for pb in rig.pose.bones:pb.rotation_quaternion=MOV['reposo']['q'].get(pb.name,[[1,0,0,0]])[0]
sc['suyo']=json.dumps(C['suyo'],separators=(',',':'))
sc.render.fps=24;sc.frame_start=0;sc.frame_end=101;bpy.data.orphans_purge(do_recursive=True)
os.makedirs(os.path.dirname(SALB),exist_ok=True);bpy.ops.wm.save_as_mainfile(filepath=SALB,compress=True)
import runpy;runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(SALB)),'exportar.py'))      # las mismas opciones que al exportar a mano
print('CK',round(os.path.getsize(SALG)/1e6,2),'MB glb',round(os.path.getsize(SALB)/1e6,2),'MB blend');print('CK FIN')

