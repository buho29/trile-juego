// Las trampas: Remy inclina un vaso al acabar un cruce, saca la bola por detrás y se la guarda en una mano.
// La derecha coge los vasos por abajo y la pesca en el momento. La izquierda los coge por arriba: deja la bola
// detrás del vaso y la recoge al soltarlo, de camino al siguiente (pesca).
import * as THREE from 'three';
import { FPS, dura, largo, onda } from './enlaces.js';

const RAD = Math.PI / 180, MESA = -0.3413, R_BOLA = 0.0125, R_VASO = 0.0385;
const V = (...a) => new THREE.Vector3(...a), Q = () => new THREE.Quaternion();
const suave = x => { x = Math.min(Math.max(x, 0), 1); return x * x * x * (10 - 15 * x + 6 * x * x); };
const mezcla = THREE.MathUtils.lerp;
const giro = (x, y, z) => Q().setFromEuler(new THREE.Euler(x * RAD, y * RAD, z * RAD));
// Giro de una mano que apunta los dedos y la palma hacia ahí
const ejes = (dedos, palma) => {
  const y = dedos.clone().normalize(), z = palma.clone().addScaledVector(y, -palma.dot(y)).normalize();
  return Q().setFromRotationMatrix(new THREE.Matrix4().makeBasis(V().crossVectors(y, z), y, z));
};
export const LADOS = ['Right', 'Left'], SIGNO = { Right: 1, Left: -1 };       // la izquierda es el reflejo de la derecha

// Mano cerrada sobre la bola: anular y meñique doblados, los otros tres libres para coger vasos
const DEDOS = ['Ring1', 'Ring2', 'Ring3', 'Pinky1', 'Pinky2', 'Pinky3'];
const dedos = (lado, angulos) => Object.fromEntries(angulos.map(([x, z], i) => [`${lado}Hand${DEDOS[i]}`, giro(x, 0, z * SIGNO[lado])]));
// (ángulos calculados para que anular y meñique vayan juntos y no se vea la bola de frente, pero sí desde los lados)
const PUNO = {
  Right: dedos('Right', [[22.8, 7.1], [90.4, 0], [41.9, 0], [2.8, -4.6], [86, 0], [27.9, 0]]),
  Left: dedos('Left', [[12.4, 3.9], [84.3, 0], [48.1, 0], [11.3, -8.4], [75.7, 0], [30.6, 0]]),
};
// Para cerrarse con un vaso cogido, los dedos pasan antes por aquí: rectos hacia el puño lo atravesarían
const RECOGE = Object.fromEntries(LADOS.map(l => [l, dedos(l, [[-30, 0], [90, 0], [70, 0], [-30, 0], [60, 0], [50, 0]])]));
// Centro de la bola respecto a la muñeca (metros, ejes de la mano)
const EN_PALMA = { Right: V(-0.0243, 0.0666, 0.0216), Left: V(0.0214, 0.0705, 0.0207) };
export const ROBO = 16;                        // fotogramas que dura el gesto
const INCLINA = 22 * RAD;                      // cuánto inclina el vaso
const SALE = { Right: V(0.45, 0, 0.9), Left: V(-0.20, 0, 0.98) }, LEJOS = { Right: 0.068, Left: 0.077 };   // por dónde sale la bola (z: hacia Remy) y hasta qué distancia rueda
// La recogida: fotogramas de bajar (camino: alto, atras) y de coger, altura de la muñeca y hacia dónde apuntan los dedos. Luego va
// al siguiente vaso con un solo arco (sube, porMetro, detras, llega; mas si acaba por encima de la derecha).
// La derecha espera a que la izquierda baje, o a que se quite de en medio si van a cruzarse (cruz), y entonces llega antes (frena)
export const PESCA = {
  baja: 28, coge: 5, muneca: 0.073, dedos: V(0.95, -0.05, -0.30), tapa: V(0, -0.5, 0.85), alto: 0.047, atras: 0.023,
  sube: 0.083, porMetro: 0, detras: 0.025, llega: 0.029, mas: 0.125, abre: 0.327, espera: 7, cruz: 0, frena: 3,
};
// Donde deja la bola después de enseñarla
export const FUERA = { Right: V(0.10, MESA + R_BOLA, -0.58), Left: V(-0.10, MESA + R_BOLA, -0.58) };

