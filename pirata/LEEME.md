# El pirata

Barbabola, el trilero. Se puede repartir, `.blend` incluido, citando a Triverse (abajo se dice cómo).

| Archivo | Para qué |
|---|---|
| `barbabola_completo.blend` | El juego entero, con cada cosa en su sitio: Barbabola y sus 13 movimientos, la terraza, las luces y las cámaras. **Es el que se edita**: lo que cambies aquí va al juego. Usa las texturas de `texturas/` y `puerto/texturas/`: no lo saques de esta carpeta |
| `exportar.py` | Lo lleva al juego: crea `juego/assets/pirata.glb`, `puerto.glb` y `loro.glb`. Si falta algo que el juego necesita, lo dice y no toca nada |
| `completo.py` | Monta el archivo completo o le trae piezas rehechas con los guiones |
| `pirata.blend` | Barbabola solo, con una mesa y unos vasos de prueba y las texturas dentro, tal como sale de `calculo/`. Lo que cambies aquí no va al juego |
| `texturas/` | Las mismas texturas, sueltas. Las que acaban en `_relieve` son mapas de normales; las que acaban en `_orm` dicen qué brilla y qué es metal |
| `puerto/` | La terraza donde juega, con su mesa, sus cofres y la vista del puerto. Se explica en su [LEEME.md](puerto/LEEME.md) |
| `voz/` | Su voz y la del loro: las grabaciones y los guiones que las llevan al juego. Se explica en su [LEEME.md](voz/LEEME.md) |
| `loro-triverse/` | Los pasos intermedios del loro, para consultarlos: el juego no los usa. Se explica en su [LEEME.md](loro-triverse/LEEME.md) |
| `calculo/` | Los guiones con los que se ha hecho, y de qué parten. Solo hacen falta para rehacerlo; se explican en su [LEEME.md](calculo/LEEME.md) |

## Verlo en el juego
Desde `juego/`: `node servidor.js` y abre http://localhost:5173/ejemplo_web/. Con `node empaquetar.js` se crea `pirata.html`, que lleva todo dentro y se abre con doble clic.

## Cambiar algo a mano
1. Abre `barbabola_completo.blend`. Se abre por la cámara del jugador, con los colores casi como en el juego.
2. Cambia lo que quieras y guárdalo: el sitio, el giro o el tamaño de las cosas, su forma, un color o una textura, las luces, las cámaras o un movimiento.
3. En la pestaña Scripting está ya puesto el texto «Llevar al juego»: ejecútalo con ▶ (tarda unos 10 segundos). También se puede sin abrir Blender: `calculo/bl.ps1 -guion completo.py exporta`, con la ruta entera del guion y un `-log`.
4. Recarga la página del juego.

| Colección | Qué lleva |
|---|---|
| Barbabola | Él, los vasos y la bola. Para ver un movimiento, pulsa su estrella en el editor NLA, en `Pirata` y en los tres `sitio_`; al exportar da igual cómo se queden |
| Terraza | Todo lo demás. Lo que añadas o dupliques aquí sale en el juego. Los cofres, cajones, barriles y faroles iguales comparten la malla: si cambias la forma de uno, cambian todos. Las botellas van encima de `Cajon_5`, sujetas a él; por el centro de su tapa pasan las copas: ahí no pongas nada |
| Loro | El loro, posado en la barandilla. Para moverlo, girarlo o cambiarle el tamaño, `Loro_esqueleto`. La postura que le pongas a sus huesos no sale: en el juego lo mueve `juego/ejemplo_web/loro.js`. El catalejo y la percha están a su lado para poder cambiarlos; el juego los pone donde tocan |
| Luces | `Luz_mesa` (la que da sombra a las manos), `Sol` y las de dos de los faroles. Los otros faroles no llevan: a los que cuelgan lejos de una, el juego les pinta el resplandor en la pared, que gasta mucho menos |
| Camaras | `Camara_juego`, donde se sienta el jugador, y `Camara_menu`. Las dos miran a `Mira` |

