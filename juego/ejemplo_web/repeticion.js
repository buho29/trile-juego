// La repetición: al perder, lo que ha grabado la cámara del bar. Enseña a cámara lenta cómo te robó la bola, dónde cambiaste de vaso sin darte cuenta
// o que solo fingía. Vuelve a hacer la jugada con el modelo, desde otro sitio, y al acabar lo deja todo como estaba.
import * as THREE from 'three';
import { donde, despiste } from './mezcla.js';

const RAD = Math.PI / 180, V = (...a) => new THREE.Vector3(...a);
// Desde dónde se ve cada robo sin que tape un brazo: giro de la cámara, en grados, según la mano y el cambio de vasos (0 es donde te sientas tú)
const DESDE = { Right: { AB: -118, AC: -118, BA: -100, BC: -118, CA: -105, CB: -90 }, Left: { AB: 118, AC: 118, BC: 118, BA: 122, CA: 122, CB: 128 } };
const LEJOS = [1.05, 40], MEDIO = [0.72, 35], CERCA = [0.46, 30];     // distancia y altura (grados) de cada tirón del zoom
const MANO = { Right: 'derecha', Left: 'izquierda' };

export class Repeticion {
  // reloj: { espera(ms) } que se puede cortar; ui: { camara, marcas, anunciar }
  constructor({ trile, control, vida, ui, sonido, espera }) { Object.assign(this, { trile, control, vida, ui, sonido, espera }); }

  // Qué merece la pena repetir de una ronda perdida. jugada: { pasos (los que se hicieron), sitio (donde empezó la bola) }
  elegir({ pasos, sitio }, { elegido, robada, acusado }) {
    const de = truco => pasos.findLastIndex(p => Object.values(p.trucos).includes(truco));
    if (robada) return { que: 'robo', paso: de('roba') };
    if (acusado) { const paso = de('farol'); return paso >= 0 ? { que: 'farol', paso } : null; }
    return elegido ? { que: 'despiste', ...(despiste(pasos, donde(pasos, sitio, pasos.length), elegido) ?? { paso: Math.max(pasos.length - 2, 0), bola: donde(pasos, sitio, Math.max(pasos.length - 2, 0)), otro: null }) } : null;
  }

  // Hace la repetición. No devuelve nada a su sitio: de eso se encarga quien la pide, también si se corta a medias
  async hacer({ pasos, sitio }, toma) {
    this.vida.estado = 'quieto';
    this.trile.parar();
    this.trile.topeRobo = 3;
    await this[toma.que]({ pasos, sitio, ...toma });
  }

  // La izquierda trabaja por encima del vaso: se apunta más arriba, para que no la tapen los textos
  plano(sitio, giro, [dist, alto], lado) { const c = this.trile.casa[sitio]; return { giro: giro * RAD, alto: alto * RAD, dist, mira: V(c.x * 0.92, lado === 'Left' ? -0.25 : -0.285, c.z + 0.045) }; }

  // Empieza el cambio de vasos y espera a que empiece el truco. A partir de ahí, a cámara lenta y con el zoom a tirones
  async truco({ de, a }, lado, que, lento) {
    const { trile, control, espera } = this, sitio = lado === 'Right' ? a : de, giro = DESDE[lado][de + a];
    control.fijar(this.plano(sitio, giro, LEJOS, lado));
    this.ui.camara('CAM 2 · BARRA');
    const empieza = new Promise(ok => { trile.alRobar = ok; }), cambio = trile.cruzar(de, a, 3, { [lado]: que });
    await espera(260);
    await empieza;
    trile.lento = lento;
    this.sonido.zoom();
    await control.plano(this.plano(sitio, giro, MEDIO, lado), 0.10);
    await espera(230);
    this.sonido.zoom();
    await control.plano(this.plano(sitio, giro, CERCA, lado), 0.10);
    return cambio;
  }

