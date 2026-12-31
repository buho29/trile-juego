// Los huesos de ayuda (los que se llaman aux_...): el codo solo dobla, el giro de la muñeca se reparte por todo el antebrazo
// y el hombro gira por mitades, para que la manga no tire del pecho. No salen en ningún movimiento: se calculan en cada fotograma a partir
// de los huesos de siempre, sin mover la mano de donde esté.
import * as THREE from 'three';

const LADOS = [['Right', 1], ['Left', -1]], V = () => new THREE.Vector3(), Q = () => new THREE.Quaternion();
const REPARTE = { Ante1: 0.5, Ante2: 0.92 };      // parte del giro de la muñeca que lleva cada trozo del antebrazo
const CENTRO = Math.PI / 3;                       // el medio del recorrido de la muñeca: de la palma abajo a la palma arriba no da nunca la vuelta
const y = V(), z = V(), x = V(), codo = V(), muneca = V(), m = new THREE.Matrix4(), eje = new THREE.Vector3(0, 1, 0);

export class Brazos {
  constructor(escena, hueso) {
    const aux = {};
    escena.traverse(o => { if (o.isBone && o.name.startsWith('aux_')) aux[o.name.slice(4)] = o; });
    this.brazos = LADOS.filter(([l]) => aux[l + 'Codo']).map(([l, s]) => {
      const [Arm, ForeArm, Hand] = ['Arm', 'ForeArm', 'Hand'].map(h => hueso[l + h]), giro = Arm.quaternion.clone();
      return { s, Arm, ForeArm, Hand, Codo: aux[l + 'Codo'], Ante1: aux[l + 'Ante1'], Ante2: aux[l + 'Ante2'], Hombro: aux[l + 'Hombro'], Brazo: aux[l + 'Brazo'],
        giro, recto: V().copy(ForeArm.position).applyQuaternion(giro).normalize() };      // cómo está el brazo en la pose de reposo del modelo
    });
    this.antes = [];
  }

  // Deja el brazo como estaba antes de aplicar()
  deshacer() {
    for (const [h, q] of this.antes) h.quaternion.copy(q);
    this.antes = [];
  }

  aplicar() {
    this.deshacer();
    for (const b of this.brazos) {
      const { s, Arm, ForeArm, Hand } = b;
      this.antes.push(...[Arm, ForeArm, Hand].map(h => [h, h.quaternion.clone()]));
      // todo se mide desde el hombro, en los ejes de la clavícula
      const qF = Arm.quaternion.clone().multiply(ForeArm.quaternion), mano = qF.clone().multiply(Hand.quaternion);
      codo.copy(ForeArm.position).applyQuaternion(Arm.quaternion);
      muneca.copy(Hand.position).applyQuaternion(qF);                       // desde el codo
      z.crossVectors(codo, muneca).multiplyScalar(-s);                      // la bisagra del codo
      if (z.lengthSq() < 1e-10) continue;
      z.normalize();
      const marco = p => Q().setFromRotationMatrix(m.makeBasis(x.crossVectors(y.copy(p).normalize(), z), y, z));
      Arm.quaternion.copy(marco(codo));
      const fore = marco(muneca), vuelta = Arm.quaternion.clone().invert();
      ForeArm.quaternion.copy(vuelta).multiply(fore);
      Hand.quaternion.copy(fore).invert().multiply(mano);
      b.Codo.quaternion.identity().slerp(ForeArm.quaternion, 0.5);
      // el giro de la muñeca alrededor del antebrazo
      const h = Hand.quaternion, medio = CENTRO * s;
      let g = 2 * Math.atan2(h.y, h.w) - medio;
      g += medio - Math.round(g / (2 * Math.PI)) * 2 * Math.PI;
      for (const a in REPARTE) b[a].quaternion.setFromAxisAngle(eje, g * REPARTE[a]);
      // el hombro: el brazo, sin su giro sobre sí mismo, y la mitad de lo que se ha movido
      if (!b.Brazo) continue;
      b.Brazo.quaternion.setFromUnitVectors(b.recto, y.copy(codo).normalize()).multiply(b.giro);
      b.Hombro.quaternion.copy(b.giro).slerp(b.Brazo.quaternion, 0.5);
    }
  }
}
