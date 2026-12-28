// Estorbos: efectos que empeoran la vista sin marear. Tapan, confunden o quitan detalle, pero ninguno mueve la cámara,
// ni balancea o deforma la imagen entera, ni da fogonazos. Todos se pueden poner en el panel de pruebas, y tres salen también en las partidas:
// los vasos fantasma, con la absenta, y los mirones y las gafas empañadas, de sorpresa. Sin ninguno, no se prepara nada.
// Cada uno es una pieza suelta (para quitarlo, se borra la suya) y lleva lo que le haga falta de esto:
//   receta(o, f)        números para efectos.js, como los demás efectos
//   glsl, mira, pinta   su dibujo: funciones; lo que cambia antes de leer la imagen (p, el punto; r, el desenfoque); y lo que le hace al color c
//   crea(m)             se llama una vez y devuelve { u: datos para su dibujo, mueve(dt, f, nota, s): en cada fotograma, guarda(): al quitarlo }
// f es la fuerza (0 a 1) y nota, cuánto se nota ahora: baja a 0 cuando toca elegir vaso. En el glsl, f * nota es una variable con el nombre del estorbo.
// s solo viene cuando es la sorpresa de una ronda: lo que manda main.js. Sin s, van a su aire.
import * as THREE from 'three';
import { RUIDO, MIRA } from './glsl.js';
import { dibujo, redondo } from './copas.js';

const { sin, cos, abs, exp, floor, ceil, min, max, hypot, atan2, PI, random } = Math;
const { smoothstep, smootherstep, lerp, clamp } = THREE.MathUtils;
const V2 = (...a) => new THREE.Vector2(...a), V3 = (...a) => new THREE.Vector3(...a), V4 = (...a) => new THREE.Vector4(...a);
const lista = (n, hacer) => Array.from({ length: n }, (_, i) => hacer(i));
const entre = (a, b) => a + (b - a) * random(), uno = de => de[floor(random() * de.length)];
const MESA = -0.3413, SITIOS = ['A', 'B', 'C'], RAD = PI / 180;
// Vasos que van por la mesa de un sitio a otro
const enMarcha = ({ sitios, casa }) => SITIOS.filter(s => {
  const p = sitios[s].position, c = casa[s];
  return p.y - c.y < 0.01 && hypot(p.x - c.x, p.z - c.z) > 0.006;
});

