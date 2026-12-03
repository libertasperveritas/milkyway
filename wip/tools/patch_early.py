import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:80])
    s = s.replace(old, new)

# beginXR: Hinweis in VR, solange die Sterne noch laden
rep("""  camera.position.set(0, 0, 0);
  setTimeout(() => { const d = DESTS.find(x => x.id === currentDest); nav.anchor.copy(vrAnchor(d.vr)); applyNav(); }, 300);""",
"""  camera.position.set(0, 0, 0);
  if (!near) showVrLoading();
  setTimeout(() => { const d = DESTS.find(x => x.id === currentDest); nav.anchor.copy(vrAnchor(d.vr)); applyNav(); }, 300);""")

# autoVR: nur noch Angebot + Schaltfläche (der direkte Start passiert früh)
a = s.index("// Automatischer Start:")
b = s.index("const ctrl = [], grips = [];")
s = s[:a] + """// Hinweis, solange die Sterne in VR noch laden
let vrLoadSprite = null;
function showVrLoading() {
  const { tex, aspect } = labelTexture('Sterne werden geladen …', { size: 56, color: '#ffc46b', weight: 600 });
  vrLoadSprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, depthTest: false, transparent: true }));
  vrLoadSprite.scale.set(0.5 * aspect, 0.5, 1); vrLoadSprite.position.set(0, 1.5, -2); scene.add(vrLoadSprite);
}
function hideVrLoading() { if (vrLoadSprite) { scene.remove(vrLoadSprite); vrLoadSprite = null; } }
// Früher Start: Die Quest-App wartet im Ladebildschirm auf eine VR-Sitzung. Deshalb wird sie sofort beim Seitenstart verlangt,
// noch bevor die Sterne geladen sind. Im normalen Browser lehnt dieser Aufruf ohne Berührung ab, das ist unschädlich.
let earlyTried = false;
function earlyVR() {
  if (earlyTried || !('xr' in navigator)) return false; earlyTried = true;
  try { navigator.xr.requestSession('immersive-vr', XR_INIT).then(beginXR).catch(() => {}); } catch (e) {}
  return true;
}
// Nach dem Laden: VR anbieten und große Schaltfläche zeigen, falls noch keine Sitzung läuft
function autoVR(ok) {
  if (!ok || xrSession) return;
  $('vrstart').hidden = false;
  try { if (navigator.xr.offerSession) navigator.xr.offerSession('immersive-vr', XR_INIT).then(beginXR).catch(() => {}); } catch (e) {}
}

""" + s[b:]

rep("const vrReady = checkVR();\n", "earlyVR();\nconst vrReady = checkVR();\n")
rep("initScene(); $('loading').hidden = true; return vrReady; })", "initScene(); hideVrLoading(); $('loading').hidden = true; return vrReady; })")
open(p, 'w', encoding='utf-8').write(s); print('patched', p)
