# v8 (Vorschau): Sagittarius A* – S-Sterne auf gemessenen Bahnen (GRAVITY 2022, Gillessen 2017), Schatten nach EHT 2022,
# Hotspot nach GRAVITY 2018, Röntgenflares nach Chandra. Taste „Schwarzes Loch“: S-Sterne <-> Schatten.
import sys
f = sys.argv[1]; s = open(f, encoding='utf-8').read()
def rep(old, new):
    global s
    assert s.count(old) == 1, old[:90]
    s = s.replace(old, new)

rep("e('m31'), e('tour'), e('gcir'));", "e('m31'), e('sgra'), e('tour'), e('gcir'), e('sgra2'));")
rep("    { id: 'tour', label: 'Sternenflug',", """    { id: 'sgra', label: 'Schwarzes Loch', focus: () => new THREE.Vector3(0, 0, 0), scale: SGRA_S1, vr: [0, -0.05, 1.4], cam: [-0.8, 1.0, 3.2],
      title: 'Sagittarius A*: Sterne um das Schwarze Loch', text: 'Du blickst auf die innersten 0,1 Lichtjahre der Milchstraße. Die S-Sterne kreisen hier um ein unsichtbares Objekt mit 4,3 Millionen Sonnenmassen. S2 braucht 16 Jahre für eine Runde, kommt dem Schwarzen Loch bis auf 120 Astronomische Einheiten nahe und rast dort mit 2,6 % der Lichtgeschwindigkeit. Zeitraffer: 1 Jahr pro Sekunde. Drück die Taste noch einmal für den Schatten.', src: 'Bahnen: GRAVITY-Kollaboration 2022 (S2, S29, S38, S55) und Gillessen et al. 2017 (übrige), gemessen mit VLT und Keck. Masse 4,297 Mio. Sonnenmassen, Abstand 8.277 pc: GRAVITY 2022. Sternfarben grob nach Spektraltyp.', data: 'mess' },
    { id: 'sgra2', label: 'Schatten', hidden: true, focus: () => new THREE.Vector3(0, 0, 0), scale: SGRA_S2, vr: [0, 0, 1.3], cam: [-0.2, 0.25, 2.4],
      title: 'Der Schatten von Sagittarius A*', text: 'Das Event Horizon Telescope hat einen leuchtenden Ring von 51,8 Mikrobogensekunden gemessen, so groß wie ein Donut auf dem Mond von der Erde aus gesehen. Der dunkle Schatten ist rund fünfmal so groß wie der Ereignishorizont, weil das Schwarze Loch das Licht um sich herum ablenkt. Der helle Fleck ist ein Hotspot, wie ihn GRAVITY in etwa 50 Minuten umlaufen sah. Bei einem Röntgenflare (Chandra, etwa einmal am Tag) leuchtet die Umgebung auf. Zeitraffer: 1 Minute pro Sekunde.', src: 'Ringgröße: EHT 2022 (Messung). Helle Knoten, Schatten und Glühen: Modell nach dem EHT-Bild. Hotspot: GRAVITY 2018 (Radius, Umlaufzeit). Röntgenflares: Chandra (Häufigkeit, Stärke), Ablauf im Zeitraffer: Modell.', data: 'beides' },
    { id: 'tour', label: 'Sternenflug',""")
rep("const TOUR_X0 =", """// Sagittarius A*: Maßstäbe (Meter pro Parsec) und Grundgrößen
const AU_PC = 1 / 206264.8, SGRA_D = 8277, SGRA_M = 4.297e6;     // GRAVITY 2022
const RG_AU = SGRA_M * 1.4766 / 1.495979e8;                        // GM/c² in AE (≈ 0,042 AE)
const SGRA_S1 = 1 / (2500 * AU_PC), SGRA_S2 = 1 / (0.6 * AU_PC);  // 1 m ≙ 2.500 AE bzw. 0,6 AE
const TOUR_X0 =""")

