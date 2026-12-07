import sys
p=sys.argv[1]; s=open(p).read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:60]); s=s.replace(a,b)
rep("const MIN_SCALE = 1 / 4e9;","const MIN_SCALE = 1 / 8e9;")
rep("let cosD,","let sdssD, sdssPts, sdssMat, cosD,")
rep("cosD = d.cos;","cosD = d.cos; sdssD = d.sdss;")
rep("scale: 1 / 1.1e9, vr: [0, -0.1, 1.5], cam: [0.5, 0.4, 1.2],","scale: 1 / 2.6e9, vr: [0, -0.1, 1.5], cam: [0.5, 0.4, 1.2],")
# Text
i=s.index("title: 'Das kosmische Netz (Simulation)'"); j=s.index("data: 'modell' },",i)+len("data: 'modell' },")
s=s[:i]+"""title: 'Das kosmische Netz: SDSS und Simulation', text: 'Im größten Maßstab ordnet sich die Materie zu einem Netz aus Filamenten, Haufen und riesigen Leerräumen. Die grünen Punkte sind 300.000 echte Galaxien aus dem Sloan Digital Sky Survey (SDSS), gemessen bis rund 5,6 Milliarden Lichtjahre. Sie decken nur einen Teil des Himmels ab, das erkennst du an der Keilform. Die blauen Punkte außerhalb sind eine Simulation, keine Messung: Sie füllt den Rest des Himmels bis 1,6 Milliarden Lichtjahre mit einem Netz, wie es Großrechner-Simulationen zeigen. Die Entfernung der SDSS-Galaxien stammt aus der Rotverschiebung.', src: 'Grün, gemessen: SDSS DR18 (Spektren, Rotverschiebung 0,02 bis 0,45), Entfernung im flachen ΛCDM mit H0 = 70. Blau, Simulation: eigene Rechnung in Zel\\u2019dovich-Näherung mit ΛCDM-Spektrum, kein Millennium- oder TNG-Lauf.', data: 'beides' },"""+s[j:]
rep("  cosMat = objMat.clone(); cosPts =","""  if (sdssD) { const m = sdssD.n, g2 = new THREE.BufferGeometry(), P2 = new Float32Array(m * 3), C2 = new Float32Array(m * 3), S2 = new Float32Array(m), A2 = new Float32Array(m);
    for (let i = 0; i < m; i++) { P2[i * 3] = sdssD.cols.x[i]; P2[i * 3 + 1] = sdssD.cols.y[i]; P2[i * 3 + 2] = sdssD.cols.z[i]; C2[i * 3] = 0.55; C2[i * 3 + 1] = 0.95; C2[i * 3 + 2] = 0.7; S2[i] = -0.8; A2[i] = 0.07; }
    g2.setAttribute('position', new THREE.BufferAttribute(P2, 3)); g2.setAttribute('color', new THREE.BufferAttribute(C2, 3)); g2.setAttribute('sizePc', new THREE.BufferAttribute(S2, 1)); g2.setAttribute('alpha', new THREE.BufferAttribute(A2, 1));
    sdssMat = objMat.clone(); sdssPts = new THREE.Points(g2, sdssMat); sdssPts.frustumCulled = false; sdssPts.renderOrder = -2; helio.add(sdssPts);
    addLabel('Gemessen: SDSS, 300.000 Galaxien', new THREE.Vector3(0, 0, -9e8).add(SUN), [1 / 8e9, 1 / 4e8], { color: '#8ee6aa', size: 40, ang: 0.03, center: 0.5 }); }
  cosMat = objMat.clone(); cosPts =""")
rep("addLabel('Simulation: kosmisches Netz (Modell, keine Messung)'","addLabel('Blau: Simulation (Modell, keine Messung)'")
rep("if (cosMat) { cosMat.uniforms.uAlpha.value = cA; cosPts.visible = cA > 0.005; }","if (cosMat) { cosMat.uniforms.uAlpha.value = cA; cosPts.visible = cA > 0.005; } if (sdssMat) { sdssMat.uniforms.uAlpha.value = cA; sdssPts.visible = cA > 0.005; }")
rep("7.12.2026 · Nr. 8","7.12.2026 · Nr. 9")
open(p,'w').write(s)
