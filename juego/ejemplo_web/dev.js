// Panel de pruebas: cambia los números de ajustes.js en marcha y enseña cualquier nivel sin tener que llegar a él.
// Los cambios duran hasta cerrar la pestaña; para dejarlos fijos hay que copiarlos a ajustes.js.
import { AJUSTES } from './ajustes.js';
import { EFECTOS } from './efectos.js';

// clave, nombre, mínimo, máximo, paso y lo que se escribe al lado en ajustes.js
const GRUPOS = {
  'Velocidad': [
    ['velocidad', 'En el nivel 1', 1, 12, 0.25, 'velocidad de la mezcla en el nivel 1'],
    ['porNivel', 'Sube por nivel', 0, 2, 0.05, 'lo que sube en cada nivel'],
    ['maxima', 'Tope', 1, 30, 0.5, 'tope de velocidad para todos los niveles']],
  'Cambios de vasos': [
    ['cambios', 'En el nivel 1', 2, 15, 1, 'cambios de vasos en el nivel 1'],
    ['cambiosPorNivel', 'Suben por nivel', 0, 2, 0.25, 'los que se suman en cada nivel (0.5: uno cada dos niveles)'],
    ['conBola', 'Mueven la bola', 0, 1, 0.05, 'más de esta parte de los cambios mueven la bola']],
  'Engaños': [
    ['trampa', 'Roba la bola', 0, 1, 0.05, 'probabilidad de robar la bola en cada ronda (en la primera, nunca)'],
    ['maximaRobo', 'Tope del robo', 1, 30, 0.5, 'tope de velocidad del gesto de robar; el de fingir lleva el mismo, para que el ritmo no lo delate'],
    ['farol', 'Finge cada mano', 0, 1, 0.05, 'probabilidad de doblar los dedos sin tener nada, cada mano por su cuenta']],
  'Copas': [
    ['copaRacha', 'Tras ganar', 0, 10, 1, 'rondas ganadas seguidas para que Remy empiece a invitarte a copas'],
    ['copa', 'Te invita', 0, 1, 0.05, 'probabilidad de que te invite en cada ronda, mientras sigas ganando (0: nunca; solo se ve desde el panel)'],
    ['fuerzaCopa', 'Primera copa', 0, 1, 0.05, 'cuánto te nubla la vista la primera copa (0 a 1)'],
    ['subeCopa', 'Cada copa más', 0, 0.5, 0.05, 'lo que pega de más cada copa que ya lleves en esa racha']],
};
const CAMPOS = Object.values(GRUPOS).flat(), NIVELES = 20;
const segundos = (cambios, v) => 0.6 + 4.35 * cambios / v;       // medido: del primer cambio a la pregunta
const FABRICA = { ...AJUSTES };
const escribe = (n, partes) => partes ? `${Math.round(n * 100)} %` : String(n).replace('.', ',');

const archivo = () => `// Los números que se pueden tocar. El panel de pruebas (tecla D) los cambia en marcha y copia este archivo entero con los nuevos.
export const DEV = true;     // panel de pruebas; ponlo en false antes de publicar el juego

export const AJUSTES = {
${CAMPOS.map(([k, , , , , nota]) => `  ${k}: ${AJUSTES[k]},`.padEnd(29) + '// ' + nota).join('\n')}
};
`;

const ESTILO = `
#dev{position:fixed;z-index:3;right:var(--margen);top:calc(var(--margen) * .8 + 84px);width:310px;max-height:calc(100vh - var(--margen) * .8 - 96px);overflow:auto;scrollbar-width:thin;scrollbar-color:#3d5a5e transparent;
  padding:9px 16px 11px;border-radius:14px;background:#12262af2;box-shadow:0 18px 44px #000a;font-size:16px}
#dev header{display:flex;justify-content:space-between;align-items:center}
#dev h2{margin:0;font-size:21px}#dev h3{margin:9px 0 0;font-size:16px;color:#ffd98a}
#dev .suelto{border:0;background:none;padding:4px 8px;font-size:16px;color:var(--humo)}#dev .suelto:hover{color:var(--marfil)}#dev .tutorial{margin-left:auto}#dev .cerrar{margin-right:-8px}
#dev label{display:grid;grid-template-columns:1fr 100px 42px;gap:8px;align-items:center;min-height:25px;line-height:1.1}
#dev input{width:100%;height:25px}
#dev output{text-align:right;font-weight:700;font-variant-numeric:tabular-nums}
#dev p{margin:2px 0 8px;color:var(--humo);line-height:1.35}#dev p b{color:var(--marfil)}
#dev .fila{display:flex;gap:10px}
#dev .fila button{flex:1;border:0;border-radius:9px;padding:8px;font-weight:700;background:#24454b;color:var(--marfil)}#dev .fila button:hover{background:#2f5960}
#dev .fila .ver{background:var(--laton);color:#20170a}#dev .fila .ver:hover{background:#e6b75f}
#dev section{margin-top:8px}#dev section>.fila{margin-top:8px}#dev h3:first-child{margin-top:0}#dev section>.fila:first-child{margin-top:0}
#dev .fichas{border-bottom:1px solid #2f5960;gap:0;margin-top:9px}
#dev .fichas button{background:none;border-radius:0;padding:6px;color:var(--humo);border-bottom:3px solid transparent}#dev .fichas button:hover{background:none;color:var(--marfil)}
#dev .fichas [aria-selected=true]{color:var(--marfil);border-color:var(--laton)}
#dev .efecto{border:0;background:none;padding:0;text-align:left;font-size:16px}#dev .efecto.puesto{color:#ffd98a;font-weight:700}
#dev .nota{min-height:2.7em;margin:8px 0 0}`;

