// Las reglas del juego: apuestas, enseña la bola, mezcla y eliges vaso, o le pillas haciendo trampas. Cada acierto sube la velocidad.
// La partida acaba cuando te plantas, cuando te quedas sin dinero o cuando se queda sin nada Barbabola.
import * as THREE from 'three';
import { archivo, preparando as avanza } from './carga.js';
import { Trile, SITIOS } from './trile.js';
import { FPS } from './enlaces.js';
import { ROBO, PESCA, LADOS } from './trampa.js';
import { Camara } from './camara.js';
import { arte } from './escena.js';
import { montarPuerto } from './puerto.js';
import { Sonido } from './sonido.js';
import { ui } from './interfaz.js';
import { NOMBRE, enDinero, enCorto } from './tema.js';
import { INVITACIONES, IMAGEN, DEV } from './ajustes.js';
import { AJUSTES, SORPRESAS, GANCHO, MODOS, CLAVES, modo, ponerModo } from './dificultad.js';
import { CHAPAS, comoSeGana, esNuevo, ganados } from './logros.js';
import { planear, queSorpresa, cuantoEstorba, donde } from './mezcla.js';
import { Dev } from './dev.js';
import { Aviso } from './aviso.js';
import { Vineta } from './vineta.js';
import { tutorial } from './tutorial.js';
import { Efectos } from './efectos.js';
import { Copas, COPAS } from './copas.js';
import { Fichas, SITIO } from './fichas.js';
import { Vida, CARAS } from './vida.js';
import { DICHOS, DEL_LORO, GENTE } from './frases.js';
import { Corrillo } from './gancho.js';
import { Repeticion } from './repeticion.js';
import { Catalejo, CIERRA, PARPADEA, APARTA } from './catalejo.js';
import { Loro } from './loro.js';

// Lo difícil que es cada nivel: los números están en ajustes.js
const velocidad = n => Math.min(AJUSTES.velocidad + (n - 1) * AJUSTES.porNivel, AJUSTES.maxima);
const cambiosDe = n => Math.round(AJUSTES.cambios + (n - 1) * AJUSTES.cambiosPorNivel);
const azar = lista => lista[Math.floor(Math.random() * lista.length)];

// El lienzo, opaco: three lo pide siempre transparente, y entonces el navegador lo mezcla con el fondo en cada fotograma. Si no se puede, que lo intente three y dé su error
const lienzo = document.createElement('canvas'), renderer = new THREE.WebGLRenderer({ canvas: lienzo, context: lienzo.getContext('webgl2', { alpha: false }) ?? undefined, antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
document.body.prepend(lienzo);
const sonido = new Sonido();
const camara = new THREE.PerspectiveCamera(38, 1, 0.05, 20);
const control = new Camara(camara, lienzo);   // se puede mover siempre, también mientras mezcla
const ajustar = () => { renderer.setSize(innerWidth, innerHeight); control.encajar(innerWidth, innerHeight); };
addEventListener('resize', ajustar);
ajustar();

// La terraza y Barbabola
const [bar, trile, modeloLoro] = await Promise.all([
  montarPuerto(renderer),
  archivo('pirata.glb').then(m => { avanza(0, 'Despertando a Barbabola…'); return Trile.cargar(m); }),
  archivo('loro.glb').then(Loro.leer),
]);
const { escena, tono } = bar;
trile.escena.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; });
escena.add(trile.escena);
trile.escena.updateMatrixWorld(true);
// El loro, en la barandilla
const MESA = new THREE.Vector3(0, -0.30, -0.43), loro = new Loro(modeloLoro, escena, { tu: () => camara.position, mesa: () => MESA, el: () => trile.enlaces.hueso.Head.getWorldPosition(new THREE.Vector3()) });
bar.puerto.loro = loro;
addEventListener('resize', () => { loro.encajar(innerWidth / innerHeight); bar.puerto.sombrear(); });
control.baja = trile.enlaces.suyo.baja ?? control.baja;
bar.vestir(trile.escena, bar, renderer.capabilities.getMaxAnisotropy());
control.sentar(bar);
// Cada vaso con su material, para iluminar solo el que se va a elegir
for (const v of trile.vasos) v.traverse(o => { if (o.isMesh) { o.material = o.material.clone(); o.material.emissive.set(bar.brillo); o.material.emissiveIntensity = 0; } });

// Efectos que estorban la vista: los ponen las invitaciones de Barbabola y el panel de pruebas. Se quitan mientras el jugador elige: lo que se ve tiene que ser lo que se pulsa
const efectos = new Efectos(renderer, { escena, bar, trile }), copas = new Copas(escena, trile);
const aturdir = si => { efectos.meta = si ? 1 : 0; };
efectos.alOir = (que, cuanto) => sonido[que](cuanto);

// Barbabola: adónde mira, qué cara pone y cómo habla. Y el dinero de la mesa
const fichas = new Fichas(escena, trile, sonido), corrillo = new Corrillo();
// El aro de la apuesta, de latón como los demás, y lo que suena en los cofres
bar.puerto.alCaer = n => sonido.monedas(n);
bar.puerto.alCerrar = () => sonido.tapa();
Object.assign(fichas.dibujo.material, { color: bar.puerto.laton.color, metalness: bar.puerto.laton.metalness, roughness: bar.puerto.laton.roughness, opacity: 1 });
const vida = new Vida({ trile, camara,
  donde: { copa: () => copas.copa?.position, apuesta: () => SITIO.apuesta, gancho: () => new THREE.Vector3(0.55, -0.12, -0.35).applyMatrix4(camara.matrixWorld) },
  alHablar(texto, hecho) {
    if (hecho) loro.callar();                   // si habla él, el loro se calla
    ui.bocadillo(texto);
    if (hecho && !loro.calma) loro.mirar('el', 1.6);
    if (hecho) sonido.decir(hecho, trile.enlaces.hueso.Head.getWorldPosition(new THREE.Vector3()).project(camara).x);
    else if (!texto) sonido.callarVoz();
  } });

// Lo que se le oye al loro, desde donde esté: la barandilla o, en la repetición, al lado del catalejo
const ladoLoro = () => catalejo.puesto && catalejo.sitio ? catalejo.sitio.loro.x / innerWidth * 2 - 1 : loro.pecho.project(camara).x;
loro.alDecir = frase => frase ? sonido.decir(frase, ladoLoro(), 'loro') : sonido.callarVoz('loro');
loro.alSonar = (que, f) => sonido.loro(que, f, ladoLoro());
loro.ocupado = () => !!vida.voz;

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

// ---------- Lo que se recuerda: el récord de cada modo (lo más que te has llevado a casa), los logros, la dificultad y lo que ya sabes ----------
const SUYO = 'barbabola.';
// Hubo una versión con otro personaje, y las claves eran trile.*: en el archivo suelto (file:), lo que haya se pasa una vez
if (location.protocol === 'file:') try {
  if (!localStorage.getItem('barbabola.pasado')) {
    for (const k of Object.keys(localStorage)) if (/^trile\.(dinero|dificultad|partida|logros)/.test(k)) localStorage.setItem(k.replace('trile.', SUYO), localStorage.getItem(k));
    localStorage.setItem('barbabola.pasado', '1');
  }
} catch { /* sin almacenamiento */ }
const delModo = clave => clave === 'facil' ? SUYO + 'dinero' : `${SUYO}dinero.${clave}`;       // el de antes de haber modos era del que ahora es fácil
const VERSION = 1;                             // de la partida guardada: si cambia lo que lleva dentro, súbela y las viejas no se usan
const sirve = p => p?.v === VERSION && [p.nivel, p.rondas, p.comodines, p.racha, p.dinero, p.banca, p.apuesta, p.cuentas?.empezo].every(n => Number.isFinite(n) && n >= 0)
  && p.copas.every(k => k in COPAS) && (!p.trago || p.trago.clave in COPAS) && p.corro.gente.every(g => g.clave in GENTE);
