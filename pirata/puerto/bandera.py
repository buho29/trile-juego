# La bandera del muro: la tela, con su vuelo hecho y envuelta por arriba en el palo. El dibujo es texturas/bandera.webp, que hace texturas.py con arte/bandera.png; la tela toma sus proporciones.
# La deja en piezas_juego.blend. Para llevarla al juego: ../completo.py trae puerto Bandera --materiales --exporta. Lo llama juego_piezas.py al acabar; para cambiar solo la bandera, basta con ejecutar este.
import bpy, math, os, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from malla import Malla, V, PI, Matrix
from horno import final
ALTO, PALO = 1.60, .022                                # lo que mide de alto, y el radio del palo. El centro del palo está en el origen
bpy.ops.wm.open_mainfile(filepath=D + '/piezas_juego.blend'); O = bpy.data.objects
if 'Bandera' in O: O.remove(O['Bandera'])
bpy.data.orphans_purge(do_recursive=True)
for m in list(bpy.data.materials):
    if m.name in ('Tela', 'Palo'): bpy.data.materials.remove(m)
t = final('Tela', 'bandera.webp', rug=.88); im = next(x for x in t.node_tree.nodes if x.type == 'TEX_IMAGE'); ANCHO = ALTO * im.image.size[0] / im.image.size[1]
t.use_backface_culling = False; t.node_tree.links.new(im.outputs[1], t.node_tree.nodes['Principled BSDF'].inputs['Alpha'])
f = Malla('Bandera'); R = PALO + .004; VUELTA = R * PI                                                # lo que gasta la tela en dar la media vuelta al palo por delante
def punto(u, v):                                       # u: de 0 a 1 a lo ancho; v: de 0 (arriba) a 1
    s = v * ALTO
    if s < VUELTA: a = PI / 2 - s / R; return V(((u - .5) * ANCHO, -R * math.cos(a), R * math.sin(a)))
    c = (s - VUELTA) / (ALTO - VUELTA); k = min(c / .25, 1) ** 1.5; x = (u - .5) * ANCHO      # cuelga del palo; las ondas crecen hacia abajo, y los lados se vienen un poco hacia delante
    y = -.006 - k * (.010 + .030 * math.sin(u * 11.5 + 1.1 + c * 1.3) * (.35 + .65 * c) + .011 * math.sin(u * 23 - c * 4) * c + .030 * c * (2 * u - 1) ** 2)
    return V((x * (1 - .035 * c), y, -R - (s - VUELTA)))
K, FILAS = 24, [i * VUELTA / ALTO / 6 for i in range(6)] + list(np.linspace(VUELTA / ALTO, 1, 18)); FILAS = FILAS[::-1]
f.rejilla([[punto(j / K, v) for j in range(K + 1)] for v in FILAS], lambda i, j: (j / K, 1 - FILAS[i]), 'Tela', 1.)
f.tubo([(-ANCHO / 2 - .11, 0, 0), (ANCHO / 2 + .11, 0, 0)], PALO, 10, 'Palo')
for s in (-1, 1): f.torno([(.0, -.030), (.024, -.026), (.033, -.008), (.033, .008), (.024, .026), (.0, .030)], K=12, mat='Palo', M=Matrix.Translation((s * (ANCHO / 2 + .125), 0, 0)) @ Matrix.Rotation(PI / 2, 4, 'Y'))      # los remates
o = f.objeto(liso=80)
for s in o.material_slots: s.material = t if s.material.name.startswith('Tela') else final('Palo', base=(.12, .06, .028), rug=.7)
o.data.calc_loop_triangles(); print('Bandera', len(o.data.loop_triangles), 'triangulos', [round(x, 3) for x in o.dimensions])
bpy.data.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=D + '/piezas_juego.blend')
