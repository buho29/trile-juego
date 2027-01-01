// Todo lo que se oye: efectos, voces, ambiente (la terraza del puerto) y música, cada uno con su volumen. Las grabaciones están en sonidos/, y de dónde sale cada una, en
// SOUNDZA-LICENSE.txt. Unos pocos ruidos (ruidos.js) no son grabaciones: se calculan al cargar.
// Están guardadas todas igual de fuertes: lo que se oye cada una se decide aquí, en decibelios (3 más se nota; 10 más suena el doble).
import { RUIDOS, grabar } from './ruidos.js';

const GOLPES = {
  vaso1: -8.9, vaso2: -8.9, vaso3: -8.9, cambio: -13.4, boton: -8.5,
  acierto: 3.2, fallo: 1.1, palmada: 10.4, susto: 0.4, comodin: 3, rasgar: -0.9, publico: 3.3,
  copa: -0.7, trago: -2.8, bocado1: -1.8, bocado2: -1.8, bocado3: -1.8, frasco1: -7.2, frasco2: -7.2, tragar: -7.2,
  aliento: -4.1, ropa: -12.1, latido: -6, hipo: 4.2, fantasma: -5.3, bostezo: -4.3,
  chapa: -12, arrastra: -32, rotulador: -29, sello: -15,
  graznido1: -7.5, graznido2: -8, gorjeo: -17.5, alas: -15,      // el loro
  moneda1: -13.5, moneda2: -13.5, moneda3: -13.5, moneda4: -13.5, calderilla: -17, monton: -11,      // los doblones
};
const CAE = ['moneda1', 'moneda2', 'moneda3', 'moneda4'];      // una moneda que cae
const VOCES = { pirata: -9, loro: -5.5 };      // quién habla: su grabación y sus decibelios
// Lo que suena sin parar mientras algo se mueve. claro: lo agudo que suena despacio, en hercios (más deprisa, más agudo)
const ROCES = {
  A: { de: 'roce', db: -10.6 }, B: { de: 'roce', db: -10.6 }, C: { de: 'roce', db: -10.6 },
  bola: { de: 'bola', db: -10.4 }, copa: { de: 'roce', db: -10.2 }, gafas: { de: 'gafas', db: -9.7, claro: 6000 },
};
// Lo que suena siempre de fondo, cada cosa en su canal
const FONDOS = { musica: { canal: 'musica', db: -1.3 }, terraza: { canal: 'ambiente', db: -15.7 } };
// Lo que dura cada vuelta de lo que se repite, en segundos. En el archivo hay MARGEN de más por delante y por detrás
const VUELTAS = { roce: 3.842154195, bola: 1.356530612, gafas: 2.257006803, terraza: 60, musica: 26.180952381 };
const MARGEN = 0.1;
// Volumen de fábrica de cada canal: la música y el ambiente empiezan a 0,7 para poder subirlos también
const DE_FABRICA = { general: 1, musica: 0.7, efectos: 1, voces: 0.8, ambiente: 0.7 };

const archivo = n => window.TRILE_SONIDOS?.[n + '.mp3'] ?? new URL(`./sonidos/${n}.mp3`, document.baseURI).href;      // dentro de pirata.html van incrustados
const clave = canal => canal === 'general' ? 'trile.volumen' : 'trile.volumen.' + canal;
const fuerza = db => 10 ** (db / 20);
const uno = (...lista) => lista[Math.floor(Math.random() * lista.length)];

export class Sonido {
  constructor() {
    this.callado = false;
    this.volumen = { ...DE_FABRICA };      // de 0 a 1; si está callado, el general es el que tendrá al volver
    try {
      this.callado = localStorage.getItem('trile.callado') === '1';
      for (const c in this.volumen) {
        const v = parseFloat(localStorage.getItem(clave(c)));
        if (v >= 0) this.volumen[c] = Math.min(v, 1);
      }
    } catch { /* sin almacenamiento */ }
    this.grabado = {};
    this.hablando = {};                    // lo que está diciendo cada uno
    this.entra = {};                       // segundos de silencio que hay que saltarse en cada grabación
    this.roces = {};
    for (const n in RUIDOS) { this.grabado[n] = grabar(RUIDOS[n]()); this.entra[n] = 0; }
    this.cargar();
  }