// Lo que falta en una partida guardada antes de que hubiera logros, y los que ya no existan
function alDia(p) {
  const c = p.cuentas, valen = lista => (lista ?? []).filter(k => k in CHAPAS);
  if (!CLAVES.includes(p.modo)) p.modo = c.modo ?? guarda.modo ?? 'medio';
  c.logros = valen(c.logros);
  c.hondo ??= p.dinero + p.apuesta;
  if (p.decidida) p.decidida.logros = valen(p.decidida.logros);
  return p;
}
const guarda = {
  lee(clave) { try { return Number(localStorage.getItem(delModo(clave))) || 0; } catch { return 0; } },
  pon(clave, n) { try { localStorage.setItem(delModo(clave), n); } catch { /* sin almacenamiento */ } },
  borra(clave) { try { localStorage.removeItem(delModo(clave)); } catch { /* sin almacenamiento */ } },
  get modo() { try { const m = localStorage.getItem(SUYO + 'dificultad'); return CLAVES.includes(m) ? m : null; } catch { return null; } },      // null: aún no la ha elegido
  set modo(clave) { try { localStorage.setItem(SUYO + 'dificultad', clave); } catch { /* sin almacenamiento */ } },
  get visto() { try { return localStorage.getItem('trile.tutorial') === '1'; } catch { return false; } },
  ver() { try { localStorage.setItem('trile.tutorial', '1'); } catch { /* sin almacenamiento */ } },
  get explicadas() { try { return (localStorage.getItem('trile.explicadas') ?? '').split(','); } catch { return []; } },
  explicar(claves) { try { localStorage.setItem('trile.explicadas', [...claves].join()); } catch { /* sin almacenamiento */ } },
  get partida() { try { const p = JSON.parse(localStorage.getItem(SUYO + 'partida')); return sirve(p) ? alDia(p) : null; } catch { return null; } },      // la que dejaste a medias
  set partida(p) { try { if (p) localStorage.setItem(SUYO + 'partida', JSON.stringify(p)); else localStorage.removeItem(SUYO + 'partida'); } catch { /* sin almacenamiento */ } },
  get logros() { try { return Object.fromEntries(Object.entries(JSON.parse(localStorage.getItem(SUYO + 'logros')) ?? {}).filter(([k, m]) => k in CHAPAS && CLAVES.includes(m))); } catch { return {}; } },      // { clave: el modo más difícil en el que lo tienes }
  set logros(l) { try { if (l) localStorage.setItem(SUYO + 'logros', JSON.stringify(l)); else localStorage.removeItem(SUYO + 'logros'); } catch { /* sin almacenamiento */ } },
};
ponerModo(guarda.modo ?? 'medio');
let nivel = 1, rondas = 0, comodines = 0, probando = false;
let racha = 0, trago = null;                   // rondas ganadas seguidas, y lo que llevas encima: { clave, fuerza, quedan (rondas), comodines, paga }
let dinero = AJUSTES.dinero, banca = AJUSTES.banca, apuesta = 0;      // lo que tienes tú, lo que tiene Barbabola y lo que hay en juego
let elegida = 'un cuarto';                     // la última ficha que elegiste, para ofrecértela otra vez
let caja = Promise.resolve();                  // Barbabola, cobrando o pagando la ronda anterior
let cuentas = null;                            // lo que va a salir en la cuenta, los logros sin guardar y lo menos que has tenido (hondo)
let decidida = null;                           // la ronda ya tiene resultado, pero aún no se ha cobrado: { bien, por, comodin (si te has ganado uno al pillarle), logros }
let suelta = false;                            // la ha empezado el panel de pruebas: ni se guarda ni toca la que tuvieras guardada
let ultima = null;                             // lo último que se apuntó de esta partida, también si es suelta
let porSeguir = null;                          // la guardada, hasta que se vuelve a sentar a la mesa
const explicadas = new Set(guarda.explicadas); // sorpresas que ya sabe cómo quitarse de encima
const pintar = () => ui.marcador({ nivel, record: guarda.lee(modo), modo: MODOS[modo].nombre.toLowerCase(), comodines, dinero, apuesta, logros: cuentas?.logros ?? [], dificultad: modo, queda: bar.puerto?.enCofres(banca / AJUSTES.banca), banca });

// ---------- Dificultad ----------
// Cada partida es de un solo modo: al cambiarlo se empieza de cero
function usarModo(clave) {
  ponerModo(clave);
  guarda.modo = clave;
  ui.modo(clave);
  if (dev) dev.pinta();
}
// La partida que se perdería: la que estás jugando o, en el menú, la guardada. null si no hay ninguna empezada
const aMedias = () => document.body.dataset.pantalla !== 'juego' ? guarda.partida : !suelta && (cuentas.rondas || apuesta) ? { modo, dinero, banca, apuesta, decidida, cuentas, probando } : null;
const tuyo = p => p.dinero + (p.decidida?.bien === false ? 0 : p.apuesta);
// Lo que se apunta como récord al dejarla así, o 0 si no lo supera. Una apuesta sin resolver no cuenta: si no, empezar otra serviría para salvarla
function recordDe(p) {
  const n = p.dinero + (p.decidida?.bien ? p.apuesta + Math.min(p.apuesta * p.decidida.por, p.banca) : 0);
  return !p.probando && n > Math.max(p.cuentas.empezo, guarda.lee(p.modo)) ? n : 0;
}
// Los logros que has ganado en ella y aún no has guardado, y los que te llevas al dejarla así. Con todo apostado y sin haber acertado, ninguno, por lo mismo
const sinGuardar = p => [...p.cuentas.logros, ...(p.decidida?.logros ?? [])];
const logrosDe = p => !p.probando && (p.dinero || p.decidida?.bien) ? sinGuardar(p) : [];
const cuantos = n => `${n}\u00a0logro${n === 1 ? '' : 's'}`;
function guardarLogros(claves, clave) {
  const tengo = guarda.logros, nuevos = claves.filter(k => esNuevo(k, clave, tengo));
  if (nuevos.length) guarda.logros = { ...tengo, ...Object.fromEntries(nuevos.map(k => [k, clave])) };
}
// Al empezar otra o cambiar de modo, lo que llevabas cuenta para el récord y los logros se guardan
function guardarPremios() {
  const p = aMedias(), record = p && recordDe(p);
  if (record) guarda.pon(p.modo, record);
  if (p) guardarLogros(logrosDe(p), p.modo);
}
// Eso mismo, en palabras; si no se guarda nada, lo que pierdes. de: de qué modo es el récord, si hay que decirlo
function siLaDejas(p, de = '') {
  const record = recordDe(p), logros = logrosDe(p).length, pierde = sinGuardar(p).length - logros;
  const si = [record && `tu récord${de} será *${enDinero(record)}*`, logros && `guardas *${cuantos(logros)}*`].filter(Boolean);
  return si.length ? si.join(' y ') : `pierdes tus *${enDinero(tuyo(p))}*${pierde ? ` y *${cuantos(pierde)}*` : ''}`;
}
// En el desplegable o en la pausa. Si hay una partida a medias, pregunta antes
function elegirModo(clave) {
  const p = clave === modo ? null : aMedias();
  if (p) ui.modo(clave, `Empezar de cero en ${MODOS[clave].nombre.toLowerCase()}: ${siLaDejas(p, ` en ${MODOS[p.modo].nombre.toLowerCase()}`)}`);
  else if (clave === modo) ui.modo(modo);
  else cambiarModo(clave);
}
function cambiarModo(clave) {
  guardarPremios();
  usarModo(clave);
  if (!suelta) guarda.partida = null;
  porSeguir = null;
  if (document.body.dataset.pantalla === 'menu') menu();
  else if (document.body.dataset.pantalla === 'juego') {
    document.getElementById('descanso').close();
    ui.mezclador(false);
    if (ensenando) return estrenar();             // el tutorial sigue, y detrás va la partida nueva
    cortar();
    estrenar();
    espera(700).then(() => partida());
  } else pintar();
}
// La primera vez que juegas. Mientras señalas las cartas, Barbabola pone la cara que le toca a cada una
async function preguntarModo() {
  ui.modo(modo);
  vida.poner(MODOS[modo].cara, 6);
  await listo(ui.dialogo('dificultad'));
  usarModo(ui.cartaElegida);
  estrenar();                                   // con el dinero de ese modo
}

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

