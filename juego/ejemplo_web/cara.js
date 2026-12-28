// Los gestos de la cara de Remy. El modelo no trae ninguno: aquí se deducen de su malla al cargar (tiene párpados, labios, dientes y encías).
// Cada gesto mueve unos puntos de la piel, y quedan como «morph targets» de Three.js: se mezclan y no cuestan nada mientras están a cero.
import * as THREE from 'three';

const { smoothstep, clamp, lerp } = THREE.MathUtils;
const V = (...a) => new THREE.Vector3(...a), RAD = Math.PI / 180;
const campana = x => Math.exp(-x * x);

// Todo se mide en metros desde el medio de los dos ojos: x hacia su izquierda, y hacia arriba, z hacia delante
const COMISURA = { L: V(0.0231, -0.0605, 0.034), R: V(-0.0222, -0.0591, 0.034) };         // las esquinas de la boca
const LABIO = { arriba: V(0, -0.0545, 0.044), abajo: V(0, -0.0625, 0.0445) };             // el medio de cada labio, por fuera
const MANDIBULA = V(0, -0.030, -0.045);         // el eje sobre el que gira, delante de las orejas
const ABRE = 13 * RAD;                          // lo que baja la mandíbula con «abre» a 1
const PARTE = -0.058;                           // los dientes que asoman por encima de aquí son los de arriba

// Lo que se puede pedir. L es su izquierda
export const GESTOS = ['cierraL', 'cierraR', 'guina', 'cejaL', 'cejaR', 'ceno', 'sonrieL', 'sonrieR', 'abre', 'dientes', 'morros'];

export class Cara {
  constructor(escena, hueso) {
    const { Head, LeftEye, RightEye } = hueso;
    this.mallas = [];
    this.valor = Object.fromEntries(GESTOS.map(g => [g, 0]));
    escena.updateMatrixWorld(true);
    const cabeza = {};
    escena.traverse(o => { if (o.isSkinnedMesh && ['Body', 'Eyelashes'].includes(o.name)) cabeza[o.name] = o; });
    const metro = V().setFromMatrixScale(Head.matrixWorld).x, sk = cabeza.Body.skeleton;
    // Dónde están los ojos con la cabeza derecha: de ahí salen el centro y los ejes de la cara
    const ojo = { L: LeftEye.position.clone().multiplyScalar(metro), R: RightEye.position.clone().multiplyScalar(metro) };
    const x = ojo.L.clone().sub(ojo.R).normalize(), z = V(0, 0, 1).addScaledVector(x, -x.z).normalize(), y = V().crossVectors(z, x);
    const marco = new THREE.Matrix4().makeBasis(x, y, z).setPosition(ojo.L.clone().add(ojo.R).multiplyScalar(0.5)).invert()
      .multiply(new THREE.Matrix4().makeScale(metro, metro, metro)).multiply(sk.boneInverses[sk.bones.indexOf(Head)]);
    this.ojo = { L: V(ojo.L.distanceTo(ojo.R) / 2, 0, 0), R: V(-ojo.L.distanceTo(ojo.R) / 2, 0, 0) };

    const piel = leer(cabeza.Body, marco, Head), pestanas = leer(cabeza.Eyelashes, marco, Head);
    const parpados = Object.fromEntries(['L', 'R'].map(l => [l, new Parpados(piel, this.ojo[l])]));
    this.montar(cabeza.Body, piel, this.campos(piel, parpados));
    this.montar(cabeza.Eyelashes, pestanas, dePestanas(pestanas, parpados));
  }

