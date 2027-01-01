# Trile: el juego por dentro

## Probarlo
`node servidor.js` y abre http://localhost:5173/ejemplo_web/. Hace falta [Node.js](https://nodejs.org), y nada más: no hay que instalar ni compilar. El `index.html` de esa carpeta no funciona con doble clic, porque los navegadores no dejan cargar módulos desde el disco.

Para tenerlo en un solo archivo que se abra con doble clic, sin servidor ni internet: `node empaquetar.js` crea `pirata.html`, con todo dentro.

Arrastra para mover la cámara y usa la rueda (o pellizca) para acercarte, también mientras mezcla. Un clic sin arrastrar elige vaso.

La primera vez que juegas eliges la dificultad (viene marcada la media) y después sale el tutorial. Hay tres modos:

| | Fácil | Medio | Difícil |
|---|---|---|---|
| Velocidad al empezar, y lo que sube por nivel | 4 y 0,5 | 5,5 y 0,75 | 7 y 1 |
| Cambios de vasos al empezar | 4 | 5 | 6 |
| Rondas en las que roba la bola | 35 % | 40 % | 45 % |
| Veces que se mira la mano al robarla | 60 % | 40 % | 20 % |
| Dinero que tiene Barbabola | 20.000 doblones | 50.000 doblones | 100.000 doblones |
| Lo máximo que puedes apostar por ronda | 20 veces la mínima | 20 veces la mínima | 15 veces la mínima |

También cambian la apuesta mínima, los faroles, la gente que se acerca a hablarte, los mirones y las gafas empañadas. Las invitaciones son iguales en los tres. La dificultad se cambia cuando quieras, en el mismo desplegable que el volumen o en la pausa, pero se empieza de cero: si tienes una partida a medias, avisa antes de cambiar. Lo que llevabas cuenta para el récord de su modo, si lo supera; una apuesta sin resolver, no. Cada modo tiene su récord.

Teclas: `1` a `4` eligen ficha al apostar y `P` te planta; `1` `2` `3` eligen vaso (de izquierda a derecha, tal como los ves), `T` acusa, `G` gasta un comodín, `C` centra la cámara, `M` quita el sonido, `F` muestra u oculta los fotogramas por segundo, `D` abre el panel de pruebas, `Esc` pausa e `Intro` repite la última apuesta y salta la repetición. El récord, lo más que te has llevado de una vez, y los logros se guardan en el navegador.

Arriba a la derecha hay un botón para la pantalla completa (en los iPhone no se puede y no sale) y otro que abre la dificultad y los volúmenes: el general, música, efectos (los vasos, las fichas, los botones, ganar y perder, lo que tomas), voces (Barbabola) y ambiente (las olas, las gaviotas y la gente de la terraza, y los vítores). Todo está también en la pausa; en un móvil en vertical, durante la partida, solo ahí. El juego recuerda dónde las dejas. La música y el ambiente empiezan al 70 %, para poder subirlos. Los navegadores no dejan sonar nada hasta el primer clic.

Empiezas con 100 doblones. Antes de cada ronda eliges cuánto te juegas: la mínima, un cuarto, la mitad o todo. Hay un tope por ronda, que sube con el nivel (en medio, 200 doblones en el nivel 1 y 2.900 doblones en el 10): si tienes más, la ficha «todo» pasa a ser «el tope», y el cuarto y la mitad son del tope. Lo que cobras de más por una copa o por pillarlo no tiene tope. Si aciertas, ganas otro tanto y subes de nivel; si fallas, pierdes lo apostado y sigues en el mismo nivel. Entre ronda y ronda, si tienes más que al empezar y más que tu récord, o algún logro sin guardar, puedes plantarte y llevártelo (pide confirmación). La partida acaba ahí, o cuando te quedas sin nada, o cuando le ganas a Barbabola todo lo que tiene. Al final sale la cuenta de la taberna, con lo que ha pasado y con quién iba compinchado con Barbabola. El récord solo cuenta si te plantas, si dejas a Barbabola sin nada o si dejas la partida para empezar otra o cambiar de dificultad; el juego lo explica la primera vez que puedes plantarte, en «Cómo se juega» y en la cuenta, si te despluma. En «Cómo se juega» se puede borrar el del modo en que estás.

