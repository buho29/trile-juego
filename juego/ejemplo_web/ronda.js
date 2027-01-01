// Una ronda: enseña la bola, mezcla y eliges vaso, o le pillas haciendo trampas. Después se cobra o se paga y, si has perdido, a veces el loro lo repite.
// Cada acierto sube la velocidad.
import * as THREE from 'three';
import { SITIOS } from './trile.js';
import { LADOS } from './trampa.js';
import { ui } from './interfaz.js';
import { enDinero } from './tema.js';
import { AJUSTES } from './dificultad.js';
import { azar, planear, cambiosDe, velocidad, queSorpresa, donde } from './mezcla.js';
import { Repeticion } from './repeticion.js';
import { CIERRA, PARPADEA, APARTA } from './catalejo.js';
import { espera, tiempo, esperas } from './tiempo.js';
import { lienzo, camara, trile, control, sonido, tono, loro, aturdir, vida, efectos, catalejo, copas, escena, corrillo } from './mundo.js';
import { mesa, pintar, explicadas, apuntar, animoDe } from './estado.js';
import { queLogros, lucir } from './premios.js';
import { comentar, callarLoro, rematar } from './habla.js';
import { explicarPlante, explicarTope, liquidar } from './apuestas.js';
import { comoEs, notar, queCopa, invitar, empanar, explicarMirones, acercarse, juzgar, premiar, digerir, VECES } from './sorpresas.js';

const resaltar = s => { mesa.resaltado = s; lienzo.style.cursor = s ? 'pointer' : ''; };

function elegir() {
  return new Promise(ok => {
    const rayo = new THREE.Raycaster(), p = new THREE.Vector2();
    const bajo = e => {
      p.set(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2);
      rayo.setFromCamera(p, camara);
      return trile.vasoEn(rayo);
    };
    const mueve = e => { if (!control.arrastrando && e.pointerType !== 'touch') resaltar(bajo(e)); };
    control.alTocar = e => {               // al soltar sin arrastrar: mover la cámara no elige vaso
      const s = bajo(e);
      if (s) ok(s);
    };
    mesa.elegirTecla = n => {                   // de izquierda a derecha, tal como se ven
      const x = s => trile.casa[s].clone().project(camara).x;
      ok([...SITIOS].sort((a, b) => x(a) - x(b))[n]);
    };
    mesa.dejarDeElegir = () => {
      resaltar(null);
      lienzo.removeEventListener('pointermove', mueve);
      control.alTocar = mesa.elegirTecla = null;
    };
    lienzo.addEventListener('pointermove', mueve);
  });
}

// ---------- Ronda ----------
// Enseña lo que hay debajo de un vaso
async function ensenar(sitio, titulo, detalle, como) {
  await trile.levantar(sitio, 1.5);
  ui.anunciar(titulo, detalle, como);
  await espera(1100);
  await trile.bajar(sitio, 1.85);
}

// Con lo que hace el loro: se alegra contigo o, si va a haber repetición, echa mano del catalejo
const celebra = como => { sonido.gana(); tono.destello('#ffc65c', 1.2); loro.hacer(como); };
const lamenta = () => { sonido.pierde(); tono.destello('#ff4a3a', 1.1); if (AJUSTES.repite > 0) loro.sacar(); };

// Enseña dónde está la bola y la tapa
export async function esconder(sitio = azar(SITIOS)) {
  aturdir(true);
  loro.calma = true;                            // desde que la enseña hasta que eliges: que no distraiga
  ui.anunciar('Fíjate en la bola');
  vida.estado = 'espera';
  if (!vida.voz && !loro.voz) comentar('ensena', { a: 0.5 });
  vida.mirar('vasos', 1.6);
  if (!trile.fuera) trile.ponerBola(sitio);
  await trile.levantar(sitio, 1.5);
  if (trile.fuera) await trile.rodar(sitio);    // la dejó en la mesa al pillarle: vuelve rodando debajo del vaso
  for (let queda = 0.7; queda > 0;) {           // si lo que has tomado te cierra los ojos, ese rato no cuenta
    const t = tiempo.ahora;
    await espera(50);
    if (!efectos.aCiegas) queda -= tiempo.ahora - t;
  }
  await trile.bajar(sitio, 1.5);
  ui.anunciar('');
  return sitio;
}

