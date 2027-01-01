# Los huesos del loro, en las medidas del modelo (x: su izquierda, y: hacia su espalda, z: arriba): nombre -> padre, dónde nace y dónde acaba
import os, numpy as np
_o = np.load(os.path.dirname(os.path.abspath(__file__)) + '/trabajo/ojos.npz')
MIRA = {}                                             # hacia dónde miran los ojos pintados del modelo
for L, (x, y) in {'L': (.475, .10), 'R': (-.475, .10)}.items():
    t = np.hypot(x, y); MIRA[L] = np.cos(t) * _o[L + '_u'] + np.sin(t) / t * (x * _o[L + '_der'] + y * _o[L + '_arr'])
OJO = {L: (_o[L + '_c'], float(_o[L + '_r'])) for L in 'LR'}
HUESOS = {
    'raiz': (None, (0, .03, -.46), (0, .03, -.36)),
    'cuerpo': ('raiz', (0, .05, -.20), (0, .03, .08)),
    'pecho': ('cuerpo', (0, .03, .08), (0, .02, .34)),
    'cuello': ('pecho', (0, .02, .34), (0, .01, .50)),
    'cabeza': ('cuello', (0, .01, .50), (0, 0, .92)),
    'pico': ('cabeza', (0, -.135, .632), (0, -.285, .54)),
    'lengua': ('pico', (0, -.155, .590), (0, -.265, .575)),
    'nudo': ('cabeza', (.035, .262, .685), (.06, .335, .56)),
    'cola1': ('cuerpo', (0, .15, -.14), (0, .24, -.42)),
    'cola2': ('cola1', (0, .24, -.42), (0, .31, -.68)),
    'cola3': ('cola2', (0, .31, -.68), (0, .37, -.98)),
}
for L, s, cx in (('L', 1, .192), ('R', -1, .165)):
    HUESOS |= {
        'ala1.' + L: ('pecho', (.262 * s, .03, .345), (.42 * s, .11, .165)),
        'ala2.' + L: ('ala1.' + L, (.42 * s, .11, .165), (.60 * s, .24, -.06)),
        'ala3.' + L: ('ala2.' + L, (.60 * s, .24, -.06), (.83 * s, .32, -.28)),
        'pie.' + L: ('raiz', (cx * s, .045, -.265), (cx * s, -.03, -.345)),
        'dedos.' + L: ('pie.' + L, (cx * s, -.03, -.345), ((cx + .01) * s, -.15, -.375)),
    }
    c = OJO[L][0]
    for n in ('ojo', 'parpado', 'bajo'): HUESOS[n + '.' + L] = ('cabeza', tuple(c), tuple(c + MIRA[L] * {'ojo': .12, 'parpado': .10, 'bajo': .08}[n]))
NOMBRES = list(HUESOS)
