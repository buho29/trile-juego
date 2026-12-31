# Las manos, captadas de vídeo

De aquí salen los movimientos de [`../movimientos.json`](../movimientos.json). El juego no usa nada de esta carpeta: es para volver a captarlos o hacer otros.

| Carpeta | Qué se ve | Vídeo |
|---|---|---|
| `cruce_AB/` | Desde arriba: se cambian de sitio los vasos A y B, que en la imagen son el de la izquierda y el del centro | 5 s, 24 fps |
| `cruce_AC/` | A y C, los dos de los lados | 5 s, 24 fps |
| `cruce_BC/` | B y C, el del centro y el de la derecha | 5 s, 24 fps |
| `levantar/` | De frente: las manos en reposo, y una levanta un vaso y enseña la bola | 28 s, 30 fps |

En cada una:
- `video.mp4`: el vídeo de partida, 1280 × 720. Está generado con Muse Video, de Meta (IA): no son las manos de nadie.
- `manos.npz`: lo que captó ViDiHand2 desde [RGB MoCap](https://github.com/toyxyz/toyxyz_RGBMocap), una fila por fotograma. Se abre con `numpy.load`.

| Dato | Qué es |
|---|---|
| `hand_camera`, `hand_world` | Fotograma × 2 manos × 21 puntos × 3, en metros, vistos desde la cámara o en la escena |
| `tracked` | Si en ese fotograma se ve cada mano; si no, sus puntos son `nan` |
| `K`, `camera_position`, `camera_to_world`, `camera_tilt` | La cámara |
| `fps`, `video_size` | Del vídeo |

## Para captarlas otra vez
Abre `video.mp4` en RGB MoCap, elige ViDiHand2 y exporta. Lo captado hay que suavizarlo y ajustarlo a los vasos antes de pasarlo a `movimientos.json`; después, `pirata/calculo/retarget.py` lo lleva a las manos de Barbabola.

La licencia MIT del código no cubre estos vídeos ni estas capturas. ViDiHand2 y el modelo de manos en que se basa (MANO) tienen sus propias condiciones, sobre todo si es para algo comercial: míralas antes.