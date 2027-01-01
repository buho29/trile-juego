// Decide cada mezcla antes de empezarla: qué vasos cambian, cuándo roba Barbabola o finge y cuándo se nota la sorpresa. Solo números; de moverlo se encarga ronda.js.
import { AJUSTES, SORPRESAS } from './dificultad.js';
import { LADOS } from './trampa.js';

const CRUCES = ['AB', 'BA', 'BC', 'CB', 'AC', 'CA'];
const cual = cuantos => Math.floor(Math.random() * cuantos);
export const azar = lista => lista[cual(lista.length)];

// Lo difícil que es cada nivel: los números están en ajustes.js
export const velocidad = n => Math.min(AJUSTES.velocidad + (n - 1) * AJUSTES.porNivel, AJUSTES.maxima);
export const cambiosDe = n => Math.round(AJUSTES.cambios + (n - 1) * AJUSTES.cambiosPorNivel);

// Puede robar la bola con una mano, desde el cruce primero. La otra (o las dos, si no roba) dobla los dedos muchas veces sin tener nada
function inventar(cambios, sitio, roba, puede, primero) {
  let ladron = roba ? azar(LADOS) : null, robo = -1;
  const robaEn = primero + cual(cambios - 1 - primero);      // deja un cruce de margen: la izquierda no puede robar desde A
  const farolEn = Object.fromEntries(LADOS.map(l => [l, l !== ladron && Math.random() < AJUSTES.farol ? cual(cambios) : -1]));
  let va = sitio;                               // dónde está la bola, o dónde estaría si la ha robado
  let vacios = Math.max(Math.ceil(cambios * (1 - AJUSTES.conBola) - 1e-9) - 1, 0);     // cuántos cruces pueden ir sin ella
  const pasos = [];
  for (let i = 0; i < cambios; i++) {
    const trucos = {};
    for (const l of LADOS) if (i === farolEn[l]) trucos[l] = 'farol';
    let cruces = CRUCES.filter(c => c.includes(va));
    if (ladron && i >= robaEn) {
      const sirven = cruces.filter(([de, a]) => puede(va, de, a).includes(ladron));
      if (sirven.length) { trucos[ladron] = 'roba'; ladron = null; robo = i; cruces = sirven; }
    } else if (vacios && Math.random() < 1 - AJUSTES.conBola) { vacios--; cruces = CRUCES.filter(c => !c.includes(va)); }
    const [de, a] = azar(cruces);
    va = va === de ? a : va === a ? de : va;
    pasos.push({ de, a, trucos });
  }
  return { pasos, robo };
}

// Devuelve un cambio de vasos detrás de otro: { de, a, trucos, tapa }. tapa: si la sorpresa se puede notar en ese cambio.
// La sorpresa nunca tapa el cambio en el que Barbabola roba. Y no lo delata: cuando no roba, hay otro en el que pasa lo mismo
export function planear({ cambios, sitio, roba, puede, sorpresa }) {
  const vaho = sorpresa === 'vaho', primero = vaho ? Math.min(1, cambios - 2) : 0;      // las gafas siguen empañadas por lo menos en el primero
  const inventa = si => inventar(cambios, sitio, si, puede, primero), conRobo = () => { let p; do p = inventa(true); while (p.robo < 0); return p; };
  if (!sorpresa) return inventa(roba).pasos;
  const plan = roba ? conRobo() : inventa(false), hueco = roba ? plan.robo : conRobo().robo;      // el cambio en el que los mirones se apartan y las gafas se desempañan
  plan.pasos.forEach((p, i) => { p.tapa = i < hueco || i > hueco && (vaho || cambios - hueco > 2); });      // si queda poco, los mirones ya no vuelven
  return plan.pasos;
}

// Qué sorpresa toca en un nivel, o ninguna
export function queSorpresa(nivel) {
  const pueden = Object.entries(SORPRESAS).filter(([, s]) => nivel >= s.desde && s.sale > 0);
  let x = Math.random() * Math.max(pueden.reduce((suma, [, s]) => suma + s.sale, 0), 1);
  return pueden.find(([, s]) => (x -= s.sale) < 0)?.[0] ?? null;
}

// Cuánto estorba una sorpresa en un nivel
export const cuantoEstorba = ({ desde, fuerza, sube }, nivel) => Math.min(fuerza + Math.max(nivel - desde, 0) * sube, 1);

// ---------- Para repetir la jugada ----------
const tras = (x, { de, a }) => x === de ? a : x === a ? de : x;       // dónde queda un vaso después de un cambio (o dónde estaba antes: es lo mismo)
// Dónde estaba antes del cambio k algo que empezó en ese sitio
export const donde = (pasos, sitio, k) => pasos.slice(0, k).reduce(tras, sitio);
// Cuándo se te fue el vaso: el último cambio en el que el de la bola y el que elegiste se cruzaron el uno con el otro. Devuelve { paso, bola, otro },
// con el sitio de cada uno antes de ese cambio; o null, si no se cruzaron nunca
export function despiste(pasos, bola, otro) {
  for (let i = pasos.length - 1; i >= 0; i--) {
    const { de, a } = pasos[i], juntos = [de, a].includes(bola) && [de, a].includes(otro);
    bola = tras(bola, pasos[i]); otro = tras(otro, pasos[i]);
    if (juntos) return { paso: i, bola, otro };
  }
  return null;
}
