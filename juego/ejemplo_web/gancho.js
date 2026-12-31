// La gente que se acerca a decirte dónde está la bola. Unos lo dicen de buena fe y otros van con Barbabola: son sus ganchos.
// Aquí se decide quién es quién, quién viene y qué dice; enseñarlo es cosa de interfaz.js, y las frases están en frases.js.
import { GANCHO } from './dificultad.js';
import { GENTE } from './frases.js';

const { random, floor } = Math;
const uno = lista => lista[floor(random() * lista.length)];
const barajar = lista => lista.map(x => [random(), x]).sort((a, b) => a[0] - b[0]).map(([, x]) => x);

export class Corrillo {
  constructor() { this.nueva(); }

  // Otra partida, otra gente: vienen tres, y uno o dos van con Barbabola
  nueva() {
    const malos = random() < 0.5 ? 1 : 2;
    this.gente = barajar(barajar(Object.keys(GENTE)).slice(0, 3).map((clave, i) => ({ clave, compinche: i < malos, dichos: [] })));
    this.ultimo = null;
  }

  // Para guardar la partida, y para seguirla
  get apuntes() { return { gente: this.gente, ultimo: this.gente.indexOf(this.ultimo) }; }
  retomar({ gente, ultimo }) { this.gente = gente; this.ultimo = gente[ultimo] ?? null; }

  viene(nivel) { return nivel >= GANCHO.desde && random() < GANCHO.sale; }

  // Quién viene y qué dice: el sitio de un vaso, o 'mano' si dice que la tiene Barbabola.
  // vaso: donde está la bola, o donde estaría si no la hubiera robado; robada; parte: qué parte de lo que podías jugarte te juegas (0 a 1)
  chivar({ vaso, robada, parte }) {
    const otros = this.gente.filter(g => g !== this.ultimo), menos = Math.min(...otros.map(g => g.dichos.length));
    const quien = this.ultimo = uno(otros.filter(g => g.dichos.length === menos || random() < 0.4));
    const otro = () => uno(['A', 'B', 'C'].filter(s => s !== vaso));
    let dice, miente = false;
    if (quien.compinche) {
      miente = random() < GANCHO.miente + (1 - GANCHO.miente) * parte;                  // cuanto más te juegas, más miente
      dice = robada || !miente ? vaso : random() < 0.3 ? 'mano' : otro();               // si la tiene Barbabola, nunca lo descubre
    } else if (random() >= GANCHO.acierta) dice = otro();
    else dice = robada && random() < 0.5 ? 'mano' : vaso;                                // sigue bien el vaso, pero el robo no siempre lo ve
    return { quien, dice, miente: quien.compinche && (miente || robada), verdad: dice === 'mano' ? robada : !robada && dice === vaso };
  }

  // Lo que dice, según cómo se vean los vasos desde donde estás: lado es 0 (izquierda), 1 (centro) o 2 (derecha)
  texto({ quien, dice, cual }, lado) {
    const g = GENTE[quien.clave], lista = dice === 'mano' ? g.mano : lado === 1 ? g.centro : g.vaso;
    return lista[cual % lista.length].replaceAll('{donde}', lado ? 'derecha' : 'izquierda');
  }

  nombre(quien) { return GENTE[quien.clave].nombre; }
  // Los que iban con Barbabola, para la cuenta
  get compinches() { return this.gente.filter(g => g.compinche).map(g => this.nombre(g)); }
}