// juego: { efectos, efecto(clave, fuerza), velocidad(nivel), cambios(nivel), robo(nivel), ver(nivel), parar(), jugar(nivel), invitar(nivel), tutorial(), nivel(n) }
export class Dev {
  constructor(juego) {
    this.juego = juego;
    this.nivel = 1;
    this.viendo = false;
    const g = this.lee();
    for (const [k] of CAMPOS) if (Number.isFinite(g[k])) AJUSTES[k] = g[k];
    document.head.append(Object.assign(document.createElement('style'), { textContent: ESTILO }));
    const p = this.panel = Object.assign(document.createElement('aside'), { id: 'dev', hidden: !g.abierto });
    p.setAttribute('aria-label', 'Panel de pruebas');
    p.innerHTML = `<header><h2>Pruebas</h2><button class="suelto tutorial">Tutorial</button><button class="suelto cerrar">Cerrar (D)</button></header>
      <div class="nivel-dev"></div><p></p>
      <div class="fila"><button class="ver"></button><button class="jugar">Jugar este nivel</button></div>
      <div class="fila fichas" role="tablist"><button role="tab" data-ficha="dificultad">Dificultad</button><button role="tab" data-ficha="efectos">Efectos</button></div>
      <section class="dificultad">${Object.keys(GRUPOS).map(t => `<h3>${t}</h3><div></div>`).join('')}
        <div class="fila"><button class="copiar">Copiar valores</button><button class="restaurar">Restaurar</button></div></section>
      <section class="efectos"><div class="fila"><button class="invita">Que Remy invite a una copa</button></div><p class="nota"></p><div class="fila"><button class="quitar">Quitar todos</button></div></section>`;
    document.body.append(p);
    const $ = s => p.querySelector(s);
    this.barras = {};
    $('.nivel-dev').append(this.barra('Nivel', 1, NIVELES, 1, false, () => this.nivel, n => { this.nivel = n; if (this.viendo) juego.nivel(n); }));
    const huecos = p.querySelectorAll('.dificultad h3 + div');
    Object.values(GRUPOS).forEach((campos, i) => huecos[i].append(...campos.map(([k, nombre, min, max, paso]) =>
      this.barra(nombre, min, max, paso, max <= 1, () => AJUSTES[k], n => { AJUSTES[k] = n; }))));
    this.montarEfectos(g.efectos ?? {});
    this.ficha = g.ficha === 'efectos' ? 'efectos' : 'dificultad';
    for (const b of p.querySelectorAll('[data-ficha]')) b.onclick = () => { this.ficha = b.dataset.ficha; this.pinta(); this.guarda(); };
    $('.cerrar').onclick = () => this.abrir(false);
    $('.ver').onclick = () => { if (this.viendo) this.juego.parar(); else this.juego.ver(this.nivel); };
    $('.invita').onclick = () => juego.invitar(this.nivel);
    $('.tutorial').onclick = () => juego.tutorial();
    $('.jugar').onclick = () => juego.jugar(this.nivel);
    $('.restaurar').onclick = () => { Object.assign(AJUSTES, FABRICA); this.pinta(); this.guarda(); };
    $('.copiar').onclick = async e => {
      const b = e.currentTarget;
      b.textContent = await this.copia(archivo()) ? 'Copiados' : 'No se ha podido';
      setTimeout(() => { b.textContent = 'Copiar valores'; }, 1600);
    };
    this.pinta();
  }

