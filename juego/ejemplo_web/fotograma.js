// Lo que se hace en cada fotograma, y cómo se para.
import * as THREE from 'three';
import { SITIOS } from './trile.js';
import { arte } from './escena.js';
import { ui } from './interfaz.js';
import { IMAGEN } from './ajustes.js';
import { AJUSTES } from './dificultad.js';
import { Aviso } from './aviso.js';
import { Vineta } from './vineta.js';
import { tiempo, esperas } from './tiempo.js';
import { sonido, renderer, efectos, escena, camara, catalejo, trile, copas, vida, loro, corrillo, control, fichas, tono, bar } from './mundo.js';
import { mesa } from './estado.js';
import { comentar } from './habla.js';
import { seVeEn, retratos } from './sorpresas.js';

// Con un diálogo abierto (menos el de la dificultad) no se calcula ni se dibuja nada: la imagen se queda como estaba y el audio se duerme
export function parar(si) {
  tiempo.parado = si;
  sonido.dormir(si);
  if (si) { renderer.setAnimationLoop(null); ui.fps(0); }
  else { reloj.reset(); deCero(); renderer.setAnimationLoop(siToca); }
}
export const aviso = new Aviso(renderer, [arte('pirata/tablero.webp'), arte('pirata/tabla.webp')]), vineta = new Vineta(renderer), apostando = document.getElementById('apostar');
export function dibujar(dt = 0) {
  efectos.dibujar(escena, camara, dt);
  aviso.dibujar(tiempo.ahora, ui, apostando);
  if (!ui.repitiendo) vineta.dibujar();         // en la repetición solo importan las manos
  catalejo.dibujar(dt);
}
addEventListener('resize', () => { if (tiempo.parado) dibujar(); });

// ---------- Cada fotograma ----------
const pos = Object.fromEntries([...SITIOS, 'bola'].map(s => [s, new THREE.Vector3()])), q = new THREE.Vector3(), alto = {};
let movia = null;                              // el movimiento del fotograma anterior
function oir(dt) {
  if (!sonido.ctx || dt <= 0) return;
  const robando = trile.actual?.getClip().name.includes('!'), sigue = trile.actual === movia;     // el robo suena igual que un cruce
  movia = trile.actual;
  for (const s in pos) {
    (s === 'bola' ? trile.bola : trile.sitios[s]).getWorldPosition(q);
    const v = q.distanceTo(pos[s]) / dt, y = s === 'bola' ? 0 : q.y - trile.casa[s].y;
    const suena = s === 'bola' ? !!trile.viaje && !trile.viaje.accion : !ui.repitiendo && (robando || y < 0.004);        // y no deja pista. En la repetición no rozan: a cámara lenta sonaban a golpes
    // Al cambiar de movimiento los vasos se renombran, o vuelven a su sitio, de un salto: no se han movido, y con pocos fps sonaba como un golpe
    if (sigue || s === 'bola') sonido.roce(s, !suena || v > 9 ? 0 : v, q.clone().project(camara).x);
    if (s !== 'bola') {
      if (alto[s] > 0.004 && y <= 0.004 && !robando) sonido.posar();
      alto[s] = robando ? 0 : y;
    }
    pos[s].copy(q);
  }
  sonido.roce('copa', copas.roza, copas.lado);
  sonido.roce('gafas', efectos.frota * 0.5, efectos.raton.x * 2 / camara.aspect);
}
// Lo que va pegado a algo de la sala: el bocadillo de Barbabola, los círculos de la repetición y el lado que dice quien te chiva
function proyectar(punto) {
  const hondo = -q.copy(punto).applyMatrix4(camara.matrixWorldInverse).z;
  q.applyMatrix4(camara.projectionMatrix);
  return { x: (q.x + 1) / 2 * innerWidth, y: (1 - q.y) / 2 * innerHeight, metro: camara.projectionMatrix.elements[5] / 2 * innerHeight / Math.max(hondo, 0.05) };
}
// Desde el hueso de la cabeza: dónde tiene la boca, y cuánto hay de ahí al bocadillo
const boca = new THREE.Vector3(), BOCA = trile.enlaces.suyo?.boca ?? { sitio: [0, 0.03, 0.04], lado: 0.10 };
let espiando = 0;                              // segundos que llevas asomándote por un lado o por detrás; al decírtelo, descansa un rato
function acompanar(dt) {
  if (vida.voz) {
    const { x, y, metro } = proyectar(boca.set(...BOCA.sitio).applyQuaternion(trile.enlaces.hueso.Head.getWorldQuaternion(new THREE.Quaternion())).add(trile.enlaces.hueso.Head.getWorldPosition(q)));
    const l = proyectar(loro.pecho), tope = loro.g.visible && l.x > x ? l.x - l.metro * 0.13 : innerWidth;      // que no tape al loro
    ui.situarBocadillo(x, y, metro * BOCA.lado, tope);
  }
  if (ui.marcadas.length) ui.situarMarcas(proyectar, catalejo.trazo);
  const c = mesa.chivatazo;
  if (c && !c.juzgado && c.lado !== null) {
    const lado = seVeEn(c.dice);
    if (lado !== c.lado) { c.lado = lado; ui.gancho({ foto: retratos[c.quien.clave], nombre: corrillo.nombre(c.quien), texto: corrillo.texto(c, lado), historia: c.quien.dichos }, true); }
  }
  const asomado = !control.menu && !control.cine && ['espera', 'mezcla'].includes(vida.estado) && Math.cos(control.ahora.giro) < 0.35;
  espiando = asomado ? espiando + dt : Math.min(espiando, 0);
  if (espiando > 1.6) {
    espiando = -45;
    vida.mirar('tu', 1.8);
    if (!vida.voz) comentar('espia', { siempre: true });
  }
}
const reloj = new THREE.Timer();
let contados = 0, desde = 0;               // para el visor de fps
export const deCero = () => { contados = desde = 0; };
export function fotograma(t) {
  reloj.update(t);
  const dt = THREE.MathUtils.clamp(reloj.getDelta(), 0, 0.1);
  if (!desde) desde = t;
  else if (++contados && t - desde >= 500) { ui.fps(Math.round(contados * 1000 / (t - desde))); contados = 0; desde = t; }
  tiempo.ahora += dt;
  for (const e of esperas) if (tiempo.ahora >= e.hasta) { esperas.delete(e); e.ok(); }
  if (dt) trile.update(dt);
  control.update(dt);
  copas.update(dt, camara);
  fichas.update(dt);
  acompanar(dt);
  tono.update(dt);
  bar.update?.(dt, { parte: document.body.dataset.pantalla === 'menu' ? 1 : mesa.banca / AJUSTES.banca, camara, mira: control.mira });
  loro.update(dt);
  loro.apartar(camara, control.mira);
  oir(dt);
  for (const v of trile.vasos) v.traverse(o => {
    if (o.isMesh) o.material.emissiveIntensity += ((v.name.endsWith(mesa.resaltado) ? 0.42 : 0) - o.material.emissiveIntensity) * Math.min(dt * 14, 1);
  });
  dibujar(dt);
}
// Con límite de fps (IMAGEN, en ajustes.js), los avisos de la pantalla que llegan antes de tiempo se dejan pasar. Se cuenta desde cuándo tocaba y no desde
// cuándo se dibujó: así la media sale la pedida aunque no encaje con los hercios de la pantalla. El milisegundo es lo que baila el reloj del navegador
let toca = 0;
export function siToca(t) {
  if (IMAGEN.fps) {
    if (t < toca - 1) return;
    toca = Math.max(toca + 1000 / IMAGEN.fps, t);
  }
  fotograma(t);
}
