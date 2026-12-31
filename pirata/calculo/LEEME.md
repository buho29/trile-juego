# Cómo se ha hecho el pirata

Guiones de trabajo: no están pensados para leerlos de corrido, pero funcionan desde aquí. Lo que depende del equipo está en `entorno.ps1`. Hacen falta Blender 5.3 (con el complemento MPFB), un Python con numpy, scipy y torch, y Node.

| Orden | Qué hace | Tarda |
|---|---|---|
| `rehaz.ps1` | Monta `pirata.blend` y `juego/assets/pirata.glb` con lo ya calculado | 20 s |
| `rehaz.ps1 -datos` | Antes repasa el cuello, el esqueleto, los movimientos, las manos y los materiales (`cuello.py`, `datos.py` y `piezas.py`). Necesita lo que deja `-todo` en `r/` | 15 s |
| `rehaz.ps1 -todo` | Lo rehace desde el principio, menos los agarres y los caminos | 3 min |
| `manos.ps1` | Busca otra vez los agarres. Cambia algo en cada búsqueda: después hay que repasar los caminos | varios minutos |
| `caminos.ps1` | Afina por dónde van las manos vacías para que no den en nada | 1 min por vuelta |
| `foto.ps1 pruebas/g_rostro.js rostro 5` | Hace fotos dentro del juego (`r/h_rostro.jpg`): aquí, todas sus caras | 40 s |

## Los pasos
1. **Imágenes y modelos** (`arte/`): `krea.mjs` y `klein.mjs` hacen las imágenes en ComfyUI; con ellas, Triverse hizo los tres modelos de `arte/web/` (`cuerpo`, `sonrisa` y `risa`). `web_lee.py` los lee y `web_prep.py` les saca el color y los pone en su sitio (`r/web_sitio.json`).
2. **Mano**: `base.py` saca el cuerpo de MPFB; `mano.py` y `mano_datos.py` le hacen manos de dibujo (cortas, anchas y gordas; `FORMA`, en `mano_datos.py`).
3. **Agarres**: `conjunto.py` coloca muñeca y dedos sobre el vaso y cierra dos dedos con la bola, contra la piel de verdad; `tapa.py` junta esos dos dedos para que la bola no se vea desde enfrente; `mesa.py`, `mesa_puno.py` y `recoge.py`, las manos en la mesa y el paso intermedio.
4. **Movimientos**: `retarget.py` lleva los captados (`juego/fuente/movimientos.json`) a estas manos y `codos.py` elige por dónde va el codo.
5. **Brazos**: `brazo_malla.py` y `brazos_color.py`.
6. **Ropa** (`ropa.ps1`; con `-tronco`, solo el chaleco, en 1 min): `web_cuerpo.py` coloca el cuerpo y `ropa.py` lo corta en tronco, mangas y piernas a la medida del esqueleto.
   - `correa.py` hace lo que el pelo tapaba en el modelo: la correa por encima del hombro, con un trozo de la que se ve en la espalda, y el cuero de alrededor. También quita las sombras del pelo.
   - `aligera.py`, `ropa_reparte.py`, `cartas.py` y `desdobla_z.py` dejan el tronco en 28.000 caras, con la textura en zonas grandes. `viste.py` lo pinta con la textura original del modelo (4096 píxeles): `detalle.py` busca qué cae justo en cada píxel. Antes se llevaba un solo color por punto y salía borroso.
   - `mangas.py` hace las mangas, con su tela, y el cordón de las sisas. Las piernas van con `desdobla.py`, `hornea_np.py` y `colores.py`.
   La piel del escote no va con la ropa: `ropa.py` la aparta en `r/ro_escote.npz` para `cuello.py`.
7. **Cabeza** (`cabeza.ps1`), toda sacada de los dos bustos:
   - `web_cabeza.py` separa la cabeza de la ropa; `web_corta.py` abre el ojo y la boca por su filo (puntos marcados a mano en `refs.py`); `web_zonas.py` y `aligera_z.py` la aligeran, menos junto al ojo y los labios.
   - `web_risa.py` lleva la cara que sonríe a la forma de la que ríe: la diferencia es el gesto `rie`. `web_gestos.py` calcula los demás, el interior de la boca y la lengua. `web_ver.py` hace una vista previa.
   - Cada expresión está copiada de una imagen de `arte/caras/`, que cuadra al milímetro con el modelo. En `marcas.py` está apuntado, en milímetros, dónde queda cada línea (labios, bigote, barba, cejas, correa y parche); `web_lineas.py` las lleva allí y estira la piel detrás. Para cambiar una cara, se tocan sus marcas.
   - `dientes.py` hace la dentadura, y dice dónde se pone con cada gesto.
   - `cartas.py` y `desdobla_z.py` reparten la textura en zonas grandes, y `web_piezas.py` la pinta y prepara las piezas. Si una zona se pisa a sí misma, se parte en dos; aun así, avisa de lo que se solape: en la cara tiene que salir casi cero.
   - Se trabaja en espejo, con el parche a su izquierda; `web_piezas.py` le da la vuelta al acabar.
   - La cabeza se monta inclinada como su hueso, que en reposo mira 16° hacia abajo (`QH`, en `web_piezas.py`). Si se monta recta, el juego le levanta la nariz y le hunde el iris.