// ---------- Lo que dice Barbabola ----------
const dichas = {};
// Una frase de ese tema (mira frases.js), con su cara o su gesto. Unas veces habla y otras no: a es cuánto apetece, comparado con lo normal.
// Con siempre habla seguro, si no le han quitado la voz en ajustes.js
function comentar(tema, { a = 1, siempre = false } = {}) {
  if (!AJUSTES.habla || !siempre && Math.random() >= AJUSTES.habla * a) return Promise.resolve();
  const [texto, hace] = (dichas[tema] = azar(DICHOS[tema].filter(f => f !== dichas[tema]))).split('@');
  if (hace in CARAS) vida.poner(hace, 2.4);
  else if (hace) vida.hacer(hace);
  return vida.hablar(texto);
}

// Cuando acaba Barbabola (tras, la promesa de comentar), a veces el loro lo remata. Nunca le pisa, y con los vasos en marcha no abre el pico. Devuelve si lo ha dicho
let turno = 0;                                 // si entretanto pasa otra cosa, se queda con las ganas
async function rematar(tema, tras, { siempre = false } = {}) {
  const mio = ++turno;
  if (!AJUSTES.loro || !siempre && Math.random() >= AJUSTES.loro) return false;
  await tras;
  if (mio !== turno) return false;
  await espera(180);
  if (mio !== turno || vida.voz || ['mezcla', 'pregunta'].includes(vida.estado)) return false;
  loro.hablar(azar(DEL_LORO[tema]));
  return true;
}
function callarLoro() { turno++; loro.callar(); }
// A su aire, en vez de graznar, mientras apuestas
loro.alGraznar = () => {
  if (document.body.dataset.pantalla !== 'juego' || !cuentas || Math.random() >= AJUSTES.loro) return false;
  loro.hablar(azar(DEL_LORO.suelto));
  return true;
};

// ---------- Guardar la partida ----------
// Se apunta cada vez que cambia algo que cuenta: al ir a apostar, al poner la ficha, al beber y en cuanto se sabe quién ha ganado la ronda. Así da igual cómo salgas,
// y salir a medias no sirve para librarse: la apuesta sigue en la mesa y, si ya habías fallado, has fallado
function apuntar() {
  if (!cuentas || !cuentas.rondas && !apuesta) return;
  ultima = structuredClone({ v: VERSION, modo, nivel, rondas, comodines, racha, dinero, banca, apuesta, elegida, trago, decidida, cuentas, probando, copas: copas.vacias.map(c => c.clave), corro: corrillo.apuntes });
  if (!suelta) guarda.partida = ultima;
}
const animoDe = () => dinero > 6 * cuentas.empezo ? 'preocupado' : dinero < cuentas.empezo / 2 ? 'pillo' : 'tranquilo';
// Lo deja todo como estaba, encima de una partida recién estrenada
function retomar(p) {
  if (p.modo !== modo) usarModo(p.modo);
  ({ nivel, rondas, comodines, racha, dinero, banca, apuesta, elegida, trago, decidida, cuentas } = structuredClone(p));
  probando ||= p.probando;
  if (decidida?.comodin) { comodines++; decidida.comodin = false; }
  corrillo.retomar(p.corro);
  copas.reponer(p.copas);
  if (trago) {
    efectos.beber(trago.clave, trago.fuerza);
    efectos.calentar(escena, camara, INVITACIONES[trago.clave].fantasmas ? ['fantasmas'] : []);
    aturdir(false);                              // hasta que enseñe la bola
  }
  fichas.asentar({ mio: dinero, suyo: banca });
  if (apuesta) fichas.poner('apuesta', apuesta);
  vida.animo = animoDe();
  pintar();
}

// ---------- Apostar ----------
const minima = n => Math.max(Math.round((AJUSTES.minima + (n - 1) * AJUSTES.minimaSube) / 5) * 5, 5);
const redonda = n => { const p = n < 200 ? 5 : n < 2000 ? 10 : n < 10000 ? 50 : 100; return Math.floor(n / p) * p; };
// El tope de la mesa sube con la mínima: sin él, jugándotelo todo, Barbabola se quedaba sin nada en ocho o nueve rondas
const tope = n => AJUSTES.tope > 0 ? minima(n) * AJUSTES.tope : Infinity;
const topado = () => tope(nivel) < Math.min(dinero, banca);
// Lo que puedes jugarte: la mínima, un cuarto, la mitad o todo. Si tienes más que el tope, las partes son del tope. Nunca más de lo que Barbabola puede pagar
function opciones() {
  const mio = Math.min(dinero, tope(nivel)), max = Math.min(mio, banca), menos = Math.min(minima(nivel), max), lista = [{ n: menos, nombre: 'mínimo' }];
  for (const [n, nombre] of [[redonda(mio / 4), 'un cuarto'], [redonda(mio / 2), 'la mitad'], [max, 'todo']]) if (n > lista.at(-1).n && n <= max) lista.push({ n, nombre });
  lista.at(-1).nombre = topado() ? 'el tope' : 'todo';
  return lista;
}
const COMENTA = { 'mínimo': 'poco', 'un cuarto': 'bastante', 'la mitad': 'mucho', 'el tope': 'tope', 'todo': 'todo' }, MAXIMO = ['el tope', 'todo'];
// Plantarse sirve para apuntarse un récord y para guardar los logros: si no hay ni una cosa ni la otra, ni se ofrece
const superaRecord = () => dinero > Math.max(cuentas.empezo, guarda.lee(modo));
const plante = () => ({ record: superaRecord() ? dinero : 0, logros: cuentas.logros.length });
// La primera vez que superas el récord, se explica
function explicarPlante() {
  if (!superaRecord() || explicadas.has('plantarse')) return null;
  explicadas.add('plantarse');
  guarda.explicar(explicadas);
  return 'Si te *plantas*, te lo llevas y es tu *récord*';
}
// Y la primera vez que tienes más que el tope
function explicarTope() {
  if (!topado() || explicadas.has('tope')) return null;
  explicadas.add('tope');
  guarda.explicar(explicadas);
  return 'Hay *un tope* por ronda, que sube con el nivel';
}

// Pone en el aro lo que te juegas
async function jugarse({ n, nombre }) {
  elegida = nombre;
  apuesta = n; dinero -= n;
  pintar();
  vida.callar();
  vida.mirar('apuesta', 1.1);
  apuntar();
  const dicho = comentar(nombre === 'la mitad' && topado() ? 'bastante' : COMENTA[nombre], { siempre: nombre === 'todo' && cuentas.rondas > 0 });
  if (MAXIMO.includes(nombre)) {                // lo máximo: el loro también tiene algo que decir, cuando acabe él
    if (nombre === 'todo') rematar('todo', dicho).then(si => { if (!si && !loro.calma) loro.hacer('grazna'); });
    else dicho.then(() => { if (!loro.calma) loro.hacer('grazna'); });
  }
  await fichas.pasar('mio', 'apuesta', n);
}

