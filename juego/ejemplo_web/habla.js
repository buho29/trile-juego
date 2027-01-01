// Lo que dicen Barbabola y el loro, y cuándo. Las frases están en frases.js.
import { AJUSTES } from './dificultad.js';
import { azar } from './mezcla.js';
import { CARAS } from './vida.js';
import { DICHOS, DEL_LORO } from './frases.js';
import { espera } from './tiempo.js';
import { vida, loro } from './mundo.js';
import { mesa } from './estado.js';

const dichas = {};
// Una frase de ese tema (mira frases.js), con su cara o su gesto. Unas veces habla y otras no: a es cuánto apetece, comparado con lo normal.
// Con siempre habla seguro, si no le han quitado la voz en ajustes.js
export function comentar(tema, { a = 1, siempre = false } = {}) {
  if (!AJUSTES.habla || !siempre && Math.random() >= AJUSTES.habla * a) return Promise.resolve();
  const [texto, hace] = (dichas[tema] = azar(DICHOS[tema].filter(f => f !== dichas[tema]))).split('@');
  if (hace in CARAS) vida.poner(hace, 2.4);
  else if (hace) vida.hacer(hace);
  return vida.hablar(texto);
}

// Cuando acaba Barbabola (tras, la promesa de comentar), a veces el loro lo remata. Nunca le pisa, y con los vasos en marcha no abre el pico. Devuelve si lo ha dicho
let turno = 0;                                 // si entretanto pasa otra cosa, se queda con las ganas
export async function rematar(tema, tras, { siempre = false } = {}) {
  const mio = ++turno;
  if (!AJUSTES.loro || !siempre && Math.random() >= AJUSTES.loro) return false;
  await tras;
  if (mio !== turno) return false;
  await espera(180);
  if (mio !== turno || vida.voz || ['mezcla', 'pregunta'].includes(vida.estado)) return false;
  loro.hablar(azar(DEL_LORO[tema]));
  return true;
}
export function callarLoro() { turno++; loro.callar(); }
// A su aire, en vez de graznar, mientras apuestas
loro.alGraznar = () => {
  if (document.body.dataset.pantalla !== 'juego' || !mesa.cuentas || Math.random() >= AJUSTES.loro) return false;
  loro.hablar(azar(DEL_LORO.suelto));
  return true;
};
