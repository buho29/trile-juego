// Apostar, plantarse y mover el dinero de la mesa.
import { ui } from './interfaz.js';
import { AJUSTES, modo } from './dificultad.js';
import { espera } from './tiempo.js';
import { guarda } from './memoria.js';
import { vida, loro, fichas, sonido, trile } from './mundo.js';
import { mesa, explicadas, pintar, apuntar } from './estado.js';
import { comentar, rematar } from './habla.js';

export const minima = n => Math.max(Math.round((AJUSTES.minima + (n - 1) * AJUSTES.minimaSube) / 5) * 5, 5);
const redonda = n => { const p = n < 200 ? 5 : n < 2000 ? 10 : n < 10000 ? 50 : 100; return Math.floor(n / p) * p; };
// El tope de la mesa sube con la mínima: sin él, jugándotelo todo, Barbabola se quedaba sin nada en ocho o nueve rondas
export const tope = n => AJUSTES.tope > 0 ? minima(n) * AJUSTES.tope : Infinity;
const topado = () => tope(mesa.nivel) < Math.min(mesa.dinero, mesa.banca);
// Lo que puedes jugarte: la mínima, un cuarto, la mitad o todo. Si tienes más que el tope, las partes son del tope. Nunca más de lo que Barbabola puede pagar
export function opciones() {
  const mio = Math.min(mesa.dinero, tope(mesa.nivel)), max = Math.min(mio, mesa.banca), menos = Math.min(minima(mesa.nivel), max), lista = [{ n: menos, nombre: 'mínimo' }];
  for (const [n, nombre] of [[redonda(mio / 4), 'un cuarto'], [redonda(mio / 2), 'la mitad'], [max, 'todo']]) if (n > lista.at(-1).n && n <= max) lista.push({ n, nombre });
  lista.at(-1).nombre = topado() ? 'el tope' : 'todo';
  return lista;
}
const COMENTA = { 'mínimo': 'poco', 'un cuarto': 'bastante', 'la mitad': 'mucho', 'el tope': 'tope', 'todo': 'todo' }, MAXIMO = ['el tope', 'todo'];
// Plantarse sirve para apuntarse un récord y para guardar los logros: si no hay ni una cosa ni la otra, ni se ofrece
const superaRecord = () => mesa.dinero > Math.max(mesa.cuentas.empezo, guarda.lee(modo));
export const plante = () => ({ record: superaRecord() ? mesa.dinero : 0, logros: mesa.cuentas.logros.length });
// La primera vez que superas el récord, se explica
export function explicarPlante() {
  if (!superaRecord() || explicadas.has('plantarse')) return null;
  explicadas.add('plantarse');
  guarda.explicar(explicadas);
  return 'Si te *plantas*, te lo llevas y es tu *récord*';
}
// Y la primera vez que tienes más que el tope
export function explicarTope() {
  if (!topado() || explicadas.has('tope')) return null;
  explicadas.add('tope');
  guarda.explicar(explicadas);
  return 'Hay *un tope* por ronda, que sube con el nivel';
}

// Pone en el aro lo que te juegas
export async function jugarse({ n, nombre }) {
  mesa.elegida = nombre;
  mesa.apuesta = n; mesa.dinero -= n;
  pintar();
  vida.callar();
  vida.mirar('apuesta', 1.1);
  apuntar();
  const dicho = comentar(nombre === 'la mitad' && topado() ? 'bastante' : COMENTA[nombre], { siempre: nombre === 'todo' && mesa.cuentas.rondas > 0 });
  if (MAXIMO.includes(nombre)) {                // lo máximo: el loro también tiene algo que decir, cuando acabe él
    if (nombre === 'todo') rematar('todo', dicho).then(si => { if (!si && !loro.calma) loro.hacer('grazna'); });
    else dicho.then(() => { if (!loro.calma) loro.hacer('grazna'); });
  }
  await fichas.pasar('mio', 'apuesta', n);
}

// Eliges cuánto te juegas, o te plantas. Mientras, Barbabola acaba de cobrar o de pagar. Devuelve false si te plantas
export async function apostar() {
  apuntar();
  const lista = opciones(), cual = lista.findIndex(o => o.nombre === mesa.elegida || MAXIMO.includes(o.nombre) && MAXIMO.includes(mesa.elegida)), primera = !mesa.cuentas.rondas;
  vida.estado = 'espera';
  await Promise.race([mesa.caja, espera(600)]);
  ui.fueraGancho();                             // las fichas de apostar salen por ese lado
  ui.apostar(lista, { marcada: cual < 0 ? 0 : cual, plante: plante(), primera });
  const elige = await new Promise(ok => {
    for (const [i, b] of ui.monedas.entries()) b.onclick = () => { sonido.empezar(); espera(0).then(() => ok(lista[i])); };      // con espera, para que cortar() también lo pare
    ui.alPlantarse = () => { sonido.boton(); espera(0).then(() => ok(null)); };
  });
  ui.noApostar();
  ui.anunciar('');
  ui.fueraGancho();
  await mesa.caja;
  if (!elige) return false;
  await jugarse(elige);
  return true;
}

// ---------- Cobrar y pagar ----------
// Deja las manos libres y mueve el dinero de la mesa. No hace esperar: mientras, ya puedes ir apostando
export function liquidar(gana) {
  const total = mesa.apuesta;
  mesa.apuesta = 0;
  mesa.caja = (async () => {
    await trile.reposo(2);
    await trile.abrir(2);
    vida.mirar('apuesta', 1.6);
    if (gana > 0) { await fichas.pagar(gana); await fichas.recoger(mesa.dinero); }
    else if (gana < 0) await fichas.cobrar(mesa.banca);
    else if (total) await fichas.pasar('apuesta', 'mio', total);
  })();
}
