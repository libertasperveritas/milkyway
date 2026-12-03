import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:90])
    s = s.replace(old, new)

# 1) Start 50 Lichtjahre von der Sonne (1,6 m Abstand bei 0,104 m pro Parsec)
rep("scale: 0.06, vr: [0, -0.15, 1.6], cam: [0, 1.4, 4.2],", "scale: 0.104, vr: [0, -0.15, 1.6], cam: [0, 0.5, 1.5],")
rep("const nav = { scale: 0.06, focus: SUN.clone(), anchor: new THREE.Vector3() };", "const nav = { scale: 0.104, focus: SUN.clone(), anchor: new THREE.Vector3() };")
rep("camera.position.set(0, 1.4, 4.2);", "camera.position.set(0, 0.5, 1.5);")
rep("text: '108.655 Sterne im Umkreis", "text: 'Du blickst aus 50 Lichtjahren Abstand auf die Sonne. 108.655 Sterne im Umkreis")

# 2) Neue Ziele
rep("// ---------- Hilfen ----------", """const posOf = (l, b, d) => { const p = lbToScene(l, b, d); return new THREE.Vector3(p[0], p[1], p[2]).add(SUN); };
const objPos = { orion: () => posOf(209.01, -19.38, 412), pleiades: () => posOf(166.57, -23.52, 136), m31: () => posOf(121.17, -21.57, 778000) };
{
  const extra = [
    { id: 'gc', label: 'Galaktisches Zentrum', focus: () => new THREE.Vector3(0, 0, 0), scale: 1 / 3500, vr: [0, -0.1, 1.7], cam: [0, 1.6, 3.0],
      title: 'Das Zentrum der Milchstraße', text: 'Rund 26.700 Lichtjahre von uns entfernt, im Sternbild Schütze. Hier drängen sich Millionen alter, gelblicher Sterne um das Schwarze Loch Sagittarius A* mit etwa 4 Millionen Sonnenmassen. Der Balken ist die längliche Sternansammlung quer durchs Zentrum. Staub verdeckt den direkten Blick im sichtbaren Licht.', src: 'Entfernung: GRAVITY-Kollaboration 2019. Form von Balken und Zentrum: vereinfachtes Modell.' },
    { id: 'pleiades', label: 'Plejaden', focus: () => objPos.pleiades(), scale: 0.1, vr: [0, -0.05, 1.5], cam: [0, 0.6, 1.8],
      title: 'Die Plejaden (M45)', text: 'Etwa 440 Lichtjahre entfernt und rund 100 Millionen Jahre alt. Über tausend Sterne, die gemeinsam entstanden sind. Die hellsten leuchten bläulich, mit bloßem Auge sieht man etwa sieben davon, das Siebengestirn.', src: 'Lage und Entfernung: Gaia-Ergebnisse. Verteilung der Sterne und Farben: Modell, keine einzelnen Messdaten.' },
    { id: 'orion', label: 'Orion-Nebel', focus: () => objPos.orion(), scale: 0.12, vr: [0, -0.05, 1.5], cam: [0, 0.6, 1.8],
      title: 'Der Orion-Nebel (M42)', text: 'Etwa 1.340 Lichtjahre entfernt, die nächste große Sternentstehungsregion. Rotes Wasserstoffgas, türkisfarbene Sauerstoffwolken und mittendrin junge, heiße Sterne. Das bloße Auge sieht ihn als verschwommenen Fleck im Schwert des Orion.', src: 'Lage und Entfernung: Literaturwerte. Gas, Farben und Sterne: künstlerisches Modell, keine Messdaten.' },
    { id: 'm31', label: 'Andromeda', focus: () => objPos.m31(), scale: 1 / 20000, vr: [0, -0.2, 2.4], cam: [0, 1.7, 3.2],
      title: 'Die Andromeda-Galaxie (M31)', text: 'Etwa 2,5 Millionen Lichtjahre entfernt, über 150.000 Lichtjahre groß und mit rund einer Billion Sternen. Sie nähert sich der Milchstraße mit etwa 110 km/s. In vier bis fünf Milliarden Jahren werden beide verschmelzen. Gaia misst hier keine einzelnen Sterne.', src: 'Lage und Entfernung: Literaturwerte. Gestalt: Modell.' },
  ];
  const by = (id) => DESTS.find(d => d.id === id), e = (id) => extra.find(d => d.id === id);
  DESTS.splice(0, DESTS.length, by('galaxy'), e('gc'), by('arm'), by('sun'), by('hyades'), e('pleiades'), e('orion'), by('mc'), e('m31'));
}

// ---------- Hilfen ----------""")

