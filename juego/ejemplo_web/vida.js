// Que Barbabola parezca vivo: adónde mira, cuándo parpadea, qué cara pone, cómo respira y se ríe, y cómo habla.
// Va encima de los movimientos del modelo: en cada fotograma mueve el tronco, el cuello, la cabeza, los ojos y la cara, y vuelve a calcular
// los brazos para que las manos no se muevan de donde estaban. Antes del fotograma siguiente lo deja todo como lo encontró.
import * as THREE from 'three';
import { Cara, GESTOS } from './cara.js';
import { Diente } from './diente.js';
import { decir } from './voz.js';

const { smoothstep, clamp, lerp } = THREE.MathUtils;
const V = (...a) => new THREE.Vector3(...a), Q = () => new THREE.Quaternion(), RAD = Math.PI / 180;
const { sin, cos, exp, PI, abs, max, min, random } = Math;
const entre = (a, b) => a + (b - a) * random();
const euler = (x, y, z) => Q().setFromEuler(new THREE.Euler(x, y, z, 'YXZ'));
const LADOS = ['Right', 'Left'], TRONCO = ['Spine', 'Spine1', 'Spine2'];
const TOCA = [...TRONCO, 'Neck', 'Head', ...LADOS.flatMap(l => ['Shoulder', 'Arm', 'ForeArm', 'Hand'].map(h => l + h))];

// Caras: cuánto de cada gesto (mira cara.js). Las que se quedan un rato. En reposo ya sonríe, así que hay una boca entera para cada cosa; y solo se le ve el ojo izquierdo
export const CARAS = {
  tranquilo: { sonrieL: 0.25 },
  pillo: { sonrieL: 1, seriaR: 0.7, cejaL: 1, guina: 0.2 },
  contento: { rie: 0.32, sonrieL: 0.8, sonrieR: 0.8, dientes: 0.4, guina: 0.5, cejaL: 0.45, cejaR: 0.45 },
  serio: { seriaL: 0.85, seriaR: 0.85, ceno: 0.35, cierraL: 0.2 },
  enfadado: { rabia: 1, ceno: 1, frunce: 1 },
  preocupado: { rabia: 0.92, pena: 1, ojazo: 0.4 },
  sorprendido: { asombro: 0.65, cejaL: 1, cejaR: 1, ojazo: 0.9 },
  concentrado: { seriaL: 0.5, seriaR: 0.5, ceno: 0.45, frunce: 0.4, guina: 0.2 },
  desconfiado: { recelo: 1, ceno: 0.4, cierraL: 0.42 },
  hundido: { triste: 1, pena: 1, cae: 1 },
};

