// El loro del puerto. Está posado en la barandilla: respira, parpadea, mira de un lado a otro y, cuando no hay nada en juego, hace de las suyas.
// Con los vasos en marcha se queda casi quieto (calma), y no sabe nada: nunca mira la bola ni las manos. Al perder saca el catalejo, y es él quien enseña la repetición (catalejo.js).
// El modelo, assets/loro.glb, sale de pirata/barbabola_completo.blend. No trae movimientos: se calculan todos aquí, hueso a hueso.
import * as THREE from 'three';
import { GLTFLoader } from './lib/loaders/GLTFLoader.js';
import { FRASES_LORO } from './voz_loro.js';

const { clamp, smoothstep, lerp } = THREE.MathUtils, { sin, cos, exp, max, min, abs, PI } = Math;
const V = (...a) => new THREE.Vector3(...a), Q = () => new THREE.Quaternion(), RAD = PI / 180;
// Sus ejes: x, a su izquierda; y, arriba; z, hacia donde mira. Mide 1,43 de las patas a la cabeza. Los ángulos, en grados
const ARRIBA = V(0, 1, 0), ATRAS = V(0, 0, -1), IZQUIERDA = V(1, 0, 0);
const PATAS = V(0, -0.388, 0), CABEZA = V(0, 0.70, 0.05);      // dónde apoya y desde dónde mira
const CORRE = 0.40;                                // metros que se acerca a Barbabola por la barandilla en ventanas casi cuadradas o en vertical: en su sitio lo taparía el panel de apostar
const DELANTE = 1;                                 // la capa en la que se dibuja en la repetición, aparte de la escena
const SOL = 225;                                   // y hacia dónde se vuelve ahí, para que el sol de la tarde le dé de lado

// Dónde va un ala cuando no está plegada ni batiendo: la muñeca, hacia dónde saca el codo, adónde apunta la punta y cuánto se retuerce, para que dé la cara buena
const ALAS = {
  saca: { lado: 'L', muneca: [0.46, 0.04, 0.24], codo: [1, -0.1, -0.5], punta: [-0.25, 0.10, 0.95], vuelta: 70 },
  ojo: { lado: 'L', muneca: [0.205, 0.655, 0.33], codo: [0.9, -0.5, 0.2], punta: [-0.55, 0.55, 0.6], vuelta: 60 },
  barriga: { lado: 'L', muneca: [0.33, 0.03, 0.34], codo: [0.9, -0.3, -0.4], punta: [-0.8, -0.25, 0.45], vuelta: 110 },
  secreto: { lado: 'R', muneca: [-0.32, 0.50, 0.33], codo: [-0.9, -0.6, 0.1], punta: [0.42, 0.85, 0.18], vuelta: 180 },
};
// Y dónde queda entonces el catalejo: el ocular, y hacia dónde mira
const TUBO = { saca: [[0.40, 0.04, 0.30], [-0.15, 0.30, 0.94]], ojo: [[0.140, 0.742, 0.168], [0.06, 0.02, 1]], barriga: [[0.34, 0, 0.36], [-0.62, 0.18, 0.76]] };

// ---------- Curvas ----------
const LLEGA = { s: u => u * u * (3 - 2 * u), r: u => 1 - (1 - u) ** 3, a: u => u * u, g: u => 1 + 2.35 * (u - 1) ** 3 + 1.35 * (u - 1) ** 2 };      // suave; de golpe; arrancando; y pasándose un poco
// El valor en el segundo t de una lista de [segundo, valor, cómo llega]
function curva(t, ...k) {
  if (t <= k[0][0]) return k[0][1];
  for (let i = 1; i < k.length; i++) if (t < k[i][0]) { const [a, u] = k[i - 1], [b, v, m = 's'] = k[i]; return u + (v - u) * LLEGA[m]((t - a) / (b - a)); }
  return k.at(-1)[1];
}
const rato = (t, dura, sube = 0.16, baja = 0.25) => smoothstep(t, 0, sube) * (1 - smoothstep(t, dura - baja, dura));

