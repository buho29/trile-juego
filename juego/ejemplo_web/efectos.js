// Efectos que estorban la vista: bebidas, drogas y cosas que pasan en un bar. Los ponen las invitaciones de Barbabola y el panel de pruebas.
// Cada efecto es una receta que suma ingredientes (mover la cámara, ver doble, humo, párpados...), así se pueden mezclar varios.
// Con alguno activo, la escena se dibuja en una textura y un segundo dibujo la estropea; sin ninguno, no se gasta nada.
import * as THREE from 'three';
import { INVITACIONES } from './ajustes.js';
import { RUIDO, MIRA } from './glsl.js';
import { ESTORBOS, Estorbos } from './estorbos.js';

const { sin, exp, floor, max, min, PI } = Math;
const { smoothstep, lerp } = THREE.MathUtils;
const azar = n => { const x = sin(n * 127.1 + 311.7) * 43758.5453; return x - floor(x); };
// Valor en el instante x de una lista de [instante, valor]
const claves = (lista, x) => {
  const i = max(lista.findIndex(c => c[0] > x), 1), [a, u] = lista[i - 1], [b, v] = lista[i];
  return lerp(u, v, smoothstep(x, a, b));
};
const LUCES = [[0, 1], [0.8, 1], [1, 0.1], [1.2, 0.9], [1.6, 1], [1.8, 0], [3.1, 0], [3.3, 0.75], [3.6, 0], [5.4, 0], [5.7, 1], [8, 1]];
const FLASH = 5.2;                                  // segundos entre fotos

// Lo que hace cada cosa que ofrece Barbabola: b son sus números, en ajustes.js. Lo que allí no se ponga vale esto
export const NADA = { ritmo: 1, balanceo: 0, vueltas: 0, temblor: 0, latido: 0, ondas: 0, doble: 0, copias: 2, fantasmas: 0, borroso: 0, rastro: 0, tirones: 0, tunel: 0, sueno: 0, colores: 0, verde: 0, luz: 0, gris: 0 };
for (const b of Object.values(INVITACIONES)) for (const k in NADA) b[k] ??= NADA[k];
const colocon = (o, f, t, b) => {
  o.rueda += f * (b.balanceo * (0.10 * sin(t * 0.9) + 0.04 * sin(t * 2.1)) + b.vueltas / 180 * PI * sin(t * 0.55));
  o.lado += f * b.balanceo * 0.07 * sin(t * 0.63 + 1); o.cabeza += f * b.balanceo * 0.035 * sin(t * 1.1);
  if (b.temblor) {
    const k = f * b.temblor;
    o.lado += k * 0.016 * (sin(t * 46) + 0.7 * sin(t * 71 + 1) + 0.6 * sin(t * 23)); o.cabeza += k * 0.014 * (sin(t * 53 + 2) + 0.7 * sin(t * 83) + 0.6 * sin(t * 19));
    o.separa += k * 0.016 * (0.5 + 0.5 * sin(t * 37));
  }
  const x = t * 2.1 % 1, late = f * b.latido * (exp(-(((x - 0.1) / 0.06) ** 2)) + 0.6 * exp(-(((x - 0.38) / 0.07) ** 2)));      // los dos golpes del corazón
  o.zoom += 0.20 * late; o.tunel += f * b.tunel + 0.35 * late;
  o.onda += f * b.ondas;
  const [siempre, w] = b.copias > 2 ? [0.12, 0.6] : [0.35, 0.8];          // las copias van y vienen; siempre: la parte que no se va
  o.separa += f * b.doble * 0.18 * (siempre + (1 - siempre) * sin(t * w) ** 2);
  if (b.copias > 2) o.triple = max(o.triple, min(f * 3, 1));
  o.borde += f * 0.02 * b.borroso; o.borroso += f * 0.005 * max(b.borroso - 0.6, 0);
  o.estela = max(o.estela, f * b.rastro);
  if (b.tirones) o.congela = max(o.congela, 0.03 + f * b.tirones * 0.17);
  if (b.sueno) {                                    // párpados que pesan, y cada 4,4 segundos se cierran
    const k = f * b.sueno, y = t % 4.4, cierra = smoothstep(y, 1.4, 2.7) * (1 - smoothstep(y, 3.15, 3.5));
    o.parpados = max(o.parpados, min(k * (0.30 + 0.05 * sin(t * 1.3)) + cierra * min(0.35 + 0.95 * k, 1) * (1 - 0.30 * k), 1));
    o.borroso += k * (0.003 + 0.016 * cierra); o.cabeza += k * 0.05 * cierra;
  }
  o.matiz += f * b.colores; o.color += f * b.colores * 0.9; o.verde += f * b.verde;
  o.brillo += f * b.luz * (0.75 + 0.25 * sin(t * 1.7)); o.gris += f * b.gris;
};