// Lo que hace destellar el diente de oro: cuántos segundos se espera a que lo enseñe. Al guiñar, enseguida
const DESTELLA = { guinoTuerto: 0, rie: 1.4, contento: 2 };
const onda = (t, dura, sube = 0.14) => smoothstep(t, 0, dura * sube) * (1 - smoothstep(t, dura * 0.62, dura));
// Movimientos cortos. o: lo que se suma (radianes): giro, baja y ladea, de la cabeza; pecho (hacia delante) y hombros; cara, gestos de más. Devuelve cuánto va
// de la cara, de 0 a 1; cara: la que pone en vez de esa
const MOVIMIENTOS = {
  niega: { dura: 1.15, hace(t, o) { o.giro += 0.24 * sin(2 * PI * 2.0 * t) * onda(t, 1.15); o.baja += 0.05 * onda(t, 1.15); } },
  asiente: { dura: 0.9, hace(t, o) { o.baja += 0.17 * abs(sin(2 * PI * 1.25 * t)) * onda(t, 0.9); } },
  rie: { dura: 1.9, hace(t, o) {
    const k = onda(t, 1.9, 0.10), ja = abs(sin(PI * 4.6 * t));
    o.pecho += (0.030 * ja - 0.055) * k; o.hombros += 0.10 * ja * k; o.baja += (-0.20 + 0.05 * ja) * k; o.ladea += 0.05 * k;
    Object.assign(o.cara, { sonrieL: 1.05 * k, sonrieR: 1.05 * k, guina: 0.8 * k, dientes: 0.7 * k, abre: (0.22 + 0.34 * ja) * k, cejaL: 0.35 * k, cejaR: 0.35 * k, rie: (0.55 + 0.45 * ja) * k });
  } },
  susto: { dura: 1.0, cara: { asombro: 1, ojazo: 1, cejaL: 1, cejaR: 1 }, hace(t, o) {
    const k = smoothstep(t, 0, 0.07) * (1 - smoothstep(t, 0.45, 1.0));
    o.pecho -= 0.10 * k; o.baja -= 0.10 * k; o.hombros += 0.16 * k;
    Object.assign(o.cara, { cejaL: 1.15 * k, cejaR: 1.15 * k, abre: 0.42 * k, cierraL: -0.4 * k, cierraR: -0.4 * k, sonrieL: -0.2 * k, sonrieR: -0.2 * k });
    return k;
  } },
  encoge: { dura: 1.5, cara: { triste: 0.55, cejaL: 1, cejaR: 1 }, hace(t, o) {
    const k = onda(t, 1.5, 0.18);
    o.hombros += 0.30 * k; o.ladea += 0.16 * k; o.baja -= 0.04 * k;
    Object.assign(o.cara, { cejaL: 0.95 * k, cejaR: 0.95 * k, sonrieL: -0.55 * k, sonrieR: -0.55 * k, morros: 0.35 * k });
    return k;
  } },
  guino: { dura: 0.55, hace(t, o) { const k = smoothstep(t, 0, 0.07) * (1 - smoothstep(t, 0.26, 0.42)), s = onda(t, 0.55); o.baja += 0.06 * s; o.ladea += 0.05 * s; Object.assign(o.cara, { cierraR: k, guina: 0.3 * k, sonrieR: 0.9 * s, cejaL: 0.35 * s }); } },
  // Con un parche en el otro ojo, cerrar el que se le ve parece un parpadeo: lo acompaña de media sonrisa, y levanta la barbilla para que el bigote no tape el diente de oro. Está escrito para el ojo derecho; si es el que lleva tapado, suma() le da la vuelta
  guinoTuerto: { dura: 1.0, hace(t, o) { const k = smoothstep(t, 0.08, 0.16) * (1 - smoothstep(t, 0.42, 0.56)), s = onda(t, 1.0); o.baja -= 0.10 * s; o.ladea += 0.12 * s; Object.assign(o.cara, { cierraR: k, guina: 0.35 * k, sonrieR: 1.1 * s, sonrieL: 0.3 * s, dientes: 0.55 * s, cejaL: 0.8 * s }); } },
  resopla: { dura: 1.5, cara: { morros: 0.9, infla: 1, cejaL: 0.5, cejaR: 0.5, cierraL: 0.35 }, hace(t, o) { const k = onda(t, 1.5, 0.25); o.pecho += 0.05 * k; o.hombros -= 0.06 * k; o.baja += 0.10 * k; Object.assign(o.cara, { morros: 0.9 * k, abre: 0.12 * k, cejaL: 0.5 * k, cejaR: 0.5 * k, cierraL: 0.35 * k, cierraR: 0.35 * k }); return k; } },
  avisa: { dura: 0.8, cara: { cejaL: 1, cejaR: 1, ojazo: 0.5 }, hace(t, o) { const k = onda(t, 0.8); o.pecho += 0.05 * k; o.baja -= 0.05 * k; o.cara.cejaL = 0.7 * k; o.cara.cejaR = 0.7 * k; return k; } },
};

