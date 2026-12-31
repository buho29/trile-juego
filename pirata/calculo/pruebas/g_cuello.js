// El cuello, la camisa, la correa y los rizos según mueve la cabeza: foto.ps1 pruebas/g_cuello.js cuello 4
await ev(`document.body.classList.add('sinui')`);await ev('jugar.click();0');await av(3);await ev(`Math.random=()=>.5;0`);
Object.assign(V,{frente:[[0,.10,-1.10],[-.02,.0,-.05],26,620,620],izquierda:[[-.60,.12,-.85],[-.02,.0,-.05],26,620,620],derecha:[[.60,.12,-.85],[-.02,.0,-.05],26,620,620],tras:[[.75,.35,.85],[-.02,.0,-.03],26,620,620]});
const mira=x=>`vista.vida.lejos=new trile.bola.position.constructor(${x},.1,-1.4);vista.vida.mirar('lejos',99)`,L=[['te mira','0',.1],['a los vasos',`vista.vida.mirar('vasos',99)`,1.8],['a un lado',mira(1.5),1.8],['al otro',mira(-1.5),1.8],['risa',`vista.vida.hacer('rie')`,.55],['susto',`vista.vida.hacer('susto')`,.33]];
for(const [n,h,t] of L){await ev(`(()=>{const v=vista.vida;v.estado='pregunta';v.animo='tranquilo';v.haciendo=[];v.puesta=null;v.voz=null;v.parpado.espera=99;v.parpado.t=9;v.mirar('tu',99)})()`);await av(1.5);
 await ev(`vista.vida.parpado.espera=99;${h};0`);await av(t);for(const v of['frente','izquierda','derecha','tras'])await cam(v,n)}
