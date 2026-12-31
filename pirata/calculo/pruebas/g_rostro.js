// Todas sus caras, los gestos cortos y las bocas al hablar, tal como salen en el juego: foto.ps1 pruebas/g_rostro.js rostro 5
await ev(`document.body.classList.add('sinui')`);await ev(`jugar.click();0`);await av(3);V.rostro=[[-.02,.12,-1.55],[-.024,.0,-.08],13,560,560];
await ev(`vista.control.soltar({giro:0,alto:.12,dist:1.5});Math.random=()=>.5;0`);await av(2);
const pon=c=>`vista.vida.puesta={cual:'${c}',queda:99}`,haz=c=>`vista.vida.hacer('${c}')`,di=b=>`vista.vida.voz={t:0,dura:99,boca:()=>[${b}],ok(){}}`;
const L=[...['tranquilo','pillo','contento','serio','enfadado','preocupado','sorprendido','concentrado','desconfiado','hundido'].map(c=>[c,pon(c),1.6]),['risa',haz('rie'),.55],['guino',haz('guino'),.30],['susto',haz('susto'),.33],['se encoge',haz('encoge'),.75],['resopla',haz('resopla'),.80],['avisa',haz('avisa'),.40],['habla, a',di('.75,0,.2'),.8],['habla, o',di('.45,.7,0'),.8],['sopla','trile.soplar()',.5],['parpadeo','vista.vida.parpado.t=0',.075]];
for(const [n,h,t] of L){await ev(`(()=>{const v=vista.vida;v.estado='pregunta';v.animo='tranquilo';v.haciendo=[];v.puesta=null;v.voz=null;trile.soplo=null;v.parpado.espera=99;v.mirar('tu',99)})()`);await av(1.5);
 await ev(`vista.vida.parpado.espera=99;vista.vida.parpado.t=9;${h};0`);await av(t);await cam('rostro',n)}
