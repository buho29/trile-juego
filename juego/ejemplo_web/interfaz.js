// Marcador, anuncios, naipes y diálogos. Solo pinta: las reglas están en main.js.
const $ = id => document.getElementById(id);
// En los textos, *así* se resalta, {así} va encima en pequeño y # es un naipe
const trozo = t => {
  const caja = { '*': 'b', '{': 'small', '#': 'i' }[t[0]];
  return caja ? Object.assign(document.createElement(caja), { textContent: t.slice(1, -1) }) : t;
};
const escribe = (nodo, texto) => nodo.replaceChildren(...texto.split(/(\*[^*]+\*|\{[^}]+\}|#)/).filter(Boolean).map(trozo));
const reinicia = (nodo, clase) => { nodo.classList.remove(clase); void nodo.offsetWidth; nodo.classList.add(clase); };

export const ui = {
  boton: $('boton'), acusar: $('acusar'), jugar: $('jugar'), centrar: $('centrar'), saltar: $('saltar'),
  beber: $('beber'), rechazar: $('rechazar'),
  nivel: 1, comodines: 0,

  pantalla(cual) { document.body.dataset.pantalla = cual; },

  // tono: 'bien', 'mal' o nada. detalle: un texto, o varios para ponerlos en fila
  anunciar(titulo, detalle = '', tono = '') {
    const a = $('anuncio');
    a.classList.remove('bien', 'mal');
    if (tono) a.classList.add(tono);
    escribe($('texto'), titulo);
    a.classList.toggle('largo', titulo.length > 28 && !titulo.includes('{'));
    this.detallar(detalle);
    if (titulo) reinicia(a, 'entra');
  },
  detallar(detalle) {
    $('detalle').replaceChildren(...[detalle].flat().filter(Boolean).map(t => { const s = document.createElement('span'); escribe(s, t); return s; }));
  },

  marcador(nivel, record, comodines) {
    const n = $('nivel');
    if (nivel !== this.nivel) { n.classList.remove('sube', 'baja'); reinicia(n, nivel > this.nivel ? 'sube' : 'baja'); }
    n.textContent = this.nivel = nivel;
    $('record').textContent = record;
    this.naipes(comodines);
  },

  // Hasta cinco naipes en abanico; sin ninguno, el hueco donde irían
  naipes(cuantos) {
    const c = $('comodines'), n = Math.min(Math.max(cuantos, 1), 5);
    c.setAttribute('aria-label', cuantos === 1 ? '1 comodín' : `${cuantos} comodines`);
    c.style.setProperty('--n', n);
    c.replaceChildren(...Array.from({ length: n }, (_, i) => {
      const x = document.createElement('i');
      x.style.setProperty('--i', i);
      if (!cuantos) x.className = 'hueco';
      else if (cuantos > this.comodines && i === n - 1) x.className = 'nuevo';
      return x;
    }));
    this.comodines = cuantos;
  },

  // Naipe grande en el centro: 'gana' o 'gasta'
  carta(que) { $('carta').classList.remove('gana', 'gasta'); reinicia($('carta'), que); },

  // Un punto por cruce
  cruces(total) { $('cruces').replaceChildren(...Array.from({ length: total }, () => document.createElement('li'))); },
  cruce(i) { [...$('cruces').children].forEach((li, k) => { li.className = k < i ? 'ya' : k === i ? 'ahora' : ''; }); },

  // Barras de volumen, de 0 a 1: la general y la de cada canal, arriba y en la pausa
  barras: document.querySelectorAll('input[data-canal]'),
  volumen(canal, v) {
    if (canal === 'general') {
      document.body.classList.toggle('callado', !v);
      $('sonido').setAttribute('aria-pressed', String(!v));
    }
    for (const b of this.barras) if (b.dataset.canal === canal) { b.value = v * 100; b.style.setProperty('--v', v); }
  },
  // Abre o cierra las barras de música, efectos y ambiente que cuelgan de la de arriba
  mezclador(si = $('mezclador').hidden) {
    $('mezclador').hidden = !si;
    $('mezcla').setAttribute('aria-expanded', String(si));
  },

  // Visor de fotogramas por segundo; se recuerda si está oculto
  conFps: true,
  fps(n) { $('fps').textContent = `${n} fps`; },
  verFps(si) {
    this.conFps = si;
    $('fps').hidden = !si;
    $('ver-fps').textContent = si ? 'Ocultar los fps' : 'Mostrar los fps';
    try { localStorage.setItem('trile.fps', si ? '1' : '0'); } catch { /* sin almacenamiento */ }
  },

  // Abre un diálogo y espera a que se cierre
  dialogo(id) {
    const d = $(id);
    if (!d.open) d.showModal();
    return new Promise(ok => d.addEventListener('close', ok, { once: true }));
  },
  hayDialogo() { return !!document.querySelector('dialog[open]'); },
};

addEventListener('pointerdown', e => { if (!e.target.closest?.('#iconos .volumen')) ui.mezclador(false); });
try { ui.verFps(localStorage.getItem('trile.fps') !== '0'); } catch { ui.verFps(true); }
