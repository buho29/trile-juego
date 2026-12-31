# Saca de la mesa de Triverse una foto de sus tablas vistas desde arriba, solo el color (vetas.png), y dónde empieza y acaba cada una (vetas.json)
import bpy, os, json, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=D + '/guia/mesa_triverse.glb'); bpy.context.view_layer.update(); sc = bpy.context.scene
o = next(x for x in bpy.data.objects if x.type == 'MESH'); P = np.array([o.matrix_world @ v.co for v in o.data.vertices][::7]); a, b = P.min(0), P.max(0); m = o.data.materials[0]; N = m.node_tree.nodes; t = next(n for n in N if n.type == 'TEX_IMAGE' and 'albedo' in n.image.name.lower() or n.type == 'TEX_IMAGE' and n.image.colorspace_settings.name == 'sRGB')
print('textura', t.image.name, t.image.size[:]); e = N.new('ShaderNodeEmission'); m.node_tree.links.new(t.outputs[0], e.inputs[0]); m.node_tree.links.new(e.outputs[0], next(n for n in N if n.type == 'OUTPUT_MATERIAL').inputs[0])
for g in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try: sc.render.engine = g; break
    except TypeError: pass
w, h = b[0] - a[0], b[1] - a[1]; sc.render.resolution_x, sc.render.resolution_y = 3072, round(3072 * h / w); sc.view_settings.view_transform = 'Standard'; sc.render.film_transparent = True
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.type = 'ORTHO'; c.data.ortho_scale = w; c.location = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, b[2] + 2); sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
sc.render.filepath = D + '/vetas.png'; bpy.ops.render.render(write_still=True)
i = bpy.data.images.load(D + '/vetas.png'); I = np.array(i.pixels[:]).reshape(i.size[1], i.size[0], -1)[:, :, :3]; L = I[:, int(.2 * i.size[0]):int(.8 * i.size[0])].mean((1, 2)); n = len(L); k = max(n // 120, 3); S = np.array([L[max(y - 6 * k, 0):y + 6 * k].mean() for y in range(n)]); J = L < S * .80      # las juntas son más oscuras que lo que tienen alrededor
cor = []; y = 0
while y < n:
    if J[y]:
        z = y
        while z < n and J[z]: z += 1
        cor.append((y, z)); y = z
    y += 1
B = [0] + [q for c in cor for q in c] + [n]; T = [(B[i] / n, B[i + 1] / n) for i in range(0, len(B), 2) if B[i + 1] - B[i] > .05 * n]; json.dump(T, open(D + '/vetas.json', 'w')); print(i.size[:], 'juntas', cor); print('tablas', [(round(p, 3), round(q, 3)) for p, q in T]); print('color medio', I[n // 4:3 * n // 4, i.size[0] // 4:3 * i.size[0] // 4].mean((0, 1)).round(3))