// receta(o, f, t, b): o, los ingredientes de este fotograma; f, la fuerza (0 a 1); t, segundos desde que empezó
export const EFECTOS = {
  cerveza: { grupo: 'Bebidas', nombre: 'Cerveza', nota: 'Todo se balancea, se ve algo doble y los bordes se emborronan.', receta: colocon },
  chupitos: { grupo: 'Bebidas', nombre: 'Chupitos', nota: 'La sala da vueltas. Al 100 % llega a ponerse boca abajo.', receta: colocon },
  absenta: { grupo: 'Bebidas', nombre: 'Absenta', nota: 'Salen vasos que no existen y se cruzan con los de verdad. Y todo se ve verde.', receta: colocon },
  cafe: { grupo: 'Bebidas', nombre: 'Café', nota: 'Te tiembla el pulso y la vista late con el corazón.', receta: colocon },

  setas: { grupo: 'Drogas', nombre: 'Setas', nota: 'La mesa respira y se ondula, los colores giran y todo deja rastro.', receta: colocon },
  somnifero: { grupo: 'Drogas', nombre: 'Somnífero', nota: 'Se te cierran los ojos. Desde el 70 %, del todo durante un instante.', receta: colocon },
  pastilla: { grupo: 'Drogas', nombre: 'Pastilla', nota: 'La imagen llega a tirones y la luz deslumbra.', receta: colocon },

  humo: { grupo: 'En el bar', nombre: 'Humo', nota: 'Nubes de humo de puro pasan por encima de la mesa.',
    receta(o, f) { o.humo = max(o.humo, f); } },
  salpicadura: { grupo: 'En el bar', nombre: 'Salpicadura', nota: 'Te tiran una cerveza encima: las gotas resbalan y deforman lo de detrás.',
    receta(o, f) { o.gotas = max(o.gotas, f); } },
  gafas: { grupo: 'En el bar', nombre: 'Gafas rotas', nota: 'Cada trozo de cristal enseña la mesa un poco movida.',
    receta(o, f) { o.grieta = max(o.grieta, f); } },
  flash: { grupo: 'En el bar', nombre: 'Foto con flash', nota: 'Un fogonazo cada 5 segundos, y te queda la mancha en la vista.',
    receta(o, f, t) {
      const n = floor(t / FLASH), x = t - n * FLASH;
      o.flash = max(o.flash, min(f * 1.3, 1) * smoothstep(x, 0, 0.03) * exp(-max(x - 0.06, 0) / 0.16));
      for (let i = 0; i < 3 && i <= n; i++) o.manchas[i].set((azar(n - i) - 0.5) * 0.42, -0.10 - 0.16 * azar(n - i + 50), f * exp(-(x + i * FLASH) / 2.6)); } },
  apagones: { grupo: 'En el bar', nombre: 'Apagones', nota: 'La lámpara falla y te quedas a oscuras a ratos.',
    receta(o, f, t) { o.luz *= lerp(1, claves(LUCES, t % 8), min(f * 1.15, 0.985)); } },
  linterna: { grupo: 'En el bar', nombre: 'Linterna', nota: 'Solo ves lo que tienes cerca del ratón. Más fuerza, círculo más pequeño.',
    receta(o, f) { o.linterna = max(o.linterna, min(f * 4, 1)); o.radio = min(o.radio, lerp(0.34, 0.10, f)); } },

  ...ESTORBOS,                                      // los que no marean
};

// three pinta el fondo sin pasarlo por la curva de tonos (ACES), pero el último dibujo se la aplica a todo. Para que el bar no cambie de brillo
// al ponerse o quitarse un efecto, en la textura el fondo va con la curva deshecha de antemano: se pide con la intensidad en negativo
const FONDO = THREE.ShaderLib.backgroundCube;
FONDO.fragmentShader = FONDO.fragmentShader.replace('void main() {', `
vec3 deshacer(vec3 c) {
  vec3 y = clamp(inverse(mat3(1.60475, -.10208, -.00327, -.53108, 1.10813, -.07276, -.07367, -.00605, 1.07602)) * min(c, .97), 0., .97);
  vec3 a = 1. - .983729 * y, b = .0245786 - .432951 * y;
  y = (sqrt(b * b + 4. * a * (.000090537 + .238081 * y)) - b) / (2. * a);
  return inverse(mat3(.59719, .07600, .02840, .35458, .90834, .13383, .04823, .01566, .83777)) * y * .6;
}
void main() {`).replace('#include <tonemapping_fragment>', 'if (backgroundIntensity < 0.) gl_FragColor.rgb = deshacer(-gl_FragColor.rgb);\n#include <tonemapping_fragment>');

