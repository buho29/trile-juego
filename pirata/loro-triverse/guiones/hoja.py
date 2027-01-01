# hoja.py salida ancho foto... : las fotos en fila
import sys
from PIL import Image
s, an, *f = sys.argv[1:]; I = [Image.open(x).convert('RGB') for x in f]; an = int(an); filas = [I[i:i + an] for i in range(0, len(I), an)]
H = Image.new('RGB', (max(sum(i.width for i in r) for r in filas), sum(max(i.height for i in r) for r in filas)), (30, 30, 30)); y = 0
for r in filas:
    x = 0
    for i in r: H.paste(i, (x, y)); x += i.width
    y += max(i.height for i in r)
H.save(s)
