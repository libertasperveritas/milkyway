# v11 (Vorschau): keine eigene Taste und keine Doppelbelegung für das Schwarze Loch.
# Am Galaktischen Zentrum einfach hineinzoomen: erst S-Sterne, ganz nah das Loch im Interstellar-Look.
# Das Zoomen zielt dort automatisch auf Sgr A* und geht schneller. Text am Handgelenk wechselt mit dem Maßstab.
import sys
f = sys.argv[1]; s = open(f, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:90])
    s = s.replace(old, new)

rep("SGRA_S3 = 1 / (0.9 * AU_PC);", "SGRA_S3 = 1 / (0.45 * AU_PC);")
rep("{ id: 'sgra', label: 'Schwarzes Loch', focus:", "{ id: 'sgra', label: 'Schwarzes Loch', hidden: true, focus:")
rep("Drück die Taste noch einmal für den Schatten.", "Zoom weiter hinein, dann siehst du das Schwarze Loch selbst.")
rep("vr: [0, 0, 1.4], cam: [0, 0.08, 1.6],\n      title: 'Sagittarius A* wie im Film Interstellar'", "vr: [0, 0, 1.4], cam: [0, 0.08, 1.6],\n      title: 'Das Schwarze Loch Sagittarius A*'")
# Tastenlogik der Zwischenversion zurücknehmen
rep("  if (id === 'sgra' && ['sgra', 'sgra2', 'sgra3'].includes(currentDest)) { flyTo({ sgra: 'sgra2', sgra2: 'sgra3', sgra3: 'sgra' }[currentDest]); return; }\n", "")
rep("(id === 'gcir' && b.dataset.id === 'gc') || ((id === 'sgra2' || id === 'sgra3') && b.dataset.id === 'sgra');", "(GCFAM.includes(id) && b.dataset.id === 'gc');")
rep("(d.id === 'gc' && currentDest === 'gcir') || (d.id === 'sgra' && (currentDest === 'sgra2' || currentDest === 'sgra3')) })),", "(d.id === 'gc' && GCFAM.includes(currentDest)) })),")
rep("x.id === (currentDest === 'gcir' ? 'gc' : (currentDest === 'sgra2' || currentDest === 'sgra3') ? 'sgra' : currentDest));", "x.id === (GCFAM.includes(currentDest) ? 'gc' : currentDest));")
# Zentrums-Taste bleibt wie gehabt (1. Druck hin, dann Infrarot an/aus), auch wenn man schon hineingezoomt hat
rep("function pressDest(id) {", "const GCFAM = ['gc', 'gcir', 'sgra', 'sgra2', 'sgra3'];\nfunction pressDest(id) {\n  if (id === 'gc' && (currentDest === 'sgra' || currentDest === 'sgra3')) { flyTo('gc'); return; }")
# EHT-Ebene und ihre Beschriftungen aus, das Loch zeigt jetzt die Interstellar-Kugel
rep("  const gOn = currentDest === 'sgra3';", """  // Beim Hineinzoomen am Zentrum wechselt der Text am Handgelenk mit
  if (!flight && GCFAM.includes(currentDest) && nav.focus.lengthSq() < 1e-6) {
    const want = nav.scale > SGRA_S3 / 40 ? 'sgra3' : nav.scale > SGRA_S1 / 30 ? 'sgra' : (currentDest === 'sgra' || currentDest === 'sgra3') ? (irOn ? 'gcir' : 'gc') : currentDest;
    if (want !== currentDest) { currentDest = want; setStory(DESTS.find(x => x.id === want)); relabel(); }
  }
  const gOn = true;""")
rep("  } else if (!gOn) sgra.gOri = false;", "  } else sgra.gOri = false;")
rep("when: () => currentDest !== 'sgra3'", "when: () => false", 3)
# Zoomen am Zentrum: Ziel Sgr A*, dreimal so schnell
rep("zoomBy(Math.exp(-Math.sign(ay) * m * m * dt * 0.6), head); }",
    "const gcz = GCFAM.includes(currentDest); if (gcz) { nav.focus.set(0, 0, 0); applyNav(); } zoomBy(Math.exp(-Math.sign(ay) * m * m * dt * (gcz ? 1.8 : 0.6)), gcz ? world.position.clone() : head); }")
rep("renderer.domElement.addEventListener('wheel', (e) => { e.preventDefault(); zoomBy(Math.exp(-e.deltaY * 0.0016)); }",
    "renderer.domElement.addEventListener('wheel', (e) => { e.preventDefault(); zoomBy(Math.exp(-e.deltaY * (GCFAM.includes(currentDest) ? 0.005 : 0.0016))); }")
rep("$('zin').onclick = () => zoomBy(1.6); $('zout').onclick = () => zoomBy(1 / 1.6);",
    "$('zin').onclick = () => zoomBy(GCFAM.includes(currentDest) ? 4 : 1.6); $('zout').onclick = () => zoomBy(GCFAM.includes(currentDest) ? 1 / 4 : 1 / 1.6);")
open(f, 'w', encoding='utf-8').write(s)