  // Se abren al cargar la página, sin esperar al primer clic. Si falta alguna, el juego sigue sin ella
  async cargar() {
    for (const quien in VOCES) this.cargarVoz(quien);
    const c = new OfflineAudioContext(1, 1, 48000);
    await Promise.all([...Object.keys(GOLPES), ...Object.keys(VUELTAS)].filter(n => !(n in RUIDOS)).map(async n => {
      try {
        const b = this.grabado[n] = await c.decodeAudioData(await (await fetch(archivo(n))).arrayBuffer());
        this.entra[n] = Math.max(b.getChannelData(0).findIndex(x => Math.abs(x) > 0.002), 0) / b.sampleRate;      // algunos navegadores añaden silencio al abrir un MP3
      } catch (e) { console.warn('Sin el sonido ' + n, e); }
    }));
    this.cargado = true;
    this.rodar();
  }

  // Todo lo que dice uno, en una sola grabación. Van aparte: son las más largas y no tienen que retrasar a las demás
  async cargarVoz(quien) {
    try { this.grabado[quien] = await new OfflineAudioContext(1, 1, 24000).decodeAudioData(await (await fetch(archivo(quien))).arrayBuffer()); }
    catch (e) { console.warn('Sin la voz de ' + quien, e); }
  }

  // Los navegadores solo dejan sonar después de un clic
  empezar() {
    if (this.ctx) return void this.ctx.resume();
    const c = this.ctx = new AudioContext(), nodo = (v, a) => { const g = c.createGain(); g.gain.value = v; g.connect(a); return g; };
    const limite = c.createDynamicsCompressor();
    limite.connect(c.destination);
    this.salida = nodo(this.cuanto('general', this.suena), limite);
    this.canales = Object.fromEntries(['musica', 'efectos', 'voces', 'ambiente'].map(k => [k, nodo(this.cuanto(k, this.volumen[k]), this.salida)]));
    // La voz, con un poco del eco del bar
    const eco = c.createConvolver(), sala = c.createBuffer(1, c.sampleRate * 0.32, c.sampleRate), q = sala.getChannelData(0);
    for (let i = 0, y = 0; i < q.length; i++) q[i] = (y += ((Math.random() * 2 - 1) * Math.exp(-i / c.sampleRate / 0.075) - y) * 0.35);
    eco.buffer = sala;
    this.boca = nodo(1, this.canales.voces);
    this.boca.connect(eco).connect(nodo(0.20, this.canales.voces));
    this.rodar();
  }

  // Pone en marcha lo que se repite, cuando ya hay grabaciones y permiso para sonar
  rodar() {
    if (!this.ctx || !this.cargado || this.fondos) return;
    const c = this.ctx;
    const gira = de => {
      const n = c.createBufferSource(), g = c.createGain();
      g.gain.value = 0;
      if (this.grabado[de]) { n.buffer = this.grabado[de]; n.loop = true; n.loopStart = MARGEN; n.loopEnd = MARGEN + VUELTAS[de]; }
      return { n, g };
    };
    this.fondos = Object.entries(FONDOS).map(([de, { canal, db }]) => {
      const { n, g } = gira(de);
      n.connect(g).connect(this.canales[canal]);
      n.start(0, MARGEN);
      return { g, v: fuerza(db) };
    });
    for (const [s, { de }] of Object.entries(ROCES)) {
      const { n, g } = gira(de), filtro = c.createBiquadFilter(), pan = c.createStereoPanner();
      filtro.type = 'lowpass';
      n.playbackRate.value = 0.94 + Math.random() * 0.12;      // los tres vasos, que no suenen iguales
      n.connect(filtro).connect(g).connect(pan).connect(this.canales.efectos);
      n.start(0, MARGEN + Math.random() * VUELTAS[de]);
      this.roces[s] = { filtro, g, pan };
    }
    this.fondo(!this.dormido, 0.5);
  }
  // Sube o baja la música y el bar, tardando más o menos eso
  fondo(si, tarda) { for (const { g, v } of this.fondos ?? []) g.gain.setTargetAtTime(si ? v : 0, this.ctx.currentTime, tarda / 3); }

