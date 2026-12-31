# Cuerpo de MPFB con formas de dibujo animado: guarda malla, esqueleto «default» y pesos para trabajar fuera de Blender
import bpy,json,os,sys,numpy as np
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.targetservice import TargetService
from bl_ext.blender_org.mpfb.services.locationservice import LocationService
S=os.path.dirname(os.path.abspath(__file__));META=LocationService.get_mpfb_data('targets')
cfg=json.load(open(sys.argv[1]));sal=sys.argv[2]
for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
m=TargetService.get_default_macro_info_dict();m.update(cfg['macro']);h=HumanService.create_human(macro_detail_dict=m)
for k,w in cfg['formas'].items():
    d,n=k.split('/');lados=('l-','r-') if os.path.exists(os.path.join(META,d,'l-'+n+'.target.gz')) else ('',)
    for l in lados:TargetService.load_target(h,os.path.join(META,d,l+n+'.target.gz'),weight=w)
r=HumanService.add_builtin_rig(h,cfg.get('rig','default'))
sk=h.shape_key_add(name='mezcla',from_mix=True);N=len(h.data.vertices);X=np.empty(N*3);sk.data.foreach_get('co',X);X=X.reshape(-1,3)
gn={g.index:g.name for g in h.vertex_groups};K=[b.name for b in r.data.bones];ix={k:i for i,k in enumerate(K)};W=np.zeros((N,len(K)));grupo={}
for v in h.data.vertices:
    for q in v.groups:
        n=gn[q.group]
        if n in ix:W[v.index,ix[n]]=q.weight
        else:grupo.setdefault(n,[]).append(v.index)
F=[list(p.vertices) for p in h.data.polygons];uv=h.data.uv_layers.active.data;U=np.array([uv[i].uv[:] for p in h.data.polygons for i in p.loop_indices])
np.savez_compressed(S+'/r/'+sal+'.npz',X=X,W=W,K=np.array(K),H=np.array([b.head_local[:] for b in r.data.bones]),T=np.array([b.tail_local[:] for b in r.data.bones]),P=np.array([K.index(b.parent.name) if b.parent else -1 for b in r.data.bones]),F4=np.array([f+[-1]*(4-len(f)) for f in F]),U=U)
json.dump(grupo,open(S+'/r/'+sal+'_grupos.json','w'));print(sal,N,'vértices',len(K),'huesos')
if sal=='base0':print(K);print([ (k,len(v)) for k,v in grupo.items() if not k.startswith('joint')])
