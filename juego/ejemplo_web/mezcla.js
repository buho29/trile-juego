// Decide cada mezcla antes de empezarla: qué vasos cambian, cuándo roba Remy o finge y cuándo se nota la sorpresa. Solo números; de moverlo se encarga main.js.
import { AJUSTES, SORPRESAS } from './ajustes.js';
import { LADOS } from './trampa.js';

const CRUCES = ['AB', 'BA', 'BC', 'CB', 'AC', 'CA'];
const cual = cuantos => Math.floor(Math.random() * cuantos), azar = lista => lista[cual(lista.length)];

// Puede robar la bola con una mano. La otra (o las dos, si no roba) dobla los dedos muchas veces sin tener nada
function inventar(cambios, sitio, roba, puede) {
  let ladron = roba ? azar(LADOS) : null, robo = -1;
  const robaEn = cual(cambios - 1);             // deja un cruce de margen: la izquierda no puede robar desde A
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

// pasos: un cambio de vasos cada uno, { de, a, trucos, tapa }. tapa: si la sorpresa se puede notar en ese cambio; antes: si ya se nota al empezar.
// La sorpresa nunca tapa el cambio en el que Remy roba. Y no lo delata: cuando no roba, pasa lo mismo
export function planear({ cambios, sitio, roba, puede, sorpresa }) {
  const aliento = sorpresa === 'vaho' ? Math.min(2 + cual(Math.max(cambios - 4, 1)), cambios - 1) : Infinity;    // cuándo te empaña las gafas: si roba, ya lo ha hecho
  if (aliento < 2) roba = false;
  let plan;
  do plan = inventar(cambios, sitio, roba, puede); while (sorpresa && roba && (plan.robo < 0 || plan.robo > aliento - 2));
  const hueco = plan.robo < 0 ? Math.max(inventar(cambios, sitio, true, puede).robo, 0) : plan.robo;      // el cambio en el que los mirones se apartan
  const tapa = { vaho: i => i >= aliento, mirones: i => i < hueco || i > hueco && cambios - hueco > 2 }[sorpresa] ?? (() => false);
  plan.pasos.forEach((p, i) => { p.tapa = tapa(i); });
  plan.antes = sorpresa === 'mirones' && hueco > 0;
  return plan;
}

// Qué sorpresa toca en un nivel, o ninguna
export function queSorpresa(nivel) {
  const pueden = Object.entries(SORPRESAS).filter(([, s]) => nivel >= s.desde && s.sale > 0);
  let x = Math.random() * Math.max(pueden.reduce((suma, [, s]) => suma + s.sale, 0), 1);
  return pueden.find(([, s]) => (x -= s.sale) < 0)?.[0] ?? null;
}

// Cuánto estorba una sorpresa en un nivel
export const cuantoEstorba = ({ desde, fuerza, sube }, nivel) => Math.min(fuerza + Math.max(nivel - desde, 0) * sube, 1);
