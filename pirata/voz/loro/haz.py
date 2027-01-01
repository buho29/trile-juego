# La voz del loro y sus ruidos. De las tomas de esta carpeta saca juego/ejemplo_web/voz_loro.js y, en sonidos/, loro.mp3, graznido1.mp3, graznido2.mp3, gorjeo.mp3 y alas.mp3.
# Con un Python que tenga av, numpy y scipy (aquí, el de ComfyUI): python haz.py
import av, json, os, numpy as np
from scipy.signal import butter, sosfilt, resample, resample_poly, lfilter
D = os.path.dirname(os.path.abspath(__file__)); WEB = os.path.normpath(D + '/../../../juego/ejemplo_web'); HZ = 44100

# frase: toma, de qué segundo a cuál, cuánto más aguda que lo normal (para que todas parezcan del mismo loro) y si empieza con un graznido
FRASES = {
    '¡Ha picado, ha picado!': ('muestra', 0, 2.2, 1, True),
    '¡Todo, todo!': ('muestra', 4.75, 6.38, 1, False),
    '¡Qué ruina, qué ruina!': ('toma2', 3.0, 5.4, 1.22, False),
    '¡Lo he visto todo!': ('toma2', 8.2, 9.95, 1, True),
    '¡Mira otra vez!': ('toma2', 10.7, 12.1, 1.18, True),
    '¡Aquí se te fue!': ('toma2', 12.88, 14.25, 1.1, False),
    '¡Con el otro, con el otro!': ('toma1', 12.8, 14.65, 1.18, False),
    '¡Era este, era este!': ('toma1', 15.0, 16.85, 1, False),
    '¡A la saca, a la saca!': ('toma1', 17.4, 19.4, 1.08, False),
    '¡Qué ojo, qué ojo!': ('toma2', 23.15, 25.35, 1, False),
    '¡Ladrón, ladrón!': ('toma1', 22.2, 24.0, 1.05, False),
    '¡Adiós, adiós!': ('toma1', 24.5, 26.25, 1, False),
    '¡Doblones, doblones!': ('toma1', 26.65, 28.5, 1, True),
}
TONO, DEPRISA, ASPERO = 1.12, 1.15, 0.25      # el efecto de loro: más agudo, más rápido y con carraspera
FUERTE = -20                                  # lo fuerte que queda todo guardado; lo que se oye se decide en sonido.js
HUECO = 0.25


def lee(n):
    c = av.open(f'{D}/{n}.wav'); r = av.AudioResampler(format='fltp', layout='mono', rate=HZ)
    return np.concatenate([g.to_ndarray()[0] for f in c.decode(audio=0) for g in r.resample(f)]).astype(np.float64)


# Cambia lo que dura sin cambiar el tono: lo trocea y lo vuelve a casar
def estira(x, s):
    N = 1764; H = N // 2; B = 440; w = np.hanning(N); n = int(len(x) * s); o = np.zeros(n + 2 * N); g = np.zeros_like(o); x = np.pad(x, (0, 2 * N + B)); p = 0
    for i in range(0, n, H):
        q = int(i / s)
        if i:
            r = x[p + H:p + H + N]; a = max(0, q - B); z = x[a:a + 2 * B + N]
            if len(r) < N or len(z) < N: break
            q = a + (np.correlate(z, r, 'valid') / np.sqrt(np.convolve(z ** 2, np.ones(N), 'valid') + 1e-9)).argmax()
        o[i:i + N] += x[q:q + N] * w; g[i:i + N] += w; p = q
    return (o / np.maximum(g, 1e-3))[:n]


# Lo fuerte que se oye en su momento más fuerte (400 ms), en LUFS
def fuerte(x):
    y = resample_poly(np.pad(x, 19200), 160, 147)
    y = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585], y)
    y = lfilter([1, -2, 1], [1, -1.99004745483398, 0.99007225036621], y); c = np.cumsum(y ** 2)
    return -0.691 + 10 * np.log10((c[19200:] - c[:-19200]).max() / 19200)