  get suena() { return this.callado ? 0 : this.volumen.general; }
  cuanto(canal, v) { return (canal === 'general' ? 0.9 : 1) * v * v; }        // al cuadrado, para que a media barra se oiga la mitad

  // Volumen de un canal, o el general. Con guardar = false (mientras se arrastra la barra) solo se oye; llevar el general a 0 es callarlo
  ajustar(canal, v, guardar = true) {
    const general = canal === 'general';
    if (general) this.callado = !v;
    (general ? this.salida : this.canales?.[canal])?.gain.setTargetAtTime(this.cuanto(canal, v), this.ctx.currentTime, 0.015);
    if (!guardar) return;
    if (v || !general) this.volumen[canal] = v;
    try {
      localStorage.setItem('trile.callado', this.callado ? '1' : '0');
      localStorage.setItem(clave(canal), this.volumen[canal]);
    } catch { /* sin almacenamiento */ }
  }
  callar(si) { this.ajustar('general', si ? 0 : this.volumen.general); }

  // En pausa se para el audio entero, con un momento para que acabe el clic del botón y se apague la música
  dormir(si) {
    clearTimeout(this.sueno);
    this.dormido = si;
    if (!this.ctx) return;
    if (!si) { this.ctx.resume(); this.fondo(true, 0.5); return; }
    for (const s in this.roces) this.roces[s].g.gain.setTargetAtTime(0, this.ctx.currentTime, 0.025);
    this.fondo(false, 0.25);
    this.sueno = setTimeout(() => this.ctx.suspend(), 350);
  }
  // En pausa, al mover una barra: se oye un momento cómo queda y se vuelve a dormir
  asomar() {
    this.dormir(false);
    this.sueno = setTimeout(() => this.dormir(true), 1600);
  }

  // velocidad en m/s; lado de -1 (izquierda) a 1
  roce(s, velocidad, lado) {
    const r = this.roces[s];
    if (!r) return;
    const { db, claro = 1600 } = ROCES[s], t = this.ctx.currentTime, x = Math.min(velocidad, 2.5);
    r.g.gain.setTargetAtTime(x < 0.02 ? 0 : fuerza(db) * Math.sqrt(x), t, 0.025);
    r.filtro.frequency.setTargetAtTime(claro + 2600 * x, t, 0.03);
    r.pan.pan.setTargetAtTime(Math.max(-0.7, Math.min(0.7, lado)), t, 0.03);
  }

  // Suena una grabación. cuando: dentro de cuántos segundos; f: 1 es su volumen; tono: 1 es el suyo; lado: de -1 (izquierda) a 1
  toca(n, { cuando = 0, f = 1, tono = 1, canal = 'efectos', lado = 0 } = {}) {
    if (!this.ctx || !this.grabado[n]) return;
    const s = this.ctx.createBufferSource(), g = this.ctx.createGain();
    s.buffer = this.grabado[n];
    s.playbackRate.value = tono;
    g.gain.value = f * fuerza(GOLPES[n]);
    s.connect(g);
    (lado ? g.connect(this.al(lado)) : g).connect(this.canales[canal]);
    s.start(this.ctx.currentTime + cuando, this.entra[n]);
  }

  al(lado) { const pan = this.ctx.createStereoPanner(); pan.pan.value = Math.max(-0.7, Math.min(0.7, lado)); return pan; }

  // Una frase: de qué segundo de su grabación, y cuánto dura (voz.js y voz_loro.js). lado, de -1 a 1. Si estaba diciendo otra, la deja
  decir({ de, dura }, lado = 0, quien = 'pirata') {
    this.callarVoz(quien);
    if (!this.ctx || de === null || !this.grabado[quien]) return;
    const s = this.ctx.createBufferSource(), g = this.ctx.createGain();
    s.buffer = this.grabado[quien]; g.gain.value = fuerza(VOCES[quien]);
    s.connect(g).connect(this.al(lado)).connect(this.boca);
    s.start(0, de, dura);
    this.hablando[quien] = { s, g };
  }
  callarVoz(quien = 'pirata') {
    const h = this.hablando[quien];
    this.hablando[quien] = null;
    if (!h) return;
    h.g.gain.setTargetAtTime(0, this.ctx.currentTime, 0.02);
    h.s.stop(this.ctx.currentTime + 0.12);
  }