const NUMEROS = ['separa', 'triple', 'borde', 'borroso', 'onda', 'matiz', 'color', 'verde', 'gris', 'tunel', 'parpados', 'brillo', 'humo', 'gotas', 'grieta', 'flash', 'luz', 'linterna', 'radio'];
const VERTICE = 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }';
// Mezcla la imagen con la de antes: entera, o a trozos cuadrados que se quedan congelados un rato
const RASTRO = `varying vec2 vUv; uniform sampler2D ahora, antes; uniform float queda, bloques, ancho, t; ${RUIDO}
void main() {
  vec2 lado = vec2(ancho, 1.) * 13., b = floor(vUv * lado); float q = queda, l = 0.; vec2 u = vUv;
  if (bloques > 0.) {
    float n = floor(t * 3.2 + 4. * az(b + .5));
    if (az(b + n * 7.31) < bloques * .86) q = 1.;
    else if (az(b + n * 3.17 + 40.) < bloques * .55) { u = (floor(vUv * lado * 6.) + .5) / (lado * 6.); l = 3.; }       // y otros llegan a cuadros
  }
  gl_FragColor = mix(textureLod(ahora, u, l), textureLod(antes, vUv, 0.), q);
}`;
const ESTROPEA = `
varying vec2 vUv;
uniform sampler2D imagen;
uniform vec2 medida, raton;                         // tamaño en píxeles; ratón, como p
uniform float t, ${NUMEROS.join(', ')};
uniform vec3 manchas[3];
${RUIDO}${MIRA}

// Cristal roto: trozos alargados alrededor del golpe. xy: cuánto se mueve la imagen; z: distancia a la raja; w: brillo del trozo
vec4 cristal(vec2 p) {
  const float N = 13.;
  vec2 c = p - vec2(.05, -.08);
  float r = length(c);
  vec2 q = vec2((atan(c.y, c.x) / 6.28318 + .5) * N, log(r + .012) * 1.7), n = floor(q), f = fract(q), cerca, de;
  float m = 9.;
  for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
    vec2 g = vec2(i, j), id = vec2(mod(n.x + g.x, N), n.y + g.y), d = g + az2(id + 3.1) * .9 + .05 - f;
    if (dot(d, d) < m) { m = dot(d, d); cerca = d; de = id; }
  }
  float raja = 9.;
  for (int j = -2; j <= 2; j++) for (int i = -2; i <= 2; i++) {
    vec2 g = vec2(i, j), id = vec2(mod(n.x + g.x, N), n.y + g.y), d = g + az2(id + 3.1) * .9 + .05 - f;
    if (dot(d - cerca, d - cerca) > .0001) raja = min(raja, dot(.5 * (d + cerca), normalize(d - cerca)));
  }
  return vec4((az2(de + 11.) - .5) * .13 * smoothstep(0., .12, r), raja * (r + .012) * .5, az(de + 5.));
}

// Gotas que resbalan. xy: cuánto deforman; z: si hay gota; w: brillo
vec4 gotas_(vec2 p, float n, float semilla, float cuantas) {
  float col = floor(p.x * n), v = mix(.03, .16, az(vec2(col, semilla)));
  float baja = t * v + .03 * sin(t * 1.7 + col * 2.) + az(vec2(col, semilla + 1.)) * 9.;
  vec2 q = vec2(p.x * n, (p.y + baja) * n * .55), id = floor(q), h = az2(id + semilla);
  if (az(id + semilla + 9.) > cuantas) return vec4(0.);
  float R = mix(.13, .34, h.y * h.y);
  vec2 d = (fract(q) - vec2(mix(R, 1. - R, h.x), .32)) * vec2(1., 1. / .55);
  d.x += (ruido(p * 26. + id) - .5) * .10 * R / .2;
  float ancho = 1. + .9 * smoothstep(0., 2.2 * R, d.y);                     // más estrecha por arriba
  float k = length(vec2(d.x * ancho, d.y * (d.y > 0. ? .72 : 1.))) / R, dentro = smoothstep(1., .9, k);
  float reguero = smoothstep(R * .42, R * .15, abs(d.x)) * smoothstep(0., .2, d.y) * smoothstep(1.1, .3, d.y) * .5;     // la marca que deja por encima
  return vec4(-d / n * (1.5 * dentro * k + .5 * reguero), max(dentro, reguero), dentro * (.8 * smoothstep(.22, .05, length(d / R - vec2(-.32, .34))) + .35 * smoothstep(.55, .95, k) * smoothstep(.1, -.8, d.y / R) - .22 * smoothstep(.75, 1., k)));
}
// La cerveza que escurre por delante. xy: cuánto deforma; z: si la hay; w: espuma del borde
vec4 cortina(vec2 p) {
  vec2 c = p * vec2(2.6, 1.0) + vec2(0., t * .10), e = vec2(.03, 0.);
  float h = nube(c), corte = .66 - .20 * gotas, hay = smoothstep(corte, corte + .035, h);
  return vec4(vec2(nube(c + e.xy) - h, nube(c + e.yx) - h) * 1.1 * hay, hay, smoothstep(corte - .012, corte + .006, h) * smoothstep(corte + .02 + .05 * ruido(p * 7.), corte, h) * (.8 + .2 * ruido(p * 70.)));
}

void main() {
  vec2 p = (vUv - .5) * vec2(medida.x / medida.y, 1.), q = p;
  float lejos = length(p);
  vec4 roto = vec4(0., 0., 1., .5), agua = vec4(0.), cae = vec4(0.);
  if (grieta > 0.) { roto = cristal(p); q += roto.xy * grieta; }
  if (gotas > 0.) {
    agua = gotas_(p, 4., 1., .25 + .6 * gotas); if (agua.z < .3) { vec4 b = gotas_(p + 3.7, 10., 21., .15 + .4 * gotas); if (b.z > agua.z) agua = b; }
    cae = cortina(p); q += agua.xy + cae.xy;
  }
  if (onda > 0.) {
    q += onda * vec2(.017 * sin(q.y * 11. + t * 1.4) + .010 * sin(q.y * 23. - t * 2.1 + q.x * 6.), .017 * sin(q.x * 9. - t * 1.2) + .010 * sin(q.x * 19. + t * 1.9));
    q *= 1. + onda * .07 * sin(lejos * 11. - t * 2.2);
  }
  float r = borroso + borde * smoothstep(.12, .75, lejos) + brillo * .0015 + (gotas > 0. ? .003 * gotas + .010 * cae.z * (1. - agua.z) : 0.);
  vec3 c;
  if (separa > .0005) {
    vec2 d = vec2(separa, separa * .10);
    c = mira(q + d, r) + mira(q - d, r);
    c = triple > 0. ? mix(c * .5, (c + mira(q, r) * 1.15) / 3.15, triple) : c * .5;
  } else c = mira(q, r);

  c *= luz;
  if (linterna > 0.) c *= mix(1., .012 + 1.25 * smoothstep(radio, radio * .45, distance(p, raton)), linterna);
  if (brillo > 0.) c = c * (1. + .9 * brillo) + brillo * 1.1 * mira(q, .11);
  gl_FragColor = vec4(c, 1.);
  #include <tonemapping_fragment>
  c = gl_FragColor.rgb;

  float gris_ = dot(c, vec3(.2126, .7152, .0722));
  c = mix(c, vec3(gris_), min(gris, 1.));
  if (color > 0.) c = max(mix(vec3(gris_), c, 1. + color), 0.);
  if (matiz > 0.) {                                 // gira los colores alrededor del gris
    float a = matiz * (2.4 * sin(t * .55) + 2.2 * sin(lejos * 5. - t * .9)); vec3 k = vec3(.57735);
    c = max(c * cos(a) + cross(k, c) * sin(a) + k * dot(k, c) * (1. - cos(a)), 0.);
  }
  c = mix(c, vec3(gris_ * .55, gris_ * 1.25, gris_ * .5) + c * vec3(.15, .3, .1), min(verde, 1.));
  if (gotas > 0.) {
    c = mix(c, c * vec3(1.05, .78, .30) + vec3(.16, .085, .008), max(cae.z * .85, agua.z * .55));
    c = mix(c, vec3(.78, .66, .43), cae.w * .8) + agua.w * vec3(.60, .54, .42);
  }
  if (grieta > 0.) {
    float raya = smoothstep(.0030 * (.35 + ruido(p * 9.)), .0003, roto.z) * (.35 + .65 * ruido(p * 21. + 4.)) * min(grieta * 2., 1.);
    c = mix(c * (1. + (roto.w - .5) * .5 * grieta), vec3(.62, .68, .68), raya * .8);
    c = mix(c, vec3(.75), .8 * min(grieta * 2., 1.) * smoothstep(.022, .004, length(p - vec2(.05, -.08)) + .012 * ruido(p * 90.)));
  }
  if (humo > 0.) {
    vec2 h = p * 1.7 + vec2(t * .07, -t * .05), w = vec2(nube(h + t * .04), nube(h + 5.2 - t * .05));
    float n = nube(h + 2.1 * w + vec2(-t * .03, 0.)), pasa = .5 + .5 * sin(t * .45 + 3. * ruido(vec2(t * .2, 1.)));
    float m = .42 * min(humo, .7) + .16 * max(humo - .7, 0.), a = smoothstep(.72 - m - .10 * pasa, 1.02 - m, n) * (1. - .35 * smoothstep(.1, .5, p.y));
    c = mix(c, mix(vec3(.13, .12, .11), vec3(.50, .46, .40), n * n * 1.5), min(a * (.45 + .75 * humo), .95));
  }
  c *= mix(1., smoothstep(.72, .14, lejos), min(tunel, 1.));
  for (int i = 0; i < 3; i++) if (manchas[i].z > .01) {
    float b = manchas[i].z * 1.5 * exp(-pow(distance(p, manchas[i].xy) / .19, 4.));
    c = mix(c, mix(vec3(.13, .30, .22), vec3(.05, .01, .09), smoothstep(.2, .8, b)), min(b * 1.25, .97));
  }
  c = mix(c, vec3(1.), flash);
  if (parpados > 0.) {
    float a = 1. - parpados, x = p.x * medida.y / medida.x * 2., suave = .05 + .10 * parpados;
    float arriba = mix(-.16, .66, a) - .17 * x * x * a, abajo = mix(-.16, -.66, a) + .13 * x * x * a;
    c *= (1. - smoothstep(arriba - suave, arriba + suave * .3, p.y)) * smoothstep(abajo - suave * .3, abajo + suave, p.y) * (1. - smoothstep(.9, 1., parpados));
  }
  gl_FragColor = vec4(c, 1.);
  #include <colorspace_fragment>
}`;

