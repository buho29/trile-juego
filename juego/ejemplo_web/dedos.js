// En los movimientos originales hay dedos vecinos que se atraviesan. Aquí se abren lo justo para que solo se rocen:
// el corazón no se toca; el índice se aparta hacia el pulgar, y el anular y el meñique hacia el otro lado.
import * as THREE from 'three';

const FPS = 24, RAD = Math.PI / 180, MAX = 24 * RAD;
// Radio de cada falange (metros). La primera se deja fuera: junto a la palma los dedos están unidos
const RADIO = { Index: [0, 0.0100, 0.0082], Middle: [0, 0.0098, 0.0080], Ring: [0, 0.0096, 0.0081], Pinky: [0, 0.0086, 0.0071] };
const PARES = [['Index', 'Middle', 1], ['Ring', 'Middle', -1], ['Pinky', 'Ring', -1]];     // dedo que se mueve, vecino y sentido
// Holgura añadida por mano y dedo, donde la piel sobresale más que el radio
const HOLGURA = { Right: { Index: 0.0035, Ring: 0, Pinky: 0 }, Left: { Index: 0, Ring: 0.0055, Pinky: 0 } };
const _u = new THREE.Vector3(), _w = new THREE.Vector3(), _c = new THREE.Vector3();
const Z = new THREE.Vector3(0, 0, 1);

const puntoSegmento = (p, a, b) => {
  _u.subVectors(b, a); _w.subVectors(p, a);
  return _w.addScaledVector(_u, -THREE.MathUtils.clamp(_w.dot(_u) / _u.lengthSq(), 0, 1)).length();
};

export function separarDedos(escena, clips) {
  const hueso = {};
  escena.updateMatrixWorld(true);
  escena.traverse(o => { if (o.isBone) hueso[o.name.replace(/^mixamorig:?/, '')] = o; });
  const s = hueso.Hips.parent.getWorldScale(new THREE.Vector3()).x;

  // Articulaciones de un dedo respecto a la mano
  const cadena = (base, q) => {
    const P = [hueso[base + 1].position.clone().multiplyScalar(s)], g = q[0].clone();
    for (let j = 1; j <= 3; j++) {
      P.push(hueso[base + (j + 1)].position.clone().multiplyScalar(s).applyQuaternion(g).add(P[j - 1]));
      if (j < 3) g.multiply(q[j]);
    }
    return P;
  };
  // Hueco entre dos dedos (negativo si se atraviesan)
  const hueco = (d, A, e, B) => {
    let m = 1;
    for (let i = 1; i < 3; i++) for (let k = 1; k < 3; k++) {
      const r = RADIO[d][i] + RADIO[e][k];
      for (let t = 0; t <= 4; t++) {
        m = Math.min(m, puntoSegmento(_c.lerpVectors(A[i], A[i + 1], t / 4), B[k], B[k + 1]) - r,
          puntoSegmento(_c.lerpVectors(B[k], B[k + 1], t / 4), A[i], A[i + 1]) - r);
      }
    }
    return m;
  };

  for (const clip of Object.values(clips)) {
    const pista = Object.fromEntries(clip.tracks.map(t => [t.name, t])), n = Math.round(clip.duration * FPS);
    const tiempos = Array.from({ length: n + 1 }, (_, f) => f / FPS);
    for (const [lado, signo] of [['Right', -1], ['Left', 1]]) {
      const lee = {}, nuevo = { Index: [], Ring: [], Pinky: [] };
      for (const d in RADIO) lee[d] = [1, 2, 3].map(j => {
        const h = hueso[`${lado}Hand${d}${j}`], t = pista[h.name + '.quaternion']?.createInterpolant();
        return f => t ? new THREE.Quaternion().fromArray(t.evaluate(f / FPS)).normalize() : h.quaternion.clone();
      });
      for (let f = 0; f <= n; f++) {
        const q = {}, P = {};
        for (const d in RADIO) { q[d] = lee[d].map(x => x(f)); P[d] = cadena(`${lado}Hand${d}`, q[d]); }
        for (const [d, vecino, sentido] of PARES) {
          const base = q[d][0].clone(), abre = a => {
            q[d][0].copy(base).multiply(new THREE.Quaternion().setFromAxisAngle(Z, a * sentido * signo));
            P[d] = cadena(`${lado}Hand${d}`, q[d]);
            return hueco(d, P[d], vecino, P[vecino]) - HOLGURA[lado][d];
          };
          if (abre(0) < 0) {
            let a = 0, b = MAX;
            for (let i = 0; i < 12; i++) { const m = (a + b) / 2; if (abre(m) < 0) a = m; else b = m; }
            abre(b);
          }
          nuevo[d].push(...q[d][0].toArray());
        }
      }
      for (const d in nuevo) {
        const k = hueso[`${lado}Hand${d}1`].name + '.quaternion';
        clip.tracks = clip.tracks.filter(t => t.name !== k);
        clip.tracks.push(new THREE.QuaternionKeyframeTrack(k, tiempos, nuevo[d]));
      }
    }
  }
}
