await ev(`document.body.classList.add('sinui')`);
V.a=[[.25,.10,-.62],[-.02,.02,-.05],22];V.b=[[-.30,.0,-.62],[-.02,.01,-.05],22];V.ojo=[[-.05,.08,-.55],[-.06,.07,-.08],9];V.boca=[[-.02,-.0,-.60],[-.02,.01,-.10],13];V.hombro=[[.55,.30,-.75],[0,-.08,0],26];V.tras=[[-.6,.45,.9],[0,-.05,0],30];
await cam('jugador','reposo');await ev(`vista.vida.estado='quieto';trile.alVivir=null;trile.alDeshacer=null;0`);
const G=['cierraL','cierraR','guina','cejaL','cejaR','ceno','sonrieL','sonrieR','abre','dientes','morros','rie','seriaL','seriaR','triste','rabia','recelo','asombro','infla','pena','ojazo','frunce','cae'];
await ev(`window.__g=g=>{const c=vista.vida.cara;c.poner(Object.fromEntries(${JSON.stringify(G)}.map(k=>[k,g[k]??0])))}`);
await ev(`__g({})`);await cam('a','nada');await cam('b','nada');await cam('ojo','nada');await cam('hombro','nada');await cam('tras','nada');
await ev(`__g({cierraL:.5})`);await cam('ojo','medio');await ev(`__g({cierraL:1})`);await cam('ojo','cerrado');
await ev(`__g({rie:1,guina:.6})`);await cam('b','rie');await cam('boca','rie');await ev(`__g({abre:.4})`);await cam('boca','abre');await ev(`__g({dientes:.6,sonrieL:.6,sonrieR:.6})`);await cam('boca','dientes');for(const g of['morros','triste','rabia','recelo','asombro']){await ev(`__g({${g}:1})`);await cam('boca',g)}for(const g of['ceno','pena','ojazo','frunce','cae']){await ev(`__g({${g}:1})`);await cam('ojo',g)}
