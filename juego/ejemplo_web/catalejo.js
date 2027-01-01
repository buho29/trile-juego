// El catalejo del loro: por él se ve la repetición. La jugada queda dentro del aro de latón, lo de alrededor a oscuras y, al lado, el loro que lo ha visto todo.
// Se dibuja en el lienzo del juego, encima de la escena, como aviso.js: con la página moviéndose por encima, Firefox bajaría de fps.
// Las imágenes salen de pirata/puerto/catalejo.py. Los textos los pone interfaz.js.
import * as THREE from 'three';
import { arte } from './escena.js';

const { PI, sin, min, max, hypot } = Math;
export const CIERRA = 420, PARPADEA = 200, APARTA = 430;       // milisegundos: hasta que no se ve nada, al llevártelo al ojo y al acabar, y lo que tarda en irse
const HUECO = 0.3093;                              // lo que mide el hueco del aro (su radio), en partes del ancho de la imagen
const VISTA = 0.4533;                              // y en la pantalla, en partes de lo que mediría de alto la escena entera: más, y la jugada se ve más pequeña
const VUELTA = 0.30;                               // radianes que gira el aro cada vez que enfoca
const ESTRECHA = 0.9;                              // ancho entre alto: por debajo, el loro va debajo del aro y no al lado

// Las dos posturas del loro: 'mira', con el ojo en el catalejo, y 'cuenta', que te lo dice al oído. En radios del cristal, desde su centro:
// loro: por la izquierda, por arriba, ancho y alto; en vertical, los dos últimos y nada más, porque va pegado a la esquina. pie: dónde se apoya, en partes de su imagen
// mueve: cuánto se corre el catalejo hacia la derecha para dejarle sitio; escena: dónde cae lo que mira la cámara; dice: la esquina de su bocadillo
const POSTURAS = {
  mira: { foto: 'loro-mira', loro: [-2.176, -0.701, 1.255, 1.617], pie: [0.431, 0.581], mueve: 0.245, escena: [-0.245, 0.18] },
  cuenta: { foto: 'loro-cuenta', loro: [-2.051, 0.106, 1.033, 1.046], pie: [0.5, 1], mueve: 0.0735, escena: [0, 0.12], dice: [-1.0, 0.54] },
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
  constructor(renderer, control) {
    Object.assign(this, { renderer, control, cual: null, puesto: false, medida: '', reloj: 0, brinco: 1 });
    // aparta: 0, el aro en su sitio; 1, tan grande que queda fuera de la pantalla. ojo: 1, abierto; 0, cerrado. asoma: 0, el loro está fuera; 1, en su sitio
    this.pasos = { aparta: new Paso(1), ojo: new Paso(1), asoma: new Paso(0), gira: new Paso(0) };
    const pantalla = { value: new THREE.Vector2(1, 1) };
    this.u = { pantalla, lente: { value: new THREE.Vector3() }, ojo: { value: 1 }, cristal: { value: 0 }, giro: { value: 0 }, sitio: { value: new THREE.Vector4() }, pie: { value: new THREE.Vector2() }, pose: { value: new THREE.Vector3(0, 1, 1) } };
    const imagen = this.imagen = {};
    this.imagenes = Promise.all(['aro', ...Object.values(POSTURAS).map(p => p.foto)].map(async n => {
      const i = Object.assign(new Image(), { src: arte(`pirata/${n}.webp`) });
      await i.decode();
      const t = new THREE.Texture(i);
      t.premultiplyAlpha = true;
      t.needsUpdate = true;
      renderer.initTexture(t);
      imagen[n] = t;
    })).catch(e => console.warn('Sin las imágenes del catalejo', e));      // el juego sigue: la repetición se ve en un círculo sin aro
    const { lente, ojo, cristal, giro, sitio, pie, pose } = this.u;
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
    this.aro = hoja({ pantalla, lente, giro, foto: { value: null } }, `${PONE} uniform vec3 lente; uniform float giro; varying vec2 v;
      void main() { v = uv; vec2 q = vec2(uv.x - .5, .5 - uv.y) * lente.z / ${HUECO}; float c = cos(giro), s = sin(giro); gl_Position = pone(lente.xy + mat2(c, s, -s, c) * q); }`,
      'uniform sampler2D foto; varying vec2 v; void main() { gl_FragColor = texture2D(foto, v); }');
    // pose: giro, y cuánto se estira a lo ancho y a lo alto desde el pie
    this.loro = hoja({ pantalla, sitio, pie, pose, foto: { value: null } }, `${PONE} uniform vec4 sitio; uniform vec2 pie; uniform vec3 pose; varying vec2 v;
      void main() { v = uv; vec2 q = (vec2(uv.x, 1. - uv.y) - pie) * sitio.zw * pose.yz; float c = cos(pose.x), s = sin(pose.x); gl_Position = pone(sitio.xy + pie * sitio.zw + mat2(c, s, -s, c) * q); }`,
      'uniform sampler2D foto; varying vec2 v; void main() { gl_FragColor = texture2D(foto, v); }');
    [this.tapa, this.aro, this.loro].forEach((m, i) => { m.renderOrder = i; });
    this.escena = new THREE.Scene().add(this.tapa, this.aro, this.loro);
    this.camara = new THREE.Camera();
    renderer.compile(this.escena, this.camara);
  }

  // Mientras carga el juego: un dibujo en el que no se ve nada, para que la primera repetición no dé un tirón. Las imágenes pesan poco; si alguna se retrasa, no se la espera
  async preparar() {
    await Promise.race([this.imagenes, new Promise(ok => setTimeout(ok, 2500))]);
    this.u.lente.value.set(-9, -9, 1);
    this.u.sitio.value.set(-9, -9, 1, 1);
    this.u.ojo.value = 1e6;
    this.pinta('mira');
  }

  // ---------- Lo que se le pide ----------
  // Te lo llevas al ojo y se cierra. A los CIERRA milisegundos no se ve nada: entonces se cambia la escena y se llama a abrir()
  acercar(cual) {
    const { aparta, ojo, asoma, gira } = this.pasos;
    Object.assign(this, { cual, puesto: false, medida: '', reloj: 0, brinco: 1 });
    document.body.classList.add('catalejo');       // fuera el marcador y los botones
    aparta.fija(1); ojo.fija(1); asoma.fija(0); gira.fija(-VUELTA);
    aparta.lleva(0, 0.32);
    ojo.lleva(0, 0.20, arranca, 0.20);
  }
  abrir() {
    const { ojo, asoma } = this.pasos;
    this.puesto = true;                            // desde aquí, la cámara encuadra dentro del cristal
    this.medida = '';
    this.repartir(POSTURAS[this.cual]);
    this.enfocar();
    ojo.lleva(1, 0.36);
    asoma.lleva(1, 0.46, rebota, 0.06);
  }
  // Una vuelta al aro, a la vez que la cámara se acerca
  enfocar() { const { gira } = this.pasos; gira.lleva(gira.a + VUELTA, 0.34); }
  // El loro da un brinco: hay algo que ver
  brincar() { this.brinco = 0; }
  // Se acaba: se cierra otra vez y el loro se va. A los PARPADEA milisegundos no se ve nada
  cerrar() {
    const { ojo, asoma } = this.pasos;
    ojo.lleva(0, 0.17, arranca);
    asoma.lleva(0, 0.20, arranca);
  }
  // Y te lo quitas del ojo, con la partida ya como estaba
  apartar() {
    const { aparta, ojo } = this.pasos;
    this.puesto = false;
    this.control.lente = null;
    ojo.lleva(1, 0.28);
    aparta.lleva(1, 0.38, arranca, 0.04);
  }
  // Fuera, sin más: se ha cortado la partida
  quitar() { this.cual = this.control.lente = null; this.puesto = false; document.body.classList.remove('catalejo'); }

  // ---------- Cada fotograma ----------
  dibujar(dt) {
    if (!this.cual) return;
    const { u, pasos } = this, { aparta, ojo, asoma, gira } = pasos, p = POSTURAS[this.cual];
    this.reloj += dt;
    this.brinco = min(this.brinco + dt / 0.5, 1);
    for (const k in pasos) pasos[k].mueve(dt);
    if (aparta.a === 1 && aparta.v === 1 && ojo.v === 1) return this.quitar();
    this.repartir(p);
    const { x, y, r, loro } = this.sitio, lejos = hypot(max(x, innerWidth - x), max(y, innerHeight - y)) / r * 1.02;
    u.lente.value.set(x, y, r * (1 + (lejos - 1) * aparta.v));
    u.ojo.value = ojo.v;
    u.cristal.value = 1 - aparta.v;
    u.giro.value = gira.v;
    // El loro: entra por donde está más cerca del borde, respira y, cuando brinca, se estira en el aire y se aplasta al caer
    const fuera = 1 - asoma.v, t = this.reloj, b = this.brinco, salto = sin(PI * min(b / 0.6, 1)), cae = b > 0.6 ? sin(PI * (b - 0.6) / 0.4) : 0;
    u.sitio.value.set(loro[0] - (p.dice ? 0 : fuera * (loro[0] + loro[2] + 10)), loro[1] + (p.dice ? fuera * loro[3] * 1.05 : 0) - salto * 0.09 * r, loro[2], loro[3]);
    const alto = 1 + 0.009 * sin(t * 3.1) + 0.05 * salto - 0.045 * cae;
    u.pose.value.set(0.014 * sin(t * 1.9) - 0.10 * fuera, 2 - alto, alto);
    u.pie.value.set(...p.pie);
    this.pinta(this.cual, asoma.v > 0);
  }
  pinta(cual, conLoro = true) {
    const { renderer: r, aro, loro, imagen } = this;
    aro.material.uniforms.foto.value = imagen.aro;
    loro.material.uniforms.foto.value = imagen[POSTURAS[cual].foto];
    aro.visible = !!imagen.aro;
    loro.visible = conLoro && !!loro.material.uniforms.foto.value;
    r.autoClear = false;
    r.render(this.escena, this.camara);
    r.autoClear = true;
  }

  get trazo() { return min(max(this.sitio.r * 0.0147, 3.5), 7.5); }      // el rotulador, igual de gordo que el cristal

  // Dónde va cada cosa en esta ventana, en píxeles. Solo se calcula de nuevo si cambia: así la página, que lleva ahí los textos, se queda quieta
  repartir(p) {
    const { tapado } = this.control, W = innerWidth - tapado.lado, H = innerHeight - tapado.abajo, medida = [innerWidth, innerHeight, W, H].join();
    if (medida === this.medida) return;
    this.medida = medida;
    const estrecha = W / H < ESTRECHA, r = estrecha ? min(0.42 * W, 0.225 * H) : 408 * min(H / 900, W / 1480);
    const x = estrecha ? W / 2 : W / 2 + p.mueve * r, y = estrecha ? 0.42 * H : H / 2 + 0.049 * r, [izq, sube, ancho, alto] = p.loro;
    const k = estrecha ? min(1.18, (H - y - 0.95 * r) / (alto * r)) : 1, loro = estrecha ? [p.dice ? -0.10 * r : 0, H - alto * r * k, ancho * r * k, alto * r * k] : [x + izq * r, y + sube * r, ancho * r, alto * r];
    if (p.dice) loro[1] = H + 0.10 * r - loro[3];                     // está cortado por abajo: que no se le vea el corte, ni al brincar
    this.sitio = { x, y, r, loro };
    this.u.pantalla.value.set(innerWidth, innerHeight);
    if (this.puesto) this.control.lente = { x: x + p.escena[0] * r, y: y + p.escena[1] * r, alto: r / VISTA };
    // Para los textos: cuánto se corren para quedar en medio del cristal, y dónde empieza el bocadillo
    const [bx, by] = !p.dice ? [0, 0] : estrecha ? [loro[0] + loro[2] * 0.90, loro[1]] : [x + p.dice[0] * r, y + p.dice[1] * r];
    for (const [n, v] of Object.entries({ corre: x - innerWidth / 2, bx, by, br: r })) document.body.style.setProperty(`--${n}`, `${v.toFixed(1)}px`);
  }
}
