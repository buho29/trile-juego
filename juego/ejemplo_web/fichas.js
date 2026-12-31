// El dinero sobre la mesa: tus doblones, los de Barbabola y lo que te juegas (cómo es cada moneda, en doblones.js). Aquí solo se mueven; cuánto se gana y se pierde está en main.js.
// Barbabola cobra y paga con la mano derecha: pone los dedos encima del montón y lo arrastra.
import * as THREE from 'three';
import { FPS } from './enlaces.js';
import { TALLAS, formaMoneda, metalMoneda } from './doblones.js';

const MESA = -0.3413, RADIO = 0.0195, ALTO = 0.0036;       // metros
const V = (...a) => new THREE.Vector3(...a), RAD = Math.PI / 180;
const { lerp } = THREE.MathUtils;
const suave = x => { x = Math.min(Math.max(x, 0), 1); return x * x * x * (10 - 15 * x + 6 * x * x); };
// Lo que vale cada moneda, de menos a más. El dibujo de cada una está en doblones.js
export const VALORES = [5, 25, 100, 500, 1000, 5000].map(vale => ({ vale }));
const TIPOS = VALORES.length, MAXIMO = 220;

// Dónde está cada montón: el tuyo, el de Barbabola y el aro de la apuesta. Lejos de por donde pasan las copas y los vasos
export const SITIO = { mio: V(0.500, MESA, -0.600), suyo: V(0.505, MESA, -0.300), apuesta: V(0.300, MESA, -0.605) };
const PAGO = V(0.047, 0, -0.004);               // lo que paga Barbabola se queda al lado de lo tuyo
const BORDE = SITIO.suyo.clone().add(V(-0.052, 0, -0.030));      // y él lo saca, y lo deja, al lado de lo suyo

// En cuántas fichas se reparte una cantidad: las menos posibles, y luego cambia las grandes hasta que haya bastantes para hacer bulto
export function repartir(cantidad, pocas = 6, muchas = 14) {
  const n = VALORES.map(() => 0);
  let queda = Math.round(cantidad / 5) * 5;
  for (let i = TIPOS - 1; i >= 0; i--) { n[i] = Math.floor(queda / VALORES[i].vale); queda -= n[i] * VALORES[i].vale; }
  const cuantas = () => n.reduce((s, x) => s + x, 0);
  for (let i = TIPOS - 1; i > 0; i--) while (n[i] && cuantas() < pocas && cuantas() + VALORES[i].vale / VALORES[i - 1].vale <= muchas + 1) { n[i]--; n[i - 1] += VALORES[i].vale / VALORES[i - 1].vale; }
  return n.flatMap((c, i) => Array(Math.min(c, 60)).fill(i)).reverse();      // las de más valor, debajo
}

const azar = (a, b) => a + (b - a) * Math.random();
// Huecos de un montón, del más céntrico al más apartado
const HUECOS = [[0, 0], [1, 0.1], [0.45, 0.92], [-0.6, 0.85], [-1, -0.1], [1.5, 1], [0.1, 1.85], [-1.6, 0.9]].map(([x, z]) => V(x * 0.0425, 0, z * 0.0425));

export class Fichas {
  constructor(escena, trile, sonido) {
    this.trile = trile;
    this.sonido = sonido;
    this.lista = [];                               // todas las fichas: { tipo, p, giro, ladeo, monton, vuelo }
    this.cantidad = { mio: 0, suyo: 0, apuesta: 0 };
    this.arrastre = null;                          // el montón que lleva Barbabola bajo los dedos
    this.hechos = {};
    const geo = formaMoneda(RADIO, ALTO), material = metalMoneda();
    this.tipos = new THREE.InstancedBufferAttribute(new Float32Array(MAXIMO), 1);
    geo.setAttribute('tipo', this.tipos);
    const fila = [['MAP', 'vMapUv'], ['NORMALMAP', 'vNormalMapUv'], ['EMISSIVEMAP', 'vEmissiveMapUv']].map(([usa, uv]) => `#ifdef USE_${usa}\n${uv}.y = (${uv}.y + tipo) / ${TIPOS}.;\n#endif`).join('\n');      // cada una, con la suya de la imagen
    material.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float tipo;').replace('#include <uv_vertex>', `#include <uv_vertex>\n${fila}`); };
    this.malla = new THREE.InstancedMesh(geo, material, MAXIMO);
    this.malla.castShadow = this.malla.receiveShadow = true;
    this.malla.frustumCulled = false;
    this.malla.count = 0;
    escena.add(this.malla);
    this.aro(escena);
  }

