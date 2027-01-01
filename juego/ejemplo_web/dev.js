// Panel de pruebas: cambia los números de ajustes.js en marcha y enseña cualquier nivel sin tener que llegar a él.
// Lo que se toca vale solo para el modo de dificultad elegido arriba, menos las invitaciones y el límite de fps, que son iguales en los tres.
// Los cambios duran hasta cerrar la pestaña; para dejarlos fijos, «Copiar configuración» y pegarlo encima de todo ajustes.js.
import { INVITACIONES, IMAGEN } from './ajustes.js';
import { AJUSTES, SORPRESAS, GANCHO, LOGROS, POR_MODO, MODOS, CLAVES, modo } from './dificultad.js';
import { CHAPAS } from './logros.js';
import { EFECTOS, NADA } from './efectos.js';
import { ESTORBOS } from './estorbos.js';
import { NOMBRE, enCorto } from './tema.js';

// clave, nombre, mínimo, máximo, paso y lo que se escribe al lado en ajustes.js
const GRUPOS = {
  'Velocidad': [
    ['velocidad', 'En el nivel 1', 1, 12, 0.25, 'velocidad de la mezcla en el nivel 1'],
    ['porNivel', 'Sube por nivel', 0, 2, 0.05, 'lo que sube en cada nivel'],
    ['maxima', 'Tope', 1, 30, 0.5, 'tope de velocidad para todos los niveles']],
  'Cambios de vasos': [
    ['cambios', 'En el nivel 1', 2, 15, 1, 'cambios de vasos en el nivel 1'],
    ['cambiosPorNivel', 'Suben por nivel', 0, 2, 0.25, 'los que se suman en cada nivel (0.5: uno cada dos niveles)'],
    ['conBola', 'Mueven la bola', 0, 1, 0.05, 'más de esta parte de los cambios mueven la bola']],
  'Engaños': [
    ['trampa', 'Roba la bola', 0, 1, 0.05, 'probabilidad de robar la bola en cada ronda (en la primera, nunca)'],
    ['maximaRobo', 'Tope del robo', 1, 30, 0.5, 'tope de velocidad del gesto de robar; el de fingir lleva el mismo, para que el ritmo no lo delate'],
    ['farol', 'Finge cada mano', 0, 1, 0.05, 'probabilidad de doblar los dedos sin tener nada, cada mano por su cuenta']],
  'Cuándo te invita': [
    ['copaRacha', 'Tras ganar', 0, 10, 1, `rondas ganadas seguidas para que ${NOMBRE} empiece a invitarte`],
    ['copa', 'Te invita', 0, 1, 0.05, 'probabilidad de que te invite en cada ronda, mientras sigas ganando (0: nunca)']],
  'El dinero': [
    ['dinero', 'Empiezas con', 20, 2000, 10, 'doblones con los que empiezas'],
    ['banca', `${NOMBRE} tiene`, 1000, 100000, 1000, `doblones que tiene ${NOMBRE}: si se los ganas todos, has ganado`],
    ['minima', 'Mínima', 5, 200, 5, 'apuesta mínima en el nivel 1'],
    ['minimaSube', 'Sube por nivel', 0, 100, 5, 'lo que sube la mínima en cada nivel'],
    ['tope', 'Tope por ronda', 0, 60, 1, 'lo máximo que puedes jugarte en una ronda: tantas veces la mínima de ese nivel (0: sin tope)'],
    ['pagaTrampa', 'Pillarlo paga', 1, 5, 1, 'por cuánto te paga lo apostado si le pillas la trampa (acertar el vaso paga 1)']],
  'Lo que se le nota': [
    ['habla', 'Habla', 0, 1, 0.05, `cuánto habla ${NOMBRE} (0: nada; 1: siempre que puede)`],
    ['loro', 'El loro', 0, 1, 0.05, 'cuánto habla el loro (0: nada, salvo en la repetición; 1: siempre que puede)'],
    ['delata', 'Mira la bola', 0, 1, 0.05, 'probabilidad de que, al robar la bola, se le vayan los ojos a esa mano'],
    ['despista', 'Mira por mirar', 0, 1, 0.05, 'probabilidad de que se mire una mano sin tener nada, en cada mezcla']],
  'Repetición al perder': [
    ['repite', 'Cuántas veces', 0, 1, 0.05, 'probabilidad de que se repita la jugada al perder (0: nunca)']],
};
// En qué pestaña va cada grupo, si no es en la de dificultad
const EN = { 'Cuándo te invita': 'invitaciones', 'El dinero': 'apuestas', 'Lo que se le nota': 'quien', 'Repetición al perder': 'quien' };
// Lo mismo para cada cosa a la que invita, con la unidad al final
const DE_CADA_UNA = {
  'Reglas': [
    ['sale', 'Cuánto sale', 0, 1, 0.05, 'cuánto sale, comparada con las demás (0: nunca)', '%'],
    ['fuerza', 'La primera', 0, 1, 0.05, 'cuánto pega si es la primera de la racha (0 a 1)', '%'],
    ['sube', 'Cada una más', 0, 0.5, 0.05, 'lo que pega de más por cada una que ya lleves en esa racha', '%'],
    ['rondas', 'Rondas que dura', 1, 5, 1, 'rondas que dura', ''],
    ['comodines', 'Comodines', 0, 3, 1, 'los que te llevas al ganarlas', ''],
    ['paga', 'Paga', 1, 5, 1, 'por cuánto se multiplica lo que ganas mientras dura', ' ×']],
  'Movimiento': [
    ['ritmo', 'Ritmo', 0.2, 3, 0.1, 'a qué velocidad se mueve el efecto (1: normal)', '%'],
    ['balanceo', 'Balanceo', 0, 3, 0.1, 'cuánto se balancea todo', '%'],
    ['vueltas', 'Vueltas', 0, 360, 10, 'grados que llega a girar la sala (180: boca abajo)', '°'],
    ['temblor', 'Temblor', 0, 3, 0.1, 'cuánto tiembla el pulso', '%'],
    ['latido', 'Latido', 0, 3, 0.1, 'cuánto late la vista, como un corazón', '%'],
    ['ondas', 'Ondas', 0, 2, 0.1, 'cuánto respira y se ondula la mesa', '%']],
  'Vista': [
    ['doble', 'Ve doble', 0, 1, 0.05, 'cuánto se separan las copias al ver doble', '%'],
    ['copias', 'Copias', 2, 3, 1, '2, ves doble; 3, ves triple', ''],
    ['fantasmas', 'Vasos fantasma', 0, 2, 0.1, 'cuánto salen vasos que no existen', '%'],
    ['borroso', 'Borroso', 0, 2, 0.1, 'cuánto se emborronan los bordes; a partir de 0.6, también el centro', '%'],
    ['rastro', 'Rastro', 0, 0.5, 0.02, 'segundos que tarda en borrarse lo que se mueve', ' s'],
    ['tirones', 'Tirones', 0, 2, 0.1, 'cuánto se para la imagen entre tirón y tirón', '%'],
    ['tunel', 'Túnel', 0, 1, 0.05, 'cuánto se oscurecen los lados', '%'],
    ['sueno', 'Sueño', 0, 1.5, 0.05, 'cuánto se cierran los ojos', '%']],
  'Color': [
    ['colores', 'Colores', 0, 2, 0.1, 'cuánto giran los colores', '%'],
    ['verde', 'Verde', 0, 1, 0.05, 'cuánto se tiñe todo de verde', '%'],
    ['luz', 'Deslumbra', 0, 2, 0.1, 'cuánto deslumbra la luz', '%'],
    ['gris', 'Gris', 0, 1, 0.05, 'cuánto se apagan los colores', '%']],
};
// Y para cada sorpresa
const CUANTO = [
  ['desde', 'Desde el nivel', 1, 20, 1, 'nivel en el que empieza', ''],
  ['sale', 'Cuánto sale', 0, 1, 0.05, 'probabilidad de que pase en cada ronda (0: nunca)', '%'],
  ['fuerza', 'Cuánto estorba', 0, 1, 0.05, 'cuánto estorba en ese nivel (0 a 1)', '%'],
  ['sube', 'Más por nivel', 0, 0.3, 0.01, 'lo que estorba de más en cada nivel siguiente', '%']];