  // Lo que se mueve cada punto de la piel con cada gesto: función del punto y de su número
  campos(m, parpados) {
    const arriba = lejos(m, LABIO.arriba), abajo = lejos(m, LABIO.abajo), tapa = 0.013;
    const suelto = m.pieza.map(p => p !== m.piel);                       // dientes, encías y lengua
    // de quién es cada punto: 0 del labio de arriba, 1 del de abajo. Se mide por la piel: por la boca no se puede pasar
    const deAbajo = m.q.map((q, i) => suelto[i] ? (m.alto[m.pieza[i]] > PARTE ? 0 : 1) : smoothstep(arriba[i] - abajo[i], -tapa, tapa));
    const barbilla = q => smoothstep(Math.atan2(q.y - MANDIBULA.y, q.z - MANDIBULA.z) / RAD, -64, -46);      // el cuello ya no va con ella
    const cara = q => smoothstep(q.z, -0.02, 0.012);                    // por detrás de aquí no se mueve nada
    const boca = q => campana(Math.hypot(q.x / 0.027, (q.y + 0.0585) / 0.017)) * cara(q);
    const de = (q, c, r) => campana(q.distanceTo(c) / r) * cara(q);
    const elipse = (q, cx, cy, rx, ry) => campana(Math.hypot((q.x - cx) / rx, (q.y - cy) / ry)) * cara(q);
    const lado = l => l === 'L' ? 1 : -1;
    const ceja = l => (q, i) => suelto[i] ? null : V(0.0012 * lado(l), 0.0072, 0.0004).multiplyScalar(elipse(q, 0.030 * lado(l), 0.021, 0.021, 0.013));
    const sonrie = l => (q, i) => {
      if (suelto[i]) return null;
      const s = lado(l), pomulo = V(0.037 * s, -0.030, 0.030);
      return V(0.0062 * s, 0.0058, -0.0040).multiplyScalar(de(q, COMISURA[l], 0.0175))
        .add(V(0.0008 * s, 0.0032, 0.0020).multiplyScalar(de(q, pomulo, 0.017)));
    };
    return {
      cierraL: (q, i) => suelto[i] ? null : parpados.L.cierra(q),
      cierraR: (q, i) => suelto[i] ? null : parpados.R.cierra(q),
      guina: (q, i) => suelto[i] ? null : parpados[q.x > 0 ? 'L' : 'R'].aprieta(q),
      cejaL: ceja('L'), cejaR: ceja('R'),
      ceno: (q, i) => {
        if (suelto[i]) return null;
        const s = Math.sign(q.x) || 1, medio = smoothstep(Math.abs(q.x), 0, 0.009);
        return V(-0.0040 * s * medio, -0.0046, 0.0010).multiplyScalar(elipse(q, 0.0125 * s, 0.0165, 0.0125, 0.0115))
          .add(V(0, -0.0020, 0).multiplyScalar(elipse(q, 0.032 * s, 0.020, 0.014, 0.010)));
      },
      sonrieL: sonrie('L'), sonrieR: sonrie('R'),
      abre: (q, i) => {
        const k = deAbajo[i] * (suelto[i] ? 1 : barbilla(q)), r = q.clone().sub(MANDIBULA);
        return k ? V(0, r.y * Math.cos(ABRE) - r.z * Math.sin(ABRE) - r.y, r.z * Math.cos(ABRE) + r.y * Math.sin(ABRE) - r.z).multiplyScalar(k) : null;
      },
      dientes: (q, i) => {
        if (suelto[i]) return null;
        const a = campana(arriba[i] / 0.017) * (1 - deAbajo[i]), b = campana(abajo[i] / 0.015) * deAbajo[i];
        return V(0, 0.0042 * a - 0.0040 * b, 0.0006 * (a + b)).multiplyScalar(1 - 0.35 * smoothstep(Math.abs(q.x), 0.008, 0.022));
      },
      morros: (q, i) => suelto[i] ? null : V(-0.40 * q.x, 0, 0.0070).multiplyScalar(boca(q)),
    };
  }

  // Guarda los gestos en la malla, con sus normales para que la luz los siga
  montar(malla, m, campos) {
    const g = malla.geometry, n = m.q.length, vuelta = m.matriz.clone().invert(), lineal = new THREE.Matrix3().setFromMatrix4(vuelta), base = normales(m, m.q);
    const giro = new THREE.Matrix3().getNormalMatrix(m.matriz).invert();                  // las normales, de vuelta a la malla
    g.morphAttributes.position = []; g.morphAttributes.normal = [];
    g.morphTargetsRelative = true;
    for (const gesto of GESTOS) {
      const p = new Float32Array(n * 3), nn = new Float32Array(n * 3), movidos = m.q.map((q, i) => {
        const d = m.peso[i] > 0.02 ? campos[gesto](q, i) : null;
        if (!d) return q;
        d.multiplyScalar(m.peso[i]);
        d.clone().applyMatrix3(lineal).toArray(p, i * 3);
        return d.add(q);
      });
      const v = V();
      for (const [i, N] of normales(m, movidos).entries()) v.copy(N).sub(base[i]).applyMatrix3(giro).toArray(nn, i * 3);
      g.morphAttributes.position.push(new THREE.BufferAttribute(p, 3));
      g.morphAttributes.normal.push(new THREE.BufferAttribute(nn, 3));
    }
    malla.updateMorphTargets();
    this.mallas.push(malla);
  }

  // Pone los gestos: { nombre: cuánto }. Los que no se digan se quedan como estaban
  poner(gestos) {
    Object.assign(this.valor, gestos);
    for (const m of this.mallas) for (const [i, g] of GESTOS.entries()) m.morphTargetInfluences[i] = this.valor[g];
  }
}

