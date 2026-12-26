# Trile: material para el juego

## Probar el ejemplo
Doble clic en `trile.html`. Lleva todo dentro (modelo, código, imágenes, tipografía y Three.js): no necesita servidor, internet ni los demás archivos.

Arrastra para mover la cámara y usa la rueda (o pellizca) para acercarte, también mientras mezcla. Un clic sin arrastrar elige vaso.

Teclas: `1` `2` `3` eligen vaso (de izquierda a derecha, tal como los ves), `T` acusa, `C` centra la cámara, `M` quita el sonido, `F` muestra u oculta los fotogramas por segundo, `D` abre el panel de pruebas, `Esc` pausa y `Intro` pasa a la ronda siguiente. El récord se guarda en el navegador.

La barra de arriba a la derecha es el volumen general; también está en la pausa (en un móvil en vertical, durante la partida solo ahí). El juego recuerda dónde la dejas.

La primera vez que juegas sale un tutorial de unos 40 segundos: enseña a cámara lenta y de cerca cómo roba la bola con cada mano. Se salta con el botón o con `Intro`, y se puede volver a ver en el menú, en «Cómo se juega».

A veces Remy hace trampas: al acabar un cruce inclina el vaso, saca la bola por detrás y se la guarda en una mano. Con la derecha la coge en el momento; con la izquierda la deja detrás del vaso y la recoge al soltarlo. Desde enfrente casi no se ve; desde un lado o por detrás, sí. Muchas veces dobla los dedos de una mano, o de las dos, sin tener nada: ver dos dedos doblados no significa nada.

- Si lo pillas, pulsa «¡Trampa!». Subes de nivel, y si ha sido mientras movía los vasos ganas además un comodín.
- Si pierdes (fallas el vaso, la tenía él o le acusas sin razón) vuelves al nivel 1. Con un comodín, se gasta y sigues en el mismo nivel.

### Panel de pruebas
Con la tecla `D` se abre un panel con barras para la velocidad, el número de cambios y los engaños.

- «Ver la mezcla» enseña en bucle la mezcla del nivel que elijas, sin jugar. La velocidad cambia mientras mueves la barra; el número de cambios y los engaños, en la vuelta siguiente.
- «Jugar este nivel» empieza una ronda de verdad en ese nivel. Después de usar el panel no se guardan récords, hasta volver al menú con los valores de fábrica.
- «Tutorial» vuelve a poner el tutorial.
- La pestaña «Efectos» tiene trece cosas que estorban la vista (bebidas, drogas y accidentes del bar), cada una con su barra de fuerza. Pulsar el nombre la pone al 70 % o la quita, y se pueden mezclar. Se van cuando Remy suelta el último vaso, para que elegir sea limpio, y vuelven en la ronda siguiente. El juego no las usa por su cuenta.
- «Que Remy invite a una copa», en esa misma pestaña, enseña la invitación: Remy te sirve una cerveza, un chupito o una absenta y eliges «Beber» (`B`) o «No, gracias» (`N`). Si bebes, juegas esa ronda con el efecto de la copa, y si la ganas te llevas un comodín. Cada copa de la misma racha pega más; las vacías se quedan a un lado de la mesa hasta que pierdes.
- De momento las copas solo salen desde el panel. Para que Remy invite en las partidas cuando vas ganando, sube «Te invita» (`copa` en `ajustes.js`), que ahora está a 0. «Tras ganar» son las rondas seguidas que hay que llevar ganadas. Al subirlo aparece también la explicación en «Cómo se juega».
- «Foto con flash» y «Apagones» dan cambios bruscos de luz. Si acaban en el juego, conviene avisar de ello y poder quitarlos, por la epilepsia fotosensible.
- Los cambios duran hasta cerrar la pestaña del navegador. Para dejar fija la dificultad: «Copiar valores», pega lo copiado encima de todo `ejemplo_web/ajustes.js` y vuelve a empaquetar.
- Antes de publicar el juego, pon `DEV = false` en `ajustes.js`: así los jugadores no pueden abrirlo.

Si cambias algo de `ejemplo_web/` o `assets/trile.glb`, vuelve a crearlo desde esta carpeta `juego`:

    node empaquetar.js

Para ver los cambios sin empaquetar cada vez: `node servidor.js` y abre http://localhost:5173/ejemplo_web/ (el `index.html` de esa carpeta sí necesita el servidor).

