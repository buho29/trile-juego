await pag('menú');await ev('jugar.click()');await hasta('!apostar.hidden||(__avanza(.2),false)',20);await av(1);await pag('apostar');
await ev(`document.querySelectorAll('.moneda')[1].click()`);
const llega=async(e,s)=>{for(let i=0;i<s*5;i++){if(await ev(e))return true;await av(.2)}return false};
await llega(`/bolita|Míral|ojo|ves|Mír/.test(bocadillo.innerText)||trile.cogido`,14);await av(.4);await pag('enseña');
await llega('trile.cogido',12);await av(.5);await pag('mezcla');await av(.7);await pag('mezcla');
await llega(`texto.textContent==='¿Dónde está?'`,40);await av(1.2);await pag('pregunta');
await ev(`{const s=trile.sitioBola??'B',x=t=>trile.casa[t].clone().project(vista.camara).x;dispatchEvent(new KeyboardEvent('keydown',{key:String([...'ABC'].sort((a,b)=>x(a)-x(b)).indexOf(s)+1)}))}`);await av(1.6);await pag('levanta');await av(1.5);await pag('después');
