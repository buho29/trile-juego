# Dibuja mallas con Cycles en la CPU (no usa la gráfica): visor.py trabajo.json
# trabajo: {sal, ancho, alto, muestras, vistas:[{cam:[x,y,z],mira:[x,y,z],fov,nombre,ver:[...]}], mallas:[{npz,V,F,C,color,rug,metal,nombre,suave}]}
import bpy,json,sys,os,numpy as np
from mathutils import Vector
j=json.load(open(sys.argv[1]));S=os.path.dirname(os.path.abspath(__file__))
for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=j.get('muestras',10);sc.cycles.use_denoising=True;sc.cycles.max_bounces=3;sc.render.resolution_x=j.get('ancho',520);sc.render.resolution_y=j.get('alto',420);sc.render.resolution_percentage=100;sc.view_settings.view_transform=j.get('tono','Standard');sc.render.image_settings.file_format='JPEG'
w=bpy.data.worlds.new('m');sc.world=w;w.use_nodes=True;bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.62,.68,.75,1);bg.inputs[1].default_value=j.get('ambiente',.55)
def luz(p,e,t,c=(1,1,1)):
    l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=t;l.color=c;o=bpy.data.objects.new('l',l);sc.collection.objects.link(o);o.location=p;o.rotation_euler=(-Vector(p)+Vector(j.get('centro',(0,0,0)))).to_track_quat('-Z','Y').to_euler()
f=j.get('escala',1.)
for p,e,t,c in j.get('luces',[((-1.6*f,2.2*f,1.8*f),70*f*f,1.2*f,(1,.95,.88)),((2.0*f,1.2*f,.6*f),22*f*f,1.6*f,(.85,.92,1)),((.6*f,-2*f,1.6*f),45*f*f,.8*f,(1,1,1))]):luz(p,e,t,c)
obs={}
for m in j['mallas']:
    z=np.load(m['npz'],allow_pickle=True);V=z[m.get('V','V')].astype(float);F=z[m.get('F','F')]
    if 'mueve' in m:V=V*m.get('por',1)+np.array(m['mueve'])
    me=bpy.data.meshes.new(m['nombre']);caras=[[int(i) for i in q if i>=0] for q in F];me.from_pydata(V.tolist(),[],caras);me.update()
    if m.get('suave',True):me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(m['nombre'],me);sc.collection.objects.link(o);obs[m['nombre']]=o
    mt=bpy.data.materials.new(m['nombre']);mt.use_nodes=True;nt=mt.node_tree;p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Roughness'].default_value=m.get('rug',.6);p.inputs['Metallic'].default_value=m.get('metal',0)
    if m.get('C'):
        C=z[m['C']].astype(float);C=np.c_[C[:,:3],np.ones(len(C))];a=me.color_attributes.new('Col','FLOAT_COLOR','POINT');a.data.foreach_set('color',C.ravel());n=nt.nodes.new('ShaderNodeVertexColor');n.layer_name='Col';nt.links.new(n.outputs[0],p.inputs['Base Color'])
    elif m.get('imagen'):
        uv=me.uv_layers.new(name='UV');uv.data.foreach_set('uv',z[m.get('U','U')].ravel());t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(m['imagen']);nt.links.new(t.outputs[0],p.inputs['Base Color'])
        if m.get('alfa'):nt.links.new(t.outputs[1],p.inputs['Alpha'])
        if m.get('relieve'):t2=nt.nodes.new('ShaderNodeTexImage');t2.image=bpy.data.images.load(m['relieve']);t2.image.colorspace_settings.name='Non-Color';nn=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(t2.outputs[0],nn.inputs['Color']);nt.links.new(nn.outputs[0],p.inputs['Normal'])
    else:p.inputs['Base Color'].default_value=(*m.get('color',(.8,.55,.42)),1)
    if m.get('alambre'):md=o.modifiers.new('w','WIREFRAME');md.thickness=m['alambre'];md.use_replace=False;mt2=bpy.data.materials.new('negro');mt2.diffuse_color=(0,0,0,1);mt2.use_nodes=True;next(n for n in mt2.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(.02,.02,.02,1);me.materials.append(mt);me.materials.append(mt2);md.material_offset=1;continue
    me.materials.append(mt)
for i,e in enumerate(j.get('puntos',[])):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=10,ring_count=6,radius=e.get('r',.003),location=e['p']);o=bpy.context.object;mt=bpy.data.materials.new('p');mt.use_nodes=True;p=next(n for n in mt.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(*e.get('color',(1,0,0)),1);p.inputs['Emission Color'].default_value=(*e.get('color',(1,0,0)),1);p.inputs['Emission Strength'].default_value=.6;o.data.materials.append(mt)
fotos=[]
for i,v in enumerate(j['vistas']):
    cd=bpy.data.cameras.new('c');cd.clip_start=.005
    if v.get('orto'):cd.type='ORTHO';cd.ortho_scale=v['orto']
    else:cd.angle=np.radians(v.get('fov',30))
    c=bpy.data.objects.new('c',cd);sc.collection.objects.link(c);c.location=v['cam'];c.rotation_euler=(Vector(v['mira'])-Vector(v['cam'])).to_track_quat('-Z',v.get('arriba','Y')).to_euler();sc.camera=c
    for n,o in obs.items():o.hide_render='ver' in v and n not in v['ver']
    r=f"{S}/r/{j['sal']}_{i:02d}.jpg";sc.render.filepath=r;bpy.ops.render.render(write_still=True);fotos.append((r,v.get('nombre',str(i))))
json.dump(fotos,open(f"{S}/r/{j['sal']}.json",'w'));print(len(fotos),'fotos')
