// Schweißzelle SP2 (VERANSCHAULICHUNG, Nachbau nach Fotos der BBS; ohne Herstellermarken)
import * as THREE from 'three';
import { scene, tex, canvas, std, mesh, box, cyl, tube, model } from './base.js';
export const TABLE_Y = 0.86, WALL_Z = -1.35;
export const obj = {}; // bedienbare Teile
export const cell = { parts: [], inner: [[], []] }; // Teile der Kabine SP2 (Vorlage für SP1/SP3)
import { HALLE } from './halle.js';
// Fototexturen aus Uwes Aufnahmen der Zelle SP2
const F = {};
export const ladeFotos = () => Promise.all(['blau', 'boden', 'tisch', 'vorhang', 'geraet', 'blech', 'helm', 'handschuh', 'brick', 'decke', 'putz', 'blick_l'].map(n => new Promise((ok, err) => { const i = new Image(); i.onload = () => { F[n] = i; ok(); }; i.onerror = err; i.src = window.__A.tex['foto_' + n]; })));
function kacheln(g, img, x0, y0, w, h, tw, th) { g.save(); g.beginPath(); g.rect(x0, y0, w, h); g.clip(); for (let y = y0; y < y0 + h; y += th) for (let x = x0; x < x0 + w; x += tw) g.drawImage(img, x, y, tw + 1, th + 1); g.restore(); }
const RM = {};
function relief(n, w, h, tiefe, parent, x, y, z, rau, spiegeln) {
  const g = new THREE.PlaneGeometry(w, h, 10, 12), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const nx = p.getX(i) / (w / 2), ny = p.getY(i) / (h / 2); p.setZ(i, tiefe * Math.sqrt(1 - 0.85 * nx * nx) * (1 - 0.35 * ny * ny)); }
  g.computeVertexNormals();
  if (spiegeln) { const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setX(i, 1 - uv.getX(i)); }
  const m = new THREE.Mesh(g, RM[n] ||= new THREE.MeshStandardMaterial({ userData: { foto: true },  color: 0xb4b4b4, map: fotoTex(n), alphaTest: 0.5, side: THREE.DoubleSide, roughness: rau })); m.position.set(x, y, z); parent.add(m); return m;
}
export function fotoTex(n, rx = 1, ry = 1) { const t = new THREE.Texture(F[n]); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.anisotropy = 4; t.needsUpdate = true; return t; }
// weicher Kontaktschatten: erdet Möbel und Geräte am Boden (kein Echtzeitlicht)
const schattenM = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, map: canvas(128, 128, g => { const r = g.createRadialGradient(64, 64, 8, 64, 64, 64); r.addColorStop(0, 'rgba(0,0,0,.6)'); r.addColorStop(0.6, 'rgba(0,0,0,.3)'); r.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); }).t });
export function schatten(x, z, w, d, parent = scene, y = 0.004) { const m = mesh(new THREE.PlaneGeometry(w, d), schattenM, x, y, z, parent); m.rotation.x = -Math.PI / 2; m.userData.schatten = true; return m; }
export function gasflasche(x, z, parent = scene) { const g = new THREE.Group(); g.position.set(x, 0, z); parent.add(g);
  const prof = [[0.001, 0.004], [0.105, 0.004], [0.113, 0.03], [0.113, 0.98], [0.104, 1.05], [0.075, 1.1], [0.038, 1.13], [0.036, 1.17]].map(p => new THREE.Vector2(...p));
  mesh(new THREE.LatheGeometry(prof, 18), std(0x24533c, 0.42, 0.35), 0, 0, 0, g);
  mesh(new THREE.TorusGeometry(0.114, 0.004, 4, 18), std(0x1a1c1e, 0.5, 0.4), 0, 0.78, 0, g).rotation.x = Math.PI / 2;
  const brass = std(0xb08d3c, 0.35, 0.85); cyl(0.022, 0.026, 0.09, brass, 0, 1.21, 0, g, 10); cyl(0.014, 0.014, 0.09, brass, 0.04, 1.21, 0, g, 8).rotation.z = Math.PI / 2;
  for (const s of [-1, 1]) cyl(0.028, 0.028, 0.02, std(0xc9ccce, 0.3, 0.8), 0.085, 1.21 + s * 0.035, 0, g, 14).rotation.z = Math.PI / 2;
  schatten(0, 0, 0.42, 0.42, g); return g; }