// ---------- Lo que hace de vez en cuando ----------
// Cada uno suma lo suyo a o: yaw (gira la cabeza a su izquierda), pitch (la agacha) y roll (la ladea); inclina, tuerce, peso y alto, del cuerpo; ojoH y ojoV; entorna; pico y lengua;
// ala (1, plegada; 0, caída; -1, arriba) y punta; cola y colaH; hueca las plumas; sac, la sacudida, de la cabeza a la cola; dedos
// suena: [segundo, ruido, cuánto], con los nombres de sonido.js
const grita = (o, t, g) => { o.pico += g * (31 + 5 * sin(2 * PI * 9 * t)); o.lengua += g * (10 + 14 * sin(2 * PI * 9 * t + 1.2)); };
const GESTOS = {
  ladea: { dura: 1.5, hace(t, o) {
    const k = curva(t, [0, 0], [0.15, 1, 'g'], [1.15, 1], [1.35, 0, 'r']);
    o.roll -= 24 * k * o.lado; o.entorna += 0.30 * k; o.peso -= 1.2 * k * o.lado; o.colaH += 8 * k * o.lado; o.cola += 5 * k;
    for (const a of [0.30, 0.46, 0.62]) o.dedos += max(1 - abs(t - a) / 0.08, 0);
  } },
  grazna: { dura: 1.4, suena: [[0.15, 'graznido1', 1]], hace(t, o) {
    grita(o, t, curva(t, [0.13, 0], [0.19, 1, 'r'], [0.47, 0.85], [0.57, 0.12], [0.80, 0.12], [0.86, 1, 'r'], [1.02, 0.8], [1.13, 0]));
    o.inclina += curva(t, [0, 0], [0.12, 8], [0.29, -11, 'r'], [1.02, -9], [1.32, 0]); o.pitch += curva(t, [0, 0], [0.13, 7], [0.25, -10, 'r'], [0.60, -3], [0.78, 2], [0.90, -11, 'r'], [1.08, -4], [1.32, 0]);
    o.ala -= curva(t, [0, 0], [0.25, 0.50, 'r'], [1.02, 0.38], [1.32, 0]); o.cola += curva(t, [0, 0], [0.29, 13, 'r'], [1.02, 7], [1.35, 0]); o.alto += curva(t, [0, 0], [0.12, 0.012], [0.29, -0.030, 'r'], [1.02, -0.020], [1.28, 0]); o.hueca += 0.30 * rato(t, 1.3);
  } },
  aletea: { dura: 1.95, suena: [[0.18, 'graznido2', 1], [0.24, 'alas', 1]], hace(t, o) {
    const ab = curva(t, [0, 0], [0.22, 1], [1.15, 1], [1.40, 0]), x = 2 * PI * 2.55 * (t - 0.32), ola = cos(x);
    o.ala = lerp(o.ala - curva(t, [0, 0], [0.20, 0.9], [1.40, 0.8], [1.72, -0.04], [1.90, 0]), -0.44 - 0.84 * ola, ab); o.punta -= ab * 30 * sin(x - 0.55);
    o.alto += curva(t, [0, 0], [0.12, -0.055], [0.30, 0.040, 'r'], [1.32, 0.018], [1.58, -0.045], [1.90, 0]) + ab * 0.020 * sin(x + 0.6);
    o.inclina += curva(t, [0, 0], [0.15, 5], [0.32, -4], [1.30, -2], [1.60, 6], [1.90, 0]) + ab * 2.5 * ola; o.pitch += curva(t, [0, 0], [0.15, 8], [0.35, -4], [1.30, -2], [1.60, 5], [1.90, 0]);
    o.cola += curva(t, [0, 0], [0.15, -6], [0.35, 20, 'r'], [1.30, 14], [1.60, -4], [1.90, 0]) + ab * 7 * ola; grita(o, t, curva(t, [0.20, 0], [0.30, 0.75, 'r'], [0.55, 0.5], [0.70, 0]));
  } },
  sacude: { dura: 1.15, hace(t, o) {
    const e = curva(t, [0.06, 0], [0.26, 1], [0.50, 0.9], [0.88, 0]);
    for (let i = 0; i < 5; i++) o.sac[i] += e * sin(10 * PI * t - 0.72 * i);
    o.hueca += curva(t, [0, 0], [0.20, 1], [0.75, 0.8], [1.10, 0]); o.entorna += curva(t, [0, 0], [0.13, 0.95], [0.75, 0.95], [0.95, 0]); o.ala -= 0.13 * rato(t, 0.95); o.pitch += 6 * rato(t, 1.0);
  } },
  // Se arregla las plumas del hombro
  acicala: { dura: 2.6, suena: [[0.35, 'gorjeo', 0.7]], hace(t, o) {
    const k = curva(t, [0, 0], [0.40, 1], [2.15, 1], [2.55, 0]), m = rato(t, 2.25, 0.5, 0.2) * sin(2 * PI * 5.5 * t);
    o.yaw += 74 * k * o.lado; o.pitch += (22 + 3 * m) * k; o.roll += 16 * k * o.lado; o.tuerce += 10 * k * o.lado; o.entorna += 0.55 * k; o.pico += 7 * abs(m) * k; o.hueca += 0.35 * k; o.mira *= 1 - k; o['ala' + (o.lado > 0 ? 'L' : 'R')] -= 0.16 * k;
  } },
  // Cambia de pata, dos pasitos en el sitio
  pasito: { dura: 1.3, hace(t, o) {
    const k = rato(t, 1.3), x = 2 * PI * 1.7 * t; o.peso += 3.2 * k * sin(x) * o.lado; o.pieL += 0.085 * k * max(-sin(x) * o.lado, 0); o.pieR += 0.085 * k * max(sin(x) * o.lado, 0); o.roll += 7 * k * sin(x - 0.5) * o.lado; o.alto += 0.016 * k * abs(sin(x));
  } },
  // Da cabezadas: así se ríe y así baila
  baila: { dura: 1.9, suena: [[0.1, 'gorjeo', 1.4]], hace(t, o) {
    const k = rato(t, 1.9, 0.2, 0.3), x = abs(sin(PI * 2.6 * t)); o.alto += (0.035 - 0.125 * x) * k; o.pitch += (24 * x - 12) * k; o.inclina += (12 * x - 4) * k; o.cola += 12 * x * k; o.ala -= 0.28 * k; grita(o, t, 0.5 * k * (1 - x)); o.entorna += 0.25 * k;
  } },
  // Un brinco: hay algo que ver
  brinca: { dura: 0.85, suena: [[0.12, 'graznido2', 1]], hace(t, o) {
    o.alto += curva(t, [0, 0], [0.10, -0.050], [0.28, 0.105, 'r'], [0.46, 0.010, 'a'], [0.55, -0.045], [0.80, 0]); o.ala -= curva(t, [0.06, 0], [0.24, 0.95, 'r'], [0.44, 0.6], [0.80, 0]); o.cola += curva(t, [0.05, 0], [0.26, -12], [0.50, 14], [0.80, 0]);
    o.pitch += curva(t, [0, 0], [0.10, 5], [0.26, -6], [0.55, 5], [0.80, 0]); o.inclina += curva(t, [0, 0], [0.26, -5], [0.55, 6], [0.80, 0]); grita(o, t, curva(t, [0.10, 0], [0.20, 0.9, 'r'], [0.50, 0.6], [0.66, 0])); o.hueca += 0.3 * rato(t, 0.7, 0.1);
  } },
};
// Lo que se le ocurre cuando está a su aire, y cuánto sale cada cosa
const OCURRE = { ladea: 5, acicala: 2, pasito: 2.5, sacude: 2, aletea: 1.2, grazna: 1.2, baila: 0.6 };

