// El catalejo del loro: por él se ve la repetición. La jugada queda dentro del aro de latón, lo de alrededor a oscuras y, al lado, el loro que lo ha visto todo (loro.js).
// Se dibuja en el lienzo del juego, encima de la escena, como aviso.js: con la página moviéndose por encima, Firefox bajaría de fps.
// La imagen del aro sale de pirata/puerto/catalejo.py. Los textos los pone interfaz.js.
import * as THREE from 'three';
import { arte } from './escena.js';

const { min, max, hypot } = Math;
export const CIERRA = 420, PARPADEA = 200, APARTA = 430;       // milisegundos: hasta que no se ve nada, al llevártelo al ojo y al acabar, y lo que tarda en irse
const HUECO = 0.3093;                              // lo que mide el hueco del aro (su radio), en partes del ancho de la imagen
const VISTA = 0.4533;                              // y en la pantalla, en partes de lo que mediría de alto la escena entera: más, y la jugada se ve más pequeña
const VUELTA = 0.30;                               // radianes que gira el aro cada vez que enfoca
const ESTRECHA = 0.9;                              // ancho entre alto: por debajo, el loro va debajo del aro y no al lado

// Las dos posturas del loro: 'mira', con el ojo en el catalejo, y 'cuenta', que te lo dice al oído. En radios del cristal, desde su centro:
// patas: dónde las apoya; mide: lo que ocupa una unidad de su modelo (él mide 1,43 de las patas a la cabeza); giro: desde dónde se le ve, en grados (0, de frente)
// esquina: en vertical va pegado a la de abajo a la izquierda. Cuánto hay de sus patas a cada borde y cuánto asoma de alto, en unidades suyas
// mueve: cuánto se corre el catalejo hacia la derecha para dejarle sitio; escena: dónde cae lo que mira la cámara; dice: la esquina de su bocadillo
const POSTURAS = {
  mira: { patas: [-1.62, 0.25], mide: 0.74, giro: -50, esquina: [0.50, -0.70, 2.06], mueve: 0.245, escena: [-0.245, 0.18] },
  cuenta: { patas: [-1.52, 1.25], mide: 0.84, giro: 0, esquina: [0.60, 0.24, 1.12], mueve: 0.0735, escena: [0, 0.12], dice: [-1.0, 0.54] },
};

// Un número que va de donde esté a donde se le diga
const frena = x => 1 - (1 - x) ** 3, arranca = x => x * x, rebota = x => 1 + 2.5 * (x - 1) ** 3 + 1.5 * (x - 1) ** 2;
class Paso {
  constructor(v) { this.fija(v); }
  fija(v) { this.v = this.a = v; this.t = this.dura = 0; }
  // En cuántos segundos, con qué forma y después de esperar cuántos
  lleva(a, dura, forma = frena, espera = 0) { Object.assign(this, { de: this.v, a, dura, forma, t: -espera }); }
  mueve(dt) {
    if (this.t >= this.dura) return;
    this.t = min(this.t + dt, this.dura);
    if (this.t > 0) this.v = this.t === this.dura ? this.a : this.de + (this.a - this.de) * this.forma(this.t / this.dura);
  }
}

const hoja = (uniforms, vertexShader, fragmentShader) => {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShaderMaterial({ uniforms, vertexShader, fragmentShader, transparent: true, premultipliedAlpha: true, depthTest: false, depthWrite: false, toneMapped: false }));
  m.frustumCulled = false;
  return m;
};
// De píxeles de la página a la pantalla
const PONE = 'uniform vec2 pantalla; vec4 pone(vec2 p) { return vec4(p.x / pantalla.x * 2. - 1., 1. - p.y / pantalla.y * 2., 0., 1.); }';

