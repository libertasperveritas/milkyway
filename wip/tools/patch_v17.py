# v17 (Vorschau), Stufe 1b: Staub aus Gaia DR3 (GSP-Phot-Extinktion), 3D bis ~5 kpc um die Sonne.
import sys
f = sys.argv[1]; s = open(f, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:90])
    s = s.replace(old, new)

rep("let gxD,", "let dustD, dustPts, dustMat, gxD,")
rep("gxD = d.gx;", "gxD = d.gx; dustD = d.dust;")
rep("  buildLG(); buildNG();\n", """  buildLG(); buildNG();
  if (dustD) { // Staub: Anstieg der Gaia-Extinktion mit der Entfernung, je Himmelszelle und 100-pc-Schale
    const { n, cols } = dustD, g = new THREE.BufferGeometry(), P = new Float32Array(n * 3), C = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { P[i * 3] = cols.x[i]; P[i * 3 + 1] = cols.y[i]; P[i * 3 + 2] = cols.z[i]; C[i * 3] = 0.66; C[i * 3 + 1] = 0.38; C[i * 3 + 2] = 0.2; }
    g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('color', new THREE.BufferAttribute(C, 3)); g.setAttribute('sizePc', new THREE.BufferAttribute(cols.s, 1)); g.setAttribute('alpha', new THREE.BufferAttribute(cols.a, 1));
    dustMat = objMat.clone(); dustPts = new THREE.Points(g, dustMat); dustPts.frustumCulled = false; dustPts.renderOrder = -1; helio.add(dustPts);
    addLabel('Staub: Gaia-Messung (Extinktion)', new THREE.Vector3(1800, 400, -1500).add(SUN), [1 / 6e5, 1 / 4000], { color: '#d9a577', size: 30, ang: 0.02, center: 0.5, minor: true });
  }
""")
rep("    ngMat.uniforms.uH.value = Hpx;", "    if (dustMat) { dustMat.uniforms.uH.value = Hpx; dustMat.uniforms.uAlpha.value = (1 - sstep(lg(1 / 1500), lg(1 / 500), ls)) * sstep(lg(1 / 6e5), lg(1 / 1.5e5), ls); dustPts.visible = dustMat.uniforms.uAlpha.value > 0.005; }\n    ngMat.uniforms.uH.value = Hpx;")
rep("Balken, Scheibe: Modell. Gelber Bereich", "Staub: Gaia DR3 (GSP-Phot-Extinktion von rund 465 Millionen Sternen, bis etwa 5.000 Parsec). Balken, Scheibe: Modell. Gelber Bereich")
rep("Der gelbe Kreis zeigt, wie weit die Gaia-Sterne in diesem Raum reichen.'", "Der braune Dunst um die Sonne ist der gemessene Staub. Der gelbe Kreis zeigt, wie weit die Gaia-Sterne in diesem Raum reichen.'")
open(f, 'w', encoding='utf-8').write(s)
