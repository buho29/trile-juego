# Pasa trabajo/pirata.wav a juego/ejemplo_web/sonidos/pirata.mp3. Con un Python que tenga av y numpy (aquí, el de ComfyUI)
import av, wave, os, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); w = wave.open(D + '/trabajo/pirata.wav'); HZ = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)[None] / 32768
F = os.path.normpath(D + '/../../juego/ejemplo_web/sonidos/pirata.mp3'); c = av.open(F, 'w', format='mp3'); s = c.add_stream('libmp3lame', rate=HZ); s.bit_rate = 48000; s.layout = 'mono'; s.format = 'fltp'
for i in range(0, x.shape[1], 1152):
    f = av.AudioFrame.from_ndarray(np.ascontiguousarray(x[:, i:i + 1152]), 'fltp', 'mono'); f.rate = HZ; f.pts = i
    for p in s.encode(f): c.mux(p)
for p in s.encode(None): c.mux(p)
c.close(); print(F, round(x.shape[1] / HZ, 1), 's', os.path.getsize(F) // 1024, 'KB')
