import sys
p=sys.argv[1]; s=open(p).read()
def rep(a,b):
    global s
    assert s.count(a)==1,a[:60]; s=s.replace(a,b)

# 1) alten Orion-Punktehaufen entfernen (ersetzt durch das neue 3D-Modell), Beschriftung bleibt
i=s.index("  { const c = objPos.orion(); const at = (v, k) =>")
j=s.index("  { const c = objPos.pleiades(); const at = (v) =>")
s=s[:i]+s[j:]

# 2) Positionen, Zielpunkte
rep("const objPos = { orion: () => posOf(209.01, -19.38, 412),",
"""function nebCam(c, k) { const e3 = SUN.clone().sub(c).normalize(); return [e3.x * k, e3.y * k + 0.45, e3.z * k]; }
const NEBPOS = { orion: () => posOf(209.01, -19.38, 390), pillars: () => posOf(17.0, 0.78, 1740), crab: () => posOf(184.56, -5.78, 2000), carina: () => posOf(287.6, -0.65, 2350), tarantula: () => posOf(279.46, -31.67, 49590), antennae: () => posOf(265.3, 42.7, 2.0e7) };
const objPos = { orion: () => NEBPOS.orion(),""")

new_dests = """    { id: 'pillars', label: 'Säulen der Schöpfung', focus: () => NEBPOS.pillars(), scale: 0.27, vr: [0, -0.05, 1.5], cam: nebCam(NEBPOS.pillars(), 1.8),
      title: 'Die Säulen der Schöpfung (M16)', text: 'Im Adlernebel, rund 5.700 Lichtjahre entfernt. Drei Säulen aus Gas und Staub, die größte etwa 4 Lichtjahre hoch. Das Licht junger, heißer Sterne frisst sie langsam weg, an den Spitzen entstehen neue Sterne. Gehe in die Lücken zwischen den Säulen: Die Tiefe ist nicht gemessen, die Säulen sind hier Schicht für Schicht nachgebaut.', src: 'Lage: Literatur, Entfernung nach Gaia-Sternhaufen NGC 6611 (rund 1,7 kpc). Form und Farbe: Modell nach den Hubble- und Webb-Aufnahmen, die Tiefe ist erfunden.', data: 'modell' },
    { id: 'crab', label: 'Krebsnebel', focus: () => NEBPOS.crab(), scale: 0.32, vr: [0, -0.05, 1.5], cam: nebCam(NEBPOS.crab(), 1.8),
      title: 'Der Krebsnebel (M1)', text: 'Rund 6.500 Lichtjahre entfernt, die Überreste einer Sternexplosion, die chinesische Astronomen im Jahr 1054 sahen. Rote Gasfäden bilden die Hülle, im Inneren leuchtet blaues Licht schnell fliegender Elektronen. In der Mitte sitzt ein Neutronenstern, der 30-mal pro Sekunde blitzt, hier verlangsamt gezeigt.', src: 'Lage, Entfernung (Gaia-Parallaxe des Pulsars, rund 2 kpc), Größe: Literatur. Gestalt der Fäden und Tiefe: Modell nach Hubble- und Webb-Aufnahmen.', data: 'modell' },
    { id: 'carina', label: 'Carinanebel', focus: () => NEBPOS.carina(), scale: 0.02, vr: [0, -0.05, 1.5], cam: nebCam(NEBPOS.carina(), 1.8),
      title: 'Der Carinanebel (NGC 3372)', text: 'Rund 7.500 Lichtjahre entfernt und etwa 300 Lichtjahre groß, einer der größten Nebel am Himmel. In der Mitte Eta Carinae, ein Stern mit mehr als 100 Sonnenmassen, der kurz vor einer Explosion steht. Dazu zwei große Sternhaufen und Staubsäulen, an deren Spitzen neue Sterne entstehen.', src: 'Lage und Entfernung: Literatur (Davidson & Humphreys, rund 2,35 kpc). Form, Farben und Tiefe: Modell nach Hubble- und Webb-Aufnahmen.', data: 'modell' },
    { id: 'tarantula', label: 'Tarantelnebel', focus: () => NEBPOS.tarantula(), scale: 0.0123, vr: [0, -0.05, 1.5], cam: nebCam(NEBPOS.tarantula(), 1.8),
      title: 'Der Tarantelnebel (30 Doradus)', text: 'In der Großen Magellanschen Wolke, 162.000 Lichtjahre entfernt, und mit rund 650 Lichtjahren der größte bekannte Sternentstehungsnebel der Lokalen Gruppe. In der Mitte der Haufen R136 mit den massereichsten Sternen, die wir kennen, bis zu 200 Sonnenmassen. Aus der Nähe säße er mit Abstand der hellste Nebel am Himmel.', src: 'Lage und Entfernung: Literatur (LMC-Abstand Pietrzyński et al. 2019). Gestalt der Gasfäden und Tiefe: Modell nach Hubble- und Webb-Aufnahmen.', data: 'modell' },
    { id: 'antennae', label: 'Antennengalaxien', focus: () => NEBPOS.antennae(), scale: 8e-6, vr: [0, -0.05, 1.5], cam: nebCam(NEBPOS.antennae(), 1.8),
      title: 'Die Antennengalaxien (NGC 4038/4039)', text: 'Zwei Galaxien in etwa 65 Millionen Lichtjahren Entfernung, die gerade verschmelzen. Die Schwerkraft zieht lange Sternenströme heraus, die den Fühlern eines Insekts ähneln. Im Überlappungsgebiet bilden sich heute Tausende junge Sternhaufen. Die Entfernung wird in der Literatur mit 45 bis 70 Millionen Lichtjahren angegeben.', src: 'Lage: Literatur. Gestalt von Scheiben und Gezeitenarmen, Sternhaufen und Tiefe: Modell nach Hubble-Aufnahmen, keine Messdaten.', data: 'modell' },
"""
rep("    { id: 'm31', label: 'Andromeda',", new_dests+"    { id: 'm31', label: 'Andromeda',")
rep("e('orion'), by('mc'),","e('orion'), e('pillars'), e('crab'), e('carina'), e('tarantula'), by('mc'),")
rep("e('ng'), e('sgra'),","e('ng'), e('antennae'), e('sgra'),")

