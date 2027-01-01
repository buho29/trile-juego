// Lo que te ofrece Barbabola: cómo es cada cosa, cómo te la sirve y cómo te la tomas. Las reglas están en sorpresas.js y lo que le hacen a la vista, en efectos.js.
import * as THREE from 'three';
import { FPS } from './enlaces.js';

const MESA = -0.3413, RAD = Math.PI / 180;
const V = (...a) => new THREE.Vector3(...a);
const { lerp } = THREE.MathUtils;
const suave = x => { x = Math.min(Math.max(x, 0), 1); return x * x * x * (10 - 15 * x + 6 * x * x); };

// Cada una se llama como su efecto. fuera y dentro: perfil del recipiente, [radio, altura] en metros de abajo arriba. Entre 2 y 6 cm de
// altura mide de radio unos 3,4 cm, como los vasos: así Barbabola la coge con la misma postura de la mano.
// boton y brindis: lo que pone en el botón y lo que se lee al aceptar. volcado: grados que se inclina en la boca. lejos: lo que se queda antes de la boca. sorbo y coge: cómo suena, en sonido.js
const CORTO = { fuera: [[0, 0], [0.0300, 0], [0.0315, 0.002], [0.0325, 0.022], [0.0328, 0.050]], dentro: [[0.0275, 0.007], [0.0295, 0.010], [0.0307, 0.024], [0.0310, 0.050]] };
export const COPAS = {
  cerveza: { nombre: 'una cerveza', lleno: 0.108, espuma: 0.022, deEspuma: ['#f3dfb0', '#fffaf0'], liquido: ['#c26a08', '#f0a52a'], brilla: 0.34,
    fuera: [[0, 0], [0.029, 0], [0.0305, 0.002], [0.0325, 0.030], [0.0345, 0.062], [0.0375, 0.100], [0.0390, 0.136]],
    dentro: [[0.0280, 0.010], [0.0305, 0.030], [0.0325, 0.062], [0.0355, 0.100], [0.0372, 0.136]] },
  chupitos: { nombre: 'un chupito', lleno: 0.056, espuma: 0, liquido: ['#b9791c', '#e2ab45'], brilla: 0.30,
    fuera: [[0, 0], [0.0305, 0], [0.0320, 0.002], [0.0335, 0.020], [0.0350, 0.045], [0.0365, 0.070]],
    dentro: [[0.0270, 0.019], [0.0300, 0.022], [0.0325, 0.045], [0.0347, 0.070]] },
  absenta: { nombre: 'una absenta', lleno: 0.082, espuma: 0, liquido: ['#4f8f12', '#b9d877'], brilla: 0.38,
    fuera: [[0, 0], [0.0330, 0], [0.0335, 0.002], [0.0120, 0.006], [0.0075, 0.010], [0.0090, 0.015], [0.0260, 0.022], [0.0335, 0.036], [0.0355, 0.055], [0.0355, 0.080], [0.0375, 0.118]],
    dentro: [[0.0060, 0.0185], [0.0240, 0.0245], [0.0315, 0.037], [0.0335, 0.055], [0.0335, 0.080], [0.0357, 0.118]] },
  cafe: { nombre: 'un café', brindis: '¡De un trago!', loza: true, lleno: 0.0455, espuma: 0.0035, deEspuma: ['#2e1608', '#5c3518'], liquido: ['#120803', '#2a1308'], brilla: 0.05,
    fuera: [[0, 0], [0.0205, 0], [0.0215, 0.003], [0.0235, 0.0045], [0.0290, 0.010], [0.0322, 0.018], [0.0334, 0.028], [0.0328, 0.045], [0.0332, 0.060], [0.0330, 0.0615]],
    dentro: [[0.0150, 0.0065], [0.0255, 0.0110], [0.0295, 0.0190], [0.0307, 0.0290], [0.0302, 0.0450], [0.0315, 0.0615]] },
  setas: { nombre: 'unas setas', boton: 'Comer', brindis: '¡Que aproveche!', trae: 'setas', volcado: 62, lejos: 0.055, sorbo: 'mordisco', ...CORTO },
  somnifero: { nombre: 'un somnífero', boton: 'Tomar', brindis: 'Dulces sueños', trae: 'capsulas', tinte: '#c65a08', volcado: 52, sorbos: 1, sorbo: 'pildora', coge: 'sonajero',
    fuera: [[0, 0], [0.0309, 0], [0.0323, 0.0015], [0.0325, 0.066], [0.0314, 0.0705], [0.0285, 0.0725], [0.0285, 0.0745], [0.0294, 0.0755], [0.0294, 0.0770], [0.0285, 0.0780], [0.0285, 0.0800], [0.0294, 0.0810], [0.0294, 0.0825], [0.0285, 0.0835], [0.0285, 0.0870]],
    dentro: [[0.0294, 0.0025], [0.0308, 0.004], [0.0310, 0.0655], [0.0269, 0.0720], [0.0269, 0.0870]] },
  pastilla: { nombre: 'una pastilla', boton: 'Tomar', brindis: '¡Buen viaje!', trae: 'pastillas', volcado: 48, sorbos: 1, sorbo: 'pildora', coge: 'sonajero', ...CORTO },
};

