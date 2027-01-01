// Cámara que mueve el jugador: arrastrar gira alrededor de la mesa; rueda o pellizco acerca y aleja.
import * as THREE from 'three';

const LEJOS = new THREE.Vector3(0, -0.16, -0.2);   // adónde mira de lejos (Barbabola y la mesa). Este y el siguiente los cambia sentar(), con lo que diga el modelo
const CERCA = new THREE.Vector3(0, -0.27, -0.43);  // adónde mira de cerca (los vasos)
const INICIO = { giro: 0, alto: 0.3417, dist: 1.55 };    // el jugador, sentado enfrente de Barbabola
const MIN = 0.55, MIN_DETRAS = 0.9, MAX = 2.4;     // distancias; por detrás más, para no meterse en Barbabola
const ALTO_MAX = 1.48, SUELO = -0.3413 + 0.05;     // casi a plomo; nunca por debajo de la mesa
const POR_PIXEL = 0.005, TOQUE = 8;                // radianes por píxel; píxeles que aún cuentan como toque
const SUAVE = 14;                                  // más alto, sigue antes al ratón
const MENU = { giro: -0.62, alto: 0.20, dist: 1.42 };       // plano del menú: de lado y más cerca, meciéndose
const CAMPO = 38;                                  // ángulo vertical; en pantallas estrechas se abre para que quepan los tres vasos

const BAJA = 0.06;                                 // parte de la altura que se baja la imagen

export class Camara {
  constructor(camara, lienzo) {
    this.camara = camara;
    this.lienzo = lienzo;
    this.menu = true;                              // plano del menú: no se puede mover
    this.aparte = 1;                               // cuánto se aparta Barbabola para dejar sitio al menú (0 a 1)
    this.tapado = { abajo: 0, lado: 0 };           // píxeles que tapa el panel de pruebas en un móvil, por abajo o por la derecha
    this.baja = BAJA;                              // quien lleve un sombrero alto puede pedir más
    this.planoMenu = MENU;                         // y cada sitio puede traer el suyo
    this.corrida = { abajo: 0, lado: 0 };          // y los que lleva corrida la imagen para que se siga viendo la mesa
    this.tiempo = 0;
    this.lento = 0;                                // segundos que quedan de movimiento lento, al entrar en la partida
    this.meta = { ...MENU };                       // adónde va
    this.ahora = { ...MENU };                    // dónde está, siguiéndola con suavidad
    this.dedos = new Map();
    this.arrastrando = false;
    this.alTocar = null;                           // se llama al pulsar y soltar sin arrastrar
    this.alMover = null;                           // se llama con true al apartarse de la vista inicial, con false al volver
    this.limpia = null;                            // dice si un dedo que se apoya ahí va a limpiar las gafas: ese no gira la cámara
    this.limpiando = false;
    this.mira = new THREE.Vector3();
    this.cine = null;                              // plano dirigido: mientras dura, el jugador no puede mover la cámara
    this.lente = null;                             // en la repetición, el cristal por el que se ve (catalejo.js): x e y, dónde cae lo que mira la cámara; alto, lo que mediría la escena entera
    lienzo.style.touchAction = 'none';
    lienzo.addEventListener('pointerdown', e => this.pulsa(e));
    lienzo.addEventListener('pointermove', e => this.mueve(e));
    lienzo.addEventListener('pointerup', e => this.suelta(e, true));
    lienzo.addEventListener('pointercancel', e => this.suelta(e, false));
    lienzo.addEventListener('wheel', e => {
      e.preventDefault();
      if (this.menu || this.cine) return;
      const paso = e.deltaY * (e.deltaMode === 1 ? 33 : e.deltaMode === 2 ? 400 : 1);
      this.acercar(Math.exp(THREE.MathUtils.clamp(paso, -300, 300) * (e.ctrlKey ? 0.008 : 0.0012)));
    }, { passive: false });
    this.colocar();
  }

  // Dónde se sienta el jugador, adónde mira y el plano del menú: vienen de las cámaras de barbabola_completo.blend
  sentar({ mira, juego, menu }) {
    LEJOS.copy(mira);
    Object.assign(INICIO, juego);
    this.planoMenu = menu;
    Object.assign(this.meta, menu);
    Object.assign(this.ahora, menu);
  }