Hay doce logros, que son un premio menor para animarte a plantarte. Se ganan jugando, pero se guardan solo cuando cuenta el récord: si Barbabola te despluma, pierdes los que hubieras ganado en esa partida. Son chapas de botella, de cobre si lo has conseguido en fácil, de plata en medio y de oro en difícil; si lo repites en un modo más difícil, mejora, y en uno más fácil no cuenta. No dan ninguna ventaja.

| Logro | Cómo se gana |
|---|---|
| Buen ojo | Acierta 4 rondas seguidas |
| Te he visto | Pilla a Barbabola haciendo trampas |
| Invita la casa | Gana después de tomarte lo que te ofrece |
| A mí no me lías | Acierta cuando te han dicho mal dónde está |
| Con las manos en la masa | Píllalo mientras mueve los vasos |
| Todo o nada | Juégate todo lo que tienes, 500 doblones o más, y gana |
| Pelotazo | Gana 1.000 doblones en una ronda |
| Por los pelos | Que te salve un comodín cuando no te queda nada |
| Barra libre | Gana con 2 tragos en la misma racha |
| Parroquiano | Llega al nivel 10 |
| Remontada | Baja a 25 doblones o menos y llega a 500 doblones |
| Banca rota | Deja a Barbabola sin nada |

Los que llevas sin guardar salen al lado del nivel, y «Me planto» dice cuántos son. La colección entera, con lo que hay que hacer en cada uno, está en «Logros», en el menú y en la pausa; ahí también se pueden borrar. Si dejas la partida con todo lo que tenías apostado y sin haber acertado, se pierden, para que salir no sirva de escapatoria.

La partida se guarda sola en el navegador, y al volver el menú ofrece «Seguir»: nivel, dinero, comodines, logros sin guardar, lo que has bebido y su efecto, las copas vacías y la gente del puerto. Se apunta al ir a apostar, al poner la ficha, al beber y en cuanto se sabe el resultado, así que da igual cómo salgas. Si sales con una apuesta en la mesa, al volver Barbabola mezcla otra vez con esa misma apuesta; si ya habías fallado, has fallado. Las partidas que empieza el panel de pruebas no se guardan ni tocan la guardada.

El tutorial de la primera vez dura unos 40 segundos: enseña a cámara lenta y de cerca cómo roba la bola con cada mano. Se salta con el botón o con `Intro`, y se puede volver a ver desde la pausa o en «Cómo se juega»; si estabas jugando, al acabar sigues donde ibas.

A veces Barbabola hace trampas: al acabar un cruce inclina el vaso, saca la bola por detrás y se la guarda en una mano. Con la derecha la coge en el momento; con la izquierda la deja detrás del vaso y la recoge al soltarlo. Desde enfrente casi no se ve; desde un lado o por detrás, sí. Muchas veces dobla los dedos de una mano, o de las dos, sin tener nada: ver dos dedos doblados no significa nada.

- Si lo pillas, pulsa «¡Trampa!». Cobras el doble, y si ha sido mientras movía los vasos ganas además un comodín.
- A veces los ojos se le van a la mano en la que tiene la bola. Otras veces se la mira sin tener nada.
- Si pierdes (fallas el vaso, la tenía él o le acusas sin razón), un comodín te devuelve la apuesta. El juego pregunta si lo gastas o lo guardas; si te has quedado sin nada, se gasta solo.