// El recorrido por la mesa: entra desde el fondo, llega a la mano derecha de Barbabola, él la empuja (hasta SUELTA) y se para delante del jugador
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

// ---------- Lo que no se bebe ----------
export const dibujo = (ancho, alto, pinta) => {
  const c = Object.assign(document.createElement('canvas'), { width: ancho, height: alto });
  pinta(c.getContext('2d'), ancho, alto);
  return Object.assign(new THREE.CanvasTexture(c), { colorSpace: THREE.SRGBColorSpace, anisotropy: 8 });
};
const una = hacer => { let x; return () => x ??= hacer(); };           // los dibujos se hacen la primera vez y se comparten
export const redondo = (g, x, y, rx, ry = rx) => { g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); g.fill(); };
const pieza = (geo, material) => Object.assign(new THREE.Mesh(geo, material), { castShadow: true });

// El sombrero, de arriba abajo por fuera: elipse de radio R y alto H, con el borde metido hacia dentro
const lunares = una(() => dibujo(512, 256, (g, w, h) => {
  const d = g.createLinearGradient(0, h, 0, 0);
  d.addColorStop(0, '#c86cf0'); d.addColorStop(0.45, '#8a35c8'); d.addColorStop(0.85, '#4d1a86'); d.addColorStop(1, '#33105f');
  g.fillStyle = d; g.fillRect(0, 0, w, h);
  g.fillStyle = '#fff1d2';
  for (const [u, v, r] of [[0.08, 0.30, 15], [0.30, 0.36, 18], [0.55, 0.28, 14], [0.80, 0.35, 17], [0.18, 0.60, 15], [0.43, 0.63, 17], [0.66, 0.58, 13], [0.92, 0.62, 16], [0.05, 0.84, 9], [0.31, 0.86, 10], [0.54, 0.83, 9], [0.78, 0.87, 10]])
    for (const x of [u - 1, u, u + 1]) redondo(g, x * w, (1 - v) * h, r / Math.sin(0.15 + v * 1.45), r);       // cerca de la punta se estiran, para que salgan redondos
  redondo(g, 0, h, w, 9);
}));
const laminas = una(() => { const t = dibujo(256, 8, (g, w, h) => { for (let x = 0; x < w; x += 8) { g.fillStyle = '#e7cfae'; g.fillRect(x, 0, 5, h); g.fillStyle = '#8d6a55'; g.fillRect(x + 5, 0, 3, h); } }); return t; });
function seta(R, alto, dobla) {
  const s = new THREE.Group(), H = R * 0.86, curva = new THREE.CatmullRomCurve3([V(0, 0, 0), V(dobla * 0.55, alto * 0.45, 0), V(0, alto, 0)]);
  s.add(pieza(new THREE.TubeGeometry(curva, 14, R * 0.25, 12), new THREE.MeshPhysicalMaterial({ color: '#efe0c4', roughness: 0.6, emissive: '#efe0c4', emissiveIntensity: 0.05 })));
  const pie = pieza(new THREE.SphereGeometry(R * 0.25, 12, 6), s.children[0].material);
  pie.scale.y = 0.6;
  s.add(pie);
  const fuera = [], N = 22;
  for (let i = 0; i <= N; i++) { const a = i / N * 1.78; fuera.push(new THREE.Vector2(Math.max(R * Math.sin(a), 0), H * Math.cos(a) * (a > Math.PI / 2 ? 0.75 : 1))); }
  const arriba = pieza(new THREE.LatheGeometry(fuera.reverse(), 40), new THREE.MeshPhysicalMaterial({ map: lunares(), roughness: 0.34, clearcoat: 0.7, clearcoatRoughness: 0.25, side: THREE.DoubleSide, emissive: '#ffffff', emissiveMap: lunares(), emissiveIntensity: 0.16 }));
  const debajo = pieza(new THREE.LatheGeometry([[R * 0.2, H * 0.22], [R * 0.6, H * 0.10], [R * 0.95, -H * 0.12]].map(p => new THREE.Vector2(...p)), 40), new THREE.MeshStandardMaterial({ map: laminas(), roughness: 0.8, side: THREE.DoubleSide }));
  const sombrero = new THREE.Group();
  sombrero.add(arriba, debajo);
  sombrero.position.y = alto - H * 0.15;
  sombrero.rotation.z = dobla * 9;
  s.add(sombrero);
  return s;
}

