// Los diálogos, los botones y las teclas.
import { ui } from './interfaz.js';
import { enDinero } from './tema.js';
import { MODOS, modo, SORPRESAS, GANCHO, AJUSTES } from './dificultad.js';
import { CHAPAS, comoSeGana } from './logros.js';
import { tiempo } from './tiempo.js';
import { guarda } from './memoria.js';
import { sonido, vida, control, efectos } from './mundo.js';
import { mesa, pintar } from './estado.js';
import { guardarPremios } from './premios.js';
import { plante } from './apuestas.js';
import { invita, VECES } from './sorpresas.js';
import { elegirModo, cambiarModo, menu, empezar, tutorialEnPartida, estrenar, partida, otraVez, alMenu } from './partida.js';
import { parar, dibujar } from './fotograma.js';

const callar = () => { sonido.callar(!sonido.callado); ui.volumen('general', sonido.suena); };
for (const barra of ui.barras) {
  const { canal } = barra.dataset, mover = guardar => {
    sonido.empezar();
    sonido.ajustar(canal, barra.value / 100, guardar);
    ui.volumen(canal, barra.value / 100);
    if (tiempo.parado) sonido.asomar();                // en pausa, que se oiga un momento cómo queda
  };
  barra.oninput = () => mover(false);
  barra.onchange = () => { mover(true); if (canal === 'general' || canal === 'efectos') sonido.probar(); };      // la música y el ambiente ya se oyen solos
  barra.onpointerup = () => barra.blur();       // para que Intro vuelva a servir para el botón de la partida
}
ui.montarModos(MODOS, clave => { if (!tiempo.parado) { sonido.empezar(); sonido.boton(); } elegirModo(clave); }, clave => { sonido.boton(); vida.poner(MODOS[clave].cara, 6); });
ui.modo(modo);
ui.alCambiarModo = clave => { sonido.empezar(); sonido.boton(); cambiarModo(clave); };
async function pausar() {
  if (tiempo.parado || document.body.dataset.pantalla !== 'juego') return;
  parar(true);
  ui.alSalir(!mesa.suelta && !!guarda.partida);
  ui.modo(modo);
  await ui.dialogo('descanso');
  ui.modo(modo);                                // si había señalado otro sin cambiarlo
  parar(false);
}
async function reglas() {
  const p = tiempo.parado;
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
export async function vitrina(todos = false) {
  const p = tiempo.parado, va = document.body.dataset.pantalla === 'juego' ? { modo, cuentas: mesa.cuentas } : guarda.partida;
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
  const p = tiempo.parado;
  parar(true);
  await ui.dialogo('creditos');
  parar(p);
}
export const pulsar = (id, hacer) => { document.getElementById(id).onclick = () => { sonido.empezar(); sonido.boton(); hacer(); }; };
ui.alEmpezarOtra = () => { sonido.empezar(); sonido.boton(); guardarPremios(); guarda.partida = null; ui.menu(null); empezar(false); };
pulsar('jugar', () => empezar(!guarda.visto));
pulsar('ver-tutorial', () => { if (document.body.dataset.pantalla === 'juego') return tutorialEnPartida(); document.getElementById('reglas').close(); empezar(true); });
pulsar('pausa-tutorial', tutorialEnPartida);
pulsar('saltar', () => mesa.alSaltar());
pulsar('boton', () => { ui.boton.hidden = true; estrenar(mesa.nivel); partida(); });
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
pulsar('salir', () => { document.getElementById('descanso').close(); alMenu(); });
pulsar('centrar', () => control.centrar());
control.alMover = movida => { ui.centrar.hidden = !movida; };
addEventListener('keydown', e => {
  if (e.repeat || e.ctrlKey || e.altKey || e.metaKey || ui.hayDialogo()) return;
  const t = e.key.toLowerCase(), enter = (t === 'enter' || t === ' ') && document.activeElement === document.body;
  if (t >= '1' && t <= '4' && ui.monedas.length) ui.monedas[Number(t) - 1]?.click();
  else if (t >= '1' && t <= '3') mesa.elegirTecla?.(Number(t) - 1);
  else if (t === 'p' && ui.monedas.length && !ui.plantarse.hidden) ui.plantarse.click();
  else if (t === 'g' && !ui.gastar.hidden) ui.gastar.click();
  else if (t === 'n' && !ui.guardar.hidden) ui.guardar.click();
  else if (t === 't' && !ui.acusar.hidden) ui.acusar.click();
  else if (t === 'b' && !ui.beber.hidden) ui.beber.click();
  else if (t === 'n' && !ui.rechazar.hidden) ui.rechazar.click();
  else if (t === 'c' && !ui.centrar.hidden) control.centrar();
  else if (t === 'm') { sonido.empezar(); callar(); }
  else if (t === 'f') ui.verFps(!ui.conFps);
  else if (t === 'd' && mesa.dev) mesa.dev.abrir();
  else if (t === 'escape') pausar();
  else if (enter && !ui.saltar.hidden) ui.saltar.click();
  else if (enter && !ui.boton.hidden) ui.boton.click();
  else if (enter && ui.monedas.length) ui.monedas.find(b => b.classList.contains('marcada'))?.click();
  else if (enter && document.body.dataset.pantalla === 'fin' && !document.getElementById('cuenta').hidden) ui.otra.click();
  else return;
  e.preventDefault();
});
control.limpia = e => efectos.sorpresa?.abierta !== false && efectos.limpias(e) < 0.5;
document.addEventListener('visibilitychange', () => {
  if (document.hidden) { pausar(); sonido.dormir(true); }
  else if (tiempo.parado) dibujar();
  else sonido.dormir(false);
});
for (const e of ['pointerdown', 'keydown']) addEventListener(e, () => { if (!sonido.ctx) sonido.empezar(); }, { once: true });      // la música, desde el primer clic, sea donde sea
for (const c in sonido.volumen) ui.volumen(c, c === 'general' ? sonido.suena : sonido.volumen[c]);
