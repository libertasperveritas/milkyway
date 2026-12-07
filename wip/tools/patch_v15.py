# v15 (Vorschau), Stufe 1a: Spiralarme aus gemessenen Masern (Reid 2019, BeSSeL) statt Modellspirale mit festem Winkel; Maser als Messpunkte.
import sys, json, os
f = sys.argv[1]; s = open(f, encoding='utf-8').read()
HERE = os.path.dirname(os.path.abspath(__file__))
ARMS = json.load(open(os.path.join(HERE, 'arms.json'), encoding='utf-8'))
MAS = json.load(open(os.path.join(HERE, 'masers.json'), encoding='utf-8'))
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:90])
    s = s.replace(old, new)

i0 = s.index("  const tanPsi = Math.tan(12 * Math.PI / 180);\n  const arms = [")
i1 = s.index("  // Scheibe\n", i0)
armsJs = json.dumps([{k: (round(v, 5) if isinstance(v, float) else v) for k, v in a.items() if k in ('name', 'a', 'b', 'b0', 'b1', 'n', 'psi', 'color')} for a in ARMS], ensure_ascii=False)
new = """  // Spiralarme: logarithmische Spiralen ln R = a + b·β, angepasst an die gemessenen Maser (Reid et al. 2019). Außerhalb des gemessenen Winkelbereichs werden sie blasser als Modell fortgesetzt.
  const young = [0.72, 0.82, 1.0], white = [0.95, 0.93, 0.9], pink = [1.0, 0.45, 0.62], warm = [1.0, 0.82, 0.6], gold = [1.0, 0.72, 0.42];
  const arms = ARMFIT.map(a => { const bm = (a.b0 + a.b1) / 2 * Math.PI / 180, R = Math.exp(a.a + a.b * bm), ph = Math.PI - bm; return Object.assign({ w: /Orion|Norma|Äuß/.test(a.name) ? 0.55 : 1.0 }, a, { label: gal3(R * 1000 * Math.cos(ph), R * 1000 * Math.sin(ph), 0) }); });
  const sampleR = (a, b, h) => { for (;;) { const R = a + rng() * (b - a); if (rng() < Math.exp(-(R - a) / h)) return R; } };
  for (const arm of arms) {
    const cnt = Math.round(26000 * arm.w), ext = 400, lo = arm.b0 - ext, hi = arm.b1 + ext;
    for (let k = 0, got = 0; got < cnt && k < cnt * 120; k++) {
      const beta = lo + rng() * (hi - lo), R = Math.exp(arm.a + arm.b * beta * Math.PI / 180);
      if (R < 2.6 || R > 17) continue;
      const out = beta < arm.b0 ? arm.b0 - beta : beta > arm.b1 ? beta - arm.b1 : 0;
      if (rng() > Math.exp(-(R - 3.4) / 4.2) * (out === 0 ? 1 : 0.16 + 0.3 * Math.exp(-out / 45))) continue;
      got++;
      const wdt = 0.26 + 0.03 * R, phi = Math.PI - beta * Math.PI / 180;
      const rr = (R + gauss() * wdt) * 1000, pp = phi + gauss() * 0.012;
      const zz = gauss() * (70 + 12 * R);
      const r = rng(); const c = r < 0.05 ? pink : r < 0.55 ? young : white;
      add(rr * Math.cos(pp), rr * Math.sin(pp), zz, c, r < 0.05 ? 2.6 : 1.7);
    }
  }
"""
s = s[:i0] + new + s[i1:]
rep("function buildModel() {\n", "const ARMFIT = " + armsJs + ";\nconst MASERS = " + json.dumps(MAS, ensure_ascii=False, separators=(',', ':')) + ";\nfunction buildModel() {\n")
# Beschriftungen: Armfarben, Orion-Arm-Etikett an der gefitteten Lage
rep("  for (const a of model.arms) addLabel(a.name, new THREE.Vector3(...a.label), G, { color: '#b9cdf5', minor: !/Perseus|Scutum/.test(a.name) });",
    "  const hex = (c) => '#' + c.map(v => Math.round(255 * (0.35 + 0.65 * v)).toString(16).padStart(2, '0')).join('');\n  for (const a of model.arms) if (!/Orion/.test(a.name)) addLabel(a.name, new THREE.Vector3(...a.label), G, { color: hex(a.color), minor: !/Perseus|Scutum/.test(a.name) });")