const DE_SORPRESA = {
  mirones: [...CUANTO,
    ['dos', 'Dos, desde el', 1, 20, 1, 'nivel desde el que vienen de dos en dos', ''],
    ['queda', 'Se quedan', 0.5, 4, 0.1, 'segundos que se queda cada uno', ' s']],
  vaho: [...CUANTO,
    ['seca', 'Vuelve el vaho', 1, 12, 0.5, 'segundos que tarda en volver a empañarse lo que limpias', ' s']],
};
// Para la gente que se acerca a chivarte dónde está
const DE_GANCHO = [
  ['desde', 'Desde el nivel', 1, 20, 1, 'nivel en el que empieza', ''],
  ['sale', 'Cuánto viene', 0, 1, 0.05, 'probabilidad de que venga alguien en cada ronda (0: nunca)', '%'],
  ['acierta', 'Acierta el bueno', 0, 1, 0.05, `cuántas veces acierta quien no va con ${NOMBRE}`, '%'],
  ['miente', 'Miente el gancho', 0, 1, 0.05, 'cuántas veces miente quien va con él si apuestas poco; si te juegas todo lo que puedes, siempre', '%'],
  ['delata', 'Se le nota', 0, 1, 0.05, `cuántas veces se le nota en la cara a ${NOMBRE} si es de los suyos o no`, '%']];
// Para los logros que llevan número
const DE_LOGROS = [
  ['seguidas', 'Buen ojo', 2, 12, 1, 'rondas ganadas seguidas para «Buen ojo»', ''],
  ['todo', 'Todo o nada', 50, 5000, 50, 'doblones, como poco, que tienes que jugarte en «Todo o nada»', ' €'],
  ['golpe', 'Pelotazo', 100, 10000, 100, 'doblones que hay que ganar en una ronda para «Pelotazo»', ' €'],
  ['tragos', 'Barra libre', 1, 6, 1, 'lo que hay que llevar tomado en la misma racha para «Barra libre»', ''],
  ['nivel', 'Parroquiano', 2, 30, 1, 'nivel al que hay que llegar para «Parroquiano»', ''],
  ['hondo', 'Remonta desde', 5, 95, 5, 'doblones a los que hay que bajar, o menos, para «Remontada»', ' €'],
  ['remonta', 'Remonta hasta', 100, 5000, 50, 'y doblones a los que hay que llegar después', ' €']];
// Lo que cuesta dibujarlo. De 10 en 10: con menos de 10 fps, el juego iría a cámara lenta
const DE_IMAGEN = [
  ['fps', 'Límite de fps', 0, 240, 10, 'fotogramas por segundo, como mucho (0: sin límite)', '']];
// Lo que se le puede pedir a Barbabola en su pestaña, y al loro
const GESTOS = { hacer: { rie: 'Reír', guino: 'Guiño', susto: 'Susto', niega: 'Negar', asiente: 'Asentir', encoge: 'Encogerse', resopla: 'Resoplar' }, poner: { pillo: 'Pillo', contento: 'Contento', enfadado: 'Enfadado', preocupado: 'Preocupado', desconfiado: 'Desconfiado', sorprendido: 'Sorprendido', hundido: 'Hundido' },
  hablar: { saluda: 'Saluda', todo: 'Te lo juegas todo', mezcla: 'Mezcla', magia: 'Te la ha robado', pillado: 'Lo pillas', teVasRico: 'Te vas rico' },
  loro: { ladea: 'Ladea la cabeza', acicala: 'Se acicala', pasito: 'Da un pasito', sacude: 'Se sacude', aletea: 'Aletea', grazna: 'Grazna', baila: 'Baila', habla: 'Habla', catalejo: 'El catalejo' } };
