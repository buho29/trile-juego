// Las copas a las que invita Remy: cómo son, cómo te las sirve y cómo te las bebes. Las reglas están en main.js y lo que le hacen a la vista, en efectos.js.
import * as THREE from 'three';
import { FPS } from './enlaces.js';

const MESA = -0.3413, RAD = Math.PI / 180;
const V = (...a) => new THREE.Vector3(...a);
const { lerp } = THREE.MathUtils;
const suave = x => { x = Math.min(Math.max(x, 0), 1); return x * x * x * (10 - 15 * x + 6 * x * x); };

// Cada una se llama como su efecto. fuera y dentro: perfil del cristal, [radio, altura] en metros de abajo arriba. Entre 2 y 6 cm de
// altura mide de radio unos 3,4 cm, como los vasos: así Remy la coge con la misma postura de la mano.
export const COPAS = {
  cerveza: { nombre: 'una cerveza', lleno: 0.108, espuma: 0.022, liquido: ['#c26a08', '#f0a52a'], brilla: 0.34,
    fuera: [[0, 0], [0.029, 0], [0.0305, 0.002], [0.0325, 0.030], [0.0345, 0.062], [0.0375, 0.100], [0.0390, 0.136]],
    dentro: [[0.0280, 0.010], [0.0305, 0.030], [0.0325, 0.062], [0.0355, 0.100], [0.0372, 0.136]] },
  chupitos: { nombre: 'un chupito', lleno: 0.056, espuma: 0, liquido: ['#b9791c', '#e2ab45'], brilla: 0.30,
    fuera: [[0, 0], [0.0305, 0], [0.0320, 0.002], [0.0335, 0.020], [0.0350, 0.045], [0.0365, 0.070]],
    dentro: [[0.0270, 0.019], [0.0300, 0.022], [0.0325, 0.045], [0.0347, 0.070]] },
  absenta: { nombre: 'una absenta', lleno: 0.082, espuma: 0, liquido: ['#4f8f12', '#b9d877'], brilla: 0.38,
    fuera: [[0, 0], [0.0330, 0], [0.0335, 0.002], [0.0120, 0.006], [0.0075, 0.010], [0.0090, 0.015], [0.0260, 0.022], [0.0335, 0.036], [0.0355, 0.055], [0.0355, 0.080], [0.0375, 0.118]],
    dentro: [[0.0060, 0.0185], [0.0240, 0.0245], [0.0315, 0.037], [0.0335, 0.055], [0.0335, 0.080], [0.0357, 0.118]] },
};

// El recorrido por la mesa: entra desde el fondo, llega a la mano derecha de Remy, él la empuja (hasta SUELTA) y se para delante del jugador
const ENTRA = V(-1.25, MESA, -0.60), MANO = V(0.27, MESA, -0.515), EMPUJA = V(0.20, MESA, -0.54), DELANTE = V(0, MESA, -0.60), SALE = V(-1.25, MESA, -0.68);
const LLEGA = 26, PARA = 36, SUELTA = 42, FIN = 68;        // fotogramas del gesto
const RITMO = 1.15;                                        // velocidad del gesto
const vacia = i => V(-0.47 - 0.09 * (i % 5) - 0.012 * (i % 2), MESA, -0.42 - 0.09 * Math.floor(i / 5) + 0.014 * (i % 3));      // donde van quedando las que te bebes
const BOCA = V(0, -0.022, -0.085);                         // respecto a la cámara