// Las dos posturas de la repetición: lo que suman a lo de siempre
const POSES = {
  mira: (o, t) => { o.tuerce += 2.2 * sin(0.9 * t) + 1.1 * sin(2.3 * t + 1); o.inclina += 4 + 1.2 * sin(0.7 * t + 2); o.peso += 0.5 * sin(0.55 * t); o.cola += 3 * sin(0.8 * t); o.pico += 5; o.entorna += 0.06; },
  cuenta: (o, t) => { o.tuerce += 5; o.inclina += 7 + sin(1.3 * t); o.yaw += 7 + 3 * sin(0.8 * t); o.roll += 9 + 3 * sin(1.1 * t + 1); o.pitch += 3; o.peso += 0.6 * sin(0.9 * t); o.pico += 4; },
};

// Un número con inercia: se pasa un poco y vuelve
class Muelle {
  constructor(w, freno) { Object.assign(this, { w, freno, v: 0, a: 0 }); }
  hacia(meta, dt) { for (let n = Math.ceil(dt * 90), h = dt / n; n-- > 0;) { this.v += (this.w * this.w * (meta - this.a) - 2 * this.freno * this.w * this.v) * h; this.a += this.v * h; } return this.a; }
  fija(a) { this.a = a; this.v = 0; }
}

export class Loro {
  // archivo: loro.glb, ya bajado (un Blob)
  static async leer(archivo) { return (await new GLTFLoader().parseAsync(await archivo.arrayBuffer(), '')).scene; }