export class Catalejo {
  constructor(renderer, control, loro) {
    Object.assign(this, { renderer, control, loro, cual: null, puesto: false, medida: '' });
    // aparta: 0, el aro en su sitio; 1, tan grande que queda fuera de la pantalla. ojo: 1, abierto; 0, cerrado. asoma: 0, el loro está fuera; 1, en su sitio
    this.pasos = { aparta: new Paso(1), ojo: new Paso(1), asoma: new Paso(0), gira: new Paso(0) };
    const pantalla = { value: new THREE.Vector2(1, 1) };
    this.u = { pantalla, lente: { value: new THREE.Vector3() }, ojo: { value: 1 }, cristal: { value: 0 }, giro: { value: 0 }, sombra: { value: new THREE.Vector4(-9, -9, 1, 1) } };
    const i = Object.assign(new Image(), { src: arte('pirata/aro.webp') });
    this.imagen = i.decode().then(() => {
      const t = new THREE.Texture(i);
      t.premultiplyAlpha = true;
      t.needsUpdate = true;
      renderer.initTexture(t);
      this.aro.material.uniforms.foto.value = t;
      this.aro.visible = true;
    }).catch(e => console.warn('Sin la imagen del aro', e));      // el juego sigue: la repetición se ve en un círculo sin aro
    const { lente, ojo, cristal, giro, sombra } = this.u;
    // Lo oscuro de alrededor, y el cristal: la sombra que le hace el aro y un brillo
    this.tapa = hoja({ pantalla, lente, ojo, cristal }, `${PONE} varying vec2 p; void main() { p = vec2(uv.x, 1. - uv.y) * pantalla; gl_Position = pone(p); }`, `
      uniform vec3 lente; uniform float ojo, cristal; varying vec2 p;
      const vec3 NOCHE = vec3(.043, .024, .016), LUZ = vec3(1., .97, .9);
      void main() {
        vec2 q = (p - lente.xy) / lente.z;
        float d = length(q), filo = mix(.10, .008, smoothstep(.8, 1., ojo)), borde = mix(-.10, 1., ojo);
        float a = smoothstep(borde - filo, borde + filo, d);
        float sombra = 1. - (1. - .53 * smoothstep(.63, 1.22, d)) * (1. - .8 * smoothstep(.916, 1.044, d));
        a = max(a, sombra * cristal);
        float brillo = .17 * cristal * (1. - a) * (1. - smoothstep(0., .56, distance(q, vec2(-.4, -.6))));
        gl_FragColor = vec4(NOCHE * a + LUZ * brillo, a + brillo * (1. - a));
      }`);
    // sombra: la que le echa el loro encima; su centro y lo que abarca a lo ancho y a lo alto
    this.aro = hoja({ pantalla, lente, giro, sombra, foto: { value: null } }, `${PONE} uniform vec3 lente; uniform float giro; varying vec2 v, p;
      void main() { v = uv; vec2 q = vec2(uv.x - .5, .5 - uv.y) * lente.z / ${HUECO}; float c = cos(giro), s = sin(giro); p = lente.xy + mat2(c, s, -s, c) * q; gl_Position = pone(p); }`,
      `uniform sampler2D foto; uniform vec4 sombra; varying vec2 v, p;
      void main() { gl_FragColor = texture2D(foto, v); vec2 d = (p - sombra.xy) / sombra.zw; gl_FragColor.rgb *= 1. - .72 * exp(-dot(d, d)); }`);
    this.aro.visible = false;                      // hasta que llegue su imagen
    [this.tapa, this.aro].forEach((m, i) => { m.renderOrder = i; });
    this.escena = new THREE.Scene().add(this.tapa, this.aro);
    this.camara = new THREE.Camera();
    renderer.compile(this.escena, this.camara);
  }

  // Mientras carga el juego: un dibujo que no se llega a ver, para que la primera repetición no dé un tirón. La imagen pesa poco; si se retrasa, no se la espera
  async preparar() {
    const { loro, u } = this;
    await Promise.race([this.imagen, new Promise(ok => setTimeout(ok, 2500))]);
    u.lente.value.set(-9, -9, 1);
    u.ojo.value = 1e6;
    loro.ponerse('mira');
    loro.update(0);
    loro.encuadrar(innerWidth / 2, innerHeight / 2, 50, 0);
    this.pinta(true);
    loro.volver();
    loro.guardar(0);
  }

  // ---------- Lo que se le pide ----------
  // Te lo llevas al ojo y se cierra. A los CIERRA milisegundos no se ve nada: entonces se cambia la escena y se llama a abrir()
  acercar(cual) {
    const { aparta, ojo, asoma, gira } = this.pasos;
    Object.assign(this, { cual, puesto: false, medida: '' });
    this.loro.sacar(0.3);                          // si no lo tenía ya en el ojo
    document.body.classList.add('catalejo');       // fuera el marcador y los botones
    aparta.fija(1); ojo.fija(1); asoma.fija(0); gira.fija(-VUELTA);
    aparta.lleva(0, 0.32);
    ojo.lleva(0, 0.20, arranca, 0.20);
  }
  abrir() {
    const { ojo, asoma } = this.pasos;
    this.puesto = true;                            // desde aquí, la cámara encuadra dentro del cristal
    this.medida = '';
    this.loro.ponerse(this.cual);
    this.repartir(POSTURAS[this.cual]);
    this.enfocar();
    ojo.lleva(1, 0.36);
    asoma.lleva(1, 0.46, rebota, 0.06);
  }
  // Una vuelta al aro, a la vez que la cámara se acerca
  enfocar() { const { gira } = this.pasos; gira.lleva(gira.a + VUELTA, 0.34); }
  // El loro da un brinco: hay algo que ver
  brincar() { this.loro.hacer('brinca'); }
  // Se acaba: se cierra otra vez y el loro se va. A los PARPADEA milisegundos no se ve nada
  cerrar() {
    const { ojo, asoma } = this.pasos;
    ojo.lleva(0, 0.17, arranca);
    asoma.lleva(0, 0.20, arranca);
  }
  // Y te lo quitas del ojo, con la partida ya como estaba y el loro en su barandilla
  apartar() {
    const { aparta, ojo } = this.pasos;
    this.loro.volver();
    this.loro.guardar(1);
    this.puesto = false;
    this.control.lente = null;
    ojo.lleva(1, 0.28);
    aparta.lleva(1, 0.38, arranca, 0.04);
  }
  // Fuera, sin más: se ha cortado la partida
  quitar() { this.cual = this.control.lente = null; this.puesto = false; this.loro.volver(); document.body.classList.remove('catalejo'); }

