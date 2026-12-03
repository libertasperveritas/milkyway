# v6: echte Magellansche Wolken (Gaia DR3), Infrarot-Zentrum (2MASS) an der Zentrums-Taste, Messdaten/Modell-Kennzeichnung
import sys
f = sys.argv[1]; s = open(f, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, (n, old[:90])
    s = s.replace(old, new)

rep("<p>258.655 Gaia-DR3-Sterne im Modell der Milchstraße</p>",
    "<p>Gaia-DR3- und 2MASS-Messdaten im Modell der Milchstraße</p>")
rep('<p class="credit">Sterndaten: ESA/Gaia/DPAC (CC BY-SA 3.0 IGO) · Entfernungen: Bailer-Jones et al. 2021</p>',
    '<p class="credit">Sterndaten: ESA/Gaia/DPAC (CC BY-SA 3.0 IGO) · Entfernungen: Bailer-Jones et al. 2021 · Infrarot: 2MASS (UMass/IPAC-Caltech, NASA/NSF)</p>')
# Kennzeichnung in der Story (Desktop)
rep('<div class="story" id="story"><strong id="sTitle"></strong>',
    '<div class="story" id="story"><span class="tag" id="sTag"></span><strong id="sTitle"></strong>')
rep(".story .src {", ".story .tag { display: inline-block; font: 600 0.66rem var(--font-ui); letter-spacing: 0.06em; padding: 2px 7px; border-radius: 4px; margin-bottom: 6px; }\n.story .tag.mess { background: rgba(120, 230, 160, 0.16); color: #8ee6aa; }\n.story .tag.modell { background: rgba(156, 175, 220, 0.16); color: #b6c3e6; }\n.story .tag.beides { background: rgba(255, 196, 107, 0.16); color: #ffc46b; }\n.story .src {")

# Ziele: Kennzeichnung je Ziel, neue Texte
rep("Der gelbe Kreis zeigt, wie weit die Gaia-Sterne in diesem Raum reichen.', src: 'Galaxie: vereinfachtes Modell nach Reid et al. 2019. Gelber Bereich: echte Gaia-Messungen.' },",
    "Der gelbe Kreis zeigt, wie weit die Gaia-Sterne in diesem Raum reichen.', src: 'Galaxie: vereinfachtes Modell nach Reid et al. 2019. Gelber Bereich und Magellansche Wolken: echte Gaia-Messungen.', data: 'beides' },")
rep("alle von Gaia vermessen. Die Scheibe ist flach: nach oben und unten reicht sie nur wenige tausend Lichtjahre. Dunkle Lücken sind Staubwolken, die das Licht dahinter verschlucken.', src: 'Gaia DR3, Entfernungen nach Bailer-Jones et al. 2021.' },",
    "alle von Gaia vermessen. Die Scheibe ist flach: nach oben und unten reicht sie nur wenige tausend Lichtjahre. Dunkle Lücken sind Staubwolken, die das Licht dahinter verschlucken.', src: 'Gaia DR3, Entfernungen nach Bailer-Jones et al. 2021. Spiralarme im Hintergrund: Modell.', data: 'beides' },")
rep("Der nächste ist Proxima Centauri in 4,2 Lichtjahren.', src: 'Gaia DR3. Sehr helle Sterne (Sirius, Wega …) aus dem Hipparcos-Katalog ergänzt.' },",
    "Der nächste ist Proxima Centauri in 4,2 Lichtjahren.', src: 'Gaia DR3. Sehr helle Sterne (Sirius, Wega …) aus dem Hipparcos-Katalog ergänzt.', data: 'mess' },")
rep("Aldebaran steht am Himmel davor, ist aber nur halb so weit weg.', src: 'Gaia DR3.' },",
    "Aldebaran steht am Himmel davor, ist aber nur halb so weit weg.', src: 'Gaia DR3.', data: 'mess' },")
i0 = s.index("  { id: 'mc', label: 'Magellansche Wolken'"); i1 = s.index("\n", s.index("title: 'Die Magellanschen Wolken'"))
s = s[:i0] + """  { id: 'mc', label: 'Magellansche Wolken', focus: () => { const p = lbToScene(292.0, -39.8, 55100); return new THREE.Vector3(p[0], p[1], p[2]).add(SUN); }, scale: 1 / 12000, vr: [0, -0.1, 1.8], cam: [-1.5, 1.6, -2.0],
    title: 'Die Magellanschen Wolken', text: 'Zwei Nachbargalaxien in rund 162.000 und 204.000 Lichtjahren. Jeder Punkt ist ein echter, von Gaia gemessener Stern: Ort am Himmel, Helligkeit, Farbe und Eigenbewegung. Die Entfernung einzelner Sterne kann Gaia hier nicht mehr messen, deshalb stehen alle im gemessenen Mittelabstand ihrer Wolke.', src: 'Sterne: Gaia DR3 (Auswahl nach Eigenbewegung). Abstand: Pietrzyński et al. 2019 (LMC), Graczyk et al. 2020 (SMC). Neigung der LMC: van der Marel & Kallivayalil 2014.', data: 'mess' },""" + s[i1:]
rep("Staub verdeckt den direkten Blick im sichtbaren Licht.', src: 'Entfernung: GRAVITY-Kollaboration 2019. Form von Balken und Zentrum: vereinfachtes Modell.' },",
    "Staub verdeckt den direkten Blick im sichtbaren Licht. Drück die Taste noch einmal für den Infrarot-Blick.', src: 'Entfernung: GRAVITY-Kollaboration 2019. Form von Balken und Zentrum: vereinfachtes Modell.', data: 'modell' },\n"
    "    { id: 'gcir', label: 'Infrarot-Zentrum', hidden: true, focus: () => new THREE.Vector3(-300, 0, 0), scale: 1 / 500, vr: [0, 0, 1.3], cam: [-3.0, 0.25, 0.01],\n"
    "      title: 'Das Zentrum im Infrarot', text: 'So sieht das Teleskop 2MASS die Mitte der Milchstraße, ein Ausschnitt von rund 2.700 Lichtjahren: 160.000 echte Sterne im nahen Infrarot, das den Staub durchdringt. Rote Sterne liegen hinter viel Staub, bläuliche davor. Achtung: Die Entfernung der einzelnen Sterne ist unbekannt. Alle stehen hier auf einer Fläche in 26.700 Lichtjahren, auch die vielen Vordergrundsterne.', src: 'Sterne: 2MASS Point Source Catalog (Skrutskie et al. 2006), hellste Sterne bis Ks ≈ 9 mag im Umkreis von 2,9° um Sgr A*. Entfernung: Annahme, nicht gemessen.', data: 'mess' },")
rep("Die hellsten leuchten bläulich, mit bloßem Auge sieht man etwa sieben davon, das Siebengestirn.', src: 'Lage und Entfernung: Gaia-Ergebnisse. Verteilung der Sterne und Farben: Modell, keine einzelnen Messdaten.' },",
    "Die hellsten leuchten bläulich, mit bloßem Auge sieht man etwa sieben davon, das Siebengestirn.', src: 'Lage und Entfernung: Gaia-Ergebnisse. Verteilung der Sterne und Farben: Modell, keine einzelnen Messdaten.', data: 'modell' },")
rep("Das bloße Auge sieht ihn als verschwommenen Fleck im Schwert des Orion.', src: 'Lage und Entfernung: Literaturwerte. Gas, Farben und Sterne: künstlerisches Modell, keine Messdaten.' },",
    "Das bloße Auge sieht ihn als verschwommenen Fleck im Schwert des Orion.', src: 'Lage und Entfernung: Literaturwerte. Gas, Farben und Sterne: künstlerisches Modell, keine Messdaten.', data: 'modell' },")
rep("Gaia misst hier keine einzelnen Sterne.', src: 'Lage und Entfernung: Literaturwerte. Gestalt: Modell.' },",
    "Gaia misst hier keine einzelnen Sterne.', src: 'Lage und Entfernung: Literaturwerte. Gestalt: Modell.', data: 'modell' },")
rep("DESTS.splice(0, DESTS.length, by('galaxy'), e('gc'), by('arm'), by('sun'), by('hyades'), e('pleiades'), e('orion'), by('mc'), e('m31'));",
    "DESTS.splice(0, DESTS.length, by('galaxy'), e('gc'), by('arm'), by('sun'), by('hyades'), e('pleiades'), e('orion'), by('mc'), e('m31'), e('gcir'));")
s = s.replace("const DESTS = [", "const TAGS = { mess: 'MESSDATEN', modell: 'MODELL', beides: 'MESSDATEN + MODELL' };\nconst DESTS = [", 1)

# Daten laden: alle Sätze aus meta
rep("    for (const k of ['near', 'far']) {", "    for (const k of Object.keys(meta)) {")
rep("""  const total = meta.near.bytes + meta.far.bytes; let done = 0;""", """  const keys = Object.keys(meta); const total = keys.reduce((a, k) => a + meta[k].bytes, 0); let done = 0;""")
rep("""  const nb = await fetchBytes('near.b64.txt', (g) => prog(0)(g / f)); done = meta.near.bytes;
  const fb = await fetchBytes('far.b64.txt', (g) => prog(done)(g / f));
  $('ltext').textContent = 'Sterne werden aufbereitet …';
  return { near: columns(meta.near, b64(nb)), far: columns(meta.far, b64(fb)) };""",
"""  const out = {};
  for (const k of keys) { const base = done; const raw = await fetchBytes(k + '.b64.txt', (g) => prog(base)(g / f)); done += meta[k].bytes; out[k] = raw; }
  $('ltext').textContent = 'Sterne werden aufbereitet …';
  for (const k of keys) out[k] = columns(meta[k], b64(out[k]));
  return out;""")

# Modell-Wolken entfernen, nur Lage für Beschriftung behalten
rep("""    for (let k = 0; k < c.n; k++) { const x = c.pos.x + gauss() * c.s * 1.6, y = c.pos.y + gauss() * c.s * 0.7, z = c.pos.z + gauss() * c.s; pts.push(x, y, z); col.push(...(rng() < 0.4 ? young : warm).map(v => v * 0.35)); sz.push(1.4); }\n""", "")
rep("// Magellansche Wolken (heliozentrisch -> galaktozentrisch)", "// Magellansche Wolken: nur Lage für die Beschriftung, die Sterne kommen aus Gaia DR3")

# Neue Sternsätze
rep("// ---------- Modell-Galaxie ----------", """// Magellansche Wolken: echte Gaia-DR3-Sterne, Abstand = gemessener Mittelwert der Wolke (LMC als geneigte Scheibe)
function buildMC(d) {
  const { n, cols } = d;
  const S = { N: n, kind: 'mc', pos: new Float32Array(n * 3), col: new Float32Array(n * 3), absM: new Float32Array(n), appG: cols.g, bprp: cols.bprp, unc: new Float32Array(n),
    dist: cols.d, pmra: cols.pmra, pmdec: cols.pmdec, cloud: cols.cloud, sidHi: cols.sid_hi, sidLo: cols.sid_lo };
  for (let i = 0; i < n; i++) {
    S.pos[i * 3] = cols.x[i]; S.pos[i * 3 + 1] = cols.y[i]; S.pos[i * 3 + 2] = cols.z[i];
    S.absM[i] = cols.g[i] - 5 * Math.log10(cols.d[i]) + 5;
    S.col.set(rgbFromTeff(teffFromBpRp(isFinite(cols.bprp[i]) ? cols.bprp[i] : 0.8)), i * 3);
  }
  return S;
}
// 2MASS-Sterne ums Zentrum: Falschfarben wie im 2MASS-Bild (J blau, H grün, Ks rot); alle in 8.178 pc projiziert
function buildIR(d) {
  const { n, cols } = d;
  const S = { N: n, kind: 'ir', pos: new Float32Array(n * 3), col: new Float32Array(n * 3), ks: cols.ks, jk: cols.jk, hk: cols.hk };
  for (let i = 0; i < n; i++) {
    S.pos[i * 3] = cols.x[i]; S.pos[i * 3 + 1] = cols.y[i]; S.pos[i * 3 + 2] = cols.z[i];
    const fh = isFinite(cols.hk[i]) ? Math.pow(10, -0.4 * cols.hk[i]) : 0.3, fj = isFinite(cols.jk[i]) ? Math.pow(10, -0.4 * cols.jk[i]) : 0.05;
    const r = 1, g = Math.min(1.4, fh * 1.25), b = Math.min(1.6, fj * 1.7); const m = Math.max(r, g, b);
    S.col[i * 3] = r / m; S.col[i * 3 + 1] = g / m; S.col[i * 3 + 2] = b / m;
  }
  return S;
}

// ---------- Modell-Galaxie ----------""")

# Infrarot-Material: Größe nach gemessener Ks-Helligkeit, unabhängig vom Abstand (wie ein Bild)
rep("function labelTexture(text, o = {}) {", """const irMat = new THREE.ShaderMaterial({
  uniforms: { uPix: { value: 1 }, uAlpha: { value: 0 }, uBoost: { value: 0 } },
  vertexShader: `
    attribute vec3 color; attribute float ks; uniform float uPix; uniform float uAlpha; uniform float uBoost;
    varying vec3 vColor; varying float vAlpha;
    void main(){
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      float f = pow(10.0, -0.4 * (ks - 6.5 - uBoost * 0.5));
      gl_PointSize = clamp(2.4 * sqrt(f), 1.2, 9.0) * uPix;
      vAlpha = clamp(0.35 + f, 0.35, 1.0) * uAlpha;
      vColor = color;
    }`,
  fragmentShader: `varying vec3 vColor; varying float vAlpha;
    void main(){ float r = length(gl_PointCoord - 0.5) * 2.0; if (r > 1.0) discard; float c = exp(-r * r * 5.0); gl_FragColor = vec4(mix(vColor, vec3(1.0), c * 0.35), c * vAlpha); }`,
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending
});
let irOn = false, irFade = 0;

function labelTexture(text, o = {}) {""")

rep("let near, far, model,", "let near, far, mc, ir, mcPts, mcMat, irPts, model,")
rep("  [farPts, farMat] = mk(far); [nearPts, nearMat] = mk(near);",
    """  [farPts, farMat] = mk(far); [nearPts, nearMat] = mk(near); [mcPts, mcMat] = mk(mc);
  { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(ir.pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(ir.col, 3)); g.setAttribute('ks', new THREE.BufferAttribute(ir.ks, 1));
    irPts = new THREE.Points(g, irMat); irPts.frustumCulled = false; irPts.visible = false; helio.add(irPts); }""")

# Beschriftungen
rep("  for (const c of model.clouds) addLabel(c.name, c.pos.clone().add(new THREE.Vector3(0, c.s * 1.5, 0)), [1 / 400000, 1 / 8000], { color: '#b9cdf5' });",
    """  for (const c of model.clouds) addLabel(c.name + ' · Gaia-Sterne', c.pos.clone().add(new THREE.Vector3(0, c.s * 3.2, 0)), [1 / 400000, 1 / 4000], { color: '#8ee6aa', center: 0.5 });
  addLabel('Milchstraße: Modell', new THREE.Vector3(0, -2500, 9000), [1 / 400000, 1 / 2500], { color: '#b6c3e6', size: 34, minor: true });
  addLabel('2MASS-Infrarot · Messdaten', new THREE.Vector3(0, 540, 0), [1 / 3000, 1 / 60], { color: '#8ee6aa', weight: 600, center: 0.5, always: true, ir: true });
  addLabel('Entfernung der Einzelsterne unbekannt: alle auf 26.700 Lj gesetzt', new THREE.Vector3(0, 480, 0), [1 / 3000, 1 / 60], { color: '#ffc46b', size: 34, center: 0.5, always: true, ir: true });
  addLabel('Sgr A*', new THREE.Vector3(0, 0, 0), [1 / 3000, 1 / 60], { color: '#ffe0a0', size: 34, ang: 0.024, ir: true });""")
# Gaia-Daten 2 Label: breiter sichtbar
rep("addLabel('Gaia-Daten 2: bis ≈ 9.800 Lj · 150.000 Sterne', SUN.clone().add(new THREE.Vector3(0, 0, -3000)), [1 / 20000, 1 / 900], { color: '#ffc46b', size: 36 });",
    "addLabel('Gaia-Daten 2: bis ≈ 9.800 Lj · 150.000 Sterne', SUN.clone().add(new THREE.Vector3(0, 0, -3000)), [1 / 60000, 1 / 900], { color: '#ffc46b', size: 36, always: true });")

# Flug: Infrarot-Umschaltung an der Zentrums-Taste
rep("""function flyTo(id) {
  const d = DESTS.find(x => x.id === id); if (!d) return;""", """function pressDest(id) {
  // Zentrums-Taste: erster Druck fliegt hin, weitere Drücke schalten den Infrarot-Blick ein und aus
  if (id === 'gc' && (currentDest === 'gc' || currentDest === 'gcir')) { flyTo(currentDest === 'gc' ? 'gcir' : 'gc'); return; }
  flyTo(id);
}
function destLabel(d) {
  if (d.id !== 'gc') return d.label;
  return currentDest === 'gcir' ? 'Infrarot aus' : currentDest === 'gc' ? 'Infrarot an' : d.label;
}
function flyTo(id) {
  const d = DESTS.find(x => x.id === id); if (!d) return;
  irOn = id === 'gcir';
  const vr0 = renderer.xr.isPresenting;
  if (irOn && vr0) {
    // Blick aus Richtung Sonne: Rig um den Kopf drehen, bis man in Richtung Zentrum (+x) schaut
    const h = headWorld(new THREE.Vector3()), f = headDir(new THREE.Vector3()); f.y = 0;
    if (f.lengthSq() > 1e-6) { const ang = Math.atan2(f.z, f.x); rig.position.sub(h).applyAxisAngle(new THREE.Vector3(0, 1, 0), ang).add(h); rig.rotation.y += ang; }
    d._anchor = h.clone().add(new THREE.Vector3(d.vr[2], d.vr[1], 0));
  }""")
rep("""  flight = { t: 0, dur: 9, s0: nav.scale, s1: d.scale, f0: nav.focus.clone(), f1: d.focus(), a0: nav.anchor.clone(), a1: vr ? vrAnchor(d.vr) : new THREE.Vector3(),""",
    """  flight = { t: 0, dur: (id === 'gcir' || (id === 'gc' && currentDestPrev === 'gcir')) ? 5 : 9, s0: nav.scale, s1: d.scale, f0: nav.focus.clone(), f1: d.focus(), a0: nav.anchor.clone(), a1: vr ? (irOn ? d._anchor : vrAnchor(d.vr)) : new THREE.Vector3(),""")
rep("  currentDest = id; setStory(d);\n  for (const b of document.querySelectorAll('#dests button')) b.setAttribute('aria-pressed', b.dataset.id === id);",
    "  const currentDestPrev = currentDest; currentDest = id; setStory(d);\n  for (const b of document.querySelectorAll('#dests button')) { const on = b.dataset.id === id || (id === 'gcir' && b.dataset.id === 'gc'); b.setAttribute('aria-pressed', on); b.textContent = destLabel(DESTS.find(x => x.id === b.dataset.id)); }")
rep("function setStory(d) { $('sTitle').textContent = d.title;", "function setStory(d) { $('sTag').textContent = TAGS[d.data] || ''; $('sTag').className = 'tag ' + (d.data || ''); $('sTitle').textContent = d.title;")
rep("for (const d of DESTS) { const b = document.createElement('button'); b.textContent = d.label; b.dataset.id = d.id; b.setAttribute('aria-pressed', d.id === 'sun'); b.onclick = () => flyTo(d.id); $('dests').append(b); }",
    "for (const d of DESTS) { if (d.hidden) continue; const b = document.createElement('button'); b.textContent = d.label; b.dataset.id = d.id; b.setAttribute('aria-pressed', d.id === 'sun'); b.onclick = () => pressDest(d.id); $('dests').append(b); }")

# Auswahl: Sätze allgemein
s = s.replace("sel.set === 'near' ? near : far", "SETS[sel.set]")
rep("function sidStr(S, i) {", "const SETS = {};\nfunction sidStr(S, i) {")
rep("  if (farMat.uniforms.uAlpha.value > 0.2) res.push(['far', ...pickIn(far, o, d, maxAng)]);",
    "  if (farMat.uniforms.uAlpha.value > 0.2) res.push(['far', ...pickIn(far, o, d, maxAng)]);\n  if (mcMat.uniforms.uAlpha.value > 0.2 && nav.scale < 1 / 3000) res.push(['mc', ...pickIn(mc, o, d, maxAng)]);")
rep("  const dly = S.dist[i] * LY;\n  if (sel.set === 'far') {",
    """  const dly = S.dist[i] * LY;
  if (sel.set === 'mc') {
    const lmc = S.cloud[i] === 1;
    f.push(['Wolke', lmc ? 'Große (LMC)' : 'Kleine (SMC)'], ['Entfernung', '≈ ' + fmtInt(Math.round(dly / 1000) * 1000) + ' Lj (Mittelwert)'], ['Farbe (BP–RP)', isFinite(S.bprp[i]) ? fmt(S.bprp[i], 2) : '–'], ['Scheinbare Hell.', 'G = ' + fmt(S.appG[i], 2)], ['Absolute Hell.', '≈ ' + fmt(S.absM[i], 1)], ['Leuchtkraft', '≈ ' + fmtL(Math.pow(10, -0.4 * (S.absM[i] - 4.67))) + ' × Sonne'], ['Eigenbewegung', fmt(S.pmra[i], 2) + ' / ' + fmt(S.pmdec[i], 2) + ' mas/a']);
    return { title: 'Stern in der ' + (lmc ? 'Großen' : 'Kleinen') + ' Magellanschen Wolke', id: sidStr(S, i), facts: f,
      note: 'Ort, Helligkeit, Farbe und Eigenbewegung sind Gaia-Messungen. Die eigene Entfernung ist zu klein für Gaias Parallaxe, deshalb gilt der Abstand der Wolke. Nur sehr leuchtstarke Sterne sind so weit weg noch sichtbar.' };
  }
  if (sel.set === 'far') {""")
# Datenstart
rep("loadAll().then(d => { near = buildNear(d.near); far = buildFar(d.far); initScene();",
    "loadAll().then(d => { near = buildNear(d.near); far = buildFar(d.far); mc = buildMC(d.mc); ir = buildIR(d.ir); Object.assign(SETS, { near, far, mc }); initScene();")

# Panel: Zielknöpfe ohne verstecktes Ziel, Infrarot-Beschriftung, Kennzeichnung
rep("  ...DESTS.map((d, k) => ({ x: 30 + (k % 3) * 324, y: 84 + Math.floor(k / 3) * 96, w: 308, h: 80, label: d.label, act: () => flyTo(d.id), on: () => currentDest === d.id })),",
    "  ...DESTS.filter(d => !d.hidden).map((d, k) => ({ x: 30 + (k % 3) * 324, y: 84 + Math.floor(k / 3) * 96, w: 308, h: 80, get label() { return destLabel(d); }, act: () => pressDest(d.id), on: () => currentDest === d.id || (d.id === 'gc' && currentDest === 'gcir') })),")
s = s.replace("ROWS = Math.ceil(DESTS.length / 3)", "ROWS = Math.ceil(DESTS.filter(d => !d.hidden).length / 3)")
rep("""    px.fillStyle = '#ffc46b'; px.font = '600 36px "IBM Plex Sans Condensed", sans-serif'; px.fillText(d.title, 30, 452);""",
    """    px.fillStyle = '#ffc46b'; px.font = '600 36px "IBM Plex Sans Condensed", sans-serif'; px.fillText(d.title, 30, 452);
    if (d.data) { const t = TAGS[d.data]; px.font = '600 24px "IBM Plex Sans", sans-serif'; const w = px.measureText(t).width + 28; const c = d.data === 'mess' ? ['rgba(120,230,160,0.18)', '#8ee6aa'] : d.data === 'modell' ? ['rgba(156,175,220,0.18)', '#b6c3e6'] : ['rgba(255,196,107,0.18)', '#ffc46b'];
      px.fillStyle = c[0]; roundRect(PW - 30 - w, 420, w, 42, 10); px.fill(); px.fillStyle = c[1]; px.fillText(t, PW - 16 - w, 449); }""")
rep("  px.fillText('Daten: ESA/Gaia/DPAC (CC BY-SA 3.0 IGO) · Entfernungen: Bailer-Jones et al. 2021', 30, PH - 58);\n  px.fillText('Sehr helle Sterne (*): Hipparcos-Katalog · Galaxie und Magellansche Wolken: Modell', 30, PH - 28);",
    "  px.fillStyle = '#8ee6aa'; px.fillText('Messdaten: Gaia DR3 (Sterne bis 9.800 Lj, Magellansche Wolken) · 2MASS (Infrarot-Zentrum)', 30, PH - 58);\n  px.fillStyle = '#b6c3e6'; px.fillText('Modell: Spiralarme, Balken, Zentrums-Leuchten, Andromeda, Nebel · (*) Hipparcos', 30, PH - 28);")

rep("flyTo(DESTS[(k + 1) % DESTS.length].id); }", "const vis = DESTS.filter(x => !x.hidden); const k2 = vis.findIndex(x => x.id === (currentDest === 'gcir' ? 'gc' : currentDest)); flyTo(vis[(k2 + 1) % vis.length].id); }")
# Bildschleife
rep("    nearPts.visible = nearA > 0.01;", """    nearPts.visible = nearA > 0.01;
    // Magellan-Sterne: immer da, in großen Maßstäben verstärkt (sonst aus 160.000 Lj unsichtbar)
    mcMat.uniforms.uCam.value.copy(camLocal); mcMat.uniforms.uPix.value = pix; mcMat.uniforms.uAlpha.value = 1; mcMat.uniforms.uMinAlpha.value = 0.05 + 0.25 * (1 - sstep(lg(1 / 60000), lg(1 / 8000), ls));
    mcMat.uniforms.uBoost.value = userBoost + 2.5 + 3.0 * (1 - sstep(lg(1 / 100000), lg(1 / 8000), ls));
    irFade += ((irOn ? 1 : 0) - irFade) * Math.min(1, dt * 1.5);
    irMat.uniforms.uAlpha.value = irFade; irMat.uniforms.uPix.value = pix; irMat.uniforms.uBoost.value = userBoost; irPts.visible = irFade > 0.01;""")
rep("    modelPts.visible = modelMat.uniforms.uAlpha.value > 0.01;", "    modelMat.uniforms.uAlpha.value *= 1 - 0.85 * irFade;\n    modelPts.visible = modelMat.uniforms.uAlpha.value > 0.01;")
rep("    gcPts.visible = gcMat.uniforms.uAlpha.value > 0.005;", "    gcMat.uniforms.uAlpha.value *= 1 - irFade; gcPts.visible = gcMat.uniforms.uAlpha.value > 0.005;")
rep("      const on = (L.always || (namesLevel > 0 && (namesLevel === 2 || !L.minor))) && s > L.range[0] && s < L.range[1];",
    "      const on = (L.always || (namesLevel > 0 && (namesLevel === 2 || !L.minor))) && s > L.range[0] && s < L.range[1] && (!L.ir || irFade > 0.5);")
rep("  labels.push({ s, pc, range, aspect, ang: o.ang || 0.03, name: !!o.name, always: !!o.always, minor: !!o.minor }); return s;",
    "  const L = { s, pc, range, aspect, ang: o.ang || 0.03, name: !!o.name, always: !!o.always, minor: !!o.minor, ir: !!o.ir }; labels.push(L); return L;")
open(f, 'w', encoding='utf-8').write(s)
print('ok')
