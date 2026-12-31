// Maneja el modelo: carga pirata.glb, encadena movimientos y sabe siempre dónde está la bola.
import * as THREE from 'three';
import { GLTFLoader } from './lib/loaders/GLTFLoader.js';
import { Enlaces, FPS } from './enlaces.js';
import { Brazos } from './brazos.js';
import { Trampa, FUERA, LADOS, PESCA } from './trampa.js';

const VACIAS = 2.2;                       // velocidad mínima de las manos vacías al salir del reposo o volver a él
const ALTO_BOLA = 0.0125;                 // la bola apoyada en la mesa
// El robo tiene su propio tope de velocidad. Los vasos llegan lanzados: frena en unos fotogramas, sin tirón
const frenado = (v, tope) => v > tope ? f => THREE.MathUtils.lerp(v, tope, THREE.MathUtils.smoothstep(f, 0, 6)) : v;
// Al recoger la bola de la mesa va con el tope hasta que la tiene, y luego recupera la velocidad
const COGIDA = PESCA.baja + PESCA.coge;
const recogida = (v, tope) => v > tope ? f => THREE.MathUtils.lerp(tope, v, THREE.MathUtils.smoothstep(f, COGIDA, COGIDA + 12)) : v;
export const SITIOS = ['A', 'B', 'C'];    // A y C son izquierda y derecha de Barbabola

export class Trile {
  // modelo: pirata.glb, ya bajado (un Blob)
  static async cargar(modelo) {
    return new Trile(await new GLTFLoader().parseAsync(await modelo.arrayBuffer(), ''));
  }

  constructor(gltf) {
    this.escena = gltf.scene;
    this.mixer = new THREE.AnimationMixer(this.escena);
    this.clips = Object.fromEntries(gltf.animations.map(c => [c.name, c]));
    this.bola = this.escena.getObjectByName('bola');
    this.sitios = Object.fromEntries(SITIOS.map(s => [s, this.escena.getObjectByName('sitio_' + s)]));
    this.vasos = SITIOS.map(s => this.escena.getObjectByName('vaso_' + s));
    this.casa = Object.fromEntries(SITIOS.map(s => [s, this.sitios[s].position.clone()]));
    this.escena.traverse(o => { if (o.isSkinnedMesh) o.frustumCulled = false; });
    const suyo = JSON.parse(this.escena.userData.suyo);         // sus medidas, que vienen en el modelo (se explican en pirata/LEEME.md)
    this.enlaces = new Enlaces(this.escena, this.clips, suyo);
    this.brazos = new Brazos(this.escena, this.enlaces.hueso);
    this.trampa = new Trampa(this.enlaces, suyo);
    this.turno = 0;                        // cuántas veces se ha cortado todo (parar): lo que venga de antes ya no sigue
    this.enMano = null;                    // mano de Barbabola ('Right' o 'Left') que tiene la bola, si no está en un vaso
    this.cerradas = { Right: false, Left: false };   // manos con dos dedos doblados (con la bola o de farol)
    this.pesca = false;                    // la izquierda ha sacado la bola y la recoge en el próximo enlace
    this.fuera = null;                     // punto de la mesa donde está la bola, si está delante de los vasos
    this.viaje = null;                     // camino de la bola cuando no va con nadie
    this.trozos = {};
    this.topeRobo = Infinity;              // velocidad máxima del gesto de robar o de fingir
    this.lento = this.paso = 1;            // cámara lenta: parte de la velocidad normal a la que se quiere ir, y a la que va
    this.alRobar = null;                   // se llama una vez, cuando empieza el próximo gesto de robar o de fingir
    this.sinTapar = false;                 // en los cambios en que roba o finge: que ningún vaso fantasma pase por delante
    this.soplo = null;                     // mientras echa el aliento: { t: segundos que lleva, antes: cómo tenía el cuello y la cabeza }
    this.alVivir = this.alDeshacer = null; // vida.js: lo que le añade a cada postura, y cómo se quita antes de la siguiente
    this.ritmo = null;                     // velocidad en cada fotograma del movimiento, si no es siempre la misma
    this.cogido = null;                    // último movimiento, si las manos siguen en los vasos
    this.actual = null;
    this.ponerBola('B');
    this.reposo();
  }

