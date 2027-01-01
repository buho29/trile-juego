# Lleva al juego lo que hayas cambiado en barbabola_completo.blend: crea juego/assets/pirata.glb (Barbabola, los vasos y la bola), puerto.glb (la terraza, con cada cosa en su sitio, las luces y las cámaras) y loro.glb (el loro en su sitio, el catalejo y la percha).
# En Blender, con barbabola_completo.blend abierto: pestaña Scripting, el texto «Llevar al juego», y el botón de ejecutar (▶). Sin abrirlo: blender --background barbabola_completo.blend --python exportar.py
# Antes de escribir nada comprueba que está todo lo que el juego busca. Si falta algo, lo dice y no toca los archivos del juego.
import bpy, json, math, os
from mathutils import Vector

AQUI = os.path.dirname(bpy.data.filepath)
JUEGO = os.path.normpath(os.path.join(AQUI, '..', 'juego', 'assets'))
O = bpy.data.objects
HUESOS_LORO = ['raiz', 'cuerpo', 'pecho', 'cuello', 'cabeza', 'pico', 'lengua', 'nudo', 'cola1', 'cola2', 'cola3', *(f'{h}.{l}' for h in ('ala1', 'ala2', 'ala3', 'pie', 'dedos', 'ojo', 'parpado', 'bajo') for l in 'LR')]
MOVIMIENTOS = ['reposo'] + [f'cruce_{c}' for c in ('AB', 'BA', 'BC', 'CB', 'AC', 'CA')] + [f'{q}_{s}' for s in 'ABC' for q in ('levantar', 'bajar')]
VATIOS = 4 * math.pi * 1.27                  # de la fuerza de una luz en el juego a los vatios de Blender: allí la luz se pierde algo menos con la distancia


def al_juego(v):                             # Blender: z arriba; el juego: y arriba
    return [round(v.x, 5), round(v.z, 5), round(-v.y, 5)]


def nodo(mundo, nombre):                     # un número del fondo (World), por el nombre de su nodo
    return round(mundo.node_tree.nodes[nombre].outputs[0].default_value, 4)


def vista(camara, mira):                     # el juego guarda las cámaras como giro, altura y distancia al punto al que miran
    d = O[camara].matrix_world.translation - mira
    x, y, z = d.x, d.z, -d.y
    return {'giro': round(math.atan2(x, -z), 5), 'alto': round(math.asin(y / d.length), 5), 'dist': round(d.length, 5)}


def luz(o):
    k = o.data
    return {'sitio': al_juego(o.matrix_world.translation), 'hacia': al_juego(o.matrix_world.to_3x3() @ Vector((0, 0, -1))), 'color': [round(c, 5) for c in k.color],
            'fuerza': round(k.energy / (1 if k.type == 'SUN' else VATIOS), 4), **({'angulo': round(k.spot_size / 2, 5), 'penumbra': round(k.spot_blend, 4)} if k.type == 'SPOT' else {})}


def revisa():
    if 'Terraza' not in bpy.data.collections:
        return ['este no es el archivo que va al juego: abre barbabola_completo.blend']
    mal = [f'falta «{n}»' for n in ('Pirata', 'Cabeza', 'bola', 'Obra', 'Mesa', 'Incrustado', 'Luz_mesa', 'Sol', 'Camara_juego', 'Camara_menu', 'Mira', 'Loro_esqueleto', 'Loro', 'Loro_ojos', 'Catalejo', 'Percha', *(f'{q}_{s}' for q in ('sitio', 'vaso') for s in 'ABC')) if n not in O]
    mal += [f'falta la colección «{n}»' for n in ('Barbabola', 'Terraza', 'Luces', 'Loro') if n not in bpy.data.collections]
    if mal:
        return mal
    if 'suyo' not in bpy.data.collections['Barbabola']:
        mal.append('a la colección «Barbabola» le falta la propiedad «suyo», con las medidas de sus manos')
    for n in ('Pirata', 'sitio_A', 'sitio_B', 'sitio_C'):
        pistas = {t.name for t in O[n].animation_data.nla_tracks} if O[n].animation_data else set()
        mal += [f'a «{n}» le falta el movimiento «{m}»' for m in MOVIMIENTOS if m not in pistas]
    cofres = [o for o in bpy.data.collections['Terraza'].all_objects if o.name.startswith('Cofre') and not (o.parent and o.parent.name.startswith('Cofre'))]
    for o in cofres:
        partes = [h.name for h in o.children]
        mal += [f'a «{o.name}» le falta {q}' for q, n in (('la tapa', 'tapa'), ('las monedas', 'monedas')) if not any(n in p for p in partes)]
        if 'hasta' not in o:
            mal.append(f'a «{o.name}» le falta la propiedad «hasta»')
    hasta = sorted(o.get('hasta', 0) for o in cofres)
    if not cofres or hasta[-1] != 1 or len(set(hasta)) != len(hasta) or hasta[0] <= 0:
        mal.append(f'la propiedad «hasta» de los cofres tiene que ser distinta en cada uno, mayor que 0, y 1 en el último en vaciarse; ahora es {[round(h, 3) for h in hasta]}')
    mal += [f'al loro le falta el hueso «{h}»' for h in HUESOS_LORO if h not in O['Loro_esqueleto'].data.bones]
    if 'parpados' not in O['Loro_esqueleto']:
        mal.append('a «Loro_esqueleto» le falta la propiedad «parpados», con lo que se abre cada ojo')
    for o in (*bpy.data.collections['Terraza'].all_objects, O['Loro_esqueleto']):
        if min(o.scale) <= 0:
            mal.append(f'«{o.name}» tiene un tamaño negativo o cero')
    for i in {n.image for c in ('Barbabola', 'Terraza', 'Loro') for o in bpy.data.collections[c].all_objects for s in o.material_slots if s.material and s.material.node_tree for n in s.material.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image}:
        if not i.has_data and not i.size[0]:
            mal.append(f'no se encuentra la imagen «{i.name}» ({i.filepath})')
    return mal


