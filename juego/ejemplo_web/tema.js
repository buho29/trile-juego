// Quién reparte y con qué dinero se juega.
export const NOMBRE = 'Barbabola';

const cifra = n => n.toLocaleString('es-ES', { useGrouping: 'always' });
// Una cantidad dentro de una frase
export const enDinero = n => `${cifra(n)}\u00a0${n === 1 ? 'doblón' : 'doblones'}`;
// Y en un marcador: solo el número, porque lleva doblones dibujados
export const enCorto = n => cifra(n);