export class Vida {
  // donde: puntos de la sala a los que puede mirar, además de «tu» (la cámara), «vasos» y sus manos: { nombre: () => punto o null }
  constructor({ trile, camara, donde = {}, alHablar = () => {} }) {
    this.trile = trile;
    this.camara = camara;
    this.donde = donde;
    this.alHablar = alHablar;                       // (texto, sonido hecho): lo enseña y lo hace sonar main.js
    this.e = trile.enlaces;
    this.hueso = trile.enlaces.hueso;
    this.cara = new Cara(trile.escena);
    this.diente = new Diente(trile.escena, this.hueso.Head);
    this.base = [];                                 // cómo estaba cada hueso antes de tocarlo
    this.estado = 'espera';                         // menu, espera, mezcla, pregunta, copa o quieto (el tutorial y las repeticiones)
    this.animo = 'tranquilo';                       // la cara que tiene cuando no le pasa nada
    this.t = 0;
    this.puesta = null;                             // cara de ahora: { cual, queda }
    this.fuerza = Object.fromEntries(GESTOS.map(g => [g, 0]));
    this.haciendo = [];                             // movimientos en marcha: { cual, t }
    this.brillo = { falta: 0, t: 9 };                // el destello del diente: lo que aún puede tardar en enseñarlo, y cuánto hace que empezó
    this.mirada = { a: 'tu', queda: 1.5, manda: false };
    this.cuello = { giro: 0, baja: 0, vg: 0, vb: 0 };      // lo que ha girado la cabeza, y a qué velocidad
    this.ojos = { giro: 0, baja: 0 };
    this.parpado = { espera: 2, t: 9 };
    this.temblor = { x: 0, y: 0, espera: 0.5 };
    this.vasos = V(0, -0.30, -0.43);                // por dónde andan los vasos que se mueven
    this.metido = 0;                                // cuánto se ha echado hacia delante, al mezclar
    this.voz = null;                                // lo que está diciendo: { boca, t, dura, ok }
    this.quieto = {};
    for (const l of ['LeftEye', 'RightEye']) this.quieto[l] = this.hueso[l].quaternion.clone();
    // dónde tiene los ojos: el punto medio, desde el hueso de la cabeza, y lo que se separa cada uno
    const { LeftEye, RightEye } = this.hueso, metro = this.e.raiz.s.x;
    this.entrecejo = LeftEye.position.clone().add(RightEye.position).multiplyScalar(metro / 2).setX(0);
    this.separa = LeftEye.position.distanceTo(RightEye.position) * metro / 2;
    // hasta dónde agacha la cabeza, cuánto suben y bajan los ojos, y con cuánto han bajado ya los párpados del todo (radianes). El modelo trae los suyos
    this.tope = { cabeza: 0.20, sube: 0.40, baja: 0.46, parpado: 0.42, ...this.e.suyo?.tope };
    trile.alDeshacer = () => this.deshacer();
    trile.alVivir = dt => this.vivir(dt);
  }

  // ---------- Lo que se le puede pedir ----------
  poner(cual, segundos = 2) { this.puesta = { cual, queda: segundos }; this.destellar(cual); }
  hacer(cual) {
    if (cual === 'guino' && this.e.suyo.tuerto) cual = 'guinoTuerto';
    this.haciendo = this.haciendo.filter(h => h.cual !== cual).concat({ cual, t: 0 });
    this.destellar(cual);
  }
  destellar(cual) {
    if (!(cual in DESTELLA)) return;
    this.brillo = { falta: DESTELLA[cual], t: DESTELLA[cual] ? 9 : 0 };
    if (cual !== 'rie' && this.mirada.a !== 'gancho') this.mirar('tu', 1.2);      // si mira a la mesa, el bigote tapa el diente. Al reírse ya levanta la cabeza, y al compinche le guiña a él
  }
  mirar(a, segundos = 1) { this.mirada = { a, queda: segundos, manda: true }; }
  // Dice algo. La promesa se cumple al acabar; si dice otra cosa antes, la primera se corta
  hablar(texto) {
    this.callar();
    const hecho = decir(texto);
    this.alHablar(texto, hecho);
    return new Promise(ok => { this.voz = { ...hecho, t: 0, ok }; });
  }
  callar() { const v = this.voz; this.voz = null; if (v) { this.alHablar(''); v.ok(); } }
  // Vuelve a su ser
  calmar() { this.callar(); this.puesta = null; this.haciendo = []; this.brillo = { falta: 0, t: 9 }; this.mirada = { a: 'tu', queda: 0.5, manda: false }; }

  // ---------- En cada fotograma ----------
  deshacer() {
    for (const [h, q] of this.base) h.quaternion.copy(q);
    this.base = [];
  }

  vivir(dt) {
    this.deshacer();
    this.t += dt;
    const { hueso, e, t } = this, pose = {};
    this.base = TOCA.map(h => [hueso[h], hueso[h].quaternion.clone()]);
    for (const h of ['Hips', ...TOCA]) pose[h] = hueso[h].quaternion.clone();
    const o = this.suma(dt);

    // Tronco y hombros, con las manos clavadas donde estaban
    const manos = LADOS.map(l => { const b = e.brazo(pose, l); return { p: b.Hand.p, q: b.Hand.q, codo: b.ForeArm.p }; });
    for (const h of TRONCO) pose[h].multiply(euler(o.pecho / 3, o.tuerce / 3, o.cae / 3));
    let q = e.raiz.q.clone().multiply(pose.Hips);
    for (const h of TRONCO) q.multiply(pose[h]);
    const vuelta = q.clone().invert();
    for (const [i, l] of LADOS.entries()) {
      if (o.hombros) pose[l + 'Shoulder'].premultiply(vuelta.clone().multiply(Q().setFromAxisAngle(V(0, 0, 1), (i ? -1 : 1) * o.hombros)).multiply(q));
      e.colocar(pose, l, manos[i].p, manos[i].q, 0, manos[i].codo);          // tiene los brazos gordos: que el codo tampoco se mueva
    }
    this.mover(pose, q, o, dt);
    for (const h of TOCA) hueso[h].quaternion.copy(pose[h]);
    this.gesticular(o, dt);
  }