  // donde: a qué puede mirar, { nombre: () => punto de la sala }: tu (la cámara), mesa y el (la cara de Barbabola)
  constructor(modelo, escena, donde) {
    Object.assign(this, { escena, donde, t: 0, semilla: 1 + Math.floor(Date.now() % 1e6), calma: false, haciendo: [], pose: null, voz: null, aqui: true });
    // Lo que se oye lo pone mundo.js: alDecir(frase, o null si se calla), alSonar(ruido, cuánto) y ocupado(), si hay alguien hablando
    Object.assign(this, { alDecir() {}, alSonar() {}, ocupado: () => false, alGraznar: () => false });
    const es = modelo.getObjectByName('Loro_esqueleto'), g = this.g = new THREE.Group();
    g.position.copy(es.position); g.quaternion.copy(es.quaternion); g.scale.copy(es.scale);      // su sitio en la barandilla, tal como está en el .blend
    es.position.set(0, 0, 0); es.quaternion.identity(); es.scale.setScalar(1);
    this.tubo = modelo.getObjectByName('Catalejo'); this.percha = modelo.getObjectByName('Percha');
    g.add(es, this.tubo, this.percha);
    this.percha.scale.setScalar(1); this.percha.quaternion.identity(); this.percha.position.set(0, PATAS.y + 0.02, 0.045);
    escena.add(g);
    g.traverse(o => { if (o.isSkinnedMesh) o.boundingSphere = new THREE.Sphere(V(0, 0, 0), 1.35); });      // con las alas abiertas
    escena.traverse(o => { if (o.isLight) o.layers.enable(DELANTE); });
    this.sitio = { de: g.position.clone(), p: g.position.clone(), q: g.quaternion.clone() };
    this.encajar(innerWidth / innerHeight);
    this.huesos(es);
    this.camara = new THREE.PerspectiveCamera(18, 1, 0.05, 20);
    this.camara.layers.set(DELANTE);
    // la cabeza va a tirones, como los pájaros; los ojos se adelantan
    this.cuello = { yaw: new Muelle(21, 0.72), pitch: new Muelle(21, 0.72), roll: new Muelle(17, 0.66) };
    this.ojos = { h: 0, v: 0 };
    this.detras = { cola: new Muelle(15, 0.5), cola2: new Muelle(12, 0.45), colaH: new Muelle(15, 0.5), colaH2: new Muelle(12, 0.45), nudoH: new Muelle(14.5, 0.22), nudoV: new Muelle(14.5, 0.22) };
    this.mirada = { a: 'mesa', queda: 1 };
    this.parpado = { espera: 2, t: 9 };
    this.salto = { espera: 0.5, h: 0, v: 0 };      // los saltitos que dan siempre los ojos
    this.ocurrencia = 3;                           // segundos hasta la siguiente
    this.lleva = { va: 0, de: 0, a: 0, t: 1, dura: 1, fin: 'ojo' };      // el catalejo: 0, guardado; 1, en la mano; 2, en el ojo (o apoyado en la barriga)
    this.cubre = 0;                                // el ala derecha, al lado del pico, como quien cuenta un secreto
    this.update(0.01);
  }

  // ---------- Los huesos ----------
  // De cada uno, lo que hace falta para girarlo por los ejes del modelo: su postura es a · giro · b
  huesos(es) {
    es.updateWorldMatrix(true, true);
    const inv = es.getWorldQuaternion(Q()).invert(), h = this.h = {};
    es.traverse(o => {
      if (!o.isBone) return;
      const w = inv.clone().multiply(o.getWorldQuaternion(Q()));
      h[o.name] = { o, a: o.quaternion.clone().multiply(w.clone().invert()), b: w, q: o.quaternion.clone(), p: o.position.clone(), padre: inv.clone().multiply(o.parent.getWorldQuaternion(Q())).invert(), sitio: es.worldToLocal(o.getWorldPosition(V())) };
    });
    this.parpados = es.userData.parpados;
    // las alas: por dónde se retuercen, y sus posturas
    this.eje = {}; this.postura = {};
    for (const l of 'LR') { const p = this.plumas(l); this.eje[l] = p[3].clone().sub(p[0]).normalize(); }
    for (const k in ALAS) this.postura[k] = this.colocar(ALAS[k]);
    // el catalejo, respecto a la mano en cada postura, y respecto a la cabeza cuando está en el ojo
    this.agarre = {};
    for (const k in TUBO) {
      const [p, z] = TUBO[k], m = new THREE.Matrix4().compose(V(...p), Q().setFromUnitVectors(V(0, 0, 1), V(...z).normalize()), V(1, 1, 1));
      this.postura[k].forEach((g, i) => this.gira(`ala${i + 1}L`, g));
      this.agarre[k] = this.suelta(this.respecto('ala2L').invert().multiply(m));
      if (k === 'ojo') this.enOjo = this.suelta(this.respecto('cabeza').invert().multiply(m));
    }
  }
  suelta(m) { const s = { p: V(), q: Q() }; m.decompose(s.p, s.q, V()); return s; }
  // Dónde está un hueso, en las medidas del modelo
  respecto(n) { const { o } = this.h[n]; o.updateWorldMatrix(true, false); this.g.updateWorldMatrix(true, false); return this.g.matrixWorld.clone().invert().multiply(o.matrixWorld); }
  gira(n, giro) { const h = this.h[n]; h.o.quaternion.copy(h.a).multiply(giro).multiply(h.b); }
  // a: hacia su izquierda; b: ladeado; c: hacia abajo
  giro(a = 0, b = 0, c = 0) { return Q().setFromAxisAngle(ARRIBA, a * RAD).multiply(Q().setFromAxisAngle(ATRAS, b * RAD)).multiply(Q().setFromAxisAngle(IZQUIERDA, c * RAD)); }
  plumas(l) { const n = [1, 2, 3].map(i => this.h[`ala${i}${l}`]), p = n.map(x => x.sitio.clone()); p.push(p[2].clone().add(V(0, 0.328, 0).applyQuaternion(n[2].b))); return p; }
  // Lo que gira cada tramo del ala para llevar la muñeca a un sitio
  colocar({ lado, muneca, codo, punta, vuelta }) {
    const p = this.plumas(lado), a = p[1].distanceTo(p[0]), b = p[2].distanceTo(p[1]), u = V(...muneca).sub(p[0]), c = min(u.length(), (a + b) * 0.999), x = (a * a + c * c - b * b) / (2 * c), o = V(...codo);
    u.normalize(); o.addScaledVector(u, -o.dot(u)).normalize();
    const dobla = p[0].clone().addScaledVector(u, x).addScaledVector(o, Math.sqrt(max(a * a - x * x, 0))), mano = p[0].clone().addScaledVector(u, c), va = [dobla.clone().sub(p[0]), mano.sub(dobla), V(...punta)];
    let padre = Q();
    return va.map((d, i) => { const todo = Q().setFromAxisAngle(d.normalize(), vuelta * RAD).multiply(Q().setFromUnitVectors(p[i + 1].clone().sub(p[i]).normalize(), d)), suyo = padre.invert().multiply(todo); padre = todo; return suyo; });
  }

