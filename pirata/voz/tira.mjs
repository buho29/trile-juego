// Junta las frases ya cortadas en una sola grabación y mide cómo mueve la boca: node tira.mjs   Deja trabajo/pirata.wav y juego/ejemplo_web/voz_pirata.js. Después, mp3.py
import fs from 'node:fs'; import { wav } from './onda.mjs';
const C = JSON.parse(fs.readFileSync('trabajo/cortes.json', 'utf8')), HZ = 24000, HUECO = .25, T = [], X = [];
const calla = s => { for (let i = Math.round(s * HZ); i > 0; i--) X.push(0); };
if (new Set(C.map(c => c.f)).size !== C.length) throw Error('frases repetidas');
calla(HUECO);
for (const { n, f } of C) {
  const { x, hz } = wav(`trabajo/fr/${n}.wav`), V = HZ / 25, k = Math.ceil(x.length / V); let abre = '', aguda = '';
  if (hz !== HZ) throw Error('va a ' + hz);
  // la boca, 25 veces por segundo: lo que se abre (volumen) y lo aguda que suena (e, i y s la estiran; o y u la juntan)
  for (let i = 0; i < k; i++) { let s = 0, z = 0, m = 0; for (let j = i * V; j < Math.min((i + 1) * V, x.length); j++) { s += x[j] ** 2; m++; if (j && (x[j] > 0) !== (x[j - 1] > 0)) z++; } const r = Math.sqrt(s / m); abre += Math.min(Math.round(r / .24 * 9), 9); aguda += r < .01 ? 4 : Math.min(Math.round(z / m * HZ / 2 / 2600 * 9), 9); }
  T.push(`  ${JSON.stringify(f)}: [${+(X.length / HZ).toFixed(3)}, ${+(x.length / HZ).toFixed(3)}, '${abre}', '${aguda}'],`);
  for (const v of x) X.push(v); calla(HUECO);
}
const b = Buffer.alloc(44 + X.length * 2); b.write('RIFF', 0); b.writeUInt32LE(36 + X.length * 2, 4); b.write('WAVEfmt ', 8); b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(1, 22); b.writeUInt32LE(HZ, 24); b.writeUInt32LE(HZ * 2, 28); b.writeUInt16LE(2, 32); b.writeUInt16LE(16, 34); b.write('data', 36); b.writeUInt32LE(X.length * 2, 40);
X.forEach((v, i) => b.writeInt16LE(Math.max(-32767, Math.min(32767, Math.round(v * 32767))), 44 + i * 2)); fs.writeFileSync('trabajo/pirata.wav', b);
fs.writeFileSync('../../juego/ejemplo_web/voz_pirata.js', `// La voz del pirata: dónde está cada frase en sonidos/pirata.mp3 y cómo mueve la boca. La lee voz.js. Lo escribe pirata/voz/tira.mjs: no se cambia a mano.
export const FRASES_PIRATA = {
${T.join('\n')}
};
`);
console.log(C.length, 'frases', (X.length / HZ).toFixed(1), 's');