def en_reposo():                             # como si no se estuviera reproduciendo nada: el juego toma de aquí el sitio de los vasos
    for n in ('Pirata', 'sitio_A', 'sitio_B', 'sitio_C'):
        o, ad = O[n], O[n].animation_data
        ad.use_tweak_mode = False
        ad.action = None
        for t in ad.nla_tracks:
            t.is_solo = False
            t.mute = True
        tira = next(t for t in ad.nla_tracks if t.name == 'reposo').strips[0]
        for c in tira.action.layers[0].strips[0].channelbag(tira.action_slot).fcurves:
            donde, dato = c.data_path.rsplit('.', 1) if '.' in c.data_path else ('', c.data_path)
            getattr(o.path_resolve(donde) if donde else o, dato)[c.array_index] = c.evaluate(0)
    bpy.context.view_layer.update()


def aclara():                                # el formato .glb no admite multiplicar un color por más de 1: se apunta aparte y lo hace el juego
    for m in bpy.data.materials:
        if 'aclara' in m:
            del m['aclara']
        p = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if m.node_tree else None
        e = p and p.inputs['Base Color']
        x = e and e.is_linked and e.links[0].from_node
        if x and x.type == 'MIX' and x.blend_type == 'MULTIPLY':
            for i in (6, 7):
                if not x.inputs[i].is_linked and max(x.inputs[i].default_value[:3]) > 1:
                    m['aclara'] = [round(c, 4) for c in x.inputs[i].default_value[:3]]


def crea(nombre, coleccion, **mas):          # los datos de la colección (suyo, sala) van en la escena del .glb
    f = os.path.join(JUEGO, nombre)
    bpy.ops.export_scene.gltf(
        filepath=f + '.nuevo.glb', export_format='GLB', collection=coleccion, export_yup=True, export_extras=True, export_apply=False,
        export_cameras=False, export_lights=False, export_image_format='AUTO', export_all_vertex_colors=False, **mas)
    os.replace(f + '.nuevo.glb', f)          # solo si ha salido bien
    print('Creado', f, round(os.path.getsize(f) / 1e6, 1), 'MB')


def di(titulo, lineas, mal=False):            # en la consola y, si hay ventana, en un cartel
    print(titulo, *lineas, sep='\n- ' if mal else '\n')
    if not bpy.app.background:
        bpy.context.window_manager.popup_menu(lambda s, _: [s.layout.label(text=x) for x in lineas], title=titulo, icon='ERROR' if mal else 'CHECKMARK')


def exporta():
    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    mal = revisa()
    if mal:
        di('No se ha llevado nada al juego', mal, True)
        raise RuntimeError('No se ha llevado nada al juego: ' + '; '.join(mal))
    sc = bpy.context.scene
    foto = sc.frame_current
    sc.frame_set(0)
    en_reposo()
    aclara()
    mira, w = O['Mira'].matrix_world.translation.copy(), sc.world
    sala = {'mira': al_juego(mira), 'juego': vista('Camara_juego', mira), 'menu': vista('Camara_menu', mira),
            'lampara': luz(O['Luz_mesa']), 'sol': luz(O['Sol']), 'faroles': [luz(o) for o in sorted(bpy.data.collections['Luces'].all_objects, key=lambda o: o.name) if o.type == 'LIGHT' and o.data.type == 'POINT'],
            'fondo': nodo(w, 'Fondo'), 'reflejos': nodo(w, 'Reflejos'), 'relleno': nodo(w, 'Relleno')}
    if not .55 <= sala['juego']['dist'] <= 2.4:
        print('AVISO: el juego no deja la cámara a menos de 0,55 m ni a más de 2,4 de «Mira»; Camara_juego está a', sala['juego']['dist'])
    crea('pirata.glb', 'Barbabola', export_vertex_color='MATERIAL',
         # cada movimiento es una pista NLA; van silenciadas para poder ver la pose
         export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_frame_range=False, export_reset_pose_bones=False,
         export_optimize_animation_size=True, export_skins=True, export_all_influences=False, export_morph=True, export_morph_normal=True, export_try_sparse_sk=True)
    bpy.data.collections['Terraza']['sala'] = json.dumps(sala, separators=(',', ':'))
    crea('puerto.glb', 'Terraza', export_animations=False, export_vertex_color='ACTIVE')      # todas las piezas llevan su sombra en los vértices
    crea('loro.glb', 'Loro', export_animations=False, export_skins=True)
    sc.frame_set(foto)
    di('Llevado al juego', ['Recarga la página del juego para verlo.', *(['Acuérdate de guardar el .blend.'] if bpy.data.is_dirty and not bpy.app.background else [])])


exporta()
