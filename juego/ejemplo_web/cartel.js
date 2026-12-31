// El tablero de las apuestas, dibujado en el lienzo del juego. Los demás los pone pirata.css con las mismas imágenes: el marco (arte/pirata/tablero.webp) y la tabla de debajo (tabla.webp), de pirata/puerto/letreros.py.
import * as THREE from 'three';

// Por dónde se corta el marco, en píxeles suyos: los lados, con su cuerda; arriba y abajo, hasta después de los nudos; y el aire de alrededor, donde está la sombra. METE: hasta dónde se mete la tabla debajo del marco (arriba, abajo y a los lados). Lo mismo que en pirata.css
const LADO = 176, ARRIBA = 224, ABAJO = 276, AIRE = 14, METE = [64, 71, 73];

export class Cartel {
  constructor([marco, tabla], pantalla, entra) {
    this.lienzo = document.createElement('canvas');
    const lee = src => Object.assign(new Image(), { onload: () => { this.lista = this.imagen.complete && this.tabla.complete; this.medida = ''; }, src });
    this.imagen = lee(marco); this.tabla = lee(tabla);
    this.textura = new THREE.CanvasTexture(this.lienzo);
    this.textura.premultiplyAlpha = true;
    this.sitio = { value: new THREE.Vector4() };
    this.malla = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShaderMaterial({
      uniforms: { pantalla, entra, sitio: this.sitio, tabla: { value: this.textura } }, transparent: true, premultipliedAlpha: true, depthTest: false, depthWrite: false, toneMapped: false,
      vertexShader: `uniform vec2 pantalla; uniform vec4 sitio; varying vec2 v;
        void main(){ v = uv; vec2 p = mix(sitio.xy, sitio.zw, vec2(uv.x, 1. - uv.y)); gl_Position = vec4(p.x / pantalla.x * 2. - 1., 1. - p.y / pantalla.y * 2., 0., 1.); }`,
      fragmentShader: 'uniform sampler2D tabla; uniform float entra; varying vec2 v; void main(){ gl_FragColor = texture2D(tabla, v) * entra; }',
    }));
    this.malla.frustumCulled = this.malla.visible = false;
  }

  // c: dónde está la caja en la página; caja: el elemento, que dice en --k a qué escala va. Solo se dibuja de nuevo si cambia de tamaño
  poner(c, caja) {
    if (!this.lista) return;
    const k = parseFloat(getComputedStyle(caja).getPropertyValue('--k')) || 0.38, a = AIRE * k, w = c.width + 2 * a, h = c.height + 2 * a, fino = Math.min(devicePixelRatio, 2);
    this.sitio.value.set(c.left - a, c.top - a, c.left - a + w, c.top - a + h);
    const medida = [w, h, k, fino].map(x => x.toFixed(2)).join();
    if (medida === this.medida) return;
    this.medida = medida;
    const { lienzo, imagen } = this, g = lienzo.getContext('2d');
    lienzo.width = Math.ceil(w * fino); lienzo.height = Math.ceil(h * fino);
    g.imageSmoothingQuality = 'high';
    const [ta, tb, tl] = METE.map(x => (x + AIRE) * k * fino);
    g.drawImage(this.tabla, tl, ta, lienzo.width - 2 * tl, lienzo.height - ta - tb);
    // El marco, en nueve trozos (el de en medio está vacío): los palos se alargan a lo ancho; a lo alto, la cuerda se repite las veces que quepa
    const W = imagen.width, H = imagen.height, sx = [0, LADO, W - LADO, W], dx = [0, LADO * k * fino, lienzo.width - LADO * k * fino, lienzo.width].map(Math.round);
    const queda = lienzo.height - (ARRIBA + ABAJO) * k * fino, veces = Math.max(Math.round(queda / ((H - ARRIBA - ABAJO) * k * fino)), 1);
    const filas = [[0, ARRIBA, 0], ...Array.from({ length: veces }, (_, i) => [ARRIBA, H - ABAJO, ARRIBA * k * fino + queda * i / veces]), [H - ABAJO, H, lienzo.height - ABAJO * k * fino]];
    for (const [i, [y0, y1, d0]] of filas.entries()) {
      const de = Math.round(d0), a_ = Math.round(filas[i + 1]?.[2] ?? lienzo.height);
      for (let j = 0; j < 3; j++) if (dx[j + 1] > dx[j]) g.drawImage(imagen, sx[j], y0, sx[j + 1] - sx[j], y1 - y0, dx[j], de, dx[j + 1] - dx[j], a_ - de);
    }
    this.textura.dispose();                        // ha cambiado de tamaño
    this.textura.needsUpdate = true;
    this.malla.visible = true;
  }
}
