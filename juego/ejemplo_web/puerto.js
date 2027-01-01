// La terraza de la taberna, en alto sobre el puerto: el sitio donde se juega.
// Todo viene de pirata/barbabola_completo.blend, en assets/puerto.glb: las piezas, ya en su sitio, y las medidas de las luces y las cámaras (userData.sala). La vista es assets/puerto.jpg.
// Aquí van las sombras, el cristal de las botellas, el resplandor de los faroles, lo que se aparta si estorba a la cámara, y cómo se vacían los cofres.
import * as THREE from 'three';
import { GLTFLoader } from './lib/loaders/GLTFLoader.js';
import { archivo } from './carga.js';
import { Tono } from './escena.js';

const SUELO = -1.005;                      // el suelo, a la altura de sus botas
const VISTA_GIRO = -Math.PI / 2;           // el centro de la vista, detrás del pirata
const V = (...a) => new THREE.Vector3(...a);
const { lerp, clamp } = THREE.MathUtils;
const LEJOS_SOL = 3.63;                    // a cuántos metros se pone el sol: solo cuenta de dónde viene
const PIEZA = /^(Cofre|Cajon|Barril|Farol)/;       // las piezas sueltas, por cómo empieza su nombre
const VACIO = -0.27;                       // a qué altura quedan las monedas de un cofre vacío, debajo del fondo
const SIN_SOMBRA = ['Losas', 'Cristal farol', 'Cristal botellas', 'Oro', 'Laton'];

async function abrirVista(imagen) {
  const url = URL.createObjectURL(imagen);
  try { return await new THREE.TextureLoader().loadAsync(url); } finally { URL.revokeObjectURL(url); }
}

export async function montarPuerto(renderer) {
  const escena = new THREE.Scene();
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.0;
  renderer.shadowMap.enabled = true;
  const [vista, { scene: piezas }] = await Promise.all([archivo('puerto.jpg').then(abrirVista), archivo('puerto.glb').then(async b => new GLTFLoader().parseAsync(await b.arrayBuffer(), ''))]);

  const sala = JSON.parse(piezas.userData.sala);

  // La vista del puerto, en 360°: es el fondo y da los reflejos
  vista.colorSpace = THREE.SRGBColorSpace;
  vista.mapping = THREE.EquirectangularReflectionMapping;
  escena.background = escena.environment = vista;
  escena.backgroundIntensity = sala.fondo;
  escena.environmentIntensity = sala.reflejos;
  escena.backgroundRotation.y = escena.environmentRotation.y = VISTA_GIRO;

  // La luz de la mesa, que es la que da sombra a las manos y a los vasos, y el sol de la tarde. No les cambies el nombre: hay efectos que las tocan
  const { lampara: l, sol: s } = sala, color = c => new THREE.Color(...c);
  const lampara = new THREE.SpotLight(color(l.color), l.fuerza, 7, l.angulo, l.penumbra, 1.6);
  lampara.position.set(...l.sitio);
  lampara.target.position.set(...l.hacia).multiplyScalar(lampara.position.distanceTo(V(0, -0.3, -0.35))).add(lampara.position);
  lampara.castShadow = true;
  lampara.shadow.mapSize.set(2048, 2048);
  lampara.shadow.camera.near = 0.4; lampara.shadow.camera.far = 4;
  lampara.shadow.bias = -0.0004; lampara.shadow.normalBias = 0.004; lampara.shadow.radius = 2;
  const contra = new THREE.DirectionalLight(color(s.color), s.fuerza);
  contra.position.set(...s.hacia).multiplyScalar(-LEJOS_SOL);
  contra.castShadow = true;                                // solo la de lo que no se mueve: se dibuja una vez (ver sombrear)
  contra.shadow.mapSize.set(2048, 2048);
  Object.assign(contra.shadow.camera, { left: -5, right: 5, top: 4.5, bottom: -4.5, near: -6, far: 12 });
  contra.shadow.bias = -0.0006; contra.shadow.normalBias = 0.02; contra.shadow.radius = 3;
  contra.shadow.autoUpdate = false;
  const relleno = new THREE.HemisphereLight('#d9e6f0', '#a87f52', sala.relleno);
  escena.add(lampara, lampara.target, contra, contra.target, relleno);
  for (const f of sala.faroles) { const p = new THREE.PointLight(color(f.color), f.fuerza, 2.6, 1.8); p.position.set(...f.sitio); escena.add(p); }

  const puerto = new Puerto(escena, piezas, contra, renderer, sala.faroles);
  return { escena, lampara, contra, relleno, tono: new Tono(lampara), puerto, vestir: (modelo, sala, anisotropia) => puerto.vestir(modelo, anisotropia), brillo: '#ff8a1e',
    menu: { ...sala.menu, mece: 0.6 }, juego: sala.juego, mira: V(...sala.mira), update: (dt, como) => puerto.update(dt, como) };
}