El loro del puerto está posado en la barandilla. Mientras no hay nada en juego se entretiene: ladea la cabeza, se acicala, aletea, baila. Desde que Barbabola enseña la bola hasta que eliges se queda casi quieto, y no da pistas, porque no sabe dónde está. Si aciertas, lo celebra; si pierdes, saca el catalejo. Grazna, gorjea y se le oyen las alas. Cuando Barbabola acaba de hablar, a veces le remata la frase (`DEL_LORO`, en `frases.js`; cuántas veces, `loro`, en `ajustes.js`), y en la repetición dice lo que pone en su bocadillo. Nunca habla encima de él ni con los vasos en marcha.

Al perder se repite la jugada, tal como la ha visto él por ese catalejo: cómo te robó la bola, en qué cambio se te fue el vaso (el último en que se cruzaron el bueno y el que elegiste) o que solo fingía. Dura entre cinco y nueve segundos y se puede saltar. Con la derecha, la bola se ve muy poco: ahí se para un momento, para que dé tiempo a verla. Va sin el roce de los vasos: solo suena el rotulador, con la música y el puerto de fondo.

Desde el nivel 2, a veces se acerca alguien a decirte dónde está la bola. En cada partida hay tres personas de cuatro (Paco, La Juani, El Rizos y Don Anselmo), y una o dos van con Barbabola. Quien te ayuda acierta casi siempre, aunque no siempre ve si Barbabola ha robado la bola. Quien va con él miente más cuanto más te acercas a lo máximo que podías jugarte, y nunca lo descubre. Al lado de su nombre sale si acertó las otras veces. A Barbabola a veces se le nota: guiña un ojo a los suyos, y le destella el diente de oro, y pone mala cara a los demás.

Si ganas dos rondas seguidas, Barbabola empieza a invitarte antes de enseñarte la bola: un ron, un chupito, una absenta, un café, unas setas, un somnífero o una pastilla. Lo aceptas (`B`) o dices «No, gracias» (`N`), y entonces te enseña dónde empieza la bola. Si lo tomas, juegas toda la ronda viendo peor, y si la ganas cobras el doble y te llevas un comodín. Cada cosa que tomas en la misma racha pega más. Lo que queda (vasos, taza, frasco) se queda a un lado de la mesa hasta que pierdes. La absenta hace ver vasos que no existen: si un vaso se mueve sin que lo lleve ninguna mano, es falso.

Al subir de nivel hay también sorpresas, sin que nadie te pregunte. Los niveles son los del modo fácil; en los otros empiezan antes:
- Desde el nivel 4, la gente se acerca a mirar mientras mezcla. Al principio solo asoman por abajo; en cada nivel te tapan los vasos un poco más. Gira la cámara para ver por un lado, o acércate. Desde el nivel 8 vienen de dos en dos.
- Desde el nivel 5, a veces Barbabola te echa el aliento antes de enseñarte la bola y te empaña las gafas. Se limpian pasando por encima el ratón o, en un móvil, el dedo; si no, no verás bien dónde empieza la bola.

Hay como mucho una por ronda, ninguna si has tomado algo, y nunca tapan el momento en que Barbabola roba la bola: ahí los mirones se apartan y las gafas se desempañan un momento. Cuando no roba pasa lo mismo en algún cambio, así que no lo delata. No dan comodín. La primera vez que sale cada una, el juego la explica y espera unos segundos a que te la quites de encima.

### Panel de pruebas
Con la tecla `D`, o con el botón «Pruebas» en un móvil, se abre un panel con ocho pestañas: «Dificultad» (velocidad, número de cambios y engaños), «Apuestas», «Gancho», «Barbabola», «Invitaciones», «Sorpresas», «Efectos» y «Logros».

