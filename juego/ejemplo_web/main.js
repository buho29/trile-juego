// Las reglas del juego: enseña la bola, mezcla y eliges vaso, o le pillas haciendo trampas. Cada acierto sube la velocidad.
import * as THREE from 'three';
import { Trile, SITIOS } from './trile.js';
import { FPS } from './enlaces.js';
import { ROBO, PESCA } from './trampa.js';
import { Camara } from './camara.js';
import { montarEscena, vestirMesa, arte } from './escena.js';
import { ponerGorro } from './gorro.js';
import { Sonido } from './sonido.js';
import { ui } from './interfaz.js';
import { AJUSTES, INVITACIONES, SORPRESAS, DEV } from './ajustes.js';
import { planear, queSorpresa, cuantoEstorba } from './mezcla.js';
import { Dev } from './dev.js';
import { tutorial } from './tutorial.js';
import { Efectos } from './efectos.js';
import { Copas, COPAS } from './copas.js';

const NAVIDAD = { desde: [20, 12], hasta: [8, 1] };          // día y mes en que Remy lleva el gorro, los dos incluidos
// Lo difícil que es cada nivel: los números están en ajustes.js
const velocidad = n => Math.min(AJUSTES.velocidad + (n - 1) * AJUSTES.porNivel, AJUSTES.maxima);
const cambiosDe = n => Math.round(AJUSTES.cambios + (n - 1) * AJUSTES.cambiosPorNivel);
const azar = lista => lista[Math.floor(Math.random() * lista.length)];

const esNavidad = () => {
  const hoy = new Date(), n = ([dia, mes]) => mes * 100 + dia, d = n([hoy.getDate(), hoy.getMonth() + 1]);
  return d >= n(NAVIDAD.desde) || d <= n(NAVIDAD.hasta);     // pasa por fin de año
};

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
document.body.prepend(renderer.domElement);
const lienzo = renderer.domElement, sonido = new Sonido();
const camara = new THREE.PerspectiveCamera(38, 1, 0.05, 20);
const control = new Camara(camara, lienzo);   // se puede mover siempre, también mientras mezcla
const ajustar = () => { renderer.setSize(innerWidth, innerHeight); control.encajar(innerWidth, innerHeight); };
addEventListener('resize', ajustar);
ajustar();

const [bar, trile] = await Promise.all([
  montarEscena(renderer),
  Trile.cargar(window.TRILE_GLB ?? '../assets/trile.glb'),   // TRILE_GLB: modelo incrustado por empaquetar.js
]);
const { escena, tono } = bar;
trile.escena.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; });
escena.add(trile.escena);
trile.escena.updateMatrixWorld(true);
if (esNavidad()) await ponerGorro(trile.escena, arte('gorro.glb'));
vestirMesa(trile.escena, bar, renderer.capabilities.getMaxAnisotropy());
// Cada vaso con su material, para iluminar solo el que se va a elegir
for (const v of trile.vasos) v.traverse(o => { if (o.isMesh) { o.material = o.material.clone(); o.material.emissive.set('#ff3a30'); o.material.emissiveIntensity = 0; } });

// Efectos que estorban la vista: los ponen las invitaciones de Remy y el panel de pruebas. Se quitan mientras el jugador elige: lo que se ve tiene que ser lo que se pulsa
const efectos = new Efectos(renderer, { escena, bar, trile }), copas = new Copas(escena, trile);
const aturdir = si => { efectos.meta = si ? 1 : 0; };
efectos.alOir = (que, cuanto) => sonido[que](cuanto);

// ---------- Tiempo del juego: se para con la pausa ----------
let parado = false, ahora = 0;
const esperas = new Set();
const espera = ms => new Promise(ok => esperas.add({ hasta: ahora + ms / 1000, ok }));
// Espera a algo que no va con este reloj. Lo hace a base de esperas, para que cortar() también lo pare
async function listo(promesa) {
  let ya = false;
  const fin = () => { ya = true; };
  promesa.then(fin, fin);
  while (!ya) await espera(30);
}

