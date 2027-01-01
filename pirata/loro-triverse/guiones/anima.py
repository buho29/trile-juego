# La actuación del loro, en bucle: mira los vasos, ladea la cabeza, se fija en ti, grazna, aletea, se sacude y vuelve. Devuelve, para cada fotograma, lo que gira cada cosa
import math
import numpy as np
FPS, DURA = 25, 7.4
N = round(FPS * DURA)
LADO = 30.                                            # hacia dónde está quien lo mira, en grados desde su frente (positivo: a su izquierda)

def ease(u, m):
    if m == 'g': c = 1.35; return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2      # llega, se pasa un poco y vuelve
    if m == 'r': return 1 - (1 - u) ** 3
    if m == 'a': return u ** 2
    if m == 'l': return u
    return u * u * (3 - 2 * u)
def curva(t, claves):                                 # claves: (segundo, valor[, cómo llega]). Da la vuelta al acabar
    k = [(c[0], c[1], c[2] if len(c) > 2 else 's') for c in claves]; t = t % DURA; k = [(k[-1][0] - DURA, k[-1][1], 's')] + k + [(k[0][0] + DURA, k[0][1], k[0][2])]
    for a, b in zip(k, k[1:]):
        if a[0] <= t <= b[0]: return a[1] + (b[1] - a[1]) * ease((t - a[0]) / max(b[0] - a[0], 1e-6), b[2])
    return k[-1][1]
def parpadeos(t, cuando):                             # cada uno: baja en 0,07 s, aguanta un pelo y sube en 0,13
    v = 0
    for c in cuando:
        d = (t - c + DURA / 2) % DURA - DURA / 2
        if -.07 <= d < 0: v = max(v, 1 + d / .07)
        elif 0 <= d < .03: v = 1
        elif .03 <= d < .16: v = max(v, 1 - (d - .03) / .13)
    return v