- El botón «Pruebas» solo sale, en el menú y en la pausa, si la dirección acaba en `#dev` (por ejemplo, `https://buho29.github.io/trile-juego/#dev`). Con el móvil en vertical el panel ocupa la mitad de abajo y en horizontal va a la derecha; en los dos casos la imagen se corre para que se sigan viendo los vasos.
- Arriba se elige el modo de dificultad. Lo que tocas vale solo para ese modo, menos las invitaciones y el límite de fps, que son iguales en los tres. Aquí se cambia sin empezar de cero, para comparar; si estabas jugando una partida de verdad, desde entonces es de prueba y la guardada se queda como estaba. «Ver la pregunta del principio», en la pestaña «Dificultad», enseña otra vez la elección del primer día.
- «Ver la mezcla» enseña en bucle la mezcla del nivel que elijas, sin jugar. La velocidad cambia mientras mueves la barra; el número de cambios y los engaños, en la vuelta siguiente.
- «Jugar este nivel» empieza una partida de verdad en ese nivel, con dinero para cinco apuestas mínimas como poco. Después de usar el panel no se guardan récords ni logros, hasta volver al menú con los valores de fábrica.
- «Simular una victoria» salta al final de la partida como si acabaras de dejar sin nada a quien reparte, con su cuenta, su sello y su confeti. No se guarda nada.
- «Límite de fps», encima de las pestañas, dice cuántos fotogramas por segundo se dibujan como mucho, de 10 en 10; a 0, sin límite. El juego va a la misma velocidad, y con el límite puesto se siguen guardando récords y logros.
- «Tutorial» vuelve a poner el tutorial.
- La pestaña «Apuestas» dice con cuánto empiezas, cuánto tiene Barbabola, la apuesta mínima, el tope por ronda (en veces la mínima; a 0, sin tope) y por cuánto te paga si lo pillas. Debajo dice en cuántos aciertos seguidos lo arruinas jugándote siempre lo máximo.
- La pestaña «Gancho» es para quien se acerca a chivarte dónde está la bola: desde qué nivel, cuánto viene, cuánto acierta el que te ayuda, cuánto miente el otro y cuánto se le nota a Barbabola. Debajo pone quién va con él en esa partida. «Que venga alguien» empieza una ronda en la que viene seguro.
- La pestaña «Barbabola» dice cuánto habla, cuánto se le van los ojos y cuántas veces se repite la jugada. Con sus botones hace un gesto, pone una cara o dice algo; los del loro hacen lo mismo con él, y los últimos enseñan cada una de las cuatro repeticiones sin tener que perder.
- La pestaña «Efectos» tiene veintisiete cosas que estorban la vista, cada una con su barra de fuerza. Pulsar el nombre la pone al 70 % o la quita, y se pueden mezclar; «Ver el siguiente» las enseña de una en una. Se van cuando Barbabola suelta el último vaso, para que elegir sea limpio, y vuelven en la ronda siguiente. Van en dos grupos:
  - «Sin marear»: catorce que tapan, confunden o quitan detalle sin mover la cámara, sin deformar la imagen y sin fogonazos. Son sin gafas, daltónico, punto ciego, vasos fantasma, gafas empañadas (se limpian pasando el ratón o el dedo), tinta de calamar, moscas, mirones, cortina de cuentas, confeti, reflejo, videovigilancia, mala cobertura y luz de vela. El juego solo usa tres: los vasos fantasma, en la absenta, y los mirones y las gafas empañadas, de sorpresa.
  - «Bebidas y bar»: las siete cosas a las que invita Barbabola, con lo que se ha puesto en «Invitaciones», y seis accidentes. De estos trece, el juego solo usa por su cuenta los siete primeros.
