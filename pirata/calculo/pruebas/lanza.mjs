// Lanza una comprobación con su dificultad: node pruebas/lanza.mjs pirata facil|medio|dificil pruebas/X.mjs . puerto ...   (pirata: el archivo de juego/ que se prueba)
import {spawnSync} from 'child_process';const [m,modo,...a]=process.argv.slice(2);
const r=spawnSync('node',a,{env:{...process.env,JUEGO:new URL(`../../../juego/${m}.html`,import.meta.url).href,MODO:modo},encoding:'utf8'});console.log(`== ${m} ${modo}\n${r.stdout}${r.stderr}`);
