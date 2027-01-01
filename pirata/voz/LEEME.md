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

# La voz del loro

En `loro/`. Son 13 frases, también del generador de voz de Soundza, pero con una voz descrita con palabras: «Old grumpy pirate's parrot, croaky, gravelly and scratchy falsetto, rolling its Rs, mocking, like a cartoon bird. Castilian Spanish from Spain». Cambia un poco de una toma a otra, así que cada frase lleva apuntado cuánto hay que subirla para que todas parezcan del mismo loro.

`haz.py` corta las frases de `muestra.wav`, `toma1.wav` y `toma2.wav`, les pone el efecto de loro y las junta. También prepara los dos graznidos, el gorjeo y las alas. Deja los cinco `.mp3` en `juego/ejemplo_web/sonidos/` y escribe `juego/ejemplo_web/voz_loro.js`.

Para añadir una frase: guardar la toma nueva en `loro/`, apuntarla en `FRASES` (toma, desde qué segundo y hasta cuál), lanzar `haz.py` con el Python de ComfyUI, ponerla en `DEL_LORO`, en `juego/ejemplo_web/frases.js`, y volver a empaquetar.