- La pestaña «Invitaciones» dice cuándo te invita Barbabola y a qué. Arriba, tras cuántas rondas ganadas seguidas empieza («Tras ganar») y con qué probabilidad («Te invita»; a 0 no invita nunca y desaparece de «Cómo se juega»). Debajo se elige una de las siete, y cada una lleva sus reglas (cuánto sale, cuánto pega, rondas que dura, comodines que da y por cuánto se multiplica lo que ganas) y su aspecto, repartido en movimiento, vista y color. Todas tienen las mismas barras, así que se pueden mezclar: un ron que tiemble, un café que dé sueño, unas setas con vasos fantasma... «Ver el efecto» lo enseña mientras mueves las barras, con la fuerza de la primera; «Que me invite» empieza una ronda en la que Barbabola te sirve esa. Con «Cuánto sale» a 0, esa no sale nunca.
- La pestaña «Sorpresas» es para los mirones y las gafas empañadas. De cada una se elige desde qué nivel sale, cuánto sale, cuánto estorba en ese nivel y cuánto más en cada nivel siguiente; de los mirones, además, desde qué nivel vienen de dos en dos y cuánto se queda cada uno, y de las gafas, cuánto tardan en volver a empañarse. Lo que estorban los mirones va de menos a más: al 5 % solo asoman, al 50 % tapan de media la cuarta parte de los vasos y al 100 %, más de la mitad. «Ver en la mezcla» la enseña en bucle en el nivel elegido, aunque ahí todavía no salga; «Jugar con esto» empieza una ronda de verdad con ella; «Volver a explicarla» hace que el juego la explique otra vez como si fuera la primera. Con «Cuánto sale» a 0, no sale nunca.
- La pestaña «Logros» tiene los números de los que llevan alguno (cuántas rondas seguidas, cuántos doblones, qué nivel). Debajo hay un botón por logro: empieza una partida de prueba con ese recién ganado, para ver cómo sale y cómo queda al plantarte. «Ver la colección entera» enseña los doce, del metal del modo elegido arriba.
- Si algo dura varias rondas, no te invita a otra hasta que se te pasa. El premio llega al ganar la última; si pierdes antes, se te pasa y no hay premio.
- «Foto con flash» y «Apagones» dan cambios bruscos de luz. Si acaban en el juego, conviene avisar de ello y poder quitarlos, por la epilepsia fotosensible.
- Los cambios duran hasta cerrar la pestaña del navegador. Para dejarlos fijos: «Copiar configuración», abajo del todo, pega lo copiado encima de todo `ejemplo_web/ajustes.js` y vuelve a empaquetar. Va con los tres modos: donde hay tres números son `[fácil, medio, difícil]`, y donde hay uno vale para todos. Si había algún efecto encendido, va apuntado en la última línea.
- Antes de publicar el juego, pon `DEV = false` en `ajustes.js`: así los jugadores no pueden abrirlo.

Si cambias algo de `ejemplo_web/` o de `assets/`, basta con recargar la página; y con volver a ejecutar `node empaquetar.js`, si usas `pirata.html`.

### La terraza y los cofres
Los cuatro cofres son el dinero que le queda a Barbabola: el pequeño se vacía con los primeros aciertos y el grande, al final; si pierdes tú, vuelven a llenarse. La barra de la calavera, sobre tu dinero, dice lo mismo: cada cuarto es un cofre. Todo lo del personaje está en [../pirata/LEEME.md](../pirata/LEEME.md), y lo de la terraza, en [../pirata/puerto/LEEME.md](../pirata/puerto/LEEME.md).