# Tasten-Logik
rep("""  if (id === 'tour' && currentDest === 'tour' && (tourOn || flight)) {""", """  if (id === 'sgra' && (currentDest === 'sgra' || currentDest === 'sgra2')) { flyTo(currentDest === 'sgra' ? 'sgra2' : 'sgra'); return; }
  if (id === 'tour' && currentDest === 'tour' && (tourOn || flight)) {""")
rep("""  if (d.id === 'tour') return""", """  if (d.id === 'sgra') return currentDest === 'sgra' ? 'Schatten zeigen' : currentDest === 'sgra2' ? 'S-Sterne zeigen' : d.label;
  if (d.id === 'tour') return""")
rep("const on = b.dataset.id === id || (id === 'gcir' && b.dataset.id === 'gc');", "const on = b.dataset.id === id || (id === 'gcir' && b.dataset.id === 'gc') || (id === 'sgra2' && b.dataset.id === 'sgra');")
rep("on: () => currentDest === d.id || (d.id === 'gc' && currentDest === 'gcir') })),", "on: () => currentDest === d.id || (d.id === 'gc' && currentDest === 'gcir') || (d.id === 'sgra' && currentDest === 'sgra2') })),")
rep("x.id === (currentDest === 'gcir' ? 'gc' : currentDest)", "x.id === (currentDest === 'gcir' ? 'gc' : currentDest === 'sgra2' ? 'sgra' : currentDest)")
rep("nav.scale = Math.min(2, Math.max(1 / 600000, nav.scale * k));", "nav.scale = Math.min(4e6, Math.max(1 / 600000, nav.scale * k));")
rep("""  // Was 1 Meter im Raum gerade bedeutet
  const ly = 1 / nav.scale * LY;""", """  if (currentDest === 'sgra' && !flight) return 'Jahr ' + sgraYear.toFixed(1).replace('.', ',') + ' · 1 Jahr pro Sekunde';
  if (currentDest === 'sgra2' && !flight) return 'Zeitraffer: 1 Minute pro Sekunde';
  // Was 1 Meter im Raum gerade bedeutet
  const ly = 1 / nav.scale * LY;
  if (ly < 0.2) { const au = 1 / nav.scale / AU_PC; return '1 m ≙ ' + (au >= 10 ? fmtInt(au) : fmt(au, 2)) + ' AE'; }""")