// Los que solo añaden cosas a la escena, sin tocar la imagen: con esos no hace falta dibujarla aparte y volverla a pasar
const deEscena = k => !['receta', 'mira', 'pinta'].some(que => EFECTOS[k][que]);

export class Efectos {
  // mundo: { escena, bar, trile }, lo que tocan los estorbos
  constructor(renderer, mundo) {
    this.renderer = renderer;
    this.fuerza = Object.fromEntries(Object.keys(EFECTOS).map(k => [k, 0]));
    this.copa = null;                               // lo que te has bebido: { clave, fuerza }. Aparte, para no tocar las barras del panel
    this.sorpresa = null;                           // lo que pasa en esta ronda sin que lo pidas: { clave, fuerza, abierta (si se puede notar), ... }
    this.reloj = {};                                // segundos que lleva cada uno
    this.nota = 1;                                  // cuánto se notan ahora (0 a 1), y cuánto se tienen que notar
    this.meta = 1;
    this.t = this.espera = 0;
    this.alOir = () => {};                          // (qué, cuánto se nota): lo que se oye de lo que has tomado. Lo pone mundo.js
    this.aCiegas = false;                           // tienes los ojos tan cerrados que no ves la mesa
    this.ensayo = null;                             // estorbos que hay que probar en el próximo dibujo sin que se noten
    this.imagen = this.tapado = null;               // la escena (y los dos turnos del rastro), y con los estorbos encima
    this.raton = new THREE.Vector2(0, -0.2);
    this.estorbos = new Estorbos(mundo, this.raton);
    addEventListener('pointermove', e => this.apunta(e));
    addEventListener('pointerdown', e => this.apunta(e));
  }