## Qué hay
| Carpeta o archivo | Para qué |
|---|---|
| `trile.html` | El juego de ejemplo entero en un solo archivo. Lo crea `empaquetar.js`: no lo edites a mano |
| `assets/trile.glb` | Todo el modelo con sus 13 movimientos. Es lo que carga el juego (Three.js, Babylon, Godot, Unity con glTFast, Unreal) |
| `assets/trile.json` | Medidas, posiciones de los sitios y tiempos de cada movimiento |
| `assets/trile.blend` | Lo mismo para tocarlo en Blender (cada movimiento es una pista NLA, silenciada) |
| `ejemplo_web/` | Juego mínimo que funciona. `trile.js` maneja el modelo, `enlaces.js` une los movimientos, `camara.js` mueve la cámara (límites y suavidad, al principio del archivo), `trampa.js` calcula el robo de la bola y cómo la enseña, `dedos.js` separa al cargar los dedos que se atravesaban, `main.js` son las reglas, `ajustes.js` los números de la dificultad, `tutorial.js` el tutorial (planos de cámara, velocidades y textos), `dev.js` el panel de pruebas, `efectos.js` los efectos que estorban la vista (cada uno es una receta corta, al principio del archivo) y `copas.js` las copas: cómo son, el gesto de Remy al servirlas y el trago |
| `ejemplo_web/` (aspecto) | `index.html` y `estilo.css` son las pantallas; `interfaz.js` pinta marcador, mensajes y naipes; `escena.js` pone la luz, el bar, el tapete y la mesa; `sonido.js` calcula todos los sonidos (no hay archivos de audio); `gorro.js` le pone a Remy el gorro de Navidad, con su pelusa, y le aplasta el pelo de debajo (sitio, tamaño e inclinación, al principio del archivo) |
| `ejemplo_web/arte/` | Logo, naipe del comodín, fondo de 360°, tapete y su relieve, el gorro en 3D (`gorro.glb`) y la tipografía Cuprum. Para cambiar una imagen, sustitúyela con el mismo nombre y vuelve a empaquetar |
| `fuente/` | Con lo que se ha generado. El juego no lo necesita |

## Movimientos (velocidad 1, 24 fotogramas por segundo)
| Nombre | Duración | Qué hace |
|---|---|---|
| `reposo` | 3 s, en bucle | Manos quietas en la mesa |
| `cruce_AB`, `cruce_BA` | 4,1 s | Cambia A y B; el segundo gira al revés |
| `cruce_BC`, `cruce_CB` | 4,0 s | Cambia B y C |
| `cruce_AC`, `cruce_CA` | 4,2 s | Cambia A y C |
| `levantar_A`, `_B`, `_C` | 1,7 s | Coge el vaso y lo deja en alto |
| `bajar_A`, `_B`, `_C` | 1,7 s | Lo baja, lo suelta y vuelve a reposo |

- `reposo` y los cruces empiezan y acaban en la misma postura: se encadenan en cualquier orden, sin mezclar.
- Después de `levantar_X` va siempre `bajar_X`.
- El ejemplo web no pasa por el reposo entre movimientos: corta cada uno cuando los vasos se paran y `enlaces.js` calcula cómo van las manos de un vaso al siguiente. Solo descansan al llamar a `reposo()`, antes de preguntar. Las manos vacías llevan la misma velocidad y aceleración que cuando mueven los vasos: `dura` pone los fotogramas según lo largo del camino (menos fotogramas, manos más rápidas) y `FORMA` es la forma del arco para cada caso. Los números de `FORMA` están calculados para que las manos no se toquen ni den en los vasos; si se cambian, hay que volver a mirarlo. Coger los vasos desde el reposo y soltarlos también sale de `enlaces.js` (`VACIAS`, en `trile.js`, es su velocidad mínima).
- La trampa tampoco usa movimientos del GLB: `trampa.js` la calcula sobre los cruces. Los números de la dificultad (velocidad, cambios por ronda, cuántos mueven la bola, robos y su tope de velocidad, faroles y copas) están en `ajustes.js`, cada uno con su explicación. En `main.js`, `NAVIDAD` son los días en los que Remy lleva el gorro (del 20 de diciembre al 8 de enero, según el reloj del equipo).
- En pausa, o con las reglas abiertas, no se calcula ni se dibuja nada y el audio se para: ver `parar` en `main.js`.
- Los enlaces no están en el GLB: en otro motor hay que copiar lo que hace `enlaces.js` o usar los movimientos enteros, con reposo.
- `dedos.js` corrige los dedos en el momento, sin tocar el GLB. En otro motor los dedos de `trile.glb` siguen como estaban.
- Para subir la dificultad, sube la velocidad de reproducción (el ejemplo va de 7 a 17; se cambia en `ajustes.js`).

