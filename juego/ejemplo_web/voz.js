// La voz de Remy y de la gente del bar. No hay grabaciones: lee la frase letra a letra (en español se pronuncia casi como se escribe) y hace
// cada sonido con números, como un sintetizador antiguo. De ahí sale también lo que abre la boca. Los números están afinados con el reconocedor
// de voz de Windows, que entiende unas ocho de cada diez frases de Remy.
const HZ = 22050, PASO = 0.004;                 // muestras por segundo, y cada cuánto cambian la boca y el tono

// Cada voz: tono (hercios), largo (de la garganta: por encima de 1, más grave y grande), ritmo, melodía (cuánto sube y baja) y aire
export const VOCES = {
  remy: { tono: 118, largo: 1, ritmo: 0.92, melodia: 1.35, aire: 0.10 },
  paco: { tono: 96, largo: 1.06, ritmo: 0.80, melodia: 0.9, aire: 0.22 },
  juani: { tono: 205, largo: 0.86, ritmo: 0.94, melodia: 1.35, aire: 0.12 },
  rizos: { tono: 138, largo: 0.97, ritmo: 1.0, melodia: 1.25, aire: 0.08 },
  anselmo: { tono: 88, largo: 1.08, ritmo: 0.78, melodia: 0.7, aire: 0.14 },
};

// Resonancias de la garganta (hercios), cuánta voz lleva y cuánto dura (segundos). Luego la boca: lo que se abre, lo que se junta en morros y lo que se estira
const VOCALES = {
  a: { f: [780, 1400, 2550], v: 1, d: 0.074, boca: [0.72, 0, 0.1] },
  e: { f: [450, 1950, 2600], v: 0.95, d: 0.066, boca: [0.42, 0, 0.45] },
  i: { f: [300, 2200, 2950], v: 0.82, d: 0.060, boca: [0.24, 0, 0.6] },
  o: { f: [500, 950, 2450], v: 0.95, d: 0.070, boca: [0.46, 0.7, 0] },
  u: { f: [330, 760, 2350], v: 0.80, d: 0.062, boca: [0.22, 1, 0] },
};
// ruido: [frecuencia, anchura, fuerza]. calla: silencio antes del golpe
const LABIOS = [0, 0.1, 0], FLOJA = [0.18, 0.1, 0.1];
const CONSONANTES = {
  p: { f: [250, 900, 2200], v: 0, d: 0.016, calla: 0.040, ruido: [900, 900, 0.10], boca: LABIOS },
  t: { f: [250, 1700, 2650], v: 0, d: 0.014, calla: 0.036, ruido: [3800, 1800, 0.12], boca: FLOJA },
  k: { f: [250, 1500, 2100], v: 0, d: 0.020, calla: 0.036, ruido: [1800, 700, 0.14], boca: FLOJA },
  b: { f: [260, 950, 2250], v: 0.42, d: 0.038, boca: LABIOS },
  d: { f: [270, 1600, 2600], v: 0.46, d: 0.034, boca: FLOJA },
  g: { f: [280, 1500, 2150], v: 0.44, d: 0.036, boca: FLOJA },
  m: { f: [250, 1000, 2200], v: 0.46, d: 0.052, nasal: true, boca: LABIOS },
  n: { f: [260, 1650, 2600], v: 0.46, d: 0.044, nasal: true, boca: FLOJA },
  ñ: { f: [260, 2050, 2750], v: 0.46, d: 0.056, nasal: true, boca: FLOJA },
  l: { f: [330, 1300, 2700], v: 0.62, d: 0.040, boca: FLOJA },
  r: { f: [360, 1400, 2350], v: 0.26, d: 0.022, boca: FLOJA },
  R: { f: [360, 1350, 2300], v: 0.45, d: 0.084, vibra: true, boca: FLOJA },
  y: { f: [280, 2100, 2900], v: 0.52, d: 0.044, boca: [0.2, 0, 0.4] },
  s: { f: [300, 1650, 2600], v: 0, d: 0.074, ruido: [4700, 1500, 0.20], boca: [0.12, 0, 0.35] },
  z: { f: [300, 1500, 2600], v: 0, d: 0.068, ruido: [5600, 3200, 0.10], boca: [0.16, 0, 0.1] },
  f: { f: [280, 1100, 2300], v: 0, d: 0.064, ruido: [4200, 3600, 0.08], boca: [0.05, 0, 0.1] },
  x: { f: [420, 1500, 2400], v: 0, d: 0.070, ruido: [1700, 800, 0.17], boca: [0.28, 0.1, 0] },
  C: { f: [280, 1900, 2700], v: 0, d: 0.056, calla: 0.030, ruido: [3300, 1100, 0.22], boca: [0.16, 0.4, 0] },
};
const PAUSAS = { ',': 0.13, ';': 0.18, ':': 0.18, '…': 0.30, '.': 0.24, '!': 0.24, '?': 0.24 };
const FLOJAS = new Set('de la el en y a que se te me lo un los las al del mi tu su con por o e le les os nos una es no si ya'.split(' '));       // palabras que se dicen de corrido
const PREGUNTAN = /^(qué|quién|dónde|cuánto|cuántos|cuándo|cómo|cuál)$/;