function wallTex(wm, hm, blueH, diag) { const P = 384; return canvas(wm * P, hm * P, (g, W, H) => { g.fillStyle = '#e6e3dd'; g.fillRect(0, 0, W, H);
  const bw = 0.25 * P, bh = 0.12 * P; for (let r = 0, y = 0; y < H; r++, y += bh) for (let x = -(r % 2) * bw / 2; x < W; x += bw) { g.fillStyle = `rgba(${Math.random() < 0.5 ? '255,255,255' : '90,80,65'},${Math.random() * 0.09})`; g.fillRect(x, y, bw, bh); g.fillStyle = '#c4c0b8'; g.fillRect(x, y, bw, 3); g.fillRect(x, y, 3, bh); }
  g.save(); g.beginPath(); const by = H - blueH * P; g.moveTo(0, by); if (diag) { g.lineTo(W * 0.74, by); g.lineTo(W * 0.83, by + 0.45 * P); g.lineTo(W, by + 0.45 * P); } else g.lineTo(W, by); g.lineTo(W, H); g.lineTo(0, H); g.clip(); kacheln(g, F.blau, 0, by, W, H - by, 1.4 * P, 0.46 * P); g.restore();
  const s = g.createLinearGradient(0, H - 0.45 * P, 0, H); s.addColorStop(0, 'rgba(0,0,0,0)'); s.addColorStop(1, 'rgba(0,0,0,.38)'); g.fillStyle = s; g.fillRect(0, H - 0.45 * P, W, 0.45 * P);
  g.fillStyle = '#9a7848'; g.fillRect(0, H - 0.07 * P, W, 0.05 * P); }).t; }
