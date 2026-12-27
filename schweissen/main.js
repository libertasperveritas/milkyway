import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { scene, std, mesh, box, cyl, canvas, tex } from './base.js';
import { buildRoom, buildModels, ladeFotos, obj, TABLE_Y, WALL_Z } from './room.js';
import * as W from './weld.js';
import * as LI from './licht.js';
import * as TU from './tut.js';
import { cell } from './room.js';
import { addHalle } from './halle.js';
import { kabinen, zusammenfassen } from './kabinen.js';
const VERSION = 'v1.1', Q = new URLSearchParams(location.search), V = (x, y, z) => new THREE.Vector3(x, y, z);
const renderer = new THREE.WebGLRenderer({ antialias: true }); renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5)); renderer.setSize(innerWidth, innerHeight);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.xr.enabled = true; renderer.xr.setFoveation(0.6); document.body.appendChild(renderer.domElement);
scene.background = new THREE.Color(0xdde3e8);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
const rig = new THREE.Group(); scene.add(rig); const camera = new THREE.PerspectiveCamera(60, innerWidth / innerHeight, 0.02, 30); rig.add(camera); camera.position.set(0, 1.55, 0.55);
const controls = new OrbitControls(camera, renderer.domElement); controls.target.set(0, 1.12, -0.85); controls.minDistance = 0.35; controls.maxDistance = 8; controls.update();
scene.add(new THREE.HemisphereLight(0xffffff, 0x777066, 0.55)); const sun = new THREE.DirectionalLight(0xfff4e6, 0.8); sun.position.set(1, 3, 1.5); scene.add(sun);
// ---------- Zustand ----------
const S = { gloves: false, helm: false, vent: false, gas: false, power: false, a: false, b: false, c1: false, c2: false, ground: false, result: null, msg: '', msgT: 0, hints: true, wp: 1 };
const items = []; // {o, id, label, type:'grab'|'act', act(), snap:{pos,quat}, done}
const say = t => { S.msg = t; S.msgT = 5; dirty = true; }; let dirty = true;
await ladeFotos();
buildRoom();
// Werkstücke (Baustahl) – Grundblech und Steg
const steelW = std(0xc9c6bf, 0.5, 0.55, { roughnessMap: tex('metal_Roughness'), normalMap: tex('metal_NormalGL') });
function part(w, h, d) { const g = new THREE.Group(); box(w, h, d, steelW, 0, 0, 0, g); scene.add(g); return g; }
const A = part(0.2, 0.008, 0.1), B = part(0.2, 0.06, 0.008);
const AT = V(0, TABLE_Y + 0.0042, -0.72), BT = V(0, TABLE_Y + 0.0385, -0.72);
const home = { A: [V(-0.3, TABLE_Y + 0.0042, -0.6), 0.35], B: [V(0.27, TABLE_Y + 0.005, -0.6), -0.4] };
function layHome() { A.position.copy(home.A[0]); A.rotation.set(0, home.A[1], 0); B.position.copy(home.B[0]); B.rotation.set(Math.PI / 2, 0, home.B[1]); }
layHome();
const ghost = (w, h, d, p) => { const m = mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshBasicMaterial({ color: 0x35d06a, transparent: true, opacity: 0.3, depthWrite: false }), p.x, p.y, p.z); m.visible = false; return m; };
items.push({ o: A, quat: new THREE.Quaternion(), id: 'a', label: 'Grundblech', type: 'grab', target: AT, ghost: ghost(0.2, 0.008, 0.1, AT), rest: TABLE_Y + 0.0042 });
items.push({ o: B, quat: new THREE.Quaternion(), id: 'b', label: 'Stegblech', type: 'grab', target: BT, ghost: ghost(0.2, 0.06, 0.008, BT), rest: TABLE_Y + 0.0042, need: 'a', needMsg: 'Erst das Grundblech auf die grüne Fläche legen.' });
// Masseklemme
const clampG = new THREE.Group(); { const m = std(0xb8bcc0, 0.35, 0.9), g = std(0x1e1f22, 0.5); for (const s of [-1, 1]) { box(0.11, 0.012, 0.02, m, 0, 0.018 * s + 0.02, 0, clampG).rotation.z = s * 0.13; box(0.06, 0.016, 0.022, g, 0.075, 0.03 * s + 0.02, 0, clampG).rotation.z = s * 0.2; } cyl(0.012, 0.012, 0.03, g, 0.02, 0.02, 0, clampG).rotation.x = Math.PI / 2; }
scene.add(clampG); const GT = V(0.585, TABLE_Y - 0.03, -0.62), GH = V(0.75, 0.98, -0.45); clampG.position.copy(GH);
items.push({ o: clampG, id: 'ground', label: 'Masseklemme', type: 'grab', target: GT, ghost: ghost(0.1, 0.06, 0.04, GT), rest: TABLE_Y });
const earth = new THREE.Mesh(new THREE.BufferGeometry(), std(0x111214, 0.5)); earth.frustumCulled = false; scene.add(earth); let earthKey = '';
// Geräte
const act = (o, id, label, fn) => items.push({ o, id, label, type: 'act', act: fn });
act(obj.helm, 'helm', 'Schweißhelm aufsetzen', () => { S.helm = !S.helm; obj.helm.visible = !S.helm; say(S.helm ? 'Helm auf – Automatikfilter bereit.' : 'Helm abgenommen.'); });
act(obj.hood, 'vent', 'Absaugung ein/aus', () => { S.vent = !S.vent; obj.flap.rotation.z = S.vent ? 1.57 : 0; say('Absaugung ' + (S.vent ? 'läuft.' : 'aus.')); });
act(obj.valve, 'gas', 'Gasflaschenventil auf/zu', () => { S.gas = !S.gas; obj.valve.rotation.z += S.gas ? 2 : -2; say('Schutzgas ' + (S.gas ? 'offen (M21, 12 l/min, Demowert).' : 'zu.')); });
act(obj.netz, 'power', 'Gerät ein/aus', () => { S.power = !S.power; obj.netz.rotation.z = S.power ? -0.5 : 0.5; obj.lamp.material.color.set(S.power ? 0x30ff60 : 0x333333); say('MAG-Gerät ' + (S.power ? 'ein. Draht 1,0 mm.' : 'aus.')); });
act(obj.notaus, 'stop', 'Not-Aus', () => { S.power = false; obj.netz.rotation.z = 0.5; obj.lamp.material.color.set(0x333333); say('Not-Aus: Gerät stromlos.'); });
let glovesObj = null; const clamps = [];
// ---------- Brenner ----------
const torch = new THREE.Group(); scene.add(torch); // Ursprung = Düsenende, +y = Richtung Griff
{ const cu = std(0xb87333, 0.3, 0.9), br = std(0x9a9ea3, 0.3, 0.9), bk = std(0x151618, 0.45), blue = std(0x1f5fb4, 0.4);
  cyl(0.0006, 0.0006, 0.012, cu, 0, -0.006, 0, torch, 6); cyl(0.011, 0.009, 0.045, br, 0, 0.022, 0, torch); cyl(0.012, 0.012, 0.03, bk, 0, 0.058, 0, torch);
  cyl(0.007, 0.007, 0.07, br, 0, 0.105, 0, torch);
  const h = new THREE.Group(); h.position.set(0, 0.138, 0); h.rotation.x = 0.75; torch.add(h);
  cyl(0.017, 0.015, 0.14, blue, 0, 0.068, 0, h); cyl(0.019, 0.019, 0.015, bk, 0, 0.005, 0, h); cyl(0.012, 0.016, 0.05, bk, 0, 0.16, 0, h); box(0.012, 0.045, 0.012, std(0xc81e14, 0.4), 0, 0.045, 0.022, h);
  torch.userData.tail = new THREE.Object3D(); torch.userData.tail.position.set(0, 0.18, 0); h.add(torch.userData.tail); }