// Quita de en medio la bola que dejó en la mesa, porque la copa pasa por ahí. Devuelve dónde la ha metido
async function guardarBola() {
  const sitio = azar(SITIOS);
  ui.anunciar('');
  await trile.levantar(sitio, 2);
  await trile.rodar(sitio);
  await trile.bajar(sitio, 2);
  return sitio;
}

// Mezcla los vasos y deja las manos en la mesa. basta() dice si hay que dejarlo al acabar un cruce. sorpresa: lo que pasa entretanto, si pasa algo.
// Devuelve los cambios que ha hecho
export async function mezclar(sitio, puedeRobar, basta = () => false, sorpresa = null) {
  const pasos = planear({ cambios: cambiosDe(mesa.nivel), sitio, roba: puedeRobar && Math.random() < AJUSTES.trampa, puede: trile.trampa.puede, sorpresa });
  if (sorpresa === 'mirones') {
    efectos.sorprender(sorpresa, comoEs(sorpresa));
    if (pasos[0].tapa) { notar(true); await espera(500); }      // da tiempo a ver que te tapan y a girar la cámara
  }
  ui.cruces(pasos.length);
  vida.estado = 'mezcla';
  callarLoro();
  if (!vida.voz) comentar('mezcla', { a: 0.5 });
  const hechos = [], seLeVan = Math.random() < AJUSTES.despista ? Math.floor(Math.random() * pasos.length) : -1;      // en qué cambio se mira una mano sin tener nada
  for (const [i, paso] of pasos.entries()) {
    const { de, a, trucos, tapa } = paso;
    if (basta()) break;
    ui.cruce(i);
    sonido.pasar();
    notar(tapa);
    trile.topeRobo = AJUSTES.maximaRobo;
    await trile.cruzar(de, a, velocidad(mesa.nivel), trucos);
    hechos.push(paso);
    const ladron = Object.keys(trucos).find(l => trucos[l] === 'roba');
    if (ladron ? Math.random() < AJUSTES.delata : i === seLeVan) vida.mirar(ladron ?? azar(LADOS), 0.55);
  }
  ui.cruces(0);
  aturdir(false);                               // ya no se mueve nada: que esté despejado cuando pregunte
  await trile.reposo(Math.min(velocidad(mesa.nivel), 3.5));
  return hechos;
}
export const repeticion = new Repeticion({ trile, control, vida, ui, sonido, catalejo, espera });
// Vuelve a enseñar la jugada, por el catalejo del loro, y lo deja todo como estaba. Se puede saltar
export async function repetir(jugada, toma) {
  const era = trile.foto(), vista = control.vista, suyas = new Set();
  let sigue = true;
  const pausa = ms => new Promise(ok => { if (!sigue) return; const e = { hasta: tiempo.ahora + ms / 1000, ok }; esperas.add(e); suyas.add(e); });
  await espera(250);
  ui.anunciar('');
  vida.callar();
  callarLoro();
  catalejo.acercar(repeticion.loro(toma));
  await espera(CIERRA);
  repeticion.espera = pausa;
  ui.saltar.hidden = false;
  const acaba = repeticion.hacer(jugada, toma);
  catalejo.abrir();
  await Promise.race([acaba, new Promise(ok => { mesa.alSaltar = () => espera(0).then(ok); })]);
  sigue = false;                                // si se ha saltado, que no siga por su cuenta
  for (const e of suyas) esperas.delete(e);
  ui.saltar.hidden = true;
  callarLoro();
  ui.anunciar('');
  ui.chivar('');
  ui.marcas([]);
  catalejo.cerrar();
  await espera(PARPADEA);
  ui.repetir(null);
  trile.volverA(era);
  catalejo.apartar();
  control.soltar(vista);
  vida.estado = 'espera';
  await espera(APARTA);
}

