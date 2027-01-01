// Une dos movimientos sin pasar por el reposo: las manos van de un vaso al siguiente.
// Parte de la postura en la que acaba uno (vasos ya quietos) y llega a la postura en la que empieza el otro.
import * as THREE from 'three';

export const FPS = 24;
const LADOS = ['Right', 'Left'], DEDOS = ['Thumb', 'Index', 'Middle', 'Ring', 'Pinky'];
const TRONCO = ['Hips', 'Spine', 'Spine1', 'Spine2'];
const CODO_MIN = -0.3413 + 0.051;         // altura del codo: el antebrazo descansa sobre la mesa
const V = () => new THREE.Vector3(), Q = () => new THREE.Quaternion();
const suave = x => { x = Math.min(Math.max(x, 0), 1); return x * x * x * (10 - 15 * x + 6 * x * x); };
// Sube y baja una sola vez, sin tirones: 0 en los extremos y 1 en a / (a + b)
export const onda = (w, a, b) => w <= 0 || w >= 1 ? 0 : (w * (a + b) / a) ** a * ((1 - w) * (a + b) / b) ** b;

// Camino de cada mano: un solo arco entre los dos vasos, lo más suave posible sin tocar los vasos ni la otra mano (los
// números salen de un optimizador). En metros: cuánto sube (alto, más porMetro por cada metro de distancia; extra al pasar la
// izquierda por encima de la derecha), cuánto se va hacia Barbabola (atras, atrasMetro) y cuánto se separa del vaso que suelta y
// del que coge (sale, llega). En partes del tiempo: lo que tardan los dedos en abrirse y cerrarse, y lo que la mano espera
// quieta al principio y al final (t0, t1).
export const FORMA = {
  // los brazos no se cruzan ni al salir ni al llegar
  libre: {
    Right: { alto: 0.0138, porMetro: 0.5402, atras: 0.0835, atrasMetro: -0.2248, extra: 0, sale: 0.0177, llega: 0.0179, abre: 0.327, cierra: 0.165, t0: 0, t1: 0 },
    Left: { alto: 0.0005, porMetro: 0.1685, atras: 0.0139, atrasMetro: -0.0892, extra: 0, sale: 0, llega: 0, abre: 0.303, cierra: 0.226, t0: 0, t1: 0 },
  },
  // llegan cruzados; si es al revés (salen cruzados) se usa lo mismo hacia atrás
  cruza: {
    Right: { alto: 0.0928, porMetro: 0.1332, atras: 0.0291, atrasMetro: 0.022, extra: 0, sale: 0.0249, llega: 0.0077, abre: 0.256, cierra: 0.224, t0: 0, t1: 0.132 },
    Left: { alto: 0, porMetro: 0, atras: -0.0363, atrasMetro: -0.1778, extra: 0.1308, sale: 0.0069, llega: 0.036, abre: 0.379, cierra: 0.251, t0: 0, t1: 0.03 },
  },
  // de un vaso al reposo; del reposo a un vaso, lo mismo hacia atrás
  mesa: {
    Right: { alto: 0.0373, porMetro: 0, atras: 0.0832, atrasMetro: 0.0324, extra: 0, sale: 0.01, llega: 0, abre: 0.21, cierra: 0.846, t0: 0.043, t1: 0.25 },
    Left: { alto: 0.0803, porMetro: 0.1405, atras: -0.0073, atrasMetro: -0.0649, extra: 0.0564, sale: 0.0242, llega: 0, abre: 0.181, cierra: 0.781, t0: 0, t1: 0.02 },
  },
  // salen y llegan cruzados
  doble: {
    Right: { alto: 0.118, porMetro: 0.074, atras: 0.0006, atrasMetro: -0.1442, extra: 0, sale: 0.0084, llega: 0.0089, abre: 0.332, cierra: 0.418, t0: 0.03, t1: 0.05 },
    Left: { alto: 0.0145, porMetro: 0.0533, atras: 0.0436, atrasMetro: -0.236, extra: 0.135, sale: 0, llega: 0, abre: 0.206, cierra: 0.242, t0: 0, t1: 0.004 },
  },
};
const alReves = F => ({ ...F, sale: F.llega, llega: F.sale, abre: F.cierra, cierra: F.abre, t0: F.t1, t1: F.t0 });
// Fotogramas que tarda una mano en hacer un camino de tantos metros. Con esto las manos vacías van a la misma velocidad y
// con la misma aceleración que cuando mueven los vasos (como mucho, unos 12 mm y 1,6 mm por fotograma)
export const dura = metros => 8 + 115 * metros;
export const largo = camino => {
  let s = 0;
  for (let k = 1, a = camino(0); k <= 24; k++) { const b = camino(k / 24); s += a.distanceTo(b); a = b; }
  return s;
};