// ---------- De la frase a los sonidos ----------
const UNIDADES = 'cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis diecisiete dieciocho diecinueve veinte veintiuno veintidós veintitrés veinticuatro veinticinco veintiséis veintisiete veintiocho veintinueve'.split(' ');
const DECENAS = '_ _ _ treinta cuarenta cincuenta sesenta setenta ochenta noventa'.split(' '), CIENTOS = '_ ciento doscientos trescientos cuatrocientos quinientos seiscientos setecientos ochocientos novecientos'.split(' ');
export function enLetras(n) {
  if (n < 30) return UNIDADES[n];
  if (n < 100) return DECENAS[Math.floor(n / 10)] + (n % 10 ? ' y ' + UNIDADES[n % 10] : '');
  if (n === 100) return 'cien';
  if (n < 1000) return CIENTOS[Math.floor(n / 100)] + (n % 100 ? ' ' + enLetras(n % 100) : '');
  if (n < 1e6) return (n < 2000 ? 'mil' : enLetras(Math.floor(n / 1000)) + ' mil') + (n % 1000 ? ' ' + enLetras(n % 1000) : '');
  return enLetras(Math.floor(n / 1e6)) + ' millones';
}

// Letras de una palabra a sonidos: [sonido, acento]
function sonidos(palabra) {
  const salen = [], p = palabra.normalize('NFC');
  for (let i = 0; i < p.length; i++) {
    const c = p[i], s = p[i + 1] ?? '', suave = 'eiéí'.includes(s) && s;
    const tilde = 'áéíóú'.indexOf(c);
    if (tilde >= 0) salen.push(['aeiou'[tilde], true]);
    else if ('aeio'.includes(c)) salen.push([c]);
    else if (c === 'u' || c === 'ü') salen.push(['u']);
    else if (c === 'c') { if (s === 'h') { salen.push(['C']); i++; } else salen.push([suave ? 'z' : 'k']); }
    else if (c === 'q') { salen.push(['k']); if (s === 'u') i++; }
    else if (c === 'g') { if (s === 'u' && 'eiéí'.includes(p[i + 2] ?? '-')) { salen.push(['g']); i++; } else salen.push([suave ? 'x' : 'g']); }
    else if (c === 'l' && s === 'l') { salen.push(['y']); i++; }
    else if (c === 'r') { if (s === 'r') { salen.push(['R']); i++; } else salen.push([i && !'nls'.includes(p[i - 1]) ? 'r' : 'R']); }
    else if (c === 'y') salen.push([s && 'aeiouáéíóú'.includes(s) ? 'y' : 'i']);
    else if (c === 'x') salen.push(['k'], ['s']);
    else if (c !== 'h') { const k = { j: 'x', v: 'b', w: 'u' }[c] ?? c; if (k in CONSONANTES || k in VOCALES) salen.push([k]); }
  }
  // La sílaba fuerte: la de la tilde; si no la lleva, la penúltima si acaba en vocal, n o s, y si no, la última
  const nucleos = salen.map(([k], i) => i).filter(i => salen[i][0] in VOCALES && !(!salen[i][1] && 'iu'.includes(salen[i][0]) && (salen[i + 1]?.[0] in VOCALES || salen[i - 1]?.[0] in VOCALES)));
  if (!salen.some(([, a]) => a) && nucleos.length) salen[nucleos[Math.max(nucleos.length - (nucleos.length > 1 && /[aeiouns]$/.test(p) ? 2 : 1), 0)]][1] = true;
  if (FLOJAS.has(p)) for (const s of salen) s[1] = false;
  return salen.map(([k, fuerte], i) => ({ k, fuerte: !!fuerte, corta: 'iu'.includes(k) && !nucleos.includes(i) }));
}