  // El sitio de la apuesta, pintado en la mesa
  aro(escena) {
    const L = 512, c = Object.assign(document.createElement('canvas'), { width: L, height: L }), g = c.getContext('2d'), letra = '400 60px Lilita';
    g.translate(L / 2, L / 2); g.strokeStyle = g.fillStyle = '#fff';
    g.lineWidth = 9; g.beginPath(); g.arc(0, 0, L * 0.40, 0, 7); g.stroke();
    g.lineWidth = 4; g.beginPath(); g.arc(0, 0, L * 0.435, 0, 7); g.stroke();
    g.textAlign = 'center'; g.textBaseline = 'middle';
    const escribir = () => { g.font = letra + ', "Arial Narrow", sans-serif'; for (const [i, l] of [...'TU APUESTA'].entries()) { g.save(); g.rotate((i - 4.5) * 0.232); g.fillText(l, 0, -L * 0.315); g.restore(); } };
    const tinta = new THREE.MeshStandardMaterial({ color: '#d9c79a', roughness: 0.95, transparent: true, opacity: 0.55, alphaMap: new THREE.CanvasTexture(c), polygonOffset: true, polygonOffsetFactor: -2 });
    tinta.alphaMap.anisotropy = 8;
    document.fonts.load(letra, 'TU APUESTA').catch(() => { /* con otra letra */ }).then(() => { escribir(); tinta.alphaMap.needsUpdate = true; });      // cuando haya llegado la letra
    this.dibujo = new THREE.Mesh(new THREE.PlaneGeometry(0.108, 0.108).rotateX(-Math.PI / 2).rotateY(Math.PI), tinta);
    this.dibujo.position.copy(SITIO.apuesta).setY(MESA + 0.0005);
    this.dibujo.receiveShadow = true;
    escena.add(this.dibujo);
  }

  // Dónde va cada ficha de un montón: pilas de hasta diez, las de más valor debajo
  colocar(monton, tipos) {
    const centro = SITIO[monton], suyo = this.lista.filter(f => f.monton === monton && !f.vuelo), libres = [...suyo], por = monton === 'apuesta' ? 12 : 10;
    const fichas = tipos.map((tipo, i) => {
      const k = libres.findIndex(f => f.tipo === tipo), f = k >= 0 ? libres.splice(k, 1)[0] : { tipo, monton, giro: azar(0, 7), p: null, ladeo: 0 };
      const pila = Math.floor(i / por), h = HUECOS[pila % HUECOS.length];
      f.a = centro.clone().add(h).add(V(azar(-1, 1) * 0.0007, (i % por) * ALTO, azar(-1, 1) * 0.0007));
      if (!f.p) f.p = f.a.clone();
      return f;
    });
    this.lista = this.lista.filter(f => !libres.includes(f) && !fichas.includes(f)).concat(fichas);
    return fichas;
  }

  // Pone una cantidad en un montón, sin más
  poner(monton, cantidad) {
    this.cantidad[monton] = cantidad;
    const [pocas, muchas] = { mio: [12, 34], suyo: [30, 46], apuesta: [4, 12] }[monton];
    return this.colocar(monton, cantidad > 0 ? repartir(cantidad, pocas, muchas) : []);
  }

  // Pasa una cantidad de un montón a otro: las fichas saltan de una en una
  async pasar(de, a, cantidad, { tarda = 0.36, cada = 0.045 } = {}) {
    const sale = SITIO[de], alto = Math.min(this.lista.filter(f => f.monton === de && !f.vuelo).length, 10) * ALTO;
    this.poner(de, this.cantidad[de] - cantidad);
    const antes = this.cantidad[a], ya = new Set(this.lista.filter(f => f.monton === a)), nuevas = this.poner(a, antes + cantidad).filter(f => !ya.has(f));
    const vuelan = nuevas.length ? nuevas : this.lista.filter(f => f.monton === a).slice(-3);
    await Promise.all(vuelan.map((f, i) => new Promise(ok => {
      const p = sale.clone().add(V(azar(-0.02, 0.02), alto, azar(-0.02, 0.02)));
      f.p.copy(p);
      f.vuelo = { t: -i * cada, tarda, de: p, sube: azar(0.045, 0.075), gira: azar(-5, 5), cae: azar(-0.5, 0.5), ok };
    })));
  }

