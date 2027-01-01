// Lo que hay en escena, ya montado y conectado entre sí: el lienzo, la cámara, la terraza, Barbabola, el loro, los vasos, las fichas y el sonido. Aquí no hay reglas.
import * as THREE from 'three';
import { archivo, preparando as avanza } from './carga.js';
import { Trile } from './trile.js';
import { Camara } from './camara.js';
import { montarPuerto } from './puerto.js';
import { Sonido } from './sonido.js';
import { ui } from './interfaz.js';
import { Efectos } from './efectos.js';
import { Copas } from './copas.js';
import { Fichas, SITIO } from './fichas.js';
import { Vida } from './vida.js';
import { Corrillo } from './gancho.js';
import { Catalejo } from './catalejo.js';
import { Loro } from './loro.js';

// El lienzo, opaco: three lo pide siempre transparente, y entonces el navegador lo mezcla con el fondo en cada fotograma. Si no se puede, que lo intente three y dé su error
export const lienzo = document.createElement('canvas'), renderer = new THREE.WebGLRenderer({ canvas: lienzo, context: lienzo.getContext('webgl2', { alpha: false }) ?? undefined, antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
document.body.prepend(lienzo);
export const sonido = new Sonido();
export const camara = new THREE.PerspectiveCamera(38, 1, 0.05, 20);
export const control = new Camara(camara, lienzo);   // se puede mover siempre, también mientras mezcla
const ajustar = () => { renderer.setSize(innerWidth, innerHeight); control.encajar(innerWidth, innerHeight); };
addEventListener('resize', ajustar);
ajustar();

// La terraza y Barbabola
export const [bar, trile, modeloLoro] = await Promise.all([
  montarPuerto(renderer),
  archivo('pirata.glb').then(m => { avanza(0, 'Despertando a Barbabola…'); return Trile.cargar(m); }),
  archivo('loro.glb').then(Loro.leer),
]);
export const { escena, tono } = bar;
trile.escena.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; });
escena.add(trile.escena);
trile.escena.updateMatrixWorld(true);
// El loro, en la barandilla
export const MESA = new THREE.Vector3(0, -0.30, -0.43), loro = new Loro(modeloLoro, escena, { tu: () => camara.position, mesa: () => MESA, el: () => trile.enlaces.hueso.Head.getWorldPosition(new THREE.Vector3()) });
bar.puerto.loro = loro;
addEventListener('resize', () => { loro.encajar(innerWidth / innerHeight); bar.puerto.sombrear(); });
control.baja = trile.enlaces.suyo.baja ?? control.baja;
bar.vestir(trile.escena, bar, renderer.capabilities.getMaxAnisotropy());
control.sentar(bar);
// Cada vaso con su material, para iluminar solo el que se va a elegir
for (const v of trile.vasos) v.traverse(o => { if (o.isMesh) { o.material = o.material.clone(); o.material.emissive.set(bar.brillo); o.material.emissiveIntensity = 0; } });

// Efectos que estorban la vista: los ponen las invitaciones de Barbabola y el panel de pruebas. Se quitan mientras el jugador elige: lo que se ve tiene que ser lo que se pulsa
export const efectos = new Efectos(renderer, { escena, bar, trile }), copas = new Copas(escena, trile);
export const aturdir = si => { efectos.meta = si ? 1 : 0; };
efectos.alOir = (que, cuanto) => sonido[que](cuanto);

// Barbabola: adónde mira, qué cara pone y cómo habla. Y el dinero de la mesa
export const fichas = new Fichas(escena, trile, sonido), corrillo = new Corrillo();
// El aro de la apuesta, de latón como los demás, y lo que suena en los cofres
bar.puerto.alCaer = n => sonido.monedas(n);
bar.puerto.alCerrar = () => sonido.tapa();
Object.assign(fichas.dibujo.material, { color: bar.puerto.laton.color, metalness: bar.puerto.laton.metalness, roughness: bar.puerto.laton.roughness, opacity: 1 });
export const vida = new Vida({ trile, camara,
  donde: { copa: () => copas.copa?.position, apuesta: () => SITIO.apuesta, gancho: () => new THREE.Vector3(0.55, -0.12, -0.35).applyMatrix4(camara.matrixWorld) },
  alHablar(texto, hecho) {
    if (hecho) loro.callar();                   // si habla él, el loro se calla
    ui.bocadillo(texto);
    if (hecho && !loro.calma) loro.mirar('el', 1.6);
    if (hecho) sonido.decir(hecho, trile.enlaces.hueso.Head.getWorldPosition(new THREE.Vector3()).project(camara).x);
    else if (!texto) sonido.callarVoz();
  } });

// Lo que se le oye al loro, desde donde esté: la barandilla o, en la repetición, al lado del catalejo
const ladoLoro = () => catalejo.puesto && catalejo.sitio ? catalejo.sitio.loro.x / innerWidth * 2 - 1 : loro.pecho.project(camara).x;
loro.alDecir = frase => frase ? sonido.decir(frase, ladoLoro(), 'loro') : sonido.callarVoz('loro');
loro.alSonar = (que, f) => sonido.loro(que, f, ladoLoro());
loro.ocupado = () => !!vida.voz;

// Por donde se ve la repetición
export const catalejo = new Catalejo(renderer, control, loro);
