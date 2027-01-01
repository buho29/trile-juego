# Trile

Juego de trileros en 3D para el navegador. Barbabola, un pirata, mezcla los vasos en la terraza de una taberna; a veces hace trampas, y tú tienes que encontrar la bola.

**[Jugar](https://buho29.github.io/trile-juego/)**

![Barbabola, con los tres vasos en la mesa, los cofres detrás y su loro en la barandilla](captura.jpg)

## Probarlo en tu equipo
Descarga el repositorio («Code», «Download ZIP») o clónalo. Hace falta [Node.js](https://nodejs.org) y nada más: no hay que instalar ni compilar.

    cd juego
    node servidor.js

y abre http://localhost:5173/ejemplo_web/. Los cambios se ven al recargar la página.

Para tener el juego en un solo archivo que se abra con doble clic, sin servidor ni internet: `node empaquetar.js` crea `pirata.html` (50 MB).

## Qué hay
| Carpeta | Qué es |
|---|---|
| [`juego/ejemplo_web/`](juego/ejemplo_web/) | El juego: código, estilos, imágenes ([`arte/`](juego/ejemplo_web/arte/)) y sonidos ([`sonidos/`](juego/ejemplo_web/sonidos/)) |
| [`juego/assets/`](juego/assets/) | Los modelos que carga: Barbabola (`pirata.glb`), la terraza (`puerto.glb`) y el loro (`loro.glb`), con la vista del puerto en 360° (`puerto.jpg`) |
| [`juego/fuente/`](juego/fuente/) | Los movimientos de las manos, con los vídeos y las capturas de donde salen ([`captura/`](juego/fuente/captura/)) |
| [`pirata/`](pirata/) | De dónde sale todo: `barbabola_completo.blend`, con el juego entero para cambiarlo en Blender, las texturas, la terraza (`puerto/`), la voz (`voz/`) y los guiones con los que se hizo (`calculo/`) |

[`juego/LEEME.md`](juego/LEEME.md) explica las reglas y cómo funciona por dentro; [`pirata/LEEME.md`](pirata/LEEME.md), cómo cambiar en Blender a Barbabola y todo lo que hay en la terraza.

## Licencias
- **Código** (`.js`, `.mjs`, `.py`, `.ps1`, `.html` y `.css`): © 2026 buho29, licencia [MIT](LICENSE). Puedes usarlo, cambiarlo y venderlo si conservas ese aviso. **Cubre solo el código**, no los modelos, las imágenes ni los sonidos; lo de otros lleva su propia licencia:
- **Barbabola, su mesa y el loro:** modelos creados con [Triverse](https://triverse.ai) (IA), licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), modificados.
- **Sonidos y voz:** de [Soundza](https://soundza.com). No van con la licencia de este repositorio: solo se pueden usar como parte de este juego, forks incluidos. Las condiciones están en [`SOUNDZA-LICENSE.txt`](juego/ejemplo_web/sonidos/SOUNDZA-LICENSE.txt).
- **Three.js:** MIT. **Tipografías** Cuprum, Lilita One y Baloo 2: SIL OFL 1.1.

El detalle, con las imágenes y las herramientas de IA usadas, está en «Licencias», en [`juego/LEEME.md`](juego/LEEME.md), y en los créditos del juego (el botón «?» del menú).
