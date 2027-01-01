// Lo que te complica la ronda: los mirones, las gafas empañadas, las invitaciones de Barbabola y quien se acerca a chivarte dónde está.
import * as THREE from 'three';
import { SITIOS } from './trile.js';
import { FPS } from './enlaces.js';
import { PESCA } from './trampa.js';
import { arte } from './escena.js';
import { ui } from './interfaz.js';
import { NOMBRE } from './tema.js';
import { INVITACIONES } from './ajustes.js';
import { SORPRESAS, AJUSTES, GANCHO } from './dificultad.js';
import { velocidad, cuantoEstorba } from './mezcla.js';
import { COPAS } from './copas.js';
import { GENTE } from './frases.js';
import { espera, listo } from './tiempo.js';
import { guarda } from './memoria.js';
import { efectos, sonido, control, aturdir, escena, camara, trile, copas, vida, renderer, corrillo } from './mundo.js';
import { mesa, explicadas, apuntar, pintar } from './estado.js';
import { comentar } from './habla.js';
import { tope } from './apuestas.js';

export const comoEs = clave => {
  const s = SORPRESAS[clave], izquierda = (PESCA.baja + PESCA.coge) / FPS / Math.min(velocidad(mesa.nivel), AJUSTES.maximaRobo);     // lo que tarda en recoger la bola si la ha robado con esa mano
  return { fuerza: cuantoEstorba(s, mesa.nivel), cuantos: mesa.nivel >= s.dos ? 2 : 1, queda: s.queda, seca: s.seca, tarda: Math.max(izquierda - 0.02, 0.1), aparta: Math.min(1.5 / velocidad(mesa.nivel), 0.28) };
};
// Empieza a notarse, o deja de notarse
export function notar(si) {
  const s = efectos.sorpresa;
  if (!s || s.abierta === si) return;
  s.abierta = si;
  if (si && s.clave === 'mirones') sonido.gente();
}

// La primera vez que sale cada una se explica, y no se sigue hasta que te la quitas de encima (o pasan unos segundos)
const EXPLICA = {
  mirones: ['No te dejan ver', 'Arrastra para *mirar por un lado*'],
  vaho: [`${NOMBRE} te echa el aliento`, `Pasa *el ${matchMedia('(pointer:coarse)').matches ? 'dedo' : 'ratón'}* para *limpiarte las gafas*`],
};
async function explicar(clave, hecho) {
  await espera(450);
  ui.anunciar(...EXPLICA[clave]);
  for (let i = 0; i < 90 && !hecho(); i++) await espera(100);
  explicadas.add(clave);
  guarda.explicar(explicadas);
  await espera(350);
  ui.anunciar('');
}
// Uno se te pone delante, bien a la vista aunque en este nivel aún estorben poco, hasta que miras por un lado o te acercas
export async function explicarMirones() {
  const de = control.vista;
  efectos.sorprender('mirones', { ...comoEs('mirones'), fuerza: 0.7, cuantos: 1, tarda: 0, quietos: true });
  notar(true);
  await explicar('mirones', () => { const v = control.vista; return Math.hypot(v.giro - de.giro, v.alto - de.alto) > 0.3 || v.dist < 0.65 * de.dist; });
  notar(false);
  await espera(350);
}
// Barbabola te echa el aliento: hay que limpiarse las gafas para ver dónde empieza la bola
export async function empanar(explica = !explicadas.has('vaho')) {
  aturdir(true);
  await listo(efectos.calentar(escena, camara, ['vaho']));
  ui.anunciar('');
  efectos.sorprender('vaho', comoEs('vaho'));
  notar(true);
  trile.soplar(); sonido.aliento();
  if (explica) await explicar('vaho', () => efectos.limpias() > 0.7);
  else await espera(700);
}

// A qué toca que te invite, según lo que sale cada cosa. Con algo encima, o sin buena racha, a nada
export const invita = () => AJUSTES.copa > 0 && Object.values(INVITACIONES).some(b => b.sale > 0);
export function queCopa() {
  if (mesa.trago || mesa.racha < AJUSTES.copaRacha || Math.random() >= AJUSTES.copa) return null;
  const hay = Object.keys(COPAS).filter(k => INVITACIONES[k].sale > 0);
  let x = Math.random() * hay.reduce((s, k) => s + INVITACIONES[k].sale, 0);
  return hay.find(k => (x -= INVITACIONES[k].sale) < 0) ?? hay.at(-1) ?? null;
}