const hose = new THREE.Mesh(new THREE.BufferGeometry(), std(0x151618, 0.55)); hose.frustumCulled = false; scene.add(hose); let hoseKey = '';
const REST = { p: V(0.4, TABLE_Y + 0.025, -0.55), e: new THREE.Euler(0, -0.3, Math.PI / 2 - 0.05) };
function torchRest() { scene.add(torch); torch.position.copy(REST.p); torch.rotation.copy(REST.e); }
torchRest();
const T = { mode: 'rest', trigger: false, x: -0.1, work: 45, travel: 10, stick: 12, lat: 0 }; // Desktop-Führung
items.push({ o: torch, id: 'torch', label: 'Brenner aufnehmen', type: 'torch' });
items.push({ o: TU.panel, id: 'panel', label: 'Fenster', type: 'act', act: () => TU.klick(lastUV) });
function torchDesktop() { const w = T.work * Math.PI / 180, tr = T.travel * Math.PI / 180;
  const a = V(-Math.sin(tr), Math.cos(tr) * Math.sin(w), Math.cos(tr) * Math.cos(w));
  const n = V(0, -a.z, a.y).normalize();
  const hit = V(T.x, 0, 0); const p = hit.clone().addScaledVector(a, T.stick / 1000).addScaledVector(n, T.lat / 1000);
  W.frame.updateMatrixWorld(); torch.position.copy(W.frame.localToWorld(p)); torch.quaternion.setFromUnitVectors(V(0, 1, 0), a).premultiply(W.frame.quaternion); }
