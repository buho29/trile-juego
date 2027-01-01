// La repetición: al perder, lo que ha visto el loro con su catalejo. Enseña a cámara lenta cómo te robó la bola, dónde cambiaste de vaso sin darte cuenta
// o que solo fingía. Vuelve a hacer la jugada con el modelo, desde otro sitio, y al acabar lo deja todo como estaba.
import * as THREE from 'three';
import { donde, despiste } from './mezcla.js';

const RAD = Math.PI / 180, V = (...a) => new THREE.Vector3(...a);
// Desde dónde se ve cada robo sin que tape un brazo: giro de la cámara, en grados, según la mano y el cambio de vasos (0 es donde te sientas tú)
const DESDE = { Right: { AB: -118, AC: -118, BA: -100, BC: -118, CA: -105, CB: -90 }, Left: { AB: 118, AC: 118, BC: 118, BA: 122, CA: 122, CB: 128 } };
const LEJOS = [0.90, 40], MEDIO = [0.68, 35], CERCA = [0.46, 30], RECOGE = [0.60, 33];     // distancia y altura (grados) de cada tirón del zoom, y de la recogida de la izquierda
const ROBA = 0.17, FINGE = 0.24;                   // lo lento que va cada truco: partes de su velocidad
const SEPARA = [900, 0.01];                        // con la derecha, la bola se ve unas décimas: se para ahí esos milisegundos, casi del todo
const MANO = { Right: 'derecha', Left: 'izquierda' };

export class Repeticion {
  // espera(ms) se puede cortar; ui: { repetir, chivar, marcas, anunciar, detallar }
  constructor({ trile, control, vida, ui, sonido, catalejo, espera }) { Object.assign(this, { trile, control, vida, ui, sonido, catalejo, espera }); }

  // Qué merece la pena repetir de una ronda perdida. jugada: { pasos (los que se hicieron), sitio (donde empezó la bola) }
  elegir({ pasos, sitio }, { elegido, robada, acusado }) {
    const de = truco => pasos.findLastIndex(p => Object.values(p.trucos).includes(truco));
    if (robada) return { que: 'robo', paso: de('roba') };
    if (acusado) { const paso = de('farol'); return paso >= 0 ? { que: 'farol', paso } : null; }
    return elegido ? { que: 'despiste', ...(despiste(pasos, donde(pasos, sitio, pasos.length), elegido) ?? { paso: Math.max(pasos.length - 2, 0), bola: donde(pasos, sitio, Math.max(pasos.length - 2, 0)), otro: null }) } : null;
  }

  // Cómo sale el loro: mirando por el catalejo, con los textos arriba, o contándotelo en su bocadillo
  loro(toma) { return toma.que === 'despiste' ? 'cuenta' : 'mira'; }

  // Lo que cuenta el loro, en su bocadillo, y lo que se le oye (voz_loro.js)
  dice(voz, ...textos) { this.ui.chivar(...textos); this.catalejo.loro.hablar(voz); }

  // Hace la repetición. No devuelve nada a su sitio: de eso se encarga quien la pide, también si se corta a medias
  async hacer({ pasos, sitio }, toma) {
    this.vida.estado = 'quieto';
    this.trile.parar();
    this.trile.topeRobo = 3;
    this.ui.repetir(this.loro(toma));
    await this[toma.que]({ pasos, sitio, ...toma });
  }

  // Apunta al vaso y un poco hacia lo que hay que ver (punto), para que no quede en el borde del cristal. La izquierda trabaja por encima del vaso: se mira más arriba
  plano(sitio, giro, [dist, alto], lado, punto) {
    const c = this.trile.casa[sitio], mira = V(c.x * 0.92, lado === 'Left' ? -0.25 : -0.285, c.z + 0.045);
    return { giro: giro * RAD, alto: alto * RAD, dist, mira: punto ? mira.lerp(punto, 0.35) : mira };
  }

  // Empieza el cambio de vasos y espera a que empiece el truco. A partir de ahí, a cámara lenta y acercándose a tirones, cada uno con una vuelta del catalejo. adonde(): el punto que hay que ver
  async truco({ de, a }, lado, que, lento, adonde) {
    const { trile, control, catalejo, espera } = this, sitio = lado === 'Right' ? a : de, giro = DESDE[lado][de + a];
    control.fijar(this.plano(sitio, giro, LEJOS, lado));
    const empieza = new Promise(ok => { trile.alRobar = ok; }), cambio = trile.cruzar(de, a, 3, { [lado]: que });
    await espera(260);
    await empieza;
    trile.lento = lento;
    catalejo.enfocar();
    await espera(20);                             // en este mismo instante, los huesos están cambiando de movimiento
    const punto = adonde();
    await control.plano(this.plano(sitio, giro, MEDIO, lado, punto), 0.10);
    await espera(230);
    catalejo.enfocar();
    await control.plano(this.plano(sitio, giro, CERCA, lado, punto), 0.10);
    return cambio;
  }

  presumir() { this.ui.anunciar('Míralo otra vez', '¡Rrrk! *¡Lo he visto todo!*'); this.catalejo.loro.hablar('¡Lo he visto todo!'); }