- El fondo (World) tiene tres números: `Fondo`, `Reflejos` y `Relleno` (la luz del cielo). La vista es `juego/assets/puerto.jpg`.
- La propiedad `hasta` de cada cofre dice qué parte de su dinero ha perdido Barbabola cuando ese cofre se queda vacío. `reflejos`, en algunos materiales, cuánto reflejan la vista: solo se nota en el juego.
- Lo que empieza por `Cofre`, `Cajon`, `Barril` o `Farol` desaparece cuando estorba a la cámara, y en el suelo lleva su sombra. Las botellas también se apartan, si tapan la mesa. Lo demás, no.
- Las monedas de la mesa, las copas, la gente, los letreros y los efectos los pone el juego: no están aquí.

No muevas la mesa, los vasos ni a Barbabola, y no cambies los nombres de los objetos, de los huesos, de los gestos (las «shape keys» de `Cabeza`, `Ojos`, `Dientes` y `Lengua`) ni de los movimientos: el juego los busca por su nombre. Si cambias la forma de las manos o de los vasos, los dedos dejarán de encajar: eso hay que recalcularlo.

## La cara
En el `.blend` están las **formas** de cada gesto, pero no su **animación**: esa la hace el juego en cada fotograma, según lo que pasa en la partida. Por eso, al darle al play en Blender, la cara no se mueve: los 13 movimientos son de cuerpo, brazos y manos.

Los gestos son «shape keys». Para verlos, elige la malla y, en su pestaña de datos (el triángulo verde), sube el `Value` de uno. `L` es su izquierda, la del ojo que se le ve.

| Gestos de `Cabeza` | Qué hacen |
|---|---|
| `cierraL`, `guina`, `ojazo`, `frunce`, `cae` | Los párpados: cerrarlo, entornarlo, abrirlo mucho, caído por dentro (enfado) y caído por fuera (pena) |
| `cejaL`, `cejaR`, `ceno`, `pena` | Las cejas: subir cada una, el ceño y la ceja de pena |
| `sonrieL`, `sonrieR`, `dientes`, `infla` | Media sonrisa de cada lado, los labios separados y los mofletes hinchados |
| `seriaL`, `seriaR`, `triste`, `rabia`, `recelo`, `asombro`, `rie`, `morros` | Bocas enteras: la seria va por mitades |
| `abre` | La boca al hablar |

Algunos están también en otras mallas, con el mismo nombre, y se mueven a la vez: `abre`, `morros`, `rie` y `asombro`, en `Dientes` y `Lengua`; `rabia`, en `Dientes`; `cierraL` y `guina`, en `Ojos`. Si cambias uno, míralo con sus compañeros al mismo `Value`.

**Para cambiar la forma de un gesto**, edita su «shape key» en `barbabola_completo.blend` y llévalo al juego como todo lo demás.
- El `Value` que dejes puesto da igual: el juego pone el suyo.
- No los silencies ni les cambies el nombre. Un gesto silenciado no se exporta, uno con otro nombre no se usa, y `exportar.py` no avisa de ninguna de las dos cosas.

**Para cambiar cuándo sale, cuánto dura o con qué se mezcla**, hay que ir al código, en `juego/ejemplo_web/`:

| Dónde | Qué decide |
|---|---|
| `CARAS`, en `vida.js` | Las caras que se quedan un rato (pillo, contento, enfadado...): qué gestos lleva cada una y cuánto de cada uno |
| `MOVIMIENTOS`, en `vida.js` | Lo que hace y se acaba (reírse, guiñar, asustarse, negar...), con la cabeza y los hombros incluidos |
| `gesticular`, en `vida.js` | Junta la cara, lo que dice, los párpados, que siguen a la mirada, y el parpadeo |
| `repartir`, en `vida.js` | Qué boca manda cuando coinciden varias, para que no se sumen |
| `voz.js` y `voz_pirata.js` | Cómo mueve la boca con cada frase grabada |
| `ronda.js`, `sorpresas.js` y `partida.js` | En qué momento de la partida se pide cada cara. Las que van con una frase se dicen en `frases.js`, detrás de la `@` |
| `cara.js` | La lista de gestos, `GESTOS`. Si añades uno en Blender, apúntalo ahí y úsalo en `CARAS` o en `MOVIMIENTOS` |

La pestaña «Barbabola» del panel de pruebas (tecla `D`) tiene botones para ver casi todas las caras y los movimientos en el juego.

