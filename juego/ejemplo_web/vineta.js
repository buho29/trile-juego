// La viñeta: oscurece un poco los bordes, para que el marcador se lea sobre cualquier vista.
// Se dibuja en el lienzo del juego. Como capa de la página, Firefox sin aceleración tenía que mezclar la pantalla entera en cada fotograma.
import * as THREE from 'three';

export class Vineta {
  constructor(renderer) {
    this.renderer = renderer;
    const malla = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({
      transparent: true, premultipliedAlpha: true, depthTest: false, depthWrite: false, toneMapped: false,
      vertexShader: 'varying vec2 p; void main(){ p = vec2(uv.x, 1. - uv.y); gl_Position = vec4(position.xy, 0., 1.); }',
      // arriba, una franja; y alrededor, un óvalo. Son los mismos degradados que lleva el fondo mientras carga, en pirata.css
      fragmentShader: `varying vec2 p;
        const vec3 TINTA = vec3(28., 16., 9.) / 255.;
        void main(){
          float franja = .3333 * clamp(1. - p.y / .18, 0., 1.), borde = .5333 * clamp((length((p - vec2(.5, .46)) / vec2(1.25, 1.)) - .62) / .38, 0., 1.);
          float a = 1. - (1. - franja) * (1. - borde);
          gl_FragColor = vec4(TINTA * a, a);
        }`,
    }));
    malla.frustumCulled = false;
    this.escena = new THREE.Scene().add(malla);
    this.camara = new THREE.Camera();
    renderer.compile(this.escena, this.camara);
  }

  dibujar() {
    const r = this.renderer;
    r.autoClear = false;
    r.render(this.escena, this.camara);
    r.autoClear = true;
  }
}