  azar() { this.semilla = this.semilla * 16807 % 2147483647; return this.semilla / 2147483647; }      // el suyo: no toca el de la partida
  entre(a, b) { return a + (b - a) * this.azar(); }

  // ---------- Lo que se le pide ----------
  hacer(cual) { if (!this.haciendo.some(h => h.cual === cual)) this.haciendo.push({ cual, t: 0, lado: this.azar() < 0.5 ? 1 : -1 }); }
  mirar(a, segundos = 1) { this.mirada = { a, queda: segundos }; }
  // Saca el catalejo y se lo lleva al ojo, o lo guarda
  sacar(segundos = 0.75) { this.llevar(2, segundos); this.mirar('mesa', 9); }
  guardar(segundos = 0.9) { if (this.lleva.a) this.llevar(0, segundos); }
  llevar(a, dura) { const l = this.lleva; if (l.a !== a) Object.assign(l, { de: l.va, a, t: 0, dura: max(dura, 1e-3) }); }
  // Dice una de sus frases (voz_loro.js), y mueve el pico con ella
  hablar(texto) {
    const [de, dura, abre] = FRASES_LORO[texto];
    this.voz = { de, dura, abre, t: 0 };
    this.alDecir(this.voz);
  }
  callar() { if (this.voz) { this.voz = null; this.alDecir(null); } }

  // ---------- En la repetición, delante de todo ----------
  ponerse(pose) {
    Object.assign(this, { pose, haciendo: [], cubre: pose === 'cuenta' ? 1 : 0, aqui: false });
    Object.assign(this.lleva, { va: 2, a: 2, t: 1, fin: pose === 'cuenta' ? 'barriga' : 'ojo' });
    this.g.traverse(o => o.layers.set(DELANTE));
    this.g.position.set(0, 40, 0); this.g.quaternion.setFromAxisAngle(ARRIBA, SOL * RAD);      // lejos de los faroles
    this.g.visible = true;
    for (const c of Object.values(this.cuello)) c.fija(0);
  }
  // A la barandilla otra vez
  volver() {
    if (this.aqui) return;
    this.callar();
    Object.assign(this, { pose: null, haciendo: [], cubre: 0, aqui: true });
    this.g.traverse(o => o.layers.set(0));
    this.g.position.copy(this.sitio.p); this.g.quaternion.copy(this.sitio.q);
    this.lleva.fin = 'ojo';
    this.mirar('tu', 1.5);
  }
  // x, y: en qué píxel caen sus patas; mide: cuántos ocupa una unidad del modelo; giro y alza: desde dónde se le ve (0, de frente; 90, desde su izquierda)
  encuadrar(x, y, mide, giro, alza = 0) {
    const c = this.camara, e = this.g.scale.x, lejos = 6 * e, W = innerWidth, H = innerHeight, a = giro * RAD, b = alza * RAD, patas = this.g.localToWorld(PATAS.clone());
    c.aspect = W / H;
    c.position.copy(V(sin(a) * cos(b), sin(b), cos(a) * cos(b)).applyQuaternion(this.g.quaternion)).multiplyScalar(lejos).add(patas);
    c.lookAt(patas);
    const z = mide * 2 * lejos * Math.tan(c.fov * RAD / 2) / e / H;
    c.setViewOffset(W, H, W / 2 - x / z, H / 2 - y / z, W / z, H / z);
    c.updateMatrixWorld();
  }
  // Solo él, con las luces de la terraza y encima de lo que haya
  dibujar(r) {
    const { escena } = this, { background } = escena;
    escena.background = null; r.autoClear = false; r.shadowMap.autoUpdate = false;
    r.clearDepth();
    r.render(escena, this.camara);
    escena.background = background; r.autoClear = true; r.shadowMap.autoUpdate = true;
  }