# 3) Orion-Text
rep("Etwa 1.340 Lichtjahre entfernt, die nächste große Sternentstehungsregion. Rotes Wasserstoffgas, türkisfarbene Sauerstoffwolken und mittendrin junge, heiße Sterne. Das bloße Auge sieht ihn als verschwommenen Fleck im Schwert des Orion.",
    "Etwa 1.270 Lichtjahre entfernt, die nächste große Sternentstehungsregion. Rotes Wasserstoffgas, türkisfarbene Sauerstoffwolken und mittendrin die vier Sterne des Trapezes. Du schaust in eine Höhle, die ihr Licht in die Wand der Gaswolke gefressen hat. Das bloße Auge sieht ihn als verschwommenen Fleck im Schwert des Orion.")
rep("Lage und Entfernung: Literaturwerte. Gas, Farben und Sterne: künstlerisches Modell, keine Messdaten.","Lage und Entfernung: Literatur (VLBI-Parallaxe, rund 390 pc). Form, Farben und Tiefe: Modell nach Hubble- und Webb-Aufnahmen.")

# 4) Generatoren
GEN = r"""
// ---- 3D-Nebel: Modell nach Hubble-/Webb-Aufnahmen, Lage und Entfernung nach Literatur ----
const NEBS = [];
function nebFrame(c) {
  const e3 = SUN.clone().sub(c).normalize(); let e1 = new THREE.Vector3().crossVectors(new THREE.Vector3(0, 1, 0), e3); if (e1.lengthSq() < 1e-6) e1.set(1, 0, 0); e1.normalize();
  return { e1, e2: new THREE.Vector3().crossVectors(e3, e1).normalize(), e3 };
}
function mkNeb(id, c, size, gen) {
  const F = nebFrame(c), b = cloudBuilder();
  const add = (x, y, z, col, sz, a) => b.add(c.x + F.e1.x * x + F.e2.x * y + F.e3.x * z, c.y + F.e1.y * x + F.e2.y * y + F.e3.y * z, c.z + F.e1.z * x + F.e2.z * y + F.e3.z * z, col, sz, a);
  const extra = gen(add) || {};
  const mat = objMat.clone(), pts = new THREE.Points(b.geo(), mat); pts.frustumCulled = false; pts.renderOrder = 2; world.add(pts);
  const nb = { id, mat, pts, size }; NEBS.push(nb); return nb;
}
const gS = (s) => gauss() * s, lerp = (a, b, t) => a + (b - a) * t;
function ballPt(r) { let x, y, z; do { x = rng() * 2 - 1; y = rng() * 2 - 1; z = rng() * 2 - 1; } while (x * x + y * y + z * z > 1); return [x * r, y * r, z * r]; }
// Faden: gebogene Linie von (x0,y0,z0) nach (x1,y1,z1)
function thread(add, p0, p1, bend, n, w, col, sz, a) {
  const nx = -(p1[1] - p0[1]), ny = p1[0] - p0[0], L = Math.hypot(nx, ny) || 1;
  for (let k = 0; k < n; k++) { const t = rng(), bb = 4 * t * (1 - t) * bend;
    add(lerp(p0[0], p1[0], t) + nx / L * bb + gS(w), lerp(p0[1], p1[1], t) + ny / L * bb + gS(w), lerp(p0[2], p1[2], t) + gS(w), col, sz * (0.6 + rng() * 0.8), a); }
}
function buildNebulae() {
  // Orion-Nebel (M42): Höhle im Rand der Gaswolke, Trapez-Sterne, Heller Balken, M43, blaues Streulicht
  mkNeb('orion', NEBPOS.orion(), 10, (add) => {
    for (let k = 0; k < 5200; k++) { const r = 5.2 * Math.pow(rng(), 0.7), th = rng() * 6.283, x = r * Math.cos(th) * 1.15, y = r * Math.sin(th) * 0.85; // Wand der Höhle, nach hinten gewölbt
      const z = -1.2 - 0.09 * (x * x + y * y) + gS(0.35), core = Math.exp(-r * r / 3.5);
      const col = rng() < 0.35 * core + 0.1 ? [0.35, 0.95, 0.8] : (rng() < 0.5 ? [1.0, 0.42, 0.55] : [1.0, 0.3, 0.4]);
      add(x, y, z, col, 0.5 + rng() * 0.9, 0.007 + 0.016 * core); }
    for (let k = 0; k < 2600; k++) { const q = ballPt(3.2); add(q[0], q[1] * 0.8, q[2] * 0.6 + 0.4, [1.0, 0.55, 0.6], 0.6 + rng() * 0.8, 0.004); } // Gas zwischen uns und der Wand
    thread(add, [0.4, -1.0, -1.1], [3.4, -3.0, -1.6], -0.7, 900, 0.1, [0.9, 1.0, 0.85], 0.35, 0.03); // Heller Balken
    for (let k = 0; k < 500; k++) add(gS(0.4) - 0.2, 2.3 + gS(0.4), -1.0 + gS(0.2), [0.7, 0.85, 1.0], 0.5, 0.025); // M43
    for (let k = 0; k < 1600; k++) { const q = ballPt(4.5); add(q[0] * 0.9, 3.0 + Math.abs(q[1]) * 0.7, q[2] * 0.5 - 0.5, [0.35, 0.5, 1.0], 1.2 + rng(), 0.005); } // blaues Streulicht im Norden
    for (let k = 0; k < 700; k++) { const q = ballPt(2.4); add(q[0], q[1], q[2] * 0.6, [0.85, 0.9, 1.0], -1.0, 0.45 + rng() * 0.4); } // Sternhaufen
    for (const q of [[0, 0, 0], [0.12, -0.07, 0.03], [-0.1, -0.12, 0], [-0.05, 0.1, 0.02]]) add(q[0], q[1], q[2], [0.8, 0.88, 1.0], -3.2, 1);
  });
  // Säulen der Schöpfung (M16)
  mkNeb('pillars', NEBPOS.pillars(), 6, (add) => {
    for (let k = 0; k < 4500; k++) add(gS(2.4), gS(1.8) + 0.2, -2.6 + gS(0.5), rng() < 0.5 ? [0.35, 0.85, 0.65] : [0.9, 0.55, 0.35], 0.45 + rng() * 0.6, 0.016); // leuchtende Wand dahinter
    const pil = (x0, y0, x1, y1, w0, w1, n, z0) => {
      for (let k = 0; k < n; k++) { const t = Math.pow(rng(), 0.8), x = lerp(x0, x1, t) + 0.12 * Math.sin(t * 9 + x0) , y = lerp(y0, y1, t), r = lerp(w0, w1, t) * (0.25 + 0.75 * Math.sqrt(rng())) * (1 + 0.35 * Math.sin(t * 17 + y0)), a = rng() * 6.283;
        const lit = Math.cos(a - 0.7) > 0.45 && r > lerp(w0, w1, t) * 0.7;
        add(x + r * Math.cos(a), y + gS(0.04), z0 + r * Math.sin(a) * 0.9, lit ? [1.0, 0.62, 0.28] : [0.52, 0.28, 0.13], lit ? 0.12 : 0.2, lit ? 0.11 : 0.05); }
      for (let k = 0; k < 160; k++) { const q = ballPt(0.45); add(x1 + q[0], y1 + 0.2 + q[1], z0 + q[2], [1.0, 0.45, 0.3], 0.18, 0.04); } // Verdunstung an der Spitze
    };
    pil(-1.1, -2.7, -0.55, 2.0, 0.95, 0.28, 3400, -0.3); pil(0.7, -2.7, 1.05, 0.5, 0.8, 0.3, 2000, -0.6); pil(2.3, -2.7, 2.1, -0.7, 0.6, 0.22, 1200, -0.9);
    for (let k = 0; k < 160; k++) add(2.5 + gS(1.4), 2.6 + gS(0.9), -3.2 + gS(1.0), [0.8, 0.88, 1.0], -1.0, 0.5 + rng() * 0.5); // Sternhaufen NGC 6611
    add(0.8, 0.9, -0.5, [1, 1, 1], -2.5, 0.9); add(-0.8, 2.2, -0.3, [1, 1, 1], -2.5, 0.9);
  });
  // Krebsnebel (M1): Fäden, blaues Synchrotronleuchten, Pulsar
  const crab = mkNeb('crab', NEBPOS.crab(), 5, (add) => {
    const ca = Math.cos(0.7), sa = Math.sin(0.7), rot = (x, y) => [x * ca - y * sa, x * sa + y * ca];
    for (let k = 0; k < 330; k++) { const q = ballPt(1), l = Math.hypot(q[0], q[1], q[2]) || 1; const P = [q[0] / l * 2.2, q[1] / l * 1.45, q[2] / l * 1.45]; const T = ballPt(1); const col = rng() < 0.7 ? [1.0, 0.5, 0.2] : (rng() < 0.5 ? [0.75, 0.95, 0.45] : [0.95, 0.25, 0.25]);
      for (let m = 0; m < 14; m++) { const u = m / 13 - 0.5, xy = rot(P[0] + T[0] * u * 0.9 + gS(0.04), P[1] + T[1] * u * 0.9 + gS(0.04)); add(xy[0], xy[1], P[2] + T[2] * u * 0.9, col, 0.1 + rng() * 0.07, 0.13); } }
    for (let k = 0; k < 3200; k++) { const q = ballPt(1.9), xy = rot(q[0] * 0.95, q[1] * 0.6); add(xy[0], xy[1], q[2] * 0.6, [0.36, 0.5, 1.0], 0.5 + rng() * 0.5, 0.014); }
    for (let k = 0; k < 900; k++) { const a = rng() * 6.283, r = (rng() < 0.5 ? 0.3 : 0.62) + gS(0.03), xy = rot(r * Math.cos(a) * 1.1, r * Math.sin(a) * 0.55); add(xy[0], xy[1], gS(0.05), [0.7, 0.8, 1.0], 0.1, 0.1); } // Wisps um den Pulsar
    for (let k = 0; k < 600; k++) { const t = (rng() - 0.5) * 2.6, xy = rot(gS(0.04), t * 0.9 + gS(0.04)); add(xy[0], xy[1], gS(0.04), [0.75, 0.85, 1.0], 0.1, 0.1); } // Jet
  });
  { const pm = objMat.clone(), pg = new THREE.BufferGeometry(); const c = NEBPOS.crab(); pg.setAttribute('position', new THREE.Float32BufferAttribute([c.x, c.y, c.z], 3)); pg.setAttribute('color', new THREE.Float32BufferAttribute([0.8, 0.9, 1], 3)); pg.setAttribute('sizePc', new THREE.Float32BufferAttribute([-4], 1)); pg.setAttribute('alpha', new THREE.Float32BufferAttribute([1], 1));
    crab.pulsar = new THREE.Points(pg, pm); crab.pulsar.frustumCulled = false; crab.pulsar.renderOrder = 3; world.add(crab.pulsar); crab.pm = pm; }
  // Carinanebel (NGC 3372)
  mkNeb('carina', NEBPOS.carina(), 80, (add) => {
    for (let k = 0; k < 6500; k++) add(gS(26), gS(17), gS(9) - 4, rng() < 0.22 ? [0.3, 0.9, 0.8] : [1.0, 0.34, 0.42], 3 + rng() * 7, 0.01);
    const ridge = (a, b, bend, n) => thread(add, a, b, bend, n, 1.3, [0.78, 0.42, 0.22], 2.2, 0.04);
    ridge([-26, -6, -3], [-2, -1, 0], 4, 1500); ridge([6, 1, 0], [30, -9, -2], -5, 1500); ridge([-3, -7, -2], [-9, -17, -5], 3, 900); ridge([-14, 8, -2], [4, 6, -1], -3, 900);
    for (const [x, y, h] of [[-14, -13, 6], [-17, -11, 4.5], [-11, -15, 3.5]]) { // Mystic Mountain
      for (let k = 0; k < 500; k++) { const t = rng(); add(x + gS(0.6) * (1 - t * 0.6), y + t * h, -3 + gS(0.5), t > 0.85 ? [1.0, 0.65, 0.35] : [0.6, 0.32, 0.16], 0.9, 0.07); } }
    for (let k = 0; k < 450; k++) add(-2 + gS(2.4), gS(2.0), gS(2.0), [0.75, 0.85, 1.0], -1.2, 0.5 + rng() * 0.4); // Tr 16
    for (let k = 0; k < 330; k++) add(8 + gS(2.0), -3 + gS(1.8), gS(2.0), [0.75, 0.85, 1.0], -1.2, 0.5 + rng() * 0.4); // Tr 14
    for (let k = 0; k < 700; k++) add(gS(24), gS(16), gS(8), [0.85, 0.9, 1.0], -1.0, 0.3 + rng() * 0.4);
    add(0, 0.4, 0, [1.0, 0.72, 0.45], -4.5, 1);
  });
  // Tarantelnebel (30 Doradus)
  mkNeb('tarantula', NEBPOS.tarantula(), 130, (add) => {
    for (let k = 0; k < 3500; k++) add(gS(32), gS(32), gS(18), rng() < 0.25 ? [0.3, 0.88, 0.85] : [1.0, 0.3, 0.45], 3 + rng() * 6, 0.01);
    for (let m = 0; m < 22; m++) { const cx = gS(24), cy = gS(24), R = 8 + rng() * 26, a0 = rng() * 6.283, da = 1.5 + rng() * 3.6; // Gasbögen (Superblasen)
      for (let k = 0; k < 420; k++) { const a = a0 + da * rng(), rr = R + gS(1.1); add(cx + rr * Math.cos(a), cy + rr * Math.sin(a), gS(2.5), rng() < 0.2 ? [0.4, 0.9, 0.85] : [1.0, 0.36, 0.5], 1.4 + rng() * 1.0, 0.045); } }
    for (let k = 0; k < 1400; k++) { const q = ballPt(1); add(q[0] * 2.2, q[1] * 2.2, q[2] * 2.2, [0.7, 0.8, 1.0], -1.2, 0.5 + rng() * 0.5); } // R136
    for (let k = 0; k < 700; k++) add(gS(6), gS(6), gS(5), [0.75, 0.85, 1.0], -1.0, 0.4 + rng() * 0.4);
    for (let k = 0; k < 300; k++) add(gS(2.5), gS(2.5), gS(2), [0.55, 0.7, 1.0], 2.0, 0.1);
  });
  // Antennengalaxien (NGC 4038/4039): Modell, Maßstab in pc
  mkNeb('antennae', NEBPOS.antennae(), 2.0e5, (add) => {
    const disk = (cx, cy, cz, rs, n, tilt, col) => { const ct = Math.cos(tilt), st = Math.sin(tilt);
      for (let k = 0; k < n; k++) { const r = -rs * Math.log(1 - rng() * 0.97), a = rng() * 6.283, x = r * Math.cos(a), y = r * Math.sin(a) * ct, z = r * Math.sin(a) * st + gS(rs * 0.06); add(cx + x, cy + y, cz + z, col, 250 + rng() * 350, 0.03); }
      for (let k = 0; k < n * 0.18; k++) { const q = ballPt(rs * 0.5); add(cx + q[0], cy + q[1], cz + q[2], [1.0, 0.9, 0.65], 300, 0.04); } };
    disk(-3800, 3600, 0, 4200, 6500, 0.9, [0.95, 0.88, 0.75]); disk(3600, -3400, 600, 4600, 6500, 0.5, [0.95, 0.88, 0.75]);
    const tail = (x0, y0, ang0, turn, len, n, col) => { for (let k = 0; k < n; k++) { const t = rng(), L = t * len, a = ang0 + turn * t, x = x0 + L * Math.cos(a - turn * t * 0.5), y = y0 + L * Math.sin(a - turn * t * 0.5); const w = 1800 * (1 - 0.55 * t); add(x + gS(w), y + gS(w), gS(w * 0.6), col, 300 + rng() * 500, 0.03 * (1.1 - 0.5 * t)); } };
    tail(-7000, 6000, 2.9, -1.1, 95000, 4300, [0.8, 0.85, 1.0]); tail(7000, -6000, -0.25, 1.1, 85000, 3900, [0.8, 0.85, 1.0]);
    for (let k = 0; k < 520; k++) add(gS(2600) + 400, gS(2200), gS(700), rng() < 0.5 ? [0.55, 0.7, 1.0] : [1.0, 0.45, 0.65], 180 + rng() * 420, 0.09); // junge Sternhaufen
    for (let k = 0; k < 900; k++) add(gS(5500), gS(5500), gS(1500), [1.0, 0.55, 0.7], 250, 0.03);
  });
  const LB = (id, text, up, col) => { const c = NEBPOS[id](); const sz = NEBS.find(n => n.id === id).size; addLabel(text, c.clone().add(new THREE.Vector3(0, up, 0)), [1 / (sz * 40), 1 / (sz * 0.12)], { color: col, size: 40, ang: 0.03, center: 0.5 }); };
  LB('orion', 'Orion-Nebel (M42) · 1.270 Lj', 6, '#ffb3c7'); LB('pillars', 'Säulen der Schöpfung (M16) · 5.700 Lj', 4, '#ffcf9a'); LB('crab', 'Krebsnebel (M1) · 6.500 Lj', 3.2, '#ffb48a');
  LB('carina', 'Carinanebel · 7.500 Lj', 45, '#ffb3c7'); LB('tarantula', 'Tarantelnebel (30 Dor) · 162.000 Lj', 75, '#ffb3c7'); LB('antennae', 'Antennengalaxien · rund 65 Mio. Lj', 110000, '#cfd8ff');
}
"""
rep("function buildObjects() {", GEN+"function buildObjects() {")
rep("  // Andromeda-Galaxie (Modell)\n  const m = cloudBuilder();","  buildNebulae();\n  // Andromeda-Galaxie (Modell)\n  const m = cloudBuilder();")

# 5) Frame
rep("    if (cephMat) {","""    for (const nb of NEBS) { const a = sstep(lg(1 / (nb.size * 5)), lg(1 / (nb.size * 1.1)), ls); nb.mat.uniforms.uH.value = Hpx; nb.mat.uniforms.uAlpha.value = a; nb.pts.visible = a > 0.005;
      if (nb.pm) { nb.pm.uniforms.uH.value = Hpx; nb.pm.uniforms.uAlpha.value = a * (0.25 + 0.75 * Math.pow(Math.max(0, Math.sin(performance.now() * 0.0188)), 2)); nb.pulsar.visible = a > 0.005; } }
    if (cephMat) {""")
open(p,'w').write(s)
