// Marcador, anuncios, naipes, chapas de los logros, fichas para apostar, bocadillos, repeticiones, la cuenta y diálogos. Solo pinta: las reglas están en ronda.js y compañía.
import { CHAPAS, METALES } from './logros.js';
import { MODOS } from './dificultad.js';
import { enDinero, enCorto } from './tema.js';

const $ = id => document.getElementById(id);
// En los textos, *así* se resalta, {así} va encima en pequeño, ~así~ no sale en un móvil, donde no cabe, y # es un naipe
const trozo = t => {
  const caja = { '*': 'b', '{': 'small', '#': 'i', '~': 'span' }[t[0]];
  return caja ? Object.assign(document.createElement(caja), { textContent: t.slice(1, -1) }) : t;
};
const escribe = (nodo, texto) => nodo.replaceChildren(...texto.split(/(\*[^*]+\*|\{[^}]+\}|~[^~]+~|#)/).filter(Boolean).map(trozo));
const reinicia = (nodo, clase) => { nodo.classList.remove(clase); void nodo.offsetWidth; nodo.classList.add(clase); };
const nuevo = (que, cosas = {}, ...dentro) => { const n = Object.assign(document.createElement(que), cosas); n.append(...dentro); return n; };
// Una cantidad en grande. Va solo el número; en qué dinero es, para quien lo oye
function ponDinero(donde, n) {
  donde.textContent = enCorto(n);
  donde.setAttribute('aria-label', enDinero(n));
}
// La chapa de un logro. modo: la dificultad en la que lo tienes, que dice de qué metal es; sin ella, está apagada
function chapa(clave, modo) {
  const i = Object.keys(CHAPAS).indexOf(clave), c = nuevo('i', { className: `chapa ${METALES[modo] ?? 'nada'}`, title: CHAPAS[clave].nombre });
  c.style.setProperty('--x', i % 4);
  c.style.setProperty('--y', Math.floor(i / 4));
  return c;
}
const quieto = window.matchMedia('(prefers-reduced-motion:reduce)');
// Ajusta la caja a lo que ocupa el texto: con las líneas igualadas sobraría sitio a la derecha
function cenir(p) {
  p.style.width = '';
  const rango = document.createRange(), escala = p.getBoundingClientRect().width / p.offsetWidth || 1;
  rango.selectNodeContents(p);
  const c = [...rango.getClientRects()];
  if (c.length) p.style.width = `${Math.ceil((Math.max(...c.map(x => x.right)) - Math.min(...c.map(x => x.left))) / escala) + 1}px`;
}

export const ui = {
  boton: $('boton'), acusar: $('acusar'), jugar: $('jugar'), centrar: $('centrar'), saltar: $('saltar'),
  beber: $('beber'), rechazar: $('rechazar'), gastar: $('gastar'), guardar: $('guardar'), plantarse: $('plantarse'), otra: $('otra'), alMenu: $('al-menu'),
  nivel: 1, comodines: 0, dinero: 0,

  pantalla(cual) { document.body.dataset.pantalla = cual; },

  // tono: 'bien', 'mal' o nada. detalle: un texto, o varios para ponerlos en fila
  anunciar(titulo, detalle = '', tono = '') {
    const a = $('anuncio');
    a.classList.remove('bien', 'mal');
    if (tono) a.classList.add(tono);
    escribe($('texto'), titulo);
    a.classList.toggle('largo', titulo.replace(/\{.*\}/, '').length > (titulo.includes('{') ? 16 : 28));
    if (titulo) a.style.setProperty('--nivel', `${Math.ceil(document.querySelector('.rango').getBoundingClientRect().right) + 14}px`);      // hasta dónde llega el cartel del nivel, que crece con las chapas: para no pisarlo
    this.detallar(detalle);
    if (titulo) reinicia(a, 'entra');
  },
  detallar(detalle) {
    $('detalle').replaceChildren(...[detalle].flat().filter(Boolean).map(t => { const s = document.createElement('span'); escribe(s, t); return s; }));
  },

  // logros: los que aún no has guardado; dificultad: en la que juegas; queda: lo que marca la barra de la calavera, de 0 a 1, y banca, el dinero que es
  marcador({ nivel, record, modo, comodines, dinero, apuesta, logros, dificultad, queda = 1, banca }) {
    const n = $('nivel');
    if (nivel !== this.nivel) { n.classList.remove('sube', 'baja'); reinicia(n, nivel > this.nivel ? 'sube' : 'baja'); }
    n.textContent = this.nivel = nivel;
    $('queda').style.setProperty('--queda', queda.toFixed(3));
    $('quedan').textContent = `le quedan ${enCorto(banca)}`;
    $('record').textContent = enCorto(record);
    $('record-modo').textContent = modo;
    $('juego').hidden = !apuesta;
    if (apuesta) $('jugado').textContent = enCorto(apuesta);
    this.contar(dinero);
    this.naipes(comodines);
    this.enJuego(logros, dificultad);
  },
  // Chapas pequeñas al lado del nivel. Se ponen de nuevo solo si han cambiado: así la página se queda quieta
  enJuego(logros, modo) {
    const s = $('sin-guardar'), son = logros.join() + modo;
    if (son === this.puestas) return;
    this.puestas = son;
    s.hidden = !logros.length;
    s.setAttribute('aria-label', `Sin guardar: ${logros.map(k => CHAPAS[k].nombre).join(', ')}`);
    s.style.setProperty('--n', logros.length);
    s.replaceChildren(...logros.map(k => chapa(k, modo)));
  },
  // El dinero corre hasta la cantidad nueva
  contar(hasta) {
    const de = this.dinero, d = $('dinero'), dura = quieto.matches ? 1 : 520;
    let t0 = null;
    this.dinero = hasta;
    if (de === hasta) { ponDinero(d, hasta); return; }
    d.classList.remove('sube', 'baja');
    reinicia(d, hasta > de ? 'sube' : 'baja');
    cancelAnimationFrame(this.corre);
    const paso = t => {
      const u = Math.min((t - (t0 ??= t)) / dura, 1);
      ponDinero(d, u === 1 ? hasta : Math.round((de + (hasta - de) * (1 - (1 - u) ** 3)) / 5) * 5);
      if (u < 1) this.corre = requestAnimationFrame(paso);
    };
    this.corre = requestAnimationFrame(paso);
  },
  // Lo que ganas o pierdes, que sale un momento al lado del dinero
  cambia(n) { const c = $('cambia'); c.textContent = (n > 0 ? '+' : '−') + enCorto(Math.abs(n)); c.className = n > 0 ? 'gana' : 'pierde'; reinicia(c, 'sale'); },

  // ---------- Apostar ----------
  // opciones: [{ n, nombre }]; marcada: la que se elige con Intro; primera: aún no sabes que hay que pulsar aquí (mira aviso.js)
  apostar(opciones, { marcada, plante, primera = false, titulo = '¿Cuánto te juegas?' }) {
    $('apostar-titulo').textContent = titulo;
    this.monedas = opciones.map(({ n, nombre }, i) => {
      const cuanto = n.toLocaleString('es-ES', { useGrouping: 'always' }), color = opciones.length - i <= 1 ? 'todo' : ['minimo', 'cuarto', 'mitad'][i];
      const b = nuevo('button', { className: `moneda ${color}`, title: `Apostar ${enDinero(n)} (${i + 1})` }, nuevo('i', { className: 'disco' }, nuevo('b', { textContent: cuanto })), nuevo('small', { textContent: nombre }));
      b.style.setProperty('--letras', cuanto.length);
      b.setAttribute('aria-label', `Apostar ${enDinero(n)}: ${nombre}`);
      if (i === marcada) b.classList.add('marcada');
      return b;
    });
    $('monedas').replaceChildren(...this.monedas);
    this.ofrecerPlante(plante);
    $('apostar').hidden = false;
    this.primera = primera;
    this.encima = false;
  },
  // record: el dinero, si supera el récord; logros: cuántos hay sin guardar. Sin nada que llevarse, no se ofrece
  ofrecerPlante({ record, logros }) {
    const cuantos = `*${logros}\u00a0logro${logros === 1 ? '' : 's'}*`, dinero = `*${enCorto(record)}*~\u00a0doblones~`, con = [record && dinero, logros && cuantos].filter(Boolean).join(' y ');
    $('plantarse').hidden = !con;
    this.conDuda($('plantarse'), `Me planto con ${con}`, `¿Seguro?${record ? `~ Tu récord será~ ${dinero}${logros ? ` y~ guardas~ ${cuantos}` : ''}` : `~ Guardas~ ${cuantos}`}`, () => this.alPlantarse());
  },
  noApostar() { $('apostar').hidden = true; this.monedas = []; },
  monedas: [],

  // Un botón que acaba con algo: la primera vez pregunta, y a la segunda lo hace. Si no, en unos segundos se le pasa
  conDuda(b, normal, pregunta, hacer) {
    const calma = () => { clearTimeout(b.duda); b.duda = null; b.classList.remove('duda'); escribe(b, normal); };
    calma();
    b.onclick = () => {
      if (b.duda) { calma(); hacer(); return; }
      b.duda = setTimeout(calma, 5000);
      b.classList.add('duda');
      escribe(b, pregunta);
    };
  },

  // ---------- Menú y pausa ----------
  // guardada: { nivel, dinero, pregunta } de la partida a medias, o null. pregunta: lo que se dice antes de dejarla por otra. logros: los que tienes, «5 de 12»
  menu(guardada, logros) {
    if (logros) escribe($('ver-logros'), `Logros {${logros}}`);
    this.jugar.disabled = false;
    escribe(this.jugar, guardada ? 'Seguir' : 'Jugar');
    if (guardada) this.jugar.append(nuevo('small', { textContent: `Nivel ${guardada.nivel} · ${enDinero(guardada.dinero)}` }));
    $('nueva').hidden = !guardada;
    if (guardada) this.conDuda($('nueva'), 'Partida nueva', guardada.pregunta, () => this.alEmpezarOtra());
  },
  // En «Cómo se juega». Con 0 no hay nada que borrar
  borrarRecord(cuanto, modo, borrar) {
    const b = $('borrar-record');
    b.hidden = !cuanto;
    b.disabled = false;
    this.conDuda(b, 'Borrar récord', `¿Seguro? Pierdes tus *${enDinero(cuanto)}* en ${modo}`, () => { borrar(); b.disabled = true; escribe(b, 'Récord borrado'); });
  },
  // La colección. lista: [{ clave, nombre, como, modo (en qué dificultad lo tienes), nuevo (ganado, pero sin guardar) }]; tiene: cuántos hay guardados; borrar: null si no se puede
  vitrina(lista, tiene, borrar) {
    const b = $('borrar-logros');
    $('logros-tiene').textContent = `${tiene} de ${lista.length}`;
    $('vitrina').replaceChildren(...lista.map(({ clave, nombre, como, modo, nuevo: sin }) => nuevo('li', { className: sin ? 'sin' : modo ? '' : 'falta' }, chapa(clave, modo),
      nuevo('div', {}, nuevo('b', { textContent: nombre }), nuevo('span', { textContent: como }), ...(modo ? [nuevo('small', { textContent: sin ? 'Sin guardar: plántate' : `En ${MODOS[modo].nombre.toLowerCase()}` })] : [])))));
    b.hidden = !borrar || !tiene;
    b.disabled = false;
    if (borrar) this.conDuda(b, 'Borrar logros', `¿Seguro? Pierdes ${tiene === 1 ? 'el que tienes' : `los *${tiene}* que tienes`}`, () => { borrar(); b.hidden = false; b.disabled = true; escribe(b, 'Logros borrados'); });
  },
  // Chapas grandes en el centro: los que acabas de ganar. Sin ninguno, se quitan
  lucir(claves, modo) {
    const p = $('premio');
    p.style.setProperty('--n', claves.length);
    p.replaceChildren(...claves.map(k => chapa(k, modo)));
    reinicia(p, 'sale');
  },
  alSalir(guarda) { $('salir').textContent = guarda ? 'Guardar y salir' : 'Salir al menú'; },

  // ---------- Bocadillo de Barbabola ----------
  bocadillo(texto) {
    const b = $('bocadillo');
    b.hidden = !texto;
    if (!texto) return;
    escribe(b.firstElementChild, texto);
    b.style.setProperty('--ancho', `${Math.min(Math.max(texto.length * 0.32, 5.5), 11.5)}em`);
    this.lado = this.tope = 0;
    b.style.visibility = 'hidden';                 // no se ve hasta que está en su sitio
  },
  // x, y: la boca en la pantalla; medio: media cabeza; loro: dónde empieza, si está a su derecha. Se pone al lado donde haya más sitio
  situarBocadillo(x, y, medio, loro = innerWidth) {
    const b = $('bocadillo');
    if (b.hidden) return;
    const a = $('apostar'), borde = Math.min(a.offsetLeft > innerWidth / 2 ? a.offsetLeft : innerWidth, loro);      // sin pisar las fichas, si están a la derecha, ni al loro
    const hueco = medio * 1.15 + 16, derecha = borde - x - hueco, izquierda = x - hueco;
    this.lado ||= derecha >= 230 || derecha > izquierda ? 1 : -1;
    if (b.dataset.lado !== String(this.lado)) b.dataset.lado = this.lado;
    const tope = Math.round(Math.max((this.lado > 0 ? derecha : izquierda) - 10, 96) / 12) * 12;
    if (tope !== this.tope) { this.tope = tope; b.style.setProperty('--tope', `${tope}px`); cenir(b.firstElementChild); }
    const { offsetWidth: w, offsetHeight: h } = b;
    const px = this.lado > 0 ? Math.min(x + hueco, borde - w - 8) : Math.max(x - hueco - w, 8);
    // Con la cabeza de Barbabola se mueve un poco todo el rato: solo la sigue si se aparta de verdad, y hasta que se para. Recolocarlo en cada fotograma baja los fps en Firefox
    const py = Math.min(Math.max(y - h * 0.62, 70), innerHeight - h - 90), p = this.puesto, lejos = p && !b.style.visibility ? Math.hypot(px - p.x, py - p.y) : Infinity;
    if (lejos > 9) this.sigue = true; else if (lejos < 0.6) this.sigue = false;
    if (this.sigue) { this.puesto = { x: px, y: py }; b.style.transform = `translate(${px}px,${py}px)`; }
    if (b.style.visibility) { b.style.visibility = ''; reinicia(b, 'dice'); }
  },

  // ---------- Quien te chiva dónde está ----------
  // foto: su imagen (un <img>). historia: lo que ha dicho antes, true si era verdad
  gancho({ foto, nombre, texto, historia }, soloTexto = false) {
    const g = $('gancho');
    if (soloTexto) { g.querySelector('p').textContent = texto; cenir(g.querySelector('p')); return; }
    g.classList.remove('verdad', 'mentira', 'fuera');
    g.querySelector('img').replaceWith(foto);
    g.querySelector('small').replaceChildren(nombre, ...historia.map(bien => nuevo('i', { className: bien ? 'bien' : 'mal', title: bien ? 'Acertó' : 'Falló' })));
    g.querySelector('p').textContent = texto;
    g.hidden = false;
    g.classList.remove('entra');
    cenir(g.querySelector('p'));
    reinicia(g, 'entra');
  },
  veredicto(bien, texto) {
    const g = $('gancho');
    if (g.hidden) return;
    g.querySelector('small').append(nuevo('i', { className: (bien ? 'bien' : 'mal') + ' nueva' }));
    g.querySelector('p').textContent = texto;
    cenir(g.querySelector('p'));
    g.classList.add(bien ? 'verdad' : 'mentira');
  },
  fueraGancho(ya = false) {
    const g = $('gancho');
    if (g.hidden) return;
    g.classList.remove('entra');
    if (ya) { g.hidden = true; return; }
    g.onanimationend = e => { if (e.target === g && g.classList.contains('fuera')) g.hidden = true; };
    g.classList.add('fuera');
  },

  // ---------- Repetición ----------
  // El catalejo y el loro los dibuja catalejo.js; aquí van las letras. loro: 'mira', con los textos arriba, o 'cuenta', con los textos en su bocadillo. null: se acabó
  repitiendo: false,
  repetir(loro) {
    this.repitiendo = !!loro;
    document.body.classList.toggle('repite', !!loro);
    document.body.classList.toggle('habla-loro', loro === 'cuenta');
    this.chivar('');
    this.marcas([]);
  },
  // Lo que te dice el loro. Sin texto, se quita
  chivar(...textos) {
    const l = $('loro');
    l.style.animationDelay = l.hidden ? '.3s' : '0s';      // la primera vez, cuando ya se ha asomado
    l.hidden = !textos[0];
    if (l.hidden) return;
    l.replaceChildren(...textos.map(t => { const p = document.createElement('p'); escribe(p, t); return p; }));
    reinicia(l, 'dice');
  },
  // Círculos de rotulador que siguen a un punto de la sala: [{ punto(), radio (metros), clase, dibuja, letra }]
  marcas(lista) {
    this.marcadas = lista.map(m => {
      const g = document.createElementNS('http://www.w3.org/2000/svg', 'g'), p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
      p.setAttribute('d', TRAZO); p.setAttribute('pathLength', '1');
      g.setAttribute('class', `${m.clase}${m.dibuja ? ' dibuja' : ''}`);
      g.setAttribute('visibility', 'hidden');        // hasta que esté en su sitio, en el fotograma siguiente: si no, se vería un instante en la esquina
      g.append(p);
      let t = null;
      if (m.letra) { t = document.createElementNS('http://www.w3.org/2000/svg', 'text'); t.textContent = m.letra; t.setAttribute('dy', '1.15em'); g.append(t); }
      return { ...m, g, p, t };
    });
    $('rotulador').replaceChildren(...this.marcadas.map(m => m.g));
  },
  marcadas: [],
  // proyecta(punto): { x, y, metro (píxeles que mide ahí un metro) }. trazo: lo gorda que es la raya, en píxeles
  situarMarcas(proyecta, trazo) {
    for (const m of this.marcadas) {
      const { x, y, metro } = proyecta(m.punto()), r = m.radio * metro;
      m.p.setAttribute('transform', `translate(${x} ${y}) scale(${r})`);
      m.p.setAttribute('stroke-width', trazo / r);
      if (m.t) { m.t.setAttribute('x', x); m.t.setAttribute('y', y + r); }
      if (!m.puesta) { m.puesta = true; m.g.removeAttribute('visibility'); }
    }
  },

  // ---------- La cuenta ----------
  // logros: { titulo, claves, modo, perdidos }, o null
  cuenta({ titulo, lista, logros, que, total, nota, sello }) {
    const d = new Date(), dos = n => String(n).padStart(2, '0');
    $('cuenta-fecha').textContent = `${dos(d.getDate())}-${dos(d.getMonth() + 1)}-${d.getFullYear()}   ${dos(d.getHours())}:${dos(d.getMinutes())}`;
    $('cuenta-titulo').textContent = titulo;
    $('cuenta-lista').replaceChildren(...lista.flatMap(([a, b]) => [nuevo('dt', { textContent: a }), nuevo('dd', { textContent: b })]));
    $('cuenta-logros').hidden = !logros;
    if (logros) {
      $('cuenta-logros').className = logros.perdidos ? 'perdidos' : '';
      $('cuenta-logros').replaceChildren(nuevo('span', { textContent: logros.titulo }), nuevo('span', { className: 'chapas' }, ...logros.claves.map(k => chapa(k, logros.modo))));
      $('cuenta-logros').style.setProperty('--n', logros.claves.length);
    }
    $('cuenta-que').textContent = que;
    $('cuenta-total').textContent = total;
    escribe($('cuenta-nota'), nota);
    $('cuenta-sello').hidden = !sello;
    if (sello) $('cuenta-sello').textContent = sello;
    $('cuenta').hidden = false;
    reinicia($('cuenta'), 'sale');
  },
  sinCuenta() { $('cuenta').hidden = true; },

  // Hasta cinco naipes en abanico
  naipes(cuantos) {
    const c = $('comodines'), n = Math.min(cuantos, 5);
    c.setAttribute('aria-label', cuantos === 1 ? '1 comodín' : `${cuantos} comodines`);
    c.style.setProperty('--n', n);
    c.replaceChildren(...Array.from({ length: n }, (_, i) => {
      const x = document.createElement('i');
      x.style.setProperty('--i', i);
      if (cuantos > this.comodines && i === n - 1) x.className = 'nuevo';
      return x;
    }));
    this.comodines = cuantos;
  },

  // Naipe grande en el centro: 'gana' o 'gasta'
  carta(que) { $('carta').classList.remove('gana', 'gasta'); reinicia($('carta'), que); },

  // Un punto por cruce
  cruces(total) { $('cruces').replaceChildren(...Array.from({ length: total }, () => document.createElement('li'))); },
  cruce(i) { [...$('cruces').children].forEach((li, k) => { li.className = k < i ? 'ya' : k === i ? 'ahora' : ''; }); },

  // Barras de volumen, de 0 a 1: la general y la de cada canal, en el desplegable de arriba y en la pausa
  barras: document.querySelectorAll('input[data-canal]'),
  volumen(canal, v) {
    for (const b of this.barras) if (b.dataset.canal === canal) { b.value = v * 100; b.style.setProperty('--v', v); }
  },
  // Pantalla completa. En los iPhone no se puede, y el botón no sale
  entera: $('entera'),
  completa() { (document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen({ navigationUI: 'hide' })).catch(() => { /* el navegador no quiere */ }); },
  verCompleta() {
    const si = !!document.fullscreenElement, dice = si ? 'Salir de pantalla completa' : 'Pantalla completa';
    this.entera.hidden = !document.fullscreenEnabled;
    this.entera.classList.toggle('puesta', si);
    this.entera.title = dice;
    this.entera.setAttribute('aria-label', dice);
  },
  // Abre o cierra el desplegable con todas las barras y la dificultad
  mezclador(si = $('mezclador').hidden) {
    if (!si && !$('mezclador').hidden) this.modo(this.modoPuesto);
    $('mezclador').hidden = !si;
    $('mezcla').setAttribute('aria-expanded', String(si));
  },

  // ---------- Dificultad ----------
  // Pone los modos ({ clave: { nombre, detalle } }) en el desplegable del volumen y en la pausa, y las cartas de la primera vez.
  // elegir(clave): lo han cambiado. mirar(clave): han señalado una carta, pero aún no han dicho que sí
  montarModos(modos, elegir, mirar) {
    for (const g of document.querySelectorAll('.modos')) {
      const cartas = g.classList.contains('cartas');
      g.append(...Object.entries(modos).map(([clave, { nombre, detalle }], i) => {
        const r = nuevo('input', { type: 'radio', name: g.id, value: clave }), l = nuevo('label', {}, r, ...(cartas ? [nuevo('i'), nuevo('b', { textContent: nombre }), nuevo('span', { textContent: detalle })] : [nombre]));
        l.style.setProperty('--n', i + 1);
        r.onchange = () => (cartas ? mirar : elegir)(clave);
        if (!cartas) l.onpointerup = () => setTimeout(() => r.blur());      // para que Intro vuelva a servir para el botón de la partida
        return l;
      }));
    }
  },
  // pregunta: hay una partida a medias, así que solo se señala y se ofrece el botón que lo cambia de verdad; al cerrar sin pulsarlo, se queda el que había
  modo(clave, pregunta = '') {
    if (!pregunta) this.modoPuesto = clave;
    for (const r of document.querySelectorAll('.modos input')) r.checked = r.value === clave;
    for (const b of document.querySelectorAll('.cambiar')) { b.hidden = !pregunta; escribe(b, pregunta); b.onclick = () => this.alCambiarModo(clave); }
  },
  get cartaElegida() { return document.querySelector('.cartas input:checked').value; },

  // Visor de fotogramas por segundo; se recuerda si está oculto
  conFps: true,
  fps(n) { $('fps').textContent = `${n} fps`; },
  verFps(si) {
    this.conFps = si;
    $('fps').hidden = !si;
    $('ver-fps').textContent = si ? 'Ocultar los fps' : 'Mostrar los fps';
    try { localStorage.setItem('trile.fps', si ? '1' : '0'); } catch { /* sin almacenamiento */ }
  },

  // Los botones que abren el panel de pruebas, en el menú y en la pausa
  conPruebas(si) { $('pruebas').hidden = $('ver-pruebas').hidden = !si; },

  // Abre un diálogo y espera a que se cierre
  dialogo(id) {
    const d = $(id);
    if (!d.open) d.showModal();
    d.scrollTop = 0;                               // al abrirse baja hasta el botón
    return new Promise(ok => d.addEventListener('close', ok, { once: true }));
  },
  hayDialogo() { return !!document.querySelector('dialog[open]'); },
};

// Un círculo hecho a mano, de radio 1: se pasa un poco al cerrarlo
const TRAZO = Array.from({ length: 49 }, (_, i) => {
  const a = -1.9 + i / 48 * 7.0, r = 1 + 0.07 * Math.sin(a * 1.7 + 1) - 0.05 * Math.sin(a * 2.9) + 0.10 * (i / 48) ** 3;
  return `${i ? 'L' : 'M'}${(r * Math.cos(a)).toFixed(3)} ${(r * Math.sin(a) * 0.94).toFixed(3)}`;
}).join('');

addEventListener('pointerdown', e => { if (!e.target.closest?.('#iconos .volumen')) ui.mezclador(false); });
$('monedas').addEventListener('pointerenter', e => { ui.encima = e.pointerType === 'mouse'; });
$('monedas').addEventListener('pointerleave', () => { ui.encima = false; });
addEventListener('fullscreenchange', () => ui.verCompleta());
ui.verCompleta();
try { ui.verFps(localStorage.getItem('trile.fps') !== '0'); } catch { ui.verFps(true); }
