import sys
p=sys.argv[1]; s=open(p).read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(s.count(a),a[:60]); s=s.replace(a,b)
rep("const aS = sstep(","const aS = 0 * sstep(")   # S-Stern-Bahnen entfallen
rep("const want = nav.scale > SGRA_S3 / 40 ? 'sgra3' : nav.scale > SGRA_S1 / 30 ? 'sgra' : (currentDest === 'sgra' || currentDest === 'sgra3') ? (irOn ? 'gcir' : 'gc') : currentDest;",
    "const want = nav.scale > SGRA_S2 / 30 ? 'sgra3' : (currentDest === 'sgra' || currentDest === 'sgra3') ? (irOn ? 'gcir' : 'gc') : currentDest;")
rep("  addLabel('Modell: Lichtablenkung berechnet (wie im Film Interstellar)', new THREE.Vector3(0, 16 * RG_AU * AU_PC, 0), L2, { color: '#ffb070', size: 32, center: 0.5, always: true, when: () => currentDest === 'sgra3' });\n","")
# heller Lichtpunkt
rep("  sgra = { g, h, stars, sp, hot, xray,","""  const beacon = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color: 0xfff1d6, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: false, sizeAttenuation: false })); beacon.scale.setScalar(0.05); beacon.renderOrder = 12; beacon.frustumCulled = false; world.add(beacon);
  sgra = { beacon, g, h, stars, sp, hot, xray,""")
rep("  sgra.g.visible = aS > 0.01;","""  { const bA = sstep(lg(1 / 1e5), lg(1 / 2e4), ls) * (1 - sstep(lg(SGRA_S2 / 12), lg(SGRA_S2 / 2.5), ls)); sgra.beacon.material.opacity = bA * (0.85 + 0.15 * Math.sin(performance.now() * 0.004)); sgra.beacon.visible = bA > 0.01; sgra.beacon.scale.setScalar(0.05 / nav.scale); }
  sgra.g.visible = aS > 0.01;""")
# Kepler deutlicher
rep("uW: { value: 60 / (SGRA_M * 4.9255e-6) } },   // Zeitraffer 60x","uW: { value: 300 / (SGRA_M * 4.9255e-6) } },   // Zeitraffer 300x")
rep("float stre = 0.55 + 0.45 * n2(vec2(r * 2.2, ph * 3.0 / 3.14159 * 4.0)) * (0.6 + 0.4 * n2(vec2(r * 7.0, ph * 12.0)));",
    "float stre = 0.12 + 0.95 * pow(n2(vec2(r * 1.6, ph * 2.4)), 1.3) * (0.45 + 0.55 * n2(vec2(r * 5.0, ph * 7.0)));")
rep("'Zeitraffer: 1 Minute pro Sekunde'","'Zeitraffer: 5 Minuten pro Sekunde'",2)
s=s.replace("(Zeitraffer: 1 Minute pro Sekunde)","(Zeitraffer: 5 Minuten pro Sekunde)")
rep("aH = sstep(lg(SGRA_S2 / 30), lg(SGRA_S2 / 3), ls);","aH = sstep(lg(SGRA_S2 / 70), lg(SGRA_S2 / 5), ls);")
open(p,'w').write(s)
