import sys
p=sys.argv[1]; s=open(p).read()
def rep(a,b):
    global s
    assert s.count(a)==1,a[:50]; s=s.replace(a,b)
rep("let dustD,","let cephD, cephPts, cephMat, dustD,")
rep("dustD = d.dust;","dustD = d.dust; cephD = d.ceph;")
rep("  // Andromeda-Galaxie (Modell)","""  if (cephD) { // Gaia-Cepheiden in den Magellanschen Wolken: Messpunkte mit eigener Entfernung
    const mb = cloudBuilder(), { n, cols } = cephD;
    for (let i = 0; i < n; i++) mb.add(cols.x[i], cols.y[i], cols.z[i], cols.cloud[i] < 1.5 ? [1.0, 0.86, 0.45] : [0.55, 0.9, 1.0], -1.8, 0.9);
    cephMat = objMat.clone(); cephPts = new THREE.Points(mb.geo(), cephMat); cephPts.frustumCulled = false; helio.add(cephPts);
  }
  // Andromeda-Galaxie (Modell)""")
rep("    maserMat.uniforms.uAlpha.value = (1 - sstep","    if (cephMat) { cephMat.uniforms.uAlpha.value = sstep(lg(1 / 1.5e6), lg(1 / 4e5), ls) * (1 - sstep(lg(1 / 20000), lg(1 / 2000), ls)); cephPts.visible = cephMat.uniforms.uAlpha.value > 0.005; }\n    maserMat.uniforms.uAlpha.value = (1 - sstep")
rep("Jeder Punkt ist ein echter, von Gaia gemessener Stern: Ort am Himmel, Helligkeit, Farbe und Eigenbewegung. Die Entfernung einzelner Sterne kann Gaia hier nicht mehr messen, deshalb stehen alle im gemessenen Mittelabstand ihrer Wolke.'",
 "Jeder Punkt ist ein echter, von Gaia gemessener Stern: Ort am Himmel, Helligkeit, Farbe. Die Tiefe ist gemischt: Die 8.334 helleren Punkte (gelb: LMC, blau: SMC) sind Cepheiden mit gemessener Entfernung. Bei den übrigen Sternen ist die Tiefe Modell: Die LMC ist eine um 26° geneigte Scheibe mit Dicke, die SMC ein Gebilde, das sich in Blickrichtung etwa 5.000 Parsec weit streckt, nach der Streuung der Cepheiden.'")
rep("Neigung der LMC: van der Marel & Kallivayalil 2014.'","Neigung der LMC: van der Marel & Kallivayalil 2014. Cepheiden: Gaia DR3 vari_cepheid, Perioden-Leuchtkraft-Beziehung an der LMC geeicht.'")
open(p,'w').write(s)
