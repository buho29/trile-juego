// La voz de Barbabola. Está grabada: sonidos/pirata.mp3 lleva sus frases seguidas, y voz_pirata.js dice dónde está cada una y cómo mueve la boca.
// Una frase que no esté allí (nueva, cambiada o sin grabar) sale en el bocadillo, pero no suena.
import { FRASES_PIRATA } from './voz_pirata.js';

// frase: [segundo en que empieza, lo que dura, lo que abre la boca, lo agudo que suena]. Los dos últimos, de 0 a 9 y 25 veces por segundo
const FRASES = FRASES_PIRATA, POR_SEGUNDO = 25;

// Devuelve { de, dura, boca(t) }: desde qué segundo de la grabación (null si no está grabada), cuánto dura, y [abre, morros, estira] en ese segundo
export function decir(texto) {
  const f = FRASES[texto];
  if (!f) { const dura = 0.8 + texto.length * 0.055; return { de: null, dura, boca: t => t < dura ? [0.22 + 0.2 * Math.sin(t * 22), 0, 0.1] : [0, 0, 0] }; }
  const [de, dura, abre, agudo] = f;
  const lee = (n, t) => { const x = Math.min(Math.max(t * POR_SEGUNDO - 0.5, 0), n.length - 1), i = Math.floor(x); return +n[i] + ((n[i + 1] ?? n[i]) - n[i]) * (x - i); };
  return { de, dura, boca(t) {
    if (t >= dura) return [0, 0, 0];
    const a = lee(abre, t), z = lee(agudo, t);          // lo agudo (e, i, s) estira los labios, y lo grave (o, u) los junta
    return [Math.min(a * 0.12, 0.75), a > 1 ? Math.min(Math.max(3 - z, 0) * 0.28, 0.7) : 0, Math.min(Math.max(z - 3.5, 0) * 0.15, 0.6)];
  } };
}