export async function ronda(copa = queCopa(), sorpresa = queSorpresa(mesa.nivel)) {
  ui.boton.hidden = true;
  pintar();
  mesa.chivatazo = null;
  if (!mesa.racha) copas.recoger();
  let sitio;
  if (copa) {
    if (trile.fuera) sitio = await guardarBola();
    await invitar(copa);
  }
  if (mesa.trago) sorpresa = null;                   // con algo encima ya ves bastante mal
  if (sorpresa === 'vaho') await empanar();
  else if (sorpresa) efectos.calentar(escena, camara, [sorpresa]);
  sitio = await esconder(sitio);
  if (sorpresa === 'mirones' && !explicadas.has(sorpresa)) await explicarMirones();
  let acusado = false, avisar = null;
  ui.acusar.hidden = false;
  ui.acusar.onclick = () => { acusado = true; ui.acusar.hidden = true; sonido.acusa(); avisar?.('trampa'); };
  const jugada = { sitio, pasos: await mezclar(sitio, mesa.rondas++ > 0, () => acusado, sorpresa) };
  const pronto = acusado, robada = !!trile.enMano;      // pronto: le ha acusado antes de que preguntara
  let s = null;
  if (!acusado) {
    vida.estado = 'pregunta';
    ui.anunciar('¿Dónde está?', 'Elige *un vaso*, o acúsalo de *hacer trampas*');
    const viene = mesa.quevenga || corrillo.viene(mesa.nivel);
    mesa.quevenga = false;
    let decidido = false;
    if (viene) acercarse(donde(jugada.pasos, sitio, jugada.pasos.length), robada, () => decidido);
    else if (!vida.voz) comentar('pregunta', { a: 0.7 });
    const prisa = async () => { await espera(11000 + 5000 * Math.random()); if (!decidido) comentar('tarda'); };
    prisa();
    s = await Promise.race([elegir(), new Promise(ok => { avisar = ok; })]);
    decidido = true;
    mesa.dejarDeElegir();
  }
  ui.acusar.hidden = true;
  ui.anunciar('');
  vida.estado = 'espera';
  vida.callar();
  loro.calma = false;
  mesa.cuentas.rondas++;

  const bien = acusado ? robada : s === trile.sitioBola;
  if (acusado && bien) mesa.cuentas.pilladas++;
  const por = (acusado ? AJUSTES.pagaTrampa : 1) * (mesa.trago?.paga ?? 1), pillado = acusado && bien;
  mesa.decidida = { bien, por, comodin: pillado && pronto, logros: queLogros({ bien, por, pillado, pronto }) };
  apuntar();
  if (acusado) {
    ui.anunciar('A ver esas manos…');
    vida.poner(bien ? 'preocupado' : 'pillo', 1.6);
    const fin = trile.mostrar(1.4);
    await espera(780);
    juzgar();
    if (bien) {
      celebra('baila');
      ui.anunciar('¡Lo pillaste!', pronto ? 'En plena faena' : 'La tenía en la mano', 'bien');
      rematar('pillado', comentar('pillado', { siempre: true }));
    } else { lamenta(); ui.anunciar('No tenía nada', 'Esta vez jugaba limpio', 'mal'); comentar('limpio', { siempre: true }); }
    await fin;
    if (bien && pronto) {                       // premio por pillarle mientras mezclaba
      mesa.decidida.comodin = false;
      await premiar('Te devolverá una apuesta perdida');
    }
    if (!bien) await ensenar(trile.sitioBola, 'Estaba aquí', 'Jugaba limpio', 'mal');
  } else {
    vida.mirar('tu', 1.5);
    await trile.levantar(s, 1.5);
    if (bien || !robada) juzgar();
    if (bien) {
      celebra('aletea'); ui.anunciar('¡Acertaste!', '', 'bien');
      const tema = mesa.racha >= 3 || mesa.apuesta >= mesa.dinero ? 'aciertaMucho' : 'acierta';
      rematar(tema, comentar(tema));
    } else {
      lamenta(); ui.anunciar('Aquí no está', '', 'mal');
      if (!robada) { const tema = mesa.apuesta >= mesa.dinero ? 'fallaMucho' : 'falla'; rematar(tema, comentar(tema)); }
    }
    await espera(1100);
    await trile.bajar(s, 1.85);
    if (robada) {
      await trile.reposo(1.5);
      const fin = trile.mostrar(1.4, [trile.enMano]);
      await espera(780);
      juzgar();
      ui.anunciar('¡La tenía en la mano!', 'Si dudas, pulsa «¡Trampa!»', 'mal');
      rematar('magia', comentar('magia', { siempre: true }));
      await fin;
    } else if (!bien) await ensenar(trile.sitioBola, 'Estaba aquí', '', 'mal');
  }

  if (!bien && Math.random() < AJUSTES.repite) {
    const toma = repeticion.elegir(jugada, { elegido: s, robada: robada && !acusado, acusado });
    if (toma) await repetir(jugada, toma);
  }
  await resolver(mesa.decidida);
}