  // Lo que se suma ahora: respirar, seguir los vasos con el cuerpo y los movimientos que haya en marcha
  suma(dt) {
    const { t } = this, o = { giro: 0, baja: 0, ladea: 0, pecho: 0, tuerce: 0, cae: 0, hombros: 0, cara: {} };
    const aire = sin(2 * PI * 0.23 * t);
    o.pecho += 0.006 * aire; o.hombros += 0.010 * aire; o.baja -= 0.004 * aire;
    o.cae += 0.012 * sin(t * 0.37) + 0.006 * sin(t * 0.83 + 2); o.tuerce += 0.014 * sin(t * 0.29 + 1);
    o.ladea += 0.018 * sin(t * 0.41 + 0.6);
    const mezcla = this.estado === 'mezcla' ? 1 : 0;
    this.metido += (mezcla - this.metido) * (1 - exp(-3 * dt));
    o.pecho += 0.050 * this.metido;                  // se echa un poco hacia delante, y va detrás de las manos
    o.tuerce += this.metido * clamp(this.vasos.x, -0.2, 0.2) * -0.22; o.cae += this.metido * clamp(this.vasos.x, -0.2, 0.2) * -0.12;
    for (const h of this.haciendo) {
      h.t += dt;
      const { hace, cara: pone } = MOVIMIENTOS[h.cual];
      if (pone) {
        const { cara } = o;
        o.cara = {};
        const k = hace(h.t, o);
        o.cara = cara;
        for (const g in pone) cara[g] = max(cara[g] ?? 0, pone[g] * k);
        continue;
      }
      if (h.cual !== 'guinoTuerto' || this.e.suyo.tuerto !== 'R') { hace(h.t, o); continue; }
      const g = { baja: 0, ladea: 0, cara: {} };
      hace(h.t, g);
      o.baja += g.baja; o.ladea -= g.ladea;
      for (const k in g.cara) o.cara[k.replace(/[LR]$/, l => l === 'L' ? 'R' : 'L')] = g.cara[k];
    }
    this.haciendo = this.haciendo.filter(h => h.t < MOVIMIENTOS[h.cual].dura);
    return o;
  }

  // Decide adónde mira cuando no le han dicho nada
  atender(dt) {
    const m = this.mirada, van = Object.entries(this.trile.sitios).filter(([s, o]) => { const c = this.trile.casa[s]; return Math.hypot(o.position.x - c.x, o.position.z - c.z) > 0.006 || o.position.y - c.y > 0.01; });
    const medio = V(0, -0.30, -0.43);
    if (van.length) { medio.set(0, 0, 0); for (const [, o] of van) medio.addScaledVector(o.position, 1 / van.length); medio.y += 0.05; }
    this.vasos.lerp(medio, 1 - exp(-(this.estado === 'mezcla' ? 5 : 9) * dt));
    m.queda -= dt;
    if (m.queda > 0) return;
    const x = random(), otra = { mezcla: ['vasos', 0.80, 'tu', 0.45], pregunta: ['tu', 0.74, 'vasos', 0.9], copa: ['copa', 0.6, 'tu', 1.2], quieto: ['vasos', 1, 'vasos', 1], espera: ['tu', 0.80, 'lejos', 0.9], menu: ['tu', 0.72, 'lejos', 1.2] }[this.estado];
    if (this.estado === 'menu' && random() < 0.30) this.hacer(['guino', 'guino', 'resopla', 'asiente'][Math.floor(random() * 4)]);      // que no se aburra esperándote
    if (this.mirada !== m) return;                   // ha guiñado, y te mira a ti
    const a = x < otra[1] ? otra[0] : otra[2];
    if (a === 'lejos') this.lejos = V(entre(-1.5, 1.5), entre(-0.35, 0.35), -1.4);
    this.mirada = { a, queda: a === otra[0] ? entre(1.1, 3.2) : otra[3] * entre(0.8, 1.5), manda: false };
  }