def canales(t):
    c = lambda *k: curva(t, k); L = LADO; res = .5 - .5 * math.cos(2 * math.pi * t * 4 / DURA); k = {}
    k['respira'] = res
    # la cabeza: gira (a su izquierda), sube la mirada y se ladea
    k['yaw'] = c((0, -14), (.62, -14), (.76, 8, 'g'), (1.22, 8), (1.36, -4, 'g'), (1.95, -4), (2.10, L * .92, 'g'), (3.35, L * .92), (3.55, L * .55), (4.75, L * .5), (4.95, L * .2), (5.35, 0), (6.35, 0), (6.52, -14, 'g'))
    k['pitch'] = c((0, -17), (.62, -17), (.76, -14, 'r'), (1.22, -14), (1.38, -6, 'r'), (1.95, -6), (2.10, 2, 'r'), (2.45, 2), (2.62, 9), (2.74, -10, 'r'), (2.90, -3), (3.00, -12, 'r'), (3.30, -4), (3.55, 10), (4.70, 8), (5.0, -6), (5.30, -16), (6.25, -10), (6.52, -17, 'r'))
    k['roll'] = c((0, 4), (.62, 4), (.76, -3, 'g'), (1.22, -3), (1.38, -24, 'g'), (1.95, -24), (2.10, 6, 'g'), (2.45, 6), (2.62, 12), (3.30, 8), (3.55, 0), (5.3, 0), (6.35, 0), (6.52, 4, 'g'))
    # el cuerpo: se inclina hacia ti al graznar, bota al aletear
    k['inclina'] = c((0, -2), (2.10, -2), (2.45, 6), (2.74, -13, 'r'), (3.30, -11), (3.55, 5), (3.72, -4), (4.70, -2), (5.0, -7), (5.35, -4), (6.6, -2))
    k['tuerce'] = c((0, -4), (1.95, -4), (2.2, 8), (3.3, 9), (3.6, 4), (4.8, 2), (5.4, 0), (6.6, -4))
    k['peso'] = c((0, .9), (1.2, .9), (1.5, -1), (1.95, -1), (2.2, .6), (3.3, .6), (3.6, 0), (6.2, 0), (6.7, .9))
    k['alto'] = c((0, 0), (2.45, .012), (2.74, -.030, 'r'), (3.30, -.020), (3.52, -.055), (3.70, .040, 'r'), (4.72, .018), (4.98, -.045), (5.25, .006), (6.2, 0), (6.6, 0))
    # los ojos, que se adelantan a la cabeza, y los párpados
    k['ojo_h'] = c((0, -6), (.18, -6), (.24, 12, 'r'), (.40, 12), (.46, -8, 'r'), (.58, -8), (.64, 16, 'r'), (.80, 4), (1.0, 4), (1.06, -10, 'r'), (1.24, -10), (1.32, 0), (1.86, 0), (1.93, 22, 'r'), (2.14, 4), (3.35, 4), (3.55, 6), (4.9, 2), (6.30, 0), (6.38, -16, 'r'), (6.56, -6), (6.95, -6), (7.02, 8, 'r'), (7.20, 8), (7.26, -6, 'r'))
    k['ojo_v'] = c((0, -13), (.6, -13), (.8, -10), (1.3, -8), (1.9, -3), (2.1, 0), (2.6, 2), (3.5, -2), (4.9, -2), (6.3, -4), (6.5, -13))
    k['entorna'] = c((0, .16), (1.22, .16), (1.40, .42), (1.92, .42), (2.06, -.04, 'r'), (2.60, 0), (2.74, .18), (3.3, .1), (3.6, -.04), (4.7, 0), (5.3, .25), (5.45, .96), (6.05, .96), (6.25, .10), (6.6, .16))
    k['parpadeo'] = parpadeos(t, (.70, 2.03, 2.28, 4.86, 6.46))
    # el pico: dos graznidos (con redoble) y otro corto al aletear
    grz = max(0, c((2.60, 0), (2.68, 1, 'r'), (2.84, .85), (2.92, .12), (3.00, 1, 'r'), (3.24, .8), (3.34, 0), (3.60, 0), (3.70, .75, 'r'), (3.95, .5), (4.10, 0))); k['pico'] = -12 + 1.2 * res + grz * (31 + 5 * math.sin(2 * math.pi * 9 * t)) - 4 * k['parpadeo']; k['lengua'] = grz * (10 + 14 * math.sin(2 * math.pi * 9 * t + 1.2))
    # las alas: 1 plegadas, 0 caídas, -1 arriba
    f = 2.55; ab = c((3.40, 0), (3.62, 1), (4.55, 1), (4.80, 0)); ola = math.cos(2 * math.pi * f * (t - 3.72)); k['ala'] = c((0, 1), (2.45, 1), (2.70, .50, 'r'), (3.25, .62), (3.42, .80), (3.60, .10), (4.80, .2), (5.12, 1.04), (5.30, 1), (5.42, .86), (6.05, .90), (6.25, 1)) * (1 - ab) + ab * (-.44 - .84 * ola); k['punta'] = ab * 30 * math.sin(2 * math.pi * f * (t - 3.72) - .55) * -1
    k['alto'] += ab * .020 * math.sin(2 * math.pi * f * (t - 3.72) + .6); k['inclina'] += ab * 2.5 * ola
    # la cola: acompaña, y da un coletazo
    k['cola'] = c((0, 0), (1.2, 0), (1.45, 7), (1.9, 2), (2.45, -3), (2.74, 13, 'r'), (3.3, 7), (3.55, -6), (3.75, 20, 'r'), (4.7, 14), (5.0, -4), (5.3, 2), (6.6, 0)) + ab * 7 * ola; k['cola_h'] = c((0, 0), (1.2, 0), (1.5, 9), (1.95, 6), (2.3, -6), (3.4, -4), (4.8, 0), (6.3, 0), (6.55, 8), (6.8, -5), (7.0, 0))
    # la sacudida: de la cabeza a la cola, cada vez un poco más tarde
    e = c((5.36, 0), (5.56, 1), (5.80, .9), (6.18, 0)); w = 2 * math.pi * 5; k['sac'] = [e * math.sin(w * t - d) for d in (0, .7, 1.4, 2.2, 3.0)]; k['hueca'] = c((2.5, 0), (2.74, .35), (3.3, .2), (3.6, 0), (5.25, 0), (5.50, 1), (6.05, .8), (6.45, 0))
    k['dedos'] = c((0, 0), (1.44, 0), (1.52, 1, 'r'), (1.60, 0, 'a'), (1.68, 1, 'r'), (1.76, 0, 'a'), (1.84, 0))
    return k

def sigue(x, lento):                                  # lo mismo con retraso, dando la vuelta
    y = np.array(x, float); a = 1 - math.exp(-1 / FPS / lento); v = y[-1]
    for _ in range(3):
        for i in range(len(y)): v += (x[i] - v) * a; y[i] = v
    return y
def muelle(x, hz=2.3, freno=.22, fuerza=.030):        # lo que cuelga: se queda atrás cuando se acelera de golpe
    x = np.unwrap(np.radians(x)); n = len(x); ac = (np.roll(x, -1) - 2 * x + np.roll(x, 1)) * FPS ** 2; w = 2 * math.pi * hz; p = v = 0.; y = np.zeros(n)
    for _ in range(3):
        for i in range(n):
            for _ in range(8): dt = 1 / FPS / 8; v += (-w * w * p - 2 * freno * w * v - fuerza * ac[i] * w) * dt; p += v * dt
            y[i] = p
    return np.degrees(y)

