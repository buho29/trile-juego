// Lo que se recuerda de una vez para otra: el récord de cada modo (lo más que te has llevado a casa), los logros, la dificultad, la partida a medias y lo que ya sabes.
import { CLAVES, ponerModo } from './dificultad.js';
import { CHAPAS } from './logros.js';
import { COPAS } from './copas.js';
import { GENTE } from './frases.js';

const SUYO = 'barbabola.';
// Hubo una versión con otro personaje, y las claves eran trile.*: en el archivo suelto (file:), lo que haya se pasa una vez
if (location.protocol === 'file:') try {
  if (!localStorage.getItem('barbabola.pasado')) {
    for (const k of Object.keys(localStorage)) if (/^trile\.(dinero|dificultad|partida|logros)/.test(k)) localStorage.setItem(k.replace('trile.', SUYO), localStorage.getItem(k));
    localStorage.setItem('barbabola.pasado', '1');
  }
} catch { /* sin almacenamiento */ }
const delModo = clave => clave === 'facil' ? SUYO + 'dinero' : `${SUYO}dinero.${clave}`;       // el de antes de haber modos era del que ahora es fácil
export const VERSION = 1;                             // de la partida guardada: si cambia lo que lleva dentro, súbela y las viejas no se usan
// Antes invitaba a cerveza, y ahora a ron: en una partida guardada de entonces, se cambia una cosa por otra
function conRon(p) {
  const ron = k => k === 'cerveza' ? 'ron' : k;
  if (Array.isArray(p?.copas)) p.copas = p.copas.map(ron);
  if (p?.trago) p.trago.clave = ron(p.trago.clave);
  return p;
}
const sirve = p => p?.v === VERSION && [p.nivel, p.rondas, p.comodines, p.racha, p.dinero, p.banca, p.apuesta, p.cuentas?.empezo].every(n => Number.isFinite(n) && n >= 0)
  && p.copas.every(k => k in COPAS) && (!p.trago || p.trago.clave in COPAS) && p.corro.gente.every(g => g.clave in GENTE);
// Lo que falta en una partida guardada antes de que hubiera logros, y los que ya no existan
function alDia(p) {
  const c = p.cuentas, valen = lista => (lista ?? []).filter(k => k in CHAPAS);
  if (!CLAVES.includes(p.modo)) p.modo = c.modo ?? guarda.modo ?? 'medio';
  c.logros = valen(c.logros);
  c.hondo ??= p.dinero + p.apuesta;
  if (p.decidida) p.decidida.logros = valen(p.decidida.logros);
  return p;
}
export const guarda = {
  lee(clave) { try { return Number(localStorage.getItem(delModo(clave))) || 0; } catch { return 0; } },
  pon(clave, n) { try { localStorage.setItem(delModo(clave), n); } catch { /* sin almacenamiento */ } },
  borra(clave) { try { localStorage.removeItem(delModo(clave)); } catch { /* sin almacenamiento */ } },
  get modo() { try { const m = localStorage.getItem(SUYO + 'dificultad'); return CLAVES.includes(m) ? m : null; } catch { return null; } },      // null: aún no la ha elegido
  set modo(clave) { try { localStorage.setItem(SUYO + 'dificultad', clave); } catch { /* sin almacenamiento */ } },
  get visto() { try { return localStorage.getItem('trile.tutorial') === '1'; } catch { return false; } },
  ver() { try { localStorage.setItem('trile.tutorial', '1'); } catch { /* sin almacenamiento */ } },
  get explicadas() { try { return (localStorage.getItem('trile.explicadas') ?? '').split(','); } catch { return []; } },
  explicar(claves) { try { localStorage.setItem('trile.explicadas', [...claves].join()); } catch { /* sin almacenamiento */ } },
  get partida() { try { const p = conRon(JSON.parse(localStorage.getItem(SUYO + 'partida'))); return sirve(p) ? alDia(p) : null; } catch { return null; } },      // la que dejaste a medias
  set partida(p) { try { if (p) localStorage.setItem(SUYO + 'partida', JSON.stringify(p)); else localStorage.removeItem(SUYO + 'partida'); } catch { /* sin almacenamiento */ } },
  get logros() { try { return Object.fromEntries(Object.entries(JSON.parse(localStorage.getItem(SUYO + 'logros')) ?? {}).filter(([k, m]) => k in CHAPAS && CLAVES.includes(m))); } catch { return {}; } },      // { clave: el modo más difícil en el que lo tienes }
  set logros(l) { try { if (l) localStorage.setItem(SUYO + 'logros', JSON.stringify(l)); else localStorage.removeItem(SUYO + 'logros'); } catch { /* sin almacenamiento */ } },
};
ponerModo(guarda.modo ?? 'medio');