// Los puntos de una malla medidos en la cara, y cuáles son el mismo aunque estén repetidos
function leer(malla, marco, Head) {
  const g = malla.geometry, { position, skinIndex, skinWeight } = g.attributes, h = malla.skeleton.bones.indexOf(Head), matriz = marco.clone().multiply(malla.bindMatrix);
  const q = [], peso = [], mismo = [], sitios = new Map(), indice = [...g.index.array];
  for (let i = 0; i < position.count; i++) {
    const p = V().fromBufferAttribute(position, i), clave = p.toArray().join();
    if (!sitios.has(clave)) sitios.set(clave, i);
    mismo.push(sitios.get(clave));
    q.push(p.applyMatrix4(matriz));
    let k = 0;
    for (let c = 0; c < 4; c++) if (skinIndex.getComponent(i, c) === h) k += skinWeight.getComponent(i, c);
    peso.push(k);
  }
  // Piezas sueltas: la piel, cada diente, las encías
  const padre = mismo.map((_, i) => i), raiz = i => { while (padre[i] !== i) i = padre[i] = padre[padre[i]]; return i; };
  for (let t = 0; t < indice.length; t += 3) for (const k of [1, 2]) padre[raiz(mismo[indice[t + k]])] = raiz(mismo[indice[t]]);
  const pieza = mismo.map(raiz), cuantos = {}, alto = {};
  for (const [i, p] of pieza.entries()) if (peso[i] > 0.5) { cuantos[p] = (cuantos[p] ?? 0) + 1; alto[p] = Math.max(alto[p] ?? -9, q[i].y); }
  const piel = Number(Object.keys(cuantos).reduce((a, b) => cuantos[a] > cuantos[b] ? a : b));
  return { q, peso, mismo, indice, matriz, pieza, piel, alto };
}

// Normales suaves de la malla con los puntos en otro sitio
function normales({ mismo, indice, peso }, q) {
  const n = mismo.map((m, i) => m === i ? V() : null), a = V(), b = V();
  for (let t = 0; t < indice.length; t += 3) {
    const [i, j, k] = [indice[t], indice[t + 1], indice[t + 2]];
    if (!(peso[i] > 0.02 || peso[j] > 0.02 || peso[k] > 0.02)) continue;
    a.subVectors(q[j], q[i]).cross(b.subVectors(q[k], q[i]));
    for (const v of [i, j, k]) n[mismo[v]].add(a);
  }
  for (const v of n) v?.normalize();
  return mismo.map(m => n[m]);
}

// Lo que hay de cada punto a uno dado, yendo por la piel (Dijkstra)
function lejos({ q, mismo, indice, pieza, piel, peso }, punto) {
  const vecinos = new Map(), d = new Map(), hechos = new Set();
  const une = (a, b) => { if (!vecinos.has(a)) vecinos.set(a, new Set()); vecinos.get(a).add(b); };
  for (let t = 0; t < indice.length; t += 3) for (let k = 0; k < 3; k++) {
    const a = mismo[indice[t + k]], b = mismo[indice[t + (k + 1) % 3]];
    if (pieza[a] === piel && peso[a] > 0.02) { une(a, b); une(b, a); }
  }
  let mejor = null;
  for (const a of vecinos.keys()) if (mejor === null || q[a].distanceTo(punto) < q[mejor].distanceTo(punto)) mejor = a;
  const cola = [[0, mejor]];
  d.set(mejor, 0);
  while (cola.length) {
    let m = 0;
    for (let i = 1; i < cola.length; i++) if (cola[i][0] < cola[m][0]) m = i;
    const [da, a] = cola[m];
    cola[m] = cola.at(-1); cola.pop();
    if (hechos.has(a)) continue;
    hechos.add(a);
    if (da > 0.12) continue;
    for (const b of vecinos.get(a)) {
      const db = da + q[a].distanceTo(q[b]);
      if (db < (d.get(b) ?? 9)) { d.set(b, db); cola.push([db, b]); }
    }
  }
  return mismo.map(m => d.get(m) ?? 0.2);
}