  punto(e, sale = new THREE.Vector2()) { return sale.set((e.clientX - innerWidth / 2) / innerHeight, 0.5 - e.clientY / innerHeight); }
  apunta(e) {
    if (e.type === 'pointerdown' && e.pointerType === 'touch') this.estorbos.mundo.apoya = true;
    this.punto(e, this.raton);
  }
  get hay() { return !!this.copa || !!this.sorpresa || Object.values(this.fuerza).some(f => f > 0); }
  get puestos() { return Object.fromEntries(Object.keys(EFECTOS).map(k => [k, this.cuanto(k)]).filter(([, f]) => f > 0)); }
  cuanto(clave) {
    let f = this.fuerza[clave];
    for (const x of [this.copa, this.sorpresa]) if (x?.clave === clave) f = max(f, x.fuerza);
    if (clave === 'fantasmas') for (const k in INVITACIONES) f = max(f, this.cuanto(k) * INVITACIONES[k].fantasmas);
    return min(f, 1);
  }

  // Empieza a notarse, si no se notaba ya
  estrenar(clave) {
    if (this.cuanto(clave)) return;
    this.reloj[clave] = 0;
    this.hipo = 1 + 1.5 * Math.random();            // en qué segundo toca el siguiente
    this.vistos = false;                            // si ya ha salido algún vaso fantasma
  }
  poner(clave, f) {
    this.estrenar(clave);
    this.fuerza[clave] = f;
    if (!this.hay) this.soltar();
  }

  beber(clave, fuerza) {
    this.estrenar(clave);
    this.copa = { clave, fuerza };
  }
  // La sorpresa de la ronda. No se nota hasta que se ponga abierta a true, y se acaba sola cuando toca elegir vaso
  sorprender(clave, datos) { this.sorpresa = { clave, abierta: false, ...datos }; }
  despejar() {
    this.copa = this.sorpresa = null;
    if (!this.hay) this.soltar();
  }
  // Gafas empañadas: qué parte de la mesa se ve limpia, o de donde apunta un dedo o el ratón
  limpias(e) { return this.estorbos.hechos.vaho && this.cuanto('vaho') ? this.estorbos.hechos.vaho.limpias(e && this.punto(e)) : 1; }