export function buildRoom() {
  const floorC = canvas(1024, 1024, g => { for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { g.save(); g.translate(x * 256 + 128, y * 256 + 128); g.scale((x * 7 + y * 3) % 3 ? 1 : -1, (x + y * 5) % 4 < 2 ? 1 : -1); g.drawImage(F.boden, -129, -129, 258, 258); g.restore(); } });
  floorC.t.wrapS = floorC.t.wrapT = THREE.RepeatWrapping; floorC.t.repeat.set(4, 4);
  const { X, Z1, H } = HALLE, L = Z1 - WALL_Z;
  floorC.t.repeat.set(2 * X / 2.4, L / 2.4);
  mesh(new THREE.PlaneGeometry(2 * X, L), std(0xa9a6a2, 0.95, 0, { map: floorC.t }), 0, 0, (Z1 + WALL_Z) / 2).rotation.x = -Math.PI / 2;
  const basic = map => new THREE.MeshBasicMaterial({ map, color: 0xe4e2de, toneMapped: false });
  cell.back = mesh(new THREE.PlaneGeometry(3.6, 3.4), basic(wallTex(3.6, 3.4, 1.85, true)), 0, 1.7, WALL_Z);
  cell.side = basic(wallTex(3, 3.4, 1.2, false));
  for (const s of [-1, 1]) mesh(new THREE.PlaneGeometry(2.6, 3.4), cell.side, s * 3.1, 1.7, WALL_Z);
  const first = scene.children.length;
  // Lüftungskanäle
  const zinc = std(0xaeb4b8, 0.38, 0.8), pipe = std(0x9da3a8, 0.4, 0.7);
  box(2.6, 0.42, 0.5, zinc, 0.9, 3.05, -1.08); for (const x of [-0.2, 0.75, 1.7]) box(0.04, 0.45, 0.53, pipe, x, 3.05, -1.08);
  tube([[-0.45, 3.45, -0.9], [-0.42, 2.95, -1.0], [-0.14, 2.65, -1.1], [-0.12, 2.3, -1.12]], 0.11, pipe);
  // Absaugarm: gerippter blauer Schlauch + schwarzer Trichter
  const rib = canvas(64, 64, g => { g.fillStyle = '#4a7db5'; g.fillRect(0, 0, 64, 64); g.fillStyle = '#2f5d91'; g.fillRect(0, 0, 14, 64); }); rib.t.wrapS = THREE.RepeatWrapping; rib.t.repeat.set(70, 1);
  tube([[-0.1, 2.0, -1.16], [0.05, 1.82, -1.1], [0.19, 1.95, -1.05], [0.24, 2.4, -1.05], [0.38, 2.6, -1.0], [0.48, 2.3, -0.95], [0.48, 1.9, -0.92]], 0.095, std(0xffffff, 0.45, 0.1, { map: rib.t }), scene, 36);
  cyl(0.14, 0.15, 0.2, zinc, -0.1, 2.13, -1.16); box(0.28, 0.14, 0.14, std(0x25272a, 0.5, 0.4), -0.11, 2.33, -1.2);
  const hood = new THREE.Group(); hood.position.set(0.48, 1.72, -0.9); hood.rotation.set(-0.25, 0, 0.18); scene.add(hood);
  const black = std(0x16181b, 0.4, 0.3, { side: THREE.DoubleSide });
  mesh(new THREE.CylinderGeometry(0.095, 0.19, 0.24, 14, 1, true), black, 0, -0.02, 0, hood); cyl(0.098, 0.098, 0.12, black, 0, 0.16, 0, hood);
  mesh(new THREE.TorusGeometry(0.19, 0.008, 4, 14), black, 0, -0.14, 0, hood).rotation.x = Math.PI / 2;
  const flap = box(0.025, 0.11, 0.012, std(0xc62a20, 0.4), 0.02, 0.14, 0.1, hood); obj.hood = hood; obj.flap = flap;
  // Vorhangstange + Lamellenvorhänge
  const red = new THREE.MeshStandardMaterial({ color: 0xd8d0d0, map: fotoTex('vorhang'), roughness: 0.25, side: THREE.DoubleSide });
  for (const s of [-1, 1]) { const x = s * 1.25; tube([[x, 2.2, WALL_Z], [x, 2.2, -0.5], [x, 2.2, 0.35]], 0.018, pipe);
    for (let i = 0; i < 6; i++) { const w = 0.27, geo = new THREE.PlaneGeometry(w, 2.0, 10, 3), p = geo.attributes.position;
      for (let k = 0; k < p.count; k++) { const u = p.getX(k) / w, v = p.getY(k) / 2; p.setZ(k, Math.sin(u * 7 + i * 2.1 + v * 2) * 0.028 * (1.1 - v) + u * 0.04); } geo.computeVertexNormals();
      const c = mesh(geo, red, x + (i % 2) * 0.025 * s, 1.17, WALL_Z + 0.16 + i * 0.215); c.rotation.y = Math.PI / 2;
      cell.inner[s < 0 ? 0 : 1].push(c, mesh(new THREE.TorusGeometry(0.028, 0.004, 4, 14), zinc, x, 2.19, WALL_Z + 0.16 + i * 0.215)); } }
  cell.inner[0].push(scene.children.find(o => o.geometry?.type === 'TubeGeometry' && o.geometry.parameters.path.points[0].x === -1.25)); cell.inner[1].push(scene.children.find(o => o.geometry?.type === 'TubeGeometry' && o.geometry.parameters.path.points[0].x === 1.25));
  cell.inner[0].push(tube([[-1.25, 2.2, 0.35], [-1.25, H, 0.35]], 0.015, pipe)); cell.inner[1].push(tube([[1.25, 2.2, 0.35], [1.25, H, 0.35]], 0.015, pipe));
  // Schweißtisch mit Lochraster
  const steel = std(0x8d8d8a, 0.55, 0.65, { roughnessMap: tex('metal_Roughness') }), leg = std(0x141518, 0.45, 0.5);
  box(1.2, 0.025, 0.7, steel, 0, TABLE_Y - 0.0135, -0.8);
  mesh(new THREE.PlaneGeometry(1.2, 0.7), std(0x9c9c9c, 0.5, 0.35, { map: fotoTex('tisch') }), 0, TABLE_Y, -0.8).rotation.x = -Math.PI / 2;
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) { box(0.08, TABLE_Y - 0.05, 0.08, leg, sx * 0.55, TABLE_Y / 2, -0.8 + sz * 0.3); cyl(0.035, 0.04, 0.025, steel, sx * 0.55, 0.012, -0.8 + sz * 0.3); }
  for (let i = 0; i < 6; i++) cyl(0.012, 0.012, 0.025, steel, -0.25 + i * 0.085, TABLE_Y + 0.012, -1.11);
  for (const x of [0.36, 0.46]) { cyl(0.011, 0.011, 0.07, steel, x, TABLE_Y + 0.035, -1.05); cyl(0.017, 0.019, 0.1, std(0x8a4f27, 0.6), x, TABLE_Y + 0.12, -1.05); cyl(0.004, 0.004, 0.13, steel, x, TABLE_Y + 0.23, -1.05); }
  // Wandtafel SP2
  const board = canvas(800, 560, g => { g.fillStyle = '#f4f4f1'; g.fillRect(0, 0, 800, 560); g.fillStyle = '#111'; g.font = 'bold 130px Arial'; g.fillText('SP2', 20, 150); });
  box(0.8, 0.56, 0.015, std(0xffffff, 0.7, 0, { map: board.t }), 0, 1.53, WALL_Z + 0.01);
  const z = WALL_Z + 0.05;
  box(0.035, 0.12, 0.022, std(0x8a5a2e, 0.7), -0.29, 1.54, z); box(0.03, 0.14, 0.035, std(0x3a3a3a, 0.5, 0.7), -0.29, 1.42, z);
  const yellow = std(0xf0c419, 0.35); mesh(new THREE.TorusGeometry(0.085, 0.008, 4, 14, Math.PI), std(0x222222, 0.4), -0.14, 1.66, z); for (const s of [-1, 1]) { const e = mesh(new THREE.SphereGeometry(0.05, 10, 7), yellow, -0.14 + s * 0.075, 1.63, z); e.scale.set(0.75, 1.15, 0.7); }
  for (const s of [-1, 1]) tube([[0.02 + s * 0.03, 1.33, z], [0.02 - s * 0.012, 1.62, z], [0.02 + s * 0.015, 1.76, z]], 0.006, std(0x222222, 0.4, 0.8));
  // Schweißhelm (bedienbar)
  const helm = new THREE.Group(); helm.position.set(0.24, 1.55, WALL_Z + 0.09); scene.add(helm); const white = std(0xeeeae0, 0.35);
  relief('helm', 0.238, 0.4, 0.085, helm, 0, 0.02, -0.075, 0.35);
  obj.helm = helm;
  // Lampen, Kabelkanäle, Notaus, CEE
  const cable = std(0x111214, 0.5), conduit = std(0xc9c9c4, 0.5);
  for (const x of [-1.08, -0.93, -0.72, 1.0, 1.08]) cyl(0.012, 0.012, 1.7, conduit, x, 2.15, WALL_Z + 0.02);
  tube([[-0.6, TABLE_Y, WALL_Z + 0.02], [-0.6, 1.75, WALL_Z + 0.03], [-0.75, 1.98, WALL_Z + 0.15]], 0.008, cable); tube([[-0.6, 1.75, WALL_Z + 0.03], [-0.48, 1.95, WALL_Z + 0.15]], 0.008, cable);
  for (const [x, y] of [[-0.78, 2.0], [-0.45, 1.97]]) { const l = box(0.17, 0.08, 0.05, cable, x, y, WALL_Z + 0.17); l.rotation.set(0.5, 0, x < -0.6 ? 0.25 : -0.3); box(0.14, 0.055, 0.005, new THREE.MeshBasicMaterial({ color: 0xfff8e0 }), 0, 0, 0.027, l); }
  box(0.11, 0.11, 0.06, std(0xf2c200, 0.4), -0.72, 1.6, WALL_Z + 0.04); const stop = cyl(0.03, 0.035, 0.04, std(0xc81e14, 0.3), -0.72, 1.6, WALL_Z + 0.09); stop.rotation.x = Math.PI / 2; obj.notaus = stop;
  box(0.13, 0.14, 0.07, std(0x33363a, 0.5), -0.93, 1.58, WALL_Z + 0.04);
  for (const x of [-0.93, 1.0]) { box(0.09, 0.2, 0.09, std(0xa3201a, 0.4), x, 1.14, WALL_Z + 0.05); tube([[x, 1.05, WALL_Z + 0.08], [x + 0.03, 0.5, WALL_Z + 0.07], [x * 0.9, 0.02, -1.0]], 0.012, cable); }
  for (const x of [-0.8, -0.66]) box(0.11, 0.11, 0.05, std(0xbfc2c4, 0.5), x, 1.2, WALL_Z + 0.03);
  // MAG-Gerät auf Rollen: Front aus Foto der echten Zelle (ohne Herstellernamen)
  const m = new THREE.Group(); m.position.set(0.92, 0, -0.62); m.rotation.y = -0.35; scene.add(m);
  const blech = std(0xc6c8c9, 0.45, 0.35, { map: fotoTex('blech', 1, 2) }), rot = std(0x9d1f19, 0.38, 0.3), schwarz = std(0x16171a, 0.55, 0.2), nabe = std(0xb7bbbe, 0.3, 0.8);
  box(0.36, 0.69, 0.5, blech, 0, 0.485, 0, m);
  for (const s of [-1, 1]) { box(0.012, 0.71, 0.505, rot, s * 0.184, 0.49, -0.004, m); box(0.016, 0.05, 0.51, schwarz, s * 0.176, 0.855, 0, m); }
  box(0.34, 0.028, 0.47, schwarz, 0, 0.842, 0, m); box(0.3, 0.035, 0.2, schwarz, 0, 0.885, -0.13, m).rotation.x = 0.28;
  cyl(0.016, 0.016, 0.34, schwarz, 0, 0.855, 0.272, m, 10).rotation.z = Math.PI / 2; for (const s of [-1, 1]) box(0.022, 0.03, 0.05, schwarz, s * 0.16, 0.85, 0.255, m);
  const front = mesh(new THREE.PlaneGeometry(0.345, 0.66), std(0xb6b6b6, 0.55, 0.1, { map: fotoTex('geraet') }), 0, 0.49, 0.2515, m);
  for (const s of [-1, 1]) { const rad = (z, R, r) => { mesh(new THREE.TorusGeometry(R, r, 8, 18), schwarz, s * 0.195, R + r, z, m).rotation.y = Math.PI / 2; cyl(R * 0.62, R * 0.62, 0.03, nabe, s * 0.195, R + r, z, m, 14).rotation.z = Math.PI / 2; };
    rad(-0.16, 0.078, 0.028); rad(0.2, 0.042, 0.018); box(0.05, 0.012, 0.06, nabe, s * 0.175, 0.135, 0.2, m); box(0.008, 0.08, 0.035, nabe, s * 0.214, 0.095, 0.2, m); box(0.008, 0.08, 0.035, nabe, s * 0.176, 0.095, 0.2, m); }
  cyl(0.022, 0.028, 0.07, schwarz, 0.11, 0.2, 0.275, m, 10).rotation.x = 1.2;
  const sw = box(0.036, 0.055, 0.022, std(0x1c1d20, 0.4), -0.117, 0.588, 0.262, m); sw.rotation.z = 0.25;
  const lamp = mesh(new THREE.SphereGeometry(0.008, 8, 6), new THREE.MeshBasicMaterial({ color: 0x333333 }), -0.117, 0.632, 0.256, m); obj.netz = sw; obj.lamp = lamp; obj.machine = m;
  schatten(0.92, -0.62, 0.66, 0.8); schatten(0, -0.8, 1.55, 1.0).material = schattenM;
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) schatten(sx * 0.55, -0.8 + sz * 0.3, 0.24, 0.24, scene, 0.006);
  obj.gas = gasflasche(1.12, -1.05);
  obj.valve = mesh(new THREE.TorusGeometry(0.045, 0.012, 4, 14), std(0xc81e14, 0.4), 1.12, 1.3, -1.05); obj.valve.rotation.x = Math.PI / 2;
  cell.parts = scene.children.slice(first);
  // Wandschild im Stil des Werkstatt-Standards (Text, Logofarbe)
  // Schild wie im Standard-Raum: Schrift in Logofarbe + BBS-Logo ohne Spruch
  const sign = canvas(1600, 320); const logo = new Image();
  const zeichne = () => { const g = sign.g; g.fillStyle = '#fbfcfc'; g.fillRect(0, 0, 1600, 320); g.strokeStyle = '#637d96'; g.lineWidth = 8; g.strokeRect(14, 14, 1572, 292); g.fillStyle = '#637d96'; g.font = "bold 130px 'Arial Narrow', Arial"; g.textBaseline = 'middle'; g.fillText('VR- WERKSTATT', 56, 165, 900);
    if (logo.width) { const k = Math.min(560 / logo.width, 250 / logo.height); g.drawImage(logo, 1560 - logo.width * k, 160 - logo.height * k / 2, logo.width * k, logo.height * k); } sign.t.needsUpdate = true; };
  logo.onload = zeichne; logo.src = window.__A.tex.logo; zeichne();
  mesh(new THREE.PlaneGeometry(2.0, 0.4), new THREE.MeshBasicMaterial({ map: sign.t, toneMapped: false }), 0, 2.97, -0.8);
}
export async function buildModels(register) {
  const put = async (name, size, axis, x, y, z, ry = 0, parent = scene) => { const o = await model(name, size, axis); o.position.set(x, y, z); o.rotation.y = ry; parent.add(o); return o; };
  await put('metal-bench-vise', 0.17, 'y', -0.51, TABLE_Y, -0.62, 0.3);
  const gl = new THREE.Group(); gl.position.set(-0.08, 1.24, WALL_Z + 0.06); scene.add(gl);
  for (const [s, x, y, z] of [[-1, 0.05, 0.19, -0.02], [1, -0.02, 0.17, 0.008]]) for (let i = 0; i < 3; i++) relief('handschuh', 0.32, 0.392, 0.022, gl, x, y, z - i * 0.005, 0.85, s < 0); cell.gloves = gl.clone(); register.gloves(gl);
  const c = await model('bar-clamp', 0.12, 'y'); register.clamps(c);
}
