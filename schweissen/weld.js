// Lichtbogen, Funken, Rauch, Naht, Messung und Bewertung (MODELL / VERANSCHAULICHUNG)
import * as THREE from 'three';
import { scene, std, mesh, canvas } from './base.js';
// DEMOWERTE – je Werkstück anpassen und fachlich prüfen lassen
export const STUECKE = [
  { kurz: 'Raupe', titel: 'Auftragraupe auf Blech', name: 'MAG (135) · S235 · 6 mm · Auftragraupe auf Blech · Pos. PA', stufe: 'leicht', draht: 0.9, kehle: false,
    speed: [5, 9], stick: [10, 15], work: [75, 105], travel: [0, 20], offset: 5, tWinkel: 'Halte den Brenner quer zur Naht senkrecht (90°).', tLinie: 'Folge der weißen Anrisslinie.' },
  { kurz: 'Kehlnaht', titel: 'Kehlnaht am T-Stoß', name: 'MAG (135) · S235 · 6 mm · Kehlnaht T-Stoß · Pos. PB', stufe: 'mittel', draht: 1, kehle: true,
    speed: [4, 8], stick: [10, 15], work: [35, 55], travel: [0, 20], offset: 4, tWinkel: 'Halte den Brenner in der Winkelhalbierenden (etwa 45°).', tLinie: 'Ziele genau in die Kehle zwischen Blech und Steg.' },
  { kurz: 'Steignaht', titel: 'Kehlnaht steigend', name: 'MAG (135) · S235 · 6 mm · Kehlnaht T-Stoß · Pos. PF (steigend)', stufe: 'schwer', draht: 0.55, kehle: true,
    speed: [2, 4], stick: [10, 15], work: [35, 55], travel: [0, 15], offset: 3, tWinkel: 'Halte den Brenner in der Winkelhalbierenden (etwa 45°).', tLinie: 'Bleib von unten nach oben genau in der Kehle.' },
];
export const PROFIL = { len: 0.20, ...STUECKE[1] };
export const SEAM = { x0: -0.1, x1: 0.1 };
// Nahtsystem: x = entlang der Naht, y = Normale Grundblech, z = Normale Steg
export const frame = new THREE.Group(); scene.add(frame);
const lp = new THREE.Vector3(), la = new THREE.Vector3(), qi = new THREE.Quaternion();
export function setStueck(i) { Object.assign(PROFIL, STUECKE[i]); reset(); }
const N = 80, dx = PROFIL.len / N;
const fill = new Float32Array(N), heat = new Float32Array(N), off = new Float32Array(N), pore = new Uint8Array(N);
const dummy = new THREE.Object3D(), col = new THREE.Color();
const beadGeo = new THREE.SphereGeometry(1, 7, 5);
const bead = new THREE.InstancedMesh(beadGeo, std(0x8b857c, 0.42, 0.85), N);
const glow = new THREE.InstancedMesh(beadGeo, new THREE.MeshBasicMaterial({ blending: THREE.AdditiveBlending, transparent: true, depthWrite: false }), N);
const pores = new THREE.InstancedMesh(new THREE.SphereGeometry(0.0011, 4, 3), new THREE.MeshBasicMaterial({ color: 0x050505 }), 240); pores.count = 0;
for (const m of [bead, glow, pores]) { m.frustumCulled = false; frame.add(m); }
function place(i) { const f = fill[i], r = f > 0.02 ? 0.0028 + 0.0028 * Math.min(1.8, Math.sqrt(f)) : 0;
  const k = PROFIL.kehle; dummy.position.set(SEAM.x0 + (i + 0.5) * dx, r * (k ? 0.25 : 0.05), (k ? r * 0.25 : 0) + off[i]); dummy.rotation.set(k ? -Math.PI / 4 : 0, 0, 0); dummy.scale.set(r ? 0.0032 : 0, r * (k ? 0.75 : 0.5), r); dummy.updateMatrix(); bead.setMatrixAt(i, dummy.matrix);
  dummy.scale.multiplyScalar(1.12); dummy.updateMatrix(); glow.setMatrixAt(i, dummy.matrix); bead.instanceMatrix.needsUpdate = glow.instanceMatrix.needsUpdate = true; }
