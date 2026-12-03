import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:80])
    s = s.replace(old, new)

# Startziel = Sonnenumgebung, Sonne ca. 1,6 m vor dem Betrachter
rep("const nav = { scale: 1 / 9000, focus: new THREE.Vector3(), anchor: new THREE.Vector3() };",
    "const nav = { scale: 0.06, focus: SUN.clone(), anchor: new THREE.Vector3() };")
rep("camera.position.set(0, 2.6, 3.0);", "camera.position.set(0, 1.4, 4.2);")
rep("let flight = null, currentDest = 'galaxy';", "let flight = null, currentDest = 'sun';")
rep("b.setAttribute('aria-pressed', d.id === 'galaxy')", "b.setAttribute('aria-pressed', d.id === 'sun')")
rep("setStory(DESTS[0]);", "setStory(DESTS.find(d => d.id === 'sun'));")
rep("scale: 0.06, vr: [0, 0, 0]", "scale: 0.06, vr: [0, -0.15, 1.6]")

# Beschriftung + leuchtender Sonnenmarker
rep("addLabel('Sonne', SUN.clone(), [0.004, 50], { color: '#ffe08a', weight: 600, name: true });",
"""addLabel('Sonne', SUN.clone(), [0.4, 50], { color: '#ffe08a', weight: 600, name: true });
  addLabel('Unser Sonnensystem', SUN.clone().add(new THREE.Vector3(0, 6, 0)), [0.012, 2.5], { color: '#ffd27a', weight: 600, size: 54, ang: 0.05, center: 0.5, always: true });
  { // leuchtender Marker an der Position der Sonne
    const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d');
    const g = x.createRadialGradient(64, 64, 2, 64, 64, 62); g.addColorStop(0, 'rgba(255,250,225,1)'); g.addColorStop(0.18, 'rgba(255,214,120,0.95)'); g.addColorStop(0.5, 'rgba(255,170,70,0.28)'); g.addColorStop(1, 'rgba(255,150,50,0)');
    x.fillStyle = g; x.fillRect(0, 0, 128, 128);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
    const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, depthTest: false, depthWrite: false, transparent: true, blending: THREE.AdditiveBlending }));
    m.center.set(0.5, 0.5); m.renderOrder = 9; scene.add(m);
    labels.push({ s: m, pc: SUN.clone(), range: [0.012, 2.5], aspect: 1, ang: 0.045, always: true });
  }""")
rep("labels.push({ s, pc, range, aspect, ang: o.ang || 0.03, name: !!o.name }); return s;",
    "labels.push({ s, pc, range, aspect, ang: o.ang || 0.03, name: !!o.name, always: !!o.always }); return s;")
rep("const on = showNames && s > L.range[0] && s < L.range[1]; L.s.visible = on;",
    "const on = (L.always || showNames) && s > L.range[0] && s < L.range[1]; L.s.visible = on;")
open(p, 'w', encoding='utf-8').write(s); print('patched', p)
