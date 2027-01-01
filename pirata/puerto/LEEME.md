# La terraza del puerto

El sitio donde juega Barbabola, y sus letreros y doblones.

| Archivo | Para qué |
|---|---|
| `guia/` | Las imágenes que manda: cómo se ve jugando (`terraza_jugando.png`) y de lejos (`terraza_lejos.png`), y cada pieza suelta. `referencia_interfaz.jpeg` es de donde sale el estilo de los letreros. También `mesa_triverse.glb`, la mesa tal como salió de Triverse |
| `piezas.py` | Modela el barril, el cofre y el farol con números, y los deja en `piezas_taller.blend`: es el taller, con todo el detalle. `malla.py` son sus herramientas |
| `vetas.py` | Saca de la mesa la foto de sus tablas (`vetas.png`): es la madera de todo lo demás |
| `monedas.py` | Suelta las monedas dentro del cofre, con la física de Blender |
| `texturas.py` | El tablero, la piedra, el muro, el suelo, la fachada y la bandera. Deja el resultado en `texturas/` |
| `vista.py` | La vista del puerto en 360°, a partir de las imágenes de `arte/`: crea `juego/assets/puerto.jpg`. En `arte/textos.json`, con qué texto se pidió cada parte de la vista |
| `juego_piezas.py` | Aligera las piezas, les hornea el color, levanta la terraza y, con `mesa.py` y `vaso.py`, las deja en `piezas_juego.blend`, listas para el juego pero cada una en el centro, sin colocar. `horno.py` son las herramientas de hornear |
| `mesa.py` | La mesa: la suelda, la aligera, la encaja a su medida, le pone el tablero plano y hornea lo demás. Si queda algún agujero, se para. Para cambiar solo la mesa basta con ejecutar este (40 segundos) |
| `vaso.py` | Los vasos, como barriles pequeños: duelas, dos aros de acero con remaches y la tapa hundida. Para cambiar solo los vasos basta con ejecutar este (medio minuto) |
| `interfaz/` | Las piezas de la interfaz, tal como salieron de FLUX.3 Klein: letreros, tablero, contador, pergamino, monedas, rótulo y calavera. En `textos.json`, con qué texto se pidió cada una y de qué imagen parte |
| `letreros.py` | Les quita el fondo, les pone la sombra y las deja a su tamaño en `juego/ejemplo_web/arte/pirata/`. Con nombres detrás, solo hace esas |
| `doblones.py` | Dibuja los doblones de la mesa, su color y su relieve |
| `gente/` | Los retratos de quienes se acercan a chivarte dónde está la bola, tal como salieron de Krea 2, y los mismos cuatro por detrás (`_espalda`), de FLUX.3 Klein: son los mirones que te tapan los vasos. Cada uno, con la máscara de su fondo. En `textos.json`, con qué texto se pidió cada uno |
| `gente.py` | Les quita el fondo y los deja a su tamaño en `juego/ejemplo_web/arte/pirata/`; las cuatro espaldas van juntas y desenfocadas en `espaldas.webp`. Con nombres detrás, solo hace esos |
| `catalejo/` | Lo que se ve en la repetición, tal como salió de Krea 2: el aro del catalejo, ya ampliado al doble con SeedVR2, y el loro en sus dos posturas, mirando (`loro_mira`) y contándotelo (`loro_cuenta`). Cada uno, con la máscara de su fondo, y en `textos.json`, con qué texto se pidió |
| `catalejo.py` | Les quita el fondo, le abre el cristal al aro, le pone su sombra al loro y los deja en `juego/ejemplo_web/arte/pirata/`. Con nombres detrás (`aro`, `mira`, `cuenta`), solo hace esos |
| `fotos.py`, `grupo.py` | Fotos de las piezas, sin el juego. Las que hay están en `fotos/` |