  punto() {
    const { a } = this.mirada, { hueso } = this;
    if (a === 'tu') return this.camara.position;
    if (a === 'vasos') return this.vasos;
    if (a === 'Right' || a === 'Left') return hueso[a + 'Hand'].getWorldPosition(V());
    if (a === 'lejos') return this.lejos ?? this.camara.position;
    return this.donde[a]?.() ?? this.camara.position;
  }

  // Cuello, cabeza y ojos. La cabeza llega despacio y no del todo; los ojos saltan y ponen lo que falta
  mover(pose, pecho, o, dt) {
    const { e, hueso, cuello: c, ojos } = this, s = e.raiz.s.x;
    this.atender(dt);
    const base = pecho.clone().multiply(pose.Neck).multiply(pose.Head), vuelta = base.clone().invert();
    const cabeza = hueso.Head.getWorldPosition(V()), ojo = this.entrecejo.clone().applyQuaternion(base).add(cabeza), punto = this.punto();
    const d = punto.clone().sub(ojo).applyQuaternion(vuelta), plano = Math.hypot(d.x, d.z);
    let giro = Math.atan2(d.x, d.z);
    const baja = -Math.atan2(d.y, plano);
    if (abs(giro) > 2.4 && giro * c.giro < 0) giro = -giro;          // si estás detrás, que no cambie de lado a cada momento
    const detras = smoothstep(abs(giro), 1.5, 2.6);
    this.detras = detras;
    // la cabeza va detrás de los ojos, como con un muelle
    const metaGiro = clamp(giro * (this.mirada.manda ? 0.72 : 0.62), -1.02, 1.02) * (1 - 0.45 * detras), metaBaja = clamp(baja * (baja < 0 ? 0.76 : 0.40), -0.58, this.tope.cabeza) * (1 - detras), w = this.estado === 'mezcla' ? 7 : 8.5;
    c.vg += (w * w * (metaGiro - c.giro) - 2 * w * c.vg) * dt; c.vb += (w * w * (metaBaja - c.baja) - 2 * w * c.vb) * dt;
    c.giro += c.vg * dt; c.baja += c.vb * dt;
    const cg = c.giro + o.giro, cb = c.baja + o.baja + this.habla(dt);
    pose.Neck.multiply(euler(cb * 0.4, cg * 0.42, o.ladea * 0.4));
    pose.Head.multiply(euler(cb * 0.6, cg * 0.58, o.ladea * 0.6));

    // los ojos: hacia donde mira, con los saltitos que dan siempre
    const tm = this.temblor;
    if ((tm.espera -= dt) <= 0) { tm.espera = entre(0.35, 1.6); tm.x = entre(-1, 1) * 0.020; tm.y = entre(-1, 1) * 0.014; }
    const ahora = pecho.clone().multiply(pose.Neck).multiply(pose.Head).invert(), r = V();
    let mg = 0, mb = 0;
    for (const [l, x] of [['LeftEye', 1], ['RightEye', -1]]) {
      r.copy(punto).sub(ojo).applyQuaternion(ahora);
      r.x -= this.separa * x;                         // cada ojo, desde su sitio: de cerca se juntan
      const g = clamp(Math.atan2(r.x, r.z), -0.62, 0.62) * (1 - 0.5 * detras) + tm.x, b = clamp(-Math.atan2(r.y, Math.hypot(r.x, r.z)), -this.tope.sube, this.tope.baja) * (1 - detras) + tm.y;
      this[l] ??= { g, b };
      const k = 1 - exp(-38 * dt);
      const salto = abs(g - this[l].g) + abs(b - this[l].b);
      this[l].g += (g - this[l].g) * k; this[l].b += (b - this[l].b) * k;
      if (salto > 0.35 && this.parpado.t > 0.5 && random() < 6 * dt) this.parpado.t = 0;       // al cambiar mucho de sitio, a veces parpadea
      hueso[l].quaternion.copy(this.quieto[l]).multiply(euler(this[l].b, this[l].g, 0));
      mg += this[l].g / 2; mb += this[l].b / 2;
    }
    ojos.giro = mg; ojos.baja = mb;
  }