const carita = una(() => dibujo(256, 256, (g, w) => {
  g.fillStyle = '#fff'; g.fillRect(0, 0, w, w);
  g.fillStyle = g.strokeStyle = '#8d8d95'; g.lineWidth = 17; g.lineCap = 'round';
  redondo(g, w * 0.36, w * 0.38, 13, 21); redondo(g, w * 0.64, w * 0.38, 13, 21);
  g.beginPath(); g.arc(w / 2, w * 0.50, w * 0.25, 0.35, Math.PI - 0.35); g.stroke();
}));
function gragea(color) {
  const R = 0.0125, A = 0.0038, s = new THREE.Group(), m = { color, roughness: 0.55, emissive: color, emissiveIntensity: 0.13 };
  s.add(pieza(new THREE.LatheGeometry([[0, -A], [R * 0.86, -A], [R, -A * 0.5], [R, A * 0.5], [R * 0.86, A]].map(p => new THREE.Vector2(...p)), 36), new THREE.MeshPhysicalMaterial(m)));
  const cara = pieza(new THREE.CircleGeometry(R * 0.86, 36).rotateX(-Math.PI / 2), new THREE.MeshPhysicalMaterial({ ...m, map: carita() }));
  cara.position.y = A;
  s.add(cara);
  return s;
}
function capsula() {
  const s = new THREE.Group(), R = 0.0050, L = 0.0075;
  for (const [color, lado] of [['#2f6be0', 1], ['#f6f1e4', -1]]) {
    const r = R * (lado > 0 ? 1.05 : 1), p = [[r, 0]];
    for (let i = 0; i <= 8; i++) { const a = i / 8 * Math.PI / 2; p.push([r * Math.cos(a), L + r * Math.sin(a)]); }
    const m = pieza(new THREE.LatheGeometry(p.map(([x, y]) => new THREE.Vector2(Math.max(x, 0), y)), 20), new THREE.MeshPhysicalMaterial({ color, roughness: 0.22, clearcoat: 0.6, emissive: color, emissiveIntensity: 0.22, side: THREE.DoubleSide }));
    if (lado < 0) m.rotation.z = Math.PI;
    s.add(m);
  }
  return s;
}
const etiqueta = una(() => dibujo(640, 160, (g, w, h) => {
  g.fillStyle = '#f3e9d2'; g.fillRect(0, 0, w, h);
  g.fillStyle = '#22305f'; g.fillRect(0, 12, w, h - 24);
  g.fillStyle = '#ffe9a8'; redondo(g, w * 0.36, h / 2, 46);
  g.fillStyle = '#22305f'; redondo(g, w * 0.36 + 24, h / 2 - 12, 42);
  g.fillStyle = '#ffe9a8'; g.textBaseline = 'middle';
  for (const [t, x, y, tam] of [['Z', 0.47, 0.62, 78], ['z', 0.555, 0.50, 66], ['z', 0.615, 0.36, 50]]) { g.font = `700 ${tam}px Cuprum, sans-serif`; g.fillText(t, x * w, y * h); }
}));