def actua():
    K = [canales(i / FPS) for i in range(N)]; s = {k: np.array([c[k] for c in K]) for k in K[0]}; s['cola2'], s['cola3'] = sigue(s['cola'], .07), sigue(s['cola'], .13); s['cola_h2'], s['cola_h3'] = sigue(s['cola_h'], .07), sigue(s['cola_h'], .13); s['nudo_h'] = np.clip(muelle(s['yaw'] + s['tuerce']), -32, 32); s['nudo_v'] = np.clip(muelle(s['pitch'] + s['inclina']), -26, 26); s['nudo_r'] = np.clip(muelle(s['roll'] + 14 * s['sac'][:, 0]), -30, 30); return s

def pon(lo, s, i):                                    # coloca los huesos en el fotograma i
    from posa import q, X, Y, Z
    g = lambda k: float(s[k][i]); S = s['sac'][i]
    hu = 1 + .008 * g('respira') + .045 * g('hueca'); B = lo.es.pose.bones
    lo.mueve('cuerpo', (.012 * g('peso'), .020 * g('inclina') / 13, g('alto') + .005 * g('respira'))); lo.gira('cuerpo', q(Z, .45 * g('tuerce')) @ q(Y, 1.6 * g('peso') + 4.5 * S[2]) @ q(X, .55 * g('inclina')))
    lo.gira('pecho', q(Z, .55 * g('tuerce')) @ q(Y, -1.2 * g('peso') + 6 * S[2]) @ q(X, .45 * g('inclina') + .8 * g('respira'))); B['pecho'].scale = (hu,) * 3; B['cuello'].scale = (1 / hu,) * 3
    lo.gira('cuello', q(Z, .42 * g('yaw') + 7 * S[1]) @ q(Y, .40 * g('roll') + 9 * S[1]) @ q(X, .38 * g('pitch') - .25 * g('inclina')))
    lo.gira('cabeza', q(Z, .58 * g('yaw') + 10 * S[0]) @ q(Y, .60 * g('roll') + 15 * S[0]) @ q(X, .62 * g('pitch') - .45 * g('inclina')))
    lo.pico(g('pico')); lo.gira('lengua', q(X, -g('lengua'))); lo.gira('nudo', q(Z, .6 * g('nudo_h')) @ q(Y, .8 * g('nudo_r')) @ q(X, .8 * g('nudo_v')))
    en, pa = g('entorna'), g('parpadeo'); ci = max(en, pa)
    for L in 'LR': lo.parpado(L, ci, .15 + .10 * (1 - min(max(ci, 0), 1)) * (en > .3)); lo.gira('ojo.' + L, q(Z, g('ojo_h') * (1.0 if (L == 'L') == (g('ojo_h') > 0) else .85)) @ q(X, -g('ojo_v')))
    a = g('ala'); p, u = max(a, 0), max(-a, 0); pu = g('punta')
    for L in 'LR': j = (3 if L == 'L' else -3) * S[3]; lo.ala(L, baja=38 * p - 62 * u + j, tuerce=34 * p - 10 * u, atras=-6 * p, codo=(8 * p - 14 * u + .55 * pu, 22 * p, 0), punta=(2 * p - 10 * u + .9 * pu, 14 * p, 0))
    lo.gira('cola1', q(Z, .5 * g('cola_h')) @ q(Y, .5 * g('cola_h') + 4 * S[3]) @ q(X, .5 * g('cola'))); lo.gira('cola2', q(Y, .5 * g('cola_h2') + 6 * S[4]) @ q(X, .35 * g('cola2'))); lo.gira('cola3', q(Y, .5 * g('cola_h3') + 7 * S[4]) @ q(X, .35 * g('cola3')))
    lo.gira('dedos.R', q(X, -11 - 16 * g('dedos'))); lo.gira('dedos.L', q(X, -11))
def graba(lo, accion='Actuacion'):                    # deja la actuación en los huesos, un fotograma de más para cerrar el bucle
    import bpy
    s = actua(); es = lo.es; es.animation_data_create(); ac = bpy.data.actions.new(accion); es.animation_data.action = ac; lo.limpia(); antes = {}
    for i in range(N + 1):
        pon(lo, s, i % N)
        for p in es.pose.bones:
            r = 'rotation_quaternion' if p.rotation_mode == 'QUATERNION' else 'rotation_euler'
            if r == 'rotation_quaternion':
                if p.name in antes and antes[p.name].dot(p.rotation_quaternion) < 0: p.rotation_quaternion = -p.rotation_quaternion
                antes[p.name] = p.rotation_quaternion.copy()
            p.keyframe_insert(r, frame=i + 1)
            if p.name == 'cuerpo': p.keyframe_insert('location', frame=i + 1)
            if p.name in ('pecho', 'cuello'): p.keyframe_insert('scale', frame=i + 1)
    sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, N; return s
if __name__ == '__main__':
    s = actua()
    for k, v in s.items():
        if v.ndim == 1: d = np.abs(np.roll(v, -1) - v); print('%-9s de %7.2f a %7.2f | salto mayor %.2f en el %.2f s; al cerrar %.3f' % (k, v.min(), v.max(), d.max(), d.argmax() / FPS, d[-1]))