// Lo que el formato .glb no sabe decir y viene apuntado en el material: cuánto refleja la vista y por cuánto se multiplica su color, si es por más de 1
function retocar(m) {
  if (m.userData.reflejos !== undefined) m.envMapIntensity = m.userData.reflejos;
  if (m.userData.aclara) m.color.setRGB(...m.userData.aclara);
}

// El cristal de las botellas: se ve en los cantos y donde refleja la luz, como el de las copas; y cuanto más oscuro es, menos se transparenta
function verCristal(s) {
  s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', `
    float canto = pow(1. - abs(dot(normalize(normal), normalize(vViewPosition))), 2.5);
    vec3 N = normalize(normal);
    float raya = smoothstep(.13, .02, abs(N.x + .50)) * smoothstep(.55, .25, abs(N.y - .08));      // el reflejo alargado de un lado, de dibujo
    outgoingLight += raya * .55;
    diffuseColor.a = clamp(.05 + .42 * (1. - min(vColor.r, min(vColor.g, vColor.b))) + .38 * raya + .40 * canto + 1.3 * max(totalSpecular.r, max(totalSpecular.g, totalSpecular.b)), 0., .94);
    #include <opaque_fragment>`);
}

// La sombra blanda de debajo de cada botella. lista: x, y (hacia el jugador) y radio de cada una, desde el centro del cajón
function huellas(lista) {
  const L = 256, LADO = 0.62, c = Object.assign(document.createElement('canvas'), { width: L, height: L }), g = c.getContext('2d'), k = L / LADO;
  for (let i = 0; i < lista.length; i += 3) for (const [r, fuerza] of [[1.25, 0.75], [1.9, 0.45]]) {
    const x = L / 2 + lista[i] * k, y = L / 2 - lista[i + 1] * k, R = lista[i + 2] * r * k, d = g.createRadialGradient(x, y, R * 0.45, x, y, R);
    d.addColorStop(0, `rgba(20,8,3,${fuerza})`); d.addColorStop(1, 'rgba(20,8,3,0)');
    g.fillStyle = d; g.fillRect(0, 0, L, L);
  }
  const m = new THREE.Mesh(new THREE.PlaneGeometry(LADO, LADO).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }));
  m.position.y = 0.0008; m.renderOrder = -1;
  return m;
}

