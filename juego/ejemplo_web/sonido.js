// Todo el sonido se calcula al momento: no hay archivos de audio.
export class Sonido {
  constructor() {
    this.callado = false;
    this.volumen = 1;                      // de 0 a 1; si está callado, el que tendrá al volver
    try {
      this.callado = localStorage.getItem('trile.callado') === '1';
      this.volumen = Math.min(Number(localStorage.getItem('trile.volumen')) || 1, 1);
    } catch { /* sin almacenamiento */ }
    this.vasos = {};
  }

  // Los navegadores solo dejan sonar después de un clic
  empezar() {
    if (this.ctx) return void this.ctx.resume();
    const c = this.ctx = new AudioContext();
    this.salida = c.createGain();
    this.salida.gain.value = this.fuerza(this.suena);
    const limite = c.createDynamicsCompressor();
    this.salida.connect(limite).connect(c.destination);
    const n = c.sampleRate * 2, b = this.ruido = c.createBuffer(1, n, c.sampleRate), d = b.getChannelData(0);
    for (let i = 0; i < n; i++) d[i] = Math.random() * 2 - 1;
    for (const s of ['A', 'B', 'C', 'bola', 'copa']) {    // roce continuo de cada vaso con el tapete, de la bola y de la copa
      const f = c.createBufferSource(), grave = c.createBiquadFilter(), agudo = c.createBiquadFilter(), g = c.createGain(), pan = c.createStereoPanner();
      f.buffer = b; f.loop = true; f.playbackRate.value = 0.8 + Math.random() * 0.3;
      grave.type = 'lowpass'; grave.frequency.value = 400; agudo.type = 'highpass'; agudo.frequency.value = { bola: 900, copa: 500 }[s] ?? 180;
      g.gain.value = 0;
      f.connect(grave).connect(agudo).connect(g).connect(pan).connect(this.salida);
      f.start(0, Math.random() * 2);
      this.vasos[s] = { grave, g, pan };
    }
  }

  get suena() { return this.callado ? 0 : this.volumen; }
  fuerza(v) { return 0.9 * v * v; }        // al cuadrado, para que a media barra se oiga la mitad

  // Volumen general. Con guardar = false (mientras se arrastra la barra) solo se oye; llegar a 0 es callarlo
  ajustar(v, guardar = true) {
    this.callado = !v;
    this.salida?.gain.setTargetAtTime(this.fuerza(v), this.ctx.currentTime, 0.015);
    if (!guardar) return;
    if (v) this.volumen = v;
    try {
      localStorage.setItem('trile.callado', v ? '0' : '1');
      localStorage.setItem('trile.volumen', this.volumen);
    } catch { /* sin almacenamiento */ }
  }
  callar(si) { this.ajustar(si ? 0 : this.volumen); }

  // En pausa se para el audio entero, con un momento para que acabe el clic del botón
  dormir(si) {
    clearTimeout(this.sueno);
    if (!this.ctx) return;
    if (!si) return void this.ctx.resume();
    for (const s in this.vasos) this.vasos[s].g.gain.setTargetAtTime(0, this.ctx.currentTime, 0.025);
    this.sueno = setTimeout(() => this.ctx.suspend(), 250);
  }

  // velocidad en m/s; lado de -1 (izquierda) a 1
  roce(s, velocidad, lado) {
    const v = this.vasos[s];
    if (!v) return;
    const t = this.ctx.currentTime, x = Math.min(velocidad, 2.5);
    v.g.gain.setTargetAtTime(x < 0.02 ? 0 : (s === 'bola' ? 0.05 : 0.04) * Math.sqrt(x), t, 0.025);
    v.grave.frequency.setTargetAtTime(({ bola: 1800, copa: 1100 }[s] ?? 420) + 900 * x, t, 0.03);
    v.pan.pan.setTargetAtTime(Math.max(-0.7, Math.min(0.7, lado)), t, 0.03);
  }

  golpe(frecuencia, dura, volumen, tipo = 'sine', cuando = 0, cae = 0.6) {
    if (!this.ctx) return;
    const t = this.ctx.currentTime + cuando, o = this.ctx.createOscillator(), g = this.ctx.createGain();
    o.type = tipo;
    o.frequency.setValueAtTime(frecuencia, t);
    o.frequency.exponentialRampToValueAtTime(frecuencia * cae, t + dura);
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(volumen, t + 0.006);
    g.gain.exponentialRampToValueAtTime(0.0001, t + dura);
    o.connect(g).connect(this.salida);
    o.start(t); o.stop(t + dura + 0.02);
  }