  pulsa(e) {
    if (e.button !== 0 || this.menu || this.cine) return;
    this.lienzo.setPointerCapture(e.pointerId);
    if (!this.dedos.size) { this.arrastrando = false; this.limpiando = e.pointerType === 'touch' && !!this.limpia?.(e); }
    else this.arrastrando = true;                  // con dos dedos ya no es un toque
    this.dedos.set(e.pointerId, { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY });
  }

  mueve(e) {
    const d = this.dedos.get(e.pointerId);
    if (!d) return;
    const antes = this.separacion(), dx = e.clientX - d.x, dy = e.clientY - d.y;
    if (!this.arrastrando) {
      if (Math.hypot(e.clientX - d.x0, e.clientY - d.y0) < TOQUE) return;
      this.arrastrando = true;
      this.lienzo.style.cursor = 'grabbing';
    }
    d.x = e.clientX; d.y = e.clientY;
    if (this.dedos.size === 1) {
      if (this.limpiando) return;
      this.meta.giro += dx * POR_PIXEL;
      this.meta.alto += dy * POR_PIXEL;
      this.limitar();
    } else if (antes) this.acercar(antes / Math.max(this.separacion(), 1));
  }

  suelta(e, bien) {
    if (!this.dedos.delete(e.pointerId) || this.dedos.size) return;
    this.lienzo.style.cursor = '';
    const toque = bien && !this.arrastrando;
    this.arrastrando = false;
    if (toque) this.alTocar?.(e);
  }

  separacion() {
    const [a, b] = this.dedos.values();
    return b ? Math.hypot(a.x - b.x, a.y - b.y) : 0;
  }

  acercar(factor) { this.meta.dist *= factor; this.limitar(); }

  // Deja el menú y se sienta enfrente de Barbabola
  empezar() {
    this.menu = false;
    this.lento = 1.6;
    this.meta = { ...INICIO };
    this.alMover?.(false);
  }
  // Se levanta: vuelve al plano del menú, con Barbabola a un lado
  acabar() {
    this.cine = null;
    this.menu = true;
    this.lento = 2.2;
    this.dedos.clear();
    this.arrastrando = false;
    const vuelta = Math.PI * 2;
    this.ahora.giro -= Math.round(this.ahora.giro / vuelta) * vuelta;        // por el camino corto
    this.meta = { ...this.planoMenu };
  }

  // Lleva la cámara a un plano: giro, alto, dist y el punto adonde mira. sube: cuánto se levanta por el camino.
  // La promesa se cumple al llegar; la cámara se queda ahí hasta el siguiente plano o hasta volver()
  plano({ giro, alto, dist, mira }, segundos, sube = 0) {
    const vuelta = Math.PI * 2, de = { ...this.ahora, mira: this.mira.clone() };
    this.alMover?.(false);
    return new Promise(ok => {
      this.cine = { de, a: { giro: giro + Math.round((de.giro - giro) / vuelta) * vuelta, alto, dist, mira }, t: 0, segundos, sube, ok };
    });
  }

  // Corta a un plano, sin camino
  fijar(plano) {
    const { giro, alto, dist, mira } = plano;
    this.ahora = { giro, alto, dist };
    this.cine = { de: { ...plano }, a: { ...plano }, t: 1, segundos: 1, sube: 0, ok() {} };
    this.mira.copy(mira);
    this.situar();
  }

  // Le devuelve la cámara al jugador de golpe, en esa vista
  soltar(vista) {
    this.cine = null;
    this.meta = { ...vista };
    this.ahora = { ...vista };
    this.colocar();
  }

  get vista() { return { ...this.meta }; }

  // Le devuelve la cámara al jugador, en la vista inicial o en la que le digan
  async volver(segundos, vista = INICIO) {
    if (!this.cine) return;
    const v = { ...vista }, mira = LEJOS.clone().lerp(CERCA, this.dentro(v));
    await this.plano({ ...v, mira }, segundos);
    this.cine = null;
    this.meta = { ...v };
    this.ahora = { ...v };
    if (vista !== INICIO && ['giro', 'alto', 'dist'].some(c => Math.abs(v[c] - INICIO[c]) > 0.02)) this.alMover?.(true);
  }

  // Encaja el campo de visión en la ventana
  encajar(ancho, alto) {
    const c = this.camara, a = ancho / alto, t = Math.tan(CAMPO * Math.PI / 360);
    this.ancho = ancho; this.altura = alto;
    c.aspect = a;
    c.fov = 360 / Math.PI * Math.atan(t * Math.max(1, 0.92 / a));
    this.apartar();                                // actualiza también la proyección
  }