// Los párpados de un ojo giran alrededor de él. Aquí se busca dónde está el borde de cada uno, a lo ancho del ojo
const RADIO = 0.0156, ANCHO = 0.0165, PASOS = 34;
class Parpados {
  constructor(m, ojo) {
    this.ojo = ojo;
    // Se recorren las aristas de la piel que toca el globo del ojo y se apunta a qué ángulo están, tira a tira
    const tiras = Array.from({ length: PASOS }, () => []), a = V();
    for (let t = 0; t < m.indice.length; t += 3) for (let k = 0; k < 3; k++) {
      const p = m.q[m.indice[t + k]], q = m.q[m.indice[t + (k + 1) % 3]];
      if (p.distanceTo(ojo) > 0.03 || m.pieza[m.indice[t]] !== m.piel) continue;
      for (let u = 0; u < 1; u += 0.1) {
        a.lerpVectors(p, q, u).sub(ojo);
        const r = a.length();
        if (r < RADIO - 0.0008 || r > RADIO + 0.0030 || a.z < 0.004 || Math.abs(a.x) >= ANCHO) continue;
        tiras[Math.floor((a.x / ANCHO + 1) / 2 * PASOS)].push(Math.atan2(a.y, a.z));
      }
    }
    // El hueco más grande de cada tira, a la altura de la pupila, es lo que se ve del ojo
    const huecos = tiras.map(l => {
      l.sort((x, y) => x - y);
      let hueco = [0, 0];
      for (let i = 1; i < l.length; i++) if (l[i] - l[i - 1] > hueco[1] - hueco[0] && l[i] > 0 && l[i - 1] < 2 * RAD) hueco = [l[i - 1], l[i]];
      return hueco;
    });
    // Se abre en el medio y se cierra en las dos esquinas. Más allá, el borde es una sola línea que no se mueve
    const abierto = i => huecos[i][1] - huecos[i][0] > 4 * RAD, linea = ([a, b]) => [(a + b) / 2, (a + b) / 2];
    let i = PASOS / 2, j = i;
    while (i > 0 && abierto(i - 1)) i--;
    while (j < PASOS - 1 && abierto(j + 1)) j++;
    this.borde = huecos.map((h, k) => k < i ? linea(huecos[i]) : k > j ? linea(huecos[j]) : h);
  }

  // Ángulos del borde de abajo y del de arriba, en esa x (desde el centro del ojo)
  bordes(x) {
    const f = clamp((x / ANCHO + 1) / 2 * PASOS - 0.5, 0, PASOS - 1), i = Math.min(Math.floor(f), PASOS - 2), a = this.borde[i], b = this.borde[i + 1];
    return [lerp(a[0], b[0], f - i), lerp(a[1], b[1], f - i)];
  }

  // Gira un punto alrededor del ojo tantos radianes hacia abajo, y lo separa un pelo para que no se meta en él
  gira(q, angulo, separa = 0) {
    const r = q.clone().sub(this.ojo), c = Math.cos(angulo), s = Math.sin(angulo), n = V(r.x, r.y * c - r.z * s, r.z * c + r.y * s);
    const l = n.length();
    return n.multiplyScalar((l + separa) / l).sub(r);
  }

  // cuánto participa un punto: todo en el borde y nada al llegar a la ceja (o al pómulo)
  mueve(q, baja, sube) {
    const r = q.clone().sub(this.ojo), cerca = 1 - smoothstep(r.length(), RADIO + 0.007, RADIO + 0.016);
    if (r.z < 0.002 || !cerca) return null;
    const [abajo, arriba] = this.bordes(r.x), a = Math.atan2(r.y, r.z), hueco = arriba - abajo;
    if (a > (abajo + arriba) / 2) {
      const k = 1 - smoothstep(a, arriba + 9 * RAD, arriba + 46 * RAD);
      return this.gira(q, hueco * baja * k * cerca, 0.0004 * k * baja);
    }
    const k = 1 - smoothstep(-a, -abajo + 3 * RAD, -abajo + 38 * RAD);
    return this.gira(q, -hueco * sube * k * cerca, 0.0003 * k * sube);
  }
  cierra(q) { return this.mueve(q, 0.90, 0.12); }
  aprieta(q) { return this.mueve(q, 0.16, 0.34); }
}

// Las pestañas van con el borde de su párpado
function dePestanas(m, parpados) {
  const medio = {};                                       // altura media de cada tira de pestañas
  for (const [i, p] of m.pieza.entries()) (medio[p] ??= []).push(m.q[i].y);
  for (const p in medio) medio[p] = medio[p].reduce((s, y) => s + y, 0) / medio[p].length;
  const con = (l, baja, sube) => (q, i) => {
    if (l && (q.x > 0) !== (l === 'L')) return null;
    const P = parpados[q.x > 0 ? 'L' : 'R'], [abajo, arriba] = P.bordes(clamp(q.x - P.ojo.x, -ANCHO * 0.98, ANCHO * 0.98)), hueco = arriba - abajo;
    return P.gira(q, medio[m.pieza[i]] > 0 ? hueco * baja : -hueco * sube);
  };
  return { ...Object.fromEntries(GESTOS.map(g => [g, () => null])), cierraL: con('L', 0.90, 0.12), cierraR: con('R', 0.90, 0.12), guina: con('', 0.16, 0.34) };
}
