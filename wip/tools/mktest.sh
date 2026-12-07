python3 build.py /home/user/test_lg.html >/dev/null
python3 - <<'P'
p='/home/user/test_lg.html'; s=open(p).read()
h="window.__flying = () => !!flight || !near;"
s=s.replace(h,h+"\nwindow.__dbg = { scene, nav, applyNav, zoomBy, flyTo, camera, controls, skip: (t) => { if (flight) flight.t = t; } };",1)
open(p,'w').write(s)
P