## Cómo está hecho
- La cabeza, el cuello, el pecho y el cuello de la camisa son una sola malla, `Cabeza`, como en el busto del que salen: al girarse, la piel se estira y no hay junta que se vea. El ojo y la boca están abiertos de verdad. Trae 22 gestos: párpados, cejas y bocas (falta `cierraR`, que el código admite, porque en ese ojo lleva el parche). `rie` es la risa entera, sacada de un segundo busto que ríe; `seriaL` y `seriaR`, `triste`, `rabia`, `recelo`, `asombro` y `morros` también son bocas enteras, copiadas de una imagen cada una.
- El colmillo de oro es blanco en el `.blend`: lo pinta el juego, en `juego/ejemplo_web/diente.js`, contando los puntos de `Dientes`. Si cambias la dentadura, di allí cuál es.
- Las puntas de los rizos se quedan apoyadas en los hombros cuando gira la cabeza, y en la risa y el asombro la camisa se abre para dejar sitio a la barba.
- Los movimientos son los de `juego/fuente/movimientos.json`, que se captaron con otro personaje, adaptados a sus manos. Tronco y hombros miden lo mismo que los de aquel; los brazos y las manos, no.
- El codo solo dobla. Los huesos que empiezan por `aux_` reparten el giro de la muñeca por el antebrazo y el del brazo por el hombro, para que la piel no se retuerza y la manga no tire del pecho. No tienen animación: los mueve `juego/ejemplo_web/brazos.js` en cada fotograma. En otro motor hay que copiar lo que hace.
- Lo que el juego necesita saber de él va en la propiedad `suyo` de la colección `Barbabola` (en `pirata.blend`, de la escena), en JSON:

| Dato | Qué es |
|---|---|
| `puno`, `recoge`, `palma`, `posada` | Los dos dedos doblados que sujetan la bola, el paso intermedio al cerrarlos, y dónde queda la bola con la mano cerrada y abierta |
| `mesa` | Cómo apoya en la mesa una mano cerrada |
| `abierta`, `forma`, `pesca`, `lejos` | Los dedos al soltar un vaso, por dónde van las manos de un vaso a otro y cómo recoge la bola la izquierda |
| `muestra` | Cómo enseña las palmas |
| `enLaMano`, `baja`, `boca` | Los planos cortos del tutorial, cuánto se baja la imagen para que quepa el sombrero, y dónde sale el bocadillo |
| `tope` | Hasta dónde agacha la cabeza al mirar la mesa, cuánto suben y bajan los ojos y con cuánto han bajado los párpados del todo, en radianes |
| `tuerto` | En qué ojo lleva el parche (R, el derecho): el guiño a los compinches va con media sonrisa, porque si no parece un parpadeo |

## De dónde sale
- Cabeza, ropa y cuerpo: tres modelos creados con [Triverse](https://triverse.ai) (IA) y muy modificados: limpios, aligerados, con huesos, gestos y texturas propias. Los originales están en `calculo/arte/web/`.
- Manos y antebrazos: [MakeHuman](https://static.makehumancommunity.org/about/license.html), con licencia CC0, muy cambiados.
- El globo del ojo, el interior de la boca, los dientes, los cordones de las sisas, la correa por encima del hombro (con la textura de la de la espalda), la vuelta de la camisa por detrás del cuello, la mesa, los vasos, la bola y el cajón los hacen los guiones.
- Las imágenes que se le dieron a Triverse se hicieron en este equipo con [Krea 2](https://www.krea.ai/krea-2-licensing) (la del cuerpo) y [FLUX.3 Klein](https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy) (los dos bustos). Con FLUX.3 Klein se hicieron también las nueve caras que sirvieron de guía para los gestos. Las dos licencias dejan usarlas, también en un juego que se venda, por debajo de unos ingresos al año: 1 millón de dólares la primera y 5 millones la segunda (consultado el 29-12-2026).

El loro y la mesa también salieron de Triverse: se cuenta en [puerto/LEEME.md](puerto/LEEME.md).

## Al publicarlo
Las [condiciones de Triverse](https://triverse.ai/terms-of-service) (16-12-2026) dicen que lo hecho con el plan gratis lleva licencia CC BY 4.0: se puede modificar, repartir y vender, citándolos junto al modelo y enlazando la licencia. Vale así, y ya está en los créditos del juego:

> Modelo creado con [Triverse](https://triverse.ai) – licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), modificado.

También piden avisar de que está hecho con IA. Con el plan de pago no hace falta citarlos.
