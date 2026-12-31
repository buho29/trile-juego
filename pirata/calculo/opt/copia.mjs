// Copia los módulos del juego a opt/ para usarlos en Node (no se guardan en el repositorio)
import fs from 'fs';const W='../../juego/ejemplo_web/',D='opt/';fs.mkdirSync(D+'loaders',{recursive:true});fs.mkdirSync(D+'utils',{recursive:true});
const c=(a,b,f=x=>x)=>fs.writeFileSync(D+b,f(fs.readFileSync(W+a,'utf8')));
c('enlaces.js','enlaces.mjs',t=>t.replace("from 'three'","from './three.module.js'"));c('trampa.js','trampa.mjs',t=>t.replace("from 'three'","from './three.module.js'").replace("'./enlaces.js'","'./enlaces.mjs'"));
c('lib/three.module.js','three.module.js');c('lib/three.core.js','three.core.js');c('lib/loaders/GLTFLoader.js','loaders/GLTFLoader.js',t=>t.replace("from 'three'","from '../three.module.js'"));for(const u of ['BufferGeometryUtils','SkeletonUtils'])c(`lib/utils/${u}.js`,`utils/${u}.js`,t=>t.replace("from 'three'","from '../three.module.js'"));fs.writeFileSync(D+'package.json','{"type":"module"}');console.log('copiado');