  update(dt) {
    const real = dt;
    this.deshacer();
    for (const [h, q] of this.soplo?.antes ?? []) h.quaternion.copy(q);       // el mixer solo escribe lo que cambia
    this.paso += (this.lento - this.paso) * (1 - Math.exp(-30 * dt));
    dt *= this.paso;
    if (this.ritmo && dt) {                // a pasos cortos: con pocos fps, en un solo dibujo caben varios fotogramas
      let t = this.actual.time;
      for (let i = 0; i < 8; i++) t += this.ritmo(t * FPS) * dt / 8;
      this.actual.timeScale = (t - this.actual.time) / dt;
    }
    this.mixer.update(dt);
    if (this.soplo) this.adelantar(real);
    this.alVivir?.(dt);
    this.brazos.aplicar();
    const v = this.viaje;
    if (!v) return;
    const x = Math.min(v.accion ? v.accion.time * FPS : (v.t += dt) * FPS, v.puntos.length - 1), i = Math.min(Math.floor(x), v.puntos.length - 2);
    this.bola.position.lerpVectors(v.puntos[i], v.puntos[i + 1], x - i);
    if (!v.accion && x === v.puntos.length - 1) { this.viaje = null; v.fin(); }
  }

  // Quita lo que se le añadió a la postura en el último fotograma
  deshacer() { this.brazos.deshacer(); this.alDeshacer?.(); }

  // Echa el aliento hacia el jugador: adelanta la cabeza un momento, haga lo que haga con las manos
  soplar() { this.soplo = { t: 0, antes: [] }; }
  adelantar(dt) {
    const s = this.soplo, { smoothstep } = THREE.MathUtils, { Neck, Head } = this.enlaces.hueso;
    s.t += dt;
    const va = smoothstep(s.t, 0, 0.18) * (1 - smoothstep(s.t, 0.40, 0.85));
    s.antes = [Neck, Head].map(h => [h, h.quaternion.clone()]);
    Neck.rotateX(0.34 * va); Head.rotateX(-0.24 * va);
    if (s.t > 0.85) this.soplo = null;
  }

  punos() { return LADOS.filter(l => this.cerradas[l]); }

  // Toca un clip y avisa (promesa) cuando acaba. velocidad: un número, o una función del fotograma
  tocar(clip, velocidad = 1) {
    const punos = this.punos();
    this.deshacer();
    if (punos.length) clip = this.trampa.cerrada(clip, punos);
    const accion = this.mixer.clipAction(clip), { turno } = this;
    this.actual?.stop();                  // al parar, los sitios vuelven a su casa
    if (this.oir) this.mixer.removeEventListener('finished', this.oir);      // el que se quedaba a medias no acaba nunca: si no, seguiría la próxima vez que se tocara ese mismo clip
    accion.reset().setLoop(THREE.LoopOnce, 1);
    accion.clampWhenFinished = true;
    this.ritmo = typeof velocidad === 'function' ? velocidad : null;
    accion.timeScale = this.ritmo ? velocidad(0) : velocidad;
    accion.play();
    this.actual = accion;
    return new Promise(fin => {
      const oir = this.oir = e => {
        if (e.action !== accion) return;
        this.mixer.removeEventListener('finished', oir);
        fin();
      };
      this.mixer.addEventListener('finished', oir);
    }).then(() => turno === this.turno ? undefined : new Promise(() => {}));      // por si acaba en el mismo fotograma en que se corta
  }

  // Trozo de un movimiento, entre dos fotogramas
  trozo(nombre, ini, fin) {
    const k = `${nombre}[${ini}-${fin}]`;
    if (!this.trozos[k]) {
      const c = this.clips[nombre].clone();
      c.name = k;
      for (const p of c.tracks) p.trim(ini / FPS, fin / FPS).shift(-ini / FPS);
      c.duration = (fin - ini) / FPS;
      this.trozos[k] = c;
    }
    return this.trozos[k];
  }