  // ---------- En cada fotograma ----------
  update(dt) {
    this.t += dt;
    const o = { yaw: 0, pitch: 0, roll: 0, inclina: 0, tuerce: 0, peso: 0, alto: 0, ojoH: 0, ojoV: 0, entorna: 0.10, pico: -12, lengua: 0, ala: 1, alaL: 0, alaR: 0, punta: 0, cola: 0, colaH: 0, hueca: 0, sac: [0, 0, 0, 0, 0], dedos: 0, pieL: 0, pieR: 0, mira: 1, lado: 1 };
    const { t } = this, aire = 0.5 - 0.5 * cos(2 * PI * 0.5 * t);
    o.respira = aire; o.pico += 1.2 * aire; o.peso += 0.35 * sin(0.37 * t); o.cola += 1.5 * sin(0.61 * t); o.colaH += 1.5 * sin(0.43 * t + 1);
    if (this.pose) POSES[this.pose](o, t); else this.decidir(dt, o);
    for (const h of this.haciendo) {
      const g = GESTOS[h.cual], antes = h.t;
      h.t += this.calma ? 1.7 * dt : dt; o.lado = h.lado; g.hace(h.t, o);      // si la calma le pilla a medias, lo acaba antes
      for (const [cuando, que, f] of g.suena ?? []) if (antes < cuando && h.t >= cuando && !this.calma && (que === 'alas' || !this.voz && !this.ocupado())) this.alSonar(que, f);
    }
    this.haciendo = this.haciendo.filter(h => h.t < GESTOS[h.cual].dura);
    const { voz } = this;
    if (voz) {
      const x = clamp(voz.t * 25 - 0.5, 0, voz.abre.length - 1), i = Math.floor(x), a = lerp(+voz.abre[i], +(voz.abre[i + 1] ?? 0), x - i);      // se lee el volumen de lo que está diciendo
      o.pico += min(7 * a, 36); o.lengua += 2.2 * a; o.pitch -= 1.1 * a;
      if ((voz.t += dt) >= voz.dura) this.voz = null;
    }
    this.atender(dt, o);
    this.cargar(dt);
    this.mover(o, dt);
  }

  // A su aire, o quieto si hay algo en juego
  decidir(dt, o) {
    const m = this.mirada, con = this.lleva.a || this.lleva.va > 0;
    if ((m.queda -= dt) <= 0) {
      const x = this.azar(), a = this.calma ? x < 0.55 ? 'mesa' : x < 0.85 ? 'tu' : 'lejos' : x < 0.45 ? 'tu' : x < 0.65 ? 'mesa' : x < 0.80 ? 'el' : 'lejos';
      if (a === 'lejos') { const y = this.entre(32, 80) * (this.azar() < 0.5 ? 1 : -1) * RAD; this.lejos = this.g.localToWorld(CABEZA.clone().add(V(9 * sin(y), this.entre(-1, 2), 9 * cos(y)))); }      // al mar, por un lado o por el otro
      this.mirada = { a, queda: this.calma ? this.entre(2.5, 6) : this.entre(0.9, 3.2) };
      this.tuerce = this.calma ? 0 : this.entre(-9, 9);
    }
    if (con) { o.inclina += 6 * min(this.lleva.va / 2, 1); return; }      // mirando por el catalejo no hace otra cosa
    if (this.calma) { this.ocurrencia = max(this.ocurrencia, 1.2); return; }
    if (this.voz || this.ocupado()) this.ocurrencia = max(this.ocurrencia, 0.8);      // mientras habla Barbabola, escucha
    if ((this.ocurrencia -= dt) > 0 || this.haciendo.length) return;
    this.ocurrencia = this.entre(2.5, 6.5);
    let x = this.azar() * Object.values(OCURRE).reduce((s, v) => s + v);
    const cual = Object.keys(OCURRE).find(k => (x -= OCURRE[k]) < 0);
    if (cual !== 'grazna' || !this.alGraznar()) this.hacer(cual);      // a veces, en vez de graznar, dice algo
  }

