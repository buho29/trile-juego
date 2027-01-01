// El tiempo del juego: se para con la pausa. Las esperas van con él, no con el reloj del navegador.

export const tiempo = { parado: false, ahora: 0 };
export const esperas = new Set();
export const espera = ms => new Promise(ok => esperas.add({ hasta: tiempo.ahora + ms / 1000, ok }));
// Espera a algo que no va con este reloj. Lo hace a base de esperas, para que cortar() también lo pare
export async function listo(promesa) {
  let ya = false;
  const fin = () => { ya = true; };
  promesa.then(fin, fin);
  while (!ya) await espera(30);
}