// Lo que hay dentro del cristal entre dos planos inclinados: el líquido, o la espuma que lleva encima. x es hacia quien bebe
class Relleno extends THREE.Mesh {
  constructor(perfil, material, [abajo, arriba]) {
    const N = 44, M = 12, geo = new THREE.BufferGeometry(), indices = [];
    const n = N * M + 2 * (N + 1);                         // la pared, y las dos tapas (borde y centro)
    for (const a of ['position', 'color']) geo.setAttribute(a, new THREE.BufferAttribute(new Float32Array(n * 3), 3));
    for (let i = 0; i < N; i++) {
      const s = (i + 1) % N;
      for (let j = 0; j < M - 1; j++) { const a = j * N + i, b = j * N + s; indices.push(a, a + N, b, b, a + N, b + N); }
      const t = N * M, b = t + N + 1;
      indices.push(t + i, t + N, t + s, b + i, b + s, b + N);
    }
    geo.setIndex(indices);
    super(geo, material);
    Object.assign(this, { perfil, N, M, abajo: new THREE.Color(abajo), arriba: new THREE.Color(arriba), frustumCulled: false, castShadow: true });
  }

  radio(y) {
    const p = this.perfil;
    let i = 1;
    while (i < p.length - 1 && y > p[i][1]) i++;
    const [[r0, y0], [r1, y1]] = [p[i - 1], p[i]];
    return lerp(r0, r1, Math.min(Math.max((y - y0) / (y1 - y0), 0), 1));
  }

  // Altura de la pared en la que la corta el plano y = h + x * t, en la dirección de coseno c
  corte(h, t, c) {
    let a = this.perfil[0][1], b = this.perfil.at(-1)[1];
    const g = y => y - h - this.radio(y) * c * t;
    if (g(a) >= 0) return a;
    if (g(b) <= 0) return b;
    for (let i = 0; i < 16; i++) { const m = (a + b) / 2; if (g(m) < 0) a = m; else b = m; }
    return (a + b) / 2;
  }

  // Entre las alturas h0 (null: desde el fondo) y h1, medidas en el eje, con el líquido inclinado t
  poner(h0, h1, t) {
    const y0 = this.perfil[0][1], r0 = this.radio(y0), { N, M } = this, p = this.geometry.attributes.position, col = this.geometry.attributes.color;
    this.visible = h1 - (h0 ?? y0 - 1) > 1e-4 && h1 + r0 * t > y0 + 1e-4;
    if (!this.visible) return;
    const c = new THREE.Color(), alto = this.perfil.at(-1)[1];
    // un punto de la pared; si el plano corta el fondo antes de llegar a ella, el punto va a esa línea
    const punto = (h, x, z) => {
      const y = this.corte(h, t, x), r = this.radio(y);
      if (y > y0 + 1e-6 || t < 1e-3) return [r * x, y, r * z, true];
      const cx = Math.min(Math.max(r * x, (y0 - h) / t), r0), cz = Math.sqrt(Math.max(r0 * r0 - cx * cx, 0));
      return [cx, y0, Math.min(Math.max(r * z, -cz), cz)];
    };
    const medio = [[0, 0, 0], [0, 0, 0]], pinta = (k, q) => { p.setXYZ(k, ...q); c.copy(this.abajo).lerp(this.arriba, Math.min((q[1] - y0) / (alto - y0) * 1.25, 1)); col.setXYZ(k, c.r, c.g, c.b); };
    for (let i = 0; i < N; i++) {
      const a = i / N * Math.PI * 2, x = Math.cos(a), z = Math.sin(a), hasta = punto(h1, x, z), de = h0 !== null ? punto(h0, x, z) : hasta[3] ? [r0 * x, y0, r0 * z, true] : hasta;
      for (let j = 0; j < M; j++) {
        const u = (j / (M - 1)) ** 1.8, y = lerp(de[1], hasta[1], u), r = this.radio(y);      // más puntos abajo, donde el cristal se curva
        const q = de[3] && hasta[3] ? [r * x, y, r * z] : [lerp(de[0], hasta[0], u), y, lerp(de[2], hasta[2], u)];
        pinta(j * N + i, q);
      }
      pinta(N * M + i, hasta); pinta(N * M + N + 1 + i, de);
      for (let e = 0; e < 3; e++) { medio[0][e] += hasta[e] / N; medio[1][e] += de[e] / N; }
    }
    pinta(N * M + N, medio[0]); pinta(N * M + 2 * N + 1, medio[1]);
    p.needsUpdate = col.needsUpdate = true;
    this.geometry.computeVertexNormals();
  }
}

