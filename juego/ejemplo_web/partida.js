// La partida, de principio a fin: sentarse a la mesa, seguir la que dejaste a medias, cambiar de dificultad, el tutorial y volver al menú.
// Acaba cuando te plantas, cuando te quedas sin dinero o cuando se queda sin nada Barbabola.
import { ui } from './interfaz.js';
import { enDinero, NOMBRE, enCorto } from './tema.js';
import { INVITACIONES } from './ajustes.js';
import { ponerModo, modo, MODOS, AJUSTES } from './dificultad.js';
import { CHAPAS } from './logros.js';
import { tutorial } from './tutorial.js';
import { espera, listo, esperas } from './tiempo.js';
import { guarda } from './memoria.js';
import { vida, corrillo, copas, efectos, escena, camara, aturdir, fichas, control, sonido, loro, trile, catalejo } from './mundo.js';
import { mesa, aMedias, pintar, animoDe } from './estado.js';
import { siLaDejas, guardarPremios, guardarLogros, enFila, tuyo } from './premios.js';
import { comentar, rematar, callarLoro } from './habla.js';
import { minima, jugarse, opciones, explicarTope, apostar } from './apuestas.js';
import { resolver, ronda } from './ronda.js';

// Cada partida es de un solo modo: al cambiarlo se empieza de cero
export function usarModo(clave) {
  ponerModo(clave);
  guarda.modo = clave;
  ui.modo(clave);
  if (mesa.dev) mesa.dev.pinta();
}
// En el desplegable o en la pausa. Si hay una partida a medias, pregunta antes
export function elegirModo(clave) {
  const p = clave === modo ? null : aMedias();
  if (p) ui.modo(clave, `Empezar de cero en ${MODOS[clave].nombre.toLowerCase()}: ${siLaDejas(p, ` en ${MODOS[p.modo].nombre.toLowerCase()}`)}`);
  else if (clave === modo) ui.modo(modo);
  else cambiarModo(clave);
}
export function cambiarModo(clave) {
  guardarPremios();
  usarModo(clave);
  if (!mesa.suelta) guarda.partida = null;
  mesa.porSeguir = null;
  if (document.body.dataset.pantalla === 'menu') menu();
  else if (document.body.dataset.pantalla === 'juego') {
    document.getElementById('descanso').close();
    ui.mezclador(false);
    if (mesa.ensenando) return estrenar();             // el tutorial sigue, y detrás va la partida nueva
    cortar();
    estrenar();
    espera(700).then(() => partida());
  } else pintar();
}
// La primera vez que juegas. Mientras señalas las cartas, Barbabola pone la cara que le toca a cada una
export async function preguntarModo() {
  ui.modo(modo);
  vida.poner(MODOS[modo].cara, 6);
  await listo(ui.dialogo('dificultad'));
  usarModo(ui.cartaElegida);
  estrenar();                                   // con el dinero de ese modo
}
// Lo deja todo como estaba, encima de una partida recién estrenada
function retomar(p) {
  if (p.modo !== modo) usarModo(p.modo);
  ({ nivel: mesa.nivel, rondas: mesa.rondas, comodines: mesa.comodines, racha: mesa.racha, dinero: mesa.dinero, banca: mesa.banca, apuesta: mesa.apuesta, elegida: mesa.elegida, trago: mesa.trago, decidida: mesa.decidida, cuentas: mesa.cuentas } = structuredClone(p));
  mesa.probando ||= p.probando;
  if (mesa.decidida?.comodin) { mesa.comodines++; mesa.decidida.comodin = false; }
  corrillo.retomar(p.corro);
  copas.reponer(p.copas);
  if (mesa.trago) {
    efectos.beber(mesa.trago.clave, mesa.trago.fuerza);
    efectos.calentar(escena, camara, INVITACIONES[mesa.trago.clave].fantasmas ? ['fantasmas'] : []);
    aturdir(false);                              // hasta que enseñe la bola
  }
  fichas.asentar({ mio: mesa.dinero, suyo: mesa.banca });
  if (mesa.apuesta) fichas.poner('apuesta', mesa.apuesta);
  vida.animo = animoDe();
  pintar();
}