  // ---------- Cada fotograma ----------
  dibujar(dt) {
    if (!this.cual) return;
    const { u, pasos } = this, { aparta, ojo, asoma, gira } = pasos, p = POSTURAS[this.cual];
    for (const k in pasos) pasos[k].mueve(dt);
    if (aparta.a === 1 && aparta.v === 1 && ojo.v === 1) return this.quitar();
    this.repartir(p);
    const { x, y, r, loro } = this.sitio, lejos = hypot(max(x, innerWidth - x), max(y, innerHeight - y)) / r * 1.02;
    u.lente.value.set(x, y, r * (1 + (lejos - 1) * aparta.v));
    u.ojo.value = ojo.v;
    u.cristal.value = 1 - aparta.v;
    u.giro.value = gira.v;
    // El loro entra por donde está más cerca del borde
    const fuera = 1 - asoma.v, m = loro.mide, px = loro.x - (p.dice ? 0 : fuera * (loro.x + 1.1 * m)), py = loro.y + (p.dice ? fuera * 1.5 * m : 0), hay = this.puesto && asoma.v > 0;
    if (hay) { this.loro.encuadrar(px, py, m, p.giro); u.sombra.value.set(px + 0.16 * m, py - 0.62 * m, 0.52 * m, 0.95 * m); } else u.sombra.value.set(-9e4, 0, 1, 1);
    this.pinta(hay);
  }
  pinta(conLoro) {
    const { renderer: r } = this;
    r.autoClear = false;
    r.render(this.escena, this.camara);
    r.autoClear = true;
    if (conLoro) this.loro.dibujar(r);
  }

  get trazo() { return min(max(this.sitio.r * 0.0147, 3.5), 7.5); }      // el rotulador, igual de gordo que el cristal

  // Dónde va cada cosa en esta ventana, en píxeles. Solo se calcula de nuevo si cambia: así la página, que lleva ahí los textos, se queda quieta
  repartir(p) {
    const { tapado } = this.control, W = innerWidth - tapado.lado, H = innerHeight - tapado.abajo, medida = [innerWidth, innerHeight, W, H].join();
    if (medida === this.medida) return;
    this.medida = medida;
    const estrecha = W / H < ESTRECHA, r = estrecha ? min(0.42 * W, 0.225 * H) : 408 * min(H / 900, W / 1480);
    const x = estrecha ? W / 2 : W / 2 + p.mueve * r, y = estrecha ? 0.42 * H : H / 2 + 0.049 * r, [lado, bajo, alto] = p.esquina, mide = estrecha ? min(1.18 * p.mide * r, (H - y - 0.95 * r) / alto) : p.mide * r;
    const loro = estrecha ? { x: lado * mide, y: H + bajo * mide, mide } : { x: x + p.patas[0] * r, y: p.dice ? max(y + p.patas[1] * r, H + bajo * mide) : y + p.patas[1] * r, mide };      // el que lo cuenta va cortado por abajo: que no se le vean las patas
    this.sitio = { x, y, r, loro };
    this.u.pantalla.value.set(innerWidth, innerHeight);
    if (this.puesto) this.control.lente = { x: x + p.escena[0] * r, y: y + p.escena[1] * r, alto: r / VISTA };
    // Para los textos: cuánto se corren para quedar en medio del cristal, y dónde empieza el bocadillo
    const [bx, by] = !p.dice ? [0, 0] : estrecha ? [loro.x + 0.60 * mide, H - 1.05 * mide] : [x + p.dice[0] * r, y + p.dice[1] * r];
    for (const [n, v] of Object.entries({ corre: x - innerWidth / 2, bx, by, br: r })) document.body.style.setProperty(`--${n}`, `${v.toFixed(1)}px`);
  }
}
