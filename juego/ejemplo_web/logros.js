// Los logros: cómo se llaman, qué hay que hacer y cuándo se ganan. Los números están en ajustes.js; cómo se guardan, en main.js, y cómo se ven, en interfaz.js.
// Ganarlo no basta: se guardan al irte por tu pie, como el récord. Si Remy te despluma, se pierden.
import { LOGROS, CLAVES } from './dificultad.js';

// De qué metal es la chapa en cada modo de dificultad
export const METALES = { facil: 'cobre', medio: 'plata', dificil: 'oro' };
const euros = n => `${n.toLocaleString('es-ES', { useGrouping: 'always' })}\u00a0€`;

// En el orden de los dibujos de arte/chapas.webp: de izquierda a derecha y de arriba abajo, cuatro por fila.
// r es la ronda recién decidida, con las cuentas ya echadas:
//   bien       la has ganado
//   racha, nivel, dinero, banca     cómo quedan después
//   apostado, todo                  lo que te jugabas, y si era todo lo que tenías
//   gana       los euros que ganas
//   pillado, faena                  le has acusado con razón, y si aún movía los vasos
//   tragos     lo que llevas tomado en esta racha, si lo último aún te hace efecto
//   mentira    te habían dicho mal dónde estaba
//   salvado    has perdido y no te queda nada, pero tienes un comodín
//   hondo      lo menos que has tenido en la partida
export const CHAPAS = {
  ojo: { nombre: 'Buen ojo', como: n => `Acierta ${n.seguidas} rondas seguidas`, vale: (r, n) => r.racha >= n.seguidas },
  visto: { nombre: 'Te he visto', como: () => 'Pilla a Remy haciendo trampas', vale: r => r.pillado },
  copa: { nombre: 'Invita la casa', como: () => 'Gana después de tomarte lo que te ofrece Remy', vale: r => r.bien && r.tragos > 0 },
  lio: { nombre: 'A mí no me lías', como: () => 'Acierta cuando te han dicho mal dónde está', vale: r => r.bien && r.mentira },
  masa: { nombre: 'Con las manos en la masa', como: () => 'Píllalo mientras mueve los vasos', vale: r => r.faena },
  todo: { nombre: 'Todo o nada', como: n => `Juégate todo lo que tienes, ${euros(n.todo)} o más, y gana`, vale: (r, n) => r.bien && r.todo && r.apostado >= n.todo },
  golpe: { nombre: 'Pelotazo', como: n => `Gana ${euros(n.golpe)} en una ronda`, vale: (r, n) => r.gana >= n.golpe },
  pelos: { nombre: 'Por los pelos', como: () => 'Que te salve un comodín cuando no te queda nada', vale: r => r.salvado },
  barra: { nombre: 'Barra libre', como: n => `Gana con ${n.tragos} tragos en la misma racha`, vale: (r, n) => r.bien && r.tragos >= n.tragos },
  nivel: { nombre: 'Parroquiano', como: n => `Llega al nivel ${n.nivel}`, vale: (r, n) => r.bien && r.nivel >= n.nivel },
  remonta: { nombre: 'Remontada', como: n => `Baja a ${euros(n.hondo)} o menos y llega a ${euros(n.remonta)}`, vale: (r, n) => r.hondo <= n.hondo && r.dinero >= n.remonta },
  banca: { nombre: 'Banca rota', como: () => 'Deja a Remy sin nada', vale: r => r.bien && !r.banca },
};
export const comoSeGana = clave => CHAPAS[clave].como(LOGROS);

// Si en ese modo sería nuevo, o de un metal mejor que el que ya tienes. tengo: { clave: el modo más difícil en el que lo has guardado }
export const esNuevo = (clave, modo, tengo) => CLAVES.indexOf(modo) > CLAVES.indexOf(tengo[clave]);

// Los que se ganan con esta ronda. llevas: los que ya has ganado en la partida y aún no has guardado
export const ganados = (r, { llevas, tengo, modo }) => Object.keys(CHAPAS).filter(k => !llevas.includes(k) && esNuevo(k, modo, tengo) && CHAPAS[k].vale(r, LOGROS));
