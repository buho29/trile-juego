// El diente de oro de Barbabola, y el destello que suelta al guiñar el ojo, al reírse y al ponerse contento (lo decide vida.js). Es uno de los dientes del modelo, pintado aquí: en el .blend es blanco, como los demás.
import * as THREE from 'three';

const PUNTOS = 114, CUAL = 2;                      // los puntos de cada diente, que en «Dientes» van uno detrás de otro, y cuál es: el colmillo de arriba, del lado del ojo que guiña
const EMPIEZA = 0.20, DURA = 0.62;                 // segundos: el destello espera a que se vea la sonrisa
const TAMANO = 0.06;                               // metros del centro de la estrella a sus puntas
const DELANTE = 0.13;                              // metros que se acerca a la cámara, para que no la corten el bigote ni la nariz
const BRILLO = 0.34;                               // la luz propia del diente, como la de los demás: a la sombra del bigote se quedaba gris
const { clamp, smoothstep } = THREE.MathUtils;

// El dibujo del metal: los cantos oscuros y una raya de luz de arriba abajo
function metal() {
  const c = Object.assign(document.createElement('canvas'), { width: 64, height: 64 }), g = c.getContext('2d');
  const pinta = (d, ...tonos) => { for (const [x, t] of tonos) d.addColorStop(x, t); g.fillStyle = d; g.fillRect(0, 0, 64, 64); };
  pinta(g.createLinearGradient(0, 0, 64, 0), [0, '#7a3d05'], [0.14, '#d98a12'], [0.30, '#ffd95e'], [0.40, '#fff6c8'], [0.50, '#ffd044'], [0.78, '#e39a17'], [1, '#7a3d05']);
  pinta(g.createLinearGradient(0, 0, 0, 64), [0, 'rgba(90,40,0,.75)'], [0.45, 'rgba(120,60,0,0)'], [0.85, 'rgba(255,240,170,.10)'], [1, 'rgba(120,55,0,.55)']);      // de la encía al filo
  return Object.assign(new THREE.CanvasTexture(c), { colorSpace: THREE.SRGBColorSpace });
}

export class Diente {
  // cabeza: su hueso. La estrella cuelga de él
  constructor(modelo, cabeza) {
    const fila = modelo.getObjectByName('Dientes'), g = fila.geometry, caras = [...g.index.array], suyo = k => Math.floor(k / PUNTOS) === CUAL;
    // Las caras del diente pasan a otra malla, con su metal. Los puntos y los gestos son los mismos, así que se mueve con los demás
    const suya = Object.assign(new THREE.BufferGeometry(), { attributes: g.attributes, morphAttributes: g.morphAttributes, morphTargetsRelative: g.morphTargetsRelative });
    suya.setIndex(caras.filter(suyo));
    g.setIndex(caras.filter(k => !suyo(k)));
    const mapa = metal();
    this.oro = new THREE.MeshStandardMaterial({ name: 'oro del diente', map: mapa, emissive: '#fff', emissiveMap: mapa, emissiveIntensity: BRILLO, metalness: 0.55, roughness: 0.2, envMapIntensity: 1.4 });
    this.malla = Object.assign(fila.clone(false), { name: 'DienteDeOro', geometry: suya, material: this.oro, morphTargetInfluences: fila.morphTargetInfluences });
    fila.parent.add(this.malla);

    this.u = { k: { value: 0 }, giro: { value: 0 } };      // k: cuánto brilla, de 0 a 1
    this.luz = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({
      uniforms: this.u, transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, depthWrite: false, toneMapped: false,
      vertexShader: `uniform float k; varying vec2 v;
        void main(){
          v = uv * 2. - 1.;
          vec4 p = modelViewMatrix * vec4(0., 0., 0., 1.);
          float cerca = 1. - ${DELANTE.toFixed(3)} / length(p.xyz);
          p.xyz *= cerca;
          p.xy += v * ${TAMANO.toFixed(3)} * cerca * step(.01, k);      // apagada no ocupa nada. No se esconde (visible), para que se prepare al cargar con lo demás
          gl_Position = projectionMatrix * p;
        }`,
      fragmentShader: `uniform float k, giro; varying vec2 v;
        // una punta hacia cada lado. Donde es más fina que un píxel se apaga: si no, de lejos salía a rayitas
        float punta(vec2 p, float largo, float gordo, float pixel){
          p = abs(p) / vec2(largo, 1.);
          if (p.x >= 1.) return 0.;
          float fina = gordo * pow(1. - p.x, 1.7), ancha = max(fina, pixel);
          return smoothstep(1., .35, p.y / ancha) * fina / ancha;
        }
        void main(){
          float c = cos(giro), s = sin(giro), d = length(v), e = .97 * k, pixel = 1.3 * fwidth(v.x);
          vec2 p = mat2(c, -s, s, c) * v, q = mat2(.7071, -.7071, .7071, .7071) * p;
          float largas = max(punta(p, e, .07 * k, pixel), punta(p.yx, e, .07 * k, pixel)), cortas = max(punta(q, .4 * e, .045 * k, pixel), punta(q.yx, .4 * e, .045 * k, pixel));
          float a = clamp(max(largas, .85 * cortas) + k * exp(-200. * d * d), 0., 1.);
          vec3 color = mix(vec3(1., .53, .06), vec3(1., .95, .70), clamp(1.1 * a - .55 * d, 0., 1.));
          float halo = .30 * k * exp(-16. * d * d) * smoothstep(1., .6, d) * (1. - a);      // solo suma luz: si tapara, ensuciaría el bigote
          gl_FragColor = vec4(linearToOutputTexel(vec4(color, 1.)).rgb * a + vec3(1., .62, .18) * halo, a);
        }`,
    }));
    this.luz.frustumCulled = false;
    // en medio del diente, visto desde el hueso
    const medio = this.luz.position, p = new THREE.Vector3();
    for (let i = 0; i < PUNTOS; i++) medio.add(p.fromBufferAttribute(g.attributes.position, CUAL * PUNTOS + i));
    medio.divideScalar(PUNTOS).applyMatrix4(fila.bindMatrix).applyMatrix4(fila.skeleton.boneInverses[fila.skeleton.bones.indexOf(cabeza)]);
    cabeza.add(this.luz);
  }

  // t: segundos desde que empezó el guiño, o desde que abrió la boca para reírse. morros: cuánto junta los labios, que entonces tapan el diente
  update(t, morros) {
    const x = clamp((t - EMPIEZA) / DURA, 0, 1), k = smoothstep(x, 0, 0.22) * (1 - smoothstep(x, 0.42, 1));      // crece de golpe y se apaga más despacio
    this.u.k.value = k * (1 - smoothstep(morros, 0.12, 0.45));
    this.u.giro.value = 0.7 * x - 0.35;
    this.oro.emissiveIntensity = BRILLO + 1.1 * k;
  }
}
