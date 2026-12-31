# La voz del pirata

Hecha con el generador de voz de [Soundza](https://soundza.com) (IA), con la voz fija `battle-commander`. Van 50 de las 116 frases de `juego/ejemplo_web/frases.js`: las de saludar, apostar, enseñar la bola, mezclar y preguntar. Las otras 66 salen en el bocadillo, sin sonido.

| Archivo | Para qué |
|---|---|
| `toma1.wav` | Las 50 grabadas, tal como salieron |
| `toma2_por_pedir.txt` | El texto exacto que falta por grabar |
| `bloques.json` | Qué frases lleva cada toma, en orden |
| `corta.mjs`, `onda.mjs` | Cortan las tomas en frases y las dejan igual de fuertes |
| `oye.ps1` | Comprueba con el reconocimiento de voz de Windows que cada corte es la frase que toca |
| `tira.mjs` | Las junta y escribe `juego/ejemplo_web/voz_pirata.js`: dónde está cada una y cómo mueve la boca |
| `mp3.py` | Crea `juego/ejemplo_web/sonidos/pirata.mp3` |

## Añadir las que faltan
1. Pedir a Soundza el texto de `toma2_por_pedir.txt` con la voz `battle-commander` y guardarlo aquí como `toma2.wav`.
2. `node corta.mjs`, `./oye.ps1 -d trabajo/pad` para comprobarlo, `node tira.mjs`, y `mp3.py` con un Python que tenga av y numpy (aquí, el de ComfyUI).
3. Volver a empaquetar.