// La frase entera, a trozos separados por pausas: { son: [...], pausa, pregunta (termina subiendo), grito }
function trozos(texto) {
  const limpio = texto.replace(/[*{}#«»"()]/g, ' ').replace(/(\d)\.(?=\d{3})/g, '$1').replace(/\d+/g, n => enLetras(+n)).replace(/€/g, ' euros').replace(/\.\.\./g, '…').toLowerCase(), lista = [];
  let resto = limpio;
  while (resto) {
    const m = resto.match(/^([^,;:…!?.]*)([,;:…!?.]*)/), palabras = m[1].replace(/[¿¡]/g, ' ').split(/\s+/).filter(Boolean), fin = m[2][0] ?? '';
    resto = resto.slice(Math.max(m[0].length, 1));
    if (!palabras.length) continue;
    lista.push({ son: palabras.flatMap(sonidos), pausa: PAUSAS[fin] ?? 0.1, pregunta: m[2].includes('?') && !palabras.some(p => PREGUNTAN.test(p)), grito: m[2].includes('!') || m[1].includes('¡') });
  }
  return lista;
}

// ---------- De los sonidos a la onda ----------
// Devuelve { muestras, hz, dura, boca(t) }; boca da [abre, morros, estira] en ese segundo
export function decir(texto, quien = 'remy', azar = Math.random) {
  const voz = VOCES[quien], cuadros = [];         // lo que toca en cada paso: resonancias, voz, ruido, tono y boca
  const nada = { f: [500, 1500, 2500], v: 0, ruido: null, boca: [0.04, 0, 0.1] };
  const mete = (s, segundos, tono, extra = {}) => { for (let i = Math.max(Math.round(segundos / PASO), 1); i > 0; i--) cuadros.push({ ...s, tono, ...extra }); };
  mete(nada, 0.03, 1);
  for (const { son, pausa, pregunta, grito } of trozos(texto)) {
    const n = son.length, ancho = voz.melodia * (grito ? 1.45 : 1), ultimaFuerte = son.findLastIndex(s => s.fuerte);
    for (const [i, { k, fuerte, corta }] of son.entries()) {
      const s = VOCALES[k] ?? CONSONANTES[k], u = i / Math.max(n - 1, 1), sigue = VOCALES[son[i + 1]?.k];
      // la melodía: baja poco a poco, sube en las sílabas fuertes, y acaba subiendo si pregunta y cayendo si no
      let tono = 1 + ancho * ((grito ? 0.16 : 0.08) - 0.20 * u + (fuerte ? 0.17 : 0));
      if (i > ultimaFuerte) tono = pregunta ? 1 + ancho * 0.42 * (0.5 + 0.5 * u) : tono - ancho * 0.10;
      else if (i === ultimaFuerte && pregunta) tono = 1 - ancho * 0.05;
      const f = k in VOCALES || !sigue ? s.f : s.f.map((x, j) => x + (sigue.f[j] - x) * ('gkx'.includes(k) ? 0.6 : 0.25));        // la consonante ya se parece a la vocal que viene
      const largo = (corta ? 0.55 : 1) * (fuerte ? 1.55 : 1.1) * (i >= n - 2 ? 1.35 : 1) / voz.ritmo;
      if (s.calla) mete({ ...nada, f, boca: s.boca }, s.calla / voz.ritmo, tono);
      mete({ f, v: s.v, ruido: s.ruido, nasal: s.nasal, vibra: s.vibra, boca: s.boca }, s.d * largo, tono, { grito });
    }
    mete(nada, pausa / voz.ritmo, 1);
  }
  mete(nada, 0.06, 1);

  const total = cuadros.length, porPaso = Math.round(HZ * PASO), muestras = new Float32Array(total * porPaso), bocas = new Float32Array(total * 3);
  // Cada número va detrás del que toca, sin saltos: así un sonido se funde con el siguiente
  const va = { f: [500, 1500, 2500], b: 1, v: 0, r: [4000, 1500, 0], tono: 1, boca: [0, 0, 0] }, hacia = (x, meta, tarda) => x + (meta - x) * (1 - Math.exp(-PASO / tarda));
  const filtros = Array.from({ length: 5 }, () => ({ a: 0, b: 0, c: 0, y1: 0, y2: 0 })), soplo = { a: 0, b: 0, c: 0, y1: 0, y2: 0 };
  const afina = (q, f, ancho) => { q.c = -Math.exp(-2 * Math.PI * ancho / HZ); q.b = 2 * Math.exp(-Math.PI * ancho / HZ) * Math.cos(2 * Math.PI * f / HZ); q.a = 1 - q.b - q.c; };
  const pasa = (q, x) => { const y = q.a * x + q.b * q.y1 + q.c * q.y2; q.y2 = q.y1; q.y1 = y; return y; };
  let fase = 0, temblor = 0, brillo = 0, t = 0;
  for (let c = 0; c < total; c++) {
    const q = cuadros[c];
    for (let j = 0; j < 3; j++) { va.f[j] = hacia(va.f[j], q.f[j], 0.021); va.boca[j] = hacia(va.boca[j], q.boca[j], 0.030); bocas[c * 3 + j] = va.boca[j]; }
    va.v = hacia(va.v, q.v * (q.vibra ? 0.35 + 0.65 * (Math.sin(2 * Math.PI * 27 * c * PASO) > 0 ? 1 : 0) : 1), q.v > va.v ? 0.009 : 0.007);
    va.b = hacia(va.b, q.nasal ? 1.6 : 1, 0.012);
    if (q.ruido) { va.r[0] = q.ruido[0]; va.r[1] = q.ruido[1]; }
    va.r[2] = hacia(va.r[2], q.ruido ? q.ruido[2] : 0, 0.006);
    va.tono = hacia(va.tono, q.tono, 0.045);
    temblor += (azar() - 0.5) * 0.006 - temblor * 0.12;
    const k = 1 / voz.largo, tono = voz.tono * va.tono * (1 + temblor);
    [va.f[0], va.f[1], va.f[2], 3450, 4300].forEach((f, j) => afina(filtros[j], Math.min(f * k, HZ * 0.45), [55, 72, 112, 205, 265][j] * (j ? va.b : 1)));
    afina(soplo, Math.min(va.r[0] * k, HZ * 0.46), va.r[1]);
    for (let i = 0; i < porPaso; i++, t++) {
      fase += tono / HZ;
      if (fase >= 1) fase -= 1;
      const abierta = 0.52, x = fase / abierta, aire = azar() * 2 - 1;
      const pulso = x < 1 ? 2 * x - 3 * x * x : 0;                     // cómo se abre y se cierra la garganta en cada vibración
      let y = (pulso + aire * voz.aire * (x < 1 ? 1 : 0.35)) * va.v;
      brillo += (y - brillo) * 0.7;                                    // la voz de verdad tiene poco agudo
      y = brillo;
      for (const f of filtros) y = pasa(f, y);
      muestras[t] = y * 0.30 + pasa(soplo, aire) * va.r[2] * 0.28;
    }
  }
  // Todas las frases, igual de fuertes
  let suma = 0, cuantas = 0;
  for (const m of muestras) if (Math.abs(m) > 0.004) { suma += m * m; cuantas++; }
  const sube = 0.11 / Math.max(Math.sqrt(suma / Math.max(cuantas, 1)), 1e-4);
  for (let i = 0; i < muestras.length; i++) muestras[i] = Math.tanh(muestras[i] * sube * 1.1) / 1.1;
  const dura = muestras.length / HZ;
  return { muestras, hz: HZ, dura, boca: s => { const c = Math.min(Math.max(Math.floor(s / PASO), 0), total - 1) * 3; return s >= dura ? [0, 0, 0] : [bocas[c], bocas[c + 1], bocas[c + 2]]; } };
}