export class Trampa {
  constructor(enlaces) {
    this.e = enlaces;
    this.escala = enlaces.raiz.s.x;
    this.hechos = {};
  }

  // Manos que pueden robar la bola en un cruce: la derecha lleva el vaso de `de` y la izquierda el de `a`.
  // La izquierda solo si acaba con los brazos sin cruzar; si no, la derecha le estorba para recogerla.
  puede(bola, de, a) {
    return [bola === de && 'Right', bola === a && de < a && 'Left'].filter(Boolean);
  }

  // Cuelga la bola de una mano
  coger(bola, lado) {
    this.e.hueso[lado + 'Hand'].add(bola);
    bola.position.copy(EN_PALMA[lado]).divideScalar(this.escala);
    bola.scale.setScalar(1 / this.escala);
  }

  // El mismo movimiento con una mano cerrada, o las dos
  cerrada(clip, lados) {
    const k = clip.name + '*' + lados;
    return this.hechos[k] ??= (() => {
      const c = clip.clone(), pista = {};
      for (const l of lados) for (const h in PUNO[l]) pista[this.e.hueso[h].name + '.quaternion'] = PUNO[l][h];
      c.name = k;
      c.tracks = c.tracks.filter(t => !pista[t.name]);
      for (const n in pista) c.tracks.push(new THREE.QuaternionKeyframeTrack(n, [0], pista[n].toArray()));
      return c;
    })();
  }

  palma(pose, lado) { const b = this.e.brazo(pose, lado).Hand; return EN_PALMA[lado].clone().applyQuaternion(b.q).add(b.p); }

  // Final de un cruce con trucos: { Right, Left } con 'roba', 'farol' (solo cierra la mano) o nada.
  // Devuelve el clip, dónde empieza dentro del cruce y el camino de la bola, un punto por fotograma.
  robo(nombre, trucos) {
    const k = `${nombre}!${trucos.Right ?? ''},${trucos.Left ?? ''}`;
    if (this.hechos[k]) return this.hechos[k];
    const e = this.e, ini = e.tramo[nombre].fin - ROBO, [de, a] = nombre.slice(-2), ladron = LADOS.find(l => trucos[l] === 'roba');
    const poses = [], bola = [], sitios = {}, vaso_ = `sitio_${ladron === 'Right' ? de : a}`;      // el vaso con la bola
    for (let f = 0; f <= ROBO; f++) {
      const u = f / ROBO, t = (ini + f) / FPS, o = e.postura(nombre, ini + f);
      for (const s of 'ABC') for (const p of ['position', 'quaternion']) {
        const pista = e.pista[nombre][`sitio_${s}.${p}`];
        if (pista) (sitios[`sitio_${s}.${p}`] ??= []).push([...pista.evaluate(t)]);
      }
      if (ladron) {
        const vp = sitios[vaso_ + '.position'], vq = sitios[vaso_ + '.quaternion'] ??= [];
        const vaso = V().fromArray(vp[f]), b = e.brazo(o, ladron).Hand, palma = this.palma(o, ladron), dir = SALE[ladron].clone().normalize();
        // levanta el borde de detrás, donde no lo ve el jugador, apoyado en el de delante; la mano va con el vaso
        const pivote = vaso.clone().addScaledVector(dir, -R_VASO);
        const r = Q().setFromAxisAngle(V().crossVectors(dir, V(0, 1, 0)).normalize(), INCLINA * suave(u / 0.38) * suave((1 - u) / 0.42));
        const lleva = p => p.clone().sub(pivote).applyQuaternion(r).add(pivote);
        vp[f] = lleva(vaso).toArray();
        vq[f] = r.clone().multiply(vq[f] ? Q().fromArray(vq[f]) : Q()).toArray();
        e.colocar(o, ladron, lleva(b.p), r.clone().multiply(b.q));
        const rueda = vaso.clone().addScaledVector(dir, LEJOS[ladron] * suave((u - 0.20) / 0.40)); rueda.y = MESA + R_BOLA;
        bola.push(ladron === 'Right' ? rueda.lerp(lleva(palma), suave((u - 0.47) / 0.36)) : rueda);
      }
      const g1 = suave((u - 0.12) / 0.45), g2 = suave((u - 0.55) / 0.42);    // acaban de cerrarse cuando ya llega la bola
      for (const l of LADOS) if (trucos[l] === 'farol' || (l === 'Right' && trucos[l])) for (const h in PUNO[l]) o[h].slerp(RECOGE[l][h], g1).slerp(PUNO[l][h], g2);
      poses.push(o);
    }
    const clip = e.hacerClip(k, poses), ts = poses.map((_, f) => f / FPS);
    for (const n in sitios) clip.tracks.push(new (n.endsWith('position') ? THREE.VectorKeyframeTrack : THREE.QuaternionKeyframeTrack)(n, ts, sitios[n].flat()));
    return this.hechos[k] = { clip, ini, bola };
  }