  // Lo deprisa que se están limpiando ahora mismo, en altos de la pantalla por segundo
  get frota() { return this.cuanto('vaho') ? (this.estorbos.hechos.vaho?.frota() ?? 0) * this.nota : 0; }

  // Lo que se oye de una cosa que has tomado. de y a: los segundos que llevaba en el fotograma anterior y los que lleva ahora
  oye(b, f, de, a) {
    const nota = min(2 * f, 1), ritmo = 2.1, golpe = t => floor(t * ritmo - 0.06);      // el corazón, a la vez que late la vista
    if (b.latido && golpe(a) > golpe(de)) this.alOir('latido', nota * min(b.latido, 1));
    if (b.sueno && de < 1.4 && a >= 1.4) this.alOir('bostezo', nota);                    // la primera vez que se cierran los ojos
    if ((b.balanceo || b.vueltas) && a > this.hipo) { this.alOir('hipo', nota); this.hipo = a + 5 + 6 * Math.random(); }
    if (b.fantasmas && !this.vistos && this.estorbos.hechos.fantasmas?.salen()) { this.vistos = true; this.alOir('fantasma', nota); }
  }

  // Solo lo que esas añaden a la escena, cuando no hay nada más puesto (se dibuja sin textura; mira dibujar)
  calentarEscena(escena, camara, claves) {
    for (const k of claves) this.estorbos.hecho(k);
    this.renderer.setRenderTarget(null);
    return this.renderer.compileAsync(escena, camara);
  }

  // Prepara los programas de la tarjeta gráfica antes de que hagan falta, para que el primer trago no dé un tirón. Y esos estorbos, si se le piden
  async calentar(escena, camara, claves = []) {
    const r = this.renderer;
    this.preparar();
    for (const k of claves) this.estorbos.hecho(k);
    const listos = [], tapa = this.estorbos.dibujo(claves);
    for (const [destino, material] of [[this.imagen, null], [this.turnos[0], this.rastro], ...(tapa ? [[this.turnos[0], tapa]] : []), [null, this.final]]) {
      r.setRenderTarget(destino);
      if (material) this.plano.material = material;
      listos.push(material ? r.compileAsync(this.hoja, this.ojo) : r.compileAsync(escena, camara));
    }
    r.setRenderTarget(null);
    await Promise.all(listos);
    this.ensayo = this.imagen && claves;            // y un dibujo entero sin nada que se note: algunas tarjetas no acaban de prepararse hasta que dibujan
  }

  // ---------- Al abrir el juego ----------
  // El primer dibujo, a trozos: de una vez, la página se quedaba parada de dos a seis segundos. Primero los programas, luego las imágenes y después cada cosa sola.
  // encima: lo que se dibuja sobre la escena, cada cosa con su escena y su camara. avance: se le dice por dónde va, de 0 a 1
  async primerDibujo(escena, camara, encima, avance) {
    const r = this.renderer, cosas = [], imagenes = new Set(), turno = () => new Promise(ok => setTimeout(ok, 0));
    let desde = performance.now();
    const respira = async u => { avance(u); if (performance.now() - desde > 12) { await turno(); desde = performance.now(); } };
    if (this.enParalelo) await Promise.all([r.compileAsync(escena, camara), ...encima.map(x => r.compileAsync(x.escena, x.camara))]);      // en Firefox pararía la página: ahí se hacen de uno en uno, abajo
    escena.traverse(o => {
      if (!o.material) return;
      cosas.push([o, o.layers.mask]);
      for (const m of [o.material].flat()) for (const v of Object.values(m)) if (v?.isTexture && v.image) imagenes.add(v);
    });
    let i = 0;
    for (const t of imagenes) { r.initTexture(t); await respira(0.2 + 0.2 * ++i / imagenes.size); }
    for (const [o] of cosas) o.layers.mask = 0;
    try {
      i = 0;
      for (const [o, capa] of cosas) { o.layers.mask = capa; r.render(escena, camara); await respira(0.4 + 0.55 * ++i / cosas.length); }
    } finally { for (const [o, capa] of cosas) o.layers.mask = capa; }
  }

  // Y en Firefox, algo más:
  // Casi todos los navegadores preparan los programas aparte, sin parar el juego. Firefox no: la primera vez que hacía falta algo se quedaba parado hasta dos segundos y medio
  get enParalelo() { return !!this.renderer.getContext().getExtension('KHR_parallel_shader_compile'); }