# 3) Variablen
rep("let near, far, model, nearPts, farPts, modelPts, nearMat, farMat, selRing, gaiaRing;", "let near, far, model, nearPts, farPts, modelPts, nearMat, farMat, selRing, gaiaRing, objPts, objMat, m31Pts, m31Mat;")

# 4) Objekte erzeugen
rep("function initScene() {", r"""// Weiche Partikel in Parsec-Größe: Nebel, Sternhaufen, Andromeda. sizePc < 0 bedeutet punktförmiger Stern.
const objVS = `
  attribute vec3 color; attribute float sizePc; attribute float alpha;
  uniform float uH; uniform float uAlpha;
  varying vec3 vColor; varying float vAlpha;
  void main(){
    vec4 mv = modelViewMatrix * vec4(position, 1.0);
    gl_Position = projectionMatrix * mv;
    if (sizePc < 0.0) { gl_PointSize = clamp(2.2 * -sizePc, 1.8, 9.0); vAlpha = alpha * uAlpha; }
    else {
      float sc = length(modelViewMatrix[0].xyz);
      float px = sizePc * sc * projectionMatrix[1][1] * uH * 0.5 / max(-mv.z, 0.01);
      gl_PointSize = clamp(px, 1.5, 150.0);
      vAlpha = alpha * uAlpha * (px < 1.5 ? (px * px) / 2.25 : 1.0);
    }
    vColor = color;
  }`;
const objFS = `
  varying vec3 vColor; varying float vAlpha;
  void main(){ float r = length(gl_PointCoord - 0.5) * 2.0; if (r > 1.0) discard; gl_FragColor = vec4(vColor, exp(-r * r * 3.2) * vAlpha); }`;
function cloudBuilder() {
  const P = [], C = [], Z = [], A = [];
  return { add(x, y, z, c, size, a) { P.push(x, y, z); C.push(c[0], c[1], c[2]); Z.push(size); A.push(a); },
    geo() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setAttribute('sizePc', new THREE.Float32BufferAttribute(Z, 1)); g.setAttribute('alpha', new THREE.Float32BufferAttribute(A, 1)); return g; } };
}
function buildObjects() {
  objMat = new THREE.ShaderMaterial({ uniforms: { uH: { value: 800 }, uAlpha: { value: 0 } }, vertexShader: objVS, fragmentShader: objFS, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
  m31Mat = objMat.clone();
  const el = (sx, sy, sz) => [gauss() * sx, gauss() * sy, gauss() * sz];
  // Orion-Nebel und Plejaden
  const o = cloudBuilder();
  { const c = objPos.orion(); const at = (v, k) => [c.x + v[0], c.y + v[1], c.z + v[2]];
    for (let k = 0; k < 1800; k++) { const q = at(el(2.6, 1.8, 2.2)); o.add(q[0], q[1], q[2], [1.0, 0.28, 0.45], 0.9 + rng() * 1.4, 0.05 + rng() * 0.04); }
    for (let k = 0; k < 1200; k++) { const v = el(1.7, 1.3, 1.5); v[0] += 1.0; v[1] -= 0.4; const q = at(v); o.add(q[0], q[1], q[2], [0.25, 0.9, 0.85], 0.7 + rng() * 0.9, 0.04 + rng() * 0.03); }
    for (let k = 0; k < 600; k++) { const q = at(el(0.8, 0.7, 0.8)); o.add(q[0], q[1], q[2], [1.0, 0.9, 0.85], 0.4 + rng() * 0.5, 0.10 + rng() * 0.06); }
    for (let k = 0; k < 900; k++) { const q = at(el(6, 4.5, 5)); o.add(q[0], q[1], q[2], [0.9, 0.25, 0.35], 2.5 + rng() * 1.5, 0.02 + rng() * 0.015); }
    for (let k = 0; k < 500; k++) { const q = at(el(3.2, 2.6, 2.8)); o.add(q[0], q[1], q[2], [0.45, 0.4, 1.0], 1.5 + rng() * 1.0, 0.03); }
    for (let k = 0; k < 350; k++) { const q = at(el(2.6, 2.2, 2.4)); o.add(q[0], q[1], q[2], [0.75, 0.85, 1.0], -1, 0.5 + rng() * 0.5); }
    for (let k = 0; k < 4; k++) { const q = at(el(0.12, 0.12, 0.12)); o.add(q[0], q[1], q[2], [0.85, 0.9, 1.0], -2.5, 1); }
    addLabel('Orion-Nebel (M42) · 1.340 Lj', c.clone().add(new THREE.Vector3(0, 9, 0)), [1 / 2500, 3], { color: '#ffb3c7', size: 40, ang: 0.03, center: 0.5 });
  }
  { const c = objPos.pleiades(); const at = (v) => [c.x + v[0], c.y + v[1], c.z + v[2]];
    for (let k = 0; k < 520; k++) { const q = at(el(3.6, 3.2, 3.4)); o.add(q[0], q[1], q[2], rng() < 0.6 ? [0.62, 0.78, 1.0] : [0.85, 0.9, 1.0], -1, 0.4 + rng() * 0.5); }
    for (let k = 0; k < 7; k++) { const q = at(el(1.3, 1.2, 1.2)); o.add(q[0], q[1], q[2], [0.7, 0.85, 1.0], -2.4, 1); }
    for (let k = 0; k < 60; k++) { const q = at(el(3, 2.6, 2.8)); o.add(q[0], q[1], q[2], [0.4, 0.6, 1.0], 1.6 + rng() * 1.6, 0.035); }
    addLabel('Plejaden (M45) · 440 Lj', c.clone().add(new THREE.Vector3(0, 8, 0)), [1 / 2500, 3], { color: '#bcd4ff', size: 40, ang: 0.03, center: 0.5 });
  }
  // Leuchten um das Schwarze Loch im Zentrum
  o.add(0, 0, 0, [1.0, 0.85, 0.6], 450, 0.35); o.add(0, 0, 0, [1.0, 1.0, 0.9], 120, 0.6);
  addLabel('Sagittarius A* (Schwarzes Loch)', new THREE.Vector3(0, -600, 0), [1 / 20000, 1 / 700], { color: '#ffe0a0', size: 40, ang: 0.026, center: 0.5 });
  objPts = new THREE.Points(o.geo(), objMat); objPts.frustumCulled = false; world.add(objPts);
  // Andromeda-Galaxie (Modell)
  const m = cloudBuilder(); const c2 = objPos.m31();
  const u = c2.clone().sub(SUN).normalize(); const e1 = new THREE.Vector3().crossVectors(u, new THREE.Vector3(0, 1, 0)).normalize(); const e2 = new THREE.Vector3().crossVectors(u, e1).normalize();
  const inc = 77 * Math.PI / 180; const n = u.clone().multiplyScalar(Math.cos(inc)).addScaledVector(e2, Math.sin(inc)).normalize(); const w = new THREE.Vector3().crossVectors(n, e1).normalize();
  const put = (a, b, h, col, size, al) => { const x = c2.x + a * e1.x + b * w.x + h * n.x, y = c2.y + a * e1.y + b * w.y + h * n.y, z = c2.z + a * e1.z + b * w.z + h * n.z; m.add(x, y, z, col, size, al); };
  for (let k = 0; k < 7000; k++) { const v = el(1300, 1300, 1000); put(v[0], v[1], v[2], [1.0, 0.82, 0.55], 250 + rng() * 200, 0.05 + rng() * 0.04); }
  const tanP = Math.tan(12 * Math.PI / 180);
  for (let k = 0; k < 40000; k++) {
    let R, phi; const r = rng();
    if (r < 0.38) { R = 10000 + gauss() * 1500; phi = rng() * Math.PI * 2; }
    else { do { R = 1500 - Math.log(1 - rng()) * 6000; } while (R > 24000); phi = (rng() < 0.5 ? 0 : Math.PI) + Math.log(R / 3000) / tanP + gauss() * 0.22; }
    const young = rng() < 0.55; const pink = young && rng() < 0.18;
    const col = pink ? [1.0, 0.45, 0.65] : (R < 5000 ? [1.0, 0.82, 0.62] : (young ? [0.65, 0.78, 1.0] : [0.9, 0.85, 0.75]));
    put(R * Math.cos(phi), R * Math.sin(phi), gauss() * 350, col, 200 + rng() * 220, 0.03 + rng() * 0.03);
  }
  m31Pts = new THREE.Points(m.geo(), m31Mat); m31Pts.frustumCulled = false; world.add(m31Pts);
  addLabel('Andromeda-Galaxie (M31) · 2,5 Mio. Lj', c2.clone().add(new THREE.Vector3(0, 27000, 0)), [1 / 600000, 1 / 6000], { color: '#cfd8ff', size: 40, ang: 0.03, center: 0.5 });
}

function initScene() {""")
rep("modelPts = new THREE.Points(mg, modelMat); modelPts.frustumCulled = false; world.add(modelPts);",
    "modelPts = new THREE.Points(mg, modelMat); modelPts.frustumCulled = false; world.add(modelPts);\n  buildObjects();")

