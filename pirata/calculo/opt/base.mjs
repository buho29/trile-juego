// El modelo y los enlaces del juego, en Node y sin dibujar, para medir y afinar los caminos de las manos
import fs from 'fs';import * as THREE from './three.module.js';globalThis.self=globalThis;const ce_=console.error;console.error=(...a)=>/GLTFLoader/.test(String(a[0]))?0:ce_(...a);
const {GLTFLoader}=await import('./loaders/GLTFLoader.js');const {Enlaces,FORMA,FPS}=await import('./enlaces.mjs');const {Trampa}=await import('./trampa.mjs');
export {THREE,FORMA,FPS};export const LADOS=['Right','Left'],DEDOS=['Thumb','Index','Middle','Ring','Pinky'];
export async function carga(f){const b=fs.readFileSync(f),ab=b.buffer.slice(b.byteOffset,b.byteOffset+b.length);const g=await new Promise((a,r)=>new GLTFLoader().parse(ab,'',a,r));const esc=g.scene,clips=Object.fromEntries(g.animations.map(c=>[c.name,c]));esc.updateMatrixWorld(true);
 const manos=esc.userData.suyo&&JSON.parse(esc.userData.suyo),e=new Enlaces(esc,clips,manos),t=new Trampa(e,manos);
 // puntos de la piel, cada uno en el hueso que más lo lleva
 const P={Right:[],Left:[]};esc.traverse(o=>{if(!o.isSkinnedMesh||!/^Body/.test(o.name)&&!/^Body/.test(o.parent?.name??''))return;const {position:p,skinIndex:si,skinWeight:sw}=o.geometry.attributes,B=o.skeleton.bones,v=new THREE.Vector3(),vistos=new Set();
  for(let i=0;i<p.count;i++){const c=[p.getX(i),p.getY(i),p.getZ(i)].map(x=>x.toFixed(5)).join();if(vistos.has(c))continue;vistos.add(c);let m=0,k=0;for(let q=0;q<4;q++)if(sw.getComponent(i,q)>m){m=sw.getComponent(i,q);k=si.getComponent(i,q)}const n=B[k].name;const l=/^(aux_)?Left/.test(n)?'Left':'Right';if(!/Hand/.test(n))continue;v.fromBufferAttribute(p,i).applyMatrix4(o.bindMatrix).applyMatrix4(o.skeleton.boneInverses[k]);P[l].push([n.replace(l,''),v.x*e.raiz.s.x,v.y*e.raiz.s.x,v.z*e.raiz.s.x])}});
 return {e,t,P,manos,esc}}
const RC=[[0,.0385],[.018,.0355],[.049,.0327],[.080,.0292],[.102,.0275]];export const radio=y=>{if(y<=0)return .0385;for(let i=1;i<5;i++)if(y<=RC[i][0]){const [a,b]=RC[i-1],[c,d]=RC[i];return b+(d-b)*(y-a)/(c-a)}return .0275};
export const MESA=-.3413;const q=new THREE.Quaternion(),v=new THREE.Vector3();
// matrices de la mano y los dedos de un lado en una postura
export function mano(e,pose,l){const b=e.brazo(pose,l),s=e.raiz.s.x,H={Hand:[b.Hand.p,b.Hand.q]};for(const d of DEDOS){let p=b.Hand.p.clone(),g=b.Hand.q.clone();for(let j=1;j<=3;j++){const h=`${l}Hand${d}${j}`;p=p.clone().add(v.copy(e.hueso[h].position).multiplyScalar(s).applyQuaternion(g));g=g.clone().multiply(pose[h]);H[`Hand${d}${j}`]=[p,g]}}return {b,H}}
export function puntos(P,H,paso,sal){let n=0;for(let i=0;i<P.length;i+=paso){const [k,x,y,z]=P[i],[p,g]=H[k];const {x:qx,y:qy,z:qz,w:qw}=g,tx=2*(qy*z-qz*y),ty=2*(qz*x-qx*z),tz=2*(qx*y-qy*x);sal[n++]=x+qw*tx+qy*tz-qz*ty+p.x;sal[n++]=y+qw*ty+qz*tx-qx*tz+p.y;sal[n++]=z+qw*tz+qx*ty-qy*tx+p.z}return n/3}