## Cambiar algo
- **Casi todo** (dónde va cada cosa, la luz, las cámaras, un color, la forma de algo): en `../barbabola_completo.blend`, como se explica en [`../LEEME.md`](../LEEME.md). Los guiones de aquí solo hacen falta para rehacer una pieza desde el principio.
- **Llevar al juego una pieza rehecha con estos guiones:** `../completo.py trae puerto Mesa --exporta` (o `Vaso`, `Barril`...; sin nombres, todas). Cambia su forma en `barbabola_completo.blend`; el sitio y los materiales se quedan como estén, salvo con `--materiales`.
- **Cómo se vacían los cofres:** `juego/ejemplo_web/puerto.js`.
- **La forma de una pieza:** `piezas.py`. Después hay que ejecutar `monedas.py` (si es el cofre) y `juego_piezas.py`, y traerla.
- **Un modelo de Triverse:** viene partido por las costuras de su textura. Hay que soldar los vértices repetidos antes de aligerarlo; si no, cada trozo encoge por su lado y quedan grietas por las que se ve el fondo.
- **La terraza (muro, columna, barandilla):** está al final de `juego_piezas.py`, en metros del juego.
- **Los letreros:** dónde va cada uno y su tamaño, en `juego/ejemplo_web/pirata.css`. Se estiran como un marco: las puntas, con sus nudos, no se deforman, y en los tableros altos la cuerda se repite. El tablero son dos imágenes: el marco, con el medio transparente, y la tabla de debajo, de una pieza. Para cambiar una pieza, sustituye su imagen en `interfaz/` (sobre un fondo gris claro y liso) y ejecuta `letreros.py`; si sus puntas miden otra cosa, cambia también los cortes en `pirata.css` (`--izq`, `--der` y `border-image`) y, si es el tablero, en `cartel.js`.
- **Los doblones:** el metal y la figura de cada valor, en `TIPOS`, al final de `doblones.py`; su tamaño en la mesa, en `TALLAS`, en `juego/ejemplo_web/doblones.js`.
- **La gente:** para cambiar un retrato, sustituye su imagen y su máscara en `gente/` y ejecuta `gente.py`. La figura tiene que llegar hasta abajo y mirar hacia la izquierda, porque sale por la esquina derecha. Su luz en el juego, en `#gancho img`, en `pirata.css`; los nombres y lo que dicen, en `frases.js`. Las espaldas van en imágenes de 1024 × 1024, con la cabeza centrada; cuánto ocupan en la pantalla y su luz están en `estorbos.js` (`ESPALDAS`).
- **El loro y el catalejo:** sustituye su imagen y su máscara en `catalejo/` y ejecuta `catalejo.py`, que escribe lo que mide cada una. Dónde van y cuánto ocupan, en `juego/ejemplo_web/catalejo.js` (`POSTURAS` y `HUECO`). El aro tiene que verse de frente, redondo y con el cristal en el centro, porque gira al enfocar; el loro que mira, hacia la derecha; el que lo cuenta puede llegar cortado por abajo.
- **La vista del puerto:** cambia `arte/placa.png` (y `derecha.png` e `izquierda.png`, que la continúan) y ejecuta `vista.py`. La costa que se ve al girar la cámara hacia la derecha es `arte/lejos.png`: si cambias lo anterior, `vista.py lienzo` prepara la imagen de la que tiene que partir la nueva. Hacia la izquierda no hay nada más que el mar, porque lo tapa el muro.

Los `.py` de Blender se ejecutan sin ventana con `../calculo/bl.ps1`; `texturas.py`, `vista.py`, `letreros.py`, `doblones.py`, `gente.py` y `catalejo.py`, con un Python que tenga numpy, scipy y Pillow (aquí, el de ComfyUI).

## Lo que no se puede mover
- El tablero está a la altura de siempre (−0,3413 m) y su canto del lado del pirata, en el mismo sitio (0,1967 m por delante de él): los movimientos cuentan con eso.
- Los vasos de madera tienen la misma forma que los rojos: los dedos están calculados para ella.
- La cámara puede girar entera alrededor de la mesa, hasta 2,4 m. El muro queda más lejos; la barandilla, más baja que la cámara; y los cofres y barriles desaparecen si la cámara va a atravesarlos.

## De dónde sale
- La mesa es un modelo creado con [Triverse](https://triverse.ai) (IA) y modificado: con el plan gratis lleva licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), como el pirata. Las tablas de cofres, barriles y vasos salen de ella.
- Las imágenes de `guia/` están hechas con IA: las de la terraza (`terraza_jugando.png` y `terraza_lejos.png`), con Nano Banana, de Google; las demás, con ChatGPT.
- La vista del puerto, el muro, el suelo y la fachada se hicieron a partir de ellas en este equipo, con FLUX.3 Klein; las nubes, con Krea 2.
- Los letreros, el pergamino, el contador, el rótulo y las monedas de los botones los hizo FLUX.3 Klein en este equipo, a partir de `guia/referencia_interfaz.jpeg`, una imagen hecha con ChatGPT.
- Los retratos de la gente los hizo Krea 2 en este equipo, solo a partir de texto; sus espaldas, FLUX.3 Klein a partir de los retratos. El fondo lo quitó BiRefNet. Son personas inventadas.
- El loro y el aro del catalejo los hizo Krea 2 en este equipo, solo a partir de texto; SeedVR2 amplió el aro al doble y BiRefNet quitó los fondos.
- Las letras son [Lilita One](https://fonts.google.com/specimen/Lilita+One), de Juan Montoreano, y [Baloo 2](https://fonts.google.com/specimen/Baloo+2), de Ek Type, las dos con licencia SIL OFL 1.1. De Baloo 2 van solo los signos que hacen falta. Sus licencias están junto a ellas, en `juego/ejemplo_web/arte/pirata/`.
- El barril, el cofre, el farol, las monedas, la barandilla, la bandera, los vasos y los doblones de la mesa los hacen los guiones.