  // Enlace tras un robo de la izquierda: suelta el vaso, baja por detrás, coge la bola y va al siguiente movimiento (o al reposo)
  pesca(de, a) {
    const k = `${de}~${a}`;
    if (this.hechos[k]) return this.hechos[k];
    const e = this.e, quieta = e.postura('reposo', 0), A = e.postura(de, e.tramo[de].fin), B = a === 'reposo' ? e.postura(a, 0) : e.postura(a, e.tramo[a].ini);
    const plan = e.planEntre(A, B), { M } = plan, P = PESCA, m = M.Left;
    const n1 = P.baja, n2 = n1 + P.coge;
    const vaso = e.sitios['ABC'.indexOf(de.slice(-2, -1))], suelo = vaso.clone().addScaledVector(SALE.Left.clone().normalize(), LEJOS.Left).setY(MESA + R_BOLA);
    const gTapa = ejes(P.dedos, P.tapa);                 // al subir, el dorso hacia el jugador para taparle la bola
    const gBaja = ejes(P.dedos, V(0, -1, 0)), pBaja = suelo.clone().sub(EN_PALMA.Left.clone().applyQuaternion(gBaja)).setY(MESA + P.muneca);
    const cruz = M.Right.f1.vaso && m.f1.vaso.x > M.Right.f1.vaso.x;       // acaba por encima de la derecha
    const sube = P.sube + P.porMetro * pBaja.distanceTo(m.p1.p) + (cruz ? P.mas : 0);
    const ida = w => {
      const p = pBaja.clone().lerp(m.p1.p, suave(w)).addScaledVector(m.f1.dir, P.llega * onda(w, 5, 3)), arco = onda(w, 3, 3);
      p.y += sube * arco; p.z += P.detras * arco;
      return p;
    };
    const sale = cruz ? n2 + P.cruz : P.espera, frena = cruz ? P.frena : 0;
    const N = Math.round(Math.max(n2 + dura(largo(ida)), sale + M.Right.N + frena));
    M.Right.t = [sale / N, 1 - frena / N];
    const poses = [], bola = [];
    for (let f = 0; f <= N; f++) {
      const o = e.en(plan, f / N);
      let p, g, abre;
      if (f <= n2) {
        const w = Math.min(f / n1, 1), arco = onda(w, 3, 3);
        p = m.p0.p.clone().lerp(pBaja, suave(w)); g = m.p0.q.clone().slerp(gBaja, suave(w / 0.85));
        p.y += P.alto * arco; p.z += P.atras * arco;
        abre = suave(w / 0.3);
        for (const h of ['LeftArm', 'LeftForeArm']) o[h] = A[h].clone().slerp(B[h], 0);
      } else {
        const w = (f - n2) / (N - n2), q = suave(w);
        p = ida(w); g = gBaja.clone().slerp(gTapa, suave(w / 0.22)).slerp(m.p1.q, suave((w - 0.22) / 0.70));
        abre = suave((1 - w) / P.abre);
        for (const h of ['LeftArm', 'LeftForeArm']) o[h] = A[h].clone().slerp(B[h], q);
      }
      const cierra = suave((f - n1 + 1) / P.coge);
      for (const h in A) if (h.startsWith('LeftHand') && h !== 'LeftHand') {
        // suelta el vaso, baja con los dedos como en la mesa y se vuelve a abrir para el siguiente
        const base = f <= n2 ? A[h].clone().slerp(e.abierta.Left[h], abre).slerp(quieta[h], suave((f / n1 - 0.4) / 0.5))
          : quieta[h].clone().slerp(e.abierta.Left[h], suave((f - n2) / 18)).slerp(B[h], 1 - abre);
        o[h] = PUNO.Left[h] ? base.slerp(PUNO.Left[h], f <= n2 ? cierra : 1) : base;
      }
      e.colocar(o, 'Left', p, g);
      poses.push(o);
      bola.push(suelo.clone().lerp(this.palma(o, 'Left'), cierra));
    }
    return this.hechos[k] = { clip: e.hacerClip(k, poses), bola };
  }