const JUGADAS = { Right: 'Roba con la derecha', Left: 'Roba con la izquierda', despiste: 'Cambio de vaso', farol: 'Solo finge' };
const FICHAS = { dificultad: 'Dificultad', apuestas: 'Apuestas', gancho: 'Gancho', quien: NOMBRE, invitaciones: 'Invitaciones', sorpresas: 'Sorpresas', efectos: 'Efectos', logros: 'Logros' };
// La pestaña «Efectos», en dos tandas
const TANDAS = { sin: 'Sin marear', resto: 'Bebidas y bar' }, tandaDe = k => k in ESTORBOS ? 'sin' : 'resto';
const CAMPOS = Object.values(GRUPOS).flat(), MANDOS = Object.values(DE_CADA_UNA).flat(), NIVELES = 20;
const segundos = (cambios, v) => 0.6 + 4.35 * cambios / v;       // medido: del primer cambio a la pregunta
const FABRICA = structuredClone(POR_MODO), DE_FABRICA = structuredClone(INVITACIONES), IMAGEN_DE_FABRICA = structuredClone(IMAGEN);
const escribe = (n, unidad = '') => unidad === '%' ? `${Math.round(n * 100)} %` : unidad === ' €' ? enCorto(n) : String(n).replace('.', ',') + unidad;
const tocados = (campos, ahora, antes) => Object.fromEntries(campos.map(([k]) => [k, ahora[k]]).filter(([k, n]) => n !== antes[k]));
// Un número de cada modo, como va en ajustes.js: uno solo si es el mismo en los tres
const los3 = lee => { const n = CLAVES.map(m => lee(POR_MODO[m])); return n.every(x => x === n[0]) ? n[0] : `[${n.join(', ')}]`; };

// ajustes.js entero, con los números de ahora. puestos: los efectos encendidos en el panel, que no van en el juego pero así quedan apuntados
const archivo = puestos => `// Los números que se pueden tocar. El panel de pruebas (tecla D, o #dev al final de la dirección y el botón «Pruebas») los cambia en marcha y copia este archivo entero con los nuevos.
export const DEV = true;     // panel de pruebas; ponlo en false antes de publicar el juego

// Donde hay un número, vale para los tres modos de dificultad. Donde hay tres, son [fácil, medio, difícil]
export const AJUSTES = {
${CAMPOS.map(([k, , , , , nota]) => `  ${k}: ${los3(m => m.ajustes[k])},`.padEnd(38) + '// ' + nota).join('\n')}
};

// A lo que invita Barbabola, cada cosa con sus números, iguales en los tres modos. Si falta alguno de los de cómo se ve, es que no hace nada:
${MANDOS.map(([k, , , , , nota]) => `//   ${k.padEnd(11)}${nota}`).join('\n')}
export const INVITACIONES = {
${Object.entries(INVITACIONES).map(([k, b]) => `  ${k}: { ${MANDOS.filter(([m]) => b[m] !== NADA[m]).map(([m]) => `${m}: ${b[m]}`).join(', ')} },`).join('\n')}
};

// Lo que pasa sin que nadie te pregunte: mirones mientras mezcla, o las gafas empañadas desde antes de enseñar la bola. Como mucho una cosa por ronda, y ninguna si llevas algo bebido:
${[...new Map(Object.values(DE_SORPRESA).flat().map(([k, , , , , nota]) => [k, `//   ${k.padEnd(11)}${nota}`])).values()].join('\n')}
export const SORPRESAS = {
${Object.entries(DE_SORPRESA).map(([k, campos]) => `  ${k}: { ${campos.map(([m]) => `${m}: ${los3(o => o.sorpresas[k][m])}`).join(', ')} },`).join('\n')}
};

// La gente que se acerca, cuando ya ha acabado de mezclar, a decirte dónde está la bola. En cada partida hay tres, y uno o dos van con Barbabola:
${DE_GANCHO.map(([k, , , , , nota]) => `//   ${k.padEnd(11)}${nota}`).join('\n')}
export const GANCHO = { ${DE_GANCHO.map(([k]) => `${k}: ${los3(m => m.gancho[k])}`).join(', ')} };

// Lo que hay que hacer para ganar los logros que llevan número (todos están en logros.js):
${DE_LOGROS.map(([k, , , , , nota]) => `//   ${k.padEnd(11)}${nota}`).join('\n')}
export const LOGROS = { ${DE_LOGROS.map(([k]) => `${k}: ${los3(m => m.logros[k])}`).join(', ')} };

// Lo que cuesta dibujarlo, igual en los tres modos:
${DE_IMAGEN.map(([k, , , , , nota]) => `//   ${k.padEnd(11)}${nota}`).join('\n')}
export const IMAGEN = { ${DE_IMAGEN.map(([k]) => `${k}: ${IMAGEN[k]}`).join(', ')} };
${puestos.length ? `\n// Efectos encendidos en el panel: ${puestos.map(([k, f]) => `${k} ${f}`).join(', ')}\n` : ''}`;

const ESTILO = `
#dev{position:fixed;z-index:3;right:var(--margen);top:calc(var(--margen) * .8 + 84px);width:326px;max-width:calc(100vw - 2 * var(--margen));max-height:calc(100dvh - var(--margen) * .8 - 96px);overflow:auto;scroll-padding-bottom:60px;scrollbar-width:thin;scrollbar-color:#3d5a5e transparent;
  padding:9px 16px 11px;border-radius:14px;background:#12262af2;box-shadow:0 18px 44px #000a;font-size:16px}