// La luz que se ve alrededor de un farol encendido
let velo;
function halo(tam) {
  if (!velo) {
    const c = Object.assign(document.createElement('canvas'), { width: 128, height: 128 }), g = c.getContext('2d'), d = g.createRadialGradient(64, 64, 2, 64, 64, 64);
    for (const [u, a] of [[0, 1], [0.12, 0.62], [0.3, 0.26], [0.6, 0.07], [1, 0]]) d.addColorStop(u, `rgba(255,255,255,${a})`);
    g.fillStyle = d; g.fillRect(0, 0, 128, 128);
    velo = new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), color: '#ff9a35', opacity: 0.55, blending: THREE.AdditiveBlending, depthWrite: false });
  }
  const s = new THREE.Sprite(velo);
  s.scale.setScalar(tam); s.position.y = 0.15;
  return s;
}
// Y lo que alumbra la pared de la que cuelga, si no tiene cerca una luz de verdad: cada una de esas le cuesta a la gráfica en toda la imagen
function enLaPared() {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(2.3, 2.3).rotateY(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: velo.map, color: '#ff8a2a', opacity: 0.5, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
  m.position.set(0.325, 0.1, 0);
  return m;
}

// La polilla que sale del último cofre cuando ya no queda nada, como en la chapa de «Banca rota»
class Polilla {
  constructor(escena, cofre) {
    const c = Object.assign(document.createElement('canvas'), { width: 128, height: 128 }), g = c.getContext('2d'), d = g.createRadialGradient(8, 64, 4, 8, 64, 120);
    d.addColorStop(0, '#7a6248'); d.addColorStop(0.55, '#b59a75'); d.addColorStop(0.85, '#8d7355'); d.addColorStop(1, '#d9c6a2');
    g.fillStyle = d; g.beginPath(); g.moveTo(4, 66); g.bezierCurveTo(24, -6, 112, -8, 124, 26); g.bezierCurveTo(126, 60, 96, 70, 82, 72); g.bezierCurveTo(112, 84, 100, 126, 64, 122); g.bezierCurveTo(30, 118, 10, 92, 4, 66); g.fill();
    for (const [x, y, r, k] of [[80, 34, 13, '#4a3826'], [80, 34, 6, '#e8d8b4'], [66, 98, 9, '#4a3826'], [66, 98, 4, '#e8d8b4']]) { g.fillStyle = k; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }
    const mapa = Object.assign(new THREE.CanvasTexture(c), { colorSpace: THREE.SRGBColorSpace }), tela = new THREE.MeshStandardMaterial({ map: mapa, alphaTest: 0.4, side: THREE.DoubleSide, roughness: 1, emissive: '#fff', emissiveMap: mapa, emissiveIntensity: 0.45 });
    this.g = new THREE.Group();
    this.alas = [1, -1].map(s => { const a = new THREE.Group(), m = new THREE.Mesh(new THREE.PlaneGeometry(0.105, 0.105).translate(0.0525, 0, 0).rotateX(-Math.PI / 2), tela); a.scale.x = s; a.add(m); this.g.add(a); return a; });
    this.g.add(new THREE.Mesh(new THREE.CapsuleGeometry(0.009, 0.052, 4, 8).rotateX(Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#5c4730', roughness: 1 })));
    this.sale = cofre.localToWorld(V(0, 0.30, 0)); this.t = 0; this.antes = this.sale.clone();
    Object.assign(this, { escena, mapa, tela });
    escena.add(this.g);
  }

  // Sube dando vueltas, le pasa al pirata por delante de las narices y se va por la barandilla. Devuelve false cuando ya no se ve
  vuela(dt) {
    this.t += dt;
    const { t, g } = this, u = clamp(t / 8, 0, 1), fin = V(-2.6, 1.4, 2.6), k = 1 - u;
    const p = this.sale.clone().multiplyScalar(k ** 3).addScaledVector(V(0.90, 0.15, -0.95), 3 * u * k * k).addScaledVector(V(-0.60, 0, -1.15), 3 * u * u * k).addScaledVector(fin, u ** 3), a = Math.min(t, 1) * (0.10 + 0.05 * Math.sin(t * 1.7));
    p.add(V(a * Math.sin(t * 5.1), 0.8 * a * Math.sin(t * 7.3 + 1), a * Math.cos(t * 4.3)));
    g.position.copy(p);
    if (dt) { const d = p.clone().sub(this.antes); g.rotation.y = Math.atan2(d.x, d.z); }
    this.antes.copy(p);
    const bate = 0.35 + 0.95 * Math.sin(t * 34);
    this.alas[0].rotation.z = bate; this.alas[1].rotation.z = -bate;
    if (u < 1) return true;
    this.escena.remove(g); this.mapa.dispose(); this.tela.dispose();
    return false;
  }
}

class Puerto {
  constructor(escena, piezas, sol, renderer, luces) {      // luces: las de los faroles
    Object.assign(this, { escena, piezas, sol, renderer, estorba: [], cofres: [], polilla: null });
    this.alCaer = this.alCerrar = null;                    // se llaman cuando se mueven las monedas de un cofre y cuando se cierra una tapa: es para que suenen
    escena.add(piezas);
    piezas.traverse(o => {
      if (!o.isMesh) return;
      const m = o.material;
      o.receiveShadow = true;
      o.castShadow = !SIN_SOMBRA.includes(m.name);
      if (m.name === 'Losas') this.losas = o;
      if (m.name === 'Laton') this.laton = Object.assign(m, { polygonOffset: true, polygonOffsetFactor: -2 });      // va incrustado en el tablero
      if (m.name === 'Cristal botellas') Object.assign(m, { onBeforeCompile: verCristal, envMapIntensity: 2 });
      retocar(m);
    });
    this.botellas = piezas.getObjectByName('Botellas');      // las del cajón por el que llegan las copas
    if (this.botellas) { piezas.updateMatrixWorld(true); this.botellas.centro = this.botellas.localToWorld(V(0, 0.12, 0.20)); this.botellas.add(huellas(this.botellas.userData.huellas ?? [])); }
    for (const g of [...piezas.children]) {
      if (!PIEZA.test(g.name)) continue;
      g.rotation.reorder('YXZ');                           // para leer en rotation.y hacia dónde mira
      g.traverse(o => { if (o.isMesh) o.material.shadowSide = THREE.FrontSide; });      // las tablas son finas: que la sombra la dé su cara de fuera
      if (g.name.startsWith('Cofre')) this.cofre(g);
      if (g.name.startsWith('Farol')) { g.add(halo(0.95)); if (g.children.some(o => o.name.includes('brazo')) && !luces.some(f => g.position.distanceTo(V(...f.sitio)) < 1)) g.add(enLaPared()); }
      if (!g.children.some(o => o.name.includes('brazo'))) this.estorba.push(g);        // los faroles colgados no estorban
    }
    this.cofres.sort((a, b) => a.hasta - b.hasta).forEach((c, i, t) => { c.desde = t[i - 1]?.hasta ?? 0; });
    this.manchas();
  }

  // Los cofres son el dinero que le queda a Barbabola. hasta: qué parte ha perdido ya cuando ese cofre se queda vacío. El pequeño cae pronto, para que se note desde el principio
  cofre(g) {
    const parte = n => g.children.find(o => o.name.includes(n)), monedas = parte('monedas');
    g.tapa = parte('tapa');
    this.cofres.push({ g, monedas, hasta: g.userData.hasta, lleno: monedas.position.y, abierta: g.tapa.rotation.x, nivel: 1, abre: 1, va: 0 });
  }

  // La sombra blanda de debajo de cada cosa: solo quita luz del cielo, no la del sol
  manchas() {
    const L = 512, LADO = 8, c = Object.assign(document.createElement('canvas'), { width: L, height: L }), g = c.getContext('2d'), k = L / LADO;
    g.fillStyle = '#fff'; g.fillRect(0, 0, L, L);
    const mancha = (x, z, an, al, giro, fuerza, borde) => {
      // el dibujo va fuera del lienzo y dentro solo cae su sombra, que ya viene desenfocada
      g.save(); g.shadowColor = `rgba(0,0,0,${fuerza})`; g.shadowBlur = borde * k; g.shadowOffsetX = 4 * L; g.fillStyle = '#000'; g.translate(L / 2 + x * k - 4 * L, L / 2 + z * k); g.rotate(-giro); g.fillRect(-an / 2 * k, -al / 2 * k, an * k, al * k); g.restore();
    };
    for (const o of this.estorba) {
      if (o.position.y > SUELO + 0.05) continue;
      const s = o.scale.x, f = o.scale.z, cofre = !!o.tapa, barril = o.name.startsWith('Barril');
      mancha(o.position.x, o.position.z, (barril ? 0.50 : cofre ? 0.92 : 0.62) * s, (barril ? 0.50 : cofre ? 0.64 : 0.58) * f, o.rotation.y, 0.95, 0.20);
      mancha(o.position.x, o.position.z, (barril ? 0.60 : 0.95) * s, (barril ? 0.60 : 0.75) * f, o.rotation.y, 0.5, 0.65);
    }
    mancha(0, -0.70, 1.7, 0.9, 0, 0.55, 0.9);              // debajo de la mesa
    for (const x of [-0.78, 0.78]) for (const z of [-0.30, -1.10]) mancha(x, z, 0.12, 0.12, 0, 0.9, 0.12);
    mancha(0, 0.02, 0.36, 0.26, 0, 0.8, 0.16);             // y de sus botas
    const p = this.losas.geometry.attributes.position, uv = new Float32Array(p.count * 2);
    for (let i = 0; i < p.count; i++) { uv[2 * i] = p.getX(i) / LADO + 0.5; uv[2 * i + 1] = 0.5 - p.getZ(i) / LADO; }
    this.losas.geometry.setAttribute('uv1', new THREE.BufferAttribute(uv, 2));
    const t = new THREE.CanvasTexture(c);
    t.channel = 1;
    this.losas.material.aoMap = t;
    this.losas.material.aoMapIntensity = 1;
  }

  // Las texturas, nítidas también de lado, y sus retoques a los materiales del pirata
  vestir(modelo, anisotropia) {
    this.modelo = modelo;
    modelo.traverse(o => { if (o.isMesh) retocar(o.material); });
    for (const x of [this.escena, modelo]) x.traverse(o => { for (const k of ['map', 'normalMap']) if (o.material?.[k]) o.material[k].anisotropy = anisotropia; });
    this.sombrear();
  }

  // La sombra del sol se dibuja una sola vez, sin el pirata, que se mueve
  sombrear() { this.sinSombra = true; }

  // Cuánto tiene un cofre, de 0 a 1. parte: la del dinero que le queda al pirata, también de 0 a 1
  lleno(c, parte) { return 1 - clamp((1 - clamp(parte, 0, 1) - c.desde) / (c.hasta - c.desde), 0, 1); }
  // Lo mismo, contando los cuatro cofres por igual: es lo que enseña la barra de la calavera
  enCofres(parte) { return this.cofres.reduce((s, c) => s + this.lleno(c, parte), 0) / this.cofres.length; }

  // Hasta dónde llegan las monedas de cada cofre
  update(dt, { parte = 1, camara, mira }) {
    for (const c of this.cofres) {
      const nivel = this.lleno(c, this.prueba ?? parte), ultimo = c.hasta === 1;      // prueba: para verlos vaciarse desde la consola (vista.puerto.prueba = 0.5)
      if (c.pide !== undefined && Math.abs(nivel - c.pide) > 0.004) this.alCaer?.(Math.abs(nivel - c.pide));
      if (ultimo && !nivel && c.pide > 0) this.polilla = new Polilla(this.escena, c.g);      // lo has arruinado
      c.pide = nivel;
      c.nivel += (nivel - c.nivel) * (1 - Math.exp(-2.2 * dt));
      if (Math.abs(nivel - c.nivel) < 0.002) c.nivel = nivel;
      c.monedas.position.y = lerp(VACIO, c.lleno, c.nivel ** 0.8);
      c.monedas.visible = c.nivel > 0;
      // al quedarse vacío, la tapa cae de golpe y rebota un poco; el último se queda abierto
      const cerrado = c.nivel === 0 && !ultimo, antes = c.abre;
      if (cerrado) { c.va += 9 * dt; c.abre -= c.va * dt; if (c.abre <= 0) { c.abre = 0; if (c.va > 0.6) this.alCerrar?.(c); c.va *= -0.28; if (Math.abs(c.va) < 0.12) c.va = 0; } }
      else { c.va = 0; c.abre += (1 - c.abre) * (1 - Math.exp(-5 * dt)); }
      if (c.abre !== antes) c.g.tapa.rotation.x = c.abierta * c.abre;
    }
    if (this.polilla && !this.polilla.vuela(dt)) this.polilla = null;
    if (camara) this.apartar(camara, mira);
    if (this.sinSombra && this.modelo && camara) {
      this.sinSombra = false;
      // Solo hace falta la sombra: la cámara mira a la nada, para no preparar los materiales. Lo que quede en el lienzo se tapa al dibujar este mismo fotograma
      const { modelo, renderer, sol } = this, ciega = new THREE.PerspectiveCamera(1, 1, 0.01, 0.02);
      ciega.position.y = 1000;
      modelo.visible = false; sol.shadow.needsUpdate = true; this.loro?.sombra(true);
      renderer.setRenderTarget(null); renderer.render(this.escena, ciega);
      modelo.visible = true; this.loro?.sombra(false);
    }
  }

  // Lo que se quede entre la cámara y la mesa, o lo que la cámara vaya a atravesar, desaparece mientras tanto
  apartar(camara, mira) {
    const a = camara.position, b = mira, ab = b.clone().sub(a), L = ab.lengthSq(), c = V(), p = V();
    const quita = (o, radio) => {                          // c: su centro
      const t = clamp(p.copy(c).sub(a).dot(ab) / L, 0, 0.75), d = p.copy(a).addScaledVector(ab, t).distanceTo(c);
      o.visible = d > radio * (o.visible ? 0.92 : 1.05);
    };
    for (const o of this.estorba) {
      c.copy(o.position).setY(o.position.y + (o.tapa ? 0.62 : 0.42) * o.scale.x);
      quita(o, (o.tapa ? 0.66 : 0.46) * o.scale.x);
    }
    if (this.botellas) { c.copy(this.botellas.centro); quita(this.botellas, 0.30); }
  }
}
