// Llama la atención sobre las fichas de apostar: de detrás de cada una sale una luz dorada, una detrás de otra, hasta que pulsas.
// Se dibuja en el lienzo del juego, que ya se pinta entero en cada fotograma. Hecho con la página (CSS, o moviendo las fichas), Firefox repintaba esa zona y bajaban los fps.
import * as THREE from 'three';
import { Cartel } from './cartel.js';

const PRIMERA = { espera: 0.9, cada: 2.6 }, LUEGO = { espera: 3.5, cada: 4 };      // segundos: al empezar aún no sabes que hay que pulsar aquí; después, solo si tardas
const ENTRE = 0.16;                                // lo que tarda en pasar de una ficha a la siguiente
const estrecha = window.matchMedia('(max-width:700px),(max-aspect-ratio:4/5)');      // como en estilo.css: las fichas van abajo, en fila

export class Aviso {
  // madera: la imagen del cartel que va detrás. Se dibuja aquí, y no en la página, para que la luz de las monedas le dé por delante
  constructor(renderer, madera = null) {
    this.renderer = renderer;
    const u = this.u = {
      pantalla: { value: new THREE.Vector2(1, 1) }, caja: { value: new THREE.Vector4() }, fondo: { value: new THREE.Vector4() },
      fichas: { value: Array.from({ length: 4 }, () => new THREE.Vector4()) },      // x, y, radio y segundos que lleva su luz (menos que 0: apagada)
      entra: { value: 0 }, abajo: { value: 0 }, oscuro: { value: madera ? 0 : 1 },
    };
    const malla = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShaderMaterial({
      uniforms: u, transparent: true, premultipliedAlpha: true, depthTest: false, depthWrite: false, toneMapped: false,
      vertexShader: `uniform vec2 pantalla; uniform vec4 caja; varying vec2 p;
        void main(){ p = mix(caja.xy, caja.zw, vec2(uv.x, 1. - uv.y)); gl_Position = vec4(p.x / pantalla.x * 2. - 1., 1. - p.y / pantalla.y * 2., 0., 1.); }`,
      fragmentShader: `uniform vec4 fondo, fichas[4]; uniform float entra, abajo, oscuro; varying vec2 p;
        const vec3 TINTA = vec3(.047, .082, .09), ORO = vec3(1., .81, .36);
        float aro(float d, float r, float ancho){ d = (d - r) / ancho; return exp(-d * d); }
        void main(){
          vec2 q = (p - fondo.xy) / (fondo.zw - fondo.xy);
          // lo oscuro de detrás, para que se lea: desde el borde derecho o, en un móvil en vertical, hacia abajo
          float a = abajo > .5 ? .79 * clamp(q.y / .45, 0., 1.) : .85 * (1. - clamp((length(vec2(1. - q.x, q.y * 2. - 1.)) - .2) / .8, 0., 1.));
          a *= oscuro * entra * step(0., q.y) * step(q.y, 1.) * step(0., q.x);
          float luz = 0.;
          for (int i = 0; i < 4; i++) {
            float t = fichas[i].w; if (t < 0.) continue;
            float d = distance(p, fichas[i].xy) / fichas[i].z;
            luz += smoothstep(0., .14, t) * (1. - smoothstep(.3, 1.15, t)) * (.95 * aro(d, 1.04, .13) + .5 * exp(-max(d - 1., 0.) * 3.2));      // se enciende el borde
            for (int k = 0; k < 2; k++) {                                                                                                // y salen dos ondas
              float o = (t - .1 - .24 * float(k)) / .95; if (o < 0. || o > 1.) continue;
              luz += (1.1 - .35 * float(k)) * pow(1. - o, 1.2) * aro(d, 1. + 1.05 * (1. - pow(1. - o, 2.)), .07 + .07 * o);
            }
          }
          luz = 1. - exp(-1.5 * luz);
          gl_FragColor = vec4(TINTA * a * (1. - luz) + ORO * luz, a + luz - a * luz);
        }`,
    }));
    malla.frustumCulled = false;
    this.escena = new THREE.Scene().add(malla);
    this.cartel = madera && new Cartel(madera, u.pantalla, u.entra);
    if (madera) { malla.renderOrder = 1; this.escena.add(this.cartel.malla); }
    this.camara = new THREE.Camera();
    renderer.compile(this.escena, this.camara);
  }

  // t: segundos de juego. monedas: los botones, si se está apostando; caja: lo que los contiene
  dibujar(t, { monedas, primera, encima }, caja) {
    if (!monedas.length) { this.de = null; return; }
    const u = this.u, r = this.renderer;
    if (this.de !== monedas) { this.de = monedas; this.desde = this.llega = t; this.mirado = -1; }
    if (encima) this.desde = t;                    // con el ratón ya en las fichas no hace falta
    if (t - this.mirado > 0.25 || t < this.mirado) this.medir(t, monedas, caja);
    const { espera, cada } = primera ? PRIMERA : LUEGO, pasa = t - this.desde - espera;
    u.entra.value = Math.min((t - this.llega) / 0.5, 1);
    for (const [i, f] of u.fichas.value.entries()) f.w = i < monedas.length && pasa >= 0 ? pasa % cada - i * ENTRE : -1;
    r.autoClear = false;
    r.render(this.escena, this.camara);
    r.autoClear = true;
  }

  // Dónde está cada cosa en la página. De vez en cuando, por si cambia la ventana o se abre el panel de pruebas
  medir(t, monedas, caja) {
    const u = this.u, c = caja.getBoundingClientRect(), abajo = estrecha.matches;
    this.mirado = t;
    this.cartel?.poner(c, caja);
    u.pantalla.value.set(innerWidth, innerHeight);
    u.abajo.value = abajo ? 1 : 0;
    if (abajo) u.fondo.value.set(0, c.top - 26, innerWidth, c.bottom + 40); else u.fondo.value.set(c.left - 110, c.top - 70, innerWidth, c.bottom + 70);
    const f = u.fondo.value;
    u.caja.value.set(f.x, f.y - 40, f.z, f.w + 40);
    for (const [i, m] of monedas.entries()) {
      const d = m.firstElementChild.getBoundingClientRect();
      u.fichas.value[i].set(d.left + d.width / 2, d.top + d.height / 2, d.width / 2, u.fichas.value[i].w);
    }
  }
}
