# Cómo se hizo el loro

Los pasos intermedios del loro, desde el modelo de [Triverse](https://triverse.ai) hasta el que está en el juego. El juego no usa nada de esta carpeta: lo que vale ahora está en [`../puerto/loro/`](../puerto/loro/) (el modelo y sus guiones), en [`../voz/loro/`](../voz/loro/) (la voz) y en `../barbabola_completo.blend`.

| Qué | Para qué |
|---|---|
| `1_frente.png` a `4_espalda.png` | Las vistas con las que se pidió el modelo a Triverse |
| `loro_comparar.blend`, `original_y_aligerado.jpg` | El original, de un millón de triángulos, al lado del aligerado, de 16.000 |
| `loro_ligero.glb` | El aligerado, sin huesos |
| `loro_huesos.blend`, `loro.glb` | Con huesos, ojos y pico |
| `loro.gif`, `muestra_en_el_juego.png`, `loro_en_el_juego.mp4` | Cómo se mueve y cómo quedó en el juego |
| `guiones/` | Los primeros guiones. Están para consultarlos: los que funcionan son los de `../puerto/loro/` |
| `voces/` | Las muestras de voz, graznidos, gorjeos y alas entre las que se eligió |

El loro está hecho a partir de un modelo creado con Triverse (IA), licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), modificado. Los sonidos de `voces/` son de [Soundza](https://soundza.com), casi todos hechos con su IA, y no van con la licencia de este repositorio: sus condiciones están en [`SOUNDZA-LICENSE.txt`](../../juego/ejemplo_web/sonidos/SOUNDZA-LICENSE.txt).