# Aufbau
rep("  const rc = document.createElement('canvas'); rc.width = rc.height = 128; const rx = rc.getContext('2d');", "  buildSgrA();\n  const rc = document.createElement('canvas'); rc.width = rc.height = 128; const rx = rc.getContext('2d');")
rep("function relabel() {", r"""// ---------- Sagittarius A* ----------
// Bahnelemente: Name, a ["], e, i [°], Ω [°], ω [°], tPeri [Jahr], Spektraltyp grob (B = blau, K/M = rot), K-Helligkeit
const SSTARS = [
  ['S2', 0.12495, 0.88441, 134.70, 228.19, 66.25, 2018.3789, 'B', 13.95], ['S38', 0.14254, 0.8145, 166.65, 109.45, 27.17, 2022.7044, 'M', 17.0],
  ['S29', 0.3975, 0.9693, 144.37, 7.00, 205.79, 2021.4104, 'B', 16.7], ['S55', 0.10440, 0.7267, 158.52, 314.94, 322.78, 2021.6940, 'B', 17.5],
  ['S1', 0.5950, 0.5560, 119.14, 342.04, 122.30, 2001.80, 'B', 14.7], ['S4', 0.3570, 0.3905, 80.33, 258.84, 290.80, 1957.4, 'B', 14.4],
  ['S6', 0.6574, 0.8400, 87.24, 85.07, 116.23, 2108.61, 'B', 15.4], ['S8', 0.4047, 0.8031, 74.37, 315.43, 346.70, 1983.64, 'B', 14.5],
  ['S9', 0.2724, 0.6440, 82.41, 156.60, 150.60, 1976.71, 'B', 15.1], ['S12', 0.2987, 0.8883, 33.56, 230.10, 317.90, 1995.59, 'B', 15.5],
  ['S13', 0.2641, 0.4250, 24.70, 74.50, 245.20, 2004.86, 'B', 15.8], ['S14', 0.2863, 0.9761, 100.59, 226.38, 334.59, 2000.12, 'B', 15.7],
  ['S17', 0.3559, 0.3970, 96.83, 191.62, 326.00, 1991.19, 'K', 15.3], ['S18', 0.2379, 0.4710, 110.67, 49.11, 349.46, 1993.86, 'B', 16.7],
  ['S19', 0.5200, 0.7500, 71.96, 344.60, 155.20, 2005.39, 'K', 16.0], ['S21', 0.2190, 0.7640, 58.80, 259.64, 166.40, 2027.40, 'B', 16.9],
  ['S31', 0.4490, 0.5497, 109.03, 137.16, 308.00, 2018.07, 'B', 15.7], ['S39', 0.3700, 0.9236, 89.36, 159.03, 23.30, 2000.06, 'B', 16.8],
  ['S60', 0.3877, 0.7179, 126.87, 170.54, 29.37, 2023.89, 'B', 16.3], ['S175', 0.4140, 0.9867, 88.53, 326.83, 68.52, 2009.51, 'B', 17.5],
];
let sgraYear = 2000, sgraMin = 0, sgra = null;
function buildSgrA() {
  // Himmelsrichtungen am Ort von Sgr A* in Szenenkoordinaten
  const ra = 266.41684, de = -29.00781, d = 1e-4, v = (a, b) => new THREE.Vector3(...icrsToScene(a, b, 1));
  const los = v(ra, de).normalize(), north = v(ra, de + d).sub(v(ra, de)).normalize(), east = v(ra + d / Math.cos(de * Math.PI / 180), de).sub(v(ra, de)).normalize();
  const g = new THREE.Group(); world.add(g);
  const asPc = SGRA_D * AU_PC; // 1 Bogensekunde in pc
  const stars = SSTARS.map(([name, a, e, inc, Om, om, tp, typ, K]) => {
    const r = Math.PI / 180, I = inc * r, O = Om * r, w = om * r, A = a * asPc;
    const aAU = a * SGRA_D, P = Math.sqrt(aAU * aAU * aAU / SGRA_M);
    // Thiele-Innes: x = Dec-Versatz (Nord), y = RA-Versatz (Ost), z = Sichtlinie
    const TA = A * (Math.cos(w) * Math.cos(O) - Math.sin(w) * Math.sin(O) * Math.cos(I)), TB = A * (Math.cos(w) * Math.sin(O) + Math.sin(w) * Math.cos(O) * Math.cos(I));
    const TF = A * (-Math.sin(w) * Math.cos(O) - Math.cos(w) * Math.sin(O) * Math.cos(I)), TG = A * (-Math.sin(w) * Math.sin(O) + Math.cos(w) * Math.cos(O) * Math.cos(I));
    const TC = A * Math.sin(w) * Math.sin(I), TH = A * Math.cos(w) * Math.sin(I);
    const pos = (t, out) => {
      const M = 2 * Math.PI * (t - tp) / P; let E = M + e * Math.sin(M); for (let k = 0; k < 8; k++) E -= (E - e * Math.sin(E) - M) / (1 - e * Math.cos(E));
      const X = Math.cos(E) - e, Y = Math.sqrt(1 - e * e) * Math.sin(E);
      return out.copy(north).multiplyScalar(TA * X + TF * Y).addScaledVector(east, TB * X + TG * Y).addScaledVector(los, TC * X + TH * Y);
    };
    const col = typ === 'B' ? [0.7, 0.82, 1.0] : [1.0, 0.68, 0.42];
    const pts = []; const q = new THREE.Vector3(); for (let k = 0; k <= 360; k++) { const M = k / 360; pos(tp + M * P, q); pts.push(q.x, q.y, q.z); }
    const lg2 = new THREE.BufferGeometry(); lg2.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3));
    const line = new THREE.Line(lg2, new THREE.LineBasicMaterial({ color: new THREE.Color(...col), transparent: true, opacity: name === 'S2' ? 0.75 : 0.32 })); g.add(line);
    return { name, P, pos, col, K, typ, cur: new THREE.Vector3(), lbl: null };
  });
  const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(stars.length * 3), 3));
  sg.setAttribute('color', new THREE.Float32BufferAttribute(stars.flatMap(s => s.col), 3)); sg.setAttribute('ks', new THREE.Float32BufferAttribute(stars.map(s => s.K - 13), 1));
  const sp = new THREE.Points(sg, irMat.clone()); sp.material.uniforms.uAlpha.value = 1; sp.frustumCulled = false; g.add(sp);
  const LR = [SGRA_S1 / 10, SGRA_S1 * 10];
  for (const st of stars) if (['S2', 'S29', 'S38', 'S55', 'S14', 'S175'].includes(st.name)) st.lbl = addLabel(st.name, st.cur, LR, { color: st.typ === 'B' ? '#bcd4ff' : '#ffc08a', size: 34, ang: 0.022 });
  addLabel('Sgr A* · 4,3 Mio. Sonnenmassen', new THREE.Vector3(0, 0, 0), LR, { color: '#ffe0a0', size: 34, ang: 0.024 });
  addLabel('Sternbahnen: Messdaten', new THREE.Vector3(0, 5000 * AU_PC, 0), LR, { color: '#8ee6aa', weight: 600, center: 0.5, always: true });
  // Schatten-Ebene
  const h = new THREE.Group(); world.add(h);
  const ringAU = 51.8e-6 * SGRA_D;                     // Ringdurchmesser aus EHT 2022 in AE
  const shadowR = Math.sqrt(27) * RG_AU * AU_PC;        // Schattenradius (Modell: nicht rotierendes Loch)
  const hole = new THREE.Mesh(new THREE.SphereGeometry(shadowR * 0.92, 48, 32), new THREE.MeshBasicMaterial({ color: 0x000000 })); h.add(hole);
  const tex = (draw, n = 512) => { const c = document.createElement('canvas'); c.width = c.height = n; draw(c.getContext('2d'), n); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
  // Ring mit drei hellen Knoten wie im EHT-Bild (Lage der Knoten: Modell)
  const ringTex = tex((x, n) => { const im = x.createImageData(n, n), R = n * 0.25;
    for (let yy = 0; yy < n; yy++) for (let xx = 0; xx < n; xx++) { const dx = xx - n / 2, dy = yy - n / 2, r = Math.hypot(dx, dy), ph = Math.atan2(dy, dx);
      const prof = Math.exp(-Math.pow((r - R) / (n * 0.028), 2)) + 0.18 * Math.exp(-Math.pow((r - R) / (n * 0.09), 2));
      const knots = 0.3 + 0.7 * Math.pow(Math.max(Math.cos(1.5 * (ph - 0.6)), 0), 3) + 0.3 * Math.pow(Math.max(Math.cos(ph + 2.2), 0), 2);
      const v = Math.min(1, prof * knots * 1.3), o = (yy * n + xx) * 4;
      im.data[o] = 255 * Math.min(1, v * 1.25); im.data[o + 1] = 255 * Math.min(1, v * 0.72); im.data[o + 2] = 255 * Math.min(1, v * 0.28); im.data[o + 3] = 255 * v; }
    x.putImageData(im, 0, 0); });
  const ring = new THREE.Sprite(new THREE.SpriteMaterial({ map: ringTex, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: false }));
  ring.scale.setScalar(ringAU * AU_PC * 2); ring.renderOrder = 2; h.add(ring);  // Ring liegt bei 25 % der Breite -> Durchmesser = halbe Spritebreite
  const glowTex = tex((x, n) => { const gr = x.createRadialGradient(n / 2, n / 2, 0, n / 2, n / 2, n / 2); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.25, 'rgba(255,255,255,0.45)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = gr; x.fillRect(0, 0, n, n); }, 128);
  const hot = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color: 0xfff0d0, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); hot.scale.setScalar(3 * RG_AU * AU_PC); h.add(hot);
  const xray = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color: 0x9a7bff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false })); xray.scale.setScalar(40 * RG_AU * AU_PC); h.add(xray);
  const L2 = [2e4, 4e6];
  addLabel('Ring: EHT-Messung (51,8 µas) · Aussehen: Modell', new THREE.Vector3(0, 0.55 * AU_PC, 0), L2, { color: '#ffc46b', size: 32, center: 0.5, always: true });
  const flareLbl = addLabel('Röntgenflare (Chandra): bis 100-mal heller', new THREE.Vector3(0, -0.55 * AU_PC, 0), L2, { color: '#b9a6ff', size: 32, center: 0.5, always: true });
  const hotLbl = addLabel('Hotspot (GRAVITY)', new THREE.Vector3(), L2, { color: '#fff0d0', size: 30, ang: 0.022 });
  const HS_R = 8 * RG_AU * AU_PC, HS_P = 2 * Math.PI * Math.pow(8, 1.5) * SGRA_M * 4.9255e-6 / 60; // Umlaufzeit in Minuten (≈ 50)
  sgra = { g, h, stars, sp, hot, xray, flareLbl, hotLbl, north, east, HS_R, HS_P };
}
function stepSgrA(dt) {
  if (!sgra) return;
  const ls = lg(nav.scale);
  const aS = sstep(lg(SGRA_S1 / 30), lg(SGRA_S1 / 3), ls) * (1 - sstep(lg(SGRA_S2 / 300), lg(SGRA_S2 / 30), ls)), aH = sstep(lg(SGRA_S2 / 30), lg(SGRA_S2 / 3), ls);
  sgra.g.visible = aS > 0.01; sgra.h.visible = aH > 0.01;
  if (sgra.g.visible) {
    sgraYear += dt; if (sgraYear > 2040) sgraYear = 1995;
    const pa = sgra.sp.geometry.attributes.position;
    sgra.stars.forEach((st, k) => { st.pos(sgraYear, st.cur); pa.setXYZ(k, st.cur.x, st.cur.y, st.cur.z); });
    pa.needsUpdate = true; sgra.sp.material.uniforms.uPix.value = renderer.xr.isPresenting ? 1.5 : renderer.getPixelRatio(); sgra.sp.material.uniforms.uAlpha.value = aS;
  }
  if (sgra.h.visible) {
    sgraMin += dt * 1;   // 1 Minute pro Sekunde
    const ph = -2 * Math.PI * sgraMin / sgra.HS_P;   // im Uhrzeigersinn am Himmel (GRAVITY 2018)
    sgra.hot.position.copy(sgra.north).multiplyScalar(Math.cos(ph) * sgra.HS_R).addScaledVector(sgra.east, -Math.sin(ph) * sgra.HS_R);
    sgra.hotLbl.pc.copy(sgra.hot.position);
    // Zeitraffer: alle 80 Minuten ein Flare von etwa 25 Minuten (in Wirklichkeit etwa einmal pro Tag)
    const t = sgraMin % 80, fl = t < 25 ? Math.sin(Math.PI * t / 25) : 0;
    sgra.xray.material.opacity = 0.55 * fl * aH; sgra.hot.material.opacity = (0.45 + 0.55 * fl) * aH;
    sgra.flareLbl.s.material.opacity = fl > 0.1 ? 1 : 0;
  }
}
function relabel() {""")
rep("stepFlight(dt); stepTour();", "stepFlight(dt); stepTour(); stepSgrA(dt);")
open(f, 'w', encoding='utf-8').write(s); print('ok')