export const VECES = { 2: 'el doble', 3: 'el triple', 4: 'cuatro veces más', 5: 'cinco veces más' };
// Barbabola te invita a algo antes de enseñarte la bola: si lo tomas, ya ves peor cuando la enseña
const PLANO_COPA = { giro: 0, alto: 0.27, mira: new THREE.Vector3(0, -0.185, -0.40) };
export async function invitar(clave) {
  const { rondas: duran, comodines: premio, paga, ...b } = INVITACIONES[clave], fuerza = Math.min(b.fuerza + copas.vacias.length * b.sube, 1);
  const { nombre, boton = 'Beber', brindis = '¡Salud!', coge = 'cristal' } = COPAS[clave], titulo = `{${NOMBRE} te invita a} *${nombre}*`;
  const trato = `Verás ${b.fantasmas ? 'vasos de más' : 'peor'} *${duran > 1 ? `${duran} rondas` : 'una ronda'}*`, naipes = `*${premio > 1 ? `${premio} comodines` : 'un comodín'}*`, veces = VECES[paga];
  const gana = `${premio ? '# ' : ''}Gana ${duran > 1 ? 'las ' + duran : 'así'}`, pago = paga > 1 ? `${gana}: cobras *${veces}*${premio ? ` y te llevas ${naipes}` : ''}` : `${gana} y te llevas ${naipes}`;
  vida.estado = 'copa';
  await trile.reposo(2);
  await listo(copas.preparar(clave, renderer, camara));
  const vista = control.vista;
  ui.anunciar(titulo);
  vida.callar();
  comentar('invita');
  await Promise.all([control.plano({ ...PLANO_COPA, dist: control.ancho < control.altura ? 1.3 : 1.2 }, 1.5), copas.servir()]);
  vida.callar();                                // los textos van a los lados de la cara, donde el bocadillo
  ui.detallar(premio || paga > 1 ? [trato, pago] : trato);
  ui.beber.textContent = boton;
  efectos.calentar(escena, camara, b.fantasmas ? ['fantasmas'] : []);
  ui.beber.hidden = ui.rechazar.hidden = false;
  const si = await new Promise(ok => {
    ui.beber.onclick = () => espera(0).then(() => ok(true));         // con espera, para que cortar() también lo pare
    ui.rechazar.onclick = () => { sonido.boton(); espera(0).then(() => ok(false)); };
  });
  ui.beber.hidden = ui.rechazar.hidden = true;
  ui.anunciar(si ? brindis : 'Tú te lo pierdes');
  if (si) {
    sonido[coge]();
    await copas.beber(camara, sonido);
    sonido.cristal();
    efectos.beber(clave, fuerza);
    mesa.trago = { clave, fuerza, quedan: duran, comodines: premio, paga };
    mesa.cuentas.tomadas++;
    apuntar();
    vida.poner('contento', 2);
    aturdir(true);
  } else {
    vida.hacer('encoge');
    await copas.rechazar();
    efectos.despejar();
  }
  await control.volver(0.9, vista);
  ui.anunciar('');
}

// Cada ronda ganada gasta una de las que dura, y la última trae el premio. Si pierdes, se te pasa y no hay premio
export async function digerir(bien) {
  if (!mesa.trago || bien && --mesa.trago.quedan > 0) return;
  const { comodines: premio } = mesa.trago;
  mesa.trago = null;
  efectos.despejar();
  if (bien && premio) await premiar('Por ganar en ese estado', premio);
}

export async function premiar(detalle, cuantos = 1) {
  ui.anunciar(cuantos > 1 ? `Ganas ${cuantos} comodines` : 'Ganas un comodín', detalle, 'bien');
  ui.carta('gana'); sonido.comodin();
  await espera(1650);
  mesa.comodines += cuantos;
  pintar();
  await espera(500);
}

// ---------- Quien se acerca a chivarte dónde está ----------
// Cada uno con su imagen, ya cargada: si se cambiara la foto a una sola, se vería un instante la del anterior
export const retratos = Object.fromEntries(Object.keys(GENTE).map(g => [g, Object.assign(new Image(), { alt: '', decoding: 'sync', src: arte(`pirata/${g}.webp`) })]));
// En qué lado se ve un vaso desde donde estás: 0, izquierda; 1, centro; 2, derecha
export const seVeEn = s => { const x = t => trile.casa[t].clone().project(camara).x; return [...SITIOS].sort((a, b) => x(a) - x(b)).indexOf(s); };
// yaEsta() dice si ya has elegido: entonces no viene, o se calla
export async function acercarse(vaso, robada, yaEsta) {
  await espera(500);
  if (yaEsta()) return;
  const c = corrillo.chivar({ vaso, robada, parte: Math.min(mesa.apuesta / Math.min(mesa.apuesta + mesa.dinero, mesa.banca, tope(mesa.nivel)), 1) }), nombre = corrillo.nombre(c.quien);
  c.cual = Math.floor(Math.random() * 6);
  c.lado = c.dice === 'mano' ? null : seVeEn(c.dice);
  const texto = corrillo.texto(c, c.lado);
  mesa.chivatazo = c;
  if (!explicadas.has('gancho')) {             // la primera vez se avisa
    explicadas.add('gancho');
    guarda.explicar(explicadas);
    ui.detallar(`Unos te ayudan y otros *van con ${NOMBRE}*. Tú decides`);
  }
  vida.callar();
  ui.gancho({ foto: retratos[c.quien.clave], nombre, texto, historia: c.quien.dichos });
  sonido.gente();
  await espera(330);
  // a Barbabola a veces se le nota si es de los suyos
  if (Math.random() < GANCHO.delata) {
    await espera(350);
    if (yaEsta()) return;
    vida.mirar('gancho', 1.1);
    await espera(320);
    if (yaEsta()) return;
    if (c.quien.compinche) vida.hacer('guino'); else vida.poner('enfadado', 1.4);
  }
}
// Al saberse dónde estaba, si decía la verdad
export function juzgar() {
  const c = mesa.chivatazo;
  if (!c || c.juzgado) return;
  c.juzgado = true;
  c.quien.dichos.push(c.verdad);
  apuntar();
  ui.veredicto(c.verdad, c.verdad ? 'Te lo dije.' : c.miente ? 'Huy. Me habré confundido…' : 'Vaya. Lo siento.');
  espera(3000).then(() => { if (mesa.chivatazo === c) ui.fueraGancho(); });
}
