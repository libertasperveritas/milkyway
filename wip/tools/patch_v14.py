# v14 (Vorschau), Stufe 2: Lokale Gruppe bis ~3 Mio. Lichtjahre.
# 766 Galaxien aus der Local Volume Database (Messdaten: Ort, Entfernung, Helligkeit, Halblichtradius), M31/M33 nach McConnachie 2012,
# M33 als Modellscheibe. Neues Ziel „Lokale Gruppe“, Zoom bis 6 Mpc pro Meter.
import sys, json, os
f = sys.argv[1]; s = open(f, encoding='utf-8').read()
HERE = os.path.dirname(os.path.abspath(__file__))
LAB = json.load(open(os.path.join(HERE, 'lg_labels.json'), encoding='utf-8'))
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:90])
    s = s.replace(old, new)

rep("let near, far, mc, ir,", "let lgD, lgPts, lgMat, m33Pts, m33Mat, near, far, mc, ir,")
rep("ir = buildIR(d.ir); Object.assign(SETS", "ir = buildIR(d.ir); lgD = d.lg; Object.assign(SETS")
rep("nav.scale = Math.min(4e6, Math.max(1 / 600000, nav.scale * k));", "nav.scale = Math.min(4e6, Math.max(MIN_SCALE, nav.scale * k));")
rep("const GCFAM = ", "const MIN_SCALE = 1 / 6e6;\nconst GCFAM = ")
rep("[1 / 600000, 1 / 6000], { color: '#cfd8ff', size: 40, ang: 0.03, center: 0.5 });", "[1 / 6e6, 1 / 6000], { color: '#cfd8ff', size: 40, ang: 0.03, center: 0.5 });")

# Ziel
rep("    { id: 'tour', label: 'Sternenflug',", """    { id: 'lg', label: 'Lokale Gruppe', focus: () => objPos.m31().multiplyScalar(0.5), scale: 1 / 5e5, vr: [0, -0.1, 1.5], cam: [0.4, 0.3, 0.9],
      title: 'Die Lokale Gruppe', text: 'Unsere Heimat im Universum: rund 3 Millionen Lichtjahre Durchmesser, zusammengehalten von der Schwerkraft. Zwei große Spiralgalaxien dominieren sie, die Milchstraße und Andromeda (M31), dazu kommt der Dreiecksnebel (M33). Um sie kreisen über 700 kleine Zwerggalaxien aus der Datenbank, die du hier als Lichtpunkte siehst. Blau schimmern Zwerge mit Gas, gelb die alten ohne Gas. Andromeda fliegt mit etwa 110 km/s auf uns zu. Zoom heran, dann siehst du die Galaxien selbst.', src: 'Orte, Entfernungen, Helligkeiten und Größen: Local Volume Database (Pace 2025, gesammelte Messungen aus der Fachliteratur). M31 und M33: McConnachie 2012. Das Aussehen von M31 und M33 ist ein Modell. Zwerge sind als Lichtpunkte mit ihrer gemessenen Größe gezeichnet.', data: 'beides' },
    { id: 'tour', label: 'Sternenflug',""")
rep("e('m31'), e('sgra'),", "e('m31'), e('lg'), e('sgra'),")

