// Fotos del juego de verdad, con el reloj a mano y la cámara donde se pida. node fotos.mjs carpeta puerto nombre guion.js
import {abrir,w} from './reloj.mjs';import fs from 'fs';
const [D,pt,nom,guion]=process.argv.slice(2);const n=await abrir(D,pt,'pf'+pt,'1200,750');const {ch,c,ev,av,hasta}=n;const lista=[];
await ev(`window.__foto=(pos,mira,fov=30,an=640,al=460)=>{const v=vista,r=v.renderer,k=v.camara.clone();k.position.set(...pos);k.up.set(0,1,0);k.lookAt(...mira);k.fov=fov;k.aspect=an/al;k.updateProjectionMatrix();k.updateMatrixWorld(true);const s=r.getSize(new k.position.constructor()),p=r.getPixelRatio();r.setRenderTarget(null);r.setPixelRatio(1);r.setSize(an,al,false);r.render(v.escena,k);const u=r.domElement.toDataURL('image/jpeg',.9);r.setPixelRatio(p);r.setSize(s.x,s.y,false);return u}`);
const guarda=(t,b)=>{const f=`${D}/r/${nom}_${String(lista.length).padStart(2,'0')}.jpg`;fs.writeFileSync(f,b);lista.push([f,t])};
const V={jugador:[[0,.42,-1.32],[0,-.16,-.22],38],cerca:[[.10,.02,-1.0],[0,-.27,-.42],26],izq:[[-.85,-.02,-.75],[0,-.26,-.38],24],der:[[.85,-.02,-.75],[0,-.26,-.38],24],arriba:[[0,.75,-.40],[0,-.34,-.36],34],detras:[[.45,.25,.55],[0,-.28,-.42],36],cara:[[.10,.10,-.80],[-.02,.06,-.05],22],perfil:[[-.75,.08,-.35],[-.02,.05,-.02],22],espalda:[[.9,.4,1.3],[0,-.35,0],38]};
const cam=async(v,t)=>{const u=await ev(`__foto(${V[v].map(x=>JSON.stringify(x)).join(',')})`);guarda(t+' '+v,Buffer.from(u.split(',')[1],'base64'))};
const pag=async t=>{await w(300);guarda(t,Buffer.from((await c('Page.captureScreenshot',{format:'jpeg',quality:88})).result.data,'base64'))};
try{await new Function('x',`return (async()=>{const {ev,av,hasta,cam,pag,w,V}=x;${fs.readFileSync(guion,'utf8')}})()`)({ev,av,hasta,cam,pag,w,V})}catch(e){console.log('FALLO',e.message)}finally{ch.kill()}
fs.writeFileSync(`${D}/r/${nom}.json`,JSON.stringify(lista));console.log(nom,lista.length,'fotos');process.exit();