// ---------- Cobrar y pagar ----------
// Se cobra o se paga la ronda, y se cambia de nivel. por: por cuánto se multiplica lo que ganas
export async function resolver({ bien, por, logros }) {
  loro.guardar();                               // el catalejo, si al final no había nada que repetir
  await digerir(bien);
  mesa.racha = bien ? mesa.racha + 1 : 0;
  if (bien) {
    const gana = Math.min(mesa.apuesta * por, mesa.banca);
    mesa.cuentas.ganadas++;
    mesa.cuentas.golpe = Math.max(mesa.cuentas.golpe, gana);
    mesa.dinero += mesa.apuesta + gana; mesa.banca -= gana;
    mesa.cuentas.pico = Math.max(mesa.cuentas.pico, mesa.dinero);
    mesa.nivel++;
    mesa.cuentas.nivel = Math.max(mesa.cuentas.nivel, mesa.nivel);
    ui.cambia(gana);
    if (mesa.banca) ui.anunciar(`Nivel ${mesa.nivel}`, por > 1 ? `Cobras *${VECES[por] ?? `${por} veces más`}*` : (logros.length ? null : explicarPlante() ?? explicarTope()) ?? 'Ahora, un poco más rápido', 'bien');      // con un logro detrás, no daría tiempo a leer la explicación
    liquidar(gana);
  } else {
    const pierde = mesa.apuesta;
    if (mesa.comodines && await salvarse(pierde)) {
      mesa.dinero += pierde;
      ui.anunciar('Te salva un comodín', `Recuperas *${enDinero(pierde)}*`);
      comentar('salvado', { siempre: true });
      liquidar(0);
    } else {
      mesa.banca += pierde;
      ui.cambia(-pierde);
      ui.anunciar(mesa.dinero ? `Pierdes ${enDinero(pierde)}` : 'Te ha desplumado', mesa.dinero ? `Sigues en el nivel ${mesa.nivel}` : '', 'mal');
      liquidar(-pierde);
    }
  }
  if (mesa.dinero) mesa.cuentas.hondo = Math.min(mesa.cuentas.hondo, mesa.dinero);
  vida.animo = animoDe();
  pintar();
  if (logros.length) { await espera(bien ? 750 : 1500); await lucir(logros); }
  mesa.decidida = null;
  pintar();
}

// Has perdido y te queda algún comodín: puedes gastarlo y recuperar la apuesta, o guardarlo para cuando haya más en juego
async function salvarse(pierde) {
  if (mesa.dinero) {
    ui.anunciar(`Pierdes ${enDinero(pierde)}`, `# Con un comodín los *recuperas*`, 'mal');
    ui.gastar.hidden = ui.guardar.hidden = false;
    const si = await new Promise(ok => {
      ui.gastar.onclick = () => espera(0).then(() => ok(true));
      ui.guardar.onclick = () => { sonido.boton(); espera(0).then(() => ok(false)); };
    });
    ui.gastar.hidden = ui.guardar.hidden = true;
    if (!si) return false;
  }
  mesa.comodines--;
  ui.carta('gasta'); sonido.gastar();
  return true;
}
