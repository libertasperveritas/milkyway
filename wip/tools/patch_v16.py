# v16 (Vorschau), Stufe 3: nahe Galaxien aus dem 2MASS Redshift Survey (43.445 Galaxien) bis über 400 Mio. Lichtjahre, mit Entfernungsringen und Haufen-Namen.
import sys
f = sys.argv[1]; s = open(f, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:90])
    s = s.replace(old, new)

rep("const MIN_SCALE = 1 / 6e6;", "const MIN_SCALE = 1 / 6e8;")
rep("let maserPts,", "let gxD, ngPts, ngMat, maserPts,")
rep("lgD = d.lg;", "lgD = d.lg; gxD = d.gx;")
rep("  buildLG();\n", "  buildLG(); buildNG();\n")
rep("function buildLG() {", """const NG_LABELS = [['Virgo-Haufen', 283.78, 74.46, 16.5], ['Fornax-Haufen', 236.7, -53.6, 19.3], ['Centaurus-Haufen', 302.4, 21.6, 45], ['Hydra-Haufen', 269.6, 26.5, 51],
  ['Großer Attraktor (Norma-Haufen) · Zentrum von Laniakea', 325.3, -7.2, 70], ['Perseus-Haufen', 150.6, -13.3, 77], ['Coma-Haufen', 58.1, 88.0, 100], ['Hercules-Haufen', 29.0, 44.5, 160], ['Shapley-Superhaufen', 312.6, 30.6, 200]];
const ngVS = `
  attribute float mk; attribute float rpc; attribute float tt;
  uniform float uH; uniform float uAlpha;
  varying vec3 vColor; varying float vAlpha;
  void main(){
    vec4 q = modelViewMatrix * vec4(position, 1.0);
    gl_Position = projectionMatrix * q;
    float sc = length(modelViewMatrix[0].xyz);
    float px = rpc * 2.0 * sc * projectionMatrix[1][1] * uH * 0.5 / max(-q.z, 0.01);
    float br = clamp((-mk - 21.0) / 5.0, 0.0, 1.0);
    gl_PointSize = clamp(max(px, 1.5 + 1.5 * br), 1.0, 40.0);
    vAlpha = uAlpha * (0.14 + 0.4 * br) * (px > 3.0 ? clamp(3.0 / px, 0.1, 1.0) : 1.0);
    vColor = tt >= 90.0 ? vec3(1.0, 0.9, 0.78) : (tt <= 0.5 ? vec3(1.0, 0.8, 0.58) : vec3(0.7, 0.83, 1.0));
  }`;
function buildNG() {
  const { n, cols } = gxD;
  const g = new THREE.BufferGeometry(), P = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { P[i * 3] = cols.x[i]; P[i * 3 + 1] = cols.y[i]; P[i * 3 + 2] = cols.z[i]; }
  g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('mk', new THREE.BufferAttribute(cols.mk, 1)); g.setAttribute('rpc', new THREE.BufferAttribute(cols.rpc, 1)); g.setAttribute('tt', new THREE.BufferAttribute(cols.t, 1));
  ngMat = new THREE.ShaderMaterial({ uniforms: { uH: { value: 800 }, uAlpha: { value: 0 } }, vertexShader: ngVS, fragmentShader: lgFS, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
  ngPts = new THREE.Points(g, ngMat); ngPts.frustumCulled = false; helio.add(ngPts);
  // Entfernungsringe um die Sonne: 100, 200, 400 Mio. Lj
  const NR = [1e8, 2e8, 4e8], RNG = [1 / 6e8, 1 / 2e6];
  for (const ly of NR) {
    const R = ly / 3.26156, pts = []; for (let i = 0; i <= 160; i++) { const a = i / 160 * Math.PI * 2; pts.push(new THREE.Vector3(Math.cos(a) * R, 0, Math.sin(a) * R)); }
    const line = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({ color: 0x31406a, transparent: true, opacity: 0.45 })); line.userData.range = RNG; helio.add(line);
    addLabel(fmtInt(ly / 1e6) + ' Mio. Lj', new THREE.Vector3(R, 0, 0).add(SUN), RNG, { color: '#7f8fbf', size: 30, ang: 0.02, center: 0.5, always: true });
  }
  for (const [name, l, b, dm] of NG_LABELS) addLabel(name, posOf(l, b, dm * 1e6), [1 / 6e8, 1 / 3e6], { color: '#ffd49a', size: 32, ang: 0.022, center: 0.5, minor: dm > 100 });
}
function buildLG() {""")
rep("maserPts.visible = maserMat.uniforms.uAlpha.value > 0.005;", """maserPts.visible = maserMat.uniforms.uAlpha.value > 0.005;
    ngMat.uniforms.uH.value = Hpx; ngMat.uniforms.uAlpha.value = sstep(lg(1 / 2e6), lg(1 / 1.2e7), ls); ngPts.visible = ngMat.uniforms.uAlpha.value > 0.005;""")
rep("    { id: 'tour', label: 'Sternenflug',", """    { id: 'ng', label: 'Nahe Galaxien', focus: () => SUN.clone(), scale: 1 / 1.5e8, vr: [0, -0.1, 1.5], cam: [0.45, 0.35, 1.25],
      title: 'Die Galaxien in unserer Nachbarschaft', text: 'Jeder Punkt ist eine Galaxie, zusammen 43.000 aus dem 2MASS Redshift Survey, im Infrarot gemessen. Die Ringe zeigen 100, 200 und 400 Millionen Lichtjahre um die Sonne. Du erkennst die Haufen (Virgo, Coma, Perseus) und dazwischen Fäden und große Leerräume. Alles bis zum Großen Attraktor gehört zu unserem Superhaufen Laniakea, etwa 500 Millionen Lichtjahre breit. Entlang der Milchstraßenebene fehlt es an Galaxien, weil Staub und Sterne den Blick versperren, das ist kein Loch im Universum. Die Haufen wirken in Blickrichtung gestreckt, weil die Entfernung aus der Rotverschiebung stammt.', src: '2MASS Redshift Survey (Huchra et al. 2012). Entfernung = Rotverschiebung geteilt durch H0 = 70 km/s/Mpc, gerechnet im Ruhesystem der kosmischen Hintergrundstrahlung (Näherung). 19 nahe Galaxien mit gerundeten Literaturentfernungen. Haufen und Laniakea: Literaturwerte (Tully et al. 2014). Farbe: nach Galaxientyp im Katalog.', data: 'beides' },
    { id: 'tour', label: 'Sternenflug',""")
rep("e('lg'), e('sgra'),", "e('lg'), e('ng'), e('sgra'),")
open(f, 'w', encoding='utf-8').write(s)
