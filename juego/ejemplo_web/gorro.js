// Gorro de Navidad de Remy: se cuelga de su cabeza y aplasta el pelo que lo atravesaría. El modelo es arte/gorro.glb.
import * as THREE from 'three';
import { GLTFLoader } from './lib/loaders/GLTFLoader.js';

// Medidas en metros respecto al hueso de la cabeza: x a su izquierda, y arriba, z hacia la cara
const BOCA = new THREE.Vector3(-0.002, 0.113, -0.020);     // centro de la boca del gorro
const TAMANO = new THREE.Vector3(0.285, 0.255, 0.312);     // escala del modelo (su boca mide unos 0.38 de radio)
const GIRO = new THREE.Euler(-0.30, Math.PI, 0.06, 'XZY'); // echado hacia atrás y un poco ladeado; el giro del medio lleva la borla detrás
const HUECO = new THREE.Vector3(0.088, 0.108, 0.100);      // radios de lo que cabe dentro: ancho, alto y fondo
const BORDE = 0.022;                                       // el pelo empieza a pegarse a la cabeza un poco antes de la boca

const CAPAS = 12, LARGO = 0.034, MECHONES = 230;            // capas de pelusa, largo (en unidades del modelo) y mechones por lado de la textura

export async function ponerGorro(modelo, url) {
  const gorro = (await new GLTFLoader().loadAsync(url)).scene, pelos = [];
  let cabeza;
  modelo.updateMatrixWorld(true);
  modelo.traverse(o => {
    if (o.isBone && o.name.endsWith('Head')) cabeza = o;
    if (o.isSkinnedMesh && o.name.startsWith('Hair')) pelos.push(o);
  });
  const metro = 1 / new THREE.Vector3().setFromMatrixScale(cabeza.matrixWorld).x;
  const sitio = new THREE.Group();                         // aquí dentro se mide en metros
  sitio.scale.setScalar(metro);
  gorro.position.copy(BOCA);
  gorro.rotation.copy(GIRO);
  gorro.scale.copy(TAMANO);
  gorro.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; });
  for (const m of gorro.getObjectsByProperty('isMesh', true)) m.add(pelusa(m));
  sitio.add(gorro);
  cabeza.add(sitio);
  sitio.updateMatrixWorld(true);
  const boca = new THREE.Object3D();
  boca.position.copy(BOCA);
  boca.rotation.copy(GIRO);
  sitio.add(boca);
  boca.updateMatrixWorld(true);
  for (const p of pelos) {
    aplastar(p, cabeza, boca.matrixWorld);
    p.receiveShadow = false;                               // a la sombra del gorro parecería moreno
  }
  boca.removeFromParent();
  return gorro;
}

// Pelo de la tela: la misma malla repetida en capas cada vez más separadas, con un dibujo de mechones que se afinan.
// Largo en lo blanco (franja y borla) y corto en lo rojo.
function pelusa(malla) {
  const tela = malla.material;
  tela.normalScale.setScalar(0.5);
  const mat = tela.clone();
  mat.alphaToCoverage = true;                              // bordes suaves sin ordenar transparencias
  mat.onBeforeCompile = s => {
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
      varying float vCapa;`).replace('#include <begin_vertex>', `#include <begin_vertex>
      vCapa = (float(gl_InstanceID) + 1.0) / ${CAPAS}.0;
      transformed += objectNormal * vCapa * ${LARGO.toFixed(3)} - vec3(0.0, vCapa * vCapa * ${(LARGO * 0.45).toFixed(4)}, 0.0);`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      varying float vCapa;
      vec3 azar(vec2 p) { vec3 q = fract(p.xyx * vec3(.1031, .1030, .0973)); q += dot(q, q.yxz + 33.33); return fract((q.xxy + q.yzz) * q.zyx); }`)
      .replace('#include <map_fragment>', `#include <map_fragment>
      float blanco = 1.0 - smoothstep(0.25, 0.6, 1.0 - diffuseColor.g / max(diffuseColor.r, 0.01));
      float queda = 0.0;                                   // cuánto mechón hay en este punto a esta altura
      vec2 celda = vMapUv * ${MECHONES}.0;
      for (int i = -1; i <= 1; i++) for (int k = -1; k <= 1; k++) {
        vec2 c = floor(celda) + vec2(i, k);
        vec3 r = azar(c);
        float largo = (0.45 + 0.55 * r.z) * mix(0.42, 1.0, blanco);
        queda = max(queda, 0.75 * sqrt(max(1.0 - vCapa / largo, 0.0)) - distance(celda, c + r.xy));
      }
      diffuseColor.a = smoothstep(0.0, max(fwidth(queda), 0.06), queda);
      if (diffuseColor.a < 0.05) discard;
      diffuseColor.rgb *= mix(0.62, 1.12, vCapa);`);
  };
  const capas = new THREE.InstancedMesh(malla.geometry, mat, CAPAS), i = new THREE.Matrix4();
  for (let k = 0; k < CAPAS; k++) capas.setMatrixAt(k, i);
  capas.receiveShadow = true;
  return capas;
}

// Mete dentro del gorro el pelo que queda por encima de la boca
function aplastar(pelo, cabeza, boca) {
  const pos = pelo.geometry.attributes.position, sk = pelo.skeleton, i = sk.bones.indexOf(cabeza);
  // Todo el pelo va con la cabeza: de su geometría al mundo, y de ahí a la boca del gorro
  const m = new THREE.Matrix4().multiplyMatrices(pelo.matrixWorld, pelo.bindMatrixInverse).multiply(cabeza.matrixWorld).multiply(sk.boneInverses[i]).multiply(pelo.bindMatrix);
  m.premultiply(boca.clone().invert());
  const vuelta = m.clone().invert(), v = new THREE.Vector3();
  for (let k = 0; k < pos.count; k++) {
    v.fromBufferAttribute(pos, k).applyMatrix4(m);
    const dentro = THREE.MathUtils.smoothstep(v.y, -BORDE, 0.004), alto = Math.max(v.y, 0);
    const r = Math.hypot(v.x / HUECO.x, alto / HUECO.y, v.z / HUECO.z);
    if (!dentro || r <= 1) continue;
    const f = 1 + (1 / r - 1) * dentro;
    v.x *= f; v.z *= f;
    if (v.y > 0) v.y *= f;
    v.applyMatrix4(vuelta);
    pos.setXYZ(k, v.x, v.y, v.z);
  }
  pos.needsUpdate = true;
}