// Eliges cuánto te juegas, o te plantas. Mientras, Barbabola acaba de cobrar o de pagar. Devuelve false si te plantas
async function apostar() {
  apuntar();
  const lista = opciones(), cual = lista.findIndex(o => o.nombre === elegida || MAXIMO.includes(o.nombre) && MAXIMO.includes(elegida)), primera = !cuentas.rondas;
  vida.estado = 'espera';
  await Promise.race([caja, espera(600)]);
  ui.fueraGancho();                             // las fichas de apostar salen por ese lado
  ui.apostar(lista, { marcada: cual < 0 ? 0 : cual, plante: plante(), primera });
  const elige = await new Promise(ok => {
    for (const [i, b] of ui.monedas.entries()) b.onclick = () => { sonido.empezar(); espera(0).then(() => ok(lista[i])); };      // con espera, para que cortar() también lo pare
    ui.alPlantarse = () => { sonido.boton(); espera(0).then(() => ok(null)); };
  });
  ui.noApostar();
  ui.anunciar('');
  ui.fueraGancho();
  await caja;
  if (!elige) return false;
  await jugarse(elige);
  return true;
}

// Una partida nueva: dinero, nivel y gente del bar
function estrenar(n = 1) {
  cuentas = ultima = null;                      // de la partida de antes ya no se guarda nada, tampoco en qué modo iba
  nivel = n; rondas = comodines = racha = apuesta = 0;
  trago = decidida = null;
  dinero = Math.max(AJUSTES.dinero, n > 1 ? 5 * minima(n) : 0); banca = AJUSTES.banca;
  elegida = 'un cuarto';
  efectos.despejar();
  vida.animo = 'tranquilo';
  corrillo.nueva();
  cuentas = { rondas: 0, ganadas: 0, pilladas: 0, tomadas: 0, nivel: n, golpe: 0, empezo: dinero, pico: dinero, hondo: dinero, logros: [] };
  copas.recoger();
  fichas.quitar();
  fichas.poner('mio', dinero); fichas.poner('suyo', banca);
  pintar();
}

