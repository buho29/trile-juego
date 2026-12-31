// reloj a mano: avanza el juego exactamente lo que se pide
import {abrir as abre0,w} from './navegador.mjs';
export {w};
export async function abrir(D,pt,perfil,tam){process.env.MENU='1';const n=await abre0(D,pt,perfil,tam);
 await n.c('Page.addScriptToEvaluateOnNewDocument',{source:`{window.__t=0;let c=[],id=0;window.requestAnimationFrame=f=>{c.push([++id,f]);return id};window.cancelAnimationFrame=i=>{c=c.filter(x=>x[0]!==i)};
 window.__avanza=async(s,ms=1000/60)=>{for(let k=Math.round(s*1000/ms);k>0;k--){const q=c;c=[];window.__t+=ms;for(const [,f] of q)f(window.__t);await new Promise(r=>{const m=new MessageChannel();m.port1.onmessage=r;m.port2.postMessage(0)})}};
 try{${process.env.GUARDA?'':"localStorage.removeItem('barbabola.partida');"}localStorage.setItem('trile.tutorial','1');${process.env.MODO===''?'':`/*SOLOSINO*/${process.env.GUARDA?"if(!localStorage.getItem('barbabola.dificultad'))":''}localStorage.setItem('barbabola.dificultad','${process.env.MODO??'medio'}')`}}catch{}}`});
 await n.c('Page.reload');await w(1200);await n.hasta('!!window.vista');n.av=s=>n.ev(`__avanza(${s})`);await n.av(0.3);return n}
