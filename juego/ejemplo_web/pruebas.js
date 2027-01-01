// Lo que hace el panel de pruebas (tecla D, o #dev en la dirección y el botón «Pruebas»). El panel es dev.js.
import { SITIOS } from './trile.js';
import { FPS } from './enlaces.js';
import { LADOS, ROBO } from './trampa.js';
import { ui } from './interfaz.js';
import { DEV } from './ajustes.js';
import { AJUSTES, SORPRESAS, modo } from './dificultad.js';
import { azar, planear, cambiosDe, donde, velocidad, cuantoEstorba } from './mezcla.js';
import { Dev } from './dev.js';
import { DEL_LORO } from './frases.js';
import { espera, tiempo } from './tiempo.js';
import { guarda } from './memoria.js';
import { control, efectos, escena, camara, trile, corrillo, vida, loro, aturdir } from './mundo.js';
import { mesa, pintar, aMedias, explicadas } from './estado.js';
import { lucir } from './premios.js';
import { comentar } from './habla.js';
import { minima, tope, liquidar } from './apuestas.js';
import { empanar, comoEs } from './sorpresas.js';
import { mezclar, esconder, repetir, repeticion } from './ronda.js';
import { cortar, estrenar, partida, terminar, cambiarModo, usarModo, preguntarModo, ensenarTrucos } from './partida.js';
import { dibujar } from './fotograma.js';
import { vitrina, pulsar } from './menus.js';

function entrar(n) {
  cortar();
  mesa.probando = mesa.suelta = true;
  mesa.porSeguir = null;
  mesa.quevenga = false;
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
const dev = mesa.dev = DEV && new Dev({
  velocidad, cambios: cambiosDe, minima, tope, ver,
  robo: n => ROBO / FPS / Math.min(velocidad(n), AJUSTES.maximaRobo),
  nivel(n) { mesa.nivel = n; pintar(); this.retocar(); },
  parar() { cortar(); dev.mirando(false); ui.boton.textContent = 'Jugar'; ui.boton.hidden = false; },
  jugar(n) { entrar(n); dev.mirando(false); partida(); },
  invitar(n, copa) { entrar(n); dev.mirando(false); partida([copa]); },
  sorprender(n, clave) { entrar(n); dev.mirando(false); partida([null, clave]); },
  jugada: verRepeticion,
  chivar(n) { entrar(n); dev.mirando(false); mesa.quevenga = true; partida([null, null]); },
  compinches: () => corrillo.compinches,
  // Como si lo acabaras de ganar; después sigue la partida, para ver cómo queda al plantarte
  logro(n, clave) { entrar(n); dev.mirando(false); espera(700).then(() => lucir([clave])).then(() => { pintar(); return partida(); }); },
  // Como si acabaras de quitarle lo último que le quedaba
  ganar(n) {
    entrar(n); dev.mirando(false);
    const gana = mesa.banca;
    mesa.dinero += gana; mesa.banca = 0;
    Object.assign(mesa.cuentas, { rondas: n, ganadas: n, nivel: n, golpe: gana, pico: mesa.dinero });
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
    if (document.body.dataset.pantalla === 'juego' && !mesa.suelta) {
      if (!aMedias()) return cambiarModo(clave);
      mesa.probando = mesa.suelta = true;
    }
    usarModo(clave);
    pintar();
    this.retocar();
  },
  preguntar() { entrar(1); dev.mirando(false); espera(900).then(preguntarModo).then(() => partida()); },
  repetir(clave) { explicadas.delete(clave); guarda.explicar(explicadas); },
  efectos,
  efecto(k, f) { efectos.poner(k, f); if (f) mesa.probando = true; if (!mesa.elegirTecla) aturdir(true); if (tiempo.parado) dibujar(); },
  tutorial() { entrar(1); dev.mirando(false); ensenarTrucos(); },
  tapar(tapado) { control.tapado = tapado; for (const c in tapado) document.body.style.setProperty(`--${c}`, `${tapado[c]}px`); },
});
if (dev && (dev.cambiado || efectos.hay)) mesa.probando = true;
pulsar('pruebas', () => dev.abrir());
pulsar('ver-pruebas', () => { document.getElementById('descanso').close(); dev.abrir(true); });
const conPruebas = () => ui.conPruebas(!!dev && location.hash.toLowerCase() === '#dev');
addEventListener('hashchange', conPruebas);
conPruebas();
