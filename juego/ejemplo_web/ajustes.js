// Los números que se pueden tocar. El panel de pruebas (tecla D, o #dev al final de la dirección y el botón «Pruebas») los cambia en marcha y copia este archivo entero con los nuevos.
export const DEV = true;     // panel de pruebas; ponlo en false antes de publicar el juego

// Donde hay un número, vale para los tres modos de dificultad. Donde hay tres, son [fácil, medio, difícil]
export const AJUSTES = {
  velocidad: [4, 5.5, 7],             // velocidad de la mezcla en el nivel 1
  porNivel: [0.5, 0.75, 1],           // lo que sube en cada nivel
  maxima: [17, 17, 20],               // tope de velocidad para todos los niveles
  cambios: [4, 5, 6],                 // cambios de vasos en el nivel 1
  cambiosPorNivel: [0.5, 0.5, 0.75],  // los que se suman en cada nivel (0.5: uno cada dos niveles)
  conBola: [0.7, 0.75, 0.8],          // más de esta parte de los cambios mueven la bola
  trampa: [0.35, 0.4, 0.45],          // probabilidad de robar la bola en cada ronda (en la primera, nunca)
  maximaRobo: [10, 12, 14],           // tope de velocidad del gesto de robar; el de fingir lleva el mismo, para que el ritmo no lo delate
  farol: [0.65, 0.7, 0.8],            // probabilidad de doblar los dedos sin tener nada, cada mano por su cuenta
  copaRacha: 2,                       // rondas ganadas seguidas para que Barbabola empiece a invitarte
  copa: 0.5,                          // probabilidad de que te invite en cada ronda, mientras sigas ganando (0: nunca)
  dinero: 100,                        // doblones con los que empiezas
  banca: [20000, 50000, 100000],      // doblones que tiene Barbabola: si se los ganas todos, has ganado
  minima: [10, 10, 20],               // apuesta mínima en el nivel 1
  minimaSube: [10, 15, 25],           // lo que sube la mínima en cada nivel
  tope: [20, 20, 15],                 // lo máximo que puedes jugarte en una ronda: tantas veces la mínima de ese nivel (0: sin tope)
  pagaTrampa: 2,                      // por cuánto te paga lo apostado si le pillas la trampa (acertar el vaso paga 1)
  habla: 0.6,                         // cuánto habla Barbabola (0: nada; 1: siempre que puede)
  loro: 0.35,                         // cuánto habla el loro (0: nada, salvo en la repetición; 1: siempre que puede)
  delata: [0.6, 0.4, 0.2],            // probabilidad de que, al robar la bola, se le vayan los ojos a esa mano
  despista: [0.3, 0.4, 0.5],          // probabilidad de que se mire una mano sin tener nada, en cada mezcla
  repite: 1,                          // probabilidad de que se repita la jugada al perder (0: nunca)
};