  // entra: segundos que tarda en llegar a su volumen
  soplo(frecuencia, dura, volumen, cuando = 0, entra = 0) {
    if (!this.ctx) return;
    const t = this.ctx.currentTime + cuando, f = this.ctx.createBufferSource(), b = this.ctx.createBiquadFilter(), g = this.ctx.createGain();
    f.buffer = this.ruido; b.type = 'bandpass'; b.frequency.value = frecuencia; b.Q.value = 0.9;
    if (entra) { g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(volumen, t + entra); } else g.gain.setValueAtTime(volumen, t);
    g.gain.exponentialRampToValueAtTime(0.0001, t + dura);
    f.connect(b).connect(g).connect(this.salida);
    f.start(t, Math.random()); f.stop(t + dura + 0.02);
  }

  // Nota de campana con un par de armónicos
  nota(f, cuando, volumen = 0.12, dura = 0.9) {
    this.golpe(f, dura, volumen, 'sine', cuando, 1);
    this.golpe(f * 2.76, dura * 0.45, volumen * 0.28, 'sine', cuando, 1);
    this.golpe(f * 2, dura * 0.7, volumen * 0.3, 'triangle', cuando, 1);
  }

  posar() { this.golpe(150, 0.12, 0.0875); this.soplo(900, 0.06, 0.03); }
  cristal(volumen = 0.05) { this.nota(2093, 0, volumen, 0.5); this.golpe(5230, 0.12, volumen * 0.3, 'sine', 0, 1); }
  trago(cuando = 0) { this.golpe(170, 0.10, 0.22, 'sine', cuando, 1.9); this.golpe(120, 0.13, 0.16, 'sine', cuando + 0.09, 1.7); this.soplo(700, 0.10, 0.05, cuando + 0.02); }
  mordisco() { for (let i = 0; i < 4; i++) this.soplo(1100 + 900 * Math.random(), 0.05, 0.10, i * 0.055 + 0.02 * Math.random()); this.golpe(210, 0.07, 0.08, 'triangle'); }
  sonajero() { for (let i = 0; i < 7; i++) this.golpe(2300 + 1500 * Math.random(), 0.035, 0.03, 'triangle', i * 0.04 + 0.03 * Math.random(), 0.8); }      // pastillas que chocan
  pildora() { this.sonajero(); this.trago(0.42); }
  aliento() { for (const [f, v] of [[560, 0.24], [1150, 0.15], [2500, 0.035]]) this.soplo(f, 0.62, v, 0, 0.09); }      // «haaa», pegado a las gafas
  gente() { this.soplo(380, 0.3, 0.09, 0, 0.08); this.soplo(900, 0.16, 0.03, 0.1, 0.04); }      // ropa que roza al asomarse
  boton() { this.golpe(320, 0.07, 0.16, 'triangle'); this.soplo(2400, 0.03, 0.06); }
  probar() { this.nota(587, 0.04, 0.12, 0.18); }          // al soltar la barra del volumen
  pasar() { this.golpe(880, 0.04, 0.025, 'sine', 0, 1); }
  gana() { [392, 494, 587, 784].forEach((f, i) => this.nota(f, i * 0.085)); }
  pierde() { [220, 207.65, 155.56].forEach((f, i) => this.golpe(f, 0.55, 0.16, 'triangle', i * 0.17, 0.94)); }
  acusa() { this.golpe(98, 0.5, 0.4, 'triangle', 0, 0.8); this.soplo(500, 0.25, 0.16); this.nota(196, 0.02, 0.08, 0.7); }
  comodin() { [523, 659, 784, 1047, 1319].forEach((f, i) => this.nota(f, i * 0.07, 0.085, 1.1)); this.soplo(5200, 0.5, 0.035); }
  gastar() { this.soplo(3000, 0.35, 0.16); [784, 587, 392].forEach((f, i) => this.nota(f, 0.08 + i * 0.1, 0.07, 0.6)); }
}