// Cristal: casi invisible de frente; se ve en los bordes y donde refleja la luz
const cristal = new THREE.MeshPhysicalMaterial({ color: '#f2f7f4', roughness: 0.04, specularIntensity: 1, ior: 1.52, envMapIntensity: 2.4, transparent: true, opacity: 0.05, depthWrite: false });
cristal.onBeforeCompile = s => {
  s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', `
    float canto = pow(1. - abs(dot(normalize(normal), normalize(vViewPosition))), 2.5);
    diffuseColor.a = clamp(diffuseColor.a + .34 * canto + 1.3 * max(totalSpecular.r, max(totalSpecular.g, totalSpecular.b)), 0., .92);
    #include <opaque_fragment>`);
};

class Copa extends THREE.Group {
  constructor(clave) {
    super();
    const d = this.datos = COPAS[clave], perfil = [...d.fuera, ...[...d.dentro].reverse(), [0, d.dentro[0][1]]].map(([r, y]) => new THREE.Vector2(r, y));
    const geo = new THREE.LatheGeometry(perfil, 56);
    // primero la cara de atrás y luego la de delante, con el líquido en medio
    for (const [side, orden] of [[THREE.BackSide, 1], [THREE.FrontSide, 3]]) {
      const m = new THREE.Mesh(geo, Object.assign(cristal.clone(), { side, onBeforeCompile: cristal.onBeforeCompile }));
      m.renderOrder = orden;
      this.add(m);
    }
    const media = new THREE.Color(d.liquido[0]).lerp(new THREE.Color(d.liquido[1]), 0.5);
    this.bebida = new Relleno(d.dentro.map(([r, y]) => [r - 0.0003, y + 0.0003]), new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.12, side: THREE.DoubleSide, emissive: media, emissiveIntensity: d.brilla }), d.liquido);
    this.add(this.bebida);
    if (d.espuma) {
      this.blanca = new Relleno(d.dentro.map(([r, y]) => [r - 0.0002, y]), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, side: THREE.DoubleSide, emissive: '#fff1d0', emissiveIntensity: 0.10 }), ['#f3dfb0', '#fffaf0']);
      this.add(this.blanca);
    }
    this.h = d.lleno; this.e = d.espuma;
    this.inclinar(0);
  }

  // Inclina la copa hacia quien bebe. Lo que pasa del borde ya se ha bebido
  inclinar(grados) {
    const { fuera, dentro } = this.datos, [r, alto] = dentro.at(-1), t = Math.tan(grados * RAD);
    const cabe = alto - r * t;
    if (this.h + this.e > cabe) { this.h = Math.min(this.h, cabe - this.e * 0.5); this.e = Math.max(Math.min(this.e, cabe - this.h), 0); }
    this.borde = V(fuera.at(-1)[0], fuera.at(-1)[1], 0);
    this.quaternion.setFromEuler(new THREE.Euler(0, Math.PI / 2, -grados * RAD, 'YXZ'));
    this.bebida.poner(null, this.h, t);
    this.blanca?.poner(this.h, this.h + this.e, t);
  }

  // Lo que se queda en el fondo
  apurar() { const y = this.datos.dentro[0][1]; this.h = y + 0.0015; this.e = this.datos.espuma ? 0.003 : 0; }

  tirar() {
    this.removeFromParent();
    this.traverse(o => { if (o.isMesh) { o.geometry.dispose(); o.material.dispose(); } });
  }
}

export class Copas {
  constructor(escena, trile) {
    this.escena = escena;
    this.trile = trile;
    this.copa = null;                                      // la que te está ofreciendo
    this.vacias = [];                                      // las que te has bebido en esta racha
    this.viajes = new Set();
    this.roza = this.lado = 0;                             // a qué velocidad se desliza por la mesa, y por dónde, para el sonido
    this.antes = V();
  }