# Shader und Aufbau
rep("function buildObjects() {", """const lgVS = `
  attribute float mv; attribute float rpc; attribute float hi; attribute float dist;
  uniform float uH; uniform float uAlpha; uniform float uDmax;
  varying vec3 vColor; varying float vAlpha;
  void main(){
    vec4 q = modelViewMatrix * vec4(position, 1.0);
    gl_Position = projectionMatrix * q;
    float sc = length(modelViewMatrix[0].xyz);
    float px = rpc * 3.5 * sc * projectionMatrix[1][1] * uH * 0.5 / max(-q.z, 0.01);
    float br = clamp((-mv - 5.0) / 15.0, 0.0, 1.0);
    float minPx = 2.5 + 5.0 * br;
    gl_PointSize = clamp(max(px, minPx), 1.0, 160.0);
    float big = px > minPx ? clamp(minPx * 3.0 / px, 0.05, 1.0) : 1.0;
    vAlpha = uAlpha * (0.3 + 0.7 * br) * big * (1.0 - smoothstep(30.0, 140.0, px)) * (1.0 - smoothstep(0.8 * uDmax, uDmax, dist));
    vColor = hi > 0.5 ? vec3(0.72, 0.84, 1.0) : vec3(1.0, 0.86, 0.62);
  }`;
const lgFS = `
  varying vec3 vColor; varying float vAlpha;
  void main(){ float r = length(gl_PointCoord - 0.5) * 2.0; if (r > 1.0) discard; gl_FragColor = vec4(vColor, (exp(-r * r * 3.2) + 0.6 * exp(-r * r * 40.0)) * vAlpha); }`;
function buildLG() {
  const { n, cols } = lgD;
  const g = new THREE.BufferGeometry(), P = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { P[i * 3] = cols.x[i]; P[i * 3 + 1] = cols.y[i]; P[i * 3 + 2] = cols.z[i]; }
  g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('mv', new THREE.BufferAttribute(cols.mv, 1)); g.setAttribute('rpc', new THREE.BufferAttribute(cols.rpc, 1)); g.setAttribute('hi', new THREE.BufferAttribute(cols.hi, 1)); g.setAttribute('dist', new THREE.BufferAttribute(cols.d, 1));
  lgMat = new THREE.ShaderMaterial({ uniforms: { uH: { value: 800 }, uAlpha: { value: 1 }, uDmax: { value: 1.2e6 } }, vertexShader: lgVS, fragmentShader: lgFS, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
  lgPts = new THREE.Points(g, lgMat); lgPts.frustumCulled = false; helio.add(lgPts);
  const LABELS = """ + json.dumps(LAB, ensure_ascii=False) + """;
  for (const [i, name] of LABELS) {
    const big = cols.mv[i] < -14.5, d = cols.d[i];
    addLabel(name, new THREE.Vector3(cols.x[i], cols.y[i] + Math.max(cols.rpc[i] * 2.5, d * 0.012), cols.z[i]).add(SUN), [1 / 6e6, d > 1.3e6 ? 1 / 3.5e6 : big ? 1 / 40000 : 1 / 150000], { color: big ? '#cfd8ff' : '#a9b4d6', size: big ? 34 : 28, ang: big ? 0.026 : 0.02, center: 0.5, minor: !big });
  }
  // M33 (Dreiecksnebel) als Modellscheibe: Neigung 56°, Radius 8,5 kpc
  const m = cloudBuilder(); const c3 = posOf(133.61, -31.33, 809000);
  const u = c3.clone().sub(SUN).normalize(), e1 = new THREE.Vector3().crossVectors(u, new THREE.Vector3(0, 1, 0)).normalize(), e2 = new THREE.Vector3().crossVectors(u, e1).normalize();
  const inc = 56 * Math.PI / 180, nn = u.clone().multiplyScalar(Math.cos(inc)).addScaledVector(e2, Math.sin(inc)).normalize(), w = new THREE.Vector3().crossVectors(nn, e1).normalize();
  const put = (a, b, h, col, size, al) => m.add(c3.x + a * e1.x + b * w.x + h * nn.x, c3.y + a * e1.y + b * w.y + h * nn.y, c3.z + a * e1.z + b * w.z + h * nn.z, col, size, al);
  const tanP = Math.tan(20 * Math.PI / 180);
  for (let k = 0; k < 700; k++) { const v = [gauss() * 450, gauss() * 450, gauss() * 300]; put(v[0], v[1], v[2], [1.0, 0.86, 0.6], 170 + rng() * 120, 0.05 + rng() * 0.04); }
  for (let k = 0; k < 15000; k++) {
    let R, phi; if (rng() < 0.25) { R = 400 + rng() * 2500; phi = rng() * Math.PI * 2; } else { do { R = 600 - Math.log(1 - rng()) * 2300; } while (R > 8500); phi = (rng() < 0.5 ? 0 : Math.PI) + Math.log(R / 800) / tanP + gauss() * 0.3; }
    const young = rng() < 0.6, hii = young && rng() < 0.12;
    put(R * Math.cos(phi), R * Math.sin(phi), gauss() * 220, hii ? [1.0, 0.4, 0.6] : young ? [0.62, 0.78, 1.0] : [0.92, 0.86, 0.76], 100 + rng() * 110, 0.03 + rng() * 0.03);
  }
  m33Mat = objMat.clone(); m33Pts = new THREE.Points(m.geo(), m33Mat); m33Pts.frustumCulled = false; world.add(m33Pts);
  addLabel('Dreiecksnebel (M33) · 2,7 Mio. Lj', c3.clone().add(new THREE.Vector3(0, 11000, 0)), [1 / 6e6, 1 / 6000], { color: '#cfd8ff', size: 40, ang: 0.03, center: 0.5 });
}
function buildObjects() {""")
rep("  // Andromeda-Galaxie (Modell)\n", "  buildLG();\n  // Andromeda-Galaxie (Modell)\n")
# Frame
rep("    objMat.uniforms.uH.value = Hpx; m31Mat.uniforms.uH.value = Hpx; gcMat.uniforms.uH.value = Hpx;", """    objMat.uniforms.uH.value = Hpx; m31Mat.uniforms.uH.value = Hpx; gcMat.uniforms.uH.value = Hpx; lgMat.uniforms.uH.value = Hpx; m33Mat.uniforms.uH.value = Hpx;
    modelMat.uniforms.uAlpha.value *= sstep(lg(1 / 2e5), lg(1 / 3e4), ls); mcMat.uniforms.uAlpha.value = sstep(lg(1 / 6e5), lg(1 / 1.5e5), ls);
    lgMat.uniforms.uDmax.value = 1.2e6 * (1 + 12 * sstep(lg(1 / 2.5e6), lg(1 / 6e6), ls)); lgMat.uniforms.uAlpha.value = (1 - sstep(lg(1 / 30000), lg(1 / 3000), ls)) * (1 - sstep(lg(1 / 3e6), lg(1 / 2.5e7), ls)); lgPts.visible = lgMat.uniforms.uAlpha.value > 0.005;
    m33Mat.uniforms.uAlpha.value = (1 - sstep(lg(1 / 30000), lg(1 / 5000), ls)) * sstep(lg(1 / 1.2e6), lg(1 / 3e5), ls); m33Pts.visible = m33Mat.uniforms.uAlpha.value > 0.005;""")
rep("m31Mat.uniforms.uAlpha.value = 1 - sstep(lg(1 / 30000), lg(1 / 5000), ls);", "m31Mat.uniforms.uAlpha.value = (1 - sstep(lg(1 / 30000), lg(1 / 5000), ls)) * sstep(lg(1 / 1.2e6), lg(1 / 3e5), ls);")
open(f, 'w', encoding='utf-8').write(s)
