import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:70])
    s = s.replace(old, new)

# 1) checkVR liefert, ob VR geht
rep("""  const no = (msg) => { vrBtn.textContent = 'VR hier nicht verfügbar'; $('vrnote').textContent = msg; };
  if (!('xr' in navigator)) return no('Auf der Quest 3 im Meta-Browser öffnen, dann „VR starten“ tippen.');
  try { if (await navigator.xr.isSessionSupported('immersive-vr')) { vrBtn.disabled = false; vrBtn.textContent = 'VR starten'; } else no('Auf der Quest 3 im Meta-Browser öffnen, dann „VR starten“ tippen.'); }
  catch (e) { no('Diese Einbettung erlaubt kein WebXR. Seite direkt im Quest-Browser öffnen.'); }
}""", """  const no = (msg) => { vrBtn.textContent = 'VR hier nicht verfügbar'; $('vrnote').textContent = msg; return false; };
  if (!('xr' in navigator)) return no('Auf der Quest 3 im Meta-Browser öffnen, dann „VR starten“ tippen.');
  try { if (await navigator.xr.isSessionSupported('immersive-vr')) { vrBtn.disabled = false; vrBtn.textContent = 'VR starten'; return true; } return no('Auf der Quest 3 im Meta-Browser öffnen, dann „VR starten“ tippen.'); }
  catch (e) { return no('Diese Einbettung erlaubt kein WebXR. Seite direkt im Quest-Browser öffnen.'); }
}""")

# 2) Sitzung starten: gemeinsame Funktion für Knopf, Großschaltfläche und automatischen Start
a = s.index("let xrSession = null, desktopCam = null;")
b = s.index("const ctrl = [], grips = [];")
s = s[:a] + """let xrSession = null, desktopCam = null;
const XR_INIT = { optionalFeatures: ['local-floor', 'bounded-floor'] };
async function beginXR(s) {
  if (xrSession) { try { s.end(); } catch (e) {} return; }
  xrSession = s; desktopCam = camera.position.clone();
  await renderer.xr.setSession(s); vrBtn.textContent = 'VR beenden'; controls.enabled = false; $('vrstart').hidden = true;
  camera.position.set(0, 0, 0);
  setTimeout(() => { const d = DESTS.find(x => x.id === currentDest); nav.anchor.copy(vrAnchor(d.vr)); applyNav(); }, 300);
  s.addEventListener('end', () => { xrSession = null; vrBtn.textContent = 'VR starten'; $('vrstart').hidden = false; rig.position.set(0, 0, 0); rig.rotation.set(0, 0, 0); controls.enabled = true; camera.position.copy(desktopCam); nav.anchor.set(0, 0, 0); applyNav(); });
}
async function enterVR() {
  try { await beginXR(await navigator.xr.requestSession('immersive-vr', XR_INIT)); }
  catch (e) { $('vrnote').textContent = 'VR konnte nicht starten: ' + e.message; }
}
vrBtn.onclick = () => { if (xrSession) xrSession.end(); else enterVR(); };
$('vrgo').onclick = enterVR;
// Automatischer Start: Sobald die Sterne geladen sind, bietet die Seite VR an (Meta-Browser und Quest-App starten dann direkt).
// Wo der Browser eine Berührung verlangt, erscheint stattdessen die große Schaltfläche „In VR starten“.
function autoVR(ok) {
  if (!ok) return;
  $('vrstart').hidden = false;
  try {
    if (navigator.xr.offerSession) navigator.xr.offerSession('immersive-vr', XR_INIT).then(beginXR).catch(() => {});
    else navigator.xr.requestSession('immersive-vr', XR_INIT).then(beginXR).catch(() => {});
  } catch (e) {}
}

""" + s[b:]

# 3) Start
rep("checkVR();\nloadAll().then(d => { near = buildNear(d.near); far = buildFar(d.far); initScene(); $('loading').hidden = true; })",
    "const vrReady = checkVR();\nloadAll().then(d => { near = buildNear(d.near); far = buildFar(d.far); initScene(); $('loading').hidden = true; return vrReady; }).then(autoVR)")

# 4) Großschaltfläche + Stil
rep('<div class="story" id="story">', '<div class="vrstart" id="vrstart" hidden><button class="vrgo" id="vrgo">In VR starten</button><span>Brille aufgesetzt? Dann hier tippen oder den Abzug drücken.</span></div>\n<div class="story" id="story">')
rep("#loading { position: fixed;", """.vrstart { position: fixed; left: 50%; top: 50%; transform: translate(-50%, -50%); display: flex; flex-direction: column; align-items: center; gap: 10px; z-index: 4; text-align: center; padding-inline: 16px; }
.vrgo { font: 600 1.3rem var(--font-head); letter-spacing: 0.04em; background: var(--amber); color: #1b1203; border: 0; border-radius: 10px; padding: 16px 28px; cursor: pointer; box-shadow: 0 0 0 6px rgba(255, 196, 107, 0.25); }
.vrstart span { font-size: 0.8rem; color: var(--muted); text-shadow: 0 0 8px #000; }
#loading { position: fixed;""")
open(p, 'w', encoding='utf-8').write(s)
print('patched', p)
