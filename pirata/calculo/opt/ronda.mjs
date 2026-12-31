// Una vuelta de afinado de los cuatro casos a la vez; guarda en r/forma.json lo que mejore
import {spawn} from 'child_process';import fs from 'fs';const [glb,seg='40',k='1',sem='1',casos='libre,cruza,mesa,doble',rep='2']=process.argv.slice(2);
const T=casos.split(',').flatMap(c=>Array.from({length:+rep},(_,i)=>[c,String(+sem*10+i)]));
const R=await Promise.all(T.map(([c,s])=>new Promise(ok=>{const h=spawn('node',['opt/afina.mjs',glb,c,seg,k,s]);let o='';h.stdout.on('data',d=>o+=d);h.stderr.on('data',d=>o+=d);h.on('close',()=>ok([c,s,o]))})));
const {FORMA}=await import('./enlaces.mjs');const F=fs.existsSync('r/forma.json')?JSON.parse(fs.readFileSync('r/forma.json','utf8')):JSON.parse(JSON.stringify(FORMA));const m={};for(const [c,s,o] of R){console.log(o.trim());const f=`r/forma_${c}_${k}_${s}.json`;if(!fs.existsSync(f))continue;const x=JSON.parse(fs.readFileSync(f,'utf8'));if(!(m[c]?.coste<=x.coste))m[c]=x;fs.unlinkSync(f)}
for(const c in m)F[c]=m[c].forma;fs.writeFileSync('r/forma.json',JSON.stringify(F));console.log('guardado',Object.entries(m).map(([c,x])=>c+' '+x.coste.toFixed(1)).join(', '));
