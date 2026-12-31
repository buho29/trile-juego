// Los doblones de la mesa: su forma y su metal; de moverlos se encarga fichas.js. De cobre las que menos valen, luego de plata y luego de oro.
// El dibujo y el relieve salen de pirata/puerto/doblones.py: una fila por valor, con la cara a la izquierda y el canto a la derecha.
import * as THREE from 'three';
import { arte } from './escena.js';

// El tamaño de cada una, de menos valor a más
export const TALLAS = [0.84, 0.93, 0.90, 0.98, 1.04, 1.08];

// Una moneda con el borde levantado. Está hecha de bandas, de un aro (radio, altura) al siguiente: de debajo, por fuera, hasta el centro de arriba
export function formaMoneda(R, H) {
  const N = 40, HONDO = 0.0004, sitio = [], uv = [], caras = [];
  const PERFIL = [[0, HONDO], [0.80, HONDO], [0.835, 0], [0.975, 0], [1, HONDO], [1, H - HONDO], [0.975, H], [0.835, H], [0.80, H - HONDO], [0, H - HONDO]];
  for (let i = 0; i < PERFIL.length - 1; i++) {
    const n = sitio.length / 3, canto = i === 4;
    for (let k = 0; k <= N; k++) for (let j = 0; j < 2; j++) {
      const [r, y] = PERFIL[i + j], x = r * Math.cos(k / N * 2 * Math.PI), z = r * Math.sin(k / N * 2 * Math.PI);
      sitio.push(x * R, y, z * R);
      if (canto) uv.push(0.25 + 0.75 * k / N, j); else uv.push((x / 2.06 + 0.5) * 0.25, (i > 4 ? -z : z) / 2.06 + 0.5);      // el dibujo mide un 3 % más que la moneda
    }
    for (let k = 0; k < N; k++) { const a = n + 2 * k; caras.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(sitio, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(caras);
  g.computeVertexNormals();
  return g;
}

export function metalMoneda() {
  const abre = (nombre, color) => Object.assign(new THREE.TextureLoader().load(arte('pirata/' + nombre)), { anisotropy: 8, colorSpace: color ? THREE.SRGBColorSpace : THREE.NoColorSpace });
  const mapa = abre('monedas.webp', true);
  return new THREE.MeshStandardMaterial({ map: mapa, normalMap: abre('monedas_relieve.webp'), metalness: 0.78, roughness: 0.32, envMapIntensity: 0.85, emissive: '#ffd9b0', emissiveMap: mapa, emissiveIntensity: 0.22 });
}