// ---------- Récord ----------
const guarda = {
  lee() { try { return Number(localStorage.getItem('trile.record')) || 0; } catch { return 0; } },
  pon(n) { try { localStorage.setItem('trile.record', n); } catch { /* sin almacenamiento */ } },
  get visto() { try { return localStorage.getItem('trile.tutorial') === '1'; } catch { return false; } },
  ver() { try { localStorage.setItem('trile.tutorial', '1'); } catch { /* sin almacenamiento */ } },
  get explicadas() { try { return (localStorage.getItem('trile.explicadas') ?? '').split(','); } catch { return []; } },
  explicar(claves) { try { localStorage.setItem('trile.explicadas', [...claves].join()); } catch { /* sin almacenamiento */ } },
};
let nivel = 1, mejor = guarda.lee(), rondas = 0, comodines = 0, probando = false;
let racha = 0, trago = null;                   // rondas ganadas seguidas, y lo que llevas encima: { quedan (rondas), comodines }
const explicadas = new Set(guarda.explicadas); // sorpresas que ya sabe cómo quitarse de encima
const pintar = () => ui.marcador(nivel, mejor, comodines);

// ---------- Elegir vaso: con el ratón, el dedo o las teclas 1, 2 y 3 ----------
let resaltado = null, dejarDeElegir = () => {}, elegirTecla = null;
const resaltar = s => { resaltado = s; lienzo.style.cursor = s ? 'pointer' : ''; };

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
    elegirTecla = n => {                   // de izquierda a derecha, tal como se ven
      const x = s => trile.casa[s].clone().project(camara).x;
      ok([...SITIOS].sort((a, b) => x(a) - x(b))[n]);
    };
    dejarDeElegir = () => {
      resaltar(null);
      lienzo.removeEventListener('pointermove', mueve);
      control.alTocar = elegirTecla = null;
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

const celebra = () => { sonido.gana(); tono.destello('#ffc65c', 1.2); };
const lamenta = () => { sonido.pierde(); tono.destello('#ff4a3a', 1.1); };

// Enseña dónde está la bola y la tapa
async function esconder(sitio = azar(SITIOS)) {
  aturdir(true);
  ui.anunciar('Fíjate en la bola');
  if (!trile.fuera) trile.ponerBola(sitio);
  await trile.levantar(sitio, 1.5);
  if (trile.fuera) await trile.rodar(sitio);    // la dejó en la mesa al pillarle: vuelve rodando debajo del vaso
  for (let queda = 0.7; queda > 0;) {           // si lo que has tomado te cierra los ojos, ese rato no cuenta
    const t = ahora;
    await espera(50);
    if (!efectos.aCiegas) queda -= ahora - t;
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

// Mezcla los vasos y deja las manos en la mesa. basta() dice si hay que dejarlo al acabar un cruce. sorpresa: lo que pasa entretanto, si pasa algo
async function mezclar(sitio, puedeRobar, basta = () => false, sorpresa = null) {
  const pasos = planear({ cambios: cambiosDe(nivel), sitio, roba: puedeRobar && Math.random() < AJUSTES.trampa, puede: trile.trampa.puede, sorpresa });
  if (sorpresa === 'mirones') {
    efectos.sorprender(sorpresa, comoEs(sorpresa));
    if (pasos[0].tapa) { notar(true); await espera(500); }      // da tiempo a ver que te tapan y a girar la cámara
  }
  ui.cruces(pasos.length);
  for (const [i, { de, a, trucos, tapa }] of pasos.entries()) {
    if (basta()) break;
    ui.cruce(i);
    sonido.pasar();
    notar(tapa);
    trile.topeRobo = AJUSTES.maximaRobo;
    await trile.cruzar(de, a, velocidad(nivel), trucos);
  }
  ui.cruces(0);
  aturdir(false);                               // ya no se mueve nada: que esté despejado cuando pregunte
  await trile.reposo(Math.min(velocidad(nivel), 3.5));
}

// ---------- Sorpresas: pasan sin que nadie te pregunte. Los mirones, mientras mezcla; las gafas se te empañan antes de que enseñe la bola ----------
const comoEs = clave => {
  const s = SORPRESAS[clave], izquierda = (PESCA.baja + PESCA.coge) / FPS / Math.min(velocidad(nivel), AJUSTES.maximaRobo);     // lo que tarda en recoger la bola si la ha robado con esa mano
  return { fuerza: cuantoEstorba(s, nivel), cuantos: nivel >= s.dos ? 2 : 1, queda: s.queda, seca: s.seca, tarda: Math.max(izquierda - 0.02, 0.1), aparta: Math.min(1.5 / velocidad(nivel), 0.28) };
};
// Empieza a notarse, o deja de notarse
function notar(si) {
  const s = efectos.sorpresa;
  if (!s || s.abierta === si) return;
  s.abierta = si;
  if (si && s.clave === 'mirones') sonido.gente();
}

// La primera vez que sale cada una se explica, y no se sigue hasta que te la quitas de encima (o pasan unos segundos)
const EXPLICA = {
  mirones: ['No te dejan ver', 'Arrastra para *mirar por un lado*'],
  vaho: ['Remy te echa el aliento', `Pasa *el ${matchMedia('(pointer:coarse)').matches ? 'dedo' : 'ratón'}* para *limpiarte las gafas*`],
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
async function explicarMirones() {
  const de = control.vista;
  efectos.sorprender('mirones', { ...comoEs('mirones'), fuerza: 0.7, cuantos: 1, tarda: 0, quietos: true });
  notar(true);
  await explicar('mirones', () => { const v = control.vista; return Math.hypot(v.giro - de.giro, v.alto - de.alto) > 0.3 || v.dist < 0.65 * de.dist; });
  notar(false);
  await espera(350);
}
// Remy te echa el aliento: hay que limpiarse las gafas para ver dónde empieza la bola
async function empanar(explica = !explicadas.has('vaho')) {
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
const invita = () => AJUSTES.copa > 0 && Object.values(INVITACIONES).some(b => b.sale > 0);
function queCopa() {
  if (trago || racha < AJUSTES.copaRacha || Math.random() >= AJUSTES.copa) return null;
  const hay = Object.keys(COPAS).filter(k => INVITACIONES[k].sale > 0);
  let x = Math.random() * hay.reduce((s, k) => s + INVITACIONES[k].sale, 0);
  return hay.find(k => (x -= INVITACIONES[k].sale) < 0) ?? hay.at(-1) ?? null;
}

// Remy te invita a algo antes de enseñarte la bola: si lo tomas, ya ves peor cuando la enseña
const PLANO_COPA = { giro: 0, alto: 0.27, mira: new THREE.Vector3(0, -0.185, -0.40) };
async function invitar(clave) {
  const { rondas: duran, comodines: premio, ...b } = INVITACIONES[clave], fuerza = Math.min(b.fuerza + copas.vacias.length * b.sube, 1);
  const { nombre, boton = 'Beber', brindis = '¡Salud!', coge = 'cristal' } = COPAS[clave], titulo = `{Remy te invita a} *${nombre}*`;
  const trato = `Verás ${b.fantasmas ? 'vasos de más' : 'peor'} *${duran > 1 ? `${duran} rondas` : 'una ronda'}*`, pago = `# Gana ${duran > 1 ? 'las ' + duran : 'así'} y te llevas *${premio > 1 ? `${premio} comodines` : 'un comodín'}*`;
  await trile.reposo(2);
  await listo(copas.preparar(clave, renderer, camara));
  const vista = control.vista;
  ui.anunciar(titulo);
  await Promise.all([control.plano({ ...PLANO_COPA, dist: control.ancho < control.altura ? 1.3 : 1.2 }, 1.5), copas.servir()]);
  ui.detallar(premio ? [trato, pago] : trato);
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
    trago = { quedan: duran, comodines: premio };
    aturdir(true);
  } else {
    await copas.rechazar();
    efectos.despejar();
  }
  await control.volver(0.9, vista);
  ui.anunciar('');
}

// Cada ronda ganada gasta una de las que dura, y la última trae el premio. Si pierdes, se te pasa y no hay premio
async function digerir(bien) {
  if (!trago || bien && --trago.quedan > 0) return;
  const { comodines: premio } = trago;
  trago = null;
  efectos.despejar();
  if (bien && premio) await premiar('Por ganar en ese estado', premio);
}

async function premiar(detalle, cuantos = 1) {
  ui.anunciar(cuantos > 1 ? `Ganas ${cuantos} comodines` : 'Ganas un comodín', detalle, 'bien');
  ui.carta('gana'); sonido.comodin();
  await espera(1650);
  comodines += cuantos;
  pintar();
  await espera(500);
}

async function ronda(copa = queCopa(), sorpresa = queSorpresa(nivel)) {
  ui.boton.hidden = true;
  pintar();
  if (!racha) copas.recoger();
  let sitio;
  if (copa) {
    if (trile.fuera) sitio = await guardarBola();
    await invitar(copa);
  }
  if (trago) sorpresa = null;                   // con algo encima ya ves bastante mal
  if (sorpresa === 'vaho') await empanar();
  else if (sorpresa) efectos.calentar(escena, camara, [sorpresa]);
  sitio = await esconder(sitio);
  if (sorpresa === 'mirones' && !explicadas.has(sorpresa)) await explicarMirones();
  let acusado = false, avisar = null;
  ui.acusar.hidden = false;
  ui.acusar.onclick = () => { acusado = true; ui.acusar.hidden = true; sonido.acusa(); avisar?.('trampa'); };
  await mezclar(sitio, rondas++ > 0, () => acusado, sorpresa);
  const pronto = acusado;                       // le ha acusado antes de que preguntara
  let s = null;
  if (!acusado) {
    ui.anunciar('¿Dónde está?', 'Elige *un vaso*, o acúsalo de *hacer trampas*');
    s = await Promise.race([elegir(), new Promise(ok => { avisar = ok; })]);
    dejarDeElegir();
  }
  ui.acusar.hidden = true;
  ui.anunciar('');

  let bien, salvado = false;
  if (acusado) {
    bien = !!trile.enMano;
    ui.anunciar('A ver esas manos…');
    const fin = trile.mostrar(1.4);
    await espera(780);
    if (bien) {
      celebra();
      ui.anunciar('¡Lo pillaste!', pronto ? 'En plena faena' : 'La tenía en la mano', 'bien');
    } else { lamenta(); ui.anunciar('No tenía nada', 'Esta vez jugaba limpio', 'mal'); }
    await fin;
    if (bien && pronto) {                       // premio por pillarle mientras mezclaba
      await premiar('Te salvará de una derrota');
    }
    if (!bien) await ensenar(trile.sitioBola, 'Estaba aquí', 'Jugaba limpio', 'mal');
  } else {
    bien = s === trile.sitioBola;
    await trile.levantar(s, 1.5);
    if (bien) { celebra(); ui.anunciar('¡Acertaste!', '', 'bien'); }
    else { lamenta(); ui.anunciar('Aquí no está', '', 'mal'); }
    await espera(1100);
    await trile.bajar(s, 1.85);
    if (trile.enMano) {
      await trile.reposo(1.5);
      const fin = trile.mostrar(1.4, [trile.enMano]);
      await espera(780);
      ui.anunciar('¡La tenía en la mano!', 'Si dudas, pulsa «¡Trampa!»', 'mal');
      await fin;
    } else if (!bien) await ensenar(trile.sitioBola, 'Estaba aquí', '', 'mal');
  }
  await digerir(bien);
  racha = bien ? racha + 1 : 0;
  const antes = nivel;
  if (bien) {
    const nuevo = nivel > mejor && !probando;   // con el panel de pruebas no hay récords
    if (nuevo) guarda.pon(mejor = nivel);
    nivel++;
    ui.anunciar(`Nivel ${nivel}`, nuevo && antes > 1 ? 'Es tu nuevo récord' : 'Ahora, un poco más rápido', 'bien');
  } else if (comodines) {
    comodines--; salvado = true;
    ui.carta('gasta'); sonido.gastar();
    ui.anunciar('Te salva un comodín', `Sigues en el nivel ${nivel}`);
  } else {
    nivel = 1;
    ui.anunciar(antes > 1 ? 'Vuelves al nivel 1' : 'Otra vez será', antes > 1 ? `Habías llegado al ${antes}` : 'Sigues en el nivel 1');
  }
  pintar();
  await trile.reposo(1.5);
  await trile.abrir(1.5);
  if (salvado) await espera(700);
  ui.boton.textContent = bien ? 'Siguiente nivel' : salvado ? 'Seguir' : 'Otra vez';
  ui.boton.hidden = false;
}

// ---------- Tutorial: la primera vez que se juega, o desde «Cómo se juega» ----------
async function ensenarTrucos() {
  aturdir(false);
  ui.saltar.hidden = false;
  await tutorial({ trile, control, ui, espera });
  guarda.ver();
  ui.saltar.hidden = true;
  ronda();
}
function saltar() { guarda.ver(); cortar(); ronda(); }

// Deja a medias lo que esté pasando: las esperas pendientes no acaban nunca y con ellas se olvida la ronda
function cortar() {
  esperas.clear();
  dejarDeElegir();
  trile.parar();
  ui.cruces(0);
  ui.anunciar('');
  ui.acusar.hidden = ui.boton.hidden = ui.saltar.hidden = ui.beber.hidden = ui.rechazar.hidden = true;
  racha = 0;
  trago = null;
  copas.quitar();
  efectos.despejar();
  control.volver(0.9);
  aturdir(true);
}

// ---------- Panel de pruebas (tecla D) ----------
function entrar(n) {
  cortar();
  probando = true;
  nivel = n;
  pintar();
  if (document.body.dataset.pantalla !== 'juego') { ui.pantalla('juego'); control.empezar(); }
}
// Mezcla una y otra vez en ese nivel, enseñando al final dónde está la bola. sorpresa: la que tiene que pasar en todas
async function ver(n, sorpresa = null) {
  entrar(n);
  dev.mirando(true, sorpresa);
  if (sorpresa === 'mirones') efectos.calentar(escena, camara, [sorpresa]);
  for (;;) {
    if (sorpresa === 'vaho') await empanar(false);
    await mezclar(await esconder(), true, undefined, sorpresa);
    if (trile.enMano) await trile.mostrar(1.4, [trile.enMano]);
    else {
      await trile.levantar(trile.sitioBola, 1.5);
      await espera(500);
      await trile.bajar(trile.sitioBola, 1.85);
      await trile.reposo(1.5);
    }
    await trile.abrir(1.5);
  }
}
const dev = DEV && new Dev({
  velocidad, cambios: cambiosDe, ver,
  robo: n => ROBO / FPS / Math.min(velocidad(n), AJUSTES.maximaRobo),
  nivel(n) { nivel = n; pintar(); this.retocar(); },
  parar() { cortar(); dev.mirando(false); ui.boton.textContent = 'Jugar'; ui.boton.hidden = false; },
  jugar(n) { entrar(n); dev.mirando(false); ronda(); },
  invitar(n, copa) { entrar(n); dev.mirando(false); ronda(copa); },
  sorprender(n, clave) { entrar(n); dev.mirando(false); ronda(null, clave); },
  estorba: (clave, n) => cuantoEstorba(SORPRESAS[clave], n),
  // Los números de una sorpresa han cambiado: si se está viendo, que se note ya
  retocar() { const s = efectos.sorpresa; if (s) Object.assign(s, comoEs(s.clave)); },
  repetir(clave) { explicadas.delete(clave); guarda.explicar(explicadas); },
  efectos,
  efecto(k, f) { efectos.poner(k, f); if (f) probando = true; if (!elegirTecla) aturdir(true); if (parado) dibujar(); },
  tutorial() { entrar(1); dev.mirando(false); ensenarTrucos(); },
});
if (dev && (dev.cambiado || efectos.hay)) probando = true;

// ---------- Botones y teclas ----------
const callar = () => { sonido.callar(!sonido.callado); ui.volumen('general', sonido.suena); };
for (const barra of ui.barras) {
  const { canal } = barra.dataset, mover = guardar => {
    sonido.empezar();
    sonido.ajustar(canal, barra.value / 100, guardar);
    ui.volumen(canal, barra.value / 100);
    if (parado) sonido.asomar();                // en pausa, que se oiga un momento cómo queda
  };
  barra.oninput = () => mover(false);
  barra.onchange = () => { mover(true); if (canal === 'general' || canal === 'efectos') sonido.probar(); };      // la música y el ambiente ya se oyen solos
  barra.onpointerup = () => barra.blur();       // para que Intro vuelva a servir para el botón de la partida
}
// Con un diálogo abierto no se calcula ni se dibuja nada: la imagen se queda como estaba y el audio se duerme
function parar(si) {
  parado = si;
  sonido.dormir(si);
  if (si) { renderer.setAnimationLoop(null); ui.fps(0); }
  else { reloj.reset(); contados = desde = 0; renderer.setAnimationLoop(fotograma); }
}
async function pausar() {
  if (parado || document.body.dataset.pantalla !== 'juego') return;
  parar(true);
  await ui.dialogo('descanso');
  parar(false);
}
async function reglas() {
  const p = parado;
  for (const o of document.querySelectorAll('.con-copa')) o.hidden = !invita();       // solo se explica lo que puede pasar
  for (const o of document.querySelectorAll('.con-sorpresas')) o.hidden = !Object.values(SORPRESAS).some(s => s.sale > 0);
  parar(true);
  await ui.dialogo('reglas');
  parar(p);
}
const pulsar = (id, hacer) => { document.getElementById(id).onclick = () => { sonido.empezar(); sonido.boton(); hacer(); }; };
function empezar(conTutorial) {
  ui.jugar.disabled = true;
  ui.pantalla('juego');
  control.empezar();
  espera(1100).then(() => conTutorial ? ensenarTrucos() : ronda());
}
pulsar('jugar', () => empezar(!guarda.visto));
pulsar('ver-tutorial', () => { document.getElementById('reglas').close(); empezar(true); });
pulsar('saltar', saltar);
pulsar('boton', () => ronda());
pulsar('como', reglas);
pulsar('ver-reglas', reglas);
pulsar('sonido', callar);
pulsar('mezcla', () => ui.mezclador());
pulsar('pausa', pausar);
pulsar('ver-fps', () => { ui.verFps(!ui.conFps); sonido.dormir(true); });
pulsar('salir', () => location.reload());
pulsar('centrar', () => control.centrar());
control.alMover = movida => { ui.centrar.hidden = !movida; };
addEventListener('keydown', e => {
  if (e.repeat || e.ctrlKey || e.altKey || e.metaKey || ui.hayDialogo()) return;
  const t = e.key.toLowerCase();
  if (t >= '1' && t <= '3') elegirTecla?.(Number(t) - 1);
  else if (t === 't' && !ui.acusar.hidden) ui.acusar.click();
  else if (t === 'b' && !ui.beber.hidden) ui.beber.click();
  else if (t === 'n' && !ui.rechazar.hidden) ui.rechazar.click();
  else if (t === 'c' && !ui.centrar.hidden) control.centrar();
  else if (t === 'm') { sonido.empezar(); callar(); }
  else if (t === 'f') ui.verFps(!ui.conFps);
  else if (t === 'd' && dev) dev.abrir();
  else if (t === 'escape' || t === 'p') pausar();
  else if ((t === 'enter' || t === ' ') && !ui.saltar.hidden && document.activeElement === document.body) ui.saltar.click();
  else if ((t === 'enter' || t === ' ') && !ui.boton.hidden && document.activeElement === document.body) ui.boton.click();
  else return;
  e.preventDefault();
});
control.limpia = e => efectos.sorpresa?.abierta !== false && efectos.limpias(e) < 0.5;
const dibujar = (dt = 0) => efectos.dibujar(escena, camara, dt);
addEventListener('resize', () => { if (parado) dibujar(); });
document.addEventListener('visibilitychange', () => {
  if (document.hidden) { pausar(); sonido.dormir(true); }
  else if (parado) dibujar();
  else sonido.dormir(false);
});
for (const e of ['pointerdown', 'keydown']) addEventListener(e, () => { if (!sonido.ctx) sonido.empezar(); }, { once: true });      // la música, desde el primer clic, sea donde sea
for (const c in sonido.volumen) ui.volumen(c, c === 'general' ? sonido.suena : sonido.volumen[c]);

// ---------- Cada fotograma ----------
const pos = Object.fromEntries([...SITIOS, 'bola'].map(s => [s, new THREE.Vector3()])), q = new THREE.Vector3(), alto = {};
function oir(dt) {
  if (!sonido.ctx || dt <= 0) return;
  const robando = trile.actual?.getClip().name.includes('!');     // el robo suena igual que un cruce
  for (const s in pos) {
    (s === 'bola' ? trile.bola : trile.sitios[s]).getWorldPosition(q);
    const v = q.distanceTo(pos[s]) / dt, y = s === 'bola' ? 0 : q.y - trile.casa[s].y;
    const suena = s === 'bola' ? !!trile.viaje && !trile.viaje.accion : robando || y < 0.004;        // y no deja pista
    sonido.roce(s, !suena || v > 9 ? 0 : v, q.clone().project(camara).x);
    if (s !== 'bola') {
      if (alto[s] > 0.004 && y <= 0.004 && !robando) sonido.posar();
      alto[s] = robando ? 0 : y;
    }
    pos[s].copy(q);
  }
  sonido.roce('copa', copas.roza, copas.lado);
  sonido.roce('gafas', efectos.frota * 0.5, efectos.raton.x * 2 / camara.aspect);
}
const reloj = new THREE.Timer();
let contados = 0, desde = 0;               // para el visor de fps
function fotograma(t) {
  reloj.update(t);
  const dt = THREE.MathUtils.clamp(reloj.getDelta(), 0, 0.1);
  if (!desde) desde = t;
  else if (++contados && t - desde >= 500) { ui.fps(Math.round(contados * 1000 / (t - desde))); contados = 0; desde = t; }
  ahora += dt;
  for (const e of esperas) if (ahora >= e.hasta) { esperas.delete(e); e.ok(); }
  if (dt) trile.update(dt);
  control.update(dt);
  copas.update(dt, camara);
  tono.update(dt);
  oir(dt);
  for (const v of trile.vasos) v.traverse(o => {
    if (o.isMesh) o.material.emissiveIntensity += ((v.name.endsWith(resaltado) ? 0.42 : 0) - o.material.emissiveIntensity) * Math.min(dt * 14, 1);
  });
  dibujar(dt);
}
renderer.setAnimationLoop(fotograma);

pintar();
ui.pantalla('menu');
ui.jugar.textContent = 'Jugar';
ui.jugar.disabled = false;
window.trile = trile;     // para probar cosas desde la consola del navegador
window.vista = { escena, camara, renderer, control, efectos, copas };