// Una partida nueva: dinero, nivel y gente del bar
export function estrenar(n = 1) {
  mesa.cuentas = mesa.ultima = null;                      // de la partida de antes ya no se guarda nada, tampoco en qué modo iba
  mesa.nivel = n; mesa.rondas = mesa.comodines = mesa.racha = mesa.apuesta = 0;
  mesa.trago = mesa.decidida = null;
  mesa.dinero = Math.max(AJUSTES.dinero, n > 1 ? 5 * minima(n) : 0); mesa.banca = AJUSTES.banca;
  mesa.elegida = 'un cuarto';
  efectos.despejar();
  vida.animo = 'tranquilo';
  corrillo.nueva();
  mesa.cuentas = { rondas: 0, ganadas: 0, pilladas: 0, tomadas: 0, nivel: n, golpe: 0, empezo: mesa.dinero, pico: mesa.dinero, hondo: mesa.dinero, logros: [] };
  copas.recoger();
  fichas.quitar();
  fichas.poner('mio', mesa.dinero); fichas.poner('suyo', mesa.banca);
  pintar();
}

// Apostar, jugar la ronda y volver a apostar, hasta que te plantas o alguno se queda sin nada. directa: la primera ronda empieza ya, con esa copa o esa sorpresa
// Si la mesa viene de una partida guardada, sigue por donde iba
export async function partida(directa = null) {
  let ya = !!directa;
  const juega = async que => { await que(); return mesa.dinero && mesa.banca; };
  const acaba = () => terminar(mesa.dinero ? 'arruinado' : 'pelado');
  if (mesa.porSeguir) {
    mesa.porSeguir = null;
    ui.anunciar('Seguimos', mesa.decidida ? mesa.decidida.bien ? 'Habías *acertado*' : 'Habías *fallado*' : mesa.apuesta ? `Tu apuesta sigue en la mesa: *${enDinero(mesa.apuesta)}*` : `Vas por el *nivel ${mesa.nivel}*, con *${enDinero(mesa.dinero)}*`);
    if (mesa.decidida || mesa.apuesta) await espera(2000); else espera(500).then(() => comentar('saluda', { siempre: true }));
    if (mesa.decidida) { if (!await juega(() => resolver(mesa.decidida))) return acaba(); } else ya = !!mesa.apuesta;
  } else if (directa) await jugarse(opciones().find(o => o.nombre === 'un cuarto') ?? opciones()[0]);
  else { ui.anunciar(`Tienes ${enDinero(mesa.dinero)}`, explicarTope() ?? 'Si *aciertas* dónde está la bola, ganas lo que te juegas'); espera(500).then(() => comentar('saluda', { siempre: true })); }
  for (; ya || await apostar(); ya = false) if (!await juega(() => ya && directa?.length ? ronda(...directa) : ronda())) return acaba();
  terminar('planta');
}

