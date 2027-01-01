// node habla.mjs guion.py : lo ejecuta en el Blender abierto, por el puerto de su complemento MCP
import net from 'node:net'; import fs from 'node:fs';
const s = net.connect(+(process.env.PUERTO || 9877), '127.0.0.1'); let b = ''; s.setTimeout(40000, () => { console.log('sin respuesta'); process.exit(1); });
s.on('connect', () => s.write(JSON.stringify({ type: 'execute', code: fs.readFileSync(process.argv[2], 'utf8'), strict_json: false }) + '\0')); s.on('data', d => { b += d; if (b.includes('\0')) { console.log(b.slice(0, b.indexOf('\0')).slice(0, 3000)); s.end(); process.exit(0); } }); s.on('error', e => { console.log('error', e.message); process.exit(1); });