export const ESTORBOS = {
  // ---------- Tus ojos ----------
  singafas: { grupo: 'Tus ojos', nombre: 'Sin gafas', nota: 'Lo ves todo borroso, como un miope que se las ha dejado en casa.',
    receta(o, f) { o.borroso += 0.032 * f; } },

  daltonico: { grupo: 'Tus ojos', nombre: 'Daltónico', nota: 'El rojo y el verde se ven casi iguales: los vasos se confunden con el tapete.',
    // sin el cono del rojo (Machado y otros, 2009). Con más fuerza se pierde también el poco color que queda, y vaso y tapete acaban igual de claros
    pinta: `
  vec3 sinRojo = max(mat3(.152286, .114503, -.003882, 1.052583, .786281, -.048116, -.204868, .099216, 1.051998) * c, 0.);
  sinRojo = mix(sinRojo, dot(c, vec3(.18, .75, .07)) * vec3(1.10, 1., .74), smoothstep(.3, 1., daltonico) * .92);
  c = mix(c, sinRojo, min(daltonico * 2.5, 1.));` },

  ciego: { grupo: 'Tus ojos', nombre: 'Punto ciego', nota: 'Donde se cruzan los vasos no ves nada: desaparecen y vuelven a salir.',
    glsl: 'uniform vec3 punto;',                              // centro y radio
    mira: 'float nublado = smoothstep(punto.z, punto.z * .55, distance(p, punto.xy) + (ruido(p * 14.) - .5) * punto.z * .18) * min(ciego * 4., 1.); r += .05 * nublado;',
    // el hueco se rellena con lo que hay alrededor, como hace el cerebro
    pinta: `
  if (nublado > .002) {
    vec4 s = vec4(0.);
    for (int i = 0; i < 16; i++) {                            // de cada punto del borde, más cuanto más cerca
      vec2 b = punto.xy + punto.z * 1.25 * vec2(cos(float(i) * .3927), sin(float(i) * .3927)), d = (p - b) / punto.z;
      s += vec4(textureLod(imagen, b * vec2(medida.y / medida.x, 1.) + .5, log2(punto.z * medida.y * .30)).rgb, 1.) / pow(dot(d, d), 2.5);
    }
    c = mix(c, s.rgb / s.a, nublado);
  }`,
    crea(m) {
      const punto = V3(0, -0.26, 0.1), v = V3();
      let medio = m.trile.casa.B;
      return { u: { punto: { value: punto } }, mueve(dt, f) {
        const van = enMarcha(m.trile);
        if (van.length === 2) medio = v.copy(m.trile.casa[van[0]]).add(m.trile.casa[van[1]]).multiplyScalar(0.5);
        const p = m.enPantalla(medio, 0.045), k = dt ? 1 - exp(-9 * dt) : 1;
        punto.x += (p.x - punto.x) * k; punto.y += (p.y - punto.y) * k;
        punto.z = m.metro * lerp(0.06, 0.20, f);
      } };
    } },

  fantasmas: { grupo: 'Tus ojos', nombre: 'Vasos fantasma', nota: 'De los vasos salen otros que no existen y se meten en el de al lado.',
    crea({ escena, trile }) {
      const copias = lista(3, i => {
        const g = new THREE.Group(), vaso = trile.vasos[i], tapa = new THREE.Mesh(vaso.geometry, new THREE.MeshBasicMaterial({ colorWrite: false }));
        const cuerpo = new THREE.Mesh(vaso.geometry, Object.assign(vaso.material.clone(), { transparent: true, emissiveIntensity: 0 }));
        for (const [o, orden] of [[tapa, 5], [cuerpo, 6]]) {   // primero solo la profundidad: así, medio transparente, no se le ve el interior
          o.position.copy(vaso.position); o.quaternion.copy(vaso.quaternion); o.scale.copy(vaso.scale); o.renderOrder = orden; g.add(o);
        }
        g.scale.setScalar(0.995);                              // un pelo más pequeño: dentro de uno de verdad no se ve
        g.visible = false;
        escena.add(g);
        return { g, cuerpo, u: 1, espera: i * 0.12 };
      });
      const antes = Object.fromEntries(SITIOS.map(s => [s, V3()]));
      let rapidez = 0.9, quietos = 9;
      return {
        mueve(dt, f, nota) {
          const van = enMarcha(trile);
          quietos = van.length ? 0 : quietos + dt;
          for (const s of SITIOS) {                            // van tan deprisa como los de verdad
            const p = trile.sitios[s].position, v = dt ? p.distanceTo(antes[s]) / dt : 0;
            if (van.includes(s) && v < 6) rapidez = max(v, rapidez * exp(-0.5 * dt));
            antes[s].copy(p);
          }
          for (const [i, c] of copias.entries()) {
            if (c.u >= 1 && i < ceil(f * 3) && quietos < 0.5 && !trile.sinTapar && (c.espera -= dt) <= 0) {
              const de = uno(van.length ? van : SITIOS), a = uno(SITIOS.filter(s => s !== de)), largo = trile.casa[de].distanceTo(trile.casa[a]);
              Object.assign(c, { u: 0, de: trile.casa[de], a: trile.casa[a], lado: uno([-1, 1]), dura: max(largo * PI / 2 / max(rapidez * 0.8, 0.4), 0.16), espera: entre(0, 0.5 - 0.42 * f) });
            }
            c.u = min(c.u + (trile.sinTapar ? 2 : 1) * dt / (c.dura ?? 1), 1);        // si va a haber un truco no sale ninguno, y los que estén de camino acaban antes
            c.g.visible = c.u < 1 && nota > 0.02;
            if (!c.g.visible) continue;
            const x = smootherstep(c.u, 0, 1), sale = min(c.u, 1 - c.u) / 0.16;       // los de verdad también dan media vuelta
            c.g.position.lerpVectors(c.de, c.a, (1 - cos(PI * x)) / 2);
            c.g.position.z += c.lado * 0.085 * sin(PI * x);
            c.cuerpo.material.opacity = min(sale, 1) * (0.25 + 0.65 * f) * nota;
          }
        },
        guarda() { for (const c of copias) { c.g.visible = false; c.u = 1; } },
        salen: () => copias.some(c => c.g.visible),
      };
    } },

  // ---------- Por delante ----------
  vaho: { grupo: 'Por delante', nombre: 'Gafas empañadas', nota: 'Límpialas pasando el ratón por encima. Se vuelven a empañar.',
    glsl: 'uniform sampler2D limpio;',
    mira: 'float claro = smoothstep(.12, .50, textureLod(limpio, p * vec2(medida.y / medida.x, 1.) + .5, 0.).r + .30 * (nube(p * 11.) - .5)), empanado = min(vaho * 1.5, 1.) * (1. - claro); r += .026 * empanado;',
    pinta: `
  float gotitas = ruido(p * 300.) * .55 + ruido(p * 130. + 9.) * .45, orilla = 4. * claro * (1. - claro);
  vec3 velo = mira(p, .30) * .85 + vec3(.060, .068, .072);
  c = mix(c, velo * (.80 + .40 * gotitas) * (.92 + .16 * nube(p * 3.)), empanado * (.50 + .36 * vaho));
  c = mix(c, velo * 1.8, orilla * .55 * smoothstep(.62, .80, gotitas) * min(vaho * 2., 1.));`,
    crea(m) {
      const W = 160, H = 90, R = 0.058, SOPLO = 3.4, cuanto = new Float32Array(W * H).fill(1), datos = new Uint8Array(W * H), antes = V2(), boca = V2();
      const limpio = new THREE.DataTexture(datos, W, H, THREE.RedFormat), equis = i => ((i + 0.5) / W - 0.5) * m.ancho, ye = j => (j + 0.5) / H - 0.5;
      limpio.minFilter = limpio.magFilter = THREE.LinearFilter;
      let ola = 0, va = 0;                                     // hasta dónde ha llegado el aliento (0, que aún no ha soplado), y lo deprisa que se frota
      return {
        u: { limpio: { value: limpio } },
        mueve(dt, f, nota, s) {
          if (!ola) {                                          // sale de la boca de Remy y en un momento llega a toda la pantalla
            const p = m.enPantalla(m.trile.enlaces.hueso.Head.getWorldPosition(V3()), 0.05);
            boca.set(clamp(p.x, -m.ancho / 2, m.ancho / 2), p.z > 0 ? clamp(p.y, -0.5, 0.5) : 0.3);
            antes.copy(m.raton);
          }
          const empana = !s || s.abierta, cola = ola - 0.45, seca = dt / (s?.seca ?? lerp(9, 2.6, f));
          if (empana) ola = min(ola + SOPLO * dt, 9);
          for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
            const n = j * W + i;
            if (!empana) { cuanto[n] = min(cuanto[n] + dt / (2 * s.aparta), 1); continue; }      // se desempañan solas (a la mitad ya se ve bien) y luego se vuelven a empañar poco a poco, como lo que limpias
            const d = cola < 3 ? hypot(equis(i) - boca.x, ye(j) - boca.y) : 0;
            cuanto[n] = d > cola ? min(cuanto[n], clamp((d - ola + 0.45) / 0.45, 0, 1)) : max(cuanto[n] - seca, 0);
          }
          const a = antes, b = m.raton, dx = b.x - a.x, dy = b.y - a.y, l2 = dx * dx + dy * dy;
          if (dt) va += ((empana && !m.apoya ? hypot(dx, dy) / dt : 0) - va) * (1 - exp(-20 * dt));       // seguido, aunque el ratón avise menos veces que la pantalla
          if (l2 > 1e-7 && !m.apoya) for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {       // el trazo, del sitio de antes al de ahora
            const x = equis(i) - a.x, y = ye(j) - a.y, k = clamp((x * dx + y * dy) / l2, 0, 1), d = hypot(x - k * dx, y - k * dy);
            if (d < R) cuanto[j * W + i] = max(cuanto[j * W + i], 1 - smoothstep(d, R * 0.55, R));
          }
          m.apoya = false;
          antes.copy(b);
          for (let i = 0; i < cuanto.length; i++) datos[i] = cuanto[i] * 255;
          limpio.needsUpdate = true;
        },
        guarda() { ola = va = 0; cuanto.fill(1); },
        frota: () => va,
        // Qué parte está limpia, en un punto o donde están los vasos
        limpias(p) {
          let bien = 0, son = 0;
          for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
            const x = equis(i), y = ye(j);
            if (p ? hypot(x - p.x, y - p.y) < R : abs(x - m.foco.x) < 0.22 * m.metro && abs(y - m.foco.y) < 0.055 * m.metro) { son++; if (cuanto[j * W + i] > 0.4) bien++; }
          }
          return son ? bien / son : 1;
        },
      };
    } },

  tinta: { grupo: 'Por delante', nombre: 'Tinta de calamar', nota: 'Cada poco te salpica un chorro de tinta, que resbala y se va.',
    glsl: `
uniform vec4 golpes[6];                                       // centro, tamaño y segundos que lleva, más 100 por cada dibujo
// Cuánta tinta hay en d, medido en tamaños de la mancha, y hacia dónde baja: gotas que se juntan al tocarse
vec3 chorro(vec2 d, float h, float edad) {
  vec3 s = vec3(0.);
  float llega = 1. - exp(-edad * 30.);
  for (int i = 0; i < 19; i++) {
    float k = float(i); vec2 z = az2(vec2(k + 1.7, h)); vec2 q, e = vec2(1., 0.); float R, ancho = 1.;
    if (i < 1) { q = d; R = .50; }
    else if (i < 15) {                                        // salpicaduras hacia fuera: cuanto más lejos, más pequeñas
      float a = (k + z.x * 1.6) * .44880, l = mix(.40, 1.55, z.y * z.y) * llega; e = vec2(cos(a), sin(a)); ancho = mix(.62, .85, z.y);
      vec2 w = d - e * l; q = vec2(dot(w, e) * ancho, dot(w, vec2(-e.y, e.x))); R = mix(.215, .022, sqrt(z.y));
    } else {                                                  // y chorretes que bajan
      float largo = (.25 + 1.1 * z.y) * (1. - exp(-edad * .55)); q = d - vec2((z.x - .5) * .95, -.20);
      q.y += clamp(-q.y, 0., largo); R = .075 + .035 * z.y;
    }
    float v = R * R / max(dot(q, q), 1e-4); v *= v;
    vec2 g = -4. * v / max(dot(q, q), 1e-4) * vec2(q.x * ancho, q.y);
    s += vec3(v, g.x * e.x - g.y * e.y, g.x * e.y + g.y * e.x);
  }
  return s;
}`,
    pinta: `
  for (int i = 0; i < 6; i++) if (golpes[i].z > 0.) {
    vec2 d = (p - golpes[i].xy) / golpes[i].z;
    if (dot(d, d) > 7.) continue;
    vec3 s = chorro(d + (ruido(p * 26.) - .5) * .07, floor(golpes[i].w * .01), mod(golpes[i].w, 100.));
    float hay = (s.x - 1.) * min(tinta * 6., 1.), hondo = 1. - exp(-max(hay, 0.) * .55);
    if (hay < 0.) continue;
    vec3 n = normalize(vec3(-s.yz * exp(-hay * .9) * .22, 1.));
    c *= exp(-hondo * vec3(4.6, 6.6, 9.4));
    c += vec3(.0035, .0040, .0070) * hondo;
    c += smoothstep(0., .25, hondo) * (vec3(1., .86, .66) * 1.1 * pow(max(dot(n, normalize(vec3(-.45, .72, .55))), 0.), 70.) + vec3(.30, .38, .42) * .22 * pow(max(dot(n, normalize(vec3(.70, .25, .45))), 0.), 14.));
  }`,
    crea(m) {
      const golpes = lista(6, () => V4()), CADA = 1.15, DURA = 6.2;
      let t = 0, n = -1;
      const manchas = [];
      return { u: { golpes: { value: golpes } }, mueve(dt, f) {
        t += dt;
        while (floor(t / CADA) > n) {
          n++;
          if (manchas.length && random() > 0.30 + 0.55 * f) continue;            // más fuerza, más a menudo
          manchas.push({ x: entre(-0.27, 0.27), y: entre(-0.05, 0.13), s: entre(0.75, 1.2), de: t, forma: 1 + floor(random() * 90) });
        }
        while (manchas.length && t - manchas[0].de > DURA) manchas.shift();
        for (let i = 0; i < 6; i++) {
          const q = manchas[manchas.length - 1 - i];
          if (!q) { golpes[i].z = 0; continue; }
          const x = t - q.de, seva = 1 - smoothstep(x, DURA - 1.6, DURA);          // al final encoge, hasta que no queda nada
          golpes[i].set(m.foco.x + q.x * m.metro, m.foco.y + (q.y - 0.011 * x) * m.metro, q.s * lerp(0.05, 0.145, f) * m.metro * (0.35 + 0.65 * min(x / 0.07, 1)) * seva, x + 100 * q.forma);
        }
      }, guarda() { manchas.length = 0; n = -1; t = 0; } };
    } },

  moscas: { grupo: 'Por delante', nombre: 'Moscas', nota: 'Se te posan en las gafas y se pasean por delante de los vasos.',
    glsl: 'uniform vec4 moscas_[8]; uniform vec2 porte[8]; uniform sampler2D bicho;',          // sitio, ángulo y dibujo; tamaño y opacidad
    pinta: `
  for (int i = 0; i < 8; i++) if (porte[i].y > 0.) {
    vec2 d = p - moscas_[i].xy; float a = moscas_[i].z, co = cos(a), se = sin(a);
    d = vec2(d.x * co + d.y * se, d.y * co - d.x * se) / porte[i].x;
    if (max(abs(d.x), abs(d.y)) > .5) continue;
    vec4 b = textureLod(bicho, vec2((d.x + .5 + moscas_[i].w) * .25, d.y + .5), log2(256. / (porte[i].x * medida.y)) + .6);
    c = mix(c, b.rgb * .55, b.a * porte[i].y);
  }`,
    crea(m) {
      const N = 8, sitio = lista(N, () => V4(0, 9, 0, 0)), porte = lista(N, () => V2()), bichos = lista(N, i => ({ que: 'fuera', x: 0, y: 9, a: 0, t: 0.18 * i, s: entre(0.85, 1.2), pasos: 0 }));
      const cerca = () => ({ x: m.foco.x + entre(-0.21, 0.21) * m.metro, y: m.foco.y + entre(-0.08, 0.09) * m.metro });
      const lejos = () => { const a = entre(0, 2 * PI); return { x: (m.ancho / 2 + 0.15) * cos(a) * 1.3, y: 0.75 * sin(a) }; };
      const vuela = (b, a) => { const q = entre(-0.22, 0.22); Object.assign(b, { que: 'vuela', de: { x: b.x, y: b.y }, a_: a, por: { x: (b.x + a.x) / 2 + q, y: (b.y + a.y) / 2 + 0.22 - Math.abs(q) }, dura: 0.30 + 0.45 * hypot(b.x - a.x, b.y - a.y), t: 0 }); };
      const descansa = b => Object.assign(b, random() < 0.45 ? { que: 'quieta', t: entre(0.15, 0.9) } : random() < 0.4 ? { que: 'gira', t: entre(0.06, 0.16), gira: entre(6, 14) * uno([-1, 1]) } : { que: 'anda', t: entre(0.2, 0.7), v: entre(0.10, 0.24), gira: entre(-1.6, 1.6) });
      return { u: { moscas_: { value: sitio }, porte: { value: porte }, bicho: { value: mosca() } }, mueve(dt, f, nota) {
        const cuantas = ceil(f * N);
        for (const [i, b] of bichos.entries()) {
          b.t += b.que === 'vuela' ? dt / b.dura : -dt;
          if (b.que === 'fuera') { if (i < cuantas && b.t <= 0) { Object.assign(b, lejos()); vuela(b, cerca()); b.quedan = entre(2.5, 7); } }
          else if (b.que === 'vuela') {
            const u = min(b.t, 1), w = u * (2 - u), x = b.x, y = b.y;
            for (const e of ['x', 'y']) b[e] = lerp(lerp(b.de[e], b.por[e], w), lerp(b.por[e], b.a_[e], w), w);
            if (hypot(b.x - x, b.y - y) > 1e-5) b.a = atan2(b.y - y, b.x - x);
            if (u === 1) { if (b.seva) { b.que = 'fuera'; b.seva = false; b.t = entre(0.1, 1); } else descansa(b); }
          } else {
            b.quedan -= dt;
            if (b.que !== 'quieta') b.a += b.gira * dt;
            if (b.que === 'anda') { b.x += cos(b.a) * b.v * dt; b.y += sin(b.a) * b.v * dt; b.pasos += dt * b.v * 90; }
            if (i >= cuantas) { b.seva = true; vuela(b, lejos()); }
            else if (b.quedan <= 0 || hypot(b.x - m.foco.x, (b.y - m.foco.y) * 2) > 0.30 * m.metro) { b.quedan = entre(2.5, 7); vuela(b, cerca()); }
            else if (b.t <= 0) descansa(b);
          }
          sitio[i].set(b.x, b.y, b.a, b.que === 'vuela' ? 2 + floor(b.t * b.dura * 40) % 2 : b.que === 'quieta' ? 0 : floor(b.que === 'gira' ? b.t * 25 : b.pasos) % 2);
          porte[i].set(lerp(0.13, 0.24, f) * b.s * (b.que === 'vuela' ? 1 + 0.35 * sin(PI * min(b.t, 1)) : 1), b.que === 'fuera' ? 0 : nota);
        }
      }, guarda() { bichos.forEach((b, i) => Object.assign(b, { que: 'fuera', t: 0.18 * i, seva: false })); } };
    } },

  mirones: { grupo: 'Por delante', nombre: 'Mirones', nota: 'La gente se te pone delante. Gira la cámara para ver por un lado.',
    glsl: `
uniform vec4 gente[2];                                        // centro de la cabeza, su alto y quién es
float elipse(vec2 p, vec2 c, vec2 r) { p = (p - c) / r; float l = length(p); return l * (l - 1.) / max(length(p / r), 1e-4); }
float une(float a, float b, float k) { float h = clamp(.5 + .5 * (b - a) / k, 0., 1.); return mix(b, a, h) - k * h * (1. - h); }
// Cabeza y hombros por detrás, en altos de cabeza. x: distancia al borde (dentro, negativa); y: 0 piel, 1 pelo o gorro, 2 ropa
vec2 nuca(vec2 p, float quien) {
  vec2 q = vec2(abs(p.x), p.y);
  float craneo = une(elipse(p, vec2(0., .07), vec2(.365, .42)), elipse(p, vec2(0., -.17), vec2(.315, .33)), .06);
  float piel = min(craneo, elipse(q, vec2(.372, -.07), vec2(.052, .108)));
  piel = une(piel, max(q.x - .20 - .16 * smoothstep(-.44, -.84, p.y), abs(p.y + .60) - .34), .05);
  float ropa = elipse(p, vec2(0., -1.45), vec2(1.16, .74)), pelo;
  if (quien < .5) pelo = max(craneo - .010, p.y + .06 - .34 * q.x * q.x);                                                            // calvo por arriba
  else if (quien < 1.5) pelo = min(min(max(craneo - .035, -.36 - p.y + .9 * q.x * q.x), elipse(p, vec2(.01, .56), vec2(.185, .155))), elipse(q, vec2(.33, -.02), vec2(.07, .20)));     // moño
  else if (quien < 2.5) { vec2 g = p - vec2(.05, .35); g = vec2(g.x * .97 + g.y * .24, g.y * .97 - g.x * .24); pelo = min(min(une(elipse(g, vec2(.03, .0), vec2(.455, .185)), elipse(g, vec2(-.10, .05), vec2(.30, .17)), .06), max(abs(g.x + .06) - .015, abs(g.y - .235) - .035)), max(craneo - .018, abs(p.y - .02) - .25)); }      // boina
  else pelo = elipse(p, vec2(0., .10), vec2(.56, .57)) - .055 * ruido(p * 13. + quien) - .02 * ruido(p * 31.);                                              // rizos
  return pelo < min(piel, ropa) || pelo < 0. ? vec2(min(pelo, min(piel, ropa)), 1.) : ropa < piel ? vec2(ropa, 2.) : vec2(piel, 0.);
}`,
    pinta: `
  for (int i = 0; i < 2; i++) if (gente[i].z > 0.) {
    vec2 d = (p - gente[i].xy) / gente[i].z; float quien = gente[i].w;
    if (d.y > .85 || abs(d.x) > 1.35) continue;
    vec2 s = nuca(d, quien); float e = .012;
    if (s.x > .05) continue;
    vec2 n = vec2(nuca(d + vec2(e, 0.), quien).x, nuca(d + vec2(0., e), quien).x) - s.x; n /= max(length(n), 1e-4);
    float hebras = quien < .5 || quien > 2.5 ? ruido(d * 34.) * .6 + ruido(d * vec2(80., 40.)) * .4 : ruido(vec2(atan(d.x, d.y + .6) * 46., length(d) * 5.) + quien * 7.);
    vec3 tono = s.y < .5 ? vec3(.34, .17, .10) : s.y > 1.5 ? (quien < .5 ? vec3(.10, .13, .17) : quien < 1.5 ? vec3(.20, .05, .06) : quien < 2.5 ? vec3(.12, .13, .09) : vec3(.24, .15, .04))
      : (quien < .5 ? vec3(.075, .060, .048) : quien < 1.5 ? vec3(.19, .075, .028) : quien < 2.5 ? vec3(.055, .065, .095) : vec3(.085, .048, .030)) * (s.y > .5 ? .45 + hebras : 1.);
    float bulto = smoothstep(0., -.30, s.x), canto = smoothstep(-.085, -.004, s.x) * max(dot(n, normalize(vec2(.35, 1.))) * .75 + .25, 0.);
    vec3 cabeza = tono * (.055 + .10 * bulto * (.6 + .4 * d.y)) + (tono * .8 + .05) * vec3(1., .74, .46) * canto * (.75 + .5 * hebras);
    c = mix(c, cabeza, smoothstep(.030, -.022, s.x));
  }`,
    crea(m) {
      const gente = [V4(), V4()], ALTO = 0.256, LEJOS = 0.625, CORONILLA = [0.49, 0.70, 0.56, 0.66];       // metros que mide una cabeza, a qué parte del camino entre el ojo y los vasos está, y hasta dónde llega el pelo de cada uno
      const mirones = gente.map(() => ({ quien: floor(random() * 4), sitio: V3(), paso: V3(), fuera: true, vino: false, lado: 0, lejos: 1, t: 0, fin: 0, entra: 1, sale: 1, queda: 1 })), v = V3();
      // Llega uno. Se te pone delante de donde mires, y ahí se queda aunque gires la cámara: así se puede ver por un lado.
      // Con poca fuerza solo asoma la coronilla, más hacia un lado, y tarda en volver; con toda, te tapa de lleno y casi no descansa
      const llega = (q, i, f, s) => {
        const otro = mirones[1 - i], ox = otro.lado && otro.t < otro.fin ? (m.enPantalla(otro.sitio).x - m.foco.x) / m.metro : 1, juntos = abs(ox) < 0.25, era = q.quien;
        do q.quien = floor(random() * 4); while (q.quien === era || juntos && q.quien === otro.quien);
        const lado = juntos && ox > 0 ? -1 : juntos ? 1 : uno([-1, 1]);                         // si ya hay uno, se pone al otro lado
        const poco = (1 - f) ** 2, tarda = 2.2 * poco;
        const x = lado * (0.10 * poco + (juntos ? max(entre(0.07, 0.15), 0.21 - abs(ox)) : entre(0.02, 0.13))), y = lerp(-0.065, 0.115, f) + entre(-0.01, 0.01);
        q.lejos = m.hondo * LEJOS;
        m.enSala(m.foco.x + m.metro * x, m.foco.y + m.metro * y, q.lejos, q.sitio);              // hasta dónde llega la coronilla
        q.paso.setFromMatrixColumn(m.camara.matrixWorld, 0).multiplyScalar(entre(0.07, 0.15) * (juntos ? lado : uno([-1, 1])) * LEJOS);
        const [entra, sale] = s ? [0.45, 0.4] : [0.75, 0.65], queda = s ? s.queda * entre(0.85, 1.15) : entre(1.8, 3.0) * (0.6 + 0.6 * f);
        Object.assign(q, { t: 0, entra, sale, queda, fin: entra + queda, libre: s ? entre(0.3, 0.8) + tarda : entre(0.5, 1.5) * (1.8 - 1.5 * f), pausa: q.vino ? tarda : 0, vino: true, lado: uno([-1, 1]) });
      };
      return {
        u: { gente: { value: gente } },
        mueve(dt, f, nota, s) {
          for (const [i, q] of mirones.entries()) {
            const viene = s ? s.abierta && i < s.cuantos : !i || f > 0.55;
            q.t += dt;
            if (viene && (q.fuera || q.t > q.fin + q.sale + q.libre)) {
              const espera = q.fuera ? s ? (s.tarda ?? 0) + i * entre(0.1, 0.4) : i * 1.3 : 0;
              llega(q, i, f, s);
              q.t = -espera - (q.fuera && s ? q.pausa : 0);
            } else if (!viene && !q.fuera) {                   // se aparta deprisa; si aún no había asomado, no llega a salir
              if (q.t <= 0) q.lado = 0;
              else if (q.t < q.fin) { q.fin = q.t; q.sale = s?.aparta ?? 0.28; }
            }
            q.fuera = !viene;
            if (s?.quietos) q.fin = max(q.fin, q.t + 0.8);
            const p = m.enPantalla(v.copy(q.sitio).addScaledVector(q.paso, smootherstep(q.t, q.entra + q.queda * 0.4, q.entra + q.queda * 0.4 + 0.6)), 0.001 * sin(q.t * 1.9));
            const deja = smoothstep(p.z / q.lejos, 0.35, 0.65);             // si te acercas mucho a él, se quita
            const sube = q.lado ? (1 - (1 - clamp(q.t / q.entra, 0, 1)) ** 3) * (1 - smootherstep(q.t, q.fin, q.fin + q.sale)) * nota * deja : 0;
            const alto = ALTO * m.lente / max(p.z, 0.1);
            gente[i].set(p.x + 0.29 * alto * q.lado * (1 - sube), lerp(-0.5 - alto * 0.8, p.y - alto * CORONILLA[q.quien], sube), sube > 0.001 && p.z > 0.1 ? alto : 0, q.quien);
          }
        },
        guarda() { for (const q of mirones) { q.fuera = true; q.vino = false; q.lado = 0; } },
      };
    } },

  cuentas: { grupo: 'Por delante', nombre: 'Cortina', nota: 'De cuentas, como la de la puerta del bar. Se abre cuando toca elegir.',
    glsl: `
uniform float abierta;
// Una tira de cuentas: cuenta, arandela o hilo. a: 0, no hay nada
vec4 tira(vec2 p, float n, float paso) {
  float az1 = az(vec2(n, 3.1)), cuelga = .5 - p.y;
  float x = p.x - (n + .5 + .16 * (az1 - .5)) * paso - .0016 * cuelga * sin(t * (.55 + .35 * az1) + n * 1.7);
  float alto = paso * .98, y = p.y / alto + az1 * 9., j = floor(y), v = az(vec2(n, j)), w = (fract(y) - .5) * alto, gordo = paso * mix(.13, .47, cuentas);
  float hilo = smoothstep(.0011, .0004, abs(x));
  vec2 R = vec2(gordo * (v > .86 ? .62 : 1.), min(alto * .44, gordo * (v > .86 ? 1.25 : 1.))), d = vec2(x, w) / R;
  float l = dot(d, d);
  vec2 da = vec2(x, w - sign(w) * alto * .5) / vec2(gordo * .34, alto * .075); float la = dot(da, da);      // arandela de latón entre cuenta y cuenta
  vec4 hay = vec4(.05, .035, .025, hilo);
  if (l < 1.) {
    vec3 N = vec3(d, sqrt(1. - l)); float q = az(vec2(j, n) + 5.);
    vec3 tinte = q < .30 ? vec3(.86, .030, .035) : q < .52 ? vec3(.045, .42, .20) : q < .74 ? vec3(.95, .46, .07) : q < .88 ? vec3(.85, .80, .68) : vec3(.26, .11, .045);
    vec3 dentro = q > .74 ? tinte * (.05 + .20 * smoothstep(-.7, .8, N.y)) : tinte * (.030 + 1.5 * mira(p - N.xy * .055, .006));                                      // cristal: se ve al revés lo de detrás; hueso y madera, no
    vec3 col = dentro * (.35 + .65 * N.z) + tinte * .16 * max(dot(N, normalize(vec3(.3, .8, .5))), 0.);
    col += vec3(1., .86, .66) * .85 * pow(max(dot(N, normalize(vec3(.28, .58, .76))), 0.), 90.) + vec3(.35, .45, .5) * .10 * pow(1. - N.z, 2.) * max(N.x, 0.);
    hay = vec4(col, smoothstep(1., .90, l));
  } else if (la < 1.) hay = vec4(vec3(.42, .25, .07) * (.25 + 1.3 * pow(sqrt(1. - la), 3.)), 1.);
  return hay;
}`,
    pinta: `
  { float paso = .040 * metro, x = p.x - foco.x, corre = abierta * (.5 * medida.x / medida.y + abs(foco.x) + .05);
    if (abs(x) > corre) {                                     // se descorre hacia los dos lados
      vec2 u = vec2(x - sign(x) * corre, p.y); float n = floor(u.x / paso);
      vec4 b = tira(u, n, paso); if (b.a < .99) { float s = u.x / paso - n > .5 ? 1. : -1.; vec4 o = tira(u, n + s, paso); if (o.a > b.a) b = o; }
      c = mix(c, b.rgb, b.a * min(cuentas * 8., 1.));
    } }`,
    crea() {
      const abierta = { value: 1 };
      let echada = 0;
      return { u: { abierta }, mueve(dt, f, nota) { echada = min(echada + dt / 0.6, 1); abierta.value = 1 - smootherstep(min(echada, nota), 0, 1); }, guarda() { echada = 0; } };
    } },

  confeti: { grupo: 'Por delante', nombre: 'Confeti', nota: 'Cae sin parar y se queda un rato en la mesa, entre los vasos.',
    crea(m) {
      const { escena } = m, N = 2400, colores = ['#d3121c', '#d3121c', '#1f7a56', '#1f7a56', '#e8b23a', '#f3ead6', '#2f62c9', '#e4559a'].map(c => new THREE.Color(c));
      const papeles = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.018, 0.027), new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: 0.5 }), N);
      papeles.frustumCulled = false; papeles.castShadow = papeles.receiveShadow = true;
      const suelta = (q, arriba) => Object.assign(q, { x: entre(0, 0.62) * entre(-1, 1), z: entre(-1.30, -0.16), y: arriba ? entre(0.30, 0.42) : entre(MESA, 0.42), v: entre(0.24, 0.42), g: entre(0, 6.3), w: uno([-1, 1]) * entre(3, 8), e: entre(0, 6.3), posado: 0, queda: entre(0.6, 3.5) });
      const trozos = lista(N, i => { papeles.setColorAt(i, uno(colores)); return suelta({}, false); });
      const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), P = V3(), S = V3();
      escena.add(papeles);
      return {
        mueve(dt, f, nota) {
          papeles.visible = nota > 0.01;
          papeles.count = ceil(N * f);
          for (let i = 0; i < papeles.count; i++) {
            const q = trozos[i];
            if (q.y > MESA + 0.001) {                            // baja dando vueltas y se balancea como un papel
              q.g += q.w * dt; q.y = max(q.y - q.v * dt * (1 + 0.45 * sin(q.g * 1.3)), MESA + 0.0006 + i * 1e-6);
              q.x += 0.10 * cos(q.g * 0.8 + q.e) * dt; q.z += 0.08 * sin(q.g * 0.7 + q.e) * dt;
              E.set(q.g, q.e, q.g * 0.6);
            } else { q.posado += dt; E.set(-PI / 2, 0, q.e); if (q.posado > q.queda + 0.3) suelta(q, true); }
            const s = nota * (1 - smoothstep(q.posado, q.queda, q.queda + 0.3)) * smoothstep(P.set(q.x, q.y, q.z).distanceTo(m.camara.position), 0.12, 0.25);
            papeles.setMatrixAt(i, M.compose(P, Q.setFromEuler(E), S.setScalar(s)));
          }
          papeles.instanceMatrix.needsUpdate = true;
        },
        guarda() { papeles.visible = false; },
      };
    } },

  reflejo: { grupo: 'Por delante', nombre: 'Reflejo', nota: 'Un cristal refleja la mesa al revés: ves cada cruce hacia los dos lados.',
    pinta: `
  c = mix(c, mira(vec2(2. * foco.x - p.x, p.y), .0012), .5 * reflejo);
  c += reflejo * vec3(.012, .016, .018) * (smoothstep(.10, .0, abs(fract((p.x + p.y * .6) * .8 + .15) - .5)) + .6 * smoothstep(.03, .0, abs(fract((p.x + p.y * .6) * .8 + .02) - .5)));` },

  // ---------- En una pantalla ----------
  vigilancia: { grupo: 'En una pantalla', nombre: 'Videovigilancia', nota: 'Lo ves por una cámara de seguridad vieja: en gris, con grano y a saltos.',
    receta(o, f) { o.congela = max(o.congela, 0.04 + 0.11 * f); },
    glsl: 'uniform sampler2D rotulo; uniform float tic;',
    mira: 'float cuadro = mix(.0016, .0072, vigilancia); vec2 fino = p; p = (floor(p / cuadro) + .5) * cuadro; r = max(r, cuadro * .55);',
    pinta: `
  { float g = dot(c, vec3(.30, .59, .11)); g = mix(g, .035 + g * .62, vigilancia);
    g += (az(floor(p / cuadro) + tic * 17.) - .5) * vigilancia * (.030 + .22 * g);
    g *= 1. - .22 * vigilancia * step(.5, fract(fino.y / cuadro * .5));
    c = mix(c, g * vec3(.90, 1.06, .97), min(vigilancia * 3., 1.));
    vec2 l = vec2((medida.x / medida.y * .5 - fino.x - .035) / .30, (fino.y + .465) / .075);     // abajo a la derecha
    if (l.x > 0. && l.x < 1. && l.y > 0. && l.y < 1.) c = mix(c, vec3(.62, .70, .64), textureLod(rotulo, vec2(1. - l.x, l.y), 0.).a * min(vigilancia * 3., 1.)); }`,
    crea() {
      let g;
      const rotulo = dibujo(512, 128, c => { g = c; }), tic = { value: 0 }, dos = n => String(n).padStart(2, '0');
      let t = 0, puesto = '';
      return { u: { rotulo: { value: rotulo }, tic }, mueve(dt) {
        t += dt; tic.value = floor(t * 12) % 97;
        const d = new Date(), hora = `${dos(d.getDate())}-${dos(d.getMonth() + 1)}-${d.getFullYear()}  ${dos(d.getHours())}:${dos(d.getMinutes())}:${dos(d.getSeconds())}`;
        if (hora === puesto) return;
        puesto = hora;
        g.clearRect(0, 0, 512, 128);
        g.fillStyle = '#fff'; g.textAlign = 'right'; g.font = '700 38px Consolas, monospace';
        g.fillText('CAM 2  BARRA', 506, 46); g.fillText(hora, 506, 104);
        rotulo.needsUpdate = true;
      } };
    } },

  cobertura: { grupo: 'En una pantalla', nombre: 'Mala cobertura', nota: 'Como una videollamada que falla: hay trozos que se quedan congelados.',
    receta(o, f) { o.bloques = max(o.bloques, f); } },

  // ---------- En el bar ----------
  vela: { grupo: 'En el bar', nombre: 'Luz de vela', nota: 'Se va la luz y solo queda una vela: media mesa a oscuras y sombras largas.',
    crea({ escena, bar }) {
      const { lampara, contra, relleno } = bar, SITIO = V3(0.43, MESA, -0.66), LLAMA = 0.103, foco = lampara.target.position, camaraSombra = lampara.shadow.camera;
      const de = { sitio: lampara.position.clone(), mira: foco.clone(), angulo: lampara.angle, penumbra: lampara.penumbra, cerca: camaraSombra.near, contra: contra.intensity, relleno: relleno.intensity, fondo: escena.backgroundIntensity, reflejos: escena.environmentIntensity };
      const vela = new THREE.Group(), cera = new THREE.MeshPhysicalMaterial({ color: '#efe2c4', roughness: 0.5, emissive: '#ff9a3c', emissiveIntensity: 0.10 });
      const torno = (perfil, material) => { const o = new THREE.Mesh(new THREE.LatheGeometry(perfil.map(q => V2(...q)), 40), material); vela.add(o); return o; };
      torno([[0, 0.002], [0.036, 0.002], [0.046, 0.007], [0.047, 0.010], [0.044, 0.010], [0.035, 0.005], [0, 0.005]], new THREE.MeshStandardMaterial({ color: '#c8963e', metalness: 1, roughness: 0.35, side: THREE.DoubleSide }));
      torno([[0, 0.004], [0.026, 0.004], [0.0225, 0.010], [0.0215, 0.040], [0.0220, 0.076], [0.0205, 0.0800], [0.0175, 0.0790], [0.0120, 0.0750], [0, 0.0735]], cera);
      for (const [a, l] of [[0.4, 0.034], [1.9, 0.022], [3.1, 0.045], [4.9, 0.028]]) {       // chorretones
        const o = new THREE.Mesh(new THREE.CapsuleGeometry(0.0034, l, 6, 12), cera);
        o.position.set(0.0208 * cos(a), 0.078 - l / 2, 0.0208 * sin(a)); vela.add(o);
      }
      const mecha = new THREE.Mesh(new THREE.CylinderGeometry(0.0009, 0.0011, 0.012, 8), new THREE.MeshBasicMaterial({ color: '#120a06' }));
      mecha.position.y = 0.079; vela.add(mecha);
      const luz = (ancho, alto, pinta, brilla) => {
        const o = new THREE.Mesh(new THREE.PlaneGeometry(ancho, alto), new THREE.MeshBasicMaterial({ map: dibujo(128, 128, pinta), color: new THREE.Color().setScalar(brilla), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
        vela.add(o); return o;
      };
      const halo = luz(0.42, 0.42, (g, w) => { const d = g.createRadialGradient(64, 64, 2, 64, 64, 64); d.addColorStop(0, '#ffb560'); d.addColorStop(0.18, '#7a3f12'); d.addColorStop(0.5, '#1d0d03'); d.addColorStop(1, '#000'); g.fillStyle = d; g.fillRect(0, 0, w, w); }, 0.55);
      const llama = luz(0.030, 0.046, g => {
        for (const [y, rx, ry, c0, c1] of [[74, 26, 52, '#ff8a1e', '#ff6a0000'], [80, 17, 40, '#ffe08a', '#ffb03000'], [104, 13, 15, '#3a62ff', '#2040ff00']]) {
          g.save(); g.translate(64, y); g.scale(rx, ry); const d = g.createRadialGradient(0, 0.25, 0.05, 0, 0, 1); d.addColorStop(0, c0); d.addColorStop(0.55, c0 + 'cc'); d.addColorStop(1, c1);
          g.globalCompositeOperation = 'lighter'; g.fillStyle = d; g.beginPath(); g.moveTo(0, -1.05); g.bezierCurveTo(0.5, -0.35, 1, 0, 0.92, 0.42); g.bezierCurveTo(0.8, 1.05, -0.8, 1.05, -0.92, 0.42); g.bezierCurveTo(-1, 0, -0.5, -0.35, 0, -1.05); g.fill(); g.restore();
        }
      }, 2.6);
      for (const o of [llama, halo]) o.position.y = LLAMA;
      vela.traverse(o => { if (o.isMesh && o.material !== llama.material && o.material !== halo.material) o.receiveShadow = true; });
      vela.position.copy(SITIO);
      escena.add(vela);
      let t = 0;
      const pon = (sitio, mira, angulo, penumbra, cerca, parte = 1) => {        // parte: la del cono de luz que da sombras
        lampara.position.copy(sitio); foco.copy(mira); lampara.angle = angulo; lampara.penumbra = penumbra; lampara.shadow.focus = parte;
        if (camaraSombra.near !== cerca) { camaraSombra.near = cerca; camaraSombra.updateProjectionMatrix(); }
      };
      const encendida = V3(), hacia = V3(-0.10, MESA + 0.01, -0.42);
      return {
        mueve(dt, f, nota) {
          t += dt;
          bar.tono.update(0);                                    // la lámpara, como le toca: lo de abajo parte de ahí
          const si = nota > 0.5, k = Math.abs(nota * 2 - 1), tiembla = 1 + 0.045 * sin(t * 7.1) + 0.035 * sin(t * 11.7 + 1) + 0.03 * sin(t * 18.3 + 2);    // siempre menos del 11 %: no llega a parpadear
          vela.visible = si;
          if (si) {
            pon(encendida.set(SITIO.x + 0.0035 * sin(t * 6.3), MESA + 0.155 + 0.003 * sin(t * 8.9), SITIO.z + 0.0035 * sin(t * 7.7 + 2)), hacia, 1.52, 0.7, 0.03, 0.72);
            lampara.color.set('#ff9a45');
            lampara.intensity = lerp(1.6, 0.42, f) * tiembla * k;
            llama.scale.set(k * (1 + 0.05 * sin(t * 13)), k * tiembla * (1 + 0.05 * sin(t * 9.7)), 1);
            llama.rotation.z = 0.05 * sin(t * 5.3) + 0.03 * sin(t * 12.1);
            halo.scale.setScalar(k * tiembla);
          } else { pon(de.sitio, de.mira, de.angulo, de.penumbra, de.cerca); lampara.intensity *= k; }
          const queda = si ? lerp(0.30, 0.05, f) : lerp(0.30, 1, k);
          contra.intensity = de.contra * queda * (si ? 0.5 : 1); relleno.intensity = de.relleno * queda;
          escena.backgroundIntensity = de.fondo * queda; escena.environmentIntensity = de.reflejos * queda;
        },
        gira(camara) { for (const o of [llama, halo]) o.rotation.y = atan2(camara.position.x - SITIO.x, camara.position.z - SITIO.z); },
        guarda() {
          vela.visible = false;
          bar.tono.update(0);
          pon(de.sitio, de.mira, de.angulo, de.penumbra, de.cerca);
          contra.intensity = de.contra; relleno.intensity = de.relleno; escena.backgroundIntensity = de.fondo; escena.environmentIntensity = de.reflejos;
        },
      };
    } },
};

// Una mosca vista desde arriba, mirando a la derecha: dos dibujos andando y dos volando
const mosca = () => dibujo(1024, 256, g => {
  for (let marco = 0; marco < 4; marco++) {
    const vuela = marco > 1, paso = marco % 2 ? 1 : -1;
    g.save(); g.beginPath(); g.rect(marco * 256, 0, 256, 256); g.clip(); g.translate(marco * 256 + 128, 128);
    g.lineCap = g.lineJoin = 'round'; g.strokeStyle = '#0d0908';
    if (!vuela) for (const l of [-1, 1]) for (const [i, [de, rodilla, pie]] of [[[26, 10], [50, 40], [88, 34]], [[10, 14], [14, 58], [-6, 96]], [[-6, 12], [-42, 48], [-98, 70]]].entries()) {
      const d = 9 * paso * l * (i % 2 ? 1 : -1);              // se apoya en tres patas y adelanta las otras tres
      for (const [a, b, ancho] of [[de, [rodilla[0] + d * 0.6, rodilla[1]], 7], [[rodilla[0] + d * 0.6, rodilla[1]], [pie[0] + d, pie[1]], 4]]) { g.lineWidth = ancho; g.beginPath(); g.moveTo(a[0], a[1] * l); g.lineTo(b[0], b[1] * l); g.stroke(); }
    }
    const cuerpo = (x, y, rx, ry, c0, c1) => { const d = g.createRadialGradient(x + rx * 0.1, y - ry * 0.35, 1, x, y, max(rx, ry)); d.addColorStop(0, c0); d.addColorStop(1, c1); g.fillStyle = d; redondo(g, x, y, rx, ry); };
    cuerpo(-34, 0, 40, 27, '#4d4a42', '#120e0c');
    g.fillStyle = '#0c0908b0'; for (const x of [-62, -48, -33, -18]) { g.beginPath(); g.ellipse(x, 0, 4.5, 24 - Math.abs(x + 34) * 0.42, 0, 0, 2 * PI); g.fill(); }
    cuerpo(11, 0, 28, 25, '#6a655c', '#191411');
    g.strokeStyle = '#0d0a09c0'; g.lineWidth = 4; for (const y of [-14, -5, 5, 14]) { g.beginPath(); g.moveTo(-8, y); g.lineTo(30, y * 0.85); g.stroke(); }
    cuerpo(43, 0, 13, 19, '#3a332c', '#0f0b09');
    for (const l of [-1, 1]) { cuerpo(47, 11 * l, 11, 11.5, '#a8362a', '#3c0c08'); g.fillStyle = '#ffd9c880'; redondo(g, 49, 11 * l - 4, 2.6); }
    for (const l of [-1, 1]) {
      g.save(); g.translate(8, 9 * l); g.rotate(l * [164, 164, 108, 64][marco] * RAD);       // plegadas hacia atrás o batiendo
      g.fillStyle = vuela ? '#57504a55' : '#8d85784d'; g.beginPath(); g.moveTo(0, 0); g.bezierCurveTo(30, -28 * l, 98, -30 * l, 108, 2 * l); g.bezierCurveTo(100, 22 * l, 40, 20 * l, 0, 0); g.fill();
      if (!vuela) { g.strokeStyle = '#1d1613a0'; g.lineWidth = 2; g.stroke(); for (const [a, b] of [[-18, -12], [-6, -2], [8, 8]]) { g.beginPath(); g.moveTo(4, 0); g.quadraticCurveTo(45, a * l * 1.2, 102, b * l * 0.6); g.stroke(); } g.strokeStyle = '#dfe9ee40'; g.lineWidth = 5; g.beginPath(); g.moveTo(24, -11 * l); g.quadraticCurveTo(60, -21 * l, 94, -10 * l); g.stroke(); }
      g.restore();
    }
    g.restore();
  }
});

// De lo que está más lejos a lo que está más cerca del ojo
const ORDEN = ['reflejo', 'mirones', 'cuentas', 'tinta', 'moscas', 'vaho', 'ciego', 'daltonico', 'vigilancia'];
const VERTICE = 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }';

export class Estorbos {
  constructor({ escena, bar, trile }, raton) {
    this.hechos = {};                              // lo que ha creado cada uno; se queda para la próxima vez
    this.dibujos = {};                             // un dibujo por cada mezcla: solo lleva los que están puestos
    this.puestos = [];
    // foco: dónde caen los vasos en la pantalla (centro 0, alto 1); hondo: a qué distancia están; metro: lo que mide ahí un metro, y a esa
    // distancia de la cámara, lente / distancia; ancho: el de la pantalla, en altos; apoya: el dedo acaba de tocar, y no viene de donde estaba
    const m = this.mundo = { escena, bar, trile, raton, camara: null, foco: V2(), hondo: 1, metro: 1, lente: 1, ancho: 1, apoya: false,
      enPantalla: (p, sube = 0) => this.enPantalla(p, sube), enSala: (x, y, z, sale) => this.enSala(x, y, z, sale) };
    this.v = V3();
    this.comunes = { imagen: { value: null }, medida: { value: V2() }, foco: { value: m.foco }, metro: { value: 1 }, t: { value: 0 } };
  }

  // Dónde se ve un punto de la sala; en z, a qué distancia de la cámara está
  enPantalla(p, sube) {
    const { camara, ancho } = this.mundo, v = this.v.copy(p); v.y += sube;
    const z = -v.applyMatrix4(camara.matrixWorldInverse).z;
    v.applyMatrix4(camara.projectionMatrix);
    return V3(v.x / 2 * ancho, v.y / 2, z);
  }
  // Y al revés: el punto de la sala que se ve ahí, a esa distancia
  enSala(x, y, z, sale) {
    const { camara, ancho } = this.mundo;
    sale.set(2 * x / ancho, 2 * y, 0.5).applyMatrix4(camara.projectionMatrixInverse);
    return sale.multiplyScalar(-z / sale.z).applyMatrix4(camara.matrixWorld);
  }

  hecho(k) { return this.hechos[k] ??= { fuerza: { value: 0 }, ...ESTORBOS[k].crea?.(this.mundo) }; }

  // Antes de dibujar la escena. fuerzas: { nombre: fuerza } de los que estén puestos; nota: cuánto se notan; sorpresa: la de la ronda, si la hay
  mueve(fuerzas, nota, dt, camara, sorpresa) {
    const claves = Object.keys(fuerzas).filter(k => k in ESTORBOS);
    for (const k of this.puestos) if (!claves.includes(k)) this.hechos[k].guarda?.();
    this.puestos = claves;
    if (!claves.length) return;
    const m = this.mundo, u = this.comunes;
    m.camara = camara; m.ancho = camara.aspect;
    m.foco.copy(this.enPantalla(m.trile.casa.B, 0.05));
    m.hondo = this.enPantalla(m.trile.casa.B, 0).z;
    m.lente = camara.projectionMatrix.elements[5] / 2;
    m.metro = u.metro.value = m.lente / m.hondo;
    u.t.value += dt;
    for (const k of claves) {
      const h = this.hecho(k);
      h.fuerza.value = fuerzas[k] * nota;
      h.mueve?.(dt, fuerzas[k], nota, sorpresa?.clave === k ? sorpresa : null);
      h.gira?.(camara);
    }
  }
  descansa() { if (this.puestos.length) this.mueve({}); }

  // El dibujo que hay que hacer sobre la imagen con esos estorbos, si alguno lo necesita
  dibujo(puestos = this.puestos) {
    const claves = ORDEN.filter(k => puestos.includes(k)), nombre = claves.join();
    if (!claves.length) return null;
    const trozo = que => claves.map(k => ESTORBOS[k][que] ?? '');
    return this.dibujos[nombre] ??= new THREE.ShaderMaterial({ vertexShader: VERTICE, depthTest: false, depthWrite: false, toneMapped: false,
      uniforms: Object.assign({ ...this.comunes }, ...claves.map(k => ({ [k]: this.hecho(k).fuerza, ...this.hecho(k).u }))),
      fragmentShader: `
varying vec2 vUv;
uniform sampler2D imagen;
uniform vec2 medida, foco;
uniform float t, metro, ${claves.join(', ')};
${RUIDO}${MIRA}
${trozo('glsl').join('\n')}
void main() {
  vec2 p = (vUv - .5) * vec2(medida.x / medida.y, 1.);
  float r = 0.;
  ${trozo('mira').reverse().join('\n  ')}
  vec3 c = mira(p, r);
  ${trozo('pinta').join('\n')}
  gl_FragColor = vec4(c, 1.);
}` });
  }
}