  // Lleva las manos a un movimiento: desde el reposo, o directamente desde el vaso que tuvieran cogido.
  // Al acabar un cruce o una bajada las manos se quedan en los vasos (this.cogido) hasta el siguiente o hasta reposo().
  async seguir(nombre, velocidad, trucos = {}) {
    const { ini, fin, n } = this.enlaces.tramo[nombre], de = this.cogido, suelta = !nombre.startsWith('levantar_');
    const sigueArriba = nombre.startsWith('bajar_');          // bajar_X empieza donde acabó levantar_X
    const truco = !!(trucos.Right || trucos.Left), izquierda = !!trucos.Left;
    this.sinTapar ||= truco;
    this.cogido = null;
    if (de && this.pesca) await this.pescar(de, nombre, velocidad);
    else if (de) await this.tocar(this.enlaces.clip(de, nombre), velocidad);
    else if (!sigueArriba) await this.tocar(this.enlaces.clip('reposo', nombre, this.punos()), Math.max(velocidad, VACIAS));
    this.sinTapar = truco;
    trucos = Object.fromEntries(LADOS.filter(l => trucos[l] && !this.cerradas[l]).map(l => [l, trucos[l]]));
    const robo = trucos.Right || trucos.Left ? this.trampa.robo(nombre, trucos) : null;
    await this.tocar(this.trozo(nombre, sigueArriba ? 0 : ini, robo ? robo.ini : suelta ? fin : n), velocidad);
    if (robo) await this.robar(robo, trucos, frenado(velocidad, this.topeRobo));
    this.sinTapar = izquierda;                                // si ha sido la izquierda, hasta que suelte el vaso: es cuando recoge la bola
    if (suelta) this.cogido = nombre;
  }

  // Toca un clip mientras la bola sigue su propio camino
  async conBola(clip, puntos, velocidad) {
    this.escena.add(this.bola);
    this.bola.scale.setScalar(1);
    this.bola.position.copy(puntos[0]);
    const fin = this.tocar(clip, velocidad);
    this.viaje = { accion: this.actual, puntos };
    await fin;
    this.viaje = null;
  }

  async robar({ clip, bola }, trucos, velocidad) {
    this.alRobar?.();
    this.alRobar = null;
    const ladron = LADOS.find(l => trucos[l] === 'roba');
    if (ladron) {
      this.sitioBola = null;
      this.enMano = ladron;
      await this.conBola(clip, bola, velocidad);
      if (ladron === 'Right') this.trampa.coger(this.bola, ladron);
      else this.pesca = true;
    } else await this.tocar(clip, velocidad);
    for (const l of LADOS) if (trucos[l] && !(l === 'Left' && ladron === l)) this.cerradas[l] = true;
  }

  // La izquierda recoge la bola que dejó detrás del vaso y sigue hasta el próximo movimiento
  async pescar(de, a, velocidad) {
    const { clip, bola } = this.trampa.pesca(de, a, LADOS.filter(l => l === 'Left' || this.cerradas[l]));
    this.pesca = false;
    await this.conBola(clip, bola, recogida(velocidad, this.topeRobo));
    this.trampa.coger(this.bola, 'Left');
    this.cerradas.Left = true;
  }

  // Enseña una mano o las dos (hay que estar en reposo). La que tenga la bola la deja en la mesa.
  async mostrar(velocidad, lados = LADOS) {
    const { clip, bola } = this.trampa.mostrar(lados, this.punos()), mano = this.enMano;
    for (const l of lados) this.cerradas[l] = false;
    if (lados.includes(mano)) {
      await this.conBola(clip, bola[mano], velocidad);
      this.enMano = null;
      this.fuera = FUERA[mano];
    } else await this.tocar(clip, velocidad);
    await this.reposo();
  }

  // Abre las manos que tenga cerradas (en reposo)
  async abrir(velocidad) {
    const lados = this.punos();
    if (!lados.length) return;
    this.cerradas = { Right: false, Left: false };
    await this.tocar(this.trampa.abrir(lados), velocidad);
    await this.reposo();
  }

