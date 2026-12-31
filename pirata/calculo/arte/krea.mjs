// Krea 2 en ComfyUI local. node krea.mjs encola nombre ancho alto semilla "texto" | node krea.mjs baja nombre...
import fs from 'fs';const U='http://127.0.0.1:8188',D='';const [que,...a]=process.argv.slice(2);
if(que==='encola'){const [n,w,h,seed,texto]=a;const g={
 1:{class_type:'UNETLoader',inputs:{unet_name:'krea2_turbo_int8_convrot.safetensors',weight_dtype:'default'},_meta:{title:'Krea2'}},
 2:{class_type:'CLIPLoader',inputs:{clip_name:'qwen3vl_4b_int8_convrot.safetensors',type:'krea2',device:'default'},_meta:{title:'Texto'}},
 3:{class_type:'VAELoader',inputs:{vae_name:'qwen_image_vae.safetensors'},_meta:{title:'VAE'}},
 4:{class_type:'CLIPTextEncode',inputs:{clip:['2',0],text:texto},_meta:{title:'Prompt'}},
 5:{class_type:'ConditioningZeroOut',inputs:{conditioning:['4',0]},_meta:{title:'Negativo vacío'}},
 6:{class_type:'EmptyLatentImage',inputs:{width:+w,height:+h,batch_size:1},_meta:{title:'Tamaño'}},
 7:{class_type:'KSampler',inputs:{model:['1',0],positive:['4',0],negative:['5',0],latent_image:['6',0],seed:+seed,steps:8,cfg:1,sampler_name:'euler',scheduler:'simple',denoise:1},_meta:{title:'Muestreo'}},
 8:{class_type:'VAEDecode',inputs:{samples:['7',0],vae:['3',0]},_meta:{title:'Decodificar'}},
 9:{class_type:'SaveImage',inputs:{images:['8',0],filename_prefix:'trile/pirata_'+n},_meta:{title:'Guardar '+n}}};
 const r=await (await fetch(U+'/prompt',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({prompt:g})})).json();
 if(!r.prompt_id){console.log(n,'RECHAZADO',JSON.stringify(r).slice(0,900));process.exit(1)}fs.writeFileSync(D+n+'.id',r.prompt_id);console.log('encolada',n)}
else for(const n of a){const id=fs.readFileSync(D+n+'.id','utf8'),h=(await (await fetch(U+'/history/'+id)).json())[id];if(!h?.status?.completed){console.log(n,h?.status?.status_str==='error'?'ERROR '+JSON.stringify(h.status.messages.at(-1)).slice(0,600):'pendiente');continue}
 for(const o of Object.values(h.outputs))for(const im of o.images??[]){const b=Buffer.from(await (await fetch(U+'/view?'+new URLSearchParams({filename:im.filename,subfolder:im.subfolder,type:im.type}))).arrayBuffer());fs.writeFileSync(D+n+'.png',b)}const m=h.status.messages,t=x=>m.find(y=>y[0]===x)?.[1].timestamp;console.log(n,((t('execution_success')-t('execution_start'))/1000).toFixed(0)+' s')}
