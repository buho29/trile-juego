// El dinero sobre la mesa: tus fichas, las de Remy y lo que te juegas. Aquí solo se mueven; cuánto se gana y se pierde está en main.js.
// Remy cobra y paga con la mano derecha: pone los dedos encima del montón y lo arrastra.
import * as THREE from 'three';
import { mergeGeometries } from './lib/utils/BufferGeometryUtils.js';
import { FPS } from './enlaces.js';

const MESA = -0.3413, RADIO = 0.0195, ALTO = 0.0036, CANTO = 0.0005;       // metros
const V = (...a) => new THREE.Vector3(...a), RAD = Math.PI / 180;
const { lerp } = THREE.MathUtils;
const suave = x => { x = Math.min(Math.max(x, 0), 1); return x * x * x * (10 - 15 * x + 6 * x * x); };
// Valor de cada ficha, color y adorno. Van de menos a más
export const VALORES = [
  { vale: 5, fondo: '#efe6d2', adorno: '#2c6a72', letra: '#1b3d42' },
  { vale: 25, fondo: '#c21f2b', adorno: '#f4ecda', letra: '#f4ecda' },
  { vale: 100, fondo: '#1d5a61', adorno: '#f4ecda', letra: '#f4ecda' },
  { vale: 500, fondo: '#1a1a1e', adorno: '#d9a54a', letra: '#f0c46c' },
  { vale: 1000, fondo: '#d39a35', adorno: '#2b1a08', letra: '#2b1a08' },
  { vale: 5000, fondo: '#5b2a7a', adorno: '#f0c46c', letra: '#f7e3b0' },
];
const TIPOS = VALORES.length, MAXIMO = 220;

// Dónde está cada montón: el tuyo, el de Remy y el aro de la apuesta. Lejos de por donde pasan las copas y los vasos
export const SITIO = { mio: V(0.500, MESA, -0.600), remy: V(0.505, MESA, -0.300), apuesta: V(0.300, MESA, -0.605) };
const PAGO = V(0.047, 0, -0.004);               // lo que paga Remy se queda al lado de lo tuyo
const BORDE = SITIO.remy.clone().add(V(-0.052, 0, -0.030));      // y él lo saca, y lo deja, al lado de lo suyo

// En cuántas fichas se reparte una cantidad: las menos posibles, y luego cambia las grandes hasta que haya bastantes para hacer bulto
export function repartir(cantidad, pocas = 6, muchas = 14) {
  const n = VALORES.map(() => 0);
  let queda = Math.round(cantidad / 5) * 5;
  for (let i = TIPOS - 1; i >= 0; i--) { n[i] = Math.floor(queda / VALORES[i].vale); queda -= n[i] * VALORES[i].vale; }
  const cuantas = () => n.reduce((s, x) => s + x, 0);
  for (let i = TIPOS - 1; i > 0; i--) while (n[i] && cuantas() < pocas && cuantas() + VALORES[i].vale / VALORES[i - 1].vale <= muchas + 1) { n[i]--; n[i - 1] += VALORES[i].vale / VALORES[i - 1].vale; }
  return n.flatMap((c, i) => Array(Math.min(c, 60)).fill(i)).reverse();      // las de más valor, debajo
}

// Dibujo de todas las fichas en una sola imagen: una fila por valor, con la cara a la izquierda y el canto a la derecha
function dibujar() {
  const L = 256, c = Object.assign(document.createElement('canvas'), { width: L * 4, height: L * TIPOS }), g = c.getContext('2d');
  for (const [i, { vale, fondo, adorno, letra }] of VALORES.entries()) {
    g.save();
    g.translate(0, L * (TIPOS - 1 - i));
    g.beginPath(); g.rect(0, 0, L * 4, L); g.clip();
    g.fillStyle = fondo; g.fillRect(0, 0, L * 4, L);
    g.translate(L / 2, L / 2);
    const R = L / 2;
    for (let k = 0; k < 8; k++) {                 // marcas del borde, a juego con las del canto
      g.save(); g.rotate(k * Math.PI / 4); g.fillStyle = adorno;
      g.beginPath(); g.arc(0, 0, R * 1.05, -0.17, 0.17); g.arc(0, 0, R * 0.80, 0.17, -0.17, true); g.fill();
      g.restore();
    }
    g.strokeStyle = adorno; g.lineWidth = 3; g.beginPath(); g.arc(0, 0, R * 0.75, 0, 7); g.stroke();
    g.setLineDash([5, 9]); g.lineWidth = 5; g.beginPath(); g.arc(0, 0, R * 0.68, 0, 7); g.stroke(); g.setLineDash([]);
    g.fillStyle = letra; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `700 ${vale < 100 ? 118 : vale < 1000 ? 92 : 70}px Cuprum, "Arial Narrow", sans-serif`;
    g.fillText(vale, 0, 6);
    g.translate(L / 2, -L / 2);
    g.fillStyle = adorno;
    for (let k = 0; k < 8; k++) g.fillRect((k / 8 - 0.027) * L * 3, 0, 0.054 * L * 3, L);
    g.fillRect(L * 3 * 0.973, 0, L, L);
    g.restore();
  }
  return Object.assign(new THREE.CanvasTexture(c), { colorSpace: THREE.SRGBColorSpace, anisotropy: 8 });
}

