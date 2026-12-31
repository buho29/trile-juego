// Los gestos de la cara. Vienen hechos en el modelo, como «morph targets» (los calcula pirata/calculo/web_gestos.py): aquí solo se dice cuánto de cada uno.

// Lo que se puede pedir. L es su izquierda. En la segunda fila: la risa, la boca seria, otras cuatro bocas enteras, los mofletes,
// la ceja de pena, el ojo muy abierto, y el párpado caído por dentro (enfado) o por fuera (pena)
export const GESTOS = ['cierraL', 'cierraR', 'guina', 'cejaL', 'cejaR', 'ceno', 'sonrieL', 'sonrieR', 'abre', 'dientes', 'morros',
  'rie', 'seriaL', 'seriaR', 'triste', 'rabia', 'recelo', 'asombro', 'infla', 'pena', 'ojazo', 'frunce', 'cae'];

export class Cara {
  constructor(escena) {
    this.mallas = [];
    this.valor = Object.fromEntries(GESTOS.map(g => [g, 0]));
    escena.traverse(o => { if (o.isSkinnedMesh && GESTOS.some(g => g in (o.morphTargetDictionary ?? {}))) this.mallas.push(o); });
  }

  // Pone los gestos: { nombre: cuánto }. Los que no se digan se quedan como estaban
  poner(gestos) {
    Object.assign(this.valor, gestos);
    for (const m of this.mallas) for (const g of GESTOS) { const k = m.morphTargetDictionary[g]; if (k in m.morphTargetInfluences) m.morphTargetInfluences[k] = this.valor[g]; }
  }
}
