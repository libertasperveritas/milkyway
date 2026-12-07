# v7: Ziel „Sternenflug“: geradeaus durch die Scheibe mit 50 Lj/s, vom Rand hinter der Sonne durchs Zentrum zum anderen Rand
import sys
f = sys.argv[1]; s = open(f, encoding='utf-8').read()
def rep(old, new):
    global s
    assert s.count(old) == 1, old[:90]
    s = s.replace(old, new)
rep("e('m31'), e('gcir'));", "e('m31'), e('tour'), e('gcir'));")
rep("    { id: 'gcir',", """    { id: 'tour', label: 'Sternenflug', focus: () => new THREE.Vector3(TOUR_X0, SUN.y, 0), scale: 1 / 400, vr: [0, -0.1, 0.6], cam: [-1.5, 0.12, 0.001],
      title: 'Sternenflug durch die Milchstraße', text: 'Mit 50 Lichtjahren pro Sekunde geradeaus durch den Bereich, den Gaia vermessen hat: von 9.800 Lichtjahren hinter der Sonne an der Sonne vorbei bis 9.800 Lichtjahre Richtung Zentrum. Rund 19.600 Lichtjahre, der Flug dauert etwa 6,5 Minuten. Drück die Taste noch einmal, um anzuhalten.', src: 'Sterne: Gaia DR3, Entfernungen nach Bailer-Jones et al. 2021. Spiralarme im Hintergrund: Modell.', data: 'beides' },
    { id: 'gcir',""")
rep("const TAGS = {", "const TOUR_X0 = -8178 - 3000, TOUR_X1 = -8178 + 3000, TOUR_V = 50 / 3.26156; // pc, pc pro Sekunde (50 Lj/s)\nlet tourOn = false, tourT = 0;\nconst TAGS = {")
rep("""function pressDest(id) {""", """function pressDest(id) {
  if (id === 'tour' && currentDest === 'tour' && (tourOn || flight)) { tourOn = false; flight = null; panelDirty = true; relabel(); return; }""")
rep("""  if (d.id !== 'gc') return d.label;""", """  if (d.id === 'tour') return currentDest === 'tour' && (tourOn || flight) ? 'Sternenflug stoppen' : d.label;
  if (d.id !== 'gc') return d.label;""")
rep("""  irOn = id === 'gcir';
  const vr0 = renderer.xr.isPresenting;
  if (irOn && vr0) {""", """  irOn = id === 'gcir'; tourOn = false;
  const faceX = irOn || id === 'tour';
  const vr0 = renderer.xr.isPresenting;
  if (faceX && vr0) {""")
rep("a1: vr ? (irOn ? d._anchor : vrAnchor(d.vr))", "a1: vr ? (faceX ? d._anchor : vrAnchor(d.vr))")
rep("""    c0: camera.position.clone(), c1: vr ? null : new THREE.Vector3(...d.cam) };
  panelDirty = true;""", """    c0: camera.position.clone(), c1: vr ? null : new THREE.Vector3(...d.cam) };
  if (id === 'tour') flight.onDone = () => { tourOn = true; tourT = performance.now(); relabel(); };
  panelDirty = true;""")
rep("  if (flight.t >= 1) flight = null;", "  if (flight.t >= 1) { const cb = flight.onDone; flight = null; if (cb) cb(); }")
rep("function scaleText() {", """function relabel() { for (const b of document.querySelectorAll('#dests button')) b.textContent = destLabel(DESTS.find(x => x.id === b.dataset.id)); panelDirty = true; }
function stepTour() {
  if (!tourOn) return;
  // echte Zeit statt gedeckelter Bildzeit, damit es auch bei ruckelnder Bildrate 50 Lj/s bleiben
  const now = performance.now(), dts = Math.min(1, (now - tourT) / 1000); tourT = now;
  nav.focus.x += TOUR_V * dts; applyNav();
  if (nav.focus.x >= TOUR_X1) { tourOn = false; relabel(); }
}
function scaleText() {
  if (currentDest === 'tour' && tourOn) return 'Sternenflug: ' + fmtInt(Math.max(0, nav.focus.x - TOUR_X0) * LY) + ' von ' + fmtInt((TOUR_X1 - TOUR_X0) * LY) + ' Lj';""")
rep("    stepFlight(dt);\n", "    stepFlight(dt); stepTour();\n")
rep("function flyToStar(sel) {\n", "function flyToStar(sel) {\n  tourOn = false; relabel();\n")
open(f, 'w', encoding='utf-8').write(s); print('ok')
