// El bar: luces, fondo, tapete y mesa. No sabe nada de las reglas del juego.
import * as THREE from 'three';

const SUELO = -1.5;
const FONDO_GIRO = -Math.PI / 2;           // la barra del bar, detrás de Remy
// Imagen de arte/: dentro de trile.html va incrustada (window.TRILE_ARTE lo rellena empaquetar.js)
export const arte = nombre => window.TRILE_ARTE?.[nombre] ?? new URL('./arte/' + nombre, document.baseURI).href;
const textura = (nombre, color) => new THREE.TextureLoader().loadAsync(arte(nombre)).then(t => {
  if (color) t.colorSpace = THREE.SRGBColorSpace;
  return t;
});

export async function montarEscena(renderer) {
  const escena = new THREE.Scene();
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.0;
  renderer.shadowMap.enabled = true;

  const [bar, fieltro, relieve] = await Promise.all([textura('bar.jpg', true), textura('fieltro.jpg', true), textura('fieltro_relieve.jpg')]);

  // Fondo de 360° (ya viene desenfocado): se ve entero al girar la cámara y da los reflejos
  bar.mapping = THREE.EquirectangularReflectionMapping;
  escena.background = escena.environment = bar;
  escena.backgroundIntensity = 1.25;
  escena.environmentIntensity = 0.55;
  escena.backgroundRotation.y = escena.environmentRotation.y = FONDO_GIRO;

  // Lámpara cálida sobre la mesa y un contraluz frío que despega a Remy del fondo
  const lampara = new THREE.SpotLight('#ffe2b8', 9, 6, 0.72, 0.65, 1.6);
  lampara.position.set(-0.38, 1.25, -1.05);
  lampara.target.position.set(0, -0.3, -0.35);
  lampara.castShadow = true;
  lampara.shadow.mapSize.set(2048, 2048);
  lampara.shadow.camera.near = 0.4; lampara.shadow.camera.far = 4;
  lampara.shadow.bias = -0.0004; lampara.shadow.normalBias = 0.004; lampara.shadow.radius = 2;
  const contra = new THREE.DirectionalLight('#7fb6c8', 1.3);
  contra.position.set(-1.3, 0.8, 0.9);
  const relleno = new THREE.HemisphereLight('#ffe9cf', '#1c2b2e', 0.55);
  escena.add(lampara, lampara.target, contra, relleno);

  // Suelo de madera oscura que se funde con el fondo
  const lienzo = document.createElement('canvas');
  lienzo.width = lienzo.height = 256;
  const g = lienzo.getContext('2d'), d = g.createRadialGradient(128, 128, 10, 128, 128, 128);
  d.addColorStop(0, '#fff'); d.addColorStop(0.45, '#ddd'); d.addColorStop(1, '#000');
  g.fillStyle = d; g.fillRect(0, 0, 256, 256);
  const suelo = new THREE.Mesh(new THREE.CircleGeometry(4, 48).rotateX(-Math.PI / 2),
    new THREE.MeshStandardMaterial({ color: '#2b1a11', roughness: 0.75, alphaMap: new THREE.CanvasTexture(lienzo), transparent: true, depthWrite: false }));
  suelo.position.set(0, SUELO, -0.5);
  suelo.receiveShadow = true;
  escena.add(suelo);

  return { escena, lampara, contra, relleno, fieltro, relieve, tono: new Tono(lampara) };
}

