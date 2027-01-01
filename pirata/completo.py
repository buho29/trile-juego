# barbabola_completo.blend: el juego entero en un archivo, con cada cosa en su sitio. Se edita ahí y se lleva al juego con exportar.py. Este guion solo hace falta para montarlo o para traerle algo rehecho con los otros:
#   completo.py monta [--forzar]                  lo monta desde el principio con pirata.blend y puerto/piezas_juego.blend. Si ya existe se para: con --forzar lo sustituye, y se pierde lo que se haya cambiado a mano
#   completo.py trae puerto [Mesa Vaso ...]       cambia la forma de esas piezas (o de todas) por la de piezas_juego.blend; el sitio, el tamaño y los materiales se quedan como estén
#   completo.py trae pirata                       cambia a Barbabola, con sus movimientos, por el de pirata.blend; los materiales se quedan como estén
#   completo.py trae loro                         cambia el loro, con el catalejo y la percha, por el de puerto/loro/loro.blend; el sitio, el tamaño y los materiales se quedan como estén
#   completo.py exporta                           lo lleva al juego tal como esté guardado, sin abrir Blender (es lo mismo que exportar.py)
#   Con --materiales, «trae» cambia también los materiales. Con --exporta, al acabar lo lleva al juego. El archivo anterior queda siempre en barbabola_completo.blend1
# Se ejecuta con calculo/bl.ps1. En el juego: x a la derecha del pirata, y arriba, z hacia su espalda. Aquí: x igual, y = -z, z = y.
import bpy, json, math, os, runpy, sys
from mathutils import Color, Matrix, Vector

