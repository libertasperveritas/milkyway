// Licht und Oberflächen nach dem Vorbild der Drehmaschine v4.0: eingebackenes Licht (Blender) und echte Spiegelung der Halle. Keine Lampen zur Laufzeit.
// Spiegelungs-Ansatz aus vr-bausteine/halle-v4/spiegel.js (MODELL).
import * as THREE from 'three';
export const bogen = { uBogenPos: { value: new THREE.Vector3() }, uBogen: { value: 0 } };
const UMG = { value: null };
export function umgebung(url) {
  const leer = n => new THREE.DataTexture(new Uint8Array(n * n * 4).fill(90), n, n), t = new THREE.CubeTexture();
  t.image = Array.from({ length: 6 }, () => leer(256)); t.mipmaps = Array.from({ length: 8 }, (_, k) => ({ image: Array.from({ length: 6 }, () => leer(128 >> k)) }));
  t.generateMipmaps = false; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.colorSpace = THREE.NoColorSpace; t.flipY = false; t.needsUpdate = true; UMG.value = t;
  return new Promise((ok, err) => { const im = new Image(); im.onerror = err; im.onload = () => { const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0); let y = 0;
    for (let k = 0; k < 9; k++) { const n = 256 >> k; for (let f = 0; f < 6; f++) (k ? t.mipmaps[k - 1].image[f] : t.image[f]).image.data.set(g.getImageData(f * n, y, n, n).data); y += n; } t.needsUpdate = true; ok(); }; im.src = url; });
}
const KOPF = `varying vec3 vW_; varying vec3 vN_; uniform samplerCube umg_; uniform float metall_; uniform float rau_; uniform vec3 uBogenPos; uniform float uBogen;
const vec3 RMIN_ = vec3(-6.8, 0., -1.35), RMAX_ = vec3(6.8, 4., 8.6), RP0_ = vec3(0., 1.35, -.2);
vec3 umgebung_(vec3 p, vec3 r, float rauh) { vec3 a = (RMAX_ - p) / r, b = (RMIN_ - p) / r, m = max(a, b); float t = max(min(min(m.x, m.y), m.z), 0.);
  vec3 q = textureLod(umg_, p + r * t - RP0_, rauh * 6.).rgb; q *= q * 10.; return mix(vec3(dot(q, vec3(.3, .55, .15))), q, .62); }
vec3 film_(vec3 x) { x *= .98; x = mix(vec3(dot(x, vec3(.3, .55, .15))), x, 1.06); x *= mix(.82, 1.06, smoothstep(.0, .55, dot(x, vec3(.33)))); return clamp((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0., 1.); }
`;
function shader(m, gebacken) {
  const metall = m.metalness > 0.5 ? 1 : 0, rau = metall ? Math.max(0.14, m.roughness * 0.75) : Math.min(0.7, m.roughness * 0.75);
  const n = new THREE.MeshBasicMaterial({ color: m.color, map: m.map, vertexColors: m.vertexColors, side: m.side, transparent: m.transparent, opacity: m.opacity, alphaTest: m.alphaTest, depthWrite: m.depthWrite, toneMapped: false });
  const u = { umg_: UMG, metall_: { value: metall }, rau_: { value: rau }, ...bogen };
  n.onBeforeCompile = s => { Object.assign(s.uniforms, u);
    s.vertexShader = 'varying vec3 vW_; varying vec3 vN_;\n' + s.vertexShader.replace('#include <project_vertex>', `#include <project_vertex>
      vec4 wp_ = vec4(transformed, 1.); vec3 nn_ = normal;
      #ifdef USE_INSTANCING
      wp_ = instanceMatrix * wp_; nn_ = mat3(instanceMatrix) * nn_;
      #endif
      vW_ = (modelMatrix * wp_).xyz; vN_ = mat3(modelMatrix) * nn_;`);
    const licht = gebacken ? `
      float occ_ = clamp(dot(outgoingLight, vec3(.33)) / (dot(diffuseColor.rgb, vec3(.33)) + .02), 0., 1.);
      vec3 g_ = umgebung_(vW_, reflect(-v_, n_), rau_);
      vec3 la_ = outgoingLight + g_ * (.02 + .5 * fr_) * (1. - rau_) * occ_;
      vec3 me_ = outgoingLight * .55 + g_ * mix(diffuseColor.rgb, vec3(1.), fr_) * .9 * (.35 + .65 * occ_);
      outgoingLight = mix(la_, me_, metall_);` : `
      vec3 a_ = diffuseColor.rgb; vec3 g_ = umgebung_(vW_, reflect(-v_, n_), rau_); vec3 e_ = umgebung_(vW_, n_, .95); e_ = mix(vec3(dot(e_, vec3(.3, .55, .15))), e_, .35) * 2.1 + .12;
      outgoingLight = mix(a_ * e_ + g_ * (.04 + .9 * (1. - rau_) * (1. - rau_) * fr_), mix(vec3(dot(g_, vec3(.3, .55, .15))), g_, .55) * mix(a_, vec3(1.), fr_) * 1.1 + a_ * .08, metall_);`;
    s.fragmentShader = KOPF + s.fragmentShader.replace('#include <opaque_fragment>', `vec3 n_ = normalize(vN_); if (!gl_FrontFacing) n_ = -n_; vec3 v_ = normalize(cameraPosition - vW_); float fr_ = pow(1. - max(dot(n_, v_), 0.), 5.);${licht}
      float bd_ = distance(vW_, uBogenPos);
      outgoingLight = film_(outgoingLight + (diffuseColor.rgb + .04) * vec3(.55, .68, 1.) * uBogen / (1. + 14. * bd_ * bd_));
      #include <opaque_fragment>`); };
  n.customProgramCacheKey = () => 'h' + (gebacken ? 1 : 0);
  return n;
}
export function statische(scene, beweglich) {
  const aus = new Set(beweglich), liste = [];
  const lauf = o => { if (aus.has(o) || !o.visible) return; const m = o.material;
    if (o.isMesh && !o.isInstancedMesh && m && m.isMeshStandardMaterial && !m.transparent && !m.alphaTest && o.geometry.attributes.position) liste.push(o);
    o.children.forEach(lauf); };
  scene.updateMatrixWorld(true); scene.children.forEach(lauf); return liste;
}
export async function einsetzen(liste, daten) {
  const b = atob(daten.uv), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i);
  const uv = new Uint16Array(u.buffer), ecken = liste.map(o => (o.geometry.index || o.geometry.attributes.position).count);
  if (ecken.join() !== daten.ecken.join()) { console.warn('Lightmap passt nicht zur Szene', ecken.join(), daten.ecken.join()); return false; }
  const bild = new Image(); await new Promise((ok, err) => { bild.onload = ok; bild.onerror = err; bild.src = daten.bild; });
  const lm = new THREE.Texture(bild); lm.colorSpace = THREE.SRGBColorSpace; lm.flipY = false; lm.channel = 1; lm.needsUpdate = true;
  const mats = new Map(); let ab = 0;
  liste.forEach((o, i) => { const m = o.material, g = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone();
    g.setAttribute('uv1', new THREE.BufferAttribute(uv.slice(ab, ab + ecken[i] * 2), 2, true)); ab += ecken[i] * 2; o.geometry = g;
    if (!mats.has(m)) { const n = shader(m, true); n.lightMap = lm; n.lightMapIntensity = daten.k * Math.PI; mats.set(m, n); }
    o.material = mats.get(m); });
  return true;
}
// alles Bewegliche (Brenner, Bleche, Zwingen, Helm, Raupe …) bekommt Licht und Spiegelung aus der Umgebung
export function uebrige(scene) {
  const mats = new Map();
  scene.traverse(o => { const m = o.material; if (!o.isMesh || !m?.isMeshStandardMaterial) return; if (!mats.has(m)) mats.set(m, m.userData.foto ? new THREE.MeshBasicMaterial({ color: 0xd6d6d6, map: m.map, alphaTest: m.alphaTest, side: m.side }) : shader(m, false)); o.material = mats.get(m); });
}
