# Trile

Juego de trileros en 3D para el navegador: Remy mezcla los vasos, a veces hace trampas y tú tienes que encontrar la bola.

**[Jugar](https://buho29.github.io/trile-juego/)**

También puedes descargar `index.html` y abrirlo con doble clic: lleva todo dentro y no necesita internet.

## Qué hay
- `index.html`: el juego empaquetado en un solo archivo.
- `juego/ejemplo_web/`: el código del juego.
- `juego/fuente/`: los movimientos y los scripts con los que se calcularon.
- [`juego/LEEME.md`](juego/LEEME.md): cómo funciona por dentro.

## Qué falta
Remy es un personaje de Mixamo (Adobe) y sus archivos no se pueden repartir sueltos. Por eso no están `juego/assets/trile.glb`, `trile.blend`, las texturas de Remy ni las carpetas `trile_...` que nombra el LEEME. Sin `trile.glb` no funcionan ni `empaquetar.js` ni la versión de `ejemplo_web/`; para jugar, usa `index.html`.

Tampoco está `juego/ejemplo_web/sonidos/`: los sonidos son de [Soundza](https://soundza.com) y no se pueden repartir sueltos. Van dentro de `index.html`.

## Licencias
Los componentes de terceros conservan su licencia. Están en «Licencias», en [`juego/LEEME.md`](juego/LEEME.md).