  // Así que ahí se prepara todo lo que puede hacer falta en una partida (los efectos y lo que se añade a la escena, sueltas) con el juego aún parado.
  // Va de uno en uno, para que entretanto el menú responda, y sin pasar de tope segundos: lo que falte se preparará cuando toque
  async calentarPorPartes(escena, camara, sueltas, tope = 8) {
    const r = this.renderer, acaba = performance.now() + tope * 1000, vistos = new Set();
    const nuevos = de => { const l = []; de.traverse(o => { if (o.material && !vistos.has(o.material)) { vistos.add(o.material); l.push(o); } }); return l; };
    let hechos = 0;
    // Tras cada paso; solo espera si ha preparado algo. Devuelve si queda tiempo
    const turno = async () => { const van = r.info.programs.length; if (van !== hechos) { hechos = van; await new Promise(ok => setTimeout(ok, 0)); } return performance.now() < acaba; };
    this.preparar();
    // primero, los efectos, que son los que más tardan: cada cosa de la escena, sola, y luego lo que se le hace a la imagen
    const todos = [], capas = l => { for (const o of l) [o.layers.mask, o.capa] = [o.capa, o.layers.mask]; };
    this.estorbos.hecho('fantasmas');
    const papeles = this.estorbos.hecho('confeti').malla;      // el confeti del final se dibuja sin efectos: se prepara con las sueltas
    escena.remove(papeles);
    escena.add(...sueltas);
    escena.traverse(o => { if (o.material) { todos.push(o); o.capa = 0; } });
    let queda = true;
    for (const o of nuevos(escena)) if (queda) {
      const demas = todos.filter(x => x !== o);
      capas(demas);
      r.setRenderTarget(this.imagen); r.render(escena, camara); r.setRenderTarget(null);
      capas(demas);
      queda = await turno();
    }
    for (const o of todos) delete o.capa;
    for (const m of [this.rastro, this.estorbos.dibujo(['mirones']), this.estorbos.dibujo(['vaho'])]) if (queda) { this.pasa(m, this.turnos[0]); queda = await turno(); }
    this.estorbos.hecho('fantasmas').guarda();
    if (queda) for (const claves of [['mirones', 'fantasmas'], ['vaho']]) { await this.calentar(escena, camara, claves); this.dibujar(escena, camara, 0); }
    // y las sueltas, sin efectos, que son otros programas
    vistos.clear();
    escena.add(papeles);
    const suyos = [...sueltas.flatMap(nuevos), papeles];
    for (const o of suyos) o.visible = false;
    for (const o of suyos) { o.visible = true; if (queda) { r.render(escena, camara); queda = await turno(); } }
    papeles.visible = false;
    escena.remove(...sueltas);
    this.estorbos.descansa();
    if (!this.hay) this.soltar();
  }

  // Dibuja la escena con los efectos que haya
  dibujar(escena, camara, dt) {
    const r = this.renderer;
    this.nota += (this.meta - this.nota) * (1 - exp(-8 * dt));
    if (Math.abs(this.meta - this.nota) < 0.004) this.nota = this.meta;
    if (this.sorpresa && !this.nota && !this.meta) { this.sorpresa = null; if (!this.hay) this.soltar(); }
    const ensayo = this.ensayo;
    this.ensayo = null;
    this.aCiegas = false;
    if (!ensayo && (!this.hay || !this.nota)) { this.vale = false; this.estorbos.descansa(); return r.render(escena, camara); }
    const puestos = this.puestos;
    if (!ensayo && Object.keys(puestos).every(deEscena)) {
      this.vale = false;
      this.estorbos.mueve(puestos, this.nota, dt, camara, this.sorpresa);
      return r.render(escena, camara);
    }
    this.preparar();
    this.t += dt;
    const o = this.mezcla(dt), u = this.final.uniforms;
    this.aCiegas = o.parpados > 0.6;
    this.estorbos.mueve({ ...Object.fromEntries((ensayo ?? []).map(k => [k, 1e-4])), ...puestos }, this.nota, dt, camara, this.sorpresa);

    this.espera += dt;
    if (!this.vale || !o.congela || this.espera >= o.congela) {        // a tirones: algunos fotogramas repiten la imagen
      this.espera = 0;
      const giro = camara.quaternion.clone(), zoom = camara.zoom;
      camara.rotateY(o.lado); camara.rotateX(o.cabeza); camara.rotateZ(o.rueda);
      camara.zoom = zoom * (1 + o.zoom);
      camara.updateProjectionMatrix();
      r.setRenderTarget(this.imagen);
      escena.backgroundIntensity *= -1;
      r.render(escena, camara);
      escena.backgroundIntensity *= -1;
      camara.quaternion.copy(giro);
      camara.zoom = zoom;
      camara.updateProjectionMatrix();
      camara.updateMatrixWorld();
    }
    let sale = this.imagen;
    const rastro = o.estela > 0.005 || o.bloques > 0;
    if (rastro || ensayo) {
      const [antes, ahora] = this.turnos;
      const m = this.rastro.uniforms;
      m.ahora.value = this.imagen.texture; m.antes.value = antes.texture;
      const sigue = this.vale && this.conRastro;
      m.queda.value = sigue && o.estela > 0.005 ? exp(-dt / o.estela) : 0;
      m.bloques.value = sigue ? o.bloques : 0; m.ancho.value = camara.aspect; m.t.value = this.t;
      this.pasa(this.rastro, ahora);
      this.turnos.reverse();
      sale = ahora;
    }
    this.conRastro = rastro;
    this.vale = true;
    const { comunes } = this.estorbos, dibujo = this.estorbos.dibujo();
    if (dibujo) {
      this.tapado ??= this.lienzo({ depthBuffer: false });
      comunes.imagen.value = sale.texture; comunes.medida.value.copy(u.medida.value);
      this.pasa(dibujo, this.tapado);
      sale = this.tapado;
    }
    for (const k of NUMEROS) u[k].value = o[k];
    u.imagen.value = sale.texture;
    u.t.value = this.t;
    this.pasa(this.final, null);
  }

