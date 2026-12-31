// Chrome sin ventana ni sonido, con el juego ya empaquetado dentro
import { spawn } from 'child_process'; import fs from 'fs'; import path from 'path';
export const w = ms => new Promise(r=>setTimeout(r,ms));
export async function abrir(S, puerto, perfil, tam='1200,750'){
  const ch = spawn('C:/Program Files/Google/Chrome/Application/chrome.exe', ['--headless=new','--remote-debugging-port='+puerto,'--user-data-dir='+path.resolve(S,'r',perfil),'--no-first-run','--mute-audio','--window-size='+tam,'about:blank'],{stdio:'ignore'});
  let t; for (let i=0;i<40&&!t;i++){ await w(300); try{ t=(await (await fetch(`http://127.0.0.1:${puerto}/json`)).json()).find(x=>x.type==='page'); }catch{} }
  const ws=new WebSocket(t.webSocketDebuggerUrl); await new Promise(r=>ws.onopen=r);
  let id=0; const p={};
  ws.onmessage=m=>{const d=JSON.parse(m.data); if(d.id) p[d.id](d); else if(d.method==='Runtime.exceptionThrown') console.log('EXCEPCION',d.params.exceptionDetails.exception?.description); else if(d.method==='Log.entryAdded'&&/WebGL|GL_/.test(d.params.entry.text)) console.log('REGISTRO',d.params.entry.text.slice(0,300),(d.params.entry.stackTrace?.callFrames??[]).slice(0,7).map(x=>x.functionName).join(' < ')); else if(d.method==='Runtime.consoleAPICalled') console.log('CONSOLA',d.params.args.map(a=>a.value).join(' '));};
  const c=(method,params={})=>new Promise(r=>{p[++id]=r;ws.send(JSON.stringify({id,method,params}))});
  const ev=async e=>{const r=(await c('Runtime.evaluate',{expression:e,awaitPromise:true,returnByValue:true})).result; if(r.exceptionDetails) console.log('ERR',e.slice(0,80),(r.exceptionDetails.exception?.description??'').slice(0,300)); return r.result.value;};
  const foto=async n=>fs.writeFileSync(`${S}/${n}.png`,Buffer.from((await c('Page.captureScreenshot')).result.data,'base64'));
  const hasta=async(e,s=60)=>{for(let i=0;i<s*10;i++){if(await ev(e))return true;await w(100)}throw Error('tiempo agotado: '+e)};
  await c('Runtime.enable');await c('Log.enable');await c('Page.enable');
  await c('Page.navigate',{url:process.env.JUEGO||new URL('../../../juego/pirata.html',import.meta.url).href});
  await hasta('!!window.trile');if(!process.env.MENU)await ev('jugar.click()');
  return {ch,c,ev,foto,hasta};
}