function cable(meshObj, key, pts, r) { const k = pts.map(p => p.toArray().map(v => v.toFixed(2))).join(); if (k !== key) { meshObj.geometry.dispose(); meshObj.geometry = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 28, r, 6); } return k; }
// ---------- Aktionen ----------
function canWeld() { if (!S.gloves) return 'Stopp: erst die Handschuhe anziehen.'; if (!S.a) return S.wp ? 'Erst beide Bleche zum T-Stoß setzen.' : 'Erst das Blech auf die grüne Fläche legen.'; if (S.wp && !S.b) return 'Erst beide Bleche zum T-Stoß setzen.'; if (!S.power) return 'Das Gerät ist aus.'; if (!S.ground) return 'Kein Lichtbogen: Masseklemme fehlt.'; return ''; }
function trigger(on) { if (on) { const why = canWeld(); if (why) { if (why.startsWith('Stopp')) TU.Z.ohneSchutz++; say(why); return; } } T.trigger = on; if (on && !S.helm) { TU.Z.ohneSchutz++; say('Ohne Helm! Sofort loslassen und den Schweißhelm aufsetzen.'); } }
function takeTorch() { say(S.wp === 2 ? 'Brenner in der Hand. Zünde unten und schweiße nach oben.' : 'Brenner in der Hand. Zünde am linken Ende der Naht.'); }
function finish() { T.trigger = false; if (!W.data.samples.length) return say('Noch keine Naht zum Prüfen.'); if (TU.Z.phase !== 'arbeit' && TU.Z.phase !== 'fenster') return; if (T.mode === 'desk') leaveTorch(); TU.Z.phase = 'selbst'; TU.draw(); }
function restart() { W.reset(); layHome(); clampG.position.copy(GH); for (const k of ['a', 'b', 'c1', 'c2', 'ground']) S[k] = false; clamps.forEach(c => c.o.position.copy(c.home)); torchRest(); T.mode = 'rest'; T.trigger = false; S.result = null; TU.Z.ohneSchutz = 0; if (TU.Z.phase !== 'fenster' && TU.Z.phase !== 'check') TU.Z.phase = 'arbeit'; TU.draw(); document.querySelector('#copy').hidden = true; say('Neuer Versuch: Bleche auflegen.'); }
function release(it) { // Ablegen mit Fangbereich
  const o = it.o; it.ghost && (it.ghost.visible = false);
  const flat = V(o.position.x - it.target.x, 0, o.position.z - it.target.z).length();
  if (flat < 0.08 && Math.abs(o.position.y - it.target.y) < 0.2) { if (it.need && !S[it.need]) say(it.needMsg); else { o.position.copy(it.target); o.quaternion.copy(it.quat || new THREE.Quaternion()); S[it.id] = true; say(it.label + ' sitzt.'); TU.pruefeCheck(); return; } }
  S[it.id] = false;
  if (it.id === 'ground') o.position.copy(GH); else if (it.home) { o.position.copy(it.home); o.quaternion.identity(); } else { o.position.y = it.rest; o.position.x = THREE.MathUtils.clamp(o.position.x, -0.45, 0.45); o.position.z = THREE.MathUtils.clamp(o.position.z, -1.05, -0.52); if (it.id === 'b') o.rotation.set(Math.PI / 2, 0, o.rotation.z); else o.rotation.set(0, o.rotation.y, 0); }
  dirty = true;
}
function grabStart(it) { if ((it.id === 'a' || it.id === 'b') && W.coverage() > 0) { say('Die Teile sind angeschweißt. Für neue Bleche: „Neu“.'); return false; } S[it.id] = false; if (it.id === 'a') { S.b = false; if (B.position.distanceTo(items.find(i => i.id === 'b').target) < 0.01) { B.position.copy(home.B[0]); B.rotation.set(Math.PI / 2, 0, home.B[1]); } } it.ghost && (it.ghost.visible = true); dirty = true; return true; }
function use(it) { if (it.type === 'act') it.act(); if (it.id !== 'panel') queueMicrotask(TU.pruefeCheck); if (it.id === 'gloves') { S.gloves = !S.gloves; it.o.visible = !S.gloves; say(S.gloves ? 'Lederhandschuhe an.' : 'Handschuhe ausgezogen.'); } dirty = true; }
buildModels({
  gloves: o => { glovesObj = o; items.push({ o, id: 'gloves', label: 'Handschuhe anziehen', type: 'act', act: () => {} }); },
  clamps: c => { [-0.125, 0.125].forEach((x, i) => { const o = i ? c.clone() : c; const h = V(-0.3 - i * 0.1, TABLE_Y, -0.98); o.position.copy(h); scene.add(o);
    const t = V(x, TABLE_Y, -0.775); const it = { o, id: 'c' + (i + 1), label: 'Schraubzwinge ' + (i + 1), type: 'grab', target: t, home: h, ghost: ghost(0.04, 0.12, 0.08, V(x, TABLE_Y + 0.06, t.z)), rest: TABLE_Y, need: 'b', needMsg: 'Erst die Bleche setzen, dann spannen.' };
    if (S.wp === 0) it.need = 'a';
    clamps.push(it); items.push(it); }); },
}).then(halle);
// ---------- Drei Werkstücke ----------
const linie = box(0.2, 0.0006, 0.0022, new THREE.MeshBasicMaterial({ color: 0xf4f4ee }), 0, TABLE_Y + 0.0086, -0.72); linie.visible = false;
const halter = new THREE.Group(); scene.add(halter); halter.visible = false; { const st = std(0x2b2e33, 0.45, 0.7);
  box(0.16, 0.012, 0.12, st, -0.004, TABLE_Y + 0.006, -0.745, halter); box(0.035, 0.27, 0.03, st, -0.004, TABLE_Y + 0.14, -0.73, halter); for (const h of [0.075, 0.265]) box(0.06, 0.022, 0.03, std(0xb52a20, 0.4, 0.3), -0.004, TABLE_Y + h, -0.722, halter); }