  // Adónde mira: la cabeza casi del todo, y los ojos ponen lo que falta
  atender(dt, o) {
    let h = 0, v = 0;
    if (!this.pose) {
      const p = this.donde[this.mirada.a]?.() ?? this.lejos ?? this.donde.tu(), d = V().copy(p).applyMatrix4(this.g.matrixWorld.clone().invert()).sub(CABEZA);
      h = clamp(Math.atan2(d.x, d.z) / RAD, -95, 95); v = Math.atan2(d.y, Math.hypot(d.x, d.z)) / RAD;
    }
    const firme = this.lleva.va / 2, k = o.mira * (1 - 0.75 * firme), c = this.cuello, s = this.salto;      // con el catalejo, la cabeza se queda donde el tubo
    const yaw = c.yaw.hacia(clamp(0.86 * h, -72, 72) * k, dt), pitch = c.pitch.hacia(clamp(-0.75 * v, -24, 26) * k, dt), roll = c.roll.hacia((this.tuerce ?? 0) * (1 - firme) * (this.pose ? 0 : 1), dt);
    if ((s.espera -= dt) <= 0) { s.espera = this.entre(0.4, 1.9); s.h = this.entre(-3, 3); s.v = this.entre(-2, 2); }
    let eh = clamp(h - yaw, -20, 20) * k + s.h, ev = clamp(v + pitch, -13, 12) * k + s.v;
    if (this.pose) [eh, ev] = this.ojear(s);
    const r = 1 - exp(-34 * dt); this.ojos.h += (eh - this.ojos.h) * r; this.ojos.v += (ev - this.ojos.v) * r;
    o.yaw += yaw; o.pitch += pitch; o.roll += roll; o.ojoH += this.ojos.h; o.ojoV += this.ojos.v;
    // parpadea; a veces, dos veces seguidas
    const p = this.parpado; p.t += dt;
    if ((p.espera -= dt) <= 0) { p.t = 0; p.espera = this.azar() < 0.2 ? 0.28 : this.entre(1.8, 5.5); }
    o.cierra = p.t < 0.07 ? p.t / 0.07 : p.t < 0.10 ? 1 : max(1 - (p.t - 0.10) / 0.13, 0);
  }
  // En la repetición, el ojo que se le ve va de la jugada a ti
  ojear(s) { const x = this.t % 5.2; return this.pose === 'mira' ? x > 3.4 && x < 4.5 ? [-19 + s.h, 1 + s.v] : [6 + s.h, -1 + s.v] : x > 3.0 && x < 4.1 ? [18 + s.h, 5] : [-5 + s.h, -2 + s.v]; }

  // Lo que va haciendo con el catalejo
  cargar(dt) {
    const l = this.lleva;
    if (l.t < 1) { l.t = min(l.t + dt / l.dura, 1); l.va = l.de + (l.a - l.de) * (l.a ? LLEGA.g(l.t) : LLEGA.s(l.t)); }
  }

  mover(o, dt) {
    const { h } = this, g = (...a) => this.giro(...a), S = o.sac, hu = 1 + 0.008 * o.respira + 0.045 * o.hueca, d = this.detras;
    const cuerpo = h.cuerpo; cuerpo.o.position.copy(cuerpo.p).add(V(0.012 * o.peso, o.alto + 0.005 * o.respira, 0.0015 * o.inclina).applyQuaternion(cuerpo.padre));
    this.gira('cuerpo', g(0.45 * o.tuerce, 1.6 * o.peso + 4.5 * S[2], 0.55 * o.inclina));
    this.gira('pecho', g(0.55 * o.tuerce, -1.2 * o.peso + 6 * S[2], 0.45 * o.inclina + 0.8 * o.respira)); h.pecho.o.scale.setScalar(hu); h.cuello.o.scale.setScalar(1 / hu);
    this.gira('cuello', g(0.42 * o.yaw + 7 * S[1], 0.40 * o.roll + 9 * S[1], 0.38 * o.pitch - 0.25 * o.inclina));
    this.gira('cabeza', g(0.58 * o.yaw + 10 * S[0], 0.60 * o.roll + 15 * S[0], 0.62 * o.pitch - 0.45 * o.inclina));
    this.gira('pico', g(0, 0, max(o.pico, -16))); this.gira('lengua', g(0, 0, -o.lengua));
    // lo que cuelga va detrás
    const nh = clamp(d.nudoH.hacia(o.yaw + o.tuerce, dt) - o.yaw - o.tuerce, -32, 32), nv = clamp(d.nudoV.hacia(o.pitch + o.inclina, dt) - o.pitch - o.inclina, -26, 26); this.gira('nudo', g(0.6 * nh, 12 * S[0], 0.8 * nv));
    const c1 = d.cola.hacia(o.cola, dt), c2 = d.cola2.hacia(c1, dt), l1 = d.colaH.hacia(o.colaH, dt), l2 = d.colaH2.hacia(l1, dt);
    this.gira('cola1', g(0.5 * o.colaH, 0.5 * o.colaH + 4 * S[3], 0.5 * o.cola)); this.gira('cola2', g(0, 0.5 * l1 + 6 * S[4], 0.35 * c1)); this.gira('cola3', g(0, 0.5 * l2 + 7 * S[4], 0.35 * c2));
    // ojos y párpados
    const ci = clamp(max(o.entorna, o.cierra), -0.05, 1);
    for (const l of 'LR') {
      const [su, ba] = this.parpados[l], re = su - ba + 4.5, bajo = 0.15 + (o.entorna > 0.3 ? 0.10 * (1 - ci) : 0), x = (n, a) => h[n + l].o.quaternion.copy(h[n + l].q).multiply(Q().setFromAxisAngle(IZQUIERDA, a * RAD));
      this.gira('ojo' + l, g(o.ojoH * ((l === 'L') === (o.ojoH > 0) ? 1 : 0.85), 0, -o.ojoV)); x('parpado', -re * ci * (1 - bajo)); x('bajo', re * ci * bajo);
    }
    for (const l of 'LR') { this.gira('dedos' + l, g(0, 0, (this.pose ? 25 : -11) - (l === 'R' ? 16 * o.dedos : 0))); const p = h['pie' + l]; p.o.position.copy(p.p).add(V(0, o['pie' + l], 0).applyQuaternion(p.padre)); }
    this.volar(o, S);
  }

