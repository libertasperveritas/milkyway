import sys
p=sys.argv[1]; s=open(p).read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:60]); s=s.replace(a,b)
rep("by('galaxy'), e('gc'), by('arm'), by('sun')","by('galaxy'), e('gc'), by('sun')")
rep("  if (id === 'gc' && (currentDest === 'gc' || currentDest === 'gcir')) { flyTo(currentDest === 'gc' ? 'gcir' : 'gc'); return; }",
    "  if (id === 'gc' && currentDest === 'gc') { flyTo('sgra3'); return; }")
rep("  return currentDest === 'gcir' ? 'Infrarot aus' : currentDest === 'gc' ? 'Infrarot an' : d.label;",
    "  return currentDest === 'gc' ? 'Zum Schwarzen Loch' : (currentDest === 'sgra3' || currentDest === 'sgra') ? 'Zurück zum Zentrum' : d.label;")
rep("dur: (id === 'gcir' || (id === 'gc' && currentDestPrev === 'gcir')) ? 5 : 9,","dur: id === 'sgra3' ? 5 : (id === 'gc' && (currentDestPrev === 'sgra3' || currentDestPrev === 'sgra')) ? 5 : 9,")
rep("Drück die Taste noch einmal für den Infrarot-Blick. Willst du das Schwarze Loch sehen, zoome weit hinein: in der Brille den rechten Stick nach vorn halten (etwa 10 Sekunden), am Bildschirm mit dem Mausrad oder der Plus-Taste.'",
    "Drück die Taste noch einmal: ein schneller Flug bringt dich direkt vor das Schwarze Loch. Du kannst auch selbst hineinzoomen: in der Brille den rechten Stick nach vorn halten, am Bildschirm mit dem Mausrad oder der Plus-Taste.'")
rep("{ id: 'carina', label: 'Carinanebel',","{ id: 'carina', label: 'Carinanebel ♥',")
s=s.replace("7.12.2026 · Nr. 6","7.12.2026 · Nr. 7")
open(p,'w').write(s)