#dev header{display:flex;justify-content:space-between;align-items:center}
#dev h2{margin:0;font-size:21px}#dev h3{margin:9px 0 0;font-size:16px;color:#ffd98a}
body:has(#dev:not([hidden])){--derecha:calc(var(--margen) * 1.6 + 326px)}      /* los botones de la partida, al lado del panel */
#dev .suelto{border:0;background:none;padding:4px 8px;font-size:16px;color:var(--humo)}#dev .suelto:hover{color:var(--marfil)}#dev .tutorial{margin-left:auto}#dev .cerrar{margin-right:-8px}
#dev label:has([data-ancha]){grid-template-columns:1fr 92px 68px}
#dev label{display:grid;grid-template-columns:1fr 100px 42px;gap:8px;align-items:center;min-height:25px;line-height:1.1}
#dev input{width:100%;height:25px}
#dev output{text-align:right;font-weight:700;font-variant-numeric:tabular-nums}
#dev p{margin:2px 0 8px;color:var(--humo);line-height:1.35}#dev p b{color:var(--marfil)}
#dev .fila{display:flex;gap:10px}
#dev .fila button{flex:1;border:0;border-radius:9px;padding:8px;font-weight:700;background:#24454b;color:var(--marfil)}#dev .fila button:hover{background:#2f5960}
#dev .otra{margin-top:8px}#dev .fila .ver{background:var(--laton);color:#20170a}#dev .fila .ver:hover{background:#e6b75f}
#dev section{margin-top:8px}#dev section>.fila{margin-top:8px}#dev h3:first-child{margin-top:0}#dev section>.fila:first-child{margin-top:0}
#dev .fichas{border-bottom:1px solid #2f5960;gap:0;margin-top:9px;display:grid;grid-template-columns:repeat(12,1fr)}#dev .fichas button{grid-column:span 3}#dev .fichas button:nth-child(5){grid-column:span 4}#dev .fichas button:nth-child(8){grid-column:span 2}#dev h3+.vasos{margin-top:5px}
#dev .fichas button{background:none;border-radius:0;padding:6px 1px;font-size:15px;color:var(--humo);border-bottom:3px solid transparent}#dev .fichas button:hover{background:none;color:var(--marfil)}
#dev .fichas [aria-selected=true]{color:var(--marfil);border-color:var(--laton)}
#dev .vasos{margin-top:9px;gap:6px;flex-wrap:wrap}#dev .vasos button{flex:1 0 auto;padding:6px 8px;background:none;box-shadow:inset 0 0 0 1px #2f5960;color:var(--humo)}#dev .vasos [aria-pressed=true]{background:#2f5960;color:#ffd98a}
#dev .nivel-dev{margin-top:7px}#dev .imagen-dev{margin-top:6px}
#dev .resumen{margin:7px 0 0}#dev [data-mandos]{margin-top:9px}
#dev footer{position:sticky;bottom:-11px;margin:10px -16px -11px;padding:9px 16px 11px;background:#12262a;box-shadow:0 -6px 14px #0005}#dev footer .copiar{flex:2}
#dev .efecto{border:0;background:none;padding:0;text-align:left;font-size:16px}#dev .efecto.puesto{color:#ffd98a;font-weight:700}
#dev .arriba{position:sticky;top:-9px;z-index:1;margin:0 -16px;padding:1px 16px 9px;background:#12262a}
#dev .nota{min-height:2.7em;margin:8px 0}
#dev input{touch-action:pan-y}      /* con el dedo de arriba abajo se pasa el panel, no la barra */
@media (pointer:coarse){#dev label{min-height:38px}#dev input{height:38px}#dev .suelto{padding:10px}#dev :is(.fichas,.vasos) button{padding-block:10px}#dev .efecto{min-height:38px}}
/* en vertical, la mitad de abajo; la imagen sube (Camara.tapado) para que se vea la mesa */
@media (max-aspect-ratio:4/5){#dev{left:0;right:0;top:auto;bottom:0;width:auto;max-width:none;height:50dvh;max-height:none;padding-bottom:max(11px,env(safe-area-inset-bottom));border-radius:16px 16px 0 0;box-shadow:0 -10px 34px #000a;overscroll-behavior:contain}
  body:has(#dev:not([hidden])){--derecha:var(--margen)}}
@media (max-height:520px) and (min-aspect-ratio:4/5){#dev{top:calc(var(--margen) * .8 + 54px);max-height:calc(100dvh - var(--margen) * .8 - 62px)}#dev footer{position:static}}`;

// juego: { efectos, efecto(clave, fuerza), velocidad(nivel), cambios(nivel), robo(nivel), minima(nivel), tope(nivel), ver(nivel, sorpresa), parar(), jugar(nivel), invitar(nivel, cual),
//          sorprender(nivel, clave), estorba(clave, nivel), retocar(), repetir(clave), tutorial(), nivel(n), jugada(nivel, cual), chivar(nivel), compinches(),
//          tapar({ abajo, lado }), modo(clave), preguntar(), logro(nivel, clave), coleccion(), ganar(nivel),
//          quien: { hacer(movimiento), poner(cara), hablar(tema), loro(gesto) } }
export class Dev {
  constructor(juego) {
    this.juego = juego;
    this.nivel = 1;
    this.viendo = false;                     // true, o la sorpresa que se está viendo
    const g = this.lee();
    for (const m of CLAVES) {
      const { ajustes, sorpresas, gancho, logros } = POR_MODO[m], suyo = g.modos?.[m] ?? {};
      for (const [k] of CAMPOS) if (Number.isFinite(suyo.ajustes?.[k])) ajustes[k] = suyo.ajustes[k];
      for (const s in sorpresas) for (const [k] of DE_SORPRESA[s]) if (Number.isFinite(suyo.sorpresas?.[s]?.[k])) sorpresas[s][k] = suyo.sorpresas[s][k];
      for (const [k] of DE_GANCHO) if (Number.isFinite(suyo.gancho?.[k])) gancho[k] = suyo.gancho[k];
      for (const [k] of DE_LOGROS) if (Number.isFinite(suyo.logros?.[k])) logros[k] = suyo.logros[k];
    }
    for (const b in INVITACIONES) for (const [k] of MANDOS) if (Number.isFinite(g.bebidas?.[b]?.[k])) INVITACIONES[b][k] = g.bebidas[b][k];
    for (const [k] of DE_IMAGEN) if (Number.isFinite(g.imagen?.[k])) IMAGEN[k] = g.imagen[k];
    this.cual = g.cual in INVITACIONES ? g.cual : Object.keys(INVITACIONES)[0];
    this.sorpresa = g.sorpresa in SORPRESAS ? g.sorpresa : Object.keys(SORPRESAS)[0];
    document.head.append(Object.assign(document.createElement('style'), { textContent: ESTILO }));
    const p = this.panel = Object.assign(document.createElement('aside'), { id: 'dev', hidden: !g.abierto });
    p.setAttribute('aria-label', 'Panel de pruebas');
    p.innerHTML = `<header><h2>Pruebas</h2><button class="suelto tutorial">Tutorial</button><button class="suelto cerrar">Cerrar<span class="raton"> (D)</span></button></header>
      <div class="fila vasos modos-dev">${CLAVES.map(m => `<button data-modo="${m}">${MODOS[m].nombre}</button>`).join('')}</div>
      <div class="nivel-dev"></div><p></p>
      <div class="fila"><button class="ver"></button><button class="jugar">Jugar este nivel</button></div>
      <div class="fila otra"><button class="ganar">Simular una victoria</button></div>
      <div class="imagen-dev"></div>
      <div class="fila fichas" role="tablist">${Object.entries(FICHAS).map(([k, nombre]) => `<button role="tab" data-ficha="${k}">${nombre}</button>`).join('')}</div>
      <section class="dificultad"><div class="fila"><button class="preguntar">Ver la pregunta del principio</button></div></section>
      <section class="apuestas"><p class="resumen"></p></section>
      <section class="gancho"><p class="resumen"></p><div class="fila"><button class="viene">Que venga alguien</button></div></section>
      <section class="quien">${Object.entries({ 'Que haga': 'hacer', 'Que ponga cara de': 'poner', 'Que diga algo': 'hablar', 'El loro': 'loro' }).map(([t, que]) => `<h3>${t}</h3><div class="fila vasos">${Object.entries(GESTOS[que]).map(([k, nombre]) => `<button data-quien="${que}" data-que="${k}">${nombre}</button>`).join('')}</div>`).join('')}
        <h3>Ver una repetición</h3><div class="fila vasos">${Object.entries(JUGADAS).map(([k, nombre]) => `<button data-jugada="${k}">${nombre}</button>`).join('')}</div></section>
      <section class="invitaciones"><div class="fila vasos">${Object.keys(INVITACIONES).map(k => `<button data-cual="${k}">${EFECTOS[k].nombre}</button>`).join('')}</div><p class="resumen"></p>
        <div class="fila"><button class="probar"></button><button class="invita">Que me invite</button></div></section>
      <section class="sorpresas"><div class="fila vasos">${Object.keys(SORPRESAS).map(k => `<button data-sorpresa="${k}">${EFECTOS[k].nombre}</button>`).join('')}</div><p class="resumen"></p>
        <div class="fila"><button class="mirar"></button><button class="sorprende">Jugar con esto</button></div>${Object.keys(SORPRESAS).map(k => `<div data-mandos="${k}"></div>`).join('')}
        <div class="fila"><button class="repetir">Volver a explicarla</button></div></section>
      <section class="efectos"><div class="arriba"><div class="fila vasos">${Object.entries(TANDAS).map(([t, nombre]) => `<button data-tanda="${t}">${nombre}</button>`).join('')}</div>
        <p class="nota"></p><div class="fila"><button class="quitar">Quitar todos</button><button class="otro">Ver el siguiente</button></div></div>${Object.keys(TANDAS).map(t => `<div data-lista="${t}"></div>`).join('')}</section>
      <section class="logros"><h3>Ver cómo sale</h3><div class="fila vasos">${Object.entries(CHAPAS).map(([k, { nombre }]) => `<button data-logro="${k}">${nombre}</button>`).join('')}</div>
        <p class="resumen">Empieza una partida de prueba con ese logro recién ganado, para verlo y plantarte. No se guarda.</p><div class="fila"><button class="coleccion">Ver la colección entera</button></div></section>
      <footer class="fila"><button class="copiar">Copiar configuración</button><button class="restaurar">Restaurar</button></footer>`;
    document.body.append(p);
    const $ = s => p.querySelector(s);
    this.barras = [];
    $('.nivel-dev').append(this.barra('Nivel', 1, NIVELES, 1, '', () => this.nivel, n => { this.nivel = n; if (this.viendo) juego.nivel(n); }));
    $('.imagen-dev').append(...DE_IMAGEN.map(([k, nombre, min, max, paso, nota, unidad]) => Object.assign(this.barra(nombre, min, max, paso, unidad, () => IMAGEN[k], n => { IMAGEN[k] = n; }), { title: nota })));
    const grupo = (titulo, barras) => [Object.assign(document.createElement('h3'), { textContent: titulo }), ...barras];
    for (const [titulo, campos] of Object.entries(GRUPOS)) {
      const euros = titulo === 'El dinero', barras = grupo(titulo, campos.map(([k, nombre, min, max, paso]) => this.barra(nombre, min, max, paso, euros ? ['tope', 'pagaTrampa'].includes(k) ? ' ×' : ' €' : max <= 1 ? '%' : '', () => AJUSTES[k], n => { AJUSTES[k] = n; })));
      if (EN[titulo]) $('.' + EN[titulo]).prepend(...barras); else $('.preguntar').parentElement.before(...barras);
    }
    $('.gancho').prepend(...grupo('Quien te lo chiva', DE_GANCHO.map(([k, nombre, min, max, paso, , unidad]) => this.barra(nombre, min, max, paso, unidad, () => GANCHO[k], n => { GANCHO[k] = n; }))));
    $('.logros').prepend(...grupo('Lo que hay que hacer', DE_LOGROS.map(([k, nombre, min, max, paso, , unidad]) => this.barra(nombre, min, max, paso, unidad, () => LOGROS[k], n => { LOGROS[k] = n; }))));
    for (const b of p.querySelectorAll('[data-logro]')) b.onclick = () => juego.logro(this.nivel, b.dataset.logro);
    $('.coleccion').onclick = () => juego.coleccion();
    for (const b of p.querySelectorAll('[data-modo]')) b.onclick = () => juego.modo(b.dataset.modo);
    $('.preguntar').onclick = () => juego.preguntar();
    $('.viene').onclick = () => juego.chivar(this.nivel);
    for (const b of p.querySelectorAll('[data-quien]')) b.onclick = () => juego.quien[b.dataset.quien](b.dataset.que);
    for (const b of p.querySelectorAll('[data-jugada]')) b.onclick = () => juego.jugada(this.nivel, b.dataset.jugada);
    this.montarEfectos(g.efectos ?? {});
    for (const [titulo, campos] of Object.entries(DE_CADA_UNA)) $('.invitaciones').append(...grupo(titulo, campos.map(([k, nombre, min, max, paso, , unidad]) =>
      this.barra(nombre, min, max, paso, unidad, () => INVITACIONES[this.cual][k], n => { INVITACIONES[this.cual][k] = n; if (this.probando) this.probar(true); }))));
    for (const s in SORPRESAS) $(`[data-mandos=${s}]`).append(...DE_SORPRESA[s].map(([k, nombre, min, max, paso, , unidad]) =>
      this.barra(nombre, min, max, paso, unidad, () => SORPRESAS[s][k], n => { SORPRESAS[s][k] = n; juego.retocar(); })));
    for (const b of p.querySelectorAll('[data-sorpresa]')) b.onclick = () => {
      this.sorpresa = b.dataset.sorpresa;
      if (typeof this.viendo === 'string') juego.ver(this.nivel, this.sorpresa);
      this.pinta(); this.guarda();
    };
    $('.mirar').onclick = () => { if (this.viendo === this.sorpresa) juego.parar(); else juego.ver(this.nivel, this.sorpresa); };
    $('.sorprende').onclick = () => juego.sorprender(this.nivel, this.sorpresa);
    $('.repetir').onclick = e => {
      const b = e.currentTarget;
      juego.repetir(this.sorpresa);
      b.textContent = 'La próxima vez se explica';
      setTimeout(() => { b.textContent = 'Volver a explicarla'; }, 1600);
    };
    for (const b of p.querySelectorAll('[data-cual]')) b.onclick = () => {      // si se estaba viendo el efecto de una, pasa a verse el de la otra
      const si = this.probando;
      if (si) this.probar(false);
      this.cual = b.dataset.cual;
      if (si) this.probar(true);
      this.pinta(); this.guarda();
    };
    this.ficha = g.ficha in FICHAS ? g.ficha : 'dificultad';
    this.tanda = g.tanda in TANDAS ? g.tanda : 'sin';
    for (const b of p.querySelectorAll('[data-ficha]')) b.onclick = () => { this.ficha = b.dataset.ficha; this.pinta(); this.guarda(); };
    $('.cerrar').onclick = () => this.abrir(false);
    $('.ver').onclick = () => { if (this.viendo) this.juego.parar(); else this.juego.ver(this.nivel); };
    $('.probar').onclick = () => { this.probar(!this.probando); this.pinta(); this.guarda(); };
    $('.invita').onclick = () => { this.probar(false); this.pinta(); this.guarda(); juego.invitar(this.nivel, this.cual); };
    $('.tutorial').onclick = () => juego.tutorial();
    $('.jugar').onclick = () => juego.jugar(this.nivel);
    $('.ganar').onclick = () => juego.ganar(this.nivel);
    $('.restaurar').onclick = () => { for (const m of CLAVES) { const { ajustes, sorpresas, gancho, logros } = POR_MODO[m], f = FABRICA[m]; Object.assign(ajustes, f.ajustes); for (const s in sorpresas) Object.assign(sorpresas[s], f.sorpresas[s]); Object.assign(gancho, f.gancho); Object.assign(logros, f.logros); } for (const b in INVITACIONES) Object.assign(INVITACIONES[b], DE_FABRICA[b]); Object.assign(IMAGEN, IMAGEN_DE_FABRICA); if (this.probando) this.probar(true); juego.retocar(); this.pinta(); this.guarda(); };
    $('.copiar').onclick = async e => {
      const b = e.currentTarget;
      b.textContent = await this.copia(archivo(Object.entries(juego.efectos.fuerza).filter(([k, f]) => f && !(k in INVITACIONES)))) ? 'Copiada' : 'No se ha podido';
      setTimeout(() => { b.textContent = 'Copiar configuración'; }, 1600);
    };
    this.pinta();
    // En un móvil tapa la mesa, por abajo o por la derecha: se avisa de cuánto. En una pantalla grande cabe al lado
    const mide = () => {
      const { width, left, top } = p.getBoundingClientRect(), abajo = width >= innerWidth - 1;
      juego.tapar({ abajo: abajo ? Math.round(innerHeight - top) : 0, lado: width && !abajo && innerHeight <= 520 ? Math.round(innerWidth - left) : 0 });
    };
    new ResizeObserver(mide).observe(p);
    addEventListener('resize', mide);
  }

  // Ver el efecto de la elegida, con la fuerza de la primera
  get probando() { return this.juego.efectos.fuerza[this.cual] > 0; }
  probar(si) { this.juego.efecto(this.cual, si ? Math.max(INVITACIONES[this.cual].fuerza, 0.01) : 0); }

  get deInvitaciones() { return Object.fromEntries(Object.keys(INVITACIONES).map(b => [b, tocados(MANDOS, INVITACIONES[b], DE_FABRICA[b])])); }
  get deModos() {
    return Object.fromEntries(CLAVES.map(m => {
      const a = POR_MODO[m], f = FABRICA[m];
      return [m, { ajustes: tocados(CAMPOS, a.ajustes, f.ajustes), sorpresas: Object.fromEntries(Object.keys(DE_SORPRESA).map(s => [s, tocados(DE_SORPRESA[s], a.sorpresas[s], f.sorpresas[s])])), gancho: tocados(DE_GANCHO, a.gancho, f.gancho), logros: tocados(DE_LOGROS, a.logros, f.logros) }];
    }));
  }
  get cambiado() { return [...Object.values(this.deInvitaciones), ...Object.values(this.deModos).flatMap(m => [m.ajustes, m.gancho, m.logros, ...Object.values(m.sorpresas)])].some(o => Object.keys(o).length); }
  lee() { try { return JSON.parse(sessionStorage.getItem('trile.pruebas')) ?? {}; } catch { return {}; } }
  guarda() {                               // solo lo que se ha tocado: lo demás sigue siempre a ajustes.js
    try { sessionStorage.setItem('trile.pruebas', JSON.stringify({ modos: this.deModos, bebidas: this.deInvitaciones, imagen: tocados(DE_IMAGEN, IMAGEN, IMAGEN_DE_FABRICA), cual: this.cual, sorpresa: this.sorpresa, efectos: this.juego.efectos.fuerza, ficha: this.ficha, tanda: this.tanda, abierto: !this.panel.hidden })); } catch { /* sin almacenamiento */ }
  }

  // Una barra por efecto. Pulsar el nombre lo pone al 70 % o lo quita; «Ver el siguiente» los va enseñando de uno en uno
  montarEfectos(guardados) {
    const { fuerza } = this.juego.efectos, seccion = this.panel.querySelector('.efectos'), nota = seccion.querySelector('.nota');
    const PISTA = 'Pulsa un nombre o mueve su barra. Se pueden mezclar, y se van mientras eliges vaso.';
    let grupo = '';
    nota.textContent = PISTA;
    for (const [k, e] of Object.entries(EFECTOS)) {
      const pon = f => { this.juego.efecto(k, f); nota.textContent = e.nota; }, lista = seccion.querySelector(`[data-lista=${tandaDe(k)}]`);
      if (guardados[k] > 0 && guardados[k] <= 1) this.juego.efectos.poner(k, guardados[k]);
      if (e.grupo !== grupo) lista.append(Object.assign(document.createElement('h3'), { textContent: grupo = e.grupo }));
      const fila = this.barra(e.nombre, 0, 1, 0.05, '%', () => fuerza[k], pon), b = Object.assign(document.createElement('button'), { className: 'efecto', textContent: e.nombre, title: e.nota });
      b.onclick = ev => { ev.preventDefault(); pon(fuerza[k] ? 0 : 0.7); this.pinta(); this.guarda(); };
      fila.querySelector('input').setAttribute('aria-label', e.nombre);
      fila.firstChild.replaceWith(b);
      this.barras.push(() => b.classList.toggle('puesto', fuerza[k] > 0));
      lista.append(fila);
    }
    const quitar = () => { for (const k in fuerza) this.juego.efecto(k, 0); nota.textContent = PISTA; this.pinta(); this.guarda(); };
    seccion.querySelector('.quitar').onclick = quitar;
    seccion.querySelector('.otro').onclick = () => {
      const de = Object.keys(EFECTOS).filter(k => tandaDe(k) === this.tanda), k = de[(de.findLastIndex(k => fuerza[k] > 0) + 1) % de.length];
      quitar();
      this.juego.efecto(k, 0.7); nota.textContent = EFECTOS[k].nota; this.pinta(); this.guarda();
    };
    for (const b of seccion.querySelectorAll('[data-tanda]')) b.onclick = () => { this.tanda = b.dataset.tanda; this.pinta(); this.guarda(); };
  }

  abrir(si = this.panel.hidden) { this.panel.hidden = !si; this.guarda(); }
  mirando(si, sorpresa) { this.viendo = si && (sorpresa ?? true); this.pinta(); }

  barra(nombre, min, max, paso, unidad, lee, pon) {
    const l = document.createElement('label'), b = Object.assign(document.createElement('input'), { type: 'range', min, max, step: paso }), o = document.createElement('output');
    l.append(nombre, b, o);
    if (unidad === ' €') b.dataset.ancha = '';
    b.oninput = () => { pon(Number(b.value)); this.pinta(); this.guarda(); };
    // Si el dedo iba a pasar el panel, y no a mover la barra, el número vuelve a como estaba
    let antes;
    b.onpointerdown = () => { antes = b.value; };
    b.onpointercancel = () => { if (b.value !== antes) { b.value = antes; b.oninput(); } };
    this.barras.push(() => { b.value = lee(); b.style.setProperty('--v', (lee() - min) / (max - min)); o.textContent = escribe(lee(), unidad); });
    return l;
  }

  pinta() {
    for (const pinta of this.barras) pinta();
    for (const b of this.panel.querySelectorAll('[data-modo]')) b.setAttribute('aria-pressed', String(b.dataset.modo === modo));
    for (const b of this.panel.querySelectorAll('[data-ficha]')) b.setAttribute('aria-selected', String(b.dataset.ficha === this.ficha));
    for (const s of this.panel.querySelectorAll('section')) s.hidden = s.className !== this.ficha;
    for (const b of this.panel.querySelectorAll('[data-cual]')) b.setAttribute('aria-pressed', String(b.dataset.cual === this.cual));
    for (const b of this.panel.querySelectorAll('[data-tanda]')) {
      const puestos = Object.entries(this.juego.efectos.fuerza).filter(([k, f]) => f && tandaDe(k) === b.dataset.tanda).length;
      b.setAttribute('aria-pressed', String(b.dataset.tanda === this.tanda));
      b.textContent = TANDAS[b.dataset.tanda] + (puestos ? ` (${puestos})` : '');
    }
    for (const l of this.panel.querySelectorAll('[data-lista]')) l.hidden = l.dataset.lista !== this.tanda;
    const { sale, fuerza, sube } = INVITACIONES[this.cual], total = Object.values(INVITACIONES).reduce((s, b) => s + b.sale, 0), pegan = [fuerza];
    while (sube && pegan.at(-1) < 1 && pegan.length < 5) pegan.push(Math.min(pegan.at(-1) + sube, 1));
    this.panel.querySelector('.invitaciones .resumen').innerHTML = `${sale ? `Sale en el <b>${escribe(sale / total, '%')}</b> de las veces` : 'No sale nunca'}<br>Seguidas: <b>${pegan.map(f => Math.round(f * 100)).join(', ')} %</b>`;
    this.panel.querySelector('.probar').textContent = this.probando ? 'Quitar el efecto' : 'Ver el efecto';
    for (const b of this.panel.querySelectorAll('[data-sorpresa]')) b.setAttribute('aria-pressed', String(b.dataset.sorpresa === this.sorpresa));
    for (const l of this.panel.querySelectorAll('[data-mandos]')) l.hidden = l.dataset.mandos !== this.sorpresa;
    const s = SORPRESAS[this.sorpresa], estorba = n => this.juego.estorba(this.sorpresa, n), lleno = s.fuerza >= 1 ? s.desde : s.sube ? s.desde + Math.ceil((1 - s.fuerza) / s.sube - 1e-9) : 0;
    this.panel.querySelector('.sorpresas .resumen').innerHTML = `En el nivel <b>${this.nivel}</b> ${this.nivel < s.desde ? `no sale: empieza en el <b>${s.desde}</b>` : `estorba un <b>${escribe(estorba(this.nivel), '%')}</b>${this.nivel >= s.dos ? ', de dos en dos' : ''}`}<br>${lleno ? `Al 100 % en el nivel <b>${lleno}</b>` : 'Estorba siempre lo mismo'}`;
    this.panel.querySelector('.mirar').textContent = this.viendo === this.sorpresa ? 'Parar' : 'Ver en la mezcla';
    const { minima, tope: topeDe } = this.juego, suyos = this.juego.compinches(), max = topeDe(this.nivel);
    let aciertos = 0;
    for (let tuyo = AJUSTES.dinero, suyo = AJUSTES.banca; suyo > 0; aciertos++) { const n = Math.min(tuyo, suyo, topeDe(aciertos + 1)); tuyo += n; suyo -= n; }
    this.panel.querySelector('.apuestas .resumen').innerHTML = `En el nivel ${this.nivel}, de <b>${escribe(minima(this.nivel), ' €')}</b> a <b>${max === Infinity ? 'todo' : escribe(max, ' €')}</b><br>Jugándote siempre lo máximo, lo arruinas en <b>${aciertos}</b> aciertos seguidos`;
    this.panel.querySelector('.gancho .resumen').innerHTML = `${GANCHO.sale ? `Jugándote la mitad, el gancho miente el <b>${escribe(GANCHO.miente + (1 - GANCHO.miente) / 2, '%')}</b> de las veces` : 'No viene nadie nunca'}<br>En esta partida ${suyos.length > 1 ? 'van' : 'va'} con ${NOMBRE} <b>${suyos.join('</b> y <b>')}</b>`;
    const { velocidad, cambios } = this.juego, v = velocidad(this.nivel), c = cambios(this.nivel);
    let tope = 1;
    while (tope <= 99 && velocidad(tope) < AJUSTES.maxima) tope++;
    this.panel.querySelector('p').innerHTML = `Velocidad <b>${escribe(+v.toFixed(2))}</b>, <b>${c}</b> cambios, unos <b>${escribe(+segundos(c, v).toFixed(1))}</b> s<br>${tope > 99 ? 'Nunca llega al tope' : `Tope en el nivel ${tope}`}, el robo dura <b>${escribe(+this.juego.robo(this.nivel).toFixed(2))}</b> s`;
    this.panel.querySelector('.ver').textContent = this.viendo ? 'Parar' : 'Ver la mezcla';
  }

  async copia(texto) {
    try { await navigator.clipboard.writeText(texto); return true; } catch { /* sin permiso: a la antigua */ }
    const t = Object.assign(document.createElement('textarea'), { value: texto });
    document.body.append(t);
    t.select();
    const bien = document.execCommand('copy');
    t.remove();
    return bien;
  }
}
