import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:80])
    s = s.replace(old, new)

# Anzeige in der 2D-Leiste
rep('<div class="group">\n    <button class="icon" id="zout"',
    '<div class="group"><span class="lbl">Distanz von Zuhause</span><span class="scale" id="homeRead">–</span></div>\n  <div class="group">\n    <button class="icon" id="zout"')

# Hilfsfunktion + Zustand
rep("let lastScaleText = '';",
    """let lastScaleText = '', lastHome = '';
function fmtLy(ly) { return (ly >= 100 ? fmtInt(ly) : ly >= 1 ? fmt(ly, 1) : fmt(ly, 2)) + ' Lj'; }""")
rep("const camLocal = helio.worldToLocal(camW.clone());",
    """const camLocal = helio.worldToLocal(camW.clone());
    const ht = fmtLy(camLocal.length() * LY);  // Standpunkt -> Sonne (Ursprung der Gaia-Koordinaten)
    if (ht !== lastHome) { lastHome = ht; $('homeRead').textContent = ht; panelDirty = true; }""")

# VR-Bedienfeld: höher, Distanzzeile und Quellenangabe
rep("const PW = 1024, PH = 860;", "const PW = 1024, PH = 990;")
rep("px.strokeStyle = 'rgba(150,170,220,0.25)'; px.beginPath(); px.moveTo(30, 400); px.lineTo(PW - 30, 400); px.stroke();",
"""px.fillStyle = 'rgba(255,196,107,0.10)'; roundRect(30, 384, PW - 60, 72, 14); px.fill();
  px.fillStyle = '#8f9ab4'; px.font = '500 26px "IBM Plex Sans", sans-serif'; px.fillText('Distanz von Zuhause (Sonne)', 50, 430);
  px.fillStyle = '#ffd27a'; px.font = '500 38px "IBM Plex Mono", monospace'; px.textAlign = 'right'; px.fillText(lastHome || '–', PW - 50, 432); px.textAlign = 'left';
  px.save(); px.translate(0, 70);
  px.strokeStyle = 'rgba(150,170,220,0.25)'; px.beginPath(); px.moveTo(30, 400); px.lineTo(PW - 30, 400); px.stroke();""")
rep("'Linker Stick: fliegen · Rechter Stick: zoomen / drehen · Abzug: Stern wählen', 30, PH - 30);",
    "'Linker Stick: fliegen · Rechter Stick: zoomen / drehen · Abzug: Stern wählen', 30, PH - 190);")
rep("  ptex.needsUpdate = true; panelDirty = false;",
"""  px.restore();
  px.strokeStyle = 'rgba(150,170,220,0.25)'; px.beginPath(); px.moveTo(30, PH - 92); px.lineTo(PW - 30, PH - 92); px.stroke();
  px.fillStyle = '#8f9ab4'; px.font = '400 21px "IBM Plex Sans", sans-serif';
  px.fillText('Daten: ESA/Gaia/DPAC (CC BY-SA 3.0 IGO) · Entfernungen: Bailer-Jones et al. 2021', 30, PH - 58);
  px.fillText('Sehr helle Sterne (*): Hipparcos-Katalog · Galaxie und Magellansche Wolken: Modell', 30, PH - 28);
  ptex.needsUpdate = true; panelDirty = false;""")
rep("function attachPanel() {", "window.__drawPanel = () => { drawPanel(); return pc.toDataURL('image/png'); };\nfunction attachPanel() {")
open(p, 'w', encoding='utf-8').write(s); print('patched', p)
