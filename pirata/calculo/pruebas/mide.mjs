// En el juego de verdad: cuánto se mete la piel en los vasos, en la mesa y un brazo en el otro, con enlaces, robos y dedos separados
import {abrir} from './reloj.mjs';import fs from 'fs';const [D,pt,nom,parte='0']=process.argv.slice(2);const n=await abrir(D,pt,'pm'+pt,'420,320');const {ch,ev,hasta}=n;
try{fs.writeFileSync(D+'/r/mide_'+nom+'_'+parte+'.json',await ev(`(async()=>{
 if(!${process.env.DIBUJA?1:0})vista.renderer.render=()=>{};const T=trile,V3=T.bola.position.constructor,h=T.enlaces.hueso;T.parar();vista.vida.estado='mezcla';
 const RC=[[0,.0385],[.018,.0355],[.049,.0327],[.080,.0292],[.102,.0275]],radio=y=>{for(let i=1;i<5;i++)if(y<=RC[i][0]){const [a,b]=RC[i-1],[c,d]=RC[i];return b+(d-b)*(y-a)/(c-a)}return .0275};
 const P=[];T.escena.traverse(o=>{if(!o.isSkinnedMesh||!/^(Body|cuerpo|Tops)/.test(o.name)&&!/^(Body)/.test(o.parent?.name??''))return;const g=o.geometry,si=g.attributes.skinIndex,sw=g.attributes.skinWeight,B=o.skeleton.bones;for(let i=0;i<g.attributes.position.count;i++){let m=0,k=0;for(let c=0;c<4;c++)if(sw.getComponent(i,c)>m){m=sw.getComponent(i,c);k=si.getComponent(i,c)}const nb=B[k].name;if(/ForeArm|Hand/.test(nb))P.push({o,i,l:nb[0],b:nb,f:/Fore/.test(nb)})}});
 const PARTE=${parte},p=new V3(),q=new V3(),R={},peor={},mal={},POR={};const nota=(k,v,t)=>{if(!(R[k]>=v)){R[k]=v;peor[k]=t}if(v>.004)(mal[k]??=new Set()).add(t.split(' en ')[0]+' '+t.split(' f')[1])};let muestras=0;
 const mira=t=>{muestras++;T.escena.updateMatrixWorld(true);const inv=T.vasos.map(v=>v.matrixWorld.clone().invert()),L=[],Rr=[];
  for(const x of P){x.o.getVertexPosition(x.i,p).applyMatrix4(x.o.matrixWorld);if(-.3413-p.y>0)nota('mesa',-.3413-p.y,t+' en '+x.b+' f'+muestras);
   for(let k=0;k<3;k++){q.copy(p).applyMatrix4(inv[k]);if(q.y>0&&q.y<.1022){const d=Math.min(radio(q.y)-Math.hypot(q.x,q.z),.1022-q.y);if(d>0){nota('vaso '+x.l,d,t+' en '+x.b+' f'+muestras);if(d>.003){const c=POR[x.b]??={max:0,s:new Set(),en:{}};c.max=Math.max(c.max,d);if(!c.s.has(muestras)){c.s.add(muestras);const z=t.split(' ')[0]+' '+(T.actual?.getClip().name??'').replace(/[^a-zA-Z_>!~ ].*/,'');c.en[z]=(c.en[z]??0)+1}}}}}
   (x.l==='L'?L:Rr).push([p.x,p.y,p.z,x])}
  // un brazo dentro del otro: puntos de la izquierda más cerca del hueso de la derecha que su piel
  const seg=[['ForeArm','Hand',.026],['Hand','HandMiddle1',.017]];for(const [A,B,r] of seg){const a=h['Right'+A].getWorldPosition(new V3()),b=h['Right'+B].getWorldPosition(new V3()),u=b.clone().sub(a),l2=u.lengthSq();for(const [x,y,z,w] of L){q.set(x,y,z).sub(a);const s=q.dot(u)/l2;if(s<0||s>1)continue;const d=q.addScaledVector(u,-s).length();if(r-d>0){nota('brazos',r-d,t+' en '+w.b+' f'+muestras);if(r-d>.004){const z=(T.actual?.getClip().name??'')+' @'+Math.round((T.actual?.time??0)*24)+' '+w.b+'/'+A;const c=POR['B '+w.b]??={max:0,s:new Set(),en:{}};c.max=Math.max(c.max,r-d);c.s.add(muestras);c.en[z]=(c.en[z]??0)+1}}}}
 };
 const corre=async(t,f)=>{let ya=false;f().then(()=>ya=true);while(!ya){await __avanza(1/24,1000/24);mira(t)}};
 const C=['AB','BA','BC','CB','AC','CA'];const cr=(c,t={})=>T.cruzar(c[0],c[1],1.5,t);
 if(PARTE<3)for(let i=PARTE*2;i<PARTE*2+2;i++)for(let j=i%2;j<6;j+=2){await corre(C[i]+'>'+C[j],async()=>{await cr(C[i]);await cr(C[j]);})}
 
 if(PARTE===3)for(const c of C){await corre('robo der '+c,async()=>{T.ponerBola(c[0]);await cr(c,{Right:'roba'});await cr(C[(C.indexOf(c)+2)%6]);await T.mostrar(1)})}
 if(PARTE===4)for(const c of ['AB','BC','AC']){await corre('robo izq '+c,async()=>{T.ponerBola(c[1]);await cr(c,{Left:'roba'});await cr(C[(C.indexOf(c)+3)%6]);await T.mostrar(1)})}
 if(PARTE===4)for(const s of 'ABC')await corre('levantar '+s,async()=>{await T.levantar(s,1);await T.bajar(s,1);await T.reposo(1)});
 return JSON.stringify({muestras,puntos:P.length,R,peor,mal:Object.fromEntries(Object.entries(mal).map(([k,v])=>[k,v.size])),POR:Object.fromEntries(Object.entries(POR).map(([k,v])=>[k,{max:v.max,n:v.s.size,en:v.en}]))});return ''+Object.keys(R).sort().map(k=>'   '+k.padEnd(8)+(R[k]*1000).toFixed(1).padStart(6)+' mm  '+peor[k]+'   posturas con más de 4 mm: '+(mal[k]?.size??0)).join('\\n')})()`))}catch(e){console.log('FALLO',e.message)}finally{ch.kill()}process.exit();


