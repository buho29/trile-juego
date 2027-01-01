# gif.py prefijo n salida.gif [trama] : los fotogramas h/prefijo_001.png... en un gif en bucle, con una paleta hecha para él
import sys, os, numpy as np, av
from fractions import Fraction
from PIL import Image
pre, n, sal = sys.argv[1], int(sys.argv[2]), sys.argv[3]; trama = sys.argv[4] if len(sys.argv) > 4 else 'bayer:bayer_scale=3'; FPS = 25
I = [np.asarray(Image.open(f'h/{pre}_{i:03d}.png').convert('RGB')) for i in range(1, n + 1)]; al, an = I[0].shape[:2]
def cuadro(a, i): f = av.VideoFrame.from_ndarray(a, format='rgb24'); f.pts = i; f.time_base = Fraction(1, FPS); return f
# la paleta: pesa más lo que se mueve (el loro) que el cielo
g = av.filter.Graph(); b = g.add_buffer(width=an, height=al, format='rgb24', time_base=Fraction(1, FPS)); p = g.add('palettegen', 'max_colors=255:stats_mode=full'); s = g.add('buffersink'); b.link_to(p); p.link_to(s); g.configure()
for i, a in enumerate(I): b.push(cuadro(a, i))
b.push(None); pal = s.pull(); pal_ = pal.to_ndarray(format='rgba') if pal.format.name != 'rgba' else pal.to_ndarray(); print('paleta', pal_.shape)
g = av.filter.Graph(); b = g.add_buffer(width=an, height=al, format='rgb24', time_base=Fraction(1, FPS)); q = g.add_buffer(width=16, height=16, format=pal.format.name, time_base=Fraction(1, FPS)); u = g.add('paletteuse', f'dither={trama}:diff_mode=rectangle'); s = g.add('buffersink'); b.link_to(u, 0, 0); q.link_to(u, 0, 1); u.link_to(s); g.configure()
pal.pts = 0; pal.time_base = Fraction(1, FPS); q.push(pal); q.push(None); out = av.open(sal, 'w', format='gif', options={'loop': '0'}); st = out.add_stream('gif', rate=FPS); st.width, st.height, st.pix_fmt = an, al, 'pal8'; st.time_base = Fraction(1, 100); hechos = 0
def saca():
    global hechos
    while True:
        try: f = s.pull()
        except (av.error.BlockingIOError, av.error.EOFError): return
        f.pts = hechos * 4; f.time_base = Fraction(1, 100); hechos += 1
        for k in st.encode(f): out.mux(k)
for i, a in enumerate(I): b.push(cuadro(a, i)); saca()
b.push(None); saca()
for k in st.encode(None): out.mux(k)
out.close(); print(sal, hechos, 'fotogramas', (an, al), round(os.path.getsize(sal) / 1e6, 2), 'MB')
v = Image.open(sal); d = []
for i in range(v.n_frames): v.seek(i); d.append(v.info.get('duration'))
print('se abre: %d fotogramas de %s ms, bucle %s' % (v.n_frames, sorted(set(d)), v.info.get('loop')))