// Funken: glühende Spritzer als Streifen in Flugrichtung, prallen an Tisch und Boden ab
const SN = 420, sp = new Float32Array(SN * 3), sv = new Float32Array(SN * 3), life = new Float32Array(SN), max = new Float32Array(SN);
const sparks = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({ blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, toneMapped: false }), SN);
sparks.frustumCulled = false; scene.add(sparks);
const leer = new THREE.Matrix4().makeScale(0, 0, 0); for (let i = 0; i < SN; i++) { sparks.setMatrixAt(i, leer); sparks.setColorAt(i, col.setRGB(1, 1, 1)); }
let si = 0; function emit(p, n, spread) { for (let k = 0; k < n; k++) { const i = si = (si + 1) % SN; const a = Math.random() * 6.283, s = spread * (0.35 + Math.random() * Math.random() * 1.3);
  sp.set([p.x, p.y, p.z], i * 3); sv.set([Math.cos(a) * s, (Math.random() * 1.3 - 0.25) * spread, Math.sin(a) * s * 0.8 + spread * 0.25], i * 3); life[i] = max[i] = 0.25 + Math.random() * Math.random() * 1.1; } }
const dir = new THREE.Vector3(), ZA = new THREE.Vector3(0, 0, 1), fo = new THREE.Object3D();
function funken(dt) {
  for (let i = 0; i < SN; i++) { if (life[i] <= 0) continue; const j = i * 3; life[i] -= dt; sv[j + 1] -= 4.5 * dt; for (let k = 0; k < 3; k++) sp[j + k] += sv[j + k] * dt;
    const tisch = sp[j + 1] < 0.862 && sp[j + 1] > 0.8 && Math.abs(sp[j]) < 0.6 && Math.abs(sp[j + 2] + 0.8) < 0.35;
    if ((tisch || sp[j + 1] < 0.005) && sv[j + 1] < 0) { sp[j + 1] = tisch ? 0.862 : 0.005; sv[j + 1] *= -0.4; sv[j] *= 0.7; sv[j + 2] *= 0.7; }
    if (life[i] <= 0) { sparks.setMatrixAt(i, leer); continue; }
    const h = life[i] / max[i]; dir.set(sv[j], sv[j + 1], sv[j + 2]); const v = dir.length();
    fo.position.set(sp[j], sp[j + 1], sp[j + 2]); fo.quaternion.setFromUnitVectors(ZA, dir.divideScalar(v || 1)); const d = 0.0009 + 0.0012 * h; fo.scale.set(d, d, 0.004 + v * 0.022); fo.updateMatrix(); sparks.setMatrixAt(i, fo.matrix);
    sparks.setColorAt(i, col.setRGB(1, 0.35 + 0.6 * h, 0.75 * h * h)); }
  sparks.instanceMatrix.needsUpdate = sparks.instanceColor.needsUpdate = true;
}
// Lichtbogen: weißer Kern, blauer Hof, weiter Schein und zuckende Strahlen
const soft = (inner, outer) => canvas(64, 64, g => { const r = g.createRadialGradient(32, 32, 1, 32, 32, 31); r.addColorStop(0, inner); r.addColorStop(1, outer); g.fillStyle = r; g.fillRect(0, 0, 64, 64); }).t;
const strahlen = canvas(128, 128, g => { g.translate(64, 64); for (let i = 0; i < 14; i++) { g.rotate(6.283 / 14 + (i % 3) * 0.05); const l = i % 2 ? 62 : 38, r = g.createLinearGradient(0, 0, l, 0); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(1, 'rgba(120,170,255,0)'); g.fillStyle = r; g.beginPath(); g.moveTo(0, -2.5); g.lineTo(l, 0); g.lineTo(0, 2.5); g.fill(); } }).t;
const licht = (map, opacity, depthTest = false) => new THREE.Sprite(new THREE.SpriteMaterial({ map, opacity, depthTest, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, toneMapped: false }));
const flare = new THREE.Group(); flare.visible = false; scene.add(flare);
const kern = licht(soft('rgba(255,255,255,1)', 'rgba(190,220,255,0)'), 1), hof = licht(soft('rgba(170,205,255,.95)', 'rgba(50,90,255,0)'), 1), schein = licht(soft('rgba(120,160,255,.45)', 'rgba(40,70,200,0)'), 1, true), stern = licht(strahlen, 0.9);
flare.add(schein, hof, stern, kern);
export const arcLight = new THREE.PointLight(0xb4ccff, 0, 3.5, 2); scene.add(arcLight);
const smokeT = soft('rgba(190,190,190,.5)', 'rgba(190,190,190,0)');
const smoke = Array.from({ length: 30 }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: smokeT, transparent: true, depthWrite: false, opacity: 0 })); s.userData.t = 9; s.visible = false; scene.add(s); return s; }); let smi = 0, smt = 0;
const HOOD = new THREE.Vector3(0.48, 1.58, -0.9);
export const data = { samples: [], breaks: 0, offSeam: 0, arcTime: 0, noGas: 0, noVent: 0, noHelm: 0, wasOn: false, lastX: null, lastT: 0, clock: 0 };
export function reset() { fill.fill(0); heat.fill(0); off.fill(0); pore.fill(0); pores.count = 0; for (let i = 0; i < N; i++) place(i); Object.assign(data, { samples: [], breaks: 0, offSeam: 0, arcTime: 0, noGas: 0, noVent: 0, noHelm: 0, wasOn: false, lastX: null, clock: 0 }); }
reset();
glow.renderOrder = sparks.renderOrder = 11; for (const s of flare.children) s.renderOrder = 11;
export const coverage = () => fill.reduce((n, f) => n + (f > 0.15), 0) / N;
// pose: Düsenende p und Achse a (zeigt von der Naht weg zum Griff)
export function measure(p, a) {
  frame.updateMatrixWorld(); p = frame.worldToLocal(lp.copy(p)); a = la.copy(a).applyQuaternion(qi.copy(frame.quaternion).invert());
  const dy = -a.y, dz = -a.z, n = Math.hypot(dy, dz) || 1e-6, ey = -p.y, ez = -p.z;
  const along = (ey * dy + ez * dz) / n;                       // Abstand Düse–Werkstück in m
  const lat = (ey * dz - ez * dy) / n;                          // seitlich zur Naht in m
  const k = a.y < -0.05 ? along / -a.y : 0, x = p.x - a.x * k;   // Auftreffpunkt längs der Naht
  return { stick: along * 1000, lat: lat * 1000, x, work: Math.atan2(a.y, a.z) * 180 / Math.PI, travel: Math.asin(Math.max(-1, Math.min(1, -a.x))) * 180 / Math.PI };
}
export function step(dt, torch) { // torch: {p, a, trigger, gas, vent, ground, live}
  data.clock += dt; let m = null, arc = false, onSeam = false;
  if (torch.live) { m = measure(torch.p, torch.a);
    const near = m.stick > 2 && m.stick < 32 && m.x > SEAM.x0 - 0.03 && m.x < SEAM.x1 + 0.03 && Math.abs(m.lat) < 40;
    arc = torch.trigger && torch.ground && near; onSeam = arc && Math.abs(m.lat) < 12 && m.x >= SEAM.x0 && m.x <= SEAM.x1; }
  const tip = arc ? torch.p.clone().addScaledVector(torch.a, -m.stick / 1000) : null;
  if (arc) {
    data.arcTime += dt; if (!torch.helm) data.noHelm += dt; if (!torch.gas) data.noGas += dt; if (!torch.vent) data.noVent += dt; if (!onSeam) data.offSeam += dt;
    const bad = !torch.gas || m.stick > 20 || m.stick < 6;
    emit(tip, Math.round(dt * (bad ? 620 : 330) + Math.random()), bad ? 1.7 : 1.1);
    if (onSeam) { const c = (m.x - SEAM.x0) / dx - 0.5;
      // Drahtmenge verteilt sich auf die Raupen unter dem Bogen: langsam = dicke Naht
      const amount = dt * 0.006 * PROFIL.draht / dx / 4 * (m.stick > 22 ? 0.6 : 1);
      for (let i = Math.max(0, Math.floor(c) - 1); i <= Math.min(N - 1, Math.floor(c) + 2); i++) { fill[i] = Math.min(3, fill[i] + amount); heat[i] = 1; off[i] += (-m.lat / 1000 - off[i]) * 0.3; place(i);
        if (bad && pores.count < 240 && Math.random() < dt * 8) { dummy.position.set(SEAM.x0 + (i + Math.random()) * dx, (PROFIL.kehle ? 0.0042 : 0.0026) + Math.random() * 0.001, (PROFIL.kehle ? 0.0042 : (Math.random() - 0.5) * 0.006) + off[i]); dummy.scale.setScalar(1); dummy.updateMatrix(); pores.setMatrixAt(pores.count++, dummy.matrix); pores.instanceMatrix.needsUpdate = true; } }
    }
    if (data.lastX === null) { data.lastX = m.x; data.lastT = data.clock; }
    else if (data.clock - data.lastT >= 0.25) { const v = (m.x - data.lastX) * 1000 / (data.clock - data.lastT); data.lastX = m.x; data.lastT = data.clock;
      if (onSeam) data.samples.push({ v: Math.abs(v), dir: v, stick: m.stick, work: m.work, travel: m.travel, lat: Math.abs(m.lat) }); m.v = Math.abs(v); data.v = m.v; }
    flare.position.copy(tip); const f = 0.85 + Math.random() * 0.3; kern.scale.setScalar(0.045 * f); hof.scale.setScalar(0.15 * f); schein.scale.setScalar(0.55); stern.scale.setScalar(0.17 * f); stern.material.rotation = Math.random() * 6.283;
    arcLight.position.copy(tip); arcLight.position.y += 0.025; arcLight.intensity = 1.3 * f;
    if ((smt += dt) > 0.09) { smt = 0; const s = smoke[smi = (smi + 1) % 30]; s.position.copy(tip); s.userData.t = 0; s.userData.vent = torch.vent; }
  } else { flare.visible = false; arcLight.intensity = 0; if (data.wasOn) { if (coverage() < 0.95) data.breaks++; data.lastX = null; data.v = 0; } }
  flare.visible = arc; data.wasOn = arc;
  for (let i = 0; i < N; i++) { if (heat[i] > 0) { heat[i] = Math.max(0, heat[i] - dt / 9); const h = heat[i]; col.setRGB(h * h * 1.6 + h * 0.25, h * h * h * 0.9, h ** 6 * 0.6); glow.setColorAt(i, col); } else { col.setRGB(0, 0, 0); glow.setColorAt(i, col); } }
  glow.instanceColor.needsUpdate = true;
  funken(dt);
  for (const s of smoke) { const u = s.userData; if (u.t < 2.5) { u.t += dt; if (u.vent) s.position.lerp(HOOD, dt * 1.6); else s.position.y += dt * 0.28; s.scale.setScalar(0.03 + u.t * 0.09); s.material.opacity = 0.35 * (1 - u.t / 2.5); s.visible = u.t < 2.5; } else s.visible = false; }
  return { arc, onSeam, m };
}
export function evaluate() {
  const s = data.samples, P = PROFIL, avg = k => s.reduce((a, x) => a + x[k], 0) / (s.length || 1);
  const share = f => s.filter(f).length / (s.length || 1);
  const crit = [], add = (name, value, soll, score, tipp) => crit.push({ name, value, soll, score: s.length ? Math.round(score * 100) : 0, tipp });
  const cov = coverage(), f = [...fill].filter(v => v > 0.15), mean = f.reduce((a, b) => a + b, 0) / (f.length || 1), sd = Math.sqrt(f.reduce((a, b) => a + (b - mean) ** 2, 0) / (f.length || 1));
  const v = avg('v'), st = avg('stick'), w = avg('work'), t = avg('travel') * (avg('dir') >= 0 ? 1 : -1), lat = avg('lat');
  add('Geschwindigkeit', v.toFixed(1) + ' mm/s', `${P.speed[0]}–${P.speed[1]}`, share(x => x.v >= P.speed[0] && x.v <= P.speed[1]), v > P.speed[1] ? 'Du warst zu schnell. Führe den Brenner ruhiger.' : v < P.speed[0] ? 'Du warst zu langsam. Die Naht wird zu dick.' : 'Halte das Tempo gleichmäßiger.');
  add('Düsenabstand', st.toFixed(0) + ' mm', `${P.stick[0]}–${P.stick[1]}`, share(x => x.stick >= P.stick[0] && x.stick <= P.stick[1]), st > P.stick[1] ? 'Abstand zu groß: Schutzgas deckt schlechter ab.' : st < P.stick[0] ? 'Abstand zu klein: Spritzer setzen die Düse zu.' : 'Halte den Abstand konstant.');
  add('Arbeitswinkel', w.toFixed(0) + '°', `${P.work[0]}–${P.work[1]}°`, share(x => x.work >= P.work[0] && x.work <= P.work[1]), P.tWinkel);
  add('Anstellwinkel (stechend)', t.toFixed(0) + '°', `${P.travel[0]}–${P.travel[1]}°`, share(x => { const a = x.travel * (x.dir >= 0 ? 1 : -1); return a >= P.travel[0] && a <= P.travel[1]; }), t < P.travel[0] ? 'Du hast schleppend geschweißt. Neige die Düse leicht in Schweißrichtung.' : 'Neige den Brenner weniger stark.');
  add('Schweißlinie', lat.toFixed(1) + ' mm', `≤ ${P.offset} mm`, share(x => x.lat <= P.offset), P.tLinie);
  add('Nahtlänge', Math.round(cov * 100) + ' %', '100 %', cov, 'Die Naht ist nicht durchgehend. Schweiße von Anfang bis Ende.');
  add('Gleichmäßigkeit', f.length ? Math.round(100 - sd / mean * 100) + ' %' : '–', '≥ 80 %', Math.max(0, Math.min(1, 1 - (sd / (mean || 1) - 0.2) * 2.5)), 'Die Raupe ist ungleich dick: Tempo konstant halten.');
  add('Unterbrechungen', String(data.breaks), '0', Math.max(0, 1 - data.breaks * 0.34), 'Ziehe die Naht möglichst in einem Zug.');
  let total = Math.round(crit.reduce((a, c) => a + c.score, 0) / crit.length * (0.3 + 0.7 * cov));
  const notes = [];
  if (data.noGas > 0.5) { notes.push('Ohne Schutzgas geschweißt: Poren in der Naht!'); total = Math.min(total, 40); }
  if (data.noVent > 0.5) notes.push('Die Absaugung war aus: Schweißrauch nicht einatmen.');
  if (data.noHelm > 0.2) notes.unshift('Ohne Schweißhelm gezündet: Augen verblitzt!');
  if (data.offSeam > 1.5) notes.push('Bogen mehrfach neben der Naht gezündet.');
  return { total, crit, notes, samples: s.length };
}