// Apostar, jugar la ronda y volver a apostar, hasta que te plantas o alguno se queda sin nada. directa: la primera ronda empieza ya, con esa copa o esa sorpresa
// Si la mesa viene de una partida guardada, sigue por donde iba
async function partida(directa = null) {
  let ya = !!directa;
  const juega = async que => { await que(); return dinero && banca; };
  const acaba = () => terminar(dinero ? 'arruinado' : 'pelado');
  if (porSeguir) {
    porSeguir = null;
    ui.anunciar('Seguimos', decidida ? decidida.bien ? 'Habías *acertado*' : 'Habías *fallado*' : apuesta ? `Tu apuesta sigue en la mesa: *${enDinero(apuesta)}*` : `Vas por el *nivel ${nivel}*, con *${enDinero(dinero)}*`);
    if (decidida || apuesta) await espera(2000); else espera(500).then(() => comentar('saluda', { siempre: true }));
    if (decidida) { if (!await juega(() => resolver(decidida))) return acaba(); } else ya = !!apuesta;
  } else if (directa) await jugarse(opciones().find(o => o.nombre === 'un cuarto') ?? opciones()[0]);
  else { ui.anunciar(`Tienes ${enDinero(dinero)}`, explicarTope() ?? 'Si *aciertas* dónde está la bola, ganas lo que te juegas'); espera(500).then(() => comentar('saluda', { siempre: true })); }
  for (; ya || await apostar(); ya = false) if (!await juega(() => ya && directa?.length ? ronda(...directa) : ronda())) return acaba();
  terminar('planta');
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
async function esconder(sitio = azar(SITIOS)) {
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

// Mezcla los vasos y deja las manos en la mesa. basta() dice si hay que dejarlo al acabar un cruce. sorpresa: lo que pasa entretanto, si pasa algo.
// Devuelve los cambios que ha hecho
async function mezclar(sitio, puedeRobar, basta = () => false, sorpresa = null) {
  const pasos = planear({ cambios: cambiosDe(nivel), sitio, roba: puedeRobar && Math.random() < AJUSTES.trampa, puede: trile.trampa.puede, sorpresa });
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
    await trile.cruzar(de, a, velocidad(nivel), trucos);
    hechos.push(paso);
    const ladron = Object.keys(trucos).find(l => trucos[l] === 'roba');
    if (ladron ? Math.random() < AJUSTES.delata : i === seLeVan) vida.mirar(ladron ?? azar(LADOS), 0.55);
  }
  ui.cruces(0);
  aturdir(false);                               // ya no se mueve nada: que esté despejado cuando pregunte
  await trile.reposo(Math.min(velocidad(nivel), 3.5));
  return hechos;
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
async function explicarMirones() {
  const de = control.vista;
  efectos.sorprender('mirones', { ...comoEs('mirones'), fuerza: 0.7, cuantos: 1, tarda: 0, quietos: true });
  notar(true);
  await explicar('mirones', () => { const v = control.vista; return Math.hypot(v.giro - de.giro, v.alto - de.alto) > 0.3 || v.dist < 0.65 * de.dist; });
  notar(false);
  await espera(350);
}
// Barbabola te echa el aliento: hay que limpiarse las gafas para ver dónde empieza la bola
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

const VECES = { 2: 'el doble', 3: 'el triple', 4: 'cuatro veces más', 5: 'cinco veces más' };
// Barbabola te invita a algo antes de enseñarte la bola: si lo tomas, ya ves peor cuando la enseña
const PLANO_COPA = { giro: 0, alto: 0.27, mira: new THREE.Vector3(0, -0.185, -0.40) };
async function invitar(clave) {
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
    trago = { clave, fuerza, quedan: duran, comodines: premio, paga };
    cuentas.tomadas++;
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

// ---------- Quien se acerca a chivarte dónde está ----------
const retratos = Object.fromEntries(Object.keys(GENTE).map(g => [g, arte(`pirata/${g}.webp`)]));
let quevenga = false;                          // el panel de pruebas quiere que venga alguien
let chivatazo = null;                          // lo que te han dicho en esta ronda: { quien, dice, verdad, miente, cual, lado }
// En qué lado se ve un vaso desde donde estás: 0, izquierda; 1, centro; 2, derecha
const seVeEn = s => { const x = t => trile.casa[t].clone().project(camara).x; return [...SITIOS].sort((a, b) => x(a) - x(b)).indexOf(s); };
// yaEsta() dice si ya has elegido: entonces no viene, o se calla
async function acercarse(vaso, robada, yaEsta) {
  await espera(500);
  if (yaEsta()) return;
  const c = corrillo.chivar({ vaso, robada, parte: Math.min(apuesta / Math.min(apuesta + dinero, banca, tope(nivel)), 1) }), nombre = corrillo.nombre(c.quien);
  c.cual = Math.floor(Math.random() * 6);
  c.lado = c.dice === 'mano' ? null : seVeEn(c.dice);
  const texto = corrillo.texto(c, c.lado);
  chivatazo = c;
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
function juzgar() {
  const c = chivatazo;
  if (!c || c.juzgado) return;
  c.juzgado = true;
  c.quien.dichos.push(c.verdad);
  apuntar();
  ui.veredicto(c.verdad, c.verdad ? 'Te lo dije.' : c.miente ? 'Huy. Me habré confundido…' : 'Vaya. Lo siento.');
  espera(3000).then(() => { if (chivatazo === c) ui.fueraGancho(); });
}

// ---------- Repetición ----------
const catalejo = new Catalejo(renderer, control, loro), repeticion = new Repeticion({ trile, control, vida, ui, sonido, catalejo, espera });
let alSaltar = () => {};                       // lo que hace el botón «Saltar»
// Vuelve a enseñar la jugada, por el catalejo del loro, y lo deja todo como estaba. Se puede saltar
async function repetir(jugada, toma) {
  const era = trile.foto(), vista = control.vista, suyas = new Set();
  let sigue = true;
  const pausa = ms => new Promise(ok => { if (!sigue) return; const e = { hasta: ahora + ms / 1000, ok }; esperas.add(e); suyas.add(e); });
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
  await Promise.race([acaba, new Promise(ok => { alSaltar = () => espera(0).then(ok); })]);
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

// ---------- Cobrar y pagar ----------
// Deja las manos libres y mueve el dinero de la mesa. No hace esperar: mientras, ya puedes ir apostando
function liquidar(gana) {
  const total = apuesta;
  apuesta = 0;
  caja = (async () => {
    await trile.reposo(2);
    await trile.abrir(2);
    vida.mirar('apuesta', 1.6);
    if (gana > 0) { await fichas.pagar(gana); await fichas.recoger(dinero); }
    else if (gana < 0) await fichas.cobrar(banca);
    else if (total) await fichas.pasar('apuesta', 'mio', total);
  })();
}

// Los logros que se ganan con esta ronda. Se miran en cuanto se sabe el resultado, y se apuntan con él: así da igual cuándo salgas
function queLogros({ bien, por, pillado, pronto }) {
  const gana = bien ? Math.min(apuesta * por, banca) : 0;
  return ganados({
    bien, gana, pillado, faena: pillado && pronto, apostado: apuesta, todo: !dinero,
    racha: bien ? racha + 1 : 0, nivel: bien ? nivel + 1 : nivel, dinero: bien ? dinero + apuesta + gana : dinero, banca: banca - gana,
    tragos: trago ? copas.vacias.length : 0, mentira: !!chivatazo && !chivatazo.verdad, salvado: !bien && !dinero && comodines > 0, hondo: cuentas.hondo,
  }, { llevas: cuentas.logros, tengo: guarda.logros, modo });
}
// Los enseña en grande, mientras Barbabola paga, y se quedan con lo demás que tienes
async function lucir(claves) {
  const varios = claves.length > 1;
  vida.callar();
  ui.anunciar(varios ? `{Has ganado} ${cuantos(claves.length)}` : `{Logro} ${CHAPAS[claves[0]].nombre}`, [varios ? enFila(claves) : comoSeGana(claves[0]), banca ? `Se guarda${varios ? 'n' : ''} si te *plantas*` : `Te ${varios ? 'los' : 'lo'} *llevas*`], 'bien');
  ui.lucir(claves, modo); sonido.chapa(claves.length);
  await espera(2050);
  ui.anunciar('');                              // se va con la chapa: si no, el letrero seguiría ahí mientras apuestas
  cuentas.logros.push(...claves);
}
// Sus nombres, en una frase
function enFila(claves) {
  const n = claves.map(k => `*${CHAPAS[k].nombre}*`), van = n.length > 3 ? [...n.slice(0, 2), `${n.length - 2} más`] : n, ultimo = van.at(-1);
  return van.length > 1 ? `${van.slice(0, -1).join(', ')} ${/^\*I/.test(ultimo) ? 'e' : 'y'} ${ultimo}` : ultimo;
}

async function ronda(copa = queCopa(), sorpresa = queSorpresa(nivel)) {
  ui.boton.hidden = true;
  pintar();
  chivatazo = null;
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
  const jugada = { sitio, pasos: await mezclar(sitio, rondas++ > 0, () => acusado, sorpresa) };
  const pronto = acusado, robada = !!trile.enMano;      // pronto: le ha acusado antes de que preguntara
  let s = null;
  if (!acusado) {
    vida.estado = 'pregunta';
    ui.anunciar('¿Dónde está?', 'Elige *un vaso*, o acúsalo de *hacer trampas*');
    const viene = quevenga || corrillo.viene(nivel);
    quevenga = false;
    let decidido = false;
    if (viene) acercarse(donde(jugada.pasos, sitio, jugada.pasos.length), robada, () => decidido);
    else if (!vida.voz) comentar('pregunta', { a: 0.7 });
    const prisa = async () => { await espera(11000 + 5000 * Math.random()); if (!decidido) comentar('tarda'); };
    prisa();
    s = await Promise.race([elegir(), new Promise(ok => { avisar = ok; })]);
    decidido = true;
    dejarDeElegir();
  }
  ui.acusar.hidden = true;
  ui.anunciar('');
  vida.estado = 'espera';
  vida.callar();
  loro.calma = false;
  cuentas.rondas++;

  const bien = acusado ? robada : s === trile.sitioBola;
  if (acusado && bien) cuentas.pilladas++;
  const por = (acusado ? AJUSTES.pagaTrampa : 1) * (trago?.paga ?? 1), pillado = acusado && bien;
  decidida = { bien, por, comodin: pillado && pronto, logros: queLogros({ bien, por, pillado, pronto }) };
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
      decidida.comodin = false;
      await premiar('Te devolverá una apuesta perdida');
    }
    if (!bien) await ensenar(trile.sitioBola, 'Estaba aquí', 'Jugaba limpio', 'mal');
  } else {
    vida.mirar('tu', 1.5);
    await trile.levantar(s, 1.5);
    if (bien || !robada) juzgar();
    if (bien) {
      celebra('aletea'); ui.anunciar('¡Acertaste!', '', 'bien');
      const tema = racha >= 3 || apuesta >= dinero ? 'aciertaMucho' : 'acierta';
      rematar(tema, comentar(tema));
    } else {
      lamenta(); ui.anunciar('Aquí no está', '', 'mal');
      if (!robada) { const tema = apuesta >= dinero ? 'fallaMucho' : 'falla'; rematar(tema, comentar(tema)); }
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
  await resolver(decidida);
}

// Se cobra o se paga la ronda, y se cambia de nivel. por: por cuánto se multiplica lo que ganas
async function resolver({ bien, por, logros }) {
  loro.guardar();                               // el catalejo, si al final no había nada que repetir
  await digerir(bien);
  racha = bien ? racha + 1 : 0;
  if (bien) {
    const gana = Math.min(apuesta * por, banca);
    cuentas.ganadas++;
    cuentas.golpe = Math.max(cuentas.golpe, gana);
    dinero += apuesta + gana; banca -= gana;
    cuentas.pico = Math.max(cuentas.pico, dinero);
    nivel++;
    cuentas.nivel = Math.max(cuentas.nivel, nivel);
    ui.cambia(gana);
    if (banca) ui.anunciar(`Nivel ${nivel}`, por > 1 ? `Cobras *${VECES[por] ?? `${por} veces más`}*` : (logros.length ? null : explicarPlante() ?? explicarTope()) ?? 'Ahora, un poco más rápido', 'bien');      // con un logro detrás, no daría tiempo a leer la explicación
    liquidar(gana);
  } else {
    const pierde = apuesta;
    if (comodines && await salvarse(pierde)) {
      dinero += pierde;
      ui.anunciar('Te salva un comodín', `Recuperas *${enDinero(pierde)}*`);
      comentar('salvado', { siempre: true });
      liquidar(0);
    } else {
      banca += pierde;
      ui.cambia(-pierde);
      ui.anunciar(dinero ? `Pierdes ${enDinero(pierde)}` : 'Te ha desplumado', dinero ? `Sigues en el nivel ${nivel}` : '', 'mal');
      liquidar(-pierde);
    }
  }
  if (dinero) cuentas.hondo = Math.min(cuentas.hondo, dinero);
  vida.animo = animoDe();
  pintar();
  if (logros.length) { await espera(bien ? 750 : 1500); await lucir(logros); }
  decidida = null;
  pintar();
}

// Has perdido y te queda algún comodín: puedes gastarlo y recuperar la apuesta, o guardarlo para cuando haya más en juego
async function salvarse(pierde) {
  if (dinero) {
    ui.anunciar(`Pierdes ${enDinero(pierde)}`, `# Con un comodín los *recuperas*`, 'mal');
    ui.gastar.hidden = ui.guardar.hidden = false;
    const si = await new Promise(ok => {
      ui.gastar.onclick = () => espera(0).then(() => ok(true));
      ui.guardar.onclick = () => { sonido.boton(); espera(0).then(() => ok(false)); };
    });
    ui.gastar.hidden = ui.guardar.hidden = true;
    if (!si) return false;
  }
  comodines--;
  ui.carta('gasta'); sonido.gastar();
  return true;
}

// ---------- Final de la partida ----------
// como: 'planta', 'pelado' (te quedas sin nada) o 'arruinado' (se queda sin nada Barbabola)
const FINALES = { planta: 'Te plantas', pelado: 'Te ha desplumado', arruinado: `¡Has desplumado a ${NOMBRE}!` };
async function terminar(como) {
  const record = guarda.lee(modo), gana = dinero - cuentas.empezo, sello = dinero > record && gana > 0 && !probando;
  const { logros } = cuentas, perdidos = como === 'pelado';
  if (sello) guarda.pon(modo, dinero);        // antes que nada, por si cierras ya
  if (!perdidos && !probando) guardarLogros(logros, modo);
  if (!suelta) guarda.partida = null;
  await caja;
  await espera(como === 'planta' ? 250 : 900);
  ui.anunciar('');
  ui.fueraGancho();
  ui.pantalla('fin');
  control.acabar();
  vida.animo = { planta: gana > 0 ? 'enfadado' : 'pillo', pelado: 'contento', arruinado: 'hundido' }[como];
  const tema = como === 'planta' ? gana > 0 ? 'teVasRico' : 'teVas' : como;
  rematar(tema, comentar(tema, { siempre: true }), { siempre: true });
  if (como === 'arruinado') festejar();
  await espera(500);
  sonido.imprime();
  const son = corrillo.compinches, tasa = cuentas.rondas ? `${cuentas.ganadas} de ${cuentas.rondas}` : '0';
  ui.cuenta({
    titulo: como !== 'planta' || gana > 0 ? FINALES[como] : gana ? 'Te vas con menos' : 'Te vas como viniste',
    lista: [['Rondas ganadas', tasa], ['Nivel', `${cuentas.nivel} (${MODOS[modo].nombre.toLowerCase()})`], ['Trampas pilladas', String(cuentas.pilladas)], ['Mejor golpe', cuentas.golpe ? '+' + enDinero(cuentas.golpe) : '—'], ...(cuentas.tomadas ? [[`Invitaciones de ${NOMBRE}`, String(cuentas.tomadas)]] : [])],
    logros: logros.length ? { claves: logros, modo, perdidos, titulo: perdidos ? 'Logros perdidos' : probando ? 'Logros de prueba' : 'Logros' } : null,
    que: 'Te llevas', total: enCorto(dinero), sello: como === 'arruinado' ? 'Banca rota' : sello ? 'Récord' : '',
    nota: (perdidos ? loQuePerdiste(record) : logros.length && !probando ? `Guardas ${enFila(logros)}. ` : '') + (corrillo.gente.some(g => g.dichos.length) ? `Con ${NOMBRE} ${son.length > 1 ? 'iban' : 'iba'} *${son.join('* y *')}*.` : ''),
  });
  if (logros.length && !perdidos) { await espera(1150); sonido.chapa(logros.length); }
  if (sello || como === 'arruinado') { await espera(logros.length ? 750 : 1150); sonido.sello(); }
}
// Lo que te habrías llevado si te hubieras plantado a tiempo
function loQuePerdiste(record) {
  const { pico, empezo, logros } = cuentas, subio = pico > empezo, mejor = subio && pico > record && !probando;
  const tuvo = subio ? `Llegaste a tener *${enDinero(pico)}*. ` : '';
  if (logros.length) return `${tuvo}Pierdes ${enFila(logros)}. Si te hubieras plantado, ${logros.length > 1 || mejor ? 'serían tuyos' : 'sería tuyo'}. `;
  return subio ? `${tuvo}${mejor ? 'Si te hubieras plantado, sería tu récord' : `Tu récord sigue en *${enDinero(record)}*`}. ` : '';
}
// Has dejado sin nada a Barbabola: confeti y aplausos
async function festejar() {
  sonido.gana();
  loro.hacer('aletea');
  efectos.despejar();                          // si llevabas algo bebido, se te pasa
  await listo(efectos.calentarEscena(escena, camara, ['confeti']));
  efectos.sorprender('confeti', { fuerza: 0.35, abierta: true });
  aturdir(true);
}

// ---------- Tutorial: la primera vez que se juega, o desde «Cómo se juega» ----------
let ensenando = false;
async function ensenarTrucos() {
  ensenando = loro.calma = true;
  aturdir(false);
  vida.estado = 'quieto';
  ui.saltar.hidden = false;
  alSaltar = () => { guarda.ver(); cortar(); sentarse(); };
  await tutorial({ trile, control, ui, espera });
  guarda.ver();
  ensenando = loro.calma = false;
  ui.saltar.hidden = true;
  sentarse();
}

// Desde la pausa: deja la partida como está apuntada y, al acabar, la sigue
function tutorialEnPartida() {
  for (const id of ['reglas', 'descanso']) document.getElementById(id).close();
  cortar();
  porSeguir = ultima;
  ensenarTrucos();
}
// A jugar: por donde ibas, si había una partida guardada
function sentarse() {
  if (porSeguir) retomar(porSeguir);
  partida();
}

// Deja a medias lo que esté pasando: las esperas pendientes no acaban nunca y con ellas se olvida la ronda
function cortar() {
  esperas.clear();
  callarLoro();
  ensenando = loro.calma = false;
  loro.guardar();
  dejarDeElegir();
  trile.parar();
  ui.cruces(0);
  ui.anunciar('');
  ui.acusar.hidden = ui.boton.hidden = ui.saltar.hidden = ui.beber.hidden = ui.rechazar.hidden = ui.gastar.hidden = ui.guardar.hidden = true;
  ui.noApostar();
  ui.fueraGancho(true);
  ui.lucir([]);
  ui.sinCuenta();
  ui.repetir(null);
  catalejo.quitar();
  racha = 0;
  trago = chivatazo = decidida = null;
  caja = Promise.resolve();
  dinero += apuesta; apuesta = 0;               // lo que estuviera en juego vuelve a ser tuyo
  fichas.asentar({ mio: cuentas ? dinero : 0, suyo: cuentas ? banca : 0 });
  pintar();
  copas.quitar();
  efectos.despejar();
  vida.calmar();
  vida.estado = 'espera';
  control.volver(0.9);
  aturdir(true);
}

// ---------- Panel de pruebas (tecla D, o #dev en la dirección y el botón «Pruebas») ----------
function entrar(n) {
  cortar();
  probando = suelta = true;
  porSeguir = null;
  quevenga = false;
  estrenar(n);
  dev.pinta();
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
// Una jugada inventada, para ver la repetición: 'Right' o 'Left' (la mano que roba), 'farol' o 'despiste'
async function verRepeticion(n, cual) {
  entrar(n);
  dev.mirando(false);
  const mano = LADOS.includes(cual), sirve = p => mano ? p.trucos[cual] === 'roba' : cual !== 'farol' || Object.values(p.trucos).includes('farol');
  let jugada;
  do { const sitio = azar(SITIOS); jugada = { sitio, pasos: planear({ cambios: cambiosDe(n), sitio, roba: mano, puede: trile.trampa.puede }) }; } while (!jugada.pasos.some(sirve));
  const acaba = donde(jugada.pasos, jugada.sitio, jugada.pasos.length);
  trile.ponerBola(acaba);
  await repetir(jugada, repeticion.elegir(jugada, { elegido: cual === 'despiste' ? azar(SITIOS.filter(s => s !== acaba)) : null, robada: mano, acusado: cual === 'farol' }));
  ui.boton.textContent = 'Jugar'; ui.boton.hidden = false;
}
const dev = DEV && new Dev({
  velocidad, cambios: cambiosDe, minima, tope, ver,
  robo: n => ROBO / FPS / Math.min(velocidad(n), AJUSTES.maximaRobo),
  nivel(n) { nivel = n; pintar(); this.retocar(); },
  parar() { cortar(); dev.mirando(false); ui.boton.textContent = 'Jugar'; ui.boton.hidden = false; },
  jugar(n) { entrar(n); dev.mirando(false); partida(); },
  invitar(n, copa) { entrar(n); dev.mirando(false); partida([copa]); },
  sorprender(n, clave) { entrar(n); dev.mirando(false); partida([null, clave]); },
  jugada: verRepeticion,
  chivar(n) { entrar(n); dev.mirando(false); quevenga = true; partida([null, null]); },
  compinches: () => corrillo.compinches,
  // Como si lo acabaras de ganar; después sigue la partida, para ver cómo queda al plantarte
  logro(n, clave) { entrar(n); dev.mirando(false); espera(700).then(() => lucir([clave])).then(() => { pintar(); return partida(); }); },
  // Como si acabaras de quitarle lo último que le quedaba
  ganar(n) {
    entrar(n); dev.mirando(false);
    const gana = banca;
    dinero += gana; banca = 0;
    Object.assign(cuentas, { rondas: n, ganadas: n, nivel: n, golpe: gana, pico: dinero });
    ui.cambia(gana);
    liquidar(gana);
    pintar();
    terminar('arruinado');
  },
  coleccion: () => vitrina(true),
  quien: { hacer: m => vida.hacer(m), poner: c => vida.poner(c, 3), hablar: t => comentar(t, { siempre: true }), loro: k => { if (k === 'habla') loro.hablar(azar(Object.values(DEL_LORO).flat())); else if (k !== 'catalejo') loro.hacer(k); else if (loro.lleva.a) loro.guardar(); else loro.sacar(); } },
  estorba: (clave, n) => cuantoEstorba(SORPRESAS[clave], n),
  // Los números de una sorpresa han cambiado: si se está viendo, que se note ya
  retocar() { const s = efectos.sorpresa; if (s && s.clave in SORPRESAS) Object.assign(s, comoEs(s.clave)); },
  // Para probar, se cambia sin empezar de cero; pero entonces lo que estuvieras jugando ya es una prueba, y la guardada se queda como estaba
  modo(clave) {
    if (clave === modo) return;
    if (document.body.dataset.pantalla === 'juego' && !suelta) {
      if (!aMedias()) return cambiarModo(clave);
      probando = suelta = true;
    }
    usarModo(clave);
    pintar();
    this.retocar();
  },
  preguntar() { entrar(1); dev.mirando(false); espera(900).then(preguntarModo).then(() => partida()); },
  repetir(clave) { explicadas.delete(clave); guarda.explicar(explicadas); },
  efectos,
  efecto(k, f) { efectos.poner(k, f); if (f) probando = true; if (!elegirTecla) aturdir(true); if (parado) dibujar(); },
  tutorial() { entrar(1); dev.mirando(false); ensenarTrucos(); },
  tapar(tapado) { control.tapado = tapado; for (const c in tapado) document.body.style.setProperty(`--${c}`, `${tapado[c]}px`); },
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
ui.montarModos(MODOS, clave => { if (!parado) { sonido.empezar(); sonido.boton(); } elegirModo(clave); }, clave => { sonido.boton(); vida.poner(MODOS[clave].cara, 6); });
ui.modo(modo);
ui.alCambiarModo = clave => { sonido.empezar(); sonido.boton(); cambiarModo(clave); };
// Con un diálogo abierto (menos el de la dificultad) no se calcula ni se dibuja nada: la imagen se queda como estaba y el audio se duerme
function parar(si) {
  parado = si;
  sonido.dormir(si);
  if (si) { renderer.setAnimationLoop(null); ui.fps(0); }
  else { reloj.reset(); contados = desde = 0; renderer.setAnimationLoop(siToca); }
}
async function pausar() {
  if (parado || document.body.dataset.pantalla !== 'juego') return;
  parar(true);
  ui.alSalir(!suelta && !!guarda.partida);
  ui.modo(modo);
  await ui.dialogo('descanso');
  ui.modo(modo);                                // si había señalado otro sin cambiarlo
  parar(false);
}
async function reglas() {
  const p = parado;
  for (const o of document.querySelectorAll('.con-copa')) o.hidden = !invita();       // solo se explica lo que puede pasar
  for (const o of document.querySelectorAll('.con-sorpresas')) o.hidden = !Object.values(SORPRESAS).some(s => s.sale > 0);
  for (const o of document.querySelectorAll('.con-gancho')) o.hidden = !(GANCHO.sale > 0);
  document.querySelector('.con-que').textContent = enDinero(AJUSTES.dinero);
  ui.borrarRecord(guarda.lee(modo), MODOS[modo].nombre.toLowerCase(), () => {
    guarda.borra(modo);
    pintar();
    if (ui.monedas.length) ui.ofrecerPlante(plante());      // sin récord, igual ya puedes plantarte
    if (document.body.dataset.pantalla === 'menu') menu();                      // ni «Partida nueva» pregunta lo mismo
  });
  document.querySelector('.con-tope').hidden = !(AJUSTES.tope > 0);
  document.querySelector('.con-doble').hidden = !(AJUSTES.pagaTrampa > 1);
  document.querySelector('.cuanto').textContent = VECES[AJUSTES.pagaTrampa] ?? '';
  parar(true);
  await ui.dialogo('reglas');
  parar(p);
}
// La colección: los guardados y, aparte, los que aún no lo están, de la partida en marcha o de la que dejaste a medias. todos: como si los tuvieras, para el panel de pruebas
async function vitrina(todos = false) {
  const p = parado, va = document.body.dataset.pantalla === 'juego' ? { modo, cuentas } : guarda.partida;
  const pon = () => {
    const tengo = todos ? Object.fromEntries(Object.keys(CHAPAS).map(k => [k, modo])) : guarda.logros;
    ui.vitrina(Object.keys(CHAPAS).map(clave => {
      const nuevo = !todos && !!va?.cuentas.logros.includes(clave);
      return { clave, nombre: CHAPAS[clave].nombre, como: comoSeGana(clave), modo: nuevo ? va.modo : tengo[clave], nuevo };
    }), Object.keys(tengo).length, todos ? null : () => { guarda.logros = null; pon(); if (document.body.dataset.pantalla === 'menu') menu(); });
  };
  pon();
  parar(true);
  await ui.dialogo('logros');
  parar(p);
}
async function creditos() {
  const p = parado;
  parar(true);
  await ui.dialogo('creditos');
  parar(p);
}
const pulsar = (id, hacer) => { document.getElementById(id).onclick = () => { sonido.empezar(); sonido.boton(); hacer(); }; };
// Sigue la partida guardada, si la hay
let preparando = null, aPunto = false;           // lo que falta por preparar al abrir el juego, y si ya has pulsado para empezar
async function empezar(conTutorial) {
  ui.jugar.disabled = true;
  if (preparando) {
    if (aPunto) return;
    aPunto = true;
    ui.jugar.textContent = 'Preparando…';
    await preparando;
  }
  suelta = false;
  vida.estado = 'espera';
  ui.pantalla('juego');
  control.empezar();
  estrenar();
  porSeguir = guarda.partida;
  if (porSeguir && !conTutorial) retomar(porSeguir);
  espera(1100).then(async () => {
    if (!guarda.modo) await preguntarModo();
    if (conTutorial) ensenarTrucos(); else partida();
  });
}
// Otra partida, después de la cuenta
function otraVez() {
  ui.sinCuenta();
  estrenar();
  ui.pantalla('juego');
  control.empezar();
  vida.poner('pillo', 2);
  espera(900).then(() => partida());
}
// Sin recargar la página: se saldría de la pantalla completa
function alMenu() {
  cortar();
  cuentas = porSeguir = null;
  suelta = false;
  fichas.quitar();
  probando = !!dev && (dev.cambiado || efectos.hay);
  if (dev) dev.mirando(false);
  vida.animo = 'tranquilo';
  vida.estado = 'menu';
  menu();
  control.acabar();
}
// El menú ofrece seguir si dejaste una a medias; entonces, empezar otra pregunta antes
function menu() {
  const p = guarda.partida;
  if (p && p.modo !== modo) usarModo(p.modo);   // el panel de pruebas puede haberlo cambiado
  const pregunta = p && siLaDejas(p);
  ui.menu(p && { nivel: p.nivel, dinero: tuyo(p), pregunta: `¿Seguro? ${pregunta[0].toUpperCase()}${pregunta.slice(1)}` }, `${Object.keys(guarda.logros).length} de ${Object.keys(CHAPAS).length}`);
  ui.pantalla('menu');
}
ui.alEmpezarOtra = () => { sonido.empezar(); sonido.boton(); guardarPremios(); guarda.partida = null; ui.menu(null); empezar(false); };
pulsar('jugar', () => empezar(!guarda.visto));
pulsar('ver-tutorial', () => { if (document.body.dataset.pantalla === 'juego') return tutorialEnPartida(); document.getElementById('reglas').close(); empezar(true); });
pulsar('pausa-tutorial', tutorialEnPartida);
pulsar('saltar', () => alSaltar());
pulsar('boton', () => { ui.boton.hidden = true; estrenar(nivel); partida(); });
pulsar('otra', otraVez);
pulsar('al-menu', alMenu);
pulsar('como', reglas);
pulsar('ver-reglas', reglas);
for (const id of ['ver-logros', 'pausa-logros']) pulsar(id, () => vitrina());
pulsar('ver-creditos', creditos);
pulsar('entera', () => ui.completa());
pulsar('mezcla', () => ui.mezclador());
pulsar('pausa', pausar);
pulsar('ver-fps', () => { ui.verFps(!ui.conFps); sonido.dormir(true); });
pulsar('pruebas', () => dev.abrir());
pulsar('ver-pruebas', () => { document.getElementById('descanso').close(); dev.abrir(true); });
const conPruebas = () => ui.conPruebas(!!dev && location.hash.toLowerCase() === '#dev');
addEventListener('hashchange', conPruebas);
conPruebas();
pulsar('salir', () => { document.getElementById('descanso').close(); alMenu(); });
pulsar('centrar', () => control.centrar());
control.alMover = movida => { ui.centrar.hidden = !movida; };
addEventListener('keydown', e => {
  if (e.repeat || e.ctrlKey || e.altKey || e.metaKey || ui.hayDialogo()) return;
  const t = e.key.toLowerCase(), enter = (t === 'enter' || t === ' ') && document.activeElement === document.body;
  if (t >= '1' && t <= '4' && ui.monedas.length) ui.monedas[Number(t) - 1]?.click();
  else if (t >= '1' && t <= '3') elegirTecla?.(Number(t) - 1);
  else if (t === 'p' && ui.monedas.length && !ui.plantarse.hidden) ui.plantarse.click();
  else if (t === 'g' && !ui.gastar.hidden) ui.gastar.click();
  else if (t === 'n' && !ui.guardar.hidden) ui.guardar.click();
  else if (t === 't' && !ui.acusar.hidden) ui.acusar.click();
  else if (t === 'b' && !ui.beber.hidden) ui.beber.click();
  else if (t === 'n' && !ui.rechazar.hidden) ui.rechazar.click();
  else if (t === 'c' && !ui.centrar.hidden) control.centrar();
  else if (t === 'm') { sonido.empezar(); callar(); }
  else if (t === 'f') ui.verFps(!ui.conFps);
  else if (t === 'd' && dev) dev.abrir();
  else if (t === 'escape') pausar();
  else if (enter && !ui.saltar.hidden) ui.saltar.click();
  else if (enter && !ui.boton.hidden) ui.boton.click();
  else if (enter && ui.monedas.length) ui.monedas.find(b => b.classList.contains('marcada'))?.click();
  else if (enter && document.body.dataset.pantalla === 'fin' && !document.getElementById('cuenta').hidden) ui.otra.click();
  else return;
  e.preventDefault();
});
control.limpia = e => efectos.sorpresa?.abierta !== false && efectos.limpias(e) < 0.5;
const aviso = new Aviso(renderer, [arte('pirata/tablero.webp'), arte('pirata/tabla.webp')]), vineta = new Vineta(renderer), apostando = document.getElementById('apostar');
function dibujar(dt = 0) {
  efectos.dibujar(escena, camara, dt);
  aviso.dibujar(ahora, ui, apostando);
  if (!ui.repitiendo) vineta.dibujar();         // en la repetición solo importan las manos
  catalejo.dibujar(dt);
}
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
  const c = chivatazo;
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
  fichas.update(dt);
  acompanar(dt);
  tono.update(dt);
  bar.update?.(dt, { parte: document.body.dataset.pantalla === 'menu' ? 1 : banca / AJUSTES.banca, camara, mira: control.mira });
  loro.update(dt);
  loro.apartar(camara, control.mira);
  oir(dt);
  for (const v of trile.vasos) v.traverse(o => {
    if (o.isMesh) o.material.emissiveIntensity += ((v.name.endsWith(resaltado) ? 0.42 : 0) - o.material.emissiveIntensity) * Math.min(dt * 14, 1);
  });
  dibujar(dt);
}
// Con límite de fps (IMAGEN, en ajustes.js), los avisos de la pantalla que llegan antes de tiempo se dejan pasar. Se cuenta desde cuándo tocaba y no desde
// cuándo se dibujó: así la media sale la pedida aunque no encaje con los hercios de la pantalla. El milisegundo es lo que baila el reloj del navegador
let toca = 0;
function siToca(t) {
  if (IMAGEN.fps) {
    if (t < toca - 1) return;
    toca = Math.max(toca + 1000 / IMAGEN.fps, t);
  }
  fotograma(t);
}
pintar();
vida.estado = 'menu';
await efectos.primerDibujo(escena, camara, [aviso, vineta, catalejo], u => avanza(u, u > 0.5 ? 'Escondiendo la bola…' : undefined));
await catalejo.preparar();
fotograma(performance.now());                 // con la barra aún puesta: el menú sale con todo dibujado
contados = desde = 0;
menu();
// En Firefox, la sala se queda quieta hasta tener preparados los efectos y las copas. El menú se puede usar; si pulsas «Jugar» antes, espera (empezar)
if (!efectos.enParalelo) {
  for (let i = 0, t = performance.now(); i < 9; i++) fotograma(t + 50 * i);       // que se quede quieto ya en su postura
  preparando = efectos.calentarPorPartes(escena, camara, copas.muestras()).catch(e => console.warn('Sin preparar los efectos', e));
  await preparando;
  preparando = null;
  contados = desde = 0;                       // esta espera no cuenta para los fps
}
renderer.setAnimationLoop(siToca);
window.trile = trile;     // para probar cosas desde la consola del navegador
window.vista = { escena, camara, renderer, control, efectos, copas, fichas, vida, corrillo, puerto: bar.puerto, loro };