  get cambiado() { return CAMPOS.some(([k]) => AJUSTES[k] !== FABRICA[k]); }
  lee() { try { return JSON.parse(sessionStorage.getItem('trile.pruebas')) ?? {}; } catch { return {}; } }
  guarda() {                               // solo lo que se ha tocado: lo demás sigue siempre a ajustes.js
    const tocado = Object.fromEntries(CAMPOS.map(([k]) => [k, AJUSTES[k]]).filter(([k, n]) => n !== FABRICA[k]));
    try { sessionStorage.setItem('trile.pruebas', JSON.stringify({ ...tocado, efectos: this.juego.efectos.fuerza, ficha: this.ficha, abierto: !this.panel.hidden })); } catch { /* sin almacenamiento */ }
  }

  // Una barra por efecto. Pulsar el nombre lo pone al 70 % o lo quita
  montarEfectos(guardados) {
    const { fuerza } = this.juego.efectos, seccion = this.panel.querySelector('.efectos'), nota = seccion.querySelector('.nota');
    const PISTA = 'Mueve una barra, o pulsa el nombre para ponerlo o quitarlo. Se pueden mezclar. Desaparecen mientras eliges vaso.';
    let grupo = '';
    nota.textContent = PISTA;
    for (const [k, e] of Object.entries(EFECTOS)) {
      const pon = f => { this.juego.efecto(k, f); nota.textContent = e.nota; };
      if (guardados[k] > 0 && guardados[k] <= 1) this.juego.efectos.poner(k, guardados[k]);
      if (e.grupo !== grupo) nota.before(Object.assign(document.createElement('h3'), { textContent: grupo = e.grupo }));
      const fila = this.barra(e.nombre, 0, 1, 0.05, true, () => fuerza[k], pon), b = Object.assign(document.createElement('button'), { className: 'efecto', textContent: e.nombre, title: e.nota });
      b.onclick = ev => { ev.preventDefault(); pon(fuerza[k] ? 0 : 0.7); this.pinta(); this.guarda(); };
      fila.querySelector('input').setAttribute('aria-label', e.nombre);
      fila.firstChild.replaceWith(b);
      const antes = this.barras[e.nombre + 0 + 1];
      this.barras[e.nombre + 0 + 1] = () => { antes(); b.classList.toggle('puesto', fuerza[k] > 0); };
      nota.before(fila);
    }
    seccion.querySelector('.quitar').onclick = () => { for (const k in fuerza) this.juego.efecto(k, 0); nota.textContent = PISTA; this.pinta(); this.guarda(); };
  }

  abrir(si = this.panel.hidden) { this.panel.hidden = !si; this.guarda(); }
  mirando(si) { this.viendo = si; this.pinta(); }

  barra(nombre, min, max, paso, partes, lee, pon) {
    const l = document.createElement('label'), b = Object.assign(document.createElement('input'), { type: 'range', min, max, step: paso }), o = document.createElement('output');
    l.append(nombre, b, o);
    b.oninput = () => { pon(Number(b.value)); this.pinta(); this.guarda(); };
    this.barras[nombre + min + max] = () => { b.value = lee(); b.style.setProperty('--v', (lee() - min) / (max - min)); o.textContent = escribe(lee(), partes); };
    return l;
  }

  pinta() {
    for (const k in this.barras) this.barras[k]();
    for (const b of this.panel.querySelectorAll('[data-ficha]')) b.setAttribute('aria-selected', String(b.dataset.ficha === this.ficha));
    for (const s of this.panel.querySelectorAll('section')) s.hidden = s.className !== this.ficha;
    const { velocidad, cambios } = this.juego, v = velocidad(this.nivel), c = cambios(this.nivel);
    let tope = 1;
    while (tope <= 99 && velocidad(tope) < AJUSTES.maxima) tope++;
    this.panel.querySelector('p').innerHTML = `Velocidad <b>${escribe(+v.toFixed(2))}</b>, <b>${c}</b> cambios, unos <b>${escribe(+segundos(c, v).toFixed(1))}</b> s<br>${tope > 99 ? 'Nunca llega al tope' : `Tope en el nivel ${tope}`}, el robo dura <b>${escribe(+this.juego.robo(this.nivel).toFixed(2))}</b> s`;
    this.panel.querySelector('.ver').textContent = this.viendo ? 'Parar' : 'Ver la mezcla';
  }

  async copia(texto) {
    try { await navigator.clipboard.writeText(texto); return true; } catch { /* sin permiso: a la antigua */ }
    const t = Object.assign(document.createElement('textarea'), { value: texto });
    document.body.append(t);
    t.select();
    const bien = document.execCommand('copy');
    t.remove();
    return bien;
  }
}
