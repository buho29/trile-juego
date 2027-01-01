// Pone el juego en marcha: lo dibuja todo una vez, enseña el menú y empieza a contar fotogramas.
import { preparando as avanza } from './carga.js';
import { vida, efectos, escena, camara, catalejo, copas, renderer, trile, control, fichas, corrillo, bar, loro } from './mundo.js';
import { pintar, mesa } from './estado.js';
import { menu } from './partida.js';
import { aviso, vineta, fotograma, deCero, siToca } from './fotograma.js';
import './menus.js';
import './pruebas.js';

pintar();
vida.estado = 'menu';
await efectos.primerDibujo(escena, camara, [aviso, vineta, catalejo], u => avanza(u, u > 0.5 ? 'Escondiendo la bola…' : undefined));
await catalejo.preparar();
fotograma(performance.now());                 // con la barra aún puesta: el menú sale con todo dibujado
deCero();
menu();
// En Firefox, la sala se queda quieta hasta tener preparados los efectos y las copas. El menú se puede usar; si pulsas «Jugar» antes, espera (empezar)
if (!efectos.enParalelo) {
  for (let i = 0, t = performance.now(); i < 9; i++) fotograma(t + 50 * i);       // que se quede quieto ya en su postura
  mesa.preparando = efectos.calentarPorPartes(escena, camara, copas.muestras()).catch(e => console.warn('Sin preparar los efectos', e));
  await mesa.preparando;
  mesa.preparando = null;
  deCero();                                   // esta espera no cuenta para los fps
}
renderer.setAnimationLoop(siToca);
window.trile = trile;     // para probar cosas desde la consola del navegador
window.vista = { escena, camara, renderer, control, efectos, copas, fichas, vida, corrillo, puerto: bar.puerto, loro };
