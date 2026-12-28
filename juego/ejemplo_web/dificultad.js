// Los tres modos de dificultad. En ajustes.js, un número vale para los tres; con tres números, [fácil, medio, difícil], cada modo lleva el suyo.
// AJUSTES, SORPRESAS y GANCHO son siempre los del modo puesto: al cambiar de modo cambian también para quien los importa de aquí.
import * as TABLA from './ajustes.js';

// detalle: lo que pone en su carta la primera vez que se juega. cara: la que pone Remy al señalarla (mira CARAS, en vida.js)
export const MODOS = {
  facil: { nombre: 'Fácil', detalle: 'Mezcla despacio y a veces se le nota.', cara: 'contento' },
  medio: { nombre: 'Medio', detalle: 'Va más rápido y disimula mejor.', cara: 'pillo' },
  dificil: { nombre: 'Difícil', detalle: 'Va muy rápido y casi nunca se delata.', cara: 'enfadado' },
};
export const CLAVES = Object.keys(MODOS);

const columna = (tabla, i) => Object.fromEntries(Object.entries(tabla).map(([k, v]) => [k, Array.isArray(v) ? v[i] : typeof v === 'object' ? columna(v, i) : v]));
export const POR_MODO = Object.fromEntries(CLAVES.map((clave, i) => [clave, { ajustes: columna(TABLA.AJUSTES, i), sorpresas: columna(TABLA.SORPRESAS, i), gancho: columna(TABLA.GANCHO, i) }]));

export let modo, AJUSTES, SORPRESAS, GANCHO;
export function ponerModo(clave) {
  modo = clave;
  ({ ajustes: AJUSTES, sorpresas: SORPRESAS, gancho: GANCHO } = POR_MODO[clave]);
}
ponerModo('medio');

export const masFacil = (a, b) => CLAVES.indexOf(a) < CLAVES.indexOf(b) ? a : b;