// ---------- Final de la partida ----------
// como: 'planta', 'pelado' (te quedas sin nada) o 'arruinado' (se queda sin nada Barbabola)
const FINALES = { planta: 'Te plantas', pelado: 'Te ha desplumado', arruinado: `¡Has desplumado a ${NOMBRE}!` };
export async function terminar(como) {
  const record = guarda.lee(modo), gana = mesa.dinero - mesa.cuentas.empezo, sello = mesa.dinero > record && gana > 0 && !mesa.probando;
  const { logros } = mesa.cuentas, perdidos = como === 'pelado';
  if (sello) guarda.pon(modo, mesa.dinero);        // antes que nada, por si cierras ya
  if (!perdidos && !mesa.probando) guardarLogros(logros, modo);
  if (!mesa.suelta) guarda.partida = null;
  await mesa.caja;
  await espera(como === 'planta' ? 250 : 900);
  ui.anunciar('');
  ui.fueraGancho();
  ui.pantalla('fin');
  control.acabar();
  vida.animo = { planta: gana > 0 ? 'enfadado' : 'pillo', pelado: 'contento', arruinado: 'hundido' }[como];
  const tema = como === 'planta' ? gana > 0 ? 'teVasRico' : 'teVas' : como;
  rematar(tema, comentar(tema, { siempre: true }), { siempre: true });
  if (como === 'arruinado') festejar();
  await espera(500);
  sonido.imprime();
  const son = corrillo.compinches, tasa = mesa.cuentas.rondas ? `${mesa.cuentas.ganadas} de ${mesa.cuentas.rondas}` : '0';
  ui.cuenta({
    titulo: como !== 'planta' || gana > 0 ? FINALES[como] : gana ? 'Te vas con menos' : 'Te vas como viniste',
    lista: [['Rondas ganadas', tasa], ['Nivel', `${mesa.cuentas.nivel} (${MODOS[modo].nombre.toLowerCase()})`], ['Trampas pilladas', String(mesa.cuentas.pilladas)], ['Mejor golpe', mesa.cuentas.golpe ? '+' + enDinero(mesa.cuentas.golpe) : '—'], ...(mesa.cuentas.tomadas ? [[`Invitaciones de ${NOMBRE}`, String(mesa.cuentas.tomadas)]] : [])],
    logros: logros.length ? { claves: logros, modo, perdidos, titulo: perdidos ? 'Logros perdidos' : mesa.probando ? 'Logros de prueba' : 'Logros' } : null,
    que: 'Te llevas', total: enCorto(mesa.dinero), sello: como === 'arruinado' ? 'Banca rota' : sello ? 'Récord' : '',
    nota: (perdidos ? loQuePerdiste(record) : logros.length && !mesa.probando ? `Guardas ${enFila(logros)}. ` : '') + (corrillo.gente.some(g => g.dichos.length) ? `Con ${NOMBRE} ${son.length > 1 ? 'iban' : 'iba'} *${son.join('* y *')}*.` : ''),
  });
  if (logros.length && !perdidos) { await espera(1150); sonido.chapa(logros.length); }
  if (sello || como === 'arruinado') { await espera(logros.length ? 750 : 1150); sonido.sello(); }
}
// Lo que te habrías llevado si te hubieras plantado a tiempo
function loQuePerdiste(record) {
  const { pico, empezo, logros } = mesa.cuentas, subio = pico > empezo, mejor = subio && pico > record && !mesa.probando;
  const tuvo = subio ? `Llegaste a tener *${enDinero(pico)}*. ` : '';
  if (logros.length) return `${tuvo}Pierdes ${enFila(logros)}. Si te hubieras plantado, ${logros.length > 1 || mejor ? 'serían tuyos' : 'sería tuyo'}. `;
  return subio ? `${tuvo}${mejor ? 'Si te hubieras plantado, sería tu récord' : `Tu récord sigue en *${enDinero(record)}*`}. ` : '';
}
// Has dejado sin nada a Barbabola: confeti y aplausos
async function festejar() {
  sonido.gana();
  loro.hacer('aletea');
  efectos.despejar();                          // si llevabas algo bebido, se te pasa
  await listo(efectos.calentarEscena(escena, camara, ['confeti']));
  efectos.sorprender('confeti', { fuerza: 0.35, abierta: true });
  aturdir(true);
}
export async function ensenarTrucos() {
  mesa.ensenando = loro.calma = true;
  aturdir(false);
  vida.estado = 'quieto';
  ui.saltar.hidden = false;
  mesa.alSaltar = () => { guarda.ver(); cortar(); sentarse(); };
  await tutorial({ trile, control, ui, espera });
  guarda.ver();
  mesa.ensenando = loro.calma = false;
  ui.saltar.hidden = true;
  sentarse();
}