  // Al hablar, la cabeza acompaña un poco
  habla(dt) {
    const v = this.voz;
    if (!v) return 0;
    v.t += dt;
    if (v.t >= v.dura) { this.voz = null; this.alHablar('', null, true); v.ok(); return 0; }
    v.acento = (v.acento ?? 0) + (v.boca(v.t)[0] - (v.acento ?? 0)) * (1 - exp(-9 * dt));
    return -0.045 + 0.10 * v.acento;
  }

  // Junta la cara que tiene, lo que dice, los párpados y los parpadeos
  gesticular(o, dt) {
    const p = this.parpado, meta = { ...(CARAS[this.puesta?.cual ?? (this.estado === 'mezcla' ? 'concentrado' : this.animo)] ?? {}) };
    if (this.puesta && (this.puesta.queda -= dt) <= 0) this.puesta = null;
    for (const g in o.cara) meta[g] = max(abs(meta[g] ?? 0), abs(o.cara[g])) === abs(o.cara[g]) ? o.cara[g] : meta[g];
    if (this.trile.soplo) Object.assign(meta, { morros: 1, infla: 1 });
    const b = this.brillo;
    b.t += dt;
    if (this.voz) {
      const [abre, morros, estira] = this.voz.boca(this.voz.t);
      meta.abre = abre * 1.05 + 0.25 * (meta.abre ?? 0); meta.morros = morros * (1 - 0.8 * onda(b.t, 1)); meta.dientes = max(meta.dientes ?? 0, 0.30 * estira);
      for (const l of ['sonrieL', 'sonrieR']) meta[l] = (meta[l] ?? 0) * 0.7 + 0.28 * estira;
    }
    // los párpados siguen a los ojos: al mirar abajo, bajan
    const lee = clamp(this.ojos.baja / this.tope.parpado, -0.6, 1), entorna = 0.03 + (lee > 0 ? 0.46 : 0.42) * lee;
    p.t += dt;
    if ((p.espera -= dt) <= 0) { p.t = 0; p.espera = random() < 0.14 ? 0.28 : entre(2.0, 5.8); }
    const cierra = p.t < 0.06 ? p.t / 0.06 : p.t < 0.09 ? 1 : max(1 - (p.t - 0.09) / 0.12, 0);
    for (const g of GESTOS) {
      const f = meta[g] ?? 0, rapido = this.voz && ['abre', 'morros', 'dientes'].includes(g) ? 34 : abs(f) > abs(this.fuerza[g]) ? 15 : 7;
      this.fuerza[g] += (f - this.fuerza[g]) * (1 - exp(-rapido * dt));
    }
    const sale = { ...this.fuerza };
    for (const l of ['cierraL', 'cierraR']) sale[l] = clamp(max(this.fuerza[l] + entorna, cierra), -0.2, 1);
    this.repartir(sale);
    this.cara.poner(sale);
    if (b.falta > 0 && (b.falta -= dt, sale.rie > 0.25 && sale.morros < 0.12 && abs(this.cuello.vb) < 0.3)) Object.assign(b, { falta: 0, t: 0.1 });      // ya ha abierto la boca y levantado la cabeza
    this.diente.update(b.t, sale.morros);
  }

  // Las bocas enteras llevan ya dentro la sonrisa, los dientes y lo que se abren: donde manda una, las demás le dejan sitio
  repartir(s) {
    const uno = x => clamp(x, 0, 1), quita = (cuanto, ...gestos) => { for (const g of gestos) s[g] *= 1 - uno(cuanto); };
    const enteras = ['triste', 'rabia', 'recelo', 'asombro'], sueltas = ['sonrieL', 'sonrieR', 'seriaL', 'seriaR', 'dientes'];
    for (const l of 'LR') if (s['sonrie' + l] < 0) { s['seria' + l] = max(s['seria' + l], uno(-2.5 * s['sonrie' + l])); s['sonrie' + l] = 0; }
    quita(s.morros, 'rie', ...enteras, ...sueltas);
    quita(0.85 * s.morros, 'abre');
    quita(s.rie, 'abre', ...sueltas);
    quita(0.8 * s.abre, 'seriaL', 'seriaR', 'triste', 'recelo');       // al hablar, la boca se abre desde donde esté
    quita(0.5 * s.abre, 'rabia');
    quita(s.triste + s.rabia + s.recelo + s.asombro, ...sueltas);
    quita(s.cierraL, 'frunce', 'cae', 'ojazo');                        // el párpado ya está cerrado
  }
}
