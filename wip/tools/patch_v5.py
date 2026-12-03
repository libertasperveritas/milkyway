import sys
p=sys.argv[1]; s=open(p,encoding='utf-8').read()
def rep(o,n):
    global s
    assert s.count(o)==1,(s.count(o),o[:80]); s=s.replace(o,n)
# Ringbeschriftungen: alle wieder da, ab 1000 Lj als "kleinere" Namen
rep("    if (ly <= 200) addLabel(fmtInt(ly) + ' Lichtjahre', SUN.clone().add(new THREE.Vector3(r, 0, 0)), [1.6 / r * 0.25, 1.6 / r * 6], { color: '#6f7fae', size: 34, ang: 0.022 });",
    "    addLabel(fmtInt(ly) + ' Lichtjahre', SUN.clone().add(new THREE.Vector3(r, 0, 0)), [1.6 / r * 0.25, 1.6 / r * 6], { color: '#6f7fae', size: 34, ang: 0.022, minor: ly >= 1000 });")
rep("for (const a of model.arms) if (/Perseus|Scutum/.test(a.name)) addLabel(a.name, new THREE.Vector3(...a.label), G, { color: '#b9cdf5' });",
    "for (const a of model.arms) addLabel(a.name, new THREE.Vector3(...a.label), G, { color: '#b9cdf5', minor: !/Perseus|Scutum/.test(a.name) });")
rep("  addLabel('Sonne', SUN.clone(), [1 / 30000, 1 / 600], { color: '#ffe08a', weight: 600 });",
"""  addLabel('Gaia-Daten 2: bis ≈ 9.800 Lj · 150.000 Sterne', SUN.clone().add(new THREE.Vector3(0, 0, -3000)), [1 / 8000, 1 / 900], { color: '#ffc46b', size: 36 });
  { const r = 218 / LY, vv = []; for (let k = 0; k <= 128; k++) { const a = k / 128 * Math.PI * 2; vv.push(Math.cos(a) * r, 0, Math.sin(a) * r); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(vv, 3));
    nearRing = new THREE.Line(g, new THREE.LineBasicMaterial({ color: 0xffc46b, transparent: true, opacity: 0.55 })); helio.add(nearRing);
    addLabel('Gaia-Daten 1: Sterne bis 218 Lj · 108.655', SUN.clone().add(new THREE.Vector3(0, 0, -r)), [1 / 3000, 0.45], { color: '#ffc46b', size: 36 }); }
  addLabel('Sonne', SUN.clone(), [1 / 30000, 1 / 600], { color: '#ffe08a', weight: 600 });""")
rep("gcPts, gcMat;","gcPts, gcMat, nearRing;")
rep("    gaiaRing.material.opacity = 0.55 * (1 - sstep(lg(1 / 1200), lg(1 / 400), ls));",
    "    gaiaRing.material.opacity = 0.55 * (1 - sstep(lg(1 / 1200), lg(1 / 400), ls));\n    nearRing.material.opacity = 0.55 * sstep(lg(1 / 20000), lg(1 / 3000), ls) * (1 - sstep(lg(0.3), lg(1.5), ls));")
rep("[1 / 6000, 1 / 700], { color: '#ffe0a0', size: 40","[1 / 20000, 1 / 700], { color: '#ffe0a0', size: 40")
rep("[1 / 600000, 1 / 15000], { color: '#cfd8ff'","[1 / 600000, 1 / 6000], { color: '#cfd8ff'")
# Namen in drei Stufen
rep("let showNames = true, selected = null;","let showNames = true, namesLevel = 1, selected = null;\nconst NAMES_TXT = ['Namen: Aus', 'Namen: Wichtige', 'Namen: Alle'];")
rep("labels.push({ s, pc, range, aspect, ang: o.ang || 0.03, name: !!o.name, always: !!o.always });","labels.push({ s, pc, range, aspect, ang: o.ang || 0.03, name: !!o.name, always: !!o.always, minor: !!o.minor });")
rep("const on = (L.always || showNames) && s > L.range[0]","const on = (L.always || (namesLevel > 0 && (namesLevel === 2 || !L.minor))) && s > L.range[0]")
rep("function toggleNames() { showNames = !showNames; $('names').setAttribute('aria-pressed', showNames); panelDirty = true; }",
    "function toggleNames() { namesLevel = (namesLevel + 1) % 3; showNames = namesLevel > 0; $('names').setAttribute('aria-pressed', showNames); $('names').textContent = NAMES_TXT[namesLevel]; panelDirty = true; }\n$('names').textContent = NAMES_TXT[namesLevel];")
rep("label: 'Namen', act: toggleNames, on: () => showNames }","get label() { return NAMES_TXT[namesLevel]; }, act: toggleNames, on: () => showNames }")
open(p,'w',encoding='utf-8').write(s)