  // Desde el reposo: gira las manos hacia el jugador, las abre, enseña lo que hay, lo deja en la mesa y vuelve.
  // cerradas: las que empiezan con el puño. Devuelve el camino que haría la bola en cada mano.
  mostrar(lados, cerradas) {
    const k = `mostrar ${lados}*${cerradas}`;
    if (this.hechos[k]) return this.hechos[k];
    const e = this.e, SUELTA = 55, CAE = 5, FIN = 74, bola = {};
    const poses = Array.from({ length: FIN + 1 }, () => e.postura('reposo', 0));
    for (const l of lados) {
      const s = SIGNO[l], base = e.postura('reposo', 0), b0 = e.brazo(base, l).Hand, puno = PUNO[l];
      const canto = ejes(V(-0.45 * s, 0, -0.9), V(-0.9 * s, -0.25, 0.4)), arriba = ejes(V(-0.55 * s, -0.12, -0.8), V(-0.25 * s, 0.85, -0.45));
      // fotograma, muñeca, giro, torsión del antebrazo (grados), mano abierta (0 a 1)
      const claves = [
        [0, b0.p, b0.q, 0, 0], [9, V(0.31 * s, -0.20, -0.31), canto, 40, 0], [18, V(0.27 * s, -0.165, -0.40), arriba, 85, 0.1],
        [25, V(0.27 * s, -0.165, -0.40), arriba, 85, 1], [50, V(0.27 * s, -0.165, -0.40), arriba, 85, 1],
        [60, V(0.29 * s, -0.19, -0.38), canto, 40, 1], [FIN, b0.p, b0.q, 0, 1]];
      const camino = bola[l] = [];
      let c = 0, p0 = null;
      poses.forEach((o, f) => {
        while (c < claves.length - 2 && f > claves[c + 1][0]) c++;
        const [f0, pa, qa, ta, aa] = claves[c], [f1, pb, qb, tb, ab] = claves[c + 1], u = suave((f - f0) / (f1 - f0));
        o[l + 'ForeArm'].multiply(giro(0, s * mezcla(ta, tb, u), 0));
        e.colocar(o, l, pa.clone().lerp(pb, u), qa.clone().slerp(qb, u));
        for (const h in puno) {
          const abierta = base[h].clone().slerp(e.abierta[l][h], 0.4 * Math.min((FIN - f) / 24, 1));
          o[h] = (cerradas.includes(l) ? puno[h] : base[h]).clone().slerp(abierta, mezcla(aa, ab, u));
        }
        if (f <= SUELTA) camino.push(p0 = this.palma(o, l));
        else {                                           // cae y rueda hasta FUERA
          const w = (f - SUELTA) / (FIN - SUELTA), v = Math.min((f - SUELTA) / CAE, 1), p = p0.clone().lerp(FUERA[l], 1 - (1 - w) ** 2);
          p.y = mezcla(p0.y, FUERA[l].y, v * v);
          camino.push(p);
        }
      });
    }
    return this.hechos[k] = { clip: e.hacerClip(k, poses), bola };
  }

  // Abre en reposo las manos que estén cerradas
  abrir(lados) {
    return this.hechos['abrir ' + lados] ??= this.e.hacerClip('abrir ' + lados, Array.from({ length: 13 }, (_, f) => {
      const o = this.e.postura('reposo', 0);
      for (const l of lados) {
        const b = this.e.brazo(o, l).Hand;           // las levanta un poco para que los dedos no den en la mesa
        this.e.colocar(o, l, b.p.clone().setY(b.p.y + 0.024 * suave(f / 4) * suave((12 - f) / 6)), b.q);
        for (const h in PUNO[l]) o[h] = PUNO[l][h].clone().slerp(o[h], suave(f / 10));
      }
      return o;
    }));
  }
}