export class Enlaces {
  // suyo: lo que trae apuntado el modelo (las medidas de sus manos). Aquí se usan forma, con las mismas claves que FORMA;
  // abierta, los dedos de cada mano al soltar un vaso; y mesa, cómo apoya una mano cerrada. Lo demás, en trampa.js, vida.js, tutorial.js y fotograma.js
  constructor(escena, clips, suyo) {
    this.clips = clips;
    this.suyo = suyo;
    this.forma = suyo?.forma ?? FORMA;
    this.hueso = {};
    escena.updateMatrixWorld(true);
    escena.traverse(o => { if (o.isBone && !o.name.startsWith('aux_')) this.hueso[o.name] = o; });      // los de ayuda, en brazos.js
    this.pista = {};
    for (const c of Object.values(clips)) {
      this.pista[c.name] = {};
      for (const t of c.tracks) this.pista[c.name][t.name] = t.createInterpolant();
    }
    this.raiz = { p: V(), q: Q(), s: V() };
    this.hueso.Hips.parent.matrixWorld.decompose(this.raiz.p, this.raiz.q, this.raiz.s);
    this.sitios = ['A', 'B', 'C'].map(s => escena.getObjectByName('sitio_' + s).position.clone());
    this.tramo = Object.fromEntries(Object.values(clips).map(c => [c.name, this.medir(c)]));
    // manos abiertas: un instante del acercamiento en el que ya van a coger el vaso
    this.abierta = { Right: this.postura('levantar_A', 11), Left: this.postura('cruce_AC', 17) };
    for (const l in suyo?.abierta) for (const h in suyo.abierta[l]) this.abierta[l][h] = Q().fromArray(suyo.abierta[l][h]);
    this.hechos = {};
  }