D = os.path.dirname(os.path.abspath(__file__))
SALIDA, PIRATA, PIEZAS, LORO = D + '/barbabola_completo.blend', D + '/pirata.blend', D + '/puerto/piezas_juego.blend', D + '/puerto/loro/loro.blend'
SUELO, MESA, RAD = -1.005, -.3413, math.pi / 180
MIRA, SOL = (0, -.16, -.2), (-2.9, 2.15, .35)                          # adónde miran las cámaras, y de dónde viene el sol
VATIOS = 4 * math.pi * 1.27                                             # como en exportar.py
VISTA = '//../juego/assets/puerto.jpg'
# Lo que había de cada pieza al montarlo por primera vez. Desde entonces manda lo que diga el .blend.
# x, z: sitio; y: altura sobre el suelo; mira: adónde da el frente, o giro en grados; esc: tamaño; hasta: qué parte de su dinero ha perdido Barbabola cuando ese cofre se queda vacío
COFRES = [
    dict(x=.62, z=.80, y=.22, mira=(-.22, -.97), esc=.36, hasta=.03),
    dict(x=1.12, z=.66, y=.17, mira=(-.45, -.89), esc=.46, hasta=.12),
    dict(x=.80, z=1.65, y=.18, mira=(-.38, -.92), esc=.58, hasta=.40),
    dict(x=1.43, z=1.26, y=.18, mira=(-.68, -.73), esc=.74, hasta=1.),
]
COSAS = [
    ('Cajon', dict(x=.62, z=.80, mira=(-.22, -.97), esc=(.62, .331, .46))),        # los cuatro cajones sobre los que están los cofres
    ('Cajon', dict(x=1.12, z=.66, mira=(-.45, -.89), esc=(.78, .256, .56))),
    ('Cajon', dict(x=.80, z=1.65, mira=(-.38, -.92), esc=(.96, .271, .72))),
    ('Cajon', dict(x=1.43, z=1.26, mira=(-.68, -.73), esc=(1.22, .271, .90))),
    ('Cajon', dict(x=-1.235, z=-.64)),                                              # por aquí llegan las copas: su tapa está a la altura de la mesa
    ('Barril', dict(x=2.36, z=.60, giro=10)),
    ('Barril', dict(x=2.62, z=-.20, giro=130, esc=.86)),
    ('Barril', dict(x=-2.55, z=-1.25, giro=200)),
    ('Farol', dict(x=.44, z=2.125, y=.565, giro=25, esc=.72)),                      # encima de la barandilla
    ('Farol', dict(x=-2.55, z=-1.25, y=.87, giro=10, esc=.72)),
    ('Farol', dict(x=1.267, z=1.954, y=1.62, mira=(-.618, .786), cuelga=True)),     # colgado, junto a la columna
    ('Farol', dict(x=2.515, z=.365, y=1.62, mira=(-.618, .786), cuelga=True)),       # en el muro, al otro lado de la bandera
    ('Farol', dict(x=3.012, z=-1.75, y=1.62, mira=(0, 1), cuelga=True)),           # en la pared de la izquierda del jugador: se ve al girar la cámara
]
POSADO = dict(x=-.993, z=1.175, y=.674, giro=143.5, esc=.326)                       # el loro, en la barandilla y de cara a la mesa. y es la altura de sus huesos: las patas quedan un palmo más abajo
PARTES = ('Obra', 'Mesa', 'Vaso', 'Cofre', 'Cofre_tapa', 'Monedas', 'Cajon', 'Barril', 'Farol', 'Farol_cristal', 'Farol_brazo', 'Farol_remate', 'Bandera', 'Botellas', 'Botellas_cobre', 'Botellas_cristal')      # las piezas de piezas_juego.blend
LEEME = '''BARBABOLA COMPLETO: lo que cambies aquí va al juego

1. Cambia lo que quieras: mover, girar o agrandar una cosa, su forma, sus materiales, las luces, las cámaras o un movimiento.
2. Guarda.
3. En la pestaña Scripting, con el texto «Llevar al juego», pulsa ▶.
4. Recarga la página del juego.

DÓNDE ESTÁ CADA COSA (colecciones)
- Barbabola: él, los vasos y la bola. Sus 13 movimientos son pistas NLA silenciadas: para ver uno, pulsa su estrella en Pirata y en los tres sitio_.
- Terraza: todo lo demás. Los cofres, cajones, barriles y faroles iguales comparten la malla: si cambias la forma de uno, cambian todos.
  Puedes duplicar cosas o añadir otras: salen en el juego si están en esta colección.
  Las botellas van encima de Cajon_5, sujetas a él: por el centro de su tapa pasan las copas, así que ahí no pongas nada.
- Loro: el loro, con sus huesos. Para moverlo, girarlo o cambiarle el tamaño, usa Loro_esqueleto. La postura que le pongas aquí no sale: en el juego lo mueve loro.js.
  El catalejo y la percha están a su lado para poder cambiarlos; el juego los pone donde tocan.
- Luces: Luz_mesa (la que da sombra a las manos), Sol y las dos de los faroles.
- Camaras: Camara_juego es donde se sienta el jugador; Camara_menu, el plano del menú. Las dos miran a «Mira».
- El fondo (World) tiene tres números: Fondo, Reflejos y Relleno (la luz del cielo).
- La propiedad «hasta» de cada cofre dice qué parte de su dinero ha perdido Barbabola cuando ese cofre se queda vacío.
- La propiedad «reflejos» de algunos materiales dice cuánto reflejan la vista del puerto en el juego. En Blender no se nota.

LO QUE NO SE PUEDE MOVER
- La mesa, los vasos, Pirata y los sitio_: los movimientos y los dedos están calculados para ellos.
- Los nombres de los objetos, los huesos, los gestos y los movimientos: el juego los busca por su nombre.

LO QUE NO ESTÁ AQUÍ
Las monedas de la mesa, las copas, la gente que se acerca, los letreros y los efectos los pone el juego.
'''

class O_:                                                               # los objetos del archivo abierto: al abrir otro, la lista de antes ya no vale
    def __getattr__(s, n): return getattr(bpy.data.objects, n)
    def __getitem__(s, n): return bpy.data.objects[n]


O, SUJETOS = O_(), []
punto = lambda x, y, z: Vector((x, -z, y))
lineal = lambda c: Color([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]).from_srgb_to_scene_linear()


def coleccion(n):
    c = bpy.data.collections.get(n)
    if not c:
        c = bpy.data.collections.new(n)
        bpy.context.scene.collection.children.link(c)
    return c


def pon(nombre, datos, col, padre=None):
    o = O.new(nombre, datos)
    col.objects.link(o)
    o.parent = padre
    return o


