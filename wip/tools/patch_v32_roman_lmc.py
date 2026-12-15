# Nr. 31: Roman-Sterne im LMC-Balken (250.000 Sterne aus dem Roman-Erstbild, keine Fotofläche, keine neue Taste)
import sys,re
p=sys.argv[1]; s=open(p,encoding='utf-8').read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(a[:60],s.count(a)); s=s.replace(a,b)
# 1) Aufbau
rep("// 2MASS-Sterne ums Zentrum: Falschfarben","""// Roman-Sterne im LMC-Balken: Ort aus dem Roman-Erstbild (an Gaia ausgerichtet), Farbe aus dem Bild, Helligkeit geschätzt, Tiefe Modell (LMC-Scheibe)
function buildRMC(d) {
  const { n, cols } = d;
  const S = { N: n, kind: 'rmc', pos: new Float32Array(n * 3), col: new Float32Array(n * 3), absM: new Float32Array(n), unc: new Float32Array(n), dist: cols.d, gm: cols.gm };
  for (let i = 0; i < n; i++) {
    S.pos[i * 3] = cols.x[i]; S.pos[i * 3 + 1] = cols.y[i]; S.pos[i * 3 + 2] = cols.z[i];
    S.absM[i] = (10 + cols.gm[i] / 10) - 5 * Math.log10(cols.d[i]) + 5;
    const r = cols.r[i] / 255, g = cols.g[i] / 255, b = cols.b[i] / 255; S.col[i * 3] = 0.12 + 0.88 * r; S.col[i * 3 + 1] = 0.12 + 0.88 * g; S.col[i * 3 + 2] = 0.12 + 0.88 * b;
  }
  return S;
}
// 2MASS-Sterne ums Zentrum: Falschfarben""")
rep("near, far, mc, ir, mcPts, mcMat,","near, far, mc, rmc, rmcPts, rmcMat, ir, mcPts, mcMat,")
rep("[mcPts, mcMat] = mk(mc);","[mcPts, mcMat] = mk(mc); if (rmc) [rmcPts, rmcMat] = mk(rmc);")
rep("mc = buildMC(d.mc);","mc = buildMC(d.mc); rmc = d.rmc ? buildRMC(d.rmc) : null;")
rep("Object.assign(SETS, { near, far, mc });","Object.assign(SETS, { near, far, mc }); if (rmc) SETS.rmc = rmc;")
# 2) Darstellung: wie die Gaia-Sterne der Wolken, nur aus der Nähe
rep("mcMat.uniforms.uAlpha.value = sstep(lg(1 / 6e5), lg(1 / 1.5e5), ls);","""mcMat.uniforms.uAlpha.value = sstep(lg(1 / 6e5), lg(1 / 1.5e5), ls);
    if (rmcMat) { for (const k of ['uCam', 'uPix']) { const v = mcMat.uniforms[k].value; if (v.copy) rmcMat.uniforms[k].value.copy(v); else rmcMat.uniforms[k].value = v; }
      const rNear = sstep(lg(1 / 4000), lg(1 / 1200), ls); rmcMat.uniforms.uMinAlpha.value = 0.025 * rNear; rmcMat.uniforms.uBoost.value = mcMat.uniforms.uBoost.value + RMC_BOOST - 3 * (1 - rNear); rmcMat.uniforms.uAlpha.value = mcMat.uniforms.uAlpha.value * rNear; rmcPts.visible = rmcMat.uniforms.uAlpha.value > 0.01; }""")
rep("const SETS = {};","const SETS = {}; const RMC_BOOST = -1;")
# 3) Antippen
rep("if (mcMat.uniforms.uAlpha.value > 0.2 && nav.scale < 1 / 3000) res.push(['mc', ...pickIn(mc, o, d, maxAng)]);","""if (mcMat.uniforms.uAlpha.value > 0.2 && nav.scale < 1 / 3000) res.push(['mc', ...pickIn(mc, o, d, maxAng)]);
  if (rmcMat && rmcMat.uniforms.uAlpha.value > 0.2) res.push(['rmc', ...pickIn(rmc, o, d, maxAng)]);""")
rep("  if (sel.set === 'mc') {","""  if (sel.set === 'rmc') {
    f.push(['Wolke', 'Große (LMC), Balken'], ['Entfernung', '≈ ' + fmtInt(Math.round(dly / 1000) * 1000) + ' Lj (Modell)'], ['Helligkeit', 'G ≈ ' + fmt(10 + S.gm[i] / 10, 1) + ' (geschätzt)'], ['Aufnahme', 'Roman-Weltraumteleskop, Dez. 2026']);
    return { title: 'Stern im Balken der Großen Magellanschen Wolke', id: 'Roman-Aufnahme', facts: f,
      note: 'Diesen Stern hat das Roman-Weltraumteleskop erstmals scharf abgebildet; für Gaia ist er zu schwach. Ort und Farbe stammen aus dem Bild (Infrarot), die Tiefe ist Modell. Bild: NASA, STScI, Caltech/IPAC.' };
  }
  if (sel.set === 'mc') {""")
# 4) Ziel-Text und Quelle
rep("Cepheiden: Gaia DR3 vari_cepheid, Perioden-Leuchtkraft-Beziehung an der LMC geeicht.', data: 'beides' },","Cepheiden: Gaia DR3 vari_cepheid, Perioden-Leuchtkraft-Beziehung an der LMC geeicht. Balken der LMC: 250.000 Sterne aus dem ersten Bild des Roman-Weltraumteleskops (NASA, STScI, Caltech/IPAC, Dez. 2026), an Gaia ausgerichtet; Tiefe Modell.', data: 'beides' },")
rep("die SMC ein Gebilde, das sich in Blickrichtung etwa 5.000 Parsec weit streckt, nach der Streuung der Cepheiden.',","die SMC ein Gebilde, das sich in Blickrichtung etwa 5.000 Parsec weit streckt, nach der Streuung der Cepheiden. Im Balken der LMC kommen beim Näherfliegen 250.000 schwächere Sterne aus dem ersten Bild des Roman-Weltraumteleskops dazu.',")
open(p,'w',encoding='utf-8').write(s); print('ok')