function setStueck(i) {
  if (T.mode === 'desk') leaveTorch();
  S.wp = i; S.result = null; W.setStueck(i); const f = W.frame;
  if (i === 2) { f.position.set(0, TABLE_Y + 0.17, -0.70); f.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(V(0, 1, 0), V(0, 0, 1), V(1, 0, 0))); }
  else { f.position.set(0, TABLE_Y + 0.0085, i ? -0.716 : -0.72); f.quaternion.identity(); }
  f.updateMatrixWorld(true);
  for (const [id, l] of [['a', V(0, -0.0043, i ? -0.004 : 0)], ['b', V(0, 0.030, -0.004)]]) { const it = items.find(x => x.id === id); it.target.copy(f.localToWorld(l)); it.quat.copy(f.quaternion); it.ghost.position.copy(it.target); it.ghost.quaternion.copy(it.quat); it.ghost.visible = false; }
  B.visible = i > 0; halter.visible = i === 2; for (const c of clamps) { c.o.visible = i < 2; c.need = i ? 'b' : 'a'; c.ghost.visible = false; }
  restart(); wahlTasten(); T.work = i ? 45 : 90; T.travel = 10; dirty = true;
  say(`Werkstück ${i + 1}: ${W.PROFIL.titel} (${W.PROFIL.stufe}).`);
}
// Halle SP1–SP3 aufbauen, danach alles Ruhende zusammenfassen (weniger Draw-Calls)
async function halle() {
  const hall = new THREE.Group(); scene.add(hall); await addHalle(hall, cell.side);
  const neben = kabinen(cell, [A, B]);
  const fest = scene.children.filter(o => o.isMesh || o.isGroup);
  const beweglich = [W.frame, linie, halter, rig, torch, hose, earth, boardM, liveM, clampG, A, B, ...items.map(i => i.o), ...items.map(i => i.ghost), obj.helm, obj.hood, obj.flap, obj.lamp, obj.netz, obj.valve, obj.notaus];
  zusammenfassen(fest, beweglich);
  // auch die beweglichen Teile in sich zusammenfassen
  for (const g of [torch, clampG, A, B, obj.helm, glovesObj, ...clamps.map(c => c.o)]) zusammenfassen([...g.children], [torch.userData.tail.parent === g ? torch.userData.tail : null], g);
  const ruhend = LI.statische(scene, beweglich); window.__ruhend = ruhend;
  if (window.__A.licht && !Q.has('ohnelicht') && await LI.einsetzen(ruhend, window.__A.licht)) { window.__gebacken = true;
    // gemalte Kontaktschatten an ruhenden Teilen ersetzt jetzt das gebackene Licht
    scene.traverse(o => { if (o.userData.schatten) o.visible = false; }); }
  if (window.__A.env && !Q.has('ohnelicht')) { await LI.umgebung(window.__A.env); LI.uebrige(scene); }
  window.__ready = true;
}
// ---------- Tafeln ----------
const SICHER = [['Helm und Handschuhe', () => S.helm && S.gloves, 'Schau an die Wandtafel. Helm und Handschuhe anzielen und Trigger drücken.'], ['Absaugung, Gas, Gerät einschalten', () => S.vent && S.gas && S.power, 'Absaugarm, Ventil an der Gasflasche und Schalter am Gerät anzielen, Trigger drücken.']];
const MASSE = ['Masseklemme an den Tisch', () => S.ground, 'Die Klemme vom Gerät an die rechte Tischkante ziehen.'], PRUEF = ['Naht prüfen', () => !!S.result, 'Taste „Naht prüfen“.'];
const SPANNEN = ['Mit 2 Zwingen spannen', () => S.c1 && S.c2, 'Je eine Zwinge links und rechts neben die Bleche.'];
const NAHT = ['Naht schweißen', () => W.coverage() > 0.95];
const PLAN = [
  [...SICHER, ['Blech auflegen', () => S.a, 'Das Blech auf die grüne Fläche legen.'], SPANNEN, MASSE, [...NAHT, 'Düse 10–15 mm, quer 90°, leicht stechend, etwa 7 mm/s, auf der weißen Linie.'], PRUEF],
  [...SICHER, ['Grundblech und Steg zum T-Stoß', () => S.a && S.b, 'Grundblech auf die grüne Fläche, dann den Steg senkrecht darauf.'], SPANNEN, MASSE, [...NAHT, 'Düse 10–15 mm, 45° in die Kehle, leicht stechend, etwa 6 mm/s.'], PRUEF],
  [...SICHER, ['Bleche in den Halter setzen', () => S.a && S.b, 'Erst das Grundblech in den Halter, dann den Steg davor.'], MASSE, [...NAHT, 'Von unten nach oben, 45° in die Kehle, ruhig mit etwa 3 mm/s.'], PRUEF],
];
const board = canvas(900, 660); const boardM = mesh(new THREE.PlaneGeometry(0.72, 0.528), new THREE.MeshBasicMaterial({ map: board.t, toneMapped: false }), -0.86, 1.42, -0.95); boardM.rotation.y = 0.55;
const live = canvas(600, 300); const liveM = mesh(new THREE.PlaneGeometry(0.34, 0.17), new THREE.MeshBasicMaterial({ map: live.t, toneMapped: false, transparent: true }), 0, 1.22, -1.05);
function knopfBild(m, t, col) { m.material.map = canvas(256, 96, g => { g.fillStyle = col; g.fillRect(0, 0, 256, 96); g.fillStyle = '#fff'; g.font = 'bold 34px Arial'; g.textAlign = 'center'; g.fillText(t, 128, 60, 240); }).t; m.material.needsUpdate = true; }
const buttons = [['Naht prüfen', finish, '#1f7a43'], ['Neu', restart, '#637d96'], ['Messhilfen', () => { S.hints = !S.hints; dirty = true; }, '#444c55'], ['Alle Schritte', () => { if (TU.Z.stufe === 'e') alle = !alle; else { tippBis = performance.now() + 30000; setTimeout(() => dirty = true, 30100); } dirty = true; }, '#444c55']].map(([t, fn, col], i) => {
  const m = mesh(new THREE.PlaneGeometry(0.17, 0.064), new THREE.MeshBasicMaterial({ toneMapped: false }), -0.27 + i * 0.18, -0.305, 0, boardM); knopfBild(m, t, col); items.push({ o: m, id: 'btn' + i, label: t, type: 'act', act: fn }); return m; });