  // Primer y último fotograma en los que se mueve algún vaso
  medir(clip) {
    const n = Math.round(clip.duration * FPS), ts = clip.tracks.filter(t => /^sitio_.\.position$/.test(t.name)).map(t => t.createInterpolant());
    let ini = n, fin = 0;
    for (let f = 0; f < n; f++) for (const t of ts) {
      const a = [...t.evaluate(f / FPS)], b = t.evaluate((f + 1) / FPS);
      if (Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) > 2e-4) { ini = Math.min(ini, f); fin = Math.max(fin, f + 1); }
    }
    return { ini, fin, n };
  }

  postura(nombre, f) {
    const o = {};
    for (const h in this.hueso) {
      const t = this.pista[nombre][this.hueso[h].name + '.quaternion'];
      o[h] = t ? Q().fromArray(t.evaluate(f / FPS)).normalize() : this.hueso[h].quaternion.clone();
    }
    return o;
  }

  // La postura de reposo. Con una mano cerrada sobre la bola (punos), la apoya un poco más alta para que la bola quepa debajo
  quieta(f = 0, punos = []) {
    const o = this.postura('reposo', f), mesa = this.suyo?.mesa;
    if (mesa) for (const l of punos) {
      const b = this.brazo(o, l).Hand, m = mesa[l];
      this.colocar(o, l, b.p.clone().setY(b.p.y + m.sube), b.q.clone().multiply(Q().fromArray(m.giro)));
      for (const h in m.dedos) o[h] = Q().fromArray(m.dedos[h]);
    }
    return o;
  }

  // Posición y giro en el mundo de hombro, codo y muñeca
  brazo(pose, lado) {
    let p = this.raiz.p.clone(), q = this.raiz.q.clone();
    const s = this.raiz.s.x, o = {};
    for (const h of [...TRONCO, lado + 'Shoulder', lado + 'Arm', lado + 'ForeArm', lado + 'Hand']) {
      p = p.clone().add(this.hueso[h].position.clone().multiplyScalar(s).applyQuaternion(q));
      o[h.replace(lado, '') + 'P'] = q;                        // giro del padre
      q = q.clone().multiply(pose[h]);
      o[h.replace(lado, '')] = { p, q };
    }
    return o;
  }

  // Dirección horizontal del vaso a la mano; cero si la mano no está en ningún vaso
  fuera(pose, lado) {
    const b = this.brazo(pose, lado).Hand, s = this.raiz.s.x;
    const punta = d => {
      let p = b.p.clone(), q = b.q.clone();
      for (let j = 1; j <= 3; j++) { const h = `${lado}Hand${d}${j}`; p.add(this.hueso[h].position.clone().multiplyScalar(s).applyQuaternion(q)); q.multiply(pose[h]); }
      return p;
    };
    const c = punta('Middle').add(punta('Thumb')).multiplyScalar(0.5);
    const vaso = this.sitios.find(v => Math.hypot(v.x - c.x, v.z - c.z) < 0.035);
    return vaso ? { vaso, dir: V().set(b.p.x - vaso.x, 0, b.p.z - vaso.z).normalize() } : { vaso: null, dir: V() };
  }

  // Lleva la muñeca a su sitio (codo con el giro que ya tenía) y deja la mano con el giro pedido.
  // baja (0 a 1): el codo se va hacia abajo, que es como se enseña la palma sin retorcer el antebrazo. codo: punto del que no se aparta, si puede
  colocar(pose, lado, meta, giro, baja = 0, codo = null) {
    const b = this.brazo(pose, lado), S = b.Arm.p, la = b.ForeArm.p.distanceTo(S), lb = b.Hand.p.distanceTo(b.ForeArm.p);
    const eje = meta.clone().sub(S), L = Math.min(eje.length(), (la + lb) * 0.999); eje.normalize();
    const polo = (codo ?? b.ForeArm.p).clone().sub(S); polo.addScaledVector(eje, -polo.dot(eje)).normalize();
    if (baja) { const abajo = V().set(lado === 'Right' ? 0.30 : -0.30, -1, 0); abajo.addScaledVector(eje, -abajo.dot(eje)).normalize(); polo.lerp(abajo, baja).normalize(); }
    const ca = (la * la + L * L - lb * lb) / (2 * la * L);
    const centro = S.clone().addScaledVector(eje, la * ca), radio = la * Math.sqrt(Math.max(1 - ca * ca, 0));
    // el codo no baja de CODO_MIN: si hace falta, gira alrededor de la línea hombro-muñeca
    const lado90 = V().crossVectors(eje, polo), falta = (CODO_MIN - centro.y) / radio, R = Math.hypot(polo.y, lado90.y);
    if (polo.y < falta && falta < R) {
      const g = Math.atan2(lado90.y, polo.y), giroCodo = g - Math.sign(g) * Math.acos(falta / R);
      polo.multiplyScalar(Math.cos(giroCodo)).addScaledVector(lado90, Math.sin(giroCodo));
    }
    const E = centro.addScaledVector(polo, radio);
    const W = S.clone().addScaledVector(eje, L), u = V(), v = V();
    const r1 = Q().setFromUnitVectors(u.copy(b.ForeArm.p).sub(S).normalize(), v.copy(E).sub(S).normalize());
    const qA = r1.clone().multiply(b.Arm.q), qF0 = r1.clone().multiply(b.ForeArm.q);
    const r2 = Q().setFromUnitVectors(u.copy(b.Hand.p).sub(b.ForeArm.p).applyQuaternion(r1).normalize(), v.copy(W).sub(E).normalize());
    const qF = r2.multiply(qF0);
    pose[lado + 'Arm'] = b.ArmP.clone().invert().multiply(qA);
    pose[lado + 'ForeArm'] = qA.clone().invert().multiply(qF);
    pose[lado + 'Hand'] = qF.clone().invert().multiply(giro);
  }

  // De un movimiento a otro; cualquiera de los dos puede ser 'reposo' (las manos en la mesa). punos: las que tiene cerradas
  plan(de, a, punos) {
    return this.planEntre(de === 'reposo' ? this.quieta(0, punos) : this.postura(de, this.tramo[de].fin), a === 'reposo' ? this.quieta(0, punos) : this.postura(a, this.tramo[a].ini));
  }

  planEntre(A, B) {
    const M = {}, { forma } = this;
    for (const l of LADOS) {
      const p0 = this.brazo(A, l).Hand, p1 = this.brazo(B, l).Hand, f0 = this.fuera(A, l), f1 = this.fuera(B, l);
      const d = p0.p.distanceTo(p1.p);
      M[l] = { p0, p1, f0, f1, d, quieta: f0.vaso === f1.vaso && d < 0.04 };
    }
    // Con los brazos cruzados la izquierda está encima y pasa por encima de la derecha
    const cruz = P => !!M.Left[P].vaso && !!M.Right[P].vaso && M.Left[P].vaso.x > M.Right[P].vaso.x;
    const antes = cruz('f0'), luego = cruz('f1'), pasa = (antes || luego) && !M.Right.quieta;
    for (const l of LADOS) {
      const m = M[l], F = m.F = !m.f1.vaso ? forma.mesa[l] : !m.f0.vaso ? alReves(forma.mesa[l]) : antes && luego ? forma.doble[l] : luego ? forma.cruza[l] : antes ? alReves(forma.cruza[l]) : forma.libre[l];
      const encima = pasa && l === 'Left';                      // aunque no cambie de vaso, se levanta para dejar pasar a la derecha
      m.alto = (m.quieta ? 0 : F.alto) + F.porMetro * m.d + (encima ? F.extra : 0);
      m.quieta &&= !encima;
      m.t = [F.t0, 1 - F.t1];
      m.N = m.quieta ? 3 : dura(largo(w => this.camino(m, w))) / (m.t[1] - m.t[0]);
    }
    return { A, B, M, N: Math.round(Math.max(M.Right.N, M.Left.N)) };
  }

  // Posición de la muñeca en el instante w (0..1) de su camino
  camino(m, w) {
    const p = m.p0.p.clone().lerp(m.p1.p, suave(w)), F = m.F, arco = onda(w, 3, 3);
    if (m.quieta) return p;
    p.y += m.alto * arco;
    p.z += (F.atras + F.atrasMetro * m.d) * arco;
    return p.addScaledVector(m.f0.dir, F.sale * onda(w, 3, 5)).addScaledVector(m.f1.dir, F.llega * onda(w, 5, 3));
  }

  // Postura en el instante u (0..1) del enlace
  en({ A, B, M }, u) {
    const o = {}, g = suave(u);
    for (const h in A) o[h] = A[h].clone().slerp(B[h], g);
    for (const l of LADOS) {
      const m = M[l], w = Math.min(Math.max((u - m.t[0]) / (m.t[1] - m.t[0]), 0), 1), e = suave(w);
      for (const h of ['Arm', 'ForeArm']) o[l + h] = A[l + h].clone().slerp(B[l + h], e);
      if (!m.quieta) {
        const abre = suave(w / m.F.abre) * suave((1 - w) / m.F.cierra);
        for (const d of DEDOS) for (let j = 1; j <= 3; j++) {
          const h = `${l}Hand${d}${j}`;
          o[h] = A[h].clone().slerp(B[h], e).slerp(this.abierta[l][h], abre);
        }
      }
      this.colocar(o, l, this.camino(m, w), m.p0.q.clone().slerp(m.p1.q, e));
    }
    return o;
  }

  // Clip de Three.js con el enlace (se calcula la primera vez y se guarda)
  clip(de, a, punos = []) {
    const k = de + '>' + a + (this.suyo?.mesa && punos.length && [de, a].includes('reposo') ? '*' + punos : '');
    if (this.hechos[k]) return this.hechos[k];
    const plan = this.plan(de, a, punos);
    return this.hechos[k] = this.hacerClip(k, Array.from({ length: plan.N + 1 }, (_, f) => this.en(plan, f / plan.N)));
  }

  // Clip a partir de una lista de posturas, una por fotograma
  hacerClip(nombre, poses) {
    const t = [], val = {};
    poses.forEach((o, f) => {
      t.push(f / FPS);
      for (const h in o) {
        const v = val[h] ??= [], i = v.length;
        if (i && o[h].x * v[i - 4] + o[h].y * v[i - 3] + o[h].z * v[i - 2] + o[h].w * v[i - 1] < 0) o[h].set(-o[h].x, -o[h].y, -o[h].z, -o[h].w);
        v.push(...o[h].toArray());
      }
    });
    return new THREE.AnimationClip(nombre, (poses.length - 1) / FPS, Object.keys(val).map(h => new THREE.QuaternionKeyframeTrack(this.hueso[h].name + '.quaternion', t, val[h])));
  }
}