// Cada uno mete sus cosas en el recipiente y devuelve las que se come el jugador, en orden
const MONTON = {
  setas(copa) {
    // Hacia 0 a 90 grados van los dedos de Barbabola: ahí, casi rectas. [radio del sombrero, alto, cuánto se dobla, hacia dónde y grados que se tumba]
    return [[0.0170, 0.085, 0.004, 200, 3], [0.0125, 0.055, 0.003, 20, 8], [0.0120, 0.072, -0.003, 75, 8], [0.0135, 0.068, 0.003, 160, 14], [0.0145, 0.058, 0.004, 255, 25], [0.0150, 0.050, -0.003, 310, 27]].map(([R, alto, dobla, hacia, tumba]) => {
      const s = seta(R, alto, dobla), a = hacia * RAD;
      s.position.set(0.008 * Math.cos(a), 0.010, 0.008 * Math.sin(a));
      s.quaternion.setFromAxisAngle(V(Math.sin(a), 0, -Math.cos(a)), tumba * RAD);
      copa.add(s);
      return s;
    }).reverse();
  },
  pastillas(copa) {
    const todas = [['#ff5fa2', 0.016, 0.0125, 30, 5], ['#35c9c0', 0.016, 0.0125, 150, 5], ['#ffc53d', 0.016, 0.0125, 270, 5], ['#ffc53d', 0.017, 0.0225, 90, 16], ['#ff5fa2', 0.017, 0.0225, 210, 16], ['#35c9c0', 0.017, 0.0230, 330, 14], ['#ff5fa2', 0.005, 0.0315, 180, 30]].map(([color, r, y, hacia, tumba]) => {
      const s = gragea(color), a = hacia * RAD;
      s.position.set(r * Math.cos(a), y, r * Math.sin(a));
      s.rotation.set(0, Math.PI / 2, 0);
      s.quaternion.premultiply(new THREE.Quaternion().setFromAxisAngle(V(Math.sin(a), 0, -Math.cos(a)), tumba * RAD));
      copa.add(s);
      return s;
    });
    return todas.slice(-1);
  },
  capsulas(copa) {
    const todas = [];
    for (let i = 0; i < 26; i++) {
      const s = capsula(), piso = Math.floor(i / 6), a = i * 2.4, r = i % 6 ? 0.0185 : 0.004;
      s.position.set(r * Math.cos(a), 0.009 + piso * 0.0125, r * Math.sin(a));
      s.rotation.set(Math.PI / 2 + 0.35 * Math.sin(i * 5.1), i * 1.9, 0.3 * Math.sin(i * 3.3), 'YXZ');
      copa.add(s);
      todas.push(s);
    }
    const papel = pieza(new THREE.CylinderGeometry(0.0328, 0.0328, 0.046, 48, 1, true, Math.PI / 2 - 1.75, 3.5), new THREE.MeshStandardMaterial({ map: etiqueta(), roughness: 0.65 }));
    papel.position.y = 0.034;
    copa.add(papel);
    return todas.slice(-1);
  },
};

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
    this.clave = clave;
    const d = this.datos = COPAS[clave], perfil = [...d.fuera, ...[...d.dentro].reverse(), [0, d.dentro[0][1]]].map(([r, y]) => new THREE.Vector2(r, y));
    const geo = new THREE.LatheGeometry(perfil, 56);
    if (d.loza) {                                          // taza, con el asa hacia la derecha de quien bebe
      const loza = new THREE.MeshPhysicalMaterial({ color: '#f3ead8', roughness: 0.28, clearcoat: 0.8, clearcoatRoughness: 0.12, side: THREE.DoubleSide });
      const asa = pieza(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([[0.0325, 0.047], [0.0440, 0.0490], [0.0530, 0.0410], [0.0515, 0.0290], [0.0430, 0.0200], [0.0300, 0.0170]].map(p => V(...p, 0))), 32, 0.0032, 12), loza);
      asa.rotation.y = 55 * RAD;
      this.add(pieza(geo, loza), asa);
    } else for (const [side, orden] of [[THREE.BackSide, 1], [THREE.FrontSide, 3]]) {        // primero la cara de atrás y luego la de delante, con lo de dentro en medio
      const m = new THREE.Mesh(geo, Object.assign(cristal.clone(), { side, onBeforeCompile: cristal.onBeforeCompile }));
      if (d.tinte) { m.material.color.set(d.tinte); m.material.emissive.set(d.tinte); m.material.emissiveIntensity = 0.25; m.material.opacity = 0.42; }
      m.renderOrder = orden;
      this.add(m);
    }
    if (d.liquido) {
      const media = new THREE.Color(d.liquido[0]).lerp(new THREE.Color(d.liquido[1]), 0.5);
      this.bebida = new Relleno(d.dentro.map(([r, y]) => [r - 0.0003, y + 0.0003]), new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.12, side: THREE.DoubleSide, emissive: media, emissiveIntensity: d.brilla }), d.liquido);
      this.add(this.bebida);
    }
    if (d.espuma) {
      this.capa = new Relleno(d.dentro.map(([r, y]) => [r - 0.0002, y]), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, side: THREE.DoubleSide, emissive: d.deEspuma[1], emissiveIntensity: 0.10 }), d.deEspuma);
      this.add(this.capa);
    }
    this.comer = d.trae ? MONTON[d.trae](this).map(cosa => ({ cosa, de: cosa.position.clone() })) : [];
    this.h = d.lleno ?? 0; this.e = d.espuma ?? 0;
    this.inclinar(0);
  }

  // Inclina la copa hacia quien bebe. Lo que pasa del borde ya se ha bebido
  inclinar(grados) {
    const { fuera, dentro } = this.datos, [r, alto] = dentro.at(-1), t = Math.tan(grados * RAD);
    const cabe = alto - r * t;
    if (this.h + this.e > cabe) { this.h = Math.min(this.h, cabe - this.e * 0.5); this.e = Math.max(Math.min(this.e, cabe - this.h), 0); }
    this.borde = V(fuera.at(-1)[0], fuera.at(-1)[1], 0);
    this.quaternion.setFromEuler(new THREE.Euler(0, Math.PI / 2, -grados * RAD, 'YXZ'));
    this.bebida?.poner(null, this.h, t);
    this.capa?.poner(this.h, this.h + this.e, t);
  }

  // Lo que se come resbala hasta la boca, una cosa detrás de otra. u, de 0 a 1
  tragar(u) {
    const [r, alto] = this.datos.dentro.at(-1), n = this.comer.length;
    for (const [i, { cosa, de }] of this.comer.entries()) {
      const x = Math.min(Math.max((u * 1.05 - i / n * 0.75) / 0.25, 0), 1), borde = V(r * 0.55, alto + 0.004, 0), boca = V(r + 0.030, alto + 0.012, 0);
      cosa.position.copy(de).multiplyScalar((1 - x) ** 2).addScaledVector(borde, 2 * x * (1 - x)).addScaledVector(boca, x * x);
      cosa.scale.setScalar(1 - x * x);
      cosa.visible = x < 1;
    }
  }

  // Lo que se queda en el fondo
  apurar() { if (!this.bebida) return; const y = this.datos.dentro[0][1]; this.h = y + 0.0015; this.e = this.datos.espuma ? 0.003 : 0; }

  tirar() {
    this.removeFromParent();
    // Más tarde: si la acabas de rechazar, el navegador aún puede estar preparando sus programas, y borrarlos entonces da un error de WebGL
    setTimeout(() => this.traverse(o => { if (o.isMesh) { o.geometry.dispose(); o.material.dispose(); } }), 4000);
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

  // El gesto de Barbabola y el camino de la copa, un punto por fotograma. Es el mismo para todas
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

  // Deja hecho lo que tarda (el gesto, la copa y sus programas de la tarjeta gráfica) para que no entre a tirones. Hay que esperar a que acabe
  preparar(clave, renderer, camara) {
    this.gesto();
    const copa = this.lista = new Copa(clave);
    copa.position.y = -4;                                  // bajo el suelo: se dibuja, pero no se ve
    copa.traverse(o => { o.frustumCulled = false; });
    this.escena.add(copa);
    return renderer.compileAsync(copa, camara, this.escena);      // solo los suyos, con la luz de la sala
  }

  // Una de cada, para dejar hechos sus programas mientras carga el juego (efectos.calentarPorPartes). Se guardan sin usar: al tirarlas se borrarían, y habría que volver a hacerlos
  muestras() {
    this.gesto();
    return this.guardadas ??= Object.keys(COPAS).map(clave => {
      const copa = new Copa(clave);
      copa.position.y = -4;                                // bajo el suelo: se dibuja, pero no se ve
      copa.traverse(o => { o.frustumCulled = false; });
      return copa;
    });
  }

  // Barbabola te la sirve (hay que estar en reposo)
  async servir() {
    const { clip, puntos } = this.gesto(), copa = this.copa = this.lista;
    this.lista = null;
    copa.position.copy(puntos[0]);
    const fin = this.trile.tocar(clip, RITMO);
    const viaje = { accion: this.trile.actual, hacer: x => { const i = Math.min(Math.floor(x), puntos.length - 2); copa.position.lerpVectors(puntos[i], puntos[i + 1], Math.min(x - i, 1)); } };
    this.viajes.add(viaje);
    await fin;
    this.viajes.delete(viaje);
    copa.position.copy(DELANTE);
    await this.trile.reposo();
  }

  // Te la llevas a la boca, te la tomas y la dejas a un lado
  async beber(camara, sonido) {
    const copa = this.copa, { volcado = 81, lejos = 0, sorbos = 3, sorbo = 'trago' } = copa.datos, boca = camara.localToWorld(BOCA.clone().add(V(0, 0, -lejos))), fin = vacia(this.vacias.length), q = V();
    const enBoca = () => boca.clone().sub(q.copy(copa.borde).applyQuaternion(copa.quaternion));
    await this.viajar(0.75, u => { const s = suave(u); copa.inclinar(28 * suave((u - 0.35) / 0.65)); copa.position.copy(DELANTE).lerp(enBoca(), s); });
    let tragos = 0;
    await this.viajar(1.25, u => {
      if (u > tragos * 0.3 && tragos < sorbos) { tragos++; sonido[sorbo](); }
      copa.inclinar(28 + (volcado - 28) * (u + 0.035 * Math.sin(u * 6 * Math.PI)));
      copa.tragar(u);
      copa.position.copy(enBoca());
    });
    const desde = copa.position.clone();
    let apurada = false;
    await this.viajar(0.8, u => {
      if (u > 0.3 && !apurada) { apurada = true; copa.apurar(); }
      copa.inclinar(volcado * (1 - suave(u / 0.75)));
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

  // Las que ya te habías bebido, al seguir una partida guardada
  reponer(claves) {
    for (const clave of claves) {
      const copa = new Copa(clave);
      copa.apurar(); copa.tragar(1); copa.inclinar(0);
      copa.position.copy(vacia(this.vacias.length));
      this.escena.add(copa);
      this.vacias.push(copa);
    }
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
    this.copa = this.lista = null;
    this.vacias = [];
  }
}