const wahl = W.STUECKE.map((s, i) => { const t = `${i + 1} ${s.kurz}`, m = mesh(new THREE.PlaneGeometry(0.232, 0.066), new THREE.MeshBasicMaterial({ toneMapped: false }), -0.242 + i * 0.242, 0.302, 0, boardM); items.push({ o: m, id: 'btnw' + i, label: t, type: 'act', act: () => setStueck(i) }); return m; });
function wahlTasten() { wahl.forEach((m, i) => knopfBild(m, `${i + 1} ${W.STUECKE[i].kurz}`, i === S.wp ? '#0b4f9c' : '#8b96a1')); }
wahlTasten();
function wrap(g, t, x, y, w, lh) { let line = ''; for (const word of t.split(' ')) { if (g.measureText(line + word).width > w && line) { g.fillText(line, x, y); y += lh; line = ''; } line += word + ' '; } g.fillText(line, x, y); return y + lh; }
let alle = false, tippBis = 0;
function drawBoard() { const g = board.g, st = TU.Z.stufe; g.fillStyle = '#f8f9fa'; g.fillRect(0, 0, 900, 660); g.fillStyle = '#637d96'; g.fillRect(0, 0, 900, 70); g.fillStyle = '#fff'; g.font = 'bold 38px Arial'; g.fillText(S.result ? `Schweißprotokoll: ${S.result.total} von 100` : `${S.wp + 1} ${W.PROFIL.titel} · ${TU.STUFE[st]}`, 24, 48);
  const STEPS = PLAN[S.wp], i = STEPS.findIndex(s => !s[1]());
  if (S.result) { let y = 120; g.font = '32px Arial'; for (const c of S.result.crit) { g.fillStyle = c.score >= 75 ? '#1f7a43' : '#8a5a00'; g.fillText(c.score >= 75 ? '✓' : '!', 28, y); g.fillStyle = '#16202a'; g.fillText(c.name, 70, y); g.fillText(c.value, 520, y); g.fillStyle = '#667'; g.fillText(c.soll, 710, y); y += 46; }
    g.fillStyle = '#16202a'; g.font = 'bold 30px Arial'; for (const t of S.result.notes.slice(0, 2)) y = wrap(g, '• ' + t, 24, y + 8, 850, 36);
  } else {
    if (st === 'p') { g.fillStyle = '#16202a'; g.font = '40px Arial'; wrap(g, `Kein Arbeitsplan: ${W.PROFIL.titel}, 200 mm.`, 40, 190, 820, 56); }
    else if (alle) { let y = 125; STEPS.forEach(([t, ok], k) => { const d = ok(); g.font = (k === i ? 'bold ' : '') + '34px Arial'; g.fillStyle = d ? '#1f7a43' : k === i ? '#0b4f9c' : '#4a5560'; g.fillText(d ? '✓' : k === i ? '▶' : '○', 28, y); g.fillText(t, 80, y); y += 54; }); }
    else { g.fillStyle = '#667'; g.font = '32px Arial'; g.fillText(i < 0 ? 'Fertig' : `Schritt ${i + 1} von ${STEPS.length}`, 40, 140); g.fillStyle = '#0b4f9c'; g.font = 'bold 48px Arial'; let y = wrap(g, i < 0 ? 'Alles erledigt.' : STEPS[i][0], 40, 210, 820, 60);
      if (i >= 0 && (st === 'e' || performance.now() < tippBis)) { g.fillStyle = '#2e7450'; g.font = '34px Arial'; wrap(g, (st === 'e' ? 'JETZT: ' : 'Tipp: ') + STEPS[i][2], 40, y + 20, 820, 46); } }
    g.fillStyle = '#16202a'; g.font = 'bold 30px Arial'; if (S.msg) wrap(g, S.msg, 24, 530, 850, 36);
    g.font = '26px Arial'; g.fillStyle = '#556'; g.fillText('Sollwerte sind DEMOWERTE (MODELL). ' + VERSION, 24, 640); }
  board.t.needsUpdate = true;
  const zeig = buttons[3], name = st === 'e' ? (alle ? 'Nur jetzt' : 'Alle Schritte') : 'Tipp'; zeig.visible = st !== 'p'; buttons[2].visible = st !== 'p'; if (zeig.userData.name !== name) { zeig.userData.name = name; knopfBild(zeig, name, '#444c55'); }
}
let liveKey = '';
function drawLive(r) { const on = S.hints && TU.Z.stufe !== 'p' && !S.result && (T.mode !== 'rest'); liveM.visible = on; liveM.renderOrder = 11; if (!on || !r.m) return; const P = W.PROFIL, m = r.m;
  const rows = [['Abstand', m.stick, P.stick, 'mm'], ['Arbeitswinkel', m.work, P.work, '°'], ['Anstellwinkel', m.travel, P.travel, '°'], ['Tempo', W.data.v || 0, P.speed, 'mm/s']];
  const key = rows.map(x => Math.round(x[1])).join() + r.arc; if (key === liveKey) return; liveKey = key; const g = live.g; g.clearRect(0, 0, 600, 300); g.fillStyle = 'rgba(15,20,28,.86)'; g.fillRect(0, 0, 600, 300); g.font = 'bold 44px Arial';
  rows.forEach(([n, v, [lo, hi], u], i) => { g.fillStyle = v >= lo && v <= hi ? '#5be38a' : '#ffb347'; g.fillText((v < lo ? '▲ ' : v > hi ? '▼ ' : '✓ ') + n, 20, 58 + i * 70); g.textAlign = 'right'; g.fillText((Math.abs(v) > 99 ? '–' : v.toFixed(0)) + ' ' + u, 580, 58 + i * 70); g.textAlign = 'left'; });
  live.t.needsUpdate = true; }
function protokoll(f) { const r = S.result, txt = ['Schweißprotokoll (Demowerte) ' + new Date().toLocaleString('de-DE'), W.PROFIL.name, `Stufe: ${TU.STUFE[TU.Z.stufe]} · Sicherheitscheck: ${TU.Z.check} · Zündversuche ohne Schutz: ${TU.Z.ohneSchutz}`, `Sterne: ${f.sterne}/7 · Messung: ${f.urteil} · Selbsteinschätzung: ${f.selbst}`, `Gesamt: ${r.total}/100`, ...r.crit.map(c => `${c.name}: ${c.value} (Soll ${c.soll}) -> ${c.score} %`), ...r.notes].join('\n');
  try { const alt = JSON.parse(localStorage.getItem('vr-schweissen') || '[]'); localStorage.setItem('vr-schweissen', JSON.stringify([...alt.slice(-49), txt])); } catch (e) {}
  const b = document.querySelector('#copy'); b.hidden = false; b.textContent = 'Protokoll kopieren'; b.onclick = () => navigator.clipboard?.writeText(txt).then(() => b.textContent = 'Kopiert').catch(() => {}); }