8. **Cuello** (`cuello.py`), después de la ropa y la cabeza: una sola piel desde el escote hasta debajo de la barba. Es un mapa de radios alrededor del cuello; lo conocido (el escote, el filo de la barba y la piel de debajo de las orejas) se une sin arista y queda siempre por debajo de la camisa. También aparta la camisa por donde pasa la barba al agacharse (`r/ropa_abierta.npz`).
9. **Montaje**: `datos.py`, `piezas.py` y `montar.py`.

## Comprobaciones
En `pruebas/`, con el juego empaquetado y Chrome sin ventana ni sonido. Se lanzan desde aquí: `node pruebas/lanza.mjs pirata medio pruebas/seve.mjs . 9540 Right`.

- `mide.mjs` (partes 0 a 4) y `junta.mjs`: cuánto se mete la piel en los vasos, en la mesa y en el otro brazo.
- `roce.mjs` (partes 0 a 2): si las manos o las mangas llegan a la cabeza.
- `seve.mjs`: desde dónde se ve la bola robada. `saltos.mjs`: si algo salta de un fotograma a otro.
- `miradas.mjs`: cómo está girada la mano que lleva la bola (lo usa `tapa.py`). `planos.mjs`: busca los planos cortos del tutorial.
- `fotos.mjs` con un `g_*.js`: fotos con la cámara donde se quiera. `g_rostro.js`, todas sus caras en una hoja; `g_vivo.js`, algunos gestos según los hace; `g_cerca.js`, ojo y boca de cerca, gesto a gesto.
- `motas.py`: si alguna cara va a salir con motas negras, y de qué puntos son.

## Imágenes de partida
- `caras/`, nueve expresiones de guía para los gestos: FLUX.3 Klein, semilla 101, 6 pasos, 0,55 megapíxeles, a partir de `busto_sonrisa.png`. Los textos, en `arte/caras.mjs`.
- `cuerpo.jpg`, 1280 × 1024, semilla 11: «Full body of a cheerful stocky pirate captain standing in a perfect T-pose, both arms stretched straight out horizontally to the sides, open hands with the palms facing down, legs slightly apart, seen exactly from the front. Big head with a dark brown tricorne hat with gold trim, red bandana, black beard, black eyepatch, long curly black hair. He wears a cream linen shirt with an open collar and puffy sleeves rolled up above the elbows, a dark brown leather vest with gold buttons and gold trim, a diagonal leather strap with a big gold buckle across the chest, a wide red sash at the waist, brown striped trousers and tall brown leather boots. Bare thick forearms. Stylized 3D animated family movie character, Pixar style, soft sculpted shapes, exaggerated appealing proportions, big head, high quality 3D render, subsurface skin, clean smooth surfaces. Plain flat light grey background, soft even studio lighting without harsh shadows, everything in sharp focus, nothing cropped.» (Krea 2)
- `busto_riendo.png`, FLUX.3 Klein, semilla 101, 16 pasos, a partir de la cabeza de `cuerpo.jpg` (el cuadrado de 392, 0 a 892, 500, ampliado a 1024), con margen añadido arriba: «The exact same animated pirate captain from <ref_image_0>, same character design, now laughing out loud with his mouth wide open. Head and shoulders portrait seen exactly from the front, head straight, looking at the camera, same framing. A huge joyful belly laugh: the jaw is dropped and the mouth is wide open, showing a clean row of white upper teeth, a row of lower teeth, a dark mouth interior and a rounded pink tongue resting at the bottom. The lips are clearly visible all around the open mouth, the curled black moustache lifts above the upper lip and the thick black beard follows the lowered jaw. Raised rosy cheeks, one large expressive brown eye fully open and sparkling with a thick raised black eyebrow, the black leather eyepatch over the other eye on the left side of the image. Same big round nose, same brown leather tricorne hat with gold trim, same red bandana, same long curly black hair, same open cream linen shirt with a matte fabric collar, same brown leather vest and diagonal strap. Stylized 3D animated family movie character, soft sculpted shapes, smooth matte skin, high quality 3D render, soft even studio lighting without harsh shadows, plain flat light grey background, everything in sharp focus.»
- `busto_sonrisa.png`, FLUX.3 Klein, semilla 101, a partir de `busto_riendo.png`. La barba salía larga y se acortó deformando la imagen: «The exact same animated pirate captain from <ref_image_0>, same character design, same camera, same framing and same size in the image, now with his mouth completely closed in a warm, charming, relaxed smile. Head and shoulders portrait seen exactly from the front, head straight, looking at the camera. The jaw is closed and raised to its natural resting position, the lips are pressed gently together in a wide closed-mouth smile with the corners turned up, both lips clearly visible between the moustache and the chin, no teeth visible, no open mouth. The beard is exactly the same as in <ref_image_0>: same full thick black beard, same width, same length, same smooth combed strands, same pointed tuft under the lower lip, same black moustache joined to the beard at both sides, now simply raised with the closed jaw. Relaxed smooth rosy cheeks, one large expressive brown eye fully open, thick black eyebrow, the black leather eyepatch over the other eye on the left side of the image. Same big round nose, same brown leather tricorne hat with gold trim, same red bandana, same long curly black hair, same open cream linen shirt with a matte fabric collar, same brown leather vest and diagonal strap. Stylized 3D animated family movie character, soft sculpted shapes, smooth matte skin, high quality 3D render, soft even studio lighting without harsh shadows, plain flat light grey background with empty space above the hat, everything in sharp focus.»

