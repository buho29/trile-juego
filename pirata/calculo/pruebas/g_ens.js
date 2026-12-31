await ev(`document.body.classList.add('sinui')`);
V.palma=[[.28,.22,-1.0],[.25,-.14,-.40],17];V.palma2=[[-.28,.22,-1.0],[-.25,-.14,-.40],17];V.busto=[[0,.10,-1.35],[0,-.12,-.05],38];
const mov=async(t,js,ts,vs)=>{await ev(`trile.parar();window.__p=(${js});0`);let a=0;for(const s of ts){await av(s-a);a=s;for(const v of vs)await cam(v,t+' '+s)}};
await mov('roba y enseña',`(trile.ponerBola('A'),trile.cruzar('A','B',2,{Right:'roba'}).then(()=>trile.reposo()).then(()=>trile.mostrar(1)))`,[3.0,3.4,4.0,4.6],['palma','jugador']);
await mov('roba izq y enseña',`(trile.ponerBola('B'),trile.cruzar('A','B',2,{Left:'roba'}).then(()=>trile.reposo()).then(()=>trile.mostrar(1)))`,[4.2,4.8],['palma2','busto']);
