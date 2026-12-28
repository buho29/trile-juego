// Ruidos hechos con números, sin grabaciones: fichas, chapas, la cámara de seguridad, el rotulador y la impresora de la cuenta.
// Cada uno devuelve sus muestras, de -1 a 1. Lo fuerte que suena cada uno se decide en sonido.js, como los demás.
const HZ = 32000, { sin, exp, PI, random, max, min, floor, tanh } = Math;
const hacer = (dura, f) => Float32Array.from({ length: floor(dura * HZ) }, (_, i) => f(i / HZ));
const ruido = () => random() * 2 - 1;
// Filtro que deja pasar lo que hay alrededor de una frecuencia
const paso = (hz, ancho) => { const c = -exp(-2 * PI * ancho / HZ), b = 2 * exp(-PI * ancho / HZ) * Math.cos(2 * PI * hz / HZ), a = 1 - b - c; let y1 = 0, y2 = 0; return x => { const y = a * x + b * y1 + c * y2; y2 = y1; y1 = y; return y; }; };
const sube = (t, a, b) => { const x = min(max((t - a) / (b - a), 0), 1); return x * x * (3 - 2 * x); };

// Una ficha que cae sobre otra: cuatro resonancias muy cortas y el golpe
function ficha() {
  const k = 0.93 + 0.14 * random(), M = [[2480, 1, 0.011], [3920, 0.75, 0.008], [5870, 0.5, 0.006], [8350, 0.28, 0.004]].map(([f, a, d]) => [f * k * (0.985 + 0.03 * random()), a, d, random() * 6.3]);
  return hacer(0.075, t => 0.34 * M.reduce((s, [f, a, d, p]) => s + a * exp(-t / d) * sin(2 * PI * f * t + p), 0) * min(t / 0.0003, 1) + 0.5 * ruido() * exp(-t / 0.0011));
}
// Una chapa de botella que cae en el mostrador: da cuatro botes, cada vez más seguidos, y tiembla hasta pararse
function chapa() {
  const M = [[3150, 1, 0.055], [4870, 0.8, 0.042], [7240, 0.55, 0.028], [9900, 0.3, 0.016]].map(([f, a, d]) => [f * (0.99 + 0.02 * random()), a, d, random() * 6.3]);
  const botes = [[0, 1], [0.135, 0.55], [0.225, 0.34], [0.285, 0.22], ...Array.from({ length: 9 }, (_, i) => [0.325 + 0.021 * i * (1 - 0.03 * i), 0.15 * 0.86 ** i])];
  return hacer(0.75, t => botes.reduce((s, [t0, v], i) => { const x = t - t0; return x < 0 ? s : s + v * (0.30 * M.reduce((q, [f, a, d, p]) => q + a * exp(-x / (d * (i > 3 ? 0.5 : 1))) * sin(2 * PI * f * (1 + 0.012 * i) * x + p), 0) * min(x / 0.0003, 1) + 0.4 * ruido() * exp(-x / 0.0012)); }, 0));
}
// Un montón arrastrado por el tapete, con las fichas que tiemblan
function arrastra() {
  const bajo = paso(700, 900), roza = paso(2100, 1500), golpes = Array.from({ length: 15 }, () => [0.05 + 0.75 * random(), 2600 + 2200 * random(), 0.25 + 0.5 * random()]);
  return hacer(0.9, t => {
    const f = sube(t, 0, 0.10) * (1 - sube(t, 0.68, 0.9)), n = ruido();
    return f * (1.6 * bajo(n) + 0.6 * roza(n) * (0.7 + 0.3 * sin(2 * PI * 23 * t))) + 0.16 * f * golpes.reduce((s, [t0, hz, a]) => t < t0 ? s : s + a * exp(-(t - t0) / 0.007) * sin(2 * PI * hz * (t - t0)), 0);
  });
}
// El motor del zoom: arranca, gira y se para en seco
function zoom() {
  let fase = 0;
  const cuerpo = paso(1500, 1200);
  return hacer(0.17, t => {
    fase += (620 + 520 * sube(t, 0, 0.10)) / HZ;
    const clic = t > 0.125 ? exp(-(t - 0.125) / 0.004) * ruido() * 0.7 : exp(-t / 0.002) * ruido() * 0.4;
    return 0.55 * cuerpo((fase % 1) * 2 - 1 + 0.25 * ruido()) * sube(t, 0, 0.015) * (1 - sube(t, 0.115, 0.13)) + clic;
  });
}
// La imagen que se va y vuelve en un monitor viejo
function corte() {
  const n = paso(2600, 3400), zumba = paso(110, 60);
  return hacer(0.42, t => { const f = sube(t, 0, 0.03) * (1 - sube(t, 0.22, 0.42)); return f * (0.75 * n(ruido()) * (0.6 + 0.4 * (sin(2 * PI * 57 * t) > 0 ? 1 : 0)) + 2.2 * zumba(ruido())) + 0.6 * exp(-t / 0.02) * sin(2 * PI * 95 * t); });
}
// Rotulador sobre cristal
function rotulador() {
  const a = paso(3100, 500), b = paso(1500, 700);
  let fase = 0;
  return hacer(0.42, t => { fase += (1750 + 420 * sin(2 * PI * 2.3 * t)) / HZ; const f = sube(t, 0, 0.05) * (1 - sube(t, 0.32, 0.42)), n = ruido(); return f * (0.9 * a(n) + 0.6 * b(n) + 0.05 * sin(2 * PI * fase)); });
}
// La impresora de la cuenta: un tirón por línea
function imprime() {
  const caja = paso(1350, 900), motor = paso(420, 300);
  return hacer(1.32, t => {
    const u = t / 0.078, x = (u - floor(u)) * 0.078, anda = t < 1.25 ? sube(x, 0, 0.004) * (1 - sube(x, 0.048, 0.058)) : 0, dientes = sin(2 * PI * 215 * t) > 0 ? 1 : -1;
    return anda * (0.65 * caja(dientes * 0.6 + ruido() * 0.7) + 0.9 * motor(dientes)) * (0.85 + 0.15 * sin(floor(u) * 2.4));
  });
}
// Un sello de goma contra el mostrador
function sello() { const g = paso(320, 260); return hacer(0.22, t => tanh(1.5 * exp(-t / 0.035) * sin(2 * PI * (150 - 260 * t) * t) + 1.3 * g(ruido()) * exp(-t / 0.018))); }

export const RUIDOS = { ficha1: ficha, ficha2: ficha, ficha3: ficha, ficha4: ficha, chapa, arrastra, zoom, corte, rotulador, imprime, sello };
export const grabar = muestras => { const b = new AudioBuffer({ length: muestras.length, sampleRate: HZ, numberOfChannels: 1 }); b.copyToChannel(muestras, 0); return b; };