  // ---------- Barbabola arrastra un montón con los dedos ----------
  // La mano va en la postura de reposo, con las yemas encima de las fichas. El clip se hace una vez para cada camino y cada altura
  gesto(de, a, alto) {
    const clave = [de, a].flatMap(p => [p.x, p.z]).map(x => x.toFixed(3)).join() + ',' + alto;
    if (this.hechos[clave]) return this.hechos[clave];
    const e = this.trile.enlaces, quieta = e.postura('reposo', 0), m0 = e.brazo(quieta, 'Right').Hand, s = e.raiz.s.x;
    // de la muñeca a las yemas, en la mesa
    const yema = dedo => {
      const p = m0.p.clone(), q = m0.q.clone();
      for (let j = 1; j <= 4; j++) { const h = `RightHand${dedo}${j}`; p.add(e.hueso[h].position.clone().multiplyScalar(s).applyQuaternion(q)); q.multiply(quieta[h]); }
      return p;
    };
    const punta = yema('Middle').add(yema('Index')).multiplyScalar(0.5).sub(m0.p);
    const gira = p => new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), lerp(0.02, -0.42, suave((p.z + 0.60) / 0.32)));       // cuanto más cerca del cuerpo, más hacia fuera
    const muneca = p => p.clone().setY(MESA + alto + 0.004).sub(punta.clone().applyQuaternion(gira(p)));
    const VA = 13, BAJA = 17, LLEVA = 17 + Math.round(9 + 34 * de.distanceTo(a)), FIN = LLEVA + 18, medio = de.clone().lerp(a, 0.5).add(V(0.035, 0, 0));
    const camino = f => { const u = suave((f - BAJA) / (LLEVA - BAJA)); return de.clone().multiplyScalar((1 - u) ** 2).addScaledVector(medio, 2 * u * (1 - u)).addScaledVector(a, u * u); };
    const poses = [], puntos = [];
    for (let f = 0; f <= FIN; f++) {
      const o = e.postura('reposo', 0), p = camino(f), ida = suave(f / VA), vuelve = suave((f - LLEVA - 2) / (FIN - LLEVA - 2)), sobre = 0.045 * (1 - suave((f - VA + 3) / (BAJA - VA + 3)));
      const arriba = muneca(p).add(V(0, sobre, 0)), giro = gira(p).multiply(m0.q);
      const w = f <= VA ? m0.p.clone().lerp(arriba, ida).add(V(0, 0.05 * Math.sin(Math.PI * ida), 0)) : f <= LLEVA ? arriba : muneca(a).lerp(m0.p, vuelve).add(V(0, 0.045 * Math.sin(Math.PI * Math.min(vuelve * 1.15, 1)), 0));
      e.colocar(o, 'Right', w, m0.q.clone().slerp(giro, f <= LLEVA ? ida : 1 - vuelve));
      const abre = 0.35 * suave(f / 8) * (1 - suave((f - FIN + 14) / 12));                    // los dedos se estiran un poco para apoyarse
      for (const h in o) if (h.startsWith('RightHand') && h !== 'RightHand' && !h.includes('Thumb')) o[h].slerp(e.abierta.Right[h], abre * 0.5);
      poses.push(o);
      puntos.push(p);
    }
    return this.hechos[clave] = { clip: e.hacerClip('arrastra ' + clave, poses), puntos, coge: BAJA, suelta: LLEVA };
  }

  // Arrastra unas fichas de un sitio a otro. Hay que estar en reposo, con las manos abiertas
  async arrastrar(fichas, de, a, velocidad = 1.75) {
    const alto = Math.ceil(Math.min(fichas.length, 12) / 2) * 2 * ALTO, { clip, puntos, coge, suelta } = this.gesto(de, a, alto);
    const fin = this.trile.tocar(clip, velocidad), accion = this.trile.actual;
    this.arrastre = { accion, puntos, coge, suelta, fichas: fichas.map(f => [f, f.p.clone().sub(de)]), suena: false };
    await fin;
    this.arrastre = null;
    await this.trile.reposo();
  }

  // Se lleva lo que te jugabas. banca: lo que le queda después
  async cobrar(banca) {
    const suyas = this.lista.filter(f => f.monton === 'apuesta');
    await this.arrastrar(suyas, SITIO.apuesta, BORDE);
    this.cantidad.apuesta = 0;
    this.lista = this.lista.filter(f => !suyas.includes(f));
    this.poner('suyo', banca);
  }

  // Pone lo que has ganado al lado de lo que te jugabas
  async pagar(gana) {
    const POR = 12;
    this.poner('suyo', this.cantidad.suyo - gana);
    const nuevas = repartir(gana, 4, 12).slice(0, POR * 2).map((tipo, i) => ({ tipo, monton: 'pago', giro: azar(0, 7), ladeo: 0, p: BORDE.clone().add(V(azar(-1, 1) * 0.0007 - (i >= POR ? 0.041 : 0), (i % POR) * ALTO, azar(-1, 1) * 0.0007)) }));
    this.lista.push(...nuevas);
    await this.arrastrar(nuevas, BORDE, SITIO.apuesta.clone().add(PAGO));
  }

  // Y te lo llevas todo. dinero: lo que tienes entonces
  async recoger(dinero) {
    const vuelan = this.lista.filter(f => f.monton === 'apuesta' || f.monton === 'pago');
    this.cantidad.apuesta = 0;
    await Promise.all(vuelan.map((f, i) => new Promise(ok => {
      f.monton = 'aire';
      f.a = SITIO.mio.clone().add(HUECOS[i % 3]).setY(MESA + 0.03);
      f.vuelo = { t: -i * 0.03, tarda: 0.34, de: f.p.clone(), sube: azar(0.05, 0.08), gira: azar(-5, 5), cae: azar(-0.5, 0.5), ok };
    })));
    this.lista = this.lista.filter(f => !vuelan.includes(f));
    this.poner('mio', dinero);
  }

  // Deja los montones como tienen que estar, haya lo que haya a medias
  asentar({ mio, suyo }) {
    this.quitar();
    if (mio) this.poner('mio', mio);
    if (suyo) this.poner('suyo', suyo);
  }

  quitar() {
    this.arrastre = null;
    this.lista = [];
    this.cantidad = { mio: 0, suyo: 0, apuesta: 0 };
  }

  update(dt) {
    const v = this.arrastre;
    if (v) {
      const f = v.accion.time * FPS, i = Math.min(Math.floor(f), v.puntos.length - 2), p = v.puntos[i].clone().lerp(v.puntos[i + 1], Math.min(f - i, 1));
      for (const [ficha, d] of v.fichas) ficha.p.copy(p).add(d);
      if (f > v.coge && !v.suena) { v.suena = true; this.sonido?.arrastra?.((v.suelta - v.coge) / FPS / v.accion.timeScale); }
    }
    const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), T = V(1, 1, 1), k = 1 - Math.exp(-16 * dt);
    this.malla.count = Math.min(this.lista.length, MAXIMO);
    for (const [i, f] of this.lista.entries()) {
      if (i >= MAXIMO) break;
      const u = f.vuelo;
      if (u) {
        u.t += dt;
        const x = Math.min(Math.max(u.t / u.tarda, 0), 1);
        f.p.lerpVectors(u.de, f.a, x);
        f.p.y += u.sube * 4 * x * (1 - x);
        f.ladeo = u.cae * Math.sin(Math.PI * x);
        if (x < 1) f.giro += u.gira * dt;
        else { f.vuelo = null; f.ladeo = 0; this.sonido?.ficha?.(); u.ok(); }
      } else if (f.a && !(v && v.fichas.some(([g]) => g === f))) f.p.lerp(f.a, k);
      T.set(TALLAS[f.tipo], 1, TALLAS[f.tipo]);
      this.malla.setMatrixAt(i, M.compose(f.p, Q.setFromEuler(E.set(f.ladeo, f.giro, f.ladeo * 0.7)), T));
      this.tipos.setX(i, f.tipo);
    }
    this.malla.instanceMatrix.needsUpdate = this.tipos.needsUpdate = true;
  }
}
