// Lo primero que corre: pide los modelos, que son lo que más pesa, y lleva la barra de carga. No importa nada, para no tener que esperar a three.js.
const $ = id => document.getElementById(id), cuerpo = document.body;

// Lo que pesan al abrirlos, en MB: la web los manda comprimidos y no dice cuánto falta. Solo son para la barra; si cambian un poco, no pasa nada
const PESOS = { 'pirata.glb': 17.2, 'puerto.glb': 7.9, 'loro.glb': 4.6, 'puerto.jpg': 0.5 };
const TODO = Object.values(PESOS).reduce((a, b) => a + b);
const BAJAR = 0.8;                           // la parte de la barra que es bajar; lo demás, prepararlo para dibujar
const INTENTOS = 3;                          // por si se corta la conexión

// ---------- La barra ----------
let meta = 0, va = 0, antes = 0, roto = false;
const barra = $('cargando'), cifra = $('cargado'), frase = $('que-carga');
function pinta(t) {
  if (roto) return;
  va += (meta - va) * (1 - Math.exp(-Math.min(t - antes, 100) / 110));      // va detrás de lo que hay, sin saltos
  antes = t;
  if (meta - va < 0.002) va = meta;
  const n = Math.floor(va * 100);
  barra.style.setProperty('--va', va);
  if (cifra.textContent !== `${n} %`) { cifra.textContent = `${n} %`; barra.setAttribute('aria-valuenow', n); }
  if (cuerpo.dataset.pantalla === 'carga') requestAnimationFrame(pinta);
}
const hasta = u => { meta = Math.max(meta, Math.min(u, 1)); };      // nunca hacia atrás
const di = texto => { if (!roto) frase.textContent = texto; };

// Lo que falta después de bajar: de 0 a 1
export function preparando(u, texto) { hasta(BAJAR + (1 - BAJAR) * u); if (texto) di(texto); }

// Se acabó. Si algo falla mientras carga, se dice, en vez de quedarse esperando para siempre
function fallo(e) {
  if (roto || cuerpo.dataset.pantalla !== 'carga') return;
  console.error(e);
  const sinGrafica = /webgl/i.test(e?.message ?? '');
  di(sinGrafica ? 'Este navegador no puede dibujar en 3D (WebGL). Prueba con otro o actualízalo.' : navigator.onLine === false ? 'No hay conexión a internet.' : 'No se ha podido cargar el juego.');
  roto = true;
  cuerpo.classList.add('roto');
  $('reintentar').onclick = () => location.reload();
}
addEventListener('error', e => { if (e.target === window || e.target?.tagName === 'SCRIPT') fallo(e.error ?? new Error(e.message ?? 'Falta ' + e.target.src)); }, true);
addEventListener('unhandledrejection', e => fallo(e.reason));

// ---------- Los archivos ----------
const bajados = {};                          // MB de cada uno
const cuenta = () => { const n = Object.values(bajados).reduce((a, b) => a + b, 0); hasta(BAJAR * n / TODO); };
async function baja(nombre, url) {
  for (let i = 1; ; i++) try {
    const r = await fetch(url);
    if (!r.ok) throw new Error(`${nombre}: ${r.status}`);
    const trozos = [];
    let n = 0;
    for (const lector = r.body.getReader(); ;) {
      const { done, value } = await lector.read();
      if (done) break;
      trozos.push(value);
      n += value.length;
      bajados[nombre] = Math.max(bajados[nombre] ?? 0, Math.min(n / 1e6, PESOS[nombre]));
      cuenta();
    }
    bajados[nombre] = PESOS[nombre];
    cuenta();
    return new Blob(trozos);
  } catch (e) {
    if (i === INTENTOS) throw e;
    await new Promise(ok => setTimeout(ok, 1000 * i));
  }
}
// Dentro de pirata.html van incrustados (los pone empaquetar.js)
const donde = n => (n === 'pirata.glb' ? window.TRILE_GLB : window.TRILE_SALA?.[n]) ?? new URL('../assets/' + n, document.baseURI).href;
const pedidos = Object.fromEntries(Object.keys(PESOS).map(n => [n, baja(n, donde(n))]));
export const archivo = nombre => pedidos[nombre];

// ---------- La pantalla ----------
// Si hay una partida a medias, el menú tendrá un botón más: se guarda su sitio para que el rótulo no se mueva al acabar
try { if (localStorage.getItem('barbabola.partida')) { $('jugar').innerHTML = 'Seguir<small>Nivel 1 · 1.000 doblones</small>'; $('nueva').hidden = false; $('nueva').textContent = 'Partida nueva'; } } catch { /* sin almacenamiento */ }
// El rótulo, las letras y la madera salen a la vez, no a trozos
const letra = t => document.fonts.load(t).catch(() => { /* con otra letra */ });
Promise.race([Promise.all([$('menu').querySelector('img').decode().catch(() => { /* sin rótulo */ }), letra('20px Lilita'), letra('700 20px Baloo')]), new Promise(ok => setTimeout(ok, 2500))]).then(() => cuerpo.classList.add('lista'));
di('Montando la terraza…');
requestAnimationFrame(t => { antes = t; pinta(t); });