// Desde la pausa: deja la partida como está apuntada y, al acabar, la sigue
export function tutorialEnPartida() {
  for (const id of ['reglas', 'descanso']) document.getElementById(id).close();
  cortar();
  mesa.porSeguir = mesa.ultima;
  ensenarTrucos();
}
// A jugar: por donde ibas, si había una partida guardada
function sentarse() {
  if (mesa.porSeguir) retomar(mesa.porSeguir);
  partida();
}

// Deja a medias lo que esté pasando: las esperas pendientes no acaban nunca y con ellas se olvida la ronda
export function cortar() {
  esperas.clear();
  callarLoro();
  mesa.ensenando = loro.calma = false;
  loro.guardar();
  mesa.dejarDeElegir();
  trile.parar();
  ui.cruces(0);
  ui.anunciar('');
  ui.acusar.hidden = ui.boton.hidden = ui.saltar.hidden = ui.beber.hidden = ui.rechazar.hidden = ui.gastar.hidden = ui.guardar.hidden = true;
  ui.noApostar();
  ui.fueraGancho(true);
  ui.lucir([]);
  ui.sinCuenta();
  ui.repetir(null);
  catalejo.quitar();
  mesa.racha = 0;
  mesa.trago = mesa.chivatazo = mesa.decidida = null;
  mesa.caja = Promise.resolve();
  mesa.dinero += mesa.apuesta; mesa.apuesta = 0;               // lo que estuviera en juego vuelve a ser tuyo
  fichas.asentar({ mio: mesa.cuentas ? mesa.dinero : 0, suyo: mesa.cuentas ? mesa.banca : 0 });
  pintar();
  copas.quitar();
  efectos.despejar();
  vida.calmar();
  vida.estado = 'espera';
  control.volver(0.9);
  aturdir(true);
}
let aPunto = false;                            // ya has pulsado para empezar, aunque aún se esté preparando
export async function empezar(conTutorial) {
  ui.jugar.disabled = true;
  if (mesa.preparando) {
    if (aPunto) return;
    aPunto = true;
    ui.jugar.textContent = 'Preparando…';
    await mesa.preparando;
  }
  mesa.suelta = false;
  vida.estado = 'espera';
  ui.pantalla('juego');
  control.empezar();
  estrenar();
  mesa.porSeguir = guarda.partida;
  if (mesa.porSeguir && !conTutorial) retomar(mesa.porSeguir);
  espera(1100).then(async () => {
    if (!guarda.modo) await preguntarModo();
    if (conTutorial) ensenarTrucos(); else partida();
  });
}
// Otra partida, después de la cuenta
export function otraVez() {
  ui.sinCuenta();
  estrenar();
  ui.pantalla('juego');
  control.empezar();
  vida.poner('pillo', 2);
  espera(900).then(() => partida());
}
// Sin recargar la página: se saldría de la pantalla completa
export function alMenu() {
  cortar();
  mesa.cuentas = mesa.porSeguir = null;
  mesa.suelta = false;
  fichas.quitar();
  mesa.probando = !!mesa.dev && (mesa.dev.cambiado || efectos.hay);
  if (mesa.dev) mesa.dev.mirando(false);
  vida.animo = 'tranquilo';
  vida.estado = 'menu';
  menu();
  control.acabar();
}
// El menú ofrece seguir si dejaste una a medias; entonces, empezar otra pregunta antes
export function menu() {
  const p = guarda.partida;
  if (p && p.modo !== modo) usarModo(p.modo);   // el panel de pruebas puede haberlo cambiado
  const pregunta = p && siLaDejas(p);
  ui.menu(p && { nivel: p.nivel, dinero: tuyo(p), pregunta: `¿Seguro? ${pregunta[0].toUpperCase()}${pregunta.slice(1)}` }, `${Object.keys(guarda.logros).length} de ${Object.keys(CHAPAS).length}`);
  ui.pantalla('menu');
}
