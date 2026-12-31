// Lo que comparten las piezas de la sala: de dónde salen las imágenes y cómo cambia la luz.

// Imagen de arte/: dentro de pirata.html va incrustada (window.TRILE_ARTE lo rellena empaquetar.js)
export const arte = nombre => window.TRILE_ARTE?.[nombre] ?? new URL('./arte/' + nombre, document.baseURI).href;

// Cambia la luz un momento según cómo vaya la ronda
export class Tono {
  constructor(luz) { this.luz = luz; this.base = luz.color.clone(); this.fuerza = luz.intensity; this.color = this.base.clone(); this.x = 0; }
  destello(color, fuerza = 1) { this.color.set(color); this.x = fuerza; }
  update(dt) {
    this.x *= Math.exp(-1.6 * dt);
    this.luz.color.copy(this.base).lerp(this.color, Math.min(this.x, 1) * 0.75);
    this.luz.intensity = this.fuerza * (1 + 0.25 * this.x);
  }
}