  // Vuelve a la vista inicial por el camino corto
  centrar() {
    const vuelta = Math.PI * 2;
    this.meta = { ...INICIO, giro: Math.round(this.meta.giro / vuelta) * vuelta };
    this.alMover?.(false);
  }

  limitar() {
    this.dentro(this.meta);
    this.alMover?.(true);
  }

  // Deja una vista dentro de los límites y devuelve cuánto se ha acercado a los vasos (0 a 1)
  dentro(v, max = MAX) {
    const min = THREE.MathUtils.lerp(MIN, MIN_DETRAS, THREE.MathUtils.smoothstep(-Math.cos(v.giro), 0, 1));
    v.dist = THREE.MathUtils.clamp(v.dist, min, max);
    const cerca = THREE.MathUtils.clamp((INICIO.dist - v.dist) / (INICIO.dist - MIN), 0, 1);
    const y = THREE.MathUtils.lerp(LEJOS.y, CERCA.y, cerca);
    v.alto = THREE.MathUtils.clamp(v.alto, Math.asin((SUELO - y) / v.dist), ALTO_MAX);
    return cerca;
  }

  update(dt) {
    this.tiempo += dt;
    if (this.menu) {
      const m = this.planoMenu;
      this.meta.dist = m.dist * (this.ancho / this.altura < 0.95 ? 1.06 : 1);
      this.meta.giro = m.giro + (m.mece ?? 1) * 0.16 * Math.sin(this.tiempo * 0.23);
      this.meta.alto = m.alto + (m.mece ?? 1) * 0.045 * Math.sin(this.tiempo * 0.31 + 1);
    }
    this.lento = Math.max(this.lento - dt, 0);
    const k = 1 - Math.exp(-(this.lento ? 3.2 : SUAVE) * dt);
    this.aparte += ((this.menu ? 1 : 0) - this.aparte) * (1 - Math.exp(-3.2 * dt));
    for (const c in this.corrida) this.corrida[c] += (this.tapado[c] / 2 - this.corrida[c]) * (1 - Math.exp(-9 * dt));
    this.apartar();
    if (this.cine) {
      const { de, a, segundos, sube, ok } = this.cine, t = this.cine.t = Math.min(this.cine.t + dt / segundos, 1);
      const u = THREE.MathUtils.smootherstep(t, 0, 1);
      for (const c in this.ahora) this.ahora[c] = THREE.MathUtils.lerp(de[c], a[c], u);
      this.ahora.alto += sube * Math.sin(Math.PI * u);
      this.mira.lerpVectors(de.mira, a.mira, u);
      this.situar();
      if (t === 1) ok();
      return;
    }
    for (const c in this.ahora) this.ahora[c] += (this.meta[c] - this.ahora[c]) * k;
    this.colocar();
  }

  // Desplaza la imagen: en el menú, a la derecha si la pantalla es ancha; jugando, un poco abajo para dejar sitio a los mensajes
  apartar() {
    const c = this.camara, x = this.aparte, l = this.lente;
    if (l) {                                       // siempre se ve el mismo trozo de mesa, mida lo que mida la ventana
      const z = l.alto / this.altura * Math.tan(c.fov * Math.PI / 360) / Math.tan(CAMPO * Math.PI / 360);
      return c.setViewOffset(this.ancho, this.altura, this.ancho / 2 - l.x / z, this.altura / 2 - l.y / z, this.ancho / z, this.altura / z);
    }
    const estrecha = this.ancho / this.altura < 0.95;
    c.setViewOffset(this.ancho, this.altura, (estrecha ? 0 : -0.21 * x * this.ancho) + this.corrida.lado, -(estrecha ? 0.10 : 0.04) * x * this.altura - this.baja * (1 - x) * this.altura + this.corrida.abajo, this.ancho, this.altura);
  }

  colocar() {
    this.mira.lerpVectors(LEJOS, CERCA, this.dentro(this.ahora, Math.max(MAX, this.ahora.dist)));      // el plano del menú puede quedar más lejos; de ahí vuelve sin saltos
    this.situar();
  }

  // Pone la cámara según this.ahora, mirando a this.mira
  situar() {
    const v = this.ahora, plano = v.dist * Math.cos(v.alto);
    this.camara.position.set(
      this.mira.x + plano * Math.sin(v.giro), this.mira.y + v.dist * Math.sin(v.alto), this.mira.z - plano * Math.cos(v.giro));
    this.camara.lookAt(this.mira);
    this.camara.updateMatrixWorld();
  }
}