  // Suma las recetas de los que estén activos
  mezcla(dt) {
    const o = Object.fromEntries(NUMEROS.map(k => [k, 0])), manchas = this.final.uniforms.manchas.value;
    Object.assign(o, { luz: 1, radio: 1, rueda: 0, lado: 0, cabeza: 0, zoom: 0, estela: 0, bloques: 0, congela: 0, manchas });
    for (const m of manchas) m.z = 0;
    for (const k in EFECTOS) {
      const f = this.cuanto(k), b = INVITACIONES[k];
      if (!f) continue;
      const antes = this.reloj[k];
      EFECTOS[k].receta?.(o, f * this.nota, this.reloj[k] += dt * (b?.ritmo ?? 1), b);
      if (b) this.oye(b, f * this.nota, antes, this.reloj[k]);
    }
    return o;
  }

  pasa(material, destino) {
    this.plano.material = material;
    this.renderer.setRenderTarget(destino);
    this.renderer.render(this.hoja, this.ojo);
    this.renderer.setRenderTarget(null);
  }

  // Una textura del tamaño de la pantalla
  lienzo(extra) {
    const { x, y } = this.renderer.getDrawingBufferSize(new THREE.Vector2());
    return new THREE.WebGLRenderTarget(x, y, { type: THREE.HalfFloatType, wrapS: THREE.MirroredRepeatWrapping, wrapT: THREE.MirroredRepeatWrapping, minFilter: THREE.LinearMipmapLinearFilter, generateMipmaps: true, ...extra });
  }

  preparar() {
    const { x, y } = this.renderer.getDrawingBufferSize(new THREE.Vector2());
    if (!this.imagen) {
      this.imagen = this.lienzo({ samples: 4 });
      this.turnos = [this.lienzo({ depthBuffer: false }), this.lienzo({ depthBuffer: false })];
      const u = Object.fromEntries(NUMEROS.map(k => [k, { value: 0 }]));
      this.final ??= new THREE.ShaderMaterial({ vertexShader: VERTICE, fragmentShader: ESTROPEA, depthTest: false, depthWrite: false,
        uniforms: { ...u, t: { value: 0 }, imagen: { value: null }, medida: { value: new THREE.Vector2() }, raton: { value: this.raton }, manchas: { value: [0, 1, 2].map(() => new THREE.Vector3()) } } });
      this.rastro ??= new THREE.ShaderMaterial({ vertexShader: VERTICE, fragmentShader: RASTRO, depthTest: false, depthWrite: false, toneMapped: false,
        uniforms: { ahora: { value: null }, antes: { value: null }, queda: { value: 0 }, bloques: { value: 0 }, ancho: { value: 1 }, t: { value: 0 } } });
      this.hoja ??= new THREE.Scene();
      this.ojo ??= new THREE.OrthographicCamera();
      if (!this.plano) { this.plano = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.final); this.plano.frustumCulled = false; this.hoja.add(this.plano); }
      this.vale = false;
    } else if (this.imagen.width !== x || this.imagen.height !== y) {
      for (const l of this.lienzos) l.setSize(x, y);
      this.vale = false;
    }
    this.final.uniforms.medida.value.set(x, y);
  }

  get lienzos() { return [this.imagen, ...this.turnos ?? [], this.tapado].filter(Boolean); }
  // Sin efectos no se guarda nada en la tarjeta gráfica
  soltar() {
    for (const l of this.lienzos) l.dispose();
    this.imagen = this.turnos = this.tapado = null;
    this.vale = false;
    this.ensayo = null;
  }
}