// Una ficha con el borde matado. En la imagen, x de 0 a 0,25 es la cara y de 0,25 a 1 el canto
function forma() {
  const N = 36, cara = s => {
    const t = new THREE.CircleGeometry(RADIO - CANTO, N).rotateX(-s * Math.PI / 2).translate(0, s > 0 ? ALTO : 0, 0), uv = t.attributes.uv;
    for (let i = 0; i < uv.count; i++) uv.setX(i, uv.getX(i) * 0.25);
    return t;
  };
  const aro = (r0, r1, y0, y1) => {
    const t = new THREE.CylinderGeometry(r1, r0, y1 - y0, N, 1, true).translate(0, (y0 + y1) / 2, 0), uv = t.attributes.uv;
    for (let i = 0; i < uv.count; i++) uv.setXY(i, 0.25 + 0.75 * uv.getX(i), 0.5);
    return t;
  };
  return mergeGeometries([cara(1), cara(-1), aro(RADIO, RADIO, CANTO, ALTO - CANTO), aro(RADIO, RADIO - CANTO, ALTO - CANTO, ALTO), aro(RADIO - CANTO, RADIO, 0, CANTO)]);
}

const azar = (a, b) => a + (b - a) * Math.random();
// Huecos de un montón, del más céntrico al más apartado
const HUECOS = [[0, 0], [1, 0.1], [0.45, 0.92], [-0.6, 0.85], [-1, -0.1], [1.5, 1], [0.1, 1.85], [-1.6, 0.9]].map(([x, z]) => V(x * 0.0425, 0, z * 0.0425));

export class Fichas {
  constructor(escena, trile, sonido) {
    this.trile = trile;
    this.sonido = sonido;
    this.lista = [];                               // todas las fichas: { tipo, p, giro, ladeo, monton, vuelo }
    this.cantidad = { mio: 0, remy: 0, apuesta: 0 };
    this.arrastre = null;                          // el montón que lleva Remy bajo los dedos
    this.hechos = {};
    const geo = forma(), mapa = dibujar();
    this.tipos = new THREE.InstancedBufferAttribute(new Float32Array(MAXIMO), 1);
    geo.setAttribute('tipo', this.tipos);
    const material = new THREE.MeshPhysicalMaterial({ map: mapa, roughness: 0.42, clearcoat: 0.35, clearcoatRoughness: 0.4 });
    material.onBeforeCompile = s => {
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float tipo;').replace('#include <uv_vertex>', `#include <uv_vertex>\nvMapUv.y = (vMapUv.y + tipo) / ${TIPOS}.;`);
    };
    this.malla = new THREE.InstancedMesh(geo, material, MAXIMO);
    this.malla.castShadow = this.malla.receiveShadow = true;
    this.malla.frustumCulled = false;
    this.malla.count = 0;
    escena.add(this.malla);
    this.aro(escena);
  }

  // El sitio de la apuesta, impreso en el tapete como lo demás
  aro(escena) {
    const L = 512, c = Object.assign(document.createElement('canvas'), { width: L, height: L }), g = c.getContext('2d');
    g.translate(L / 2, L / 2); g.strokeStyle = g.fillStyle = '#fff';
    g.lineWidth = 9; g.beginPath(); g.arc(0, 0, L * 0.40, 0, 7); g.stroke();
    g.lineWidth = 4; g.beginPath(); g.arc(0, 0, L * 0.435, 0, 7); g.stroke();
    g.font = '700 58px Cuprum, "Arial Narrow", sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
    for (const [i, l] of [...'TU APUESTA'].entries()) { g.save(); g.rotate((i - 4.5) * 0.232); g.fillText(l, 0, -L * 0.315); g.restore(); }
    const tinta = new THREE.MeshStandardMaterial({ color: '#d9c79a', roughness: 0.95, transparent: true, opacity: 0.55, alphaMap: new THREE.CanvasTexture(c), polygonOffset: true, polygonOffsetFactor: -2 });
    tinta.alphaMap.anisotropy = 8;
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
    const [pocas, muchas] = { mio: [12, 34], remy: [30, 46], apuesta: [4, 12] }[monton];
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

  // ---------- Remy arrastra un montón con los dedos ----------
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
    this.poner('remy', banca);
  }

  // Pone lo que has ganado al lado de lo que te jugabas
  async pagar(gana) {
    const POR = 12;
    this.poner('remy', this.cantidad.remy - gana);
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
  asentar({ mio, remy }) {
    this.quitar();
    if (mio) this.poner('mio', mio);
    if (remy) this.poner('remy', remy);
  }

  quitar() {
    this.arrastre = null;
    this.lista = [];
    this.cantidad = { mio: 0, remy: 0, apuesta: 0 };
  }

  update(dt) {
    const v = this.arrastre;
    if (v) {
      const f = v.accion.time * FPS, i = Math.min(Math.floor(f), v.puntos.length - 2), p = v.puntos[i].clone().lerp(v.puntos[i + 1], Math.min(f - i, 1));
      for (const [ficha, d] of v.fichas) ficha.p.copy(p).add(d);
      if (f > v.coge && !v.suena) { v.suena = true; this.sonido?.arrastra?.((v.suelta - v.coge) / FPS / v.accion.timeScale); }
    }
    const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), UNO = V(1, 1, 1), k = 1 - Math.exp(-16 * dt);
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
      this.malla.setMatrixAt(i, M.compose(f.p, Q.setFromEuler(E.set(f.ladeo, f.giro, f.ladeo * 0.7)), UNO));
      this.tipos.setX(i, f.tipo);
    }
    this.malla.instanceMatrix.needsUpdate = this.tipos.needsUpdate = true;
  }
}
