// Trozos de glsl que comparten efectos.js y estorbos.js

// az: número al azar que sale siempre igual en el mismo punto. ruido y nube: manchas suaves, de 0 a 1
export const RUIDO = `
float az(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
vec2 az2(vec2 p) { vec3 q = fract(vec3(p.xyx) * vec3(.1031, .1030, .0973)); q += dot(q, q.yzx + 33.33); return fract((q.xx + q.yz) * q.zy); }
float ruido(vec2 p) {
  vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
  return mix(mix(az(i), az(i + vec2(1, 0)), f.x), mix(az(i + vec2(0, 1)), az(i + vec2(1, 1)), f.x), f.y);
}
float nube(vec2 p) { float s = 0., a = .5; for (int i = 0; i < 5; i++) { s += a * ruido(p); p = mat2(1.6, 1.2, -1.2, 1.6) * p + 7.3; a *= .5; } return s; }`;

// La escena en el punto p (centro 0, alto 1), con un desenfoque de radio r. Usa imagen y medida (tamaño en píxeles)
export const MIRA = `
vec3 mira(vec2 p, float r) {
  vec2 u = p * vec2(medida.y / medida.x, 1.) + .5;
  vec3 s = textureLod(imagen, u, 0.).rgb;
  if (r > .0007) { float l = max(log2(r * medida.y * .45), 0.); s = vec3(0.); for (int i = 0; i < 14; i++) {
    float k = float(i), a = k * 2.39996, d = sqrt((k + .5) / 14.) * r;
    s += textureLod(imagen, u + d * vec2(cos(a) * medida.y / medida.x, sin(a)), l).rgb / 14.;
  } }
  return s;
}`;