  posar() { this.toca(uno('vaso1', 'vaso2', 'vaso3'), { tono: 0.95 + 0.1 * Math.random() }); }
  pasar() { this.toca('cambio'); }
  boton() { this.toca('boton'); }
  probar() { this.posar(); }               // al soltar la barra del volumen

  gana() { this.toca('acierto'); this.toca('publico', { cuando: 0.2, canal: 'ambiente' }); }
  pierde() { this.toca('fallo'); }
  acusa() { this.toca('palmada'); this.toca('susto', { cuando: 0.12 }); }
  comodin() { this.toca('comodin'); }
  gastar() { this.toca('rasgar'); }

  // Lo que ofrece Barbabola
  cristal() { this.toca('copa'); }
  trago() { this.toca('trago'); }
  mordisco() { this.bocados = (this.bocados ?? 0) % 3 + 1; this.toca('bocado' + this.bocados); }
  sonajero() { this.toca('frasco1'); }
  pildora() { this.toca('frasco2'); this.toca('tragar', { cuando: 0.42 }); }

  // Y lo que te hace: los llama efectos.js, con lo que se nota (0 a 1)
  latido(f) { this.toca('latido', { f }); }
  hipo(f) { this.toca('hipo', { f, tono: 0.96 + 0.08 * Math.random() }); }
  fantasma(f) { this.toca('fantasma', { f }); }
  bostezo(f) { this.toca('bostezo', { f }); }

  // Los ruidos del loro (loro.js). Los del pico van con las voces
  loro(que, f, lado) { this.toca(que, { f, lado, tono: 0.95 + 0.1 * Math.random(), canal: que === 'alas' ? 'efectos' : 'voces' }); }

  // El dinero: una moneda que cae, un montón que se posa o que se arrastra
  ficha() { this.toca(uno(...CAE), { f: 0.7 + 0.5 * Math.random(), tono: 0.94 + 0.12 * Math.random() }); }
  fichas(n = 3) { for (let i = 0; i < n; i++) this.toca(uno(...CAE), { cuando: 0.09 * (1 - 0.62 ** i) / 0.38, f: 0.85 ** i, tono: 0.94 + 0.12 * Math.random() }); }
  // Las chapas de los logros, una detrás de otra
  chapa(n = 1) { for (let i = 0; i < Math.min(n, 4); i++) this.toca('chapa', { cuando: 0.13 * i, f: 0.9 ** i, tono: 0.95 + 0.05 * i + 0.04 * Math.random() }); }
  // Los cofres: monedas que se mueven dentro (n: cuánto baja o sube el montón, de 0 a 1) y una tapa que se cierra
  monedas(n) { this.toca(n < 0.12 ? 'calderilla' : 'monton', { f: 0.6 + 0.6 * Math.min(n, 1), tono: 0.92 + 0.12 * Math.random() }); }
  tapa() { this.toca('palmada', { f: 0.55, tono: 0.70 }); this.toca('vaso2', { cuando: 0.015, f: 1.3, tono: 0.62 }); }
  arrastra(dura) {
    const tono = 0.9 / Math.max(dura, 0.3) * 0.98;
    this.toca('arrastra', { tono });
    this.toca('calderilla', { tono: Math.min(tono, 1.25), cuando: 0.03, f: 0.32 });      // las monedas, que tintinean; más bajas que en los cofres
  }

  // La repetición y la cuenta
  rotulador() { this.toca('rotulador', { tono: 0.92 + 0.16 * Math.random() }); }
  imprime() { this.toca('ropa', { f: 1.5, tono: 0.72 }); }      // el pergamino de la cuenta, que se desenrolla
  sello() { this.toca('sello'); }

  aliento() { this.toca('aliento'); }
  gente() { this.toca('ropa'); }           // ropa que roza al asomarse
}
