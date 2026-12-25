// Eingebackenes Hallenlicht (Blender): ruhende Teile bekommen eine Lightmap und brauchen zur Laufzeit keine Lampen.
import * as THREE from 'three';
export const bogen = { uBogenPos: { value: new THREE.Vector3() }, uBogen: { value: 0 } };
export function statische(scene, beweglich) {
  const aus = new Set(beweglich), liste = [];
  const lauf = o => { if (aus.has(o) || !o.visible) return; const m = o.material;
    if (o.isMesh && !o.isInstancedMesh && m && m.isMeshStandardMaterial && !m.transparent && !m.alphaTest && o.geometry.attributes.position) liste.push(o);
    o.children.forEach(lauf); };
  scene.updateMatrixWorld(true); scene.children.forEach(lauf); return liste;
}
// Der Lichtbogen hellt auch die gebackenen Flächen auf (ein paar Rechenschritte je Bildpunkt)
function mitBogen(m) {
  m.onBeforeCompile = s => { Object.assign(s.uniforms, bogen);
    s.vertexShader = 'varying vec3 vBogen;\n' + s.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n vBogen = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    s.fragmentShader = 'varying vec3 vBogen;\nuniform vec3 uBogenPos;\nuniform float uBogen;\n' + s.fragmentShader.replace('#include <opaque_fragment>', 'float bd = distance(vBogen, uBogenPos);\n outgoingLight += (diffuseColor.rgb + 0.04) * vec3(0.55, 0.68, 1.0) * uBogen / (1.0 + 14.0 * bd * bd);\n#include <opaque_fragment>'); };
  return m;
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
    if (!mats.has(m)) mats.set(m, mitBogen(new THREE.MeshBasicMaterial({ color: m.color, map: m.map, vertexColors: m.vertexColors, side: m.side, lightMap: lm, lightMapIntensity: daten.k * Math.PI })));
    o.material = mats.get(m); });
  return true;
}
