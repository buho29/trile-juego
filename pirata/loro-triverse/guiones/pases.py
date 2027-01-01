# pases.py entrada lado pase... : hornea a 4096 lo que hace falta para pintar la malla ligera. Del original: color, pos, nor, varios (brillo y si se ve por detrás). De la ligera: P, N, T
import sys; sys.path.insert(0, 'trabajo')
from comun import *
ent, L, *pases = sys.argv[1:]; L = int(L); SACO, LARGO = .014, .045
bpy.ops.wm.open_mainfile(filepath=D + (os.environ.get('ALTA') or 'orig') + '.blend'); sc = bpy.context.scene; alta = next(o for o in bpy.data.objects if o.type == 'MESH'); z = np.load(D + ent + '.npz'); V, F, U = z['V'], z['F'], z['U']
me = bpy.data.meshes.new('Ligera'); me.from_pydata(V.tolist(), [], F.tolist()); me.update(); me.uv_layers.new(name='UVMap'); me.uv_layers.active.data.foreach_set('uv', U.astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth', [True] * len(F)); o = bpy.data.objects.new('Ligera', me); sc.collection.objects.link(o)
m = bpy.data.materials.new('tmp'); m.use_nodes = True; me.materials.append(m); ma = alta.data.materials[0]; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.cycles.use_adaptive_sampling = False; b = sc.render.bake; b.use_clear = False; b.margin = 0; b.cage_extrusion = SACO; b.max_ray_distance = LARGO
for que in pases:
    im = bpy.data.images.new(que, L, L, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(np.zeros(L * L * 4, np.float32)); t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t; propio = que in 'PNT'; x = m if propio else ma; N, K = x.node_tree.nodes, x.node_tree.links; p = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); s = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); e = N.new('ShaderNodeEmission'); g = N.new('ShaderNodeNewGeometry')
    if que == 'color': sale = p.inputs['Base Color'].links[0].from_socket
    elif que in ('pos', 'P'): sale = g.outputs['Position']
    elif que in ('nor', 'N'): sale = g.outputs['Normal']
    elif que == 'T': tg = N.new('ShaderNodeTangent'); tg.direction_type = 'UV_MAP'; tg.uv_map = 'UVMap'; sale = tg.outputs[0]
    else: c = N.new('ShaderNodeCombineXYZ'); K.new(p.inputs['Roughness'].links[0].from_socket, c.inputs[0]); K.new(g.outputs['Backfacing'], c.inputs[1]); sale = c.outputs[0]
    K.new(sale, e.inputs[0]); K.new(e.outputs[0], s.inputs[0]); b.use_selected_to_active = not propio; activa(*([o] if propio else [o, alta])); bpy.ops.object.bake(type='EMIT', use_clear=False, margin=0); K.new(p.outputs[0], s.inputs[0]); N.remove(e)
    Q = np.empty(L * L * 4, np.float32); im.pixels.foreach_get(Q); Q = Q.reshape(L, L, 4); np.save(D + os.environ.get('CARPETA', '') + f'p_{que}.npy', Q[..., :3] if que in ('pos', 'P') else Q[..., :3].astype(np.float16))
    if que in ('pos', 'P'): np.save(D + os.environ.get('CARPETA', '') + f'p_{que}_hay.npy', Q[..., 3] > .5)
    dice(que, 'de', Q[..., :3].min().round(3), 'a', Q[..., :3].max().round(3)); m.node_tree.nodes.remove(t); bpy.data.images.remove(im)