  async robo({ pasos, sitio, paso }) {
    const { trile, ui, espera } = this, p = pasos[paso], lado = Object.keys(p.trucos).find(l => p.trucos[l] === 'roba');
    trile.ponerBola(donde(pasos, sitio, paso));
    ui.anunciar('Míralo otra vez', 'Lo ha grabado *la cámara del bar*');
    const cambio = this.truco(p, lado, 'roba', 0.17);
    // el rotulador rodea la bola en cuanto sale del vaso
    const bola = () => trile.bola.getWorldPosition(V());
    for (let i = 0; i < 400 && !(trile.viaje && trile.viaje.accion && trile.viaje.accion.time * 24 > 7); i++) await espera(30);
    ui.marcas([{ punto: bola, radio: 0.030, clase: 'roja', dibuja: true }]);
    ui.anunciar('Aquí te la robó', lado === 'Right' ? 'La saca por detrás del vaso' : 'La deja *detrás del vaso*…');
    this.sonido.rotulador();
    await cambio;
    if (lado === 'Left') {                              // la izquierda la recoge al soltar el vaso
      trile.lento = 0.62;
      ui.detallar('…y la recoge al soltarlo');
      await trile.reposo(1.5);
    }
    trile.lento = 0.05;
    ui.detallar(`Se la guarda en la mano *${MANO[lado]}*`);
    await espera(1500);
  }

  async farol({ pasos, sitio, paso }) {
    const { trile, ui, espera } = this, p = pasos[paso], lado = Object.keys(p.trucos).find(l => p.trucos[l] === 'farol');
    trile.ponerBola(donde(pasos, sitio, paso));
    ui.anunciar('Míralo otra vez', 'Lo ha grabado *la cámara del bar*');
    const cambio = this.truco(p, lado, 'farol', 0.24), { hueso } = trile.enlaces;
    for (let i = 0; i < 400 && trile.lento === 1; i++) await espera(30);
    await espera(620);
    const dedos = () => hueso[lado + 'HandRing2'].getWorldPosition(V()).lerp(hueso[lado + 'HandPinky2'].getWorldPosition(V()), 0.5);
    ui.marcas([{ punto: dedos, radio: 0.034, clase: 'roja', dibuja: true }]);
    ui.anunciar('Solo fingía', 'Dobla los dedos, pero *no lleva nada*');
    this.sonido.rotulador();
    await cambio;
    trile.lento = 0.05;
    await espera(1300);
  }

  async despiste({ pasos, paso, bola, otro }) {
    const { trile, control, ui, espera } = this, antes = paso > 0 ? pasos[paso - 1] : null, vuelve = (s, p) => p && s ? donde([p], s, 1) : s;
    let b = vuelve(bola, antes), o = vuelve(otro, antes);        // un cambio antes, para coger el hilo
    control.fijar({ giro: 0, alto: 66 * RAD, dist: 0.86, mira: V(0, -0.31, -0.43) });
    ui.camara('CAM 1 · TECHO');
    trile.ponerBola(b);
    const en = s => () => trile.sitios[s].getWorldPosition(V()).add(V(0, 0.05, 0));
    const marcar = dibuja => ui.marcas([{ punto: en(b), radio: 0.062, clase: 'roja', dibuja, letra: 'La bola' }, ...(o ? [{ punto: en(o), radio: 0.062, clase: 'clara', dibuja, letra: 'El que elegiste' }] : [])]);
    marcar(true);
    ui.anunciar('Míralo otra vez', o ? 'Sigue *los dos vasos*' : 'Sigue *la bola*');
    this.sonido.rotulador();
    await espera(850);
    const lista = [...(antes ? [[antes, 3.8]] : []), [pasos[paso], o ? 2 : 2.4], ...(o ? [] : pasos.slice(paso + 1).map(p => [p, 2.4]))];
    for (const [i, [p, v]] of lista.entries()) {
      if (o && p === pasos[paso]) { ui.anunciar('Aquí se te fue', 'Se cruzan *el uno con el otro*'); this.sonido.zoom(); control.plano({ giro: 0, alto: 66 * RAD, dist: 0.68, mira: V(0, -0.31, -0.43) }, 0.10); }
      await trile.cruzar(p.de, p.a, v, {});
      b = vuelve(b, p); o = vuelve(o, p);
      if (i < lista.length - 1) marcar(false);
    }
    // los vasos siguen donde han acabado hasta el siguiente movimiento: las marcas se quedan con ellos
    ui.anunciar(o ? 'Y te quedaste con el otro' : 'Era este', '');
    await espera(1200);
  }
}
