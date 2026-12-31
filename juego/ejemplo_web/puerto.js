// La terraza de la taberna, en alto sobre el puerto: el sitio donde se juega.
// Las piezas vienen en assets/puerto.glb y la vista, en assets/puerto.jpg (las dos salen de pirata/puerto/). Aquí se dice dónde va cada una, la luz, y cómo se vacían los cofres.
import * as THREE from 'three';
import { GLTFLoader } from './lib/loaders/GLTFLoader.js';
import { archivo } from './carga.js';
import { Tono } from './escena.js';

const SUELO = -1.005, MESA = -0.3413;      // el suelo, a la altura de sus botas; el tablero, donde estaba
const VISTA_GIRO = -Math.PI / 2;           // el centro de la vista, detrás del pirata
const RAD = Math.PI / 180, V = (...a) => new THREE.Vector3(...a);
const { lerp, clamp, smoothstep } = THREE.MathUtils;
const SOL = V(-2.9, 2.15, 0.35);           // de dónde viene: bajo, por la derecha del jugador

// Los cuatro cofres son el dinero que le queda al pirata. x, z: sitio; y: altura sobre el suelo; mira: adónde da el frente; esc: tamaño;
// hasta: qué parte de su dinero ha perdido ya cuando ese cofre se queda vacío. El pequeño cae pronto, para que se note desde el principio
const COFRES = [
  { x: 0.62, z: 0.80, y: 0.22, mira: [-0.22, -0.97], esc: 0.36, hasta: 0.03 },
  { x: 1.12, z: 0.66, y: 0.17, mira: [-0.45, -0.89], esc: 0.46, hasta: 0.12 },
  { x: 0.80, z: 1.65, y: 0.18, mira: [-0.38, -0.92], esc: 0.58, hasta: 0.40 },
  { x: 1.43, z: 1.26, y: 0.18, mira: [-0.68, -0.73], esc: 0.74, hasta: 1 },
];
// Lo demás. pieza: su nombre en puerto.glb; esc: tamaño, o el de cada lado; tapa: grados que se abre la de un cofre
const COSAS = [
  { pieza: 'Cajon', x: 0.62, z: 0.80, mira: [-0.22, -0.97], esc: [0.62, 0.331, 0.46] },          // los cuatro cajones sobre los que están los cofres
  { pieza: 'Cajon', x: 1.12, z: 0.66, mira: [-0.45, -0.89], esc: [0.78, 0.256, 0.56] },
  { pieza: 'Cajon', x: 0.80, z: 1.65, mira: [-0.38, -0.92], esc: [0.96, 0.271, 0.72] },
  { pieza: 'Cajon', x: 1.43, z: 1.26, mira: [-0.68, -0.73], esc: [1.22, 0.271, 0.90] },
  { pieza: 'Farol', x: 0.44, z: 2.125, y: 0.565, giro: 25, esc: 0.72 },                            // encima de la barandilla
  { pieza: 'Barril', x: 2.36, z: 0.60, giro: 10, esc: 1 },
  { pieza: 'Barril', x: 2.62, z: -0.20, giro: 130, esc: 0.86 },
  { pieza: 'Cajon', x: -1.235, z: -0.64, giro: 0, esc: 1 },          // por aquí llegan las copas: su tapa está a la altura de la mesa
  { pieza: 'Barril', x: -2.55, z: -1.25, giro: 200, esc: 1 },
  { pieza: 'Farol', x: -2.55, z: -1.25, y: 0.87, giro: 10, esc: 0.72 },
];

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

  // La vista del puerto, en 360°: es el fondo y da los reflejos
  vista.colorSpace = THREE.SRGBColorSpace;
  vista.mapping = THREE.EquirectangularReflectionMapping;
  escena.background = escena.environment = vista;
  escena.backgroundIntensity = 1;
  escena.environmentIntensity = 0.85;
  escena.backgroundRotation.y = escena.environmentRotation.y = VISTA_GIRO;

  // La luz de la mesa, que es la que da sombra a las manos y a los vasos, y el sol de la tarde. No les cambies el nombre: hay efectos que las tocan
  const lampara = new THREE.SpotLight('#ffe3bd', 8.5, 7, 0.72, 0.65, 1.6);
  lampara.position.set(-0.52, 1.35, -1.05);
  lampara.target.position.set(0, -0.3, -0.35);
  lampara.castShadow = true;
  lampara.shadow.mapSize.set(2048, 2048);
  lampara.shadow.camera.near = 0.4; lampara.shadow.camera.far = 4;
  lampara.shadow.bias = -0.0004; lampara.shadow.normalBias = 0.004; lampara.shadow.radius = 2;
  const contra = new THREE.DirectionalLight('#ffb765', 3.6);
  contra.position.copy(SOL);
  contra.castShadow = true;                                // solo la de lo que no se mueve: se dibuja una vez (ver sombrear)
  contra.shadow.mapSize.set(2048, 2048);
  Object.assign(contra.shadow.camera, { left: -5, right: 5, top: 4.5, bottom: -4.5, near: -6, far: 12 });
  contra.shadow.bias = -0.0006; contra.shadow.normalBias = 0.02; contra.shadow.radius = 3;
  contra.shadow.autoUpdate = false;
  const relleno = new THREE.HemisphereLight('#d9e6f0', '#a87f52', 0.75);
  escena.add(lampara, lampara.target, contra, contra.target, relleno);

  const puerto = new Puerto(escena, piezas, contra, renderer);
  return { escena, lampara, contra, relleno, tono: new Tono(lampara), puerto, vestir: (modelo, sala, anisotropia) => puerto.vestir(modelo, anisotropia), brillo: '#ff8a1e',
    menu: { giro: 0.04, alto: 0.19, dist: 3.2, mece: 0.6 }, update: (dt, como) => puerto.update(dt, como) };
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
  constructor(escena, piezas, sol, renderer) {
    Object.assign(this, { escena, piezas, sol, renderer, estorba: [], cofres: [], polilla: null });
    this.alCaer = this.alCerrar = null;                    // se llaman cuando se mueven las monedas de un cofre y cuando se cierra una tapa: es para que suenen
    this.pieza = n => piezas.getObjectByName(n);
    const obra = this.pieza('Obra');
    escena.add(obra);
    obra.traverse(o => { if (o.isMesh) { o.receiveShadow = true; o.castShadow = o.material.name !== 'Losas'; if (o.material.name === 'Losas') this.losas = o; if (o.material.name === 'Fachada') Object.assign(o.material, { emissive: new THREE.Color('#fff'), emissiveMap: o.material.map, emissiveIntensity: 0.38 }); } });      // el dibujo de la fachada ya trae su luz
    for (const c of COSAS) this.poner(c);
    for (const c of COFRES) this.cofre(c);
    const bandera = this.pieza('Bandera');                 // en el muro, de cara a la mesa
    bandera.position.set(2.10, SUELO + 2.50, 1.37); bandera.rotation.y = Math.atan2(-0.786, -0.618);
    bandera.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; });
    const farol = this.armar('Farol', { sin: [] });        // y un farol colgado, junto a la columna
    farol.position.set(1.267, SUELO + 1.62, 1.954); farol.rotation.y = Math.atan2(-0.618, 0.786);
    escena.add(farol, bandera);
    for (const [x, y, z, f] of [[0.40, SUELO + 0.80, 2.02, 0.5], [1.22, SUELO + 1.76, 1.90, 0.5]]) { const l = new THREE.PointLight('#ff9a3c', f, 2.6, 1.8); l.position.set(x, y, z); escena.add(l); }
    this.manchas();
    // Unos retoques a los materiales: el oro, más cálido y sin el verde del mar; la mesa, más oscura, para que destaquen los vasos y las manos
    piezas.traverse(o => {
      const m = o.material, n = m?.name;
      if (n === 'Oro') { m.color.set('#ffa92b'); m.metalness = 0.72; m.roughness = 0.42; m.envMapIntensity = 0.8; m.emissive.set('#7a3d00'); m.emissiveIntensity = 0.35; }
      if (n === 'Tablero') { m.color.setRGB(0.62, 0.55, 0.51); m.roughness = 0.92; m.envMapIntensity = 0.45; }
      if (n === 'Mesa') { m.color.setScalar(1.3); m.metalness = 0.35; m.roughness = 2.2; m.envMapIntensity = 0.8; m.normalScale.setScalar(0.5); }
    });
  }

  // Una pieza con todo lo suyo, lista para colocar
  armar(nombre, { sin = ['Farol_brazo', 'Farol_remate'], tapa } = {}) {
    const g = new THREE.Group(), mete = n => { const o = this.pieza(n).clone(); g.add(o); return o; };
    mete(nombre);
    if (nombre === 'Farol') for (const n of ['Farol_cristal', 'Farol_brazo', 'Farol_remate']) if (!sin.includes(n)) mete(n);
    if (nombre === 'Cofre') { g.tapa = mete('Cofre_tapa'); g.tapa.rotation.x = -(tapa ?? 107) * RAD; }
    g.traverse(o => { if (o.isMesh) { o.receiveShadow = true; o.castShadow = o.material.name !== 'Cristal farol'; o.material.shadowSide = THREE.FrontSide; } });      // las tablas son finas: que la sombra la dé su cara de fuera
    return g;
  }

  poner({ pieza, x, z, y = 0, giro = 0, mira, esc = 1, tapa }) {
    const g = this.armar(pieza, { tapa });
    g.position.set(x, SUELO + y, z);
    g.rotation.y = mira ? Math.atan2(mira[0], mira[1]) : giro * RAD;                 // las piezas miran a +z
    g.scale.set(...[esc, esc, esc].map((e, i) => Array.isArray(e) ? e[i] : e));
    this.escena.add(g);
    this.estorba.push(g);
    return g;
  }

  cofre(c) {
    const g = this.poner({ pieza: 'Cofre', ...c }), monedas = this.pieza('Monedas').clone();
    monedas.traverse(o => { if (o.isMesh) o.receiveShadow = true; });
    g.add(monedas);
    this.cofres.push({ ...c, g, monedas, nivel: 1, abre: 1, va: 0, desde: this.cofres.at(-1)?.hasta ?? 0 });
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
      const s = o.scale.x, f = o.scale.z, cofre = !!o.tapa, barril = !cofre && o.children[0].name.startsWith('Barril');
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

  // Le pone al pirata su mesa, los vasos de madera y la bola verde
  vestir(modelo, anisotropia) {
    this.modelo = modelo;
    for (const n of ['mesa', 'cajon']) modelo.getObjectByName(n).visible = false;
    const mesa = this.pieza('Mesa');
    mesa.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; });
    this.escena.add(mesa);
    const vaso = this.pieza('Vaso');
    for (const s of ['A', 'B', 'C']) modelo.getObjectByName('vaso_' + s).traverse(o => { if (o.isMesh) { o.geometry = vaso.geometry; o.material = vaso.material; } });
    modelo.getObjectByName('bola').traverse(o => { if (o.isMesh) o.material = new THREE.MeshPhysicalMaterial({ color: '#0a9a48', roughness: 0.10, clearcoat: 1, clearcoatRoughness: 0.05, emissive: '#04662c', emissiveIntensity: 0.35, envMapIntensity: 1.6 }); });
    this.piezas.traverse(o => { for (const m of [o.material].flat()) for (const k of ['map', 'normalMap']) if (m?.[k]) m[k].anisotropy = anisotropia; });
    this.escena.traverse(o => { for (const m of [o.material].flat()) for (const k of ['map', 'normalMap']) if (m?.[k]) m[k].anisotropy = anisotropia; });

    // Incrustado en el tablero, en latón: un aro por vaso y un filete alrededor
    const laton = this.laton = new THREE.MeshStandardMaterial({ color: '#c9943a', metalness: 0.85, roughness: 0.38, polygonOffset: true, polygonOffsetFactor: -2 });
    const incrustar = (geo, x, z) => { const m = new THREE.Mesh(geo.rotateX(-Math.PI / 2), laton); m.position.set(x, MESA + 0.0003, z); m.receiveShadow = true; this.escena.add(m); };
    for (const s of ['A', 'B', 'C']) { const c = modelo.getObjectByName('sitio_' + s).position; incrustar(new THREE.RingGeometry(0.0515, 0.0540, 96), c.x, c.z); incrustar(new THREE.RingGeometry(0.0568, 0.0576, 96), c.x, c.z); }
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
      c.monedas.position.y = lerp(-0.27, 0.075, c.nivel ** 0.8);
      c.monedas.visible = c.nivel > 0;
      // al quedarse vacío, la tapa cae de golpe y rebota un poco; el último se queda abierto
      const cerrado = c.nivel === 0 && !ultimo, antes = c.abre;
      if (cerrado) { c.va += 9 * dt; c.abre -= c.va * dt; if (c.abre <= 0) { c.abre = 0; if (c.va > 0.6) this.alCerrar?.(c); c.va *= -0.28; if (Math.abs(c.va) < 0.12) c.va = 0; } }
      else { c.va = 0; c.abre += (1 - c.abre) * (1 - Math.exp(-5 * dt)); }
      if (c.abre !== antes) c.g.tapa.rotation.x = -107 * RAD * c.abre;
    }
    if (this.polilla && !this.polilla.vuela(dt)) this.polilla = null;
    if (camara) this.apartar(camara, mira);
    if (this.sinSombra && this.modelo && camara) {
      this.sinSombra = false;
      // Solo hace falta la sombra: la cámara mira a la nada, para no preparar los materiales. Lo que quede en el lienzo se tapa al dibujar este mismo fotograma
      const { modelo, renderer, sol } = this, ciega = new THREE.PerspectiveCamera(1, 1, 0.01, 0.02);
      ciega.position.y = 1000;
      modelo.visible = false; sol.shadow.needsUpdate = true;
      renderer.setRenderTarget(null); renderer.render(this.escena, ciega);
      modelo.visible = true;
    }
  }

  // Lo que se quede entre la cámara y la mesa, o lo que la cámara vaya a atravesar, desaparece mientras tanto
  apartar(camara, mira) {
    const a = camara.position, b = mira, ab = b.clone().sub(a), L = ab.lengthSq(), c = V(), p = V();
    for (const o of this.estorba) {
      const alto = (o.tapa ? 0.62 : 0.42) * o.scale.x, radio = (o.tapa ? 0.66 : 0.46) * o.scale.x;
      c.copy(o.position).setY(o.position.y + alto);
      const t = clamp(p.copy(c).sub(a).dot(ab) / L, 0, 0.75), d = p.copy(a).addScaledVector(ab, t).distanceTo(c);
      o.visible = d > radio * (o.visible ? 0.92 : 1.05);
    }
  }
}
