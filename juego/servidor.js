// Servidor local sin instalar nada:  node servidor.js  ->  http://localhost:5173/ejemplo_web/
const http = require('http'), fs = require('fs'), path = require('path');
const RAIZ = __dirname, PUERTO = process.env.PORT || 5173;
const TIPOS = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.json': 'application/json', '.css': 'text/css', '.glb': 'model/gltf-binary', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.ttf': 'font/ttf', '.mp3': 'audio/mpeg' };
http.createServer((req, res) => {
  let ruta;
  try { ruta = decodeURIComponent(req.url.split('?')[0]); } catch { res.writeHead(400).end(); return; }
  if (ruta === '/') { res.writeHead(302, { Location: '/ejemplo_web/' }).end(); return; }
  if (ruta.endsWith('/')) ruta += 'index.html';
  const f = path.join(RAIZ, ruta);
  if (!f.startsWith(RAIZ + path.sep)) { res.writeHead(403).end(); return; }
  fs.readFile(f, (e, datos) => {
    if (e) { res.writeHead(404).end('No existe'); return; }
    res.writeHead(200, { 'Content-Type': TIPOS[path.extname(f)] || 'application/octet-stream', 'Cache-Control': 'no-store' }).end(datos);
  });
}).listen(PUERTO, '127.0.0.1', () => console.log(`Abre http://localhost:${PUERTO}/ejemplo_web/`));