## Qué hay
| Carpeta o archivo | Para qué |
|---|---|
| `assets/pirata.glb` | Barbabola, con la mesa, los vasos, la bola y sus 13 movimientos. Lo carga cualquier motor que lea glTF (Three.js, Babylon, Godot, Unity con glTFast, Unreal) |
| `assets/puerto.glb`, `assets/puerto.jpg` | La terraza (mesa, cofres, barriles, faroles, bandera, botellas, muro, barandilla, vasos de madera) y la vista del puerto en 360° |
| `assets/loro.glb` | El loro, con sus huesos, el catalejo y la percha de la repetición. No trae movimientos: los calcula `loro.js` |
| `ejemplo_web/` | Juego mínimo que funciona. `trile.js` maneja el modelo, `enlaces.js` une los movimientos, `camara.js` mueve la cámara (límites y suavidad, al principio del archivo), `trampa.js` calcula el robo de la bola y cómo la enseña, `brazos.js` reparte el giro de la muñeca y del hombro por los huesos de ayuda, `mezcla.js` decide cada mezcla antes de empezarla (qué vasos cambian, cuándo roba o finge y cuándo se nota la sorpresa), `logros.js` cómo se llama cada logro y cuándo se gana, `ajustes.js` los números de la dificultad, del dinero, de cada invitación, de las sorpresas, del gancho y de los logros, `dificultad.js` los tres modos y cuál está puesto, `fichas.js` el dinero de la mesa y cómo cobra y paga Barbabola, `gancho.js` quién va con Barbabola y qué dice cada uno, `repeticion.js` lo que se ve al perder y desde dónde, `catalejo.js` el catalejo por el que se ve, con el loro al lado (se dibujan en el lienzo, para no gastar fps; dónde va cada cosa y cuánto ocupa está al principio del archivo), `loro.js` el loro: sus gestos (`GESTOS`), lo que se le ocurre y cuánto (`OCURRE`), cómo coloca las alas (`ALAS`) y cómo saca el catalejo, `tutorial.js` el tutorial (planos de cámara, velocidades y textos), `dev.js` el panel de pruebas, `efectos.js` los efectos que estorban la vista (cada uno es una receta corta, al principio del archivo; en Firefox se preparan todos al abrir el juego, `calentarPorPartes`, porque a mitad de partida lo paraban), `estorbos.js` los que no marean (cada uno es una pieza suelta: para quitarlo, se borra la suya), `glsl.js` lo que comparten los dibujos de esos dos y `copas.js` lo que ofrece Barbabola: cómo es cada cosa (todo hecho con código, sin modelos aparte), el gesto al servirla y cómo te la tomas |
| `ejemplo_web/` (las reglas) | `main.js` solo pone el juego en marcha. De abajo arriba, y cada uno usa nada más que los de antes: `tiempo.js` las esperas, que se paran con la pausa; `memoria.js` lo que se guarda en el navegador; `mundo.js` monta y conecta todo lo que hay en escena; `estado.js` cómo va la partida (`mesa`: dinero, nivel, racha...) y cómo se apunta para seguirla; `premios.js` el récord y los logros; `habla.js` cuándo hablan Barbabola y el loro; `apuestas.js` apostar, plantarse, cobrar y pagar; `sorpresas.js` los mirones, las gafas, las invitaciones y quien te chiva; `ronda.js` una ronda entera, con su repetición; `partida.js` de sentarse a la mesa a la cuenta, con la dificultad y el tutorial; `fotograma.js` lo que se hace en cada fotograma; `menus.js` los diálogos, los botones y las teclas; `pruebas.js` lo que hace el panel de pruebas |
| `ejemplo_web/` (Barbabola) | `vida.js` decide adónde mira, cuándo parpadea, qué cara pone y cómo se ríe o se encoge de hombros. `cara.js` pone los gestos, que vienen hechos en el modelo. `diente.js` le pinta de oro un colmillo y hace que destelle cuando guiña, se ríe o se pone contento (cuánto mide y cuánto dura, al principio del archivo). `frases.js` es todo lo que dicen él y la gente del puerto. Sus frases están grabadas, todas seguidas, en `sonidos/pirata.mp3`; `voz_pirata.js` dice en qué segundo está cada una y cómo mueve la boca. Están las 116; las que cambies o añadas salen en el bocadillo sin sonido hasta que se graben (en `../pirata/voz/`). La gente del puerto no tiene voz |
| `ejemplo_web/` (aspecto) | `index.html` y `estilo.css` son las pantallas; `interfaz.js` pinta marcador, mensajes, fichas para apostar, bocadillos, la cuenta, naipes y las chapas de los logros (en los mensajes, `*así*` se resalta, `{así}` va encima en pequeño y `#` es un naipe). A la izquierda va lo que tienes y a la derecha lo que puedes hacer; sobre la mesa no se pone nada, para no tapar las manos ni los vasos (en un móvil en vertical, una tira fina abajo del todo); `aviso.js` hace que las fichas de apostar llamen la atención, dibujando en el lienzo para no gastar fps; `vineta.js` oscurece los bordes, también en el lienzo; `puerto.js` monta la terraza, su luz y sus cofres; `sonido.js` pone los sonidos (el volumen de cada uno, en decibelios, está al principio del archivo) |
| `ejemplo_web/` (pantalla de carga) | `carga.js` pide los modelos y lleva la barra; si algo falla, lo dice y deja reintentar. Lo que pesa cada modelo está escrito al principio del archivo: solo es para la barra, pero si cambia mucho, ponlo al día. `primerDibujo`, en `efectos.js`, prepara la tarjeta gráfica poco a poco, para que la página no se quede parada |
| `ejemplo_web/` (letreros y doblones) | `tema.js` dice cómo se llama quien reparte y con qué dinero se juega (`enDinero` para las frases, `enCorto` para los marcadores). `pirata.css` va encima de `estilo.css` y pone los letreros y las letras; `cartel.js` dibuja el tablero de las apuestas en el lienzo, para que la luz de las monedas le dé por delante y no baje los fps; `doblones.js` es la forma y el metal de las monedas de la mesa |
| `ejemplo_web/arte/` | Naipe del comodín, los dibujos de los doce logros (`chapas.webp`, cuatro por fila, en el orden de `logros.js`; el borde lo pone `estilo.css`) y la tipografía Cuprum. En `pirata/`, el rótulo, los letreros, los doblones, los retratos de la gente del puerto, el aro del catalejo y las otras dos tipografías; las imágenes salen de los guiones de `../pirata/puerto/`. Para cambiar una, sustitúyela con el mismo nombre |
| `ejemplo_web/sonidos/` | Las grabaciones, en MP3, y `SOUNDZA-LICENSE.txt`, con sus condiciones y de dónde sale cada una. Para cambiar una, sustitúyela con el mismo nombre. Las cinco que se repiten (`roce`, `bola`, `gafas`, `terraza` y `musica`) llevan 0,1 segundos de más por delante y por detrás, y lo que dura su vuelta va en `VUELTAS`, en `sonido.js`. `moneda1` a `moneda4`, `calderilla` y `monton` son los doblones |
| `fuente/movimientos.json` | Los movimientos captados, de los que salen los del modelo. El juego no lo necesita |
| `fuente/captura/` | Los vídeos de las manos y lo que se captó de ellos, para repetir los movimientos o hacer otros. Se explica en su [LEEME.md](fuente/captura/LEEME.md) |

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
- Lo que depende de las manos de Barbabola (agarre de la bola, caminos entre vasos, cómo enseña las palmas, planos cortos del tutorial) viene en el modelo, en la propiedad `suyo` de la escena, en JSON. Si el modelo no trae alguna, valen las constantes de `enlaces.js`, `trampa.js` y `tutorial.js`.
- La trampa tampoco usa movimientos del GLB: `trampa.js` la calcula sobre los cruces. Los números (velocidad, cambios por ronda, cuántos mueven la bola, robos y su tope de velocidad, faroles, dinero, invitaciones, sorpresas, gancho y logros) están en `ajustes.js`, cada uno con su explicación.
- `vida.js` va encima de cualquier movimiento: en cada fotograma mueve tronco, cuello, cabeza y ojos, vuelve a calcular los brazos para que las manos no se muevan de donde estaban y, antes del siguiente, lo deja todo como lo encontró. Por eso no hace falta tocar las trampas ni los cruces.
- En pausa, o con las reglas abiertas, no se calcula ni se dibuja nada y el audio se para: ver `parar` en `fotograma.js`.
- Lo que va encima del juego a pantalla completa se dibuja en el lienzo, no en la página, y el lienzo es opaco (`mundo.js`): en un Firefox sin aceleración por hardware, cada capa así la mezcla el procesador en todos los fotogramas.
- Los enlaces no están en el GLB: en otro motor hay que copiar lo que hace `enlaces.js` o usar los movimientos enteros, con reposo.
- Para subir la dificultad, sube la velocidad de reproducción (el ejemplo va de 4 a 20; se cambia en `ajustes.js`).