  update(dt, camara) {
    for (const v of this.viajes) {
      v.t = v.accion ? v.accion.time * FPS : Math.min(v.t + dt / v.segundos, 1);
      v.hacer(v.t);
      if (!v.accion && v.t === 1) { this.viajes.delete(v); v.ok(); }
    }
    const c = this.copa;
    this.roza = 0;
    if (!c) return;
    if (this.oida === c && dt && c.position.y < MESA + 0.002) this.roza = c.position.distanceTo(this.antes) / dt;
    this.oida = c;
    this.antes.copy(c.position);
    this.lado = c.position.clone().project(camara).x;
  }

  viajar(segundos, hacer) { return new Promise(ok => this.viajes.add({ t: 0, segundos, hacer, ok })); }

  // El gesto de Remy y el camino de la copa, un punto por fotograma. Es el mismo para todas
  gesto() {
    if (this.hecho) return this.hecho;
    const e = this.trile.enlaces, quieta = e.postura('reposo', 0), coge = e.postura('cruce_CB', e.tramo.cruce_CB.ini), abierta = e.abierta.Right;
    const m0 = e.brazo(quieta, 'Right').Hand, m1 = e.brazo(coge, 'Right').Hand, agarre = m1.p.clone().sub(e.sitios[2]);
    const atras = V(0.012, 0, 0.004), listo = MANO.clone().add(atras), empuje = EMPUJA.distanceTo(listo), resto = EMPUJA.distanceTo(DELANTE);
    const desliza = (SUELTA - PARA) * resto / empuje;       // sale de la mano con la velocidad que llevaba y se va frenando
    const camino = f => {
      if (f <= LLEGA) return MANO.clone().lerp(ENTRA, (1 - f / LLEGA) ** 2);
      if (f <= PARA) return MANO.clone().lerp(listo, suave((f - LLEGA - 3) / (PARA - LLEGA - 3)));
      if (f <= SUELTA) return listo.clone().lerp(EMPUJA, ((f - PARA) / (SUELTA - PARA)) ** 2);
      return EMPUJA.clone().lerp(DELANTE, 1 - (1 - Math.min((f - SUELTA) / desliza, 1)) ** 2);
    };
    const espera = MANO.clone().add(agarre).add(V(0.034, 0.004, 0.006)), acaba = EMPUJA.clone().add(agarre).add(V(-0.022, 0.012, -0.004));
    const poses = [], puntos = [];
    for (let f = 0; f <= FIN; f++) {
      const o = e.postura('reposo', 0), va = suave(f / 17), vuelve = suave((f - SUELTA - 6) / (FIN - SUELTA - 6)), fuera = va * (1 - vuelve);
      let p;
      if (f <= 17) { p = m0.p.clone().lerp(espera, va); p.y += 0.05 * Math.sin(Math.PI * va); }
      else if (f <= SUELTA) p = espera.clone().lerp(camino(f).add(agarre), f <= LLEGA ? suave((f - 17) / (LLEGA - 17)) * 0.9 : 0.9 + 0.1 * suave((f - LLEGA) / 2));
      else { p = EMPUJA.clone().add(agarre).lerp(acaba, 1 - (1 - Math.min((f - SUELTA) / 8, 1)) ** 2).lerp(m0.p, vuelve); p.y += 0.05 * Math.sin(Math.PI * vuelve); }
      if (f > 17 && f <= LLEGA + 2) p = espera.clone().lerp(MANO.clone().add(agarre), suave((f - 17) / (LLEGA + 2 - 17)));
      for (const h of ['RightArm', 'RightForeArm']) o[h] = quieta[h].clone().slerp(coge[h], fuera);
      const abre = suave((f - 1) / 13), cierra = suave((f - LLEGA + 3) / 6) * (1 - suave((f - SUELTA + 1) / 5)), baja = suave((f - FIN + 17) / 15);
      for (const h in o) if (h.startsWith('RightHand') && h !== 'RightHand') o[h] = quieta[h].clone().slerp(abierta[h], abre).slerp(coge[h], cierra).slerp(quieta[h], baja);
      e.colocar(o, 'Right', p, m0.q.clone().slerp(m1.q, fuera));
      // sigue la copa con la cabeza y acaba mirándote
      const mira = 0.5 * suave(f / 7) * (1 - 1.75 * suave((f - 9) / 18)) * (1 - suave((f - SUELTA) / 14));
      o.Neck?.multiply(new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), -mira * 0.4));
      o.Head?.multiply(new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), -mira * 0.6));
      poses.push(o);
      puntos.push(camino(f));
    }
    return this.hecho = { clip: e.hacerClip('invitar', poses), puntos };
  }

  // Deja hecho lo que tarda (el gesto y los programas del cristal) para que la primera copa no entre a tirones
  async preparar(renderer, camara) {
    this.gesto();
    if (this.lista) return;
    this.lista = true;
    const copa = new Copa('cerveza');
    copa.position.y = -4;                                  // bajo el suelo: se dibuja, pero no se ve
    for (const m of copa.children) m.frustumCulled = false;
    this.escena.add(copa);
    await renderer.compileAsync(this.escena, camara);
    await this.viajar(0.1, () => {});
    copa.tirar();
  }

  // Remy te la sirve (hay que estar en reposo)
  async servir(clave) {
    const { clip, puntos } = this.gesto(), copa = this.copa = new Copa(clave);
    copa.position.copy(puntos[0]);
    this.escena.add(copa);
    const fin = this.trile.tocar(clip, RITMO);
    const viaje = { accion: this.trile.actual, hacer: x => { const i = Math.min(Math.floor(x), puntos.length - 2); copa.position.lerpVectors(puntos[i], puntos[i + 1], Math.min(x - i, 1)); } };
    this.viajes.add(viaje);
    await fin;
    this.viajes.delete(viaje);
    copa.position.copy(DELANTE);
    await this.trile.reposo();
  }

  // Te la llevas a la boca, te la bebes y la dejas a un lado. trago() suena en cada sorbo
  async beber(camara, trago) {
    const copa = this.copa, boca = camara.localToWorld(BOCA.clone()), fin = vacia(this.vacias.length), q = V();
    const enBoca = () => boca.clone().sub(q.copy(copa.borde).applyQuaternion(copa.quaternion));
    await this.viajar(0.75, u => { const s = suave(u); copa.inclinar(28 * suave((u - 0.35) / 0.65)); copa.position.copy(DELANTE).lerp(enBoca(), s); });
    let tragos = 0;
    await this.viajar(1.25, u => {
      if (u > tragos * 0.3 && tragos < 3) { tragos++; trago(); }
      copa.inclinar(28 + 53 * (u + 0.035 * Math.sin(u * 6 * Math.PI)));
      copa.position.copy(enBoca());
    });
    const desde = copa.position.clone();
    let apurada = false;
    await this.viajar(0.8, u => {
      if (u > 0.3 && !apurada) { apurada = true; copa.apurar(); }
      copa.inclinar(81 * (1 - suave(u / 0.75)));
      copa.position.copy(desde).lerp(fin, suave(u));
    });
    copa.inclinar(0);
    this.vacias.push(copa);
    this.copa = null;
  }

  // «No, gracias»: vuelve por donde vino
  async rechazar() {
    const copa = this.copa;
    await this.viajar(0.9, u => copa.position.copy(DELANTE).lerp(SALE, u * u * (1.6 - 0.6 * u)));
    copa.tirar();
    this.copa = null;
  }

  // Se acabó la racha: se lleva las vacías
  recoger() {
    const vacias = this.vacias;
    this.vacias = [];
    for (const [i, c] of vacias.entries()) {
      const de = c.position.clone(), a = de.clone().setX(-1.28);
      this.viajar(0.9 + 0.08 * (vacias.length - i), u => c.position.copy(de).lerp(a, u * u)).then(() => c.tirar());
    }
  }

  // Lo quita todo de golpe
  quitar() {
    this.viajes.clear();
    for (const c of [...this.escena.children]) if (c instanceof Copa) c.tirar();
    this.copa = null;
    this.vacias = [];
  }
}