TU.init({
  checks: () => [['Schweißhelm', S.helm], ['Lederhandschuhe', S.gloves], ['Absaugung an', S.vent], ['Masseklemme am Tisch', S.ground]],
  stufe: () => { S.hints = TU.Z.stufe === 'e'; alle = false; dirty = true; },
  bestanden: () => say('Sicherheitscheck bestanden.'),
  ergebnis: () => W.evaluate(), daten: () => W.data,
  abgegeben: f => { S.result = W.evaluate(); dirty = true; protokoll(f); },
  nochmal: () => { if (T.mode === 'desk') leaveTorch(); restart(); },
  anfang: () => { if (T.mode === 'desk') leaveTorch(); restart(); for (const [id, k] of [['helm', 'helm'], ['gloves', 'gloves'], ['vent', 'vent'], ['gas', 'gas'], ['power', 'power']]) if (S[k]) use(items.find(i => i.id === id)); TU.Z.phase = 'fenster'; },
});
// ---------- Ton ----------
// Echte MIG/MAG-Aufnahme: "Welding_MIG_metal_light.wav" von markpSFX, freesound.org/s/262189, CC BY 3.0 (gekürzt, als Schleife)
let ac, gain; function sound(on) { if (!ac) return; gain.gain.setTargetAtTime(on ? 0.8 : 0, ac.currentTime, 0.02); }
function initSound() { if (ac || Q.has('stumm')) return; ac = new AudioContext(); gain = ac.createGain(); gain.gain.value = 0; gain.connect(ac.destination);
  const b = atob(window.__A.sound.split(',')[1]), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i);
  ac.decodeAudioData(u.buffer).then(buf => { const s = ac.createBufferSource(); s.buffer = buf; s.loop = true; s.loopStart = 0.1; s.loopEnd = 3.3; s.connect(gain); s.start(); window.__ton = buf.duration; }); }
addEventListener('pointerdown', initSound);
// ---------- Desktop ----------
const ray = new THREE.Raycaster(), mouse = new THREE.Vector2(); let held = null, down = null; const keys = {};
let lastUV = null; function pickItem(r) { let best = null, bd = 1e9; for (const it of items) { if (!it.o.visible) continue; const h = r.intersectObject(it.o, true)[0]; if (h && h.distance < bd) { bd = h.distance; best = it; lastUV = h.uv; } } return best; }
const setMouse = e => { mouse.set(e.clientX / innerWidth * 2 - 1, -e.clientY / innerHeight * 2 + 1); ray.setFromCamera(mouse, camera); };
const el = renderer.domElement;
el.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY]; if (T.mode === 'desk' && e.button === 0) { setMouse(e); const p = pickItem(ray)?.id; if (!p?.startsWith('btn') && p !== 'panel') trigger(true); } });
addEventListener('pointerup', e => { if (T.mode === 'desk') trigger(false); if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 6 || e.target !== el || e.button !== 0) return; setMouse(e);
  if (held) { release(held); held = null; return; } const it = pickItem(ray); if (!it) return;
  if (T.mode === 'desk') { if (it.id.startsWith('btn') || it.id === 'panel') it.act(); return; }
  if (it.type === 'grab') { if (grabStart(it)) held = it; } else if (it.type === 'torch') { T.mode = 'desk'; T.x = -0.1; controls.enableRotate = controls.enableZoom = false; if (S.wp === 2) { camera.position.set(0.3, 1.14, -0.3); controls.target.set(0, 1.03, -0.7); } else { camera.position.set(0, 1.28, -0.22); controls.target.set(0, 0.92, -0.74); } controls.update(); takeTorch(); } else use(it); dirty = true; });
function leaveTorch() { T.mode = 'rest'; trigger(false); torchRest(); controls.enableRotate = controls.enableZoom = true; camera.position.set(0, 1.55, 0.55); controls.target.set(0, 1.12, -0.85); controls.update(); }
el.addEventListener('pointermove', e => { setMouse(e); if (held) { const p = ray.ray.intersectPlane(new THREE.Plane(V(0, 1, 0), -(TABLE_Y + 0.05)), V(0, 0, 0)); if (p) { held.o.position.copy(p); if (held.id !== 'ground') held.o.quaternion.identity(); } }
  else if (T.mode === 'desk') { const n = V(0, 1, 0).applyQuaternion(W.frame.quaternion), p = ray.ray.intersectPlane(new THREE.Plane().setFromNormalAndCoplanarPoint(n, W.frame.position), V(0, 0, 0)); if (p) T.x = THREE.MathUtils.clamp(W.frame.worldToLocal(p).x, -0.14, 0.14); }
  else el.style.cursor = pickItem(ray) ? 'pointer' : 'default'; });