  // La bola rueda desde delante de los vasos hasta un sitio, con el vaso ya levantado
  async rodar(sitio) {
    const fin = this.casa[sitio].clone().setY(this.fuera.y), de = this.fuera, n = 14;
    const puntos = Array.from({ length: n + 1 }, (_, i) => de.clone().lerp(fin, 1 - (1 - i / n) ** 2));
    await new Promise(ok => { this.viaje = { puntos, t: 0, fin: ok }; });
    this.ponerBola(sitio);
  }

  // Suelta los vasos, si los tenía cogidos, y se queda con las manos en la mesa
  async reposo(velocidad = 1) {
    const de = this.cogido;
    this.cogido = null;
    if (de && this.pesca) await this.pescar(de, 'reposo', velocidad);
    else if (de) await this.tocar(this.enlaces.clip(de, 'reposo', this.punos()), Math.max(velocidad, VACIAS));
    this.deshacer();
    this.actual?.stop();
    this.ritmo = null;
    const punos = this.punos(), clip = punos.length ? this.trampa.quieta(punos) : this.clips.reposo;
    this.actual = this.mixer.clipAction(clip).reset().setLoop(THREE.LoopRepeat, Infinity).play();
  }

  // Corta lo que esté haciendo y vuelve al reposo, con la bola debajo de un vaso. Lo que se estuviera esperando no acaba nunca
  parar() {
    this.turno++;
    if (this.oir) this.mixer.removeEventListener('finished', this.oir);
    this.deshacer();
    for (const [h, q] of this.soplo?.antes ?? []) h.quaternion.copy(q);
    this.cogido = this.viaje = this.alRobar = this.soplo = null;
    this.sinTapar = false;
    this.lento = this.paso = 1;
    this.cerradas = { Right: false, Left: false };
    this.ponerBola(this.sitioBola ?? 'B');
    this.reposo();
  }

  // Dónde está la bola, para volver a dejarla ahí después de repetir una jugada
  foto() { return { sitioBola: this.sitioBola, fuera: this.fuera }; }
  volverA({ sitioBola, fuera }) {
    this.parar();
    this.ponerBola(sitioBola ?? 'B');
    if (!fuera) return;
    this.sitioBola = null;
    this.fuera = fuera;
    this.bola.position.copy(fuera);
  }

  // Deja la bola quieta en la mesa, en el sitio indicado
  ponerBola(sitio) {
    this.sitioBola = sitio;
    this.enMano = this.fuera = null;
    this.pesca = false;
    this.escena.add(this.bola);
    this.bola.scale.setScalar(1);
    this.bola.position.copy(this.casa[sitio]);
    this.bola.position.y += ALTO_BOLA;
  }

  // Cambia dos vasos. Si uno tapa la bola, la bola viaja con él.
  // trucos: { Right, Left }. 'roba' se guarda la bola (mira trampa.puede); 'farol' solo cierra la mano.
  async cruzar(de, a, velocidad, trucos = {}) {
    if (this.sitioBola === de || this.sitioBola === a) {
      this.sitios[this.sitioBola].add(this.bola);
      this.bola.position.set(0, ALTO_BOLA, 0);
    }
    await this.seguir(`cruce_${de}${a}`, velocidad, trucos);
    if (this.enMano) return;
    this.ponerBola(this.sitioBola === de ? a : this.sitioBola === a ? de : this.sitioBola);
  }

  levantar(sitio, velocidad) { return this.seguir('levantar_' + sitio, velocidad); }
  bajar(sitio, velocidad) { return this.seguir('bajar_' + sitio, velocidad); }

  // Sitio del vaso que hay bajo el ratón (o null)
  vasoEn(raycaster) {
    const toque = raycaster.intersectObjects(this.vasos, true)[0];
    if (!toque) return null;
    let o = toque.object;
    while (!o.name.startsWith('sitio_')) o = o.parent;
    return o.name.slice(-1);
  }
}
