# La voz del pirata

Hecha con el generador de voz de [Soundza](https://soundza.com) (IA), con la voz fija `battle-commander`. Están las 116 frases de `juego/ejemplo_web/frases.js`, en dos tomas: la primera, con las de saludar, apostar, enseñar la bola, mezclar y preguntar; la segunda, con las demás.

| Archivo | Para qué |
|---|---|
| `toma1.wav`, `toma2.wav` | Las 50 primeras y las otras 66, tal como salieron |
| `bloques.json` | Qué frases lleva cada toma, en orden |
| `corta.mjs`, `onda.mjs` | Cortan las tomas en frases y las dejan igual de fuertes |
| `oye.ps1` | Comprueba con el reconocimiento de voz de Windows que cada corte es la frase que toca |
| `tira.mjs` | Las junta y escribe `juego/ejemplo_web/voz_pirata.js`: dónde está cada una y cómo mueve la boca |
| `mp3.py` | Crea `juego/ejemplo_web/sonidos/pirata.mp3` |

## Añadir o cambiar frases
1. Poner las nuevas en `bloques.json`, en una lista más al final, sin tocar las anteriores (tienen que seguir como están en su toma, aunque ya no se usen).
2. Pedirlas a Soundza con la voz `battle-commander`, una por párrafo y en el mismo orden, y guardar lo que salga aquí como `toma3.wav`.
3. `node corta.mjs`, `./oye.ps1 -d trabajo/pad` para comprobarlo, `node tira.mjs`, y `mp3.py` con un Python que tenga av y numpy (aquí, el de ComfyUI).
4. Volver a empaquetar.