// A lo que invita Barbabola, cada cosa con sus números, iguales en los tres modos. Si falta alguno de los de cómo se ve, es que no hace nada:
//   sale       cuánto sale, comparada con las demás (0: nunca)
//   fuerza     cuánto pega si es la primera de la racha (0 a 1)
//   sube       lo que pega de más por cada una que ya lleves en esa racha
//   rondas     rondas que dura
//   comodines  los que te llevas al ganarlas
//   paga       por cuánto se multiplica lo que ganas mientras dura
//   ritmo      a qué velocidad se mueve el efecto (1: normal)
//   balanceo   cuánto se balancea todo
//   vueltas    grados que llega a girar la sala (180: boca abajo)
//   temblor    cuánto tiembla el pulso
//   latido     cuánto late la vista, como un corazón
//   ondas      cuánto respira y se ondula la mesa
//   doble      cuánto se separan las copias al ver doble
//   copias     2, ves doble; 3, ves triple
//   fantasmas  cuánto salen vasos que no existen
//   borroso    cuánto se emborronan los bordes; a partir de 0.6, también el centro
//   rastro     segundos que tarda en borrarse lo que se mueve
//   tirones    cuánto se para la imagen entre tirón y tirón
//   tunel      cuánto se oscurecen los lados
//   sueno      cuánto se cierran los ojos
//   colores    cuánto giran los colores
//   verde      cuánto se tiñe todo de verde
//   luz        cuánto deslumbra la luz
//   gris       cuánto se apagan los colores
export const INVITACIONES = {
  cerveza: { sale: 1, fuerza: 0.5, sube: 0.15, rondas: 1, comodines: 1, paga: 2, balanceo: 1.4, vueltas: 10, doble: 0.1, borroso: 0.6, rastro: 0.1 },
  chupitos: { sale: 1, fuerza: 0.5, sube: 0.1, rondas: 1, comodines: 1, paga: 2, balanceo: 0.3, vueltas: 30, doble: 0.1, borroso: 0.6, rastro: 0.06 },
  absenta: { sale: 1, fuerza: 0.5, sube: 0.15, rondas: 1, comodines: 1, paga: 2, ondas: 0.5, fantasmas: 0.4, verde: 0.7, luz: 0.1 },
  cafe: { sale: 1, fuerza: 0.5, sube: 0.15, rondas: 1, comodines: 1, paga: 2, temblor: 0.2, latido: 0.2, borroso: 0.6, tunel: 0.65 },
  setas: { sale: 1, fuerza: 0.5, sube: 0.15, rondas: 1, comodines: 1, paga: 2, balanceo: 0.1, latido: 0.3, ondas: 1, rastro: 0.14, colores: 1 },
  somnifero: { sale: 1, fuerza: 0.5, sube: 0.15, rondas: 1, comodines: 1, paga: 2, balanceo: 1.1, borroso: 0.2, sueno: 0.3 },
  pastilla: { sale: 1, fuerza: 0.5, sube: 0.15, rondas: 1, comodines: 1, paga: 2, tirones: 1, luz: 1, gris: 0.45 },
};

// Lo que pasa sin que nadie te pregunte: mirones mientras mezcla, o las gafas empañadas desde antes de enseñar la bola. Como mucho una cosa por ronda, y ninguna si llevas algo bebido:
//   desde      nivel en el que empieza
//   sale       probabilidad de que pase en cada ronda (0: nunca)
//   fuerza     cuánto estorba en ese nivel (0 a 1)
//   sube       lo que estorba de más en cada nivel siguiente
//   dos        nivel desde el que vienen de dos en dos
//   queda      segundos que se queda cada uno
//   seca       segundos que tarda en volver a empañarse lo que limpias
export const SORPRESAS = {
  mirones: { desde: [4, 3, 2], sale: [0.2, 0.25, 0.3], fuerza: [0.2, 0.25, 0.3], sube: [0.03, 0.04, 0.05], dos: [8, 7, 5], queda: 2 },
  vaho: { desde: [5, 4, 3], sale: [0.2, 0.2, 0.25], fuerza: [0.5, 0.6, 0.7], sube: 0.05, seca: [6, 5, 4] },
};

// La gente que se acerca, cuando ya ha acabado de mezclar, a decirte dónde está la bola. En cada partida hay tres, y uno o dos van con Barbabola:
//   desde      nivel en el que empieza
//   sale       probabilidad de que venga alguien en cada ronda (0: nunca)
//   acierta    cuántas veces acierta quien no va con Barbabola
//   miente     cuántas veces miente quien va con él si apuestas poco; si te juegas todo lo que puedes, siempre
//   delata     cuántas veces se le nota en la cara a Barbabola si es de los suyos o no
export const GANCHO = { desde: 2, sale: 0.5, acierta: [0.85, 0.8, 0.7], miente: [0.35, 0.5, 0.65], delata: [0.5, 0.35, 0.2] };

// Lo que hay que hacer para ganar los logros que llevan número (todos están en logros.js):
//   seguidas   rondas ganadas seguidas para «Buen ojo»
//   todo       doblones, como poco, que tienes que jugarte en «Todo o nada»
//   golpe      doblones que hay que ganar en una ronda para «Pelotazo»
//   tragos     lo que hay que llevar tomado en la misma racha para «Barra libre»
//   nivel      nivel al que hay que llegar para «Parroquiano»
//   hondo      doblones a los que hay que bajar, o menos, para «Remontada»
//   remonta    y doblones a los que hay que llegar después
export const LOGROS = { seguidas: 4, todo: 500, golpe: 1000, tragos: 2, nivel: 10, hondo: 25, remonta: 500 };

// Lo que cuesta dibujarlo, igual en los tres modos:
//   fps        fotogramas por segundo, como mucho (0: sin límite)
export const IMAGEN = { fps: 0 };
