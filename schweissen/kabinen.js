// Nachbarkabinen SP1/SP3 (Kopie von SP2) und Zusammenfassen ruhender Geometrien
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { scene, canvas } from './base.js';
export function kabinen(cell, extra) {
  const out = new THREE.Group(); scene.add(out);
  for (const [dx, name, skip] of [[-2.5, 'SP1', 1], [2.5, 'SP3', 0]]) {   // gemeinsame Trennwand nur einmal
    for (const o of [...cell.parts, ...extra, cell.gloves]) { if (!o || cell.inner[skip].includes(o)) continue; const k = o.clone(); k.position.x += dx; k.visible = true;
      if (dx < 0 && k.position.x > -1.45 && k.position.x < -1.3 && o.isGroup) k.position.x -= 0.22; // Gasflasche von SP1 nicht in die Zelle SP2 ragen lassen
      if (o.geometry?.type === 'BoxGeometry' && o.geometry.parameters.width === 0.8 && o.material.map) k.material = new THREE.MeshStandardMaterial({ roughness: 0.7, map: canvas(800, 560, g => { g.fillStyle = '#f4f4f1'; g.fillRect(0, 0, 800, 560); g.fillStyle = '#111'; g.font = 'bold 130px Arial'; g.fillText(name, 20, 150); }).t });
      out.add(k); }
    const back = cell.back.clone(); back.position.x = dx; back.position.z += 0.004; back.scale.x = 2.5 / 3.6; out.add(back);
  }
  return out;
}
// Einfarbige Materialien (ohne Textur) teilen sich ein Material mit Vertexfarben
const PLAIN = { std: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.5, metalness: 0.35 }), stdDS: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.4, metalness: 0.1, side: THREE.DoubleSide }), basic: new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false }) };
function plain(m) { if (m.map || m.normalMap || m.roughnessMap || m.transparent || m.vertexColors) return null;
  if (m.type === 'MeshBasicMaterial') return m.side === THREE.FrontSide ? 'basic' : null; if (m.type !== 'MeshStandardMaterial' || m.emissive.getHex()) return null; return m.side === THREE.DoubleSide ? 'stdDS' : 'std'; }
export function zusammenfassen(roots, ausnahmen, ziel = scene) {
  const skip = new Set(ausnahmen.filter(Boolean)), groups = new Map(), done = [];
  const walk = o => { if (skip.has(o) || !o.visible) return;
    if (o.isMesh && !o.isInstancedMesh && o.renderOrder === 0 && !Array.isArray(o.material)) { const m = o.material;
      const pl = plain(m), key = pl || [m.type, m.color?.getHex(), m.roughness, m.metalness, m.map?.uuid, m.map?.source.uuid, m.normalMap?.uuid, m.roughnessMap?.uuid, m.side, m.transparent, m.opacity, m.blending, m.toneMapped, m.emissive?.getHex()].join('|');
      let g = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone(); const n = new THREE.BufferGeometry();
      if (!g.attributes.normal) g.computeVertexNormals();
      for (const a of ['position', 'normal']) n.setAttribute(a, g.attributes[a].clone());
      n.setAttribute('uv', g.attributes.uv ? g.attributes.uv.clone() : new THREE.BufferAttribute(new Float32Array(g.attributes.position.count * 2), 2));
      if (pl) { const c = new Float32Array(n.attributes.position.count * 3); for (let i = 0; i < c.length; i += 3) m.color.toArray(c, i); n.setAttribute('color', new THREE.BufferAttribute(c, 3)); }
      n.applyMatrix4(rel.multiplyMatrices(inv, o.matrixWorld)); if (!groups.has(key)) groups.set(key, { m: pl ? PLAIN[pl] : m, list: [] }); groups.get(key).list.push(n); done.push(o); }
    o.children.forEach(walk); };
  ziel.updateWorldMatrix(true, true); const inv = ziel.matrixWorld.clone().invert(), rel = new THREE.Matrix4(); roots.forEach(walk);
  for (const { m, list } of groups.values()) { const g = mergeGeometries(list); ziel.add(new THREE.Mesh(g, m)); }
  for (const o of done) { if (o.children.length) { o.geometry = new THREE.BufferGeometry(); } else o.removeFromParent(); }
  return groups.size;
}