## Cómo funciona por dentro
- Objetos: `Pirata` (esqueleto y ropa), `bola`, y `sitio_A`, `sitio_B`, `sitio_C`, cada uno con su vaso dentro (`vaso_A`...).
- A es la izquierda **de Barbabola**, B el centro y C su derecha. Para el jugador, sentado enfrente, A queda a la derecha.
- Los movimientos mueven los **sitios**. Al acabar un cruce, los sitios vuelven a su casa. Como los tres vasos son iguales, no se nota.
- Por eso el juego solo tiene que recordar en qué sitio está la bola:
  1. Al empezar un cruce, si la bola está en uno de los dos sitios, se cuelga de ese `sitio_`.
  2. Al acabar, se suelta en el otro sitio y se apunta la nueva letra.
  3. Al levantar un vaso la bola **no** debe colgar del sitio, o subiría con él.
- Los tres vasos deben ser siempre idénticos. Si les pones colores distintos, hay que cambiar también los colores al acabar cada cruce.
- Unidades en metros. En el GLB, `y` es arriba y Barbabola mira hacia `-z`.

## Volver a generar el modelo
`assets/pirata.glb`, `assets/puerto.glb` y `assets/loro.glb` salen de `../pirata/barbabola_completo.blend` con `../pirata/exportar.py`. Se explica en [`../pirata/LEEME.md`](../pirata/LEEME.md).