# 5) Frame: Sterne bei winzigen Maßstäben ausblenden, Objekte einblenden
rep("const farA = 1 - 0.75 * sstep(lg(0.02), lg(0.15), ls);", "const farA = (1 - 0.75 * sstep(lg(0.02), lg(0.15), ls)) * (1 - sstep(lg(1 / 40000), lg(1 / 150000), ls));")
rep("modelPts.visible = modelMat.uniforms.uAlpha.value > 0.01;",
"""modelPts.visible = modelMat.uniforms.uAlpha.value > 0.01;
    const Hpx = vr ? 1700 : renderer.domElement.height;
    objMat.uniforms.uH.value = Hpx; m31Mat.uniforms.uH.value = Hpx;
    objMat.uniforms.uAlpha.value = sstep(lg(1 / 8000), lg(1 / 1500), ls) * (1 - sstep(lg(1 / 60), lg(1 / 8), ls));
    m31Mat.uniforms.uAlpha.value = 1 - sstep(lg(1 / 30000), lg(1 / 5000), ls);
    objPts.visible = objMat.uniforms.uAlpha.value > 0.005; m31Pts.visible = m31Mat.uniforms.uAlpha.value > 0.005;""")

# 6) Bedienfeld für neun Ziele
rep("const PW = 1024, PH = 990;", "const PW = 1024, ROWS = Math.ceil(DESTS.length / 3), EX = (ROWS - 2) * 96, PH = 990 + EX;")
rep("{ x: 30, y: 290, w: 230, h: 80, label: 'Namen'", "{ x: 30, y: 290 + EX, w: 230, h: 80, label: 'Namen'")
rep("{ x: 276, y: 290, w: 230, h: 80, label: 'Heller'", "{ x: 276, y: 290 + EX, w: 230, h: 80, label: 'Heller'")
rep("{ x: 522, y: 290, w: 230, h: 80, label: 'Dunkler'", "{ x: 522, y: 290 + EX, w: 230, h: 80, label: 'Dunkler'")
rep("roundRect(30, 384, PW - 60, 72, 14)", "roundRect(30, 384 + EX, PW - 60, 72, 14)")
rep("px.fillText('Distanz von Zuhause (Sonne)', 50, 430);", "px.fillText('Distanz von Zuhause (Sonne)', 50, 430 + EX);")
rep("px.fillText(lastHome || '–', PW - 50, 432);", "px.fillText(lastHome || '–', PW - 50, 432 + EX);")
rep("px.save(); px.translate(0, 70);", "px.save(); px.translate(0, 70 + EX);")
rep("Abzug: Stern wählen', 30, PH - 190);", "Abzug: Stern wählen', 30, PH - 190 - EX);")
open(p, 'w', encoding='utf-8').write(s); print('patched', p)