  // Las alas, y el catalejo en la mano
  volar(o, S) {
    const { lleva, postura, agarre, tubo } = this, { va } = lleva, fin = lleva.fin;
    for (const l of 'LR') {
      const k = l === 'L' ? 1 : -1, a = clamp(o.ala + o['ala' + l], -1.35, 1.1), p = max(a, 0), u = max(-a, 0), j = 3 * k * S[3], f = (b, t, x) => this.giro(0, 0, x).multiply(this.giro(0, k * b)).multiply(Q().setFromAxisAngle(this.eje[l], k * t * RAD));
      const q = [f(38 * p - 62 * u + j, 34 * p - 10 * u, -6 * p), f(8 * p - 14 * u + 0.55 * o.punta, 22 * p, 0), f(2 * p - 10 * u + 0.9 * o.punta, 14 * p, 0)];
      if (l === 'L' && va > 0) q.forEach((x, i) => { x.slerp(postura.saca[i], LLEGA.s(min(va, 1))); if (va > 1) x.slerp(postura[fin][i], va - 1); });
      if (l === 'R' && this.cubre) { const b = 0.03 * sin(5 * this.t); q.forEach((x, i) => x.slerp(postura.secreto[i], this.cubre - abs(b) - 0.25 * (1 - clamp(o.ala, 0, 1)))); }
      q.forEach((x, i) => this.gira(`ala${i + 1}${l}`, x));
    }
    // guardado no se esconde: se queda sin tamaño, para que esté preparado desde el principio y la primera vez no dé un tirón
    const sale = smoothstep(va, 0.30, 0.80);
    tubo.scale.setScalar(max(sale * (1 + 0.35 * sin(PI * sale)), 1e-4));
    this.percha.scale.setScalar(this.pose === 'mira' ? 1 : 1e-4);
    if (!sale) { tubo.position.set(0, 0, 0); return; }
    const w = clamp(va - 1, 0, 1), m = new THREE.Matrix4().compose(agarre.saca.p.clone().lerp(agarre[fin].p, w), agarre.saca.q.clone().slerp(agarre[fin].q, w), V(1, 1, 1)).premultiply(this.respecto('ala2L')), s = V();
    m.decompose(tubo.position, tubo.quaternion, s);
    if (fin !== 'ojo' || va < 1.6) return;
    const pegado = smoothstep(va, 1.6, 2), c = new THREE.Matrix4().compose(this.enOjo.p, this.enOjo.q, V(1, 1, 1)).premultiply(this.respecto('cabeza')), p = V(), q = Q();      // y ya en el ojo, va con la cabeza
    c.decompose(p, q, s); tubo.position.lerp(p, pegado); tubo.quaternion.slerp(q, pegado);
  }

  // ---------- En la terraza ----------
  // Su sitio, según la forma de la ventana
  encajar(aspecto) {
    const { de, p, q } = this.sitio;
    p.copy(de).addScaledVector(IZQUIERDA.clone().applyQuaternion(q), -CORRE * clamp((1.72 - aspecto) / 0.36, 0, 1));
    if (this.aqui) this.g.position.copy(p);
  }
  // Su pecho, en la sala
  get pecho() { return this.g.localToWorld(V(0, 0.15, 0)); }
  // La sombra del sol se dibuja una sola vez (puerto.js): la da quieto, y él no la recibe, porque al moverse se la haría a sí mismo donde no toca
  sombra(si) { this.g.traverse(o => { if (o.isSkinnedMesh) o.castShadow = si; }); }

  // Desaparece si la cámara va a atravesarlo o si se queda entre ella y la mesa
  apartar(camara, mira) {
    if (!this.aqui) return;
    const c = this.g.position, a = camara.position, ab = mira.clone().sub(a), t = clamp(c.clone().sub(a).dot(ab) / ab.lengthSq(), 0, 0.75), d = a.clone().addScaledVector(ab, t).distanceTo(c);
    this.g.visible = d > (this.g.visible ? 0.40 : 0.46);
  }
}