rep("  { const R = 8.4, phi = Math.PI + Math.log(R / 8.25) / Math.tan(11 * Math.PI / 180) - 0.06; addLabel('Orion-Arm', new THREE.Vector3(...gal3(R * 1000 * Math.cos(phi), R * 1000 * Math.sin(phi), 0)), [1 / 6000, 1 / 600], { color: '#b9cdf5' }); }",
    "  { const a = model.arms.find(x => /Orion/.test(x.name)), be = 14 * Math.PI / 180, R = Math.exp(a.a + a.b * be), phi = Math.PI - be; addLabel('Orion-Arm', new THREE.Vector3(...gal3(R * 1000 * Math.cos(phi), R * 1000 * Math.sin(phi), 0)), [1 / 6000, 1 / 600], { color: hex(a.color) }); }")
# Maser als Messpunkte
rep("  buildLG();\n", """  buildLG();
  { // Maser (Reid et al. 2019): gemessene Orte junger Sterne, Farbe = zugeordneter Arm
    const mb = cloudBuilder();
    for (const [x, y, z, fam] of MASERS) mb.add(x, y, z, fam >= 0 ? ARMFIT[fam].color : [0.8, 0.8, 0.8], -2.4, 1);
    maserMat = objMat.clone(); maserPts = new THREE.Points(mb.geo(), maserMat); maserPts.frustumCulled = false; helio.add(maserPts);
  }
""")
rep("let lgD, lgPts, lgMat,", "let maserPts, maserMat, lgD, lgPts, lgMat,")
rep("lgMat.uniforms.uH.value = Hpx;", "lgMat.uniforms.uH.value = Hpx; maserMat.uniforms.uH.value = Hpx;\n    maserMat.uniforms.uAlpha.value = (1 - sstep(lg(1 / 2500), lg(1 / 800), ls)) * sstep(lg(1 / 1e6), lg(1 / 3e5), ls); maserPts.visible = maserMat.uniforms.uAlpha.value > 0.005;")
# Texte
rep("Die Sonne liegt etwa 26.700 Lichtjahre vom Zentrum entfernt. Der gelbe Kreis zeigt, wie weit die Gaia-Sterne in diesem Raum reichen.', src: 'Galaxie: vereinfachtes Modell nach Reid et al. 2019. Gelber Bereich und Magellansche Wolken: echte Gaia-Messungen.'",
    "Die Sonne liegt etwa 26.700 Lichtjahre vom Zentrum entfernt. Die bunten Punkte sind gemessene Orte von 199 jungen Sternen (Maser), ihre Farbe zeigt den Spiralarm. Die hellen Arme sind an diese Punkte angepasst, die blasseren Fortsetzungen sind Modell. Der gelbe Kreis zeigt, wie weit die Gaia-Sterne in diesem Raum reichen.', src: 'Maser: Reid et al. 2019 (BeSSeL, VLBI-Parallaxen). Spiralarme: logarithmische Spiralen an die Maser angepasst, außerhalb der Messpunkte blasser fortgesetzt (Modell). Balken, Scheibe: Modell. Gelber Bereich und Magellansche Wolken: echte Gaia-Messungen.'")
rep("'Modell: Spiralarme, Balken, Zentrums-Leuchten, Andromeda, Nebel · (*) Hipparcos'", "'Messdaten: Maser, Gaia, 2MASS · Modell: Arme (angepasst), Balken, Zentrums-Leuchten, Nebel · (*) Hipparcos'")
open(f, 'w', encoding='utf-8').write(s)