def nivel(x):
    x = x * 10 ** ((FUERTE - fuerte(x)) / 20); a = np.abs(x)
    return np.where(a > .6, np.sign(x) * (.6 + .29 * np.tanh((a - .6) / .29)), x)


# Sin silencio por los lados, y sin chasquidos
def recorta(x):
    h = 441; e = np.array([np.abs(x[i:i + h]).max() for i in range(0, len(x), h)]); on = np.where(e > .04 * e.max())[0]
    x = x[max(0, on[0] * h - 400):on[-1] * h + 1900].copy(); n = 500; x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
    return x


def loro(x, mas):
    tono = TONO * mas; y = estira(resample(x, int(len(x) / tono)), tono / DEPRISA)
    y = sosfilt(butter(3, 420, 'hp', fs=HZ, output='sos'), y); y = sosfilt(butter(2, 7500, 'lp', fs=HZ, output='sos'), y)
    y = y + .9 * sosfilt(butter(2, [1900, 3800], 'bp', fs=HZ, output='sos'), y); y /= np.abs(y).max()
    f = 72 + 9 * np.sin(2 * np.pi * 3.1 * np.arange(len(y)) / HZ); y *= 1 - ASPERO * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(f) / HZ))
    return np.tanh(2.2 * y)


def graba(n, x, kbps):
    c = av.open(f'{WEB}/sonidos/{n}.mp3', 'w', format='mp3'); s = c.add_stream('libmp3lame', rate=HZ); s.bit_rate = kbps * 1000; s.layout = 'mono'; s.format = 'fltp'; x = x.astype(np.float32)[None]
    for i in range(0, x.shape[1], 1152):
        f = av.AudioFrame.from_ndarray(np.ascontiguousarray(x[:, i:i + 1152]), 'fltp', 'mono'); f.rate = HZ; f.pts = i
        for p in s.encode(f): c.mux(p)
    for p in s.encode(None): c.mux(p)
    c.close()


if __name__ == '__main__':
    tomas = {n: lee(n) for n in {f[0] for f in FRASES.values()}}; rac = .8 * nivel(recorta(lee('graznido2'))); todo = [np.zeros(int(HUECO * HZ))]; lineas = []
    for texto, (toma, a, b, mas, grazna) in FRASES.items():
        x = recorta(nivel(loro(recorta(tomas[toma][int(a * HZ):int(b * HZ)]), mas)))
        if grazna: x = np.concatenate([rac, np.zeros(int(.05 * HZ)), x])
        v = HZ // 25; abre = ''.join(str(min(round(np.sqrt((x[i:i + v] ** 2).mean()) / .2 * 9), 9)) for i in range(0, len(x), v))      # lo que abre el pico, 25 veces por segundo
        lineas.append(f"  {json.dumps(texto, ensure_ascii=False)}: [{round(sum(map(len, todo)) / HZ, 3)}, {round(len(x) / HZ, 3)}, '{abre}'],")
        todo += [x, np.zeros(int(HUECO * HZ))]
    graba('loro', np.concatenate(todo), 64)
    for n in ('graznido1', 'graznido2', 'gorjeo', 'alas'): graba(n, recorta(nivel(lee(n))), 96)
    with open(f'{WEB}/voz_loro.js', 'w', encoding='utf8', newline='\n') as f:
        f.write('// La voz del loro: en qué segundo de sonidos/loro.mp3 empieza cada frase, lo que dura y cuánto abre el pico (de 0 a 9, 25 veces por segundo). Lo escribe pirata/voz/loro/haz.py: no se cambia a mano.\nexport const FRASES_LORO = {\n' + '\n'.join(lineas) + '\n};\n')
    print(len(lineas), 'frases', round(sum(map(len, todo)) / HZ, 1), 's')