## Cómo funciona por dentro
- Objetos: `Remy` (esqueleto y ropa), `mesa`, `bola`, y `sitio_A`, `sitio_B`, `sitio_C`, cada uno con su vaso dentro (`vaso_A`...).
- A es la izquierda **de Remy**, B el centro y C su derecha. Para el jugador, sentado enfrente, A queda a la derecha.
- Los movimientos mueven los **sitios**. Al acabar un cruce, los sitios vuelven a su casa. Como los tres vasos son iguales, no se nota.
- Por eso el juego solo tiene que recordar en qué sitio está la bola:
  1. Al empezar un cruce, si la bola está en uno de los dos sitios, se cuelga de ese `sitio_`.
  2. Al acabar, se suelta en el otro sitio y se apunta la nueva letra.
  3. Al levantar un vaso la bola **no** debe colgar del sitio, o subiría con él.
- Los tres vasos deben ser siempre idénticos. Si les pones colores distintos, hay que cambiar también los colores al acabar cada cruce.
- Unidades en metros. En el GLB, `y` es arriba y Remy mira hacia `-z`.

## Volver a generar el modelo
`fuente/exportar_glb.py`, ejecutado con Blender, lee `../trile_completo/trile_completo.blend` y `fuente/movimientos.json` y crea de nuevo `assets/trile.blend` y `assets/trile.glb`. Sobrescribe los dos.

## Licencias
Three.js es MIT (`ejemplo_web/lib/LICENSE`). La tipografía Cuprum, de Jovanny Lemonad, es SIL OFL 1.1 (`ejemplo_web/arte/Cuprum-OFL.txt`; hay que repartirla con ese texto). Las imágenes de `arte/` están generadas con ComfyUI en este equipo (Krea 2 y CHORD), y el gorro también (Pixal3D), a partir de una foto de un gorro: mira las condiciones de esos modelos y de la foto antes de publicar o vender el juego.

Remy viene de Mixamo (condiciones consultadas el 25-12-2026: [FAQ de Mixamo](https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html), [condiciones generales de Adobe](https://www.adobe.com/legal/terms.html) y [mensaje del foro de Adobe](https://community.adobe.com/questions-696/mixamo-faq-licensing-royalties-ownership-eula-and-tos-589400)):
- Se puede publicar y vender el juego con Remy dentro, sin pagar ni citar a Adobe.
- No se puede repartir a Remy suelto, ni gratis, ni usarlo para entrenar modelos de IA.
- Por eso, para publicar el juego usa `trile.html`, que lo lleva todo dentro.

## Si sigues tú con el proyecto
Pide la carpeta completa, con `trile_completo/` y las demás `trile_...`, y que te la pasen en privado. Según el mensaje del foro, los archivos de Mixamo se pueden compartir entre los miembros del equipo de un proyecto, pero no con clientes ni con gente de fuera. Bájate además Remy de mixamo.com con tu propia cuenta de Adobe (es gratis).

No subas a un sitio público, como un GitHub abierto, nada que lleve a Remy:
- `assets/trile.glb`, `assets/trile.blend` y `assets/trile.blend1`
- `fuente/texturas/`
- en las carpetas `trile_...`, los `.blend`, `.blend1` y `.fbx`, y `trile_cruce/malla.npz`

El código, `fuente/movimientos.json` y `assets/trile.json` no llevan su malla ni sus texturas.

Qué necesitas según lo que quieras cambiar:
- Reglas, aspecto, cámara, sonido o trampas: `ejemplo_web/` y `assets/trile.glb`.
- El modelo o sus movimientos: también `trile_completo/trile_completo.blend`. Guarda una copia: no hay ningún script que lo rehaga entero desde el Remy original de Mixamo.
- Los scripts de `fuente/calculo/` y de las carpetas `trile_...` son los que se usaron para llegar hasta aquí. Tienen rutas fijas que hay que cambiar antes de ejecutarlos.
