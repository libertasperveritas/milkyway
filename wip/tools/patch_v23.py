import sys
p=sys.argv[1]; s=open(p).read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:60]); s=s.replace(a,b)
# 1) Flüge 30 % länger
rep("flight = { t: 0, dur: id === 'sgra3' ? 5 : (id === 'gc' && (currentDestPrev === 'sgra3' || currentDestPrev === 'sgra')) ? 5 : 9,",
    "flight = { t: 0, dur: 1.3 * (id === 'sgra3' ? 5 : (id === 'gc' && (currentDestPrev === 'sgra3' || currentDestPrev === 'sgra')) ? 5 : 9),")
rep("flight = { t: 0, dur: 6, s0: nav.scale,","flight = { t: 0, dur: 7.8, s0: nav.scale,")
# 2) Kosmisches Netz
rep("const MIN_SCALE = 1 / 6e8;","const MIN_SCALE = 1 / 4e9;")
rep("let cephD,","let cosD, cosPts, cosMat, cephD,")
rep("cephD = d.ceph;","cephD = d.ceph; cosD = d.cos;")
rep("    { id: 'tour', label: 'Sternenflug',","""    { id: 'cos', label: 'Kosmisches Netz', focus: () => SUN.clone(), scale: 1 / 1.1e9, vr: [0, -0.1, 1.5], cam: [0.5, 0.4, 1.2],
      title: 'Das kosmische Netz (Simulation)', text: 'Im größten Maßstab ordnet sich die Materie zu einem Netz: lange Fäden (Filamente), dichte Knoten (Galaxienhaufen) und riesige Leerräume (Voids), die über 100 Millionen Lichtjahre messen. Diese Ebene ist eine Simulation, keine Messung: Sie zeigt eine Kugel von 3,3 Milliarden Lichtjahren Durchmesser, die Sonne sitzt in der Mitte. Das Netz entspricht in seiner Statistik dem, was Himmelsdurchmusterungen und Großrechner-Simulationen wie Millennium und IllustrisTNG finden, die Lage der einzelnen Fäden gehört aber nicht zu unserem echten Universum. Unsere echte Nachbarschaft siehst du in der Ebene davor.', src: 'Modell: eigene Rechnung in Zel\\u2019dovich-Näherung mit ΛCDM-Leistungsspektrum (BBKS), 160³ Gitter, 250.000 Punkte. Kein Lauf von Millennium oder TNG, keine Messdaten.', data: 'modell' },
    { id: 'tour', label: 'Sternenflug',""")
rep("e('ng'), e('antennae'),","e('ng'), e('cos'), e('antennae'),")
rep("function buildNG() {","""function buildCos() {
  const { n, cols } = cosD, g = new THREE.BufferGeometry(), P = new Float32Array(n * 3), C = new Float32Array(n * 3), S = new Float32Array(n), A = new Float32Array(n);
  for (let i = 0; i < n; i++) { const r = cols.rho[i]; P[i * 3] = cols.x[i]; P[i * 3 + 1] = cols.y[i]; P[i * 3 + 2] = cols.z[i];
    C[i * 3] = 0.35 + 0.65 * r; C[i * 3 + 1] = 0.5 + 0.4 * r; C[i * 3 + 2] = 1.0 - 0.25 * r; S[i] = -0.8; A[i] = 0.025 + 0.15 * r * r; }
  g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('color', new THREE.BufferAttribute(C, 3)); g.setAttribute('sizePc', new THREE.BufferAttribute(S, 1)); g.setAttribute('alpha', new THREE.BufferAttribute(A, 1));
  cosMat = objMat.clone(); cosPts = new THREE.Points(g, cosMat); cosPts.frustumCulled = false; cosPts.renderOrder = -2; helio.add(cosPts);
  addLabel('Simulation: kosmisches Netz (Modell, keine Messung)', new THREE.Vector3(0, 3.2e8, 0).add(SUN), [1 / 4e9, 1 / 4e8], { color: '#9fb4ff', size: 40, ang: 0.03, center: 0.5 });
  addLabel('Voids: Leerräume über 100 Mio. Lj', new THREE.Vector3(2.6e8, -1.2e8, 1.5e8).add(SUN), [1 / 3e9, 1 / 4e8], { color: '#8fa0d0', size: 34, ang: 0.026, center: 0.5, minor: true });
  addLabel('Filament: Galaxienfaden', new THREE.Vector3(-1.6e8, 0.8e8, -2.4e8).add(SUN), [1 / 3e9, 1 / 4e8], { color: '#8fa0d0', size: 34, ang: 0.026, center: 0.5, minor: true });
}
function buildNG() {
  if (cosD) buildCos();""")
rep("ngMat.uniforms.uAlpha.value = sstep(lg(1 / 2e6), lg(1 / 1.2e7), ls);",
    "const cA = cosMat ? sstep(lg(1 / 4e8), lg(1 / 9e8), ls) : 0; if (cosMat) { cosMat.uniforms.uAlpha.value = cA; cosPts.visible = cA > 0.005; } ngMat.uniforms.uAlpha.value = sstep(lg(1 / 2e6), lg(1 / 1.2e7), ls) * (1 - 0.7 * cA);")
open(p,'w').write(s)
