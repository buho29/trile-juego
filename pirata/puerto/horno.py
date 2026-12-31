# Herramientas para hornear el color y el relieve de una pieza en una textura, y para los materiales del juego. Las usan juego_piezas.py y mesa.py.
import bpy, os, math
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); T = D + '/texturas/'; os.makedirs(T, exist_ok=True)
def activa(*o):
    bpy.ops.object.select_all(action='DESELECT')
    for x in o: x.select_set(True)
    bpy.context.view_layer.objects.active = o[0]
def hornea(objs, nombre, lado, tipo='EMIT', muestras=1, desde=None, sale='Base Color', color=True, margen=16, saco=.012, vacio=(.075, .042, .026), tacha=None):      # tacha: qué puntos no valen, y se rellenan con los de al lado. vacio: de qué color queda lo que no ocupa ninguna pieza; en negro, asomaría por los bordes
    sc = bpy.context.scene; im = bpy.data.images.new(nombre, lado, lado, alpha=True, float_buffer=not color); im.colorspace_settings.name = 'sRGB' if color else 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'; im.pixels = np.zeros(lado * lado * 4, np.float32)      # transparente: así se sabe dónde ha pintado
    vuelve = []; nudos = []
    for m in {m for o in objs for m in o.data.materials}:
        n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; m.node_tree.nodes.active = n; nudos.append((m, n))
    for m in {m for o in (desde or objs) for m in o.data.materials} if tipo == 'EMIT' else ():
        N, L = m.node_tree.nodes, m.node_tree.links; p = next(x for x in N if x.type == 'BSDF_PRINCIPLED'); s = next(x for x in N if x.type == 'OUTPUT_MATERIAL'); e = N.new('ShaderNodeEmission'); i = p.inputs[sale]
        if i.is_linked: L.new(i.links[0].from_socket, e.inputs[0])
        else: v = i.default_value; e.inputs[0].default_value = tuple(v) if hasattr(v, '__len__') else (v, v, v, 1)
        L.new(e.outputs[0], s.inputs[0]); vuelve.append((m, p, s, e))
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = muestras; sc.cycles.use_denoising = False; b = sc.render.bake; b.margin = 0; b.use_clear = False; b.use_selected_to_active = desde is not None; b.cage_extrusion = saco; b.max_ray_distance = saco * 3
    if desde: activa(objs[0], *desde); bpy.ops.object.bake(type=tipo, use_clear=False, margin=0)
    else:
        activa(*objs)
        for o in objs: o.data.uv_layers.active = o.data.uv_layers['horno']
        bpy.ops.object.bake(type=tipo, use_clear=False, margin=0)
    for m, p, s, e in vuelve: m.node_tree.links.new(p.outputs[0], s.inputs[0]); m.node_tree.nodes.remove(e)
    for m, n in nudos: m.node_tree.nodes.remove(n)
    P = np.empty(lado * lado * 4, np.float32); im.pixels.foreach_get(P); P = P.reshape(lado, lado, 4); C, hay = P[..., :3], P[..., 3] > .5; hay = hay & ~tacha(C) if tacha else hay      # el borde de cada pieza se alarga en los huecos, sin pisar a las demás: el margen de Blender sí las pisa
    for _ in range(margen):
        S = np.zeros_like(C); n = np.zeros((lado, lado, 1), np.float32)
        for e, d in ((0, 1), (0, -1), (1, 1), (1, -1)): q = np.roll(hay, d, e)[..., None]; S += np.roll(C, d, e) * q; n += q
        nuevo = ~hay & (n[..., 0] > 0); C[nuevo] = (S / np.maximum(n, 1))[nuevo]; hay = hay | nuevo
    C[~hay] = (.5, .5, 1) if tipo == 'NORMAL' else vacio; P[..., 3] = 1; im.pixels.foreach_set(P.ravel()); im.update(); return im
def guarda(im, f, calidad=90, gris=False):
    im.filepath_raw = T + f; im.file_format = 'JPEG' if f.endswith('jpg') else 'PNG'; bpy.context.scene.render.image_settings.quality = calidad; im.save(quality=calidad); return f
def despliega(objs, margen=.0015, angulo=66):
    for o in objs:
        if 'horno' not in o.data.uv_layers: o.data.uv_layers.new(name='horno')
        o.data.uv_layers.active = o.data.uv_layers['horno']
    activa(*objs); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(angulo), island_margin=0, area_weight=0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=margen, rotate=True, margin_method='FRACTION'); bpy.ops.object.mode_set(mode='OBJECT')
def final(n, color=None, relieve=None, orm=None, base=(1, 1, 1), rug=.7, metal=0., brillo=None, uv=None, fuerza=1.):       # material sencillo, para el juego
    if n in bpy.data.materials: bpy.data.materials[n].name = n + ' (trabajo)'
    m = bpy.data.materials.new(n); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N['Principled BSDF']; p.inputs['Base Color'].default_value = (*base, 1); p.inputs['Roughness'].default_value = rug; p.inputs['Metallic'].default_value = metal; m.use_backface_culling = True
    def tex(f, dato=False):
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(T + f, check_existing=True); t.image.colorspace_settings.name = 'Non-Color' if dato else 'sRGB'
        if uv: u = N.new('ShaderNodeUVMap'); u.uv_map = uv; L.new(u.outputs[0], t.inputs[0])
        return t.outputs[0]
    if color: L.new(tex(color), p.inputs['Base Color'])
    if relieve: k = N.new('ShaderNodeNormalMap'); k.inputs['Strength'].default_value = fuerza; L.new(tex(relieve, True), k.inputs['Color']); L.new(k.outputs[0], p.inputs['Normal'])
    if orm: k = N.new('ShaderNodeSeparateColor'); L.new(tex(orm, True), k.inputs[0]); L.new(k.outputs[1], p.inputs['Roughness']); L.new(k.outputs[2], p.inputs['Metallic'])
    if brillo: p.inputs['Emission Color'].default_value = (*brillo[:3], 1); p.inputs['Emission Strength'].default_value = brillo[3]
    return m
def exporta():                                        # todo lo que hay en la escena, al juego
    f = os.path.normpath(D + '/../../juego/assets/puerto.glb'); bpy.ops.object.select_all(action='DESELECT'); bpy.ops.export_scene.gltf(filepath=f, export_format='GLB', export_yup=True, export_apply=False, export_cameras=False, export_lights=False, export_image_format='AUTO', export_animations=False, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_extras=False); print('creado', f, round(os.path.getsize(f) / 1e6, 1), 'MB')