el.addEventListener('wheel', e => { if (T.mode === 'desk') T.stick = THREE.MathUtils.clamp(T.stick + Math.sign(e.deltaY), 3, 40); });
addEventListener('keydown', e => { keys[e.code] = true; if (e.code === 'Space' && T.mode === 'desk') { e.preventDefault(); if (!e.repeat) trigger(true); } if (e.code === 'Escape' && T.mode === 'desk') leaveTorch(); });
addEventListener('keyup', e => { keys[e.code] = false; if (e.code === 'Space') trigger(false); });
// ---------- VR ----------
const ctrls = [0, 1].map(i => { const c = renderer.xr.getController(i), grip = renderer.xr.getControllerGrip(i); rig.add(c, grip);
  const line = new THREE.Line(new THREE.BufferGeometry().setFromPoints([V(0, 0, 0), V(0, 0, -1)]), new THREE.LineBasicMaterial({ color: 0x6fb6ff })); c.add(line);
  const hand = box(0.045, 0.035, 0.1, std(0x6b7077, 0.6), 0, 0, 0.02, grip);
  const st = { c, line, hand, held: null, src: null, snapped: false };
  c.addEventListener('connected', e => st.src = e.data); c.addEventListener('disconnected', () => { st.put?.(); st.src = null; });
  const nearest = () => { c.getWorldPosition(tmp); let best = null, bd = 0.13; for (const it of items) { if (!it.o.visible || it.type === 'act' && (it.id.startsWith('btn') || it.id === 'panel')) continue; const d = it.o.getWorldPosition(tmp2).distanceTo(tmp); if (d < bd) { bd = d; best = it; } } if (best) return best; c.getWorldPosition(ray.ray.origin); ray.ray.direction.set(0, 0, -1).applyQuaternion(c.getWorldQuaternion(tq)); return pickItem(ray); };
  const takeVR = it => { if (it.type === 'torch') { if (ctrls.some(o => o.held === it)) return; st.held = it; T.mode = 'vr'; c.add(torch); torch.position.set(0, -0.045, -0.15); torch.quaternion.setFromUnitVectors(V(0, 1, 0), V(0, 0.6, 0.8).normalize()); line.visible = false; takeTorch(); } else if (it.type === 'grab') { if (ctrls.some(o => o.held === it)) return; if (!grabStart(it)) return; st.held = it; c.attach(it.o); } };
  const putVR = () => { const it = st.held; st.held = null; if (!it) return; if (it.type === 'torch') { T.mode = 'rest'; T.trigger = false; torchRest(); line.visible = true; } else { scene.attach(it.o); release(it); } };
  c.addEventListener('selectstart', () => { initSound(); if (st.held?.type === 'torch') return trigger(true); const it = nearest(); if (!it) return; if (it.type === 'act' || it.id === 'gloves') use(it); else takeVR(it); });
  c.addEventListener('selectend', () => { if (st.held?.type === 'torch') trigger(false); else if (st.held) putVR(); });
  c.addEventListener('squeezestart', () => { if (st.held) putVR(); else { const it = nearest(); if (it && it.type !== 'act') takeVR(it); } });
  st.nearest = nearest; st.take = takeVR; st.put = putVR;
  st.hover = () => line.material.color.set(!st.held && nearest() ? 0x35d06a : 0x6fb6ff);
  return st; });
