// Lo que se ve antes de la primera ronda: cómo roba la bola con cada mano, a cámara lenta y de cerca.
// Cuando empieza el robo se congela el tiempo, la cámara da la vuelta y el robo sigue despacio.
import { NOMBRE } from './tema.js';
import * as THREE from 'three';

const RAD = Math.PI / 180, MEZCLA = 1.6;          // velocidad de los cambios de vasos
const QUIETO = 0.012, LENTO = 0.2;                // parte de esa velocidad mientras se mueve la cámara, y durante el robo (1.6 * 0.2 = 0.32)
const RECOGE = 0.5;                               // velocidad de la izquierda hasta que tiene la bola
// giro (0 es enfrente; negativo, hacia la izquierda de Barbabola) y altura en grados, distancia en metros y adónde mira
const plano = (giro, alto, dist, x, y, z) => ({ giro: giro * RAD, alto: alto * RAD, dist, mira: new THREE.Vector3(x, y, z) });
// Desde dónde se ve la bola en la mano cerrada; el sitio, respecto al vaso que acaba de mover. Cada modelo puede traer los suyos
const EN_LA_MANO = { Right: [-145, -1, 0.21, 0.035, -0.293, 0.01], Left: [105, 2, 0.20, -0.126, -0.299, 0.085] };

export async function tutorial({ trile, control, ui, espera }) {
  const { A, C } = trile.casa;
  const enLaMano = (lado, casa) => { const [giro, alto, dist, x, y, z] = (trile.enlaces.suyo?.enLaMano ?? EN_LA_MANO)[lado]; return plano(giro, alto, dist, casa.x + x, y, casa.z + z); };
  const enfrente = plano(-14, 14, control.ancho < control.altura ? 1.12 : 0.86, 0, -0.235, -0.38);       // las dos manos y los vasos
  // Hace un cambio de vasos y, al empezar el robo, lleva la cámara a ese plano con el tiempo parado
  const robar = async (de, a, trucos, donde, dentro) => {
    const empieza = new Promise(ok => { trile.alRobar = ok; });
    const cambio = trile.cruzar(de, a, MEZCLA, trucos);
    await empieza;
    trile.lento = QUIETO;
    ui.anunciar('Míralo por detrás', 'A cámara lenta');
    await control.plano(donde, 1.7, 16 * RAD);
    ui.anunciar(...dentro);
    await espera(500);
    trile.lento = LENTO;
    await cambio;
    trile.lento = 1;
  };

  ui.anunciar(`${NOMBRE} hace trampas`, 'Mira cómo roba la bola');
  if (!trile.fuera) trile.ponerBola('A');
  await trile.levantar('A', 2);
  if (trile.fuera) await trile.rodar('A');
  await espera(800);
  await trile.bajar('A', 2);
  await robar('A', 'C', { Right: 'roba' }, plano(-118, 26, 0.39, C.x + 0.01, -0.288, C.z + 0.03), ['Inclina el vaso', 'y saca la bola por detrás']);
  ui.anunciar('Se la guarda en la mano', 'Sujeta con dos dedos doblados');
  await control.plano(enLaMano('Right', C), 1.2);
  await espera(1700);
  const sale = control.plano(enfrente, 1.8, 24 * RAD);
  await espera(850);                              // suelta el vaso cuando la cámara ya se ha apartado de la mano
  await Promise.all([sale, trile.reposo(1.5)]);
  ui.anunciar('Aquí está');
  await trile.mostrar(1.4, ['Right']);

  ui.anunciar('Con la otra mano lo hace distinto', 'No le quites ojo a la bola');
  await trile.levantar('B', 2);
  await trile.rodar('B');
  await espera(500);
  await trile.bajar('B', 2);
  await robar('A', 'B', { Left: 'roba', Right: 'farol' }, plano(118, 26, 0.39, A.x - 0.01, -0.288, A.z + 0.03), ['Deja la bola detrás del vaso']);
  await espera(700);
  ui.anunciar('Y la recoge al soltarlo');
  trile.topeRobo = RECOGE;
  await trile.reposo(1.5);
  ui.anunciar('Ahí la lleva', 'También sujeta con dos dedos doblados');
  await control.plano(enLaMano('Left', A), 1.1);
  await espera(1300);
  ui.anunciar('Dos dedos doblados en cada mano', 'Solo una tiene la bola. Con la otra finge');
  await control.plano(enfrente, 1.7, 42 * RAD);
  await espera(1700);
  const fin = trile.mostrar(1.2);
  await espera(900);
  ui.anunciar('En una estaba la bola', 'En la otra, nada');
  await fin;

  ui.anunciar('Si lo ves, pulsa «¡Trampa!»', 'Arrastra para vigilarlo desde un lado');
  await control.volver(1.2);
  await espera(1300);
}