## Licencias
El juego nombra lo que se ha usado en «Créditos», el botón «?» del menú (`#creditos`, en `index.html`): si cambias algo de esto, ponlo también ahí.

| Qué | Licencia |
|---|---|
| El código (`.js`, `.mjs`, `.py`, `.ps1`, `.html` y `.css`) | © 2026 buho29, MIT: el texto está en `LICENSE`, en la raíz del repositorio público. Cubre solo el código, no los modelos, las imágenes ni los sonidos |
| Barbabola (`assets/pirata.glb` y los modelos y texturas de `../pirata/`), la mesa de `assets/puerto.glb` y el loro (`assets/loro.glb`) | Hechos a partir de modelos creados con [Triverse](https://triverse.ai) (IA), licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), modificados. Hay que citarlos: el texto está en [../pirata/LEEME.md](../pirata/LEEME.md) |
| Manos de Barbabola | [MakeHuman](https://static.makehumancommunity.org/about/license.html), CC0, muy cambiadas |
| Sonidos y voz (`ejemplo_web/sonidos/` y las tomas de `../pirata/voz/`) | De [Soundza](https://soundza.com). **No van con la licencia de este repositorio**: solo se pueden usar como parte de este juego, forks incluidos. Las condiciones, y de dónde sale cada uno, en `ejemplo_web/sonidos/SOUNDZA-LICENSE.txt` |
| Three.js (`ejemplo_web/lib/`) | MIT (`ejemplo_web/lib/LICENSE`) |
| Tipografías Cuprum, Lilita One y Baloo 2 | SIL OFL 1.1 (`ejemplo_web/arte/Cuprum-OFL.txt`, `ejemplo_web/arte/pirata/LilitaOne-OFL.txt` y `Baloo2-OFL.txt`) |
| Imágenes | Hechas con IA: Krea 2 y FLUX.3 Klein en ComfyUI, a partir de imágenes de Nano Banana y ChatGPT. Los fondos los quitó BiRefNet; el aro del catalejo lo amplió SeedVR2. Las personas son inventadas |

Tipografías y Three.js hay que repartirlos con el texto de su licencia: `empaquetar.js` lo mete al principio de `pirata.html`.

Los movimientos de las manos se captaron con RGB MoCap y ViDiHand2 de vídeos generados con Muse Video, de Meta: están en `fuente/captura/`.
