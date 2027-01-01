# Abre loro.glb en una escena vacía y mira que se mueva igual que el original: compara los puntos en varios fotogramas
import sys; sys.path.insert(0, 'trabajo')
from comun import *
SAL = ''
def puntos_en(obs, fs):
    sc = bpy.context.scene; R = {}
    for f in fs:
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); dg.update(); R[f] = {}
        for n, o in obs.items(): e = o.evaluated_get(dg); R[f][n] = np.array([o.matrix_world @ v.co for v in e.to_mesh().vertices]); e.to_mesh_clear()
    return R
FS = (1, 50, 70, 92, 100, 143, 170)
bpy.ops.wm.open_mainfile(filepath=SAL + 'loro_huesos.blend'); A = puntos_en({n: bpy.data.objects[n] for n in ('Loro', 'Ojos')}, FS); hu = len(bpy.data.objects['Esqueleto'].data.bones); act = [a.name for a in bpy.data.actions]; print('huesos', hu, 'acciones', act, 'fps', bpy.context.scene.render.fps, 'de', bpy.context.scene.frame_start, 'a', bpy.context.scene.frame_end, '| texturas dentro:', all(len(i.packed_files) for i in bpy.data.images if i.size[0]))
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 25; bpy.ops.import_scene.gltf(filepath=SAL + 'loro.glb'); ob = {o.name.split('.')[0]: o for o in bpy.data.objects if o.type == 'MESH' and o.name.split('.')[0] in ('Loro', 'Ojos')}; print('en el glb:', {n: (len(o.data.vertices), len(o.data.polygons)) for n, o in ob.items()}, [a.name for a in bpy.data.actions], [(round(a.frame_range[0], 1), round(a.frame_range[1], 1)) for a in bpy.data.actions]); ini = bpy.data.actions[0].frame_range[0]
B = puntos_en(ob, [int(round(f - 1 + ini)) for f in FS])
for f, g in zip(FS, B):
    for n in ('Loro', 'Ojos'):
        from mathutils.kdtree import KDTree
        a, b = A[f][n], B[g][n]; t = KDTree(len(b)); [t.insert(p, i) for i, p in enumerate(b)]; t.balance(); d = [t.find(p)[2] for p in a[::7]]; print('fotograma', f, n, 'se aparta como mucho %.4f' % max(d))
