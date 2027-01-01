// El récord y los logros: cuándo se ganan, qué se guarda al dejar una partida y cómo se cuenta.
import { ui } from './interfaz.js';
import { enDinero } from './tema.js';
import { modo } from './dificultad.js';
import { esNuevo, ganados, CHAPAS, comoSeGana } from './logros.js';
import { espera } from './tiempo.js';
import { guarda } from './memoria.js';
import { copas, vida, sonido } from './mundo.js';
import { aMedias, mesa } from './estado.js';

export const tuyo = p => p.dinero + (p.decidida?.bien === false ? 0 : p.apuesta);
// Lo que se apunta como récord al dejarla así, o 0 si no lo supera. Una apuesta sin resolver no cuenta: si no, empezar otra serviría para salvarla
function recordDe(p) {
  const n = p.dinero + (p.decidida?.bien ? p.apuesta + Math.min(p.apuesta * p.decidida.por, p.banca) : 0);
  return !p.probando && n > Math.max(p.cuentas.empezo, guarda.lee(p.modo)) ? n : 0;
}
// Los logros que has ganado en ella y aún no has guardado, y los que te llevas al dejarla así. Con todo apostado y sin haber acertado, ninguno, por lo mismo
const sinGuardar = p => [...p.cuentas.logros, ...(p.decidida?.logros ?? [])];
const logrosDe = p => !p.probando && (p.dinero || p.decidida?.bien) ? sinGuardar(p) : [];
const cuantos = n => `${n}\u00a0logro${n === 1 ? '' : 's'}`;
export function guardarLogros(claves, clave) {
  const tengo = guarda.logros, nuevos = claves.filter(k => esNuevo(k, clave, tengo));
  if (nuevos.length) guarda.logros = { ...tengo, ...Object.fromEntries(nuevos.map(k => [k, clave])) };
}
// Al empezar otra o cambiar de modo, lo que llevabas cuenta para el récord y los logros se guardan
export function guardarPremios() {
  const p = aMedias(), record = p && recordDe(p);
  if (record) guarda.pon(p.modo, record);
  if (p) guardarLogros(logrosDe(p), p.modo);
}
// Eso mismo, en palabras; si no se guarda nada, lo que pierdes. de: de qué modo es el récord, si hay que decirlo
export function siLaDejas(p, de = '') {
  const record = recordDe(p), logros = logrosDe(p).length, pierde = sinGuardar(p).length - logros;
  const si = [record && `tu récord${de} será *${enDinero(record)}*`, logros && `guardas *${cuantos(logros)}*`].filter(Boolean);
  return si.length ? si.join(' y ') : `pierdes tus *${enDinero(tuyo(p))}*${pierde ? ` y *${cuantos(pierde)}*` : ''}`;
}

// Los logros que se ganan con esta ronda. Se miran en cuanto se sabe el resultado, y se apuntan con él: así da igual cuándo salgas
export function queLogros({ bien, por, pillado, pronto }) {
  const gana = bien ? Math.min(mesa.apuesta * por, mesa.banca) : 0;
  return ganados({
    bien, gana, pillado, faena: pillado && pronto, apostado: mesa.apuesta, todo: !mesa.dinero,
    racha: bien ? mesa.racha + 1 : 0, nivel: bien ? mesa.nivel + 1 : mesa.nivel, dinero: bien ? mesa.dinero + mesa.apuesta + gana : mesa.dinero, banca: mesa.banca - gana,
    tragos: mesa.trago ? copas.vacias.length : 0, mentira: !!mesa.chivatazo && !mesa.chivatazo.verdad, salvado: !bien && !mesa.dinero && mesa.comodines > 0, hondo: mesa.cuentas.hondo,
  }, { llevas: mesa.cuentas.logros, tengo: guarda.logros, modo });
}
// Los enseña en grande, mientras Barbabola paga, y se quedan con lo demás que tienes
export async function lucir(claves) {
  const varios = claves.length > 1;
  vida.callar();
  ui.anunciar(varios ? `{Has ganado} ${cuantos(claves.length)}` : `{Logro} ${CHAPAS[claves[0]].nombre}`, [varios ? enFila(claves) : comoSeGana(claves[0]), mesa.banca ? `Se guarda${varios ? 'n' : ''} si te *plantas*` : `Te ${varios ? 'los' : 'lo'} *llevas*`], 'bien');
  ui.lucir(claves, modo); sonido.chapa(claves.length);
  await espera(2050);
  ui.anunciar('');                              // se va con la chapa: si no, el letrero seguiría ahí mientras apuestas
  mesa.cuentas.logros.push(...claves);
}
// Sus nombres, en una frase
export function enFila(claves) {
  const n = claves.map(k => `*${CHAPAS[k].nombre}*`), van = n.length > 3 ? [...n.slice(0, 2), `${n.length - 2} más`] : n, ultimo = van.at(-1);
  return van.length > 1 ? `${van.slice(0, -1).join(', ')} ${/^\*I/.test(ultimo) ? 'e' : 'y'} ${ultimo}` : ultimo;
}
