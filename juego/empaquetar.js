// Junta el juego entero en un solo archivo:  node empaquetar.js  ->  pirata.html (se abre con doble clic, sin servidor ni internet)
const fs = require('fs'), path = require('path');
const WEB = path.join(__dirname, 'ejemplo_web'), SALIDA = path.join(__dirname, 'pirata.html');

const modulos = {};                       // nombre -> código como data: URL
const nombre = f => 'trile/' + path.relative(WEB, f).replaceAll('\\', '/');
function incluir(f) {
  const n = nombre(f);
  if (n in modulos) return n;
  modulos[n] = '';
  // Los import relativos no funcionan dentro de un data: URL; se cambian por nombres del importmap
  const codigo = fs.readFileSync(f, 'utf8').replace(/(\bfrom\s*)(['"])(\.{1,2}\/[^'"]+)\2/g,
    (_, desde, c, ruta) => `${desde}'${incluir(path.resolve(path.dirname(f), ruta))}'`);
  modulos[n] = 'data:text/javascript;base64,' + Buffer.from(codigo).toString('base64');
  return n;
}
const entrada = incluir(path.join(WEB, 'main.js'));
const largo = incluir(path.join(WEB, 'lib', 'three.module.js'));      // todos lo piden como 'three': se le cambia el nombre, para que no vaya dos veces
modulos.three = modulos[largo];
delete modulos[largo];

const poner = (html, buscar, nuevo) => {
  if (!buscar.test(html)) throw new Error('No encuentro en index.html: ' + buscar);
  return html.replace(buscar, () => nuevo);
};
// Imágenes, tipografías, modelos y sonidos, como data: URL
const TIPOS = { '.webp': 'image/webp', '.jpg': 'image/jpeg', '.ttf': 'font/ttf', '.glb': 'model/gltf-binary', '.mp3': 'audio/mpeg' };
const dato = ruta => `data:${TIPOS[path.extname(ruta)]};base64,${fs.readFileSync(path.join(WEB, ruta)).toString('base64')}`;
const lee = ruta => fs.readFileSync(path.join(WEB, ruta), 'utf8');
const lista = datos => JSON.stringify(Object.fromEntries(datos));
const estilo = ['estilo.css', 'pirata.css'].map(lee).join('\n').replace(/url\((\.\/arte\/[^)]+)\)/g, (_, ruta) => `url(${dato(ruta)})`);
// Las imágenes que carga el código; las demás ya van en los estilos o en index.html
const ARTE = ['tablero', 'tabla', 'monedas', 'monedas_relieve', 'paco', 'juani', 'rizos', 'anselmo', 'espaldas', 'aro', 'loro-mira', 'loro-cuenta'].map(n => `pirata/${n}.webp`);

let html = lee('index.html');
const letras = ['Cuprum-OFL.txt', 'pirata/LilitaOne-OFL.txt', 'pirata/Baloo2-OFL.txt'].map(f => lee('arte/' + f)).join('\n\n');
html = poner(html, /<title>/, `<!--\nTipografía incluida en este archivo:\n${letras}\nThree.js, incluido en este archivo:\n${lee('lib/LICENSE')}-->\n<title>`);   // sus licencias piden ir con ellos
html = poner(html, /<link rel="stylesheet" href="\.\/estilo\.css">\n<link rel="stylesheet" href="\.\/pirata\.css">/, `<style>${estilo}</style>`);
html = html.replace(/src="(\.\/arte\/[^"]+)"/g, (_, ruta) => `src="${dato(ruta)}"`);
html = poner(html, /<script type="importmap">[\s\S]*?<\/script>/, `<script type="importmap">${JSON.stringify({ imports: modulos })}</script>`);
html = poner(html, /<script type="module" src="\.\/carga\.js"><\/script>\n/, '');      // va dentro de main.js
html = poner(html, /<script type="module" src="\.\/main\.js"><\/script>/, `<script>window.TRILE_GLB = '${dato('../assets/pirata.glb')}';
window.TRILE_ARTE = ${lista(ARTE.map(f => [f, dato('arte/' + f)]))};
window.TRILE_SALA = ${lista(['puerto.glb', 'puerto.jpg'].map(f => [f, dato('../assets/' + f)]))};
window.TRILE_SONIDOS = ${lista(fs.readdirSync(path.join(WEB, 'sonidos')).filter(f => f.endsWith('.mp3')).map(f => [f, dato('sonidos/' + f)]))};</script>
<script type="module">import '${entrada}';</script>`);
fs.writeFileSync(SALIDA, html);
console.log(`${SALIDA}  (${(html.length / 1e6).toFixed(1)} MB)`);
