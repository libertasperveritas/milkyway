import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
export const A = window.__A;
export const scene = new THREE.Scene();
const tl = new THREE.TextureLoader();
export function tex(key, rx = 1, ry = 1, srgb = false) { const t = tl.load(A.tex[key]); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.anisotropy = 4; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; }
export function canvas(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); draw && draw(g, w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return { c, g, t }; }
export const std = (color, roughness = 0.6, metalness = 0, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness, metalness, ...extra });
export function mesh(geo, mat, x = 0, y = 0, z = 0, parent = scene) { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); parent.add(m); return m; }
export const box = (w, h, d, mat, x, y, z, parent) => mesh(new THREE.BoxGeometry(w, h, d), mat, x, y, z, parent);
export const cyl = (r1, r2, h, mat, x, y, z, parent, seg = 10) => mesh(new THREE.CylinderGeometry(r1, r2, h, seg), mat, x, y, z, parent);
export const tube = (pts, r, mat, parent = scene, seg = 14) => mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(...p))), seg, r, r > 0.05 ? 8 : 4), mat, 0, 0, 0, parent);
const gltf = new GLTFLoader(); gltf.register(p => { p.textureLoader = new THREE.TextureLoader(); return { name: 'tex_fix' }; });
// CC0-Modell (Mint) laden; size = Zielmaß entlang axis; Ursprung: Mitte unten
export async function raw(name) {
  const b = atob(A.glb[name]), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i);
  const s = (await gltf.parseAsync(u.buffer, '')).scene;
  s.traverse(o => { if (o.isMesh) { o.geometry.computeVertexNormals(); o.material.flatShading = false; } });
  return s;
}
export async function model(name, size, axis = 'y') {
  const root = await raw(name); let bb = new THREE.Box3().setFromObject(root); const s = bb.getSize(new THREE.Vector3());
  root.scale.setScalar(size / (axis === 'y' ? s.y : Math.max(s.x, s.z))); bb = new THREE.Box3().setFromObject(root);
  root.position.set(-(bb.min.x + bb.max.x) / 2, -bb.min.y, -(bb.min.z + bb.max.z) / 2); const w = new THREE.Group(); w.add(root); return w;
}