  async robo({ pasos, sitio, paso }) {
    const { trile, ui, catalejo, espera } = this, p = pasos[paso], lado = Object.keys(p.trucos).find(l => p.trucos[l] === 'roba');
    trile.ponerBola(donde(pasos, sitio, paso));
    this.presumir();
    const cambio = this.truco(p, lado, 'roba', ROBA, () => trile.trampa.robo(`cruce_${p.de}${p.a}`, { [lado]: 'roba' }).bola.at(-1));      // donde acaba la bola
    // el rotulador rodea la bola en cuanto sale del vaso
    const bola = () => trile.bola.getWorldPosition(V());
    for (let i = 0; i < 400 && !(trile.viaje && trile.viaje.accion && trile.viaje.accion.time * 24 > 7); i++) await espera(15);
    ui.marcas([{ punto: bola, radio: 0.030, clase: 'roja', dibuja: true }]);
    ui.anunciar('Aquí te la robó', lado === 'Right' ? 'La saca por detrás del vaso' : 'La deja *detrás del vaso*…');
    catalejo.brincar();
    this.sonido.rotulador();
    if (lado === 'Right') {
      trile.lento = SEPARA[1];
      await espera(SEPARA[0]);
      trile.lento = ROBA;
    }
    await cambio;
    if (lado === 'Left') {                              // la izquierda la recoge al soltar el vaso
      trile.lento = 0.62;
      ui.detallar('…y la recoge al soltarlo');
      catalejo.enfocar();
      this.control.plano(this.plano(p.de, DESDE.Left[p.de + p.a], RECOGE, 'Left', trile.trampa.pesca(trile.cogido, 'reposo').bola.at(-1)), 0.5);
      await trile.reposo(1.5);
    }
    trile.lento = 0.05;
    ui.detallar(`Se la guarda en la mano *${MANO[lado]}*`);
    await espera(1500);
  }

  async farol({ pasos, sitio, paso }) {
    const { trile, ui, catalejo, espera } = this, p = pasos[paso], lado = Object.keys(p.trucos).find(l => p.trucos[l] === 'farol');
    trile.ponerBola(donde(pasos, sitio, paso));
    this.presumir();
    const { hueso } = trile.enlaces, dedos = () => hueso[lado + 'HandRing2'].getWorldPosition(V()).lerp(hueso[lado + 'HandPinky2'].getWorldPosition(V()), 0.5);
    // los dedos van con el vaso: donde lo suelte, estarán igual de lejos de él
    const [lleva, deja] = lado === 'Right' ? [p.de, p.a] : [p.a, p.de];
    const cambio = this.truco(p, lado, 'farol', FINGE, () => dedos().sub(trile.sitios[lleva].position).add(trile.casa[deja]));
    for (let i = 0; i < 400 && trile.lento === 1; i++) await espera(30);
    await espera(620);
    ui.marcas([{ punto: dedos, radio: 0.034, clase: 'roja', dibuja: true }]);
    ui.anunciar('Solo fingía', 'Dobla los dedos, pero *no lleva nada*');
    catalejo.brincar();
    this.sonido.rotulador();
    await cambio;
    trile.lento = 0.05;
    await espera(1300);
  }

  async despiste({ pasos, paso, bola, otro }) {
    const { trile, control, ui, catalejo, espera } = this, antes = paso > 0 ? pasos[paso - 1] : null, vuelve = (s, p) => p && s ? donde([p], s, 1) : s;
    let b = vuelve(bola, antes), o = vuelve(otro, antes);        // un cambio antes, para coger el hilo
    const plano = dist => ({ giro: 0, alto: 66 * RAD, dist, mira: V(0, -0.31, -0.43) });
    control.fijar(plano(0.86));
    trile.ponerBola(b);
    const en = s => () => trile.sitios[s].getWorldPosition(V()).add(V(0, 0.05, 0));
    const marcar = dibuja => ui.marcas([{ punto: en(b), radio: 0.062, clase: 'roja', dibuja, letra: 'La bola' }, ...(o ? [{ punto: en(o), radio: 0.062, clase: 'clara', dibuja, letra: 'El que elegiste' }] : [])]);
    this.dice('¡Mira otra vez!', '¡Rrrk! ¡Mira otra vez!', o ? 'Sigue *los dos vasos*' : 'Sigue *la bola*');
    await espera(260);                            // con el cristal ya abierto
    marcar(true);
    this.sonido.rotulador();
    await espera(640);
    const lista = [...(antes ? [[antes, 3.8]] : []), [pasos[paso], o ? 2 : 2.4], ...(o ? [] : pasos.slice(paso + 1).map(p => [p, 2.4]))];
    for (const [i, [p, v]] of lista.entries()) {
      if (o && p === pasos[paso]) { this.dice('¡Aquí se te fue!', '¡Aquí se te fue!', 'Se cruzan *el uno con el otro*'); catalejo.brincar(); catalejo.enfocar(); control.plano(plano(0.80), 0.10); }
      await trile.cruzar(p.de, p.a, v, {});
      b = vuelve(b, p); o = vuelve(o, p);
      if (i < lista.length - 1) marcar(false);
    }
    // los vasos siguen donde han acabado hasta el siguiente movimiento: las marcas se quedan con ellos
    this.dice(...(o ? ['¡Con el otro, con el otro!', 'Y te quedaste *con el otro*'] : ['¡Era este, era este!', '¡Era *este*!']));
    catalejo.brincar();
    await espera(1200);
  }
}