// Viste la mesa del modelo: tapete arriba, madera y latón en los cantos, y patas
export function vestirMesa(modelo, { escena, fieltro, relieve }, anisotropia) {
  const mesa = modelo.getObjectByName('mesa');
  const geo = mesa.geometry.index ? mesa.geometry.toNonIndexed() : mesa.geometry.clone();
  geo.applyMatrix4(mesa.matrixWorld);
  geo.computeVertexNormals();
  const p = geo.attributes.position, n = geo.attributes.normal, uv = new Float32Array(p.count * 2), arriba = [], cantos = [];
  const LADO = 0.42;                                     // metros que ocupa cada repetición del tapete
  for (let i = 0; i < p.count; i += 3) (n.getY(i) > 0.5 ? arriba : cantos).push(i, i + 1, i + 2);
  for (let i = 0; i < p.count; i++) { uv[2 * i] = p.getX(i) / LADO; uv[2 * i + 1] = p.getZ(i) / LADO; }
  geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  geo.setIndex([...arriba, ...cantos]);
  geo.clearGroups();
  geo.addGroup(0, arriba.length, 0);
  geo.addGroup(arriba.length, cantos.length, 1);
  for (const t of [fieltro, relieve]) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = anisotropia; }
  const madera = new THREE.MeshStandardMaterial({ color: '#2a1610', roughness: 0.42 });
  const nueva = new THREE.Mesh(geo, [
    new THREE.MeshStandardMaterial({ map: fieltro, normalMap: relieve, normalScale: new THREE.Vector2(0.7, 0.7), roughness: 0.96 }), madera]);
  nueva.receiveShadow = nueva.castShadow = true;
  mesa.visible = false;
  escena.add(nueva);

  geo.computeBoundingBox();
  const { min, max } = geo.boundingBox, cx = (min.x + max.x) / 2, cz = (min.z + max.z) / 2, w = max.x - min.x, l = max.z - min.z;
  const laton = new THREE.MeshStandardMaterial({ color: '#c8963e', metalness: 1, roughness: 0.32 });
  const caja = (x, y, z, sx, sy, sz, m) => {
    const c = new THREE.Mesh(new THREE.BoxGeometry(sx, sy, sz), m);
    c.position.set(x, y, z); c.castShadow = c.receiveShadow = true; escena.add(c);
  };
  // junquillo de latón en el canto, y patas
  const g = 0.004, y = max.y - 0.012;
  caja(cx, y, min.z, w + g, 0.006, g, laton); caja(cx, y, max.z, w + g, 0.006, g, laton);
  caja(min.x, y, cz, g, 0.006, l + g, laton); caja(max.x, y, cz, g, 0.006, l + g, laton);
  for (const x of [min.x + 0.09, max.x - 0.09]) for (const z of [min.z + 0.09, max.z - 0.12]) caja(x, (min.y + SUELO) / 2, z, 0.07, min.y - SUELO, 0.07, madera);

  // Dibujo impreso en el tapete: un aro por vaso y una orla
  const tinta = new THREE.MeshStandardMaterial({ color: '#d9c79a', roughness: 0.95, transparent: true, opacity: 0.55, polygonOffset: true, polygonOffsetFactor: -2 });
  const impreso = (geoPlana, x, z) => {
    const m = new THREE.Mesh(geoPlana.rotateX(-Math.PI / 2), tinta);
    m.position.set(x, max.y + 0.0004, z); m.receiveShadow = true; escena.add(m);
  };
  for (const s of ['A', 'B', 'C']) {
    const c = modelo.getObjectByName('sitio_' + s).position;
    impreso(new THREE.RingGeometry(0.0520, 0.0532, 96), c.x, c.z);
    impreso(new THREE.RingGeometry(0.0555, 0.0560, 96), c.x, c.z);
  }
  const orla = (margen, grosor) => {
    const marco = (m, r) => {
      const a = w / 2 - m, b = l / 2 - m, f = new THREE.Shape();
      f.moveTo(-a + r, -b).lineTo(a - r, -b).absarc(a - r, -b + r, r, -Math.PI / 2, 0).lineTo(a, b - r).absarc(a - r, b - r, r, 0, Math.PI / 2)
        .lineTo(-a + r, b).absarc(-a + r, b - r, r, Math.PI / 2, Math.PI).lineTo(-a, -b + r).absarc(-a + r, -b + r, r, Math.PI, Math.PI * 1.5);
      return f;
    };
    const f = marco(margen, 0.06);
    f.holes.push(marco(margen + grosor, 0.06 - grosor));
    impreso(new THREE.ShapeGeometry(f, 24), cx, cz);
  };
  orla(0.055, 0.0022); orla(0.063, 0.0008);
}
// Cambia la luz un momento según cómo vaya la ronda
class Tono {
  constructor(luz) { this.luz = luz; this.base = luz.color.clone(); this.fuerza = luz.intensity; this.color = this.base.clone(); this.x = 0; }
  destello(color, fuerza = 1) { this.color.set(color); this.x = fuerza; }
  update(dt) {
    this.x *= Math.exp(-1.6 * dt);
    this.luz.color.copy(this.base).lerp(this.color, Math.min(this.x, 1) * 0.75);
    this.luz.intensity = this.fuerza * (1 + 0.25 * this.x);
  }
}
