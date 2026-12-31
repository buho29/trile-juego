// Junta el juego entero en un solo archivo:  node empaquetar.js  ->  trile.html (se abre con doble clic)
const fs = require('fs'), path = require('path');
const WEB = path.join(__dirname, 'ejemplo_web'), GLB = path.join(__dirname, 'assets', 'trile.glb');
const SALIDA = path.join(__dirname, 'trile.html');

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
// Imágenes, tipografías y sonidos, como data: URL
const TIPOS = { '.webp': 'image/webp', '.jpg': 'image/jpeg', '.ttf': 'font/ttf', '.glb': 'model/gltf-binary', '.mp3': 'audio/mpeg' };
const dato = ruta => `data:${TIPOS[path.extname(ruta)]};base64,${fs.readFileSync(path.join(WEB, ruta)).toString('base64')}`;
const estilo = fs.readFileSync(path.join(WEB, 'estilo.css'), 'utf8').replace(/url\((\.\/arte\/[^)]+)\)/g, (_, ruta) => `url(${dato(ruta)})`);
const sueltos = (carpeta, tipos) => JSON.stringify(Object.fromEntries(fs.readdirSync(path.join(WEB, carpeta)).filter(f => tipos.test(f)).map(f => [f, dato(carpeta + '/' + f)])));

let html = fs.readFileSync(path.join(WEB, 'index.html'), 'utf8');
html = poner(html, /<title>/, `<!--\nTipografía incluida en este archivo:\n${fs.readFileSync(path.join(WEB, 'arte', 'Cuprum-OFL.txt'), 'utf8')}\nThree.js, incluido en este archivo:\n${fs.readFileSync(path.join(WEB, 'lib', 'LICENSE'), 'utf8')}-->\n<title>`);   // sus licencias piden ir con ellos
html = poner(html, /<link rel="stylesheet" href="\.\/estilo\.css">/, `<style>${estilo}</style>`);
html = html.replace(/src="(\.\/arte\/[^"]+)"/g, (_, ruta) => `src="${dato(ruta)}"`);
html = poner(html, /<script type="importmap">[\s\S]*?<\/script>/, `<script type="importmap">${JSON.stringify({ imports: modulos })}</script>`);
html = poner(html, /<script type="module" src="\.\/main\.js"><\/script>/,
  `<script>window.TRILE_GLB = 'data:model/gltf-binary;base64,${fs.readFileSync(GLB).toString('base64')}';\nwindow.TRILE_ARTE = ${sueltos('arte', /\.(jpg|glb)$|^(paco|juani|rizos|anselmo)\.webp$/)};\nwindow.TRILE_SONIDOS = ${sueltos('sonidos', /\.mp3$/)};</script>\n<script type="module">import '${entrada}';</script>`);
fs.writeFileSync(SALIDA, html);
console.log(`${SALIDA}  (${(html.length / 1e6).toFixed(1)} MB)`);
