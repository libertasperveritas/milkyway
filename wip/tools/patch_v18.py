import sys
p=sys.argv[1]; s=open(p).read()
def rep(a,b):
    global s
    assert s.count(a)==1,a[:40]; s=s.replace(a,b)
rep("TOUR_V = 50 / 3.26156; // pc, pc pro Sekunde (50 Lj/s)","TOUR_V = 150 / 3.26156; // pc, pc pro Sekunde (150 Lj/s)")
rep("Mit 50 Lichtjahren pro Sekunde geradeaus","Mit 150 Lichtjahren pro Sekunde geradeaus")
rep("der Flug dauert etwa 6,5 Minuten.","der Flug dauert etwa 2 Minuten 10 Sekunden.")
rep("Drück die Taste noch einmal für den Infrarot-Blick.'","Drück die Taste noch einmal für den Infrarot-Blick. Willst du das Schwarze Loch sehen, zoome weit hinein: in der Brille den rechten Stick nach vorn halten (etwa 10 Sekunden), am Bildschirm mit dem Mausrad oder der Plus-Taste.'")
open(p,'w').write(s)