# ---------- Los materiales, como se ven en el juego ----------
def retoca(m):
    n, N, L = m.name.split('.')[0], m.node_tree.nodes, m.node_tree.links
    p = next(x for x in N if x.type == 'BSDF_PRINCIPLED')
    entrada = lambda k: p.inputs[k].links[0].from_socket if p.inputs[k].is_linked else None

    def por(a, b):                                                      # multiplica dos colores
        x = N.new('ShaderNodeMix')
        x.data_type, x.blend_type, x.inputs[0].default_value = 'RGBA', 'MULTIPLY', 1
        for i, v in ((6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket):
                L.new(v, x.inputs[i])
            else:
                x.inputs[i].default_value = (*v, 1)
        x.location = p.location.x - 200, p.location.y
        return x.outputs[2]

    def veces(k, v):                                                    # multiplica un número
        x = N.new('ShaderNodeMath')
        x.operation, x.inputs[1].default_value, x.location = 'MULTIPLY', v, (p.location.x - 200, p.location.y - 200)
        L.new(entrada(k), x.inputs[0])
        L.new(x.outputs[0], p.inputs[k])

    def tono():                                                         # la sombra que llevan los vértices
        x = N.new('ShaderNodeVertexColor')
        x.layer_name, x.location = 'tono', (p.location.x - 450, p.location.y + 150)
        return x.outputs[0]

    if n == 'Fachada':                                                  # el dibujo de la fachada ya trae su luz
        L.new(entrada('Base Color'), p.inputs['Emission Color'])
        p.inputs['Emission Strength'].default_value = .38
    if n in ('Losas', 'Muro', 'Piedra', 'Fachada', 'Tela'):
        L.new(por(entrada('Base Color'), tono()), p.inputs['Base Color'])
    if n == 'Oro':                                                      # más cálido y sin el verde del mar
        L.new(por(tono(), lineal('#ffa92b')), p.inputs['Base Color'])
        p.inputs['Metallic'].default_value, p.inputs['Roughness'].default_value, m['reflejos'] = .72, .42, .8
        p.inputs['Emission Color'].default_value, p.inputs['Emission Strength'].default_value = (*lineal('#7a3d00'), 1), .35
    if n == 'Tablero':                                                  # la mesa, más oscura, para que destaquen los vasos y las manos
        L.new(por(entrada('Base Color'), (.62, .55, .51)), p.inputs['Base Color'])
        p.inputs['Roughness'].default_value, m['reflejos'] = .92, .45
    if n == 'Mesa':
        L.new(por(entrada('Base Color'), (1.3, 1.3, 1.3)), p.inputs['Base Color'])
        veces('Metallic', .35)
        veces('Roughness', 2.2)
        next(x for x in N if x.type == 'NORMAL_MAP').inputs['Strength'].default_value = .5
        m['reflejos'] = .8
    if n == 'bola':
        for k, v in {'Base Color': (*lineal('#0a9a48'), 1), 'Roughness': .10, 'Coat Weight': 1, 'Coat Roughness': .05, 'Emission Color': (*lineal('#04662c'), 1), 'Emission Strength': .35}.items():
            p.inputs[k].default_value = v
        m['reflejos'] = 1.6


# ---------- Traer cosas de los otros .blend ----------
def trae_de(f, objetos, escena=False):
    with bpy.data.libraries.load(f, link=False) as (hay, quiero):
        faltan = [n for n in objetos or () if n not in hay.objects]
        if faltan:
            raise SystemExit(f'en {os.path.basename(f)} no está: ' + ', '.join(faltan))
        quiero.objects = [n for n in hay.objects if not objetos or n in objetos]
        quiero.scenes = hay.scenes[:1] if escena else []
    if escena:                                                          # solo por sus datos. Todo a la vez: en dos veces, las texturas vendrían repetidas
        s = quiero.scenes[0]
        coleccion('Barbabola')['suyo'] = s['suyo']
        bpy.data.scenes.remove(s)
    return {n: o for n, o in zip(quiero.objects and [o.name.split('.')[0] for o in quiero.objects], quiero.objects)}


def materiales(mallas, conserva):
    for me in mallas:
        for i, m in enumerate(me.materials):
            base = m.name.split('.')[0]
            hay = bpy.data.materials.get(base)
            if hay and hay is not m and (conserva or hay.get('_nuevo')):
                me.materials[i] = hay
            elif not m.get('_nuevo'):
                if hay and hay is not m:
                    hay.user_remap(m)
                    bpy.data.materials.remove(hay)
                m.name = base
                retoca(m)
                m['_nuevo'] = True


def texturas():                                                         # sueltas, en las carpetas de texturas: si se cambia una imagen, se ve aquí
    for i in list(bpy.data.images):
        if i.source != 'FILE':
            continue
        f = i.filepath.replace('\\', '/').rsplit('/', 1)[-1]             # basename no vale: en Windows, //texturas/x.jpg le parece una carpeta de red
        r = next((r for r in ('//texturas/', '//puerto/texturas/') if os.path.exists(D + r[1:] + f)), None)
        if r:
            if i.packed_file:
                i.unpack(method='REMOVE')
            i.filepath, i.name = r + f, f
        elif f != 'puerto.jpg':
            raise SystemExit(f'no encuentro la textura {f}')


def sujeta(*datos):                                                     # para que no se borren mientras no los usa nadie
    for x in datos:
        if not x.use_fake_user:
            x.use_fake_user = True
            SUJETOS.append(x)


def cierra():
    for x in SUJETOS:
        x.use_fake_user = False
    for m in bpy.data.materials:
        if '_nuevo' in m:
            del m['_nuevo']
    bpy.data.orphans_purge(do_recursive=True)
    bpy.context.preferences.filepaths.save_version = 1
    bpy.ops.wm.save_as_mainfile(filepath=SALIDA, compress=True, relative_remap=True)
    print('Guardado', SALIDA, round(os.path.getsize(SALIDA) / 1e6, 1), 'MB. Para llevarlo al juego: exportar.py')


def piezas(cuales, conserva=True):                                      # las mallas de piezas_juego.blend, con su nombre
    nuevas = {}
    for n, o in trae_de(PIEZAS, cuales).items():
        me, vieja = o.data, bpy.data.meshes.get(n)
        O.remove(o)
        if vieja and vieja is not me:
            vieja.user_remap(me)
            bpy.data.meshes.remove(vieja)
        me.name = n
        sujeta(me)
        nuevas[n] = me
    materiales(nuevas.values(), conserva)
    return nuevas


def barbabola(vaso, conserva=True):
    c = coleccion('Barbabola')
    sujeta(vaso, *bpy.data.materials)
    for o in list(c.all_objects):
        O.remove(o)
    bpy.data.orphans_purge(do_recursive=True)
    for n, o in trae_de(PIRATA, None, True).items():
        if n in ('mesa', 'cajon'):                                      # los de prueba; los buenos están en la terraza
            O.remove(o)
            continue
        c.objects.link(o)
        o.name = n
        if o.data:
            o.data.name = n
        if n.startswith('vaso_'):
            o.data = vaso
        for p in o.animation_data.nla_tracks if o.animation_data else ():
            for s in p.strips:
                s.influence = 1                                         # venían a 0: al quitarles el silencio no se movía nada
        for k in o.data.shape_keys.key_blocks if o.type == 'MESH' and o.data.shape_keys else ():
            k.value = 0                                                 # la cara en reposo; los gestos los pone el juego
    materiales([o.data for o in c.objects if o.type == 'MESH' and o.data is not vaso], conserva)


# ---------- El loro ----------
def loro(conserva=True):
    c, antes = coleccion('Loro'), O.get('Loro_esqueleto')
    sitio = antes.matrix_world.copy() if antes else None
    sujeta(*bpy.data.materials)
    for o in list(c.all_objects):
        O.remove(o)
    bpy.data.orphans_purge(do_recursive=True)
    for n, o in trae_de(LORO, ('Loro_esqueleto', 'Loro', 'Loro_ojos', 'Catalejo', 'Percha')).items():
        c.objects.link(o)
        o.name = o.data.name = n
    if sitio:
        O['Loro_esqueleto'].matrix_world = sitio
    else:
        coloca(O['Loro_esqueleto'], **POSADO)
    materiales([o.data for o in c.objects if o.type == 'MESH'], conserva)
    t = bpy.data.texts.get('LÉEME')
    if t:
        t.from_string(LEEME)


# ---------- Montarlo ----------
def botellas(P, c):                                                     # encima del cajón por el que llegan las copas. Van con él: si el cajón se aparta de la cámara, ellas también
    o = pon('Botellas', P['Botellas'], c, O['Cajon_5'])
    o.location.z = MESA - SUELO                                         # sus huellas, para la sombra de debajo, van en la malla
    for n in ('Botellas_cobre', 'Botellas_cristal'):
        pon(n, P[n], c, o)

def coloca(o, x=0., z=0., y=0., giro=0., mira=None, esc=1.):
    e = esc if isinstance(esc, tuple) else (esc,) * 3
    o.location, o.rotation_euler, o.scale = punto(x, SUELO + y, z), (0, 0, math.atan2(*mira) if mira else giro * RAD), (e[0], e[2], e[1])


def terraza(P):
    c = coleccion('Terraza')
    pon('Obra', P['Obra'], c)
    pon('Mesa', P['Mesa'], c)
    b = pon('Bandera', P['Bandera'], c)                                 # en el muro, de cara a la mesa
    coloca(b, 2.08, 1.355, 2.62, mira=(-.786, -.618))
    for i, k in enumerate(COFRES, 1):
        o = pon(f'Cofre_{i}', P['Cofre'], c)
        o['hasta'] = k['hasta']
        o.id_properties_ui('hasta').update(min=0., max=1., description='Qué parte de su dinero ha perdido Barbabola cuando este cofre se queda vacío')
        coloca(o, **{q: v for q, v in k.items() if q != 'hasta'})
        t = pon(f'Cofre_{i}_tapa', P['Cofre_tapa'], c, o)
        t.location, t.rotation_euler = EJE, (-107 * RAD, 0, 0)
        pon(f'Cofre_{i}_monedas', P['Monedas'], c, o).location = (0, 0, .075)
    van = {}
    for n, k in COSAS:
        i = van[n] = van.get(n, 0) + 1
        o = pon(f'{n}_{i}', P[n], c)
        cuelga = k.pop('cuelga', False)
        coloca(o, **k)
        for q in ('cristal', *(('brazo', 'remate') if cuelga else ())) if n == 'Farol' else ():
            pon(f'{n}_{i}_{q}', P[f'Farol_{q}'], c, o)
    botellas(P, c)
    # incrustado en el tablero, en latón: dos aros por vaso
    V, F, L = [], [], 96
    for s in 'ABC':
        a = O['sitio_' + s].matrix_world.translation
        for r0, r1 in ((.0515, .0540), (.0568, .0576)):
            j = len(V)
            V += [(a.x + r * math.cos(2 * math.pi * i / L), a.y + r * math.sin(2 * math.pi * i / L), 0) for r in (r0, r1) for i in range(L)]
            F += [(j + i, j + L + i, j + L + (i + 1) % L, j + (i + 1) % L) for i in range(L)]
    me = bpy.data.meshes.new('Incrustado')
    me.from_pydata(V, [], F)
    m = bpy.data.materials.new('Laton')
    p = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value, p.inputs['Metallic'].default_value, p.inputs['Roughness'].default_value = (*lineal('#c9943a'), 1), .85, .38
    m.use_backface_culling = True
    me.materials.append(m)
    pon('Incrustado', me, c).location.z = MESA + .0003


def luces():
    c = coleccion('Luces')

    def luz(n, tipo, color, fuerza, sitio, hacia=None, radio=.02):
        k = bpy.data.lights.new(n, tipo)
        k.color, k.energy = lineal(color), fuerza * (1 if tipo == 'SUN' else VATIOS)
        if tipo != 'SUN':
            k.shadow_soft_size = radio
        o = pon(n, k, c)
        o.location = punto(*sitio)
        if hacia:
            o.rotation_euler = (punto(*hacia) - o.location).to_track_quat('-Z', 'Y').to_euler()
        return k
    k = luz('Luz_mesa', 'SPOT', '#ffe3bd', 8.5, (-.52, 1.35, -1.05), (0, -.3, -.35))
    k.spot_size, k.spot_blend = 1.44, .65
    luz('Sol', 'SUN', '#ffb765', 3.6, SOL, (0, 0, 0)).angle = .02
    luz('Luz_farol_1', 'POINT', '#ff9a3c', .5, (.40, SUELO + .80, 2.02))
    luz('Luz_farol_2', 'POINT', '#ff9a3c', .5, (1.22, SUELO + 1.76, 1.90))


def camaras(baja):
    c, sc = coleccion('Camaras'), bpy.context.scene
    m = pon('Mira', None, c)
    m.location, m.empty_display_type, m.empty_display_size = punto(*MIRA), 'SPHERE', .04
    for n, giro, alto, dist, dx, dy in (('Camara_juego', 0, .3417, 1.55, 0, baja), ('Camara_menu', .04, .19, 3.2, -.11 * 16 / 9, .04)):
        k = bpy.data.cameras.new(n)
        k.sensor_fit, k.angle, k.clip_start, k.clip_end, k.shift_x, k.shift_y = 'VERTICAL', 38 * RAD, .05, 100, dx, dy      # el juego corre un poco la imagen, para los letreros
        o, p = pon(n, k, c), dist * math.cos(alto)
        o.location = punto(MIRA[0] + p * math.sin(giro), MIRA[1] + dist * math.sin(alto), MIRA[2] - p * math.cos(giro))
        t = o.constraints.new('TRACK_TO')
        t.target, t.track_axis, t.up_axis = m, 'TRACK_NEGATIVE_Z', 'UP_Y'
    sc.camera = O['Camara_juego']


def fondo():                                                            # la vista del puerto; lo que se ve, lo que se refleja y la luz del cielo van aparte, como en el juego
    w = bpy.context.scene.world = bpy.data.worlds.new('Puerto')
    N, L = w.node_tree.nodes, w.node_tree.links
    N.clear()

    def nodo(tipo, x, y, nombre=None, **k):
        n = N.new('ShaderNode' + tipo)
        n.location = x, y
        for a, v in k.items():
            setattr(n, a, v)
        if nombre:
            n.name = n.label = nombre
        return n

    def numero(nombre, v, y):
        n = nodo('Value', -500, y, nombre)
        n.outputs[0].default_value = v
        return n.outputs[0]
    co, mapa, im = nodo('TexCoord', -1100, 200), nodo('Mapping', -900, 200), nodo('TexEnvironment', -700, 200)
    mapa.inputs['Rotation'].default_value[2] = GIRO_VISTA
    im.image = bpy.data.images.load(VISTA)
    L.new(co.outputs['Generated'], mapa.inputs[0])
    L.new(mapa.outputs[0], im.inputs[0])
    ve, refleja, cielo = (nodo('Background', -250, y) for y in (300, 100, -100))
    L.new(im.outputs[0], ve.inputs[0])
    L.new(im.outputs[0], refleja.inputs[0])
    L.new(numero('Fondo', 1, 320), ve.inputs[1])
    L.new(numero('Reflejos', .85, 120), refleja.inputs[1])
    # el relleno: del color del suelo por abajo al del cielo por arriba
    a, s = Vector(lineal('#a87f52')), Vector(lineal('#d9e6f0'))
    z, sube, mez, fuerza = nodo('SeparateXYZ', -900, -150), nodo('MapRange', -700, -150), nodo('Mix', -500, -250, data_type='RGBA'), nodo('Math', -400, -60, operation='DIVIDE')
    L.new(co.outputs['Generated'], z.inputs[0])
    L.new(z.outputs[2], sube.inputs[0])
    sube.inputs[1].default_value = -1
    L.new(sube.outputs[0], mez.inputs[0])
    for i, v in ((6, (a + s) / 2 - .75 * (s - a)), (7, (a + s) / 2 + .75 * (s - a))):
        mez.inputs[i].default_value = (*[max(q, 0) for q in v], 1)
    L.new(mez.outputs[2], cielo.inputs[0])
    L.new(numero('Relleno', .75, -80), fuerza.inputs[0])
    fuerza.inputs[1].default_value = math.pi
    L.new(fuerza.outputs[0], cielo.inputs[1])
    suma, cam, elige, sale = nodo('AddShader', 0, 50), nodo('LightPath', 0, 500), nodo('MixShader', 200, 200), nodo('OutputWorld', 400, 200)
    L.new(refleja.outputs[0], suma.inputs[0])
    L.new(cielo.outputs[0], suma.inputs[1])
    L.new(cam.outputs['Is Camera Ray'], elige.inputs[0])
    L.new(suma.outputs[0], elige.inputs[1])
    L.new(ve.outputs[0], elige.inputs[2])
    L.new(elige.outputs[0], sale.inputs[0])


def ventanas():                                                         # se abre por la cámara del juego, con sus luces, y con los textos a mano
    t = bpy.data.texts.new('LÉEME')
    t.write(LEEME)
    t.cursor_set(0)
    ex = bpy.data.texts.new('Llevar al juego')
    ex.write("# Pulsa ▶, aquí arriba, para llevar al juego lo que has cambiado. Tarda unos 10 segundos\nimport bpy, runpy\nrunpy.run_path(bpy.path.abspath('//exportar.py'))\n")
    for s in bpy.data.screens:
        for a in s.areas:
            if a.type == 'VIEW_3D':
                v = a.spaces[0]
                v.region_3d.view_perspective, v.clip_start, v.clip_end = 'CAMERA', .02, 200
                if s.name == 'Layout':
                    v.shading.type, v.shading.use_scene_lights, v.shading.use_scene_world = 'MATERIAL', True, True
            if a.type == 'TEXT_EDITOR':
                a.spaces[0].text = ex if s.name == 'Scripting' else t


def monta():
    global EJE
    if os.path.exists(SALIDA) and '--forzar' not in sys.argv:
        raise SystemExit('barbabola_completo.blend ya existe, y puede tener cambios hechos a mano. Para traerle algo: completo.py trae. Para sustituirlo entero: completo.py monta --forzar')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = 'Barbabola completo'
    bpy.context.preferences.filepaths.save_version = 1
    bpy.ops.wm.save_as_mainfile(filepath=SALIDA, compress=True)         # desde ya: las rutas de las texturas parten de aquí
    with bpy.data.libraries.load(PIEZAS) as (hay, quiero):
        quiero.objects = ['Cofre_tapa']
    EJE = quiero.objects[0].location.copy()                             # las bisagras
    O.remove(quiero.objects[0])
    bpy.data.orphans_purge(do_recursive=True)
    P = piezas(PARTES, False)
    barbabola(P['Vaso'], False)
    bpy.context.view_layer.update()
    terraza(P)
    loro(False)
    luces()
    camaras(json.loads(coleccion('Barbabola')['suyo']).get('baja', .06))
    fondo()
    texturas()
    sc.render.fps, sc.frame_start, sc.frame_end = 24, 0, 101
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    sc.view_settings.view_transform, sc.view_settings.exposure = TONO, EXPOSICION
    ventanas()
    cierra()


def trae(que, cuales):
    if not os.path.exists(SALIDA):
        raise SystemExit('todavía no existe barbabola_completo.blend: completo.py monta')
    bpy.ops.wm.open_mainfile(filepath=SALIDA)
    conserva = '--materiales' not in sys.argv
    if que == 'puerto':
        mal = [c for c in cuales if c not in PARTES]
        if mal:
            raise SystemExit('no conozco: ' + ', '.join(mal) + '. Hay: ' + ', '.join(PARTES))
        P = piezas(cuales or PARTES, conserva)
        if 'Botellas' in P and 'Botellas' not in bpy.data.objects:
            botellas(P, coleccion('Terraza'))
    elif que == 'pirata':
        barbabola(bpy.data.meshes['Vaso'], conserva)
    elif que == 'loro':
        loro(conserva)
    else:
        raise SystemExit('trae pirata, trae loro o trae puerto')
    texturas()
    cierra()


GIRO_VISTA, TONO, EXPOSICION = math.pi / 2, 'ACES 1.3', .74             # medido contra las fotos del juego
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if a[:1] == ['monta']:
        monta()
    elif a[:1] == ['trae'] and len(a) > 1:
        trae(a[1], a[2:])
    elif a == ['exporta']:
        bpy.ops.wm.open_mainfile(filepath=SALIDA)
    else:
        raise SystemExit('completo.py monta [--forzar], completo.py trae pirata|loro|puerto [piezas] [--materiales], o completo.py exporta')
    if a == ['exporta'] or '--exporta' in sys.argv:
        runpy.run_path(D + '/exportar.py')