const tmp = V(0, 0, 0), tmp2 = V(0, 0, 0), tq = new THREE.Quaternion(), tv = V(0, 0, 0);
function sticks(dt) { for (const st of ctrls) { const gp = st.src?.gamepad; if (!gp) continue; const x = gp.axes[2] || 0, y = gp.axes[3] || 0;
  if (Math.abs(x) > 0.7 && !st.snapped) { st.snapped = true; const head = camera.getWorldPosition(V(0, 0, 0)); const a = -Math.sign(x) * Math.PI / 6; rig.position.sub(head).applyAxisAngle(V(0, 1, 0), a).add(head); rig.rotation.y += a; } else if (Math.abs(x) < 0.3) st.snapped = false;
  if (Math.abs(y) > 0.5) rig.position.y = THREE.MathUtils.clamp(rig.position.y - y * dt * 0.3, -0.35, 0.6); // Höhe anpassen (sitzen/stehen)
} }
renderer.xr.addEventListener('sessionstart', () => { tafelLage(false); controls.enabled = false; rig.position.set(0, 0, -0.05); camera.position.set(0, 0, 0); leaveTorchVR(); });
renderer.xr.addEventListener('sessionend', () => location.reload());
function leaveTorchVR() { T.mode = 'rest'; T.trigger = false; torchRest(); }
const vrb = document.querySelector('#vr'); navigator.xr?.isSessionSupported('immersive-vr').then(ok => { if (ok) { vrb.hidden = false; vrb.onclick = async () => { initSound(); const s = await navigator.xr.requestSession('immersive-vr', { optionalFeatures: ['local-floor'] }); renderer.xr.setSession(s); }; } });
// Verdunkelungsfilter des Helms
const veil = mesh(new THREE.SphereGeometry(0.08, 16, 12), new THREE.MeshBasicMaterial({ color: 0x041004, transparent: true, opacity: 0, side: THREE.BackSide, depthTest: false, depthWrite: false }), 0, 0, 0, camera); veil.renderOrder = 10;
// Blendung ohne Helm: fast weiß, klingt langsam ab (ruhig, ohne Blitzfolge)
const blend = mesh(new THREE.SphereGeometry(0.07, 16, 12), new THREE.MeshBasicMaterial({ color: 0xeef4ff, transparent: true, opacity: 0, side: THREE.BackSide, depthTest: false, depthWrite: false, toneMapped: false }), 0, 0, 0, camera); blend.renderOrder = 13;
const warn = mesh(new THREE.PlaneGeometry(0.62, 0.2), new THREE.MeshBasicMaterial({ map: canvas(620, 200, g => { g.fillStyle = '#9d1f19'; g.fillRect(0, 0, 620, 200); g.fillStyle = '#fff'; g.textAlign = 'center'; g.font = 'bold 66px Arial'; g.fillText('Verblitzt!', 310, 88); g.font = '34px Arial'; g.fillText('Loslassen und Helm aufsetzen.', 310, 156); }).t, transparent: true, depthTest: false, depthWrite: false, toneMapped: false }), 0, -0.05, -1.1, camera); warn.renderOrder = 14; warn.visible = false;
let geblendet = 0;
// ---------- Schleife ----------
const pose = { p: V(0, 0, 0), a: V(0, 1, 0) }; let lastStep = '', frames = 0;
function tick(dt) {
  if (T.mode === 'desk') { const k = (c, v) => keys[c] ? v * dt : 0; T.travel = THREE.MathUtils.clamp(T.travel + k('KeyE', 25) - k('KeyQ', 25), -40, 40); T.work = THREE.MathUtils.clamp(T.work + k('KeyD', 25) - k('KeyA', 25), 10, 80); T.lat = THREE.MathUtils.clamp(T.lat + k('KeyS', 12) - k('KeyW', 12), -20, 20); T.stick = THREE.MathUtils.clamp(T.stick + k('KeyF', 12) - k('KeyR', 12), 3, 40); torchDesktop(); }
  sticks(dt); torch.updateWorldMatrix(true, true);
  torch.getWorldPosition(pose.p); pose.a.set(0, 1, 0).applyQuaternion(torch.getWorldQuaternion(tq));
  if (T.trigger && canWeld()) { say(canWeld()); T.trigger = false; }
  const r = W.step(dt, { p: pose.p, a: pose.a, trigger: T.trigger, gas: S.gas, vent: S.vent, ground: S.ground, helm: S.helm, live: T.mode !== 'rest' });
  sound(r.arc);
  if (r.arc) { S.result = null; if (TU.Z.phase !== 'arbeit' && TU.Z.phase !== 'fenster') { TU.Z.phase = 'arbeit'; TU.draw(); } for (const st of ctrls) if (st.held?.type === 'torch') st.src?.gamepad?.hapticActuators?.[0]?.pulse(r.onSeam ? 0.35 : 0.15, 40); }
  const dark = r.arc && S.helm ? 0.7 : S.helm ? 0.06 : 0; veil.material.opacity += (dark - veil.material.opacity) * Math.min(1, dt * 30);
  LI.bogen.uBogen.value = W.arcLight.intensity; LI.bogen.uBogenPos.value.copy(W.arcLight.position);
  geblendet = r.arc && !S.helm ? Math.min(1, geblendet + dt * 4) : Math.max(0, geblendet - dt / (S.helm ? 0.4 : 4));
  blend.material.opacity = 0.93 * geblendet; blend.visible = geblendet > 0.01; warn.visible = geblendet > 0.25 && !S.helm;
  tv.set(0, 0, 0); torch.userData.tail.getWorldPosition(tv); hoseKey = cable(hose, hoseKey, [tv.clone(), tv.clone().lerp(V(0.8, 0.9, -0.3), 0.4).setY(Math.min(tv.y, 0.95) + 0.04), V(0.66, 0.75, -0.33), V(0.74, 0.07, -0.24), V(0.93, 0.19, -0.3)], 0.009);
  clampG.getWorldPosition(tv); earthKey = cable(earth, earthKey, [tv.clone().add(V(0.1, 0.02, 0)), V(Math.max(tv.x, 0.7), 0.4, tv.z), V(0.75, 0.04, -0.85), V(0.9, 0.3, -0.85)], 0.008);
  if (S.msgT > 0 && (S.msgT -= dt) <= 0) { S.msg = ''; dirty = true; }
  const sk = PLAN[S.wp].map(s => +!!s[1]()).join(''); linie.visible = S.wp === 0 && S.a; if (sk !== lastStep || dirty) { lastStep = sk; dirty = false; drawBoard(); }
  if (++frames % 6 === 0) { drawLive(r); if (renderer.xr.isPresenting) ctrls.forEach(st => st.hover()); }
}
const clock = new THREE.Clock();
const imRaum = () => { camera.position.x = THREE.MathUtils.clamp(camera.position.x, -6.4, 6.4); camera.position.y = THREE.MathUtils.clamp(camera.position.y, 0.3, 3.7); camera.position.z = Math.min(camera.position.z, 8.2); };
controls.addEventListener('change', () => { if (!renderer.xr.isPresenting) imRaum(); });
function render() { renderer.render(scene, camera); }
if (!Q.has('noloop')) renderer.setAnimationLoop(() => { tick(Math.min(clock.getDelta(), 0.05)); render(); });
const blickfeld = () => { camera.aspect = innerWidth / innerHeight; camera.fov = THREE.MathUtils.clamp(2 * Math.atan(0.6 / camera.aspect) * 180 / Math.PI, 60, 100); camera.updateProjectionMatrix(); tafelLage(camera.aspect < 0.85); };
// Hochformat (Handy): Tafel vor den Tisch, sonst links daneben
const tafelLage = hoch => { boardM.position.set(hoch ? 0 : -0.82, hoch ? 0.5 : 1.42, hoch ? -0.36 : -0.93); boardM.rotation.set(hoch ? -0.3 : 0, hoch ? 0 : 0.55, 0); }; blickfeld();
addEventListener('resize', () => { if (renderer.xr.isPresenting) return; blickfeld(); camera.updateProjectionMatrix(); renderer.setSize(innerWidth, innerHeight); });
W.frame.position.set(0, TABLE_Y + 0.0085, -0.716);
window.__api = { setStueck, S,TU, S, T, W, items, renderer, camera, controls, tick, render, finish, restart, use, release,
  setup() { for (const id of ['helm', 'vent', 'gas', 'power']) use(items.find(i => i.id === id)); use(items.find(i => i.id === 'gloves')); for (const id of ['a', 'b', 'c1', 'c2', 'ground']) { const it = items.find(i => i.id === id); if (!it.o.visible) continue; grabStart(it); it.o.position.copy(it.target); release(it); } },
  weld(speed = 6, sec = 40) { T.mode = 'desk'; T.x = -0.1; T.trigger = true; for (let t = 0; t < sec && T.x < 0.1; t += 0.05) { T.x += speed / 1000 * 0.05; tick(0.05); } },
  frame() { tick(0.016); render(); } };
