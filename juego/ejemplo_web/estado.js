// Cómo va la partida, y cómo se apunta para poder seguirla.
import { ui } from './interfaz.js';
import { modo, MODOS, AJUSTES } from './dificultad.js';
import { guarda, VERSION } from './memoria.js';
import { bar, copas, corrillo } from './mundo.js';

// Lo que pasa en la mesa ahora mismo. Va en un objeto porque lo cambian varios archivos
export const mesa = {
  nivel: 1, rondas: 0, comodines: 0, probando: false,
  racha: 0, trago: null,                       // rondas ganadas seguidas, y lo que llevas encima: { clave, fuerza, quedan (rondas), comodines, paga }
  dinero: AJUSTES.dinero, banca: AJUSTES.banca, apuesta: 0,      // lo que tienes tú, lo que tiene Barbabola y lo que hay en juego
  elegida: 'un cuarto',                        // la última ficha que elegiste, para ofrecértela otra vez
  caja: Promise.resolve(),                     // Barbabola, cobrando o pagando la ronda anterior
  cuentas: null,                               // lo que va a salir en la cuenta, los logros sin guardar y lo menos que has tenido (hondo)
  decidida: null,                              // la ronda ya tiene resultado, pero aún no se ha cobrado: { bien, por, comodin (si te has ganado uno al pillarle), logros }
  suelta: false,                               // la ha empezado el panel de pruebas: ni se guarda ni toca la que tuvieras guardada
  ultima: null,                                // lo último que se apuntó de esta partida, también si es suelta
  porSeguir: null,                             // la guardada, hasta que se vuelve a sentar a la mesa
  quevenga: false,                             // el panel de pruebas quiere que venga alguien a chivarte
  chivatazo: null,                             // lo que te han dicho en esta ronda: { quien, dice, verdad, miente, cual, lado }
  resaltado: null, dejarDeElegir() {}, elegirTecla: null,      // mientras eliges vaso: el que señalas, cómo se deja y qué hacen las teclas 1, 2 y 3
  alSaltar() {},                               // lo que hace el botón «Saltar»
  ensenando: false,                            // el tutorial está en marcha
  preparando: null,                            // lo que falta por preparar al abrir el juego, en Firefox
  dev: null,                                   // el panel de pruebas, si lo hay
};
export const explicadas = new Set(guarda.explicadas); // sorpresas que ya sabe cómo quitarse de encima
export const pintar = () => ui.marcador({ nivel: mesa.nivel, record: guarda.lee(modo), modo: MODOS[modo].nombre.toLowerCase(), comodines: mesa.comodines, dinero: mesa.dinero, apuesta: mesa.apuesta, logros: mesa.cuentas?.logros ?? [], dificultad: modo, queda: bar.puerto?.enCofres(mesa.banca / AJUSTES.banca), banca: mesa.banca });
// La partida que se perdería: la que estás jugando o, en el menú, la guardada. null si no hay ninguna empezada
export const aMedias = () => document.body.dataset.pantalla !== 'juego' ? guarda.partida : !mesa.suelta && (mesa.cuentas.rondas || mesa.apuesta) ? { modo, dinero: mesa.dinero, banca: mesa.banca, apuesta: mesa.apuesta, decidida: mesa.decidida, cuentas: mesa.cuentas, probando: mesa.probando } : null;

// ---------- Guardar la partida ----------
// Se apunta cada vez que cambia algo que cuenta: al ir a apostar, al poner la ficha, al beber y en cuanto se sabe quién ha ganado la ronda. Así da igual cómo salgas,
// y salir a medias no sirve para librarse: la apuesta sigue en la mesa y, si ya habías fallado, has fallado
export function apuntar() {
  if (!mesa.cuentas || !mesa.cuentas.rondas && !mesa.apuesta) return;
  mesa.ultima = structuredClone({ v: VERSION, modo, nivel: mesa.nivel, rondas: mesa.rondas, comodines: mesa.comodines, racha: mesa.racha, dinero: mesa.dinero, banca: mesa.banca, apuesta: mesa.apuesta, elegida: mesa.elegida, trago: mesa.trago, decidida: mesa.decidida, cuentas: mesa.cuentas, probando: mesa.probando, copas: copas.vacias.map(c => c.clave), corro: corrillo.apuntes });
  if (!mesa.suelta) guarda.partida = mesa.ultima;
}
export const animoDe = () => mesa.dinero > 6 * mesa.cuentas.empezo ? 'preocupado' : mesa.dinero < mesa.cuentas.empezo / 2 ? 'pillo' : 'tranquilo';
