import sys
p=sys.argv[1]; s=open(p).read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:60]); s=s.replace(a,b)
# Simulation: weiche, leuchtende Filamente aus großen überlappenden Lichtflecken
rep("C[i * 3] = 0.3 + 0.2 * r; C[i * 3 + 1] = 0.45 + 0.2 * r; C[i * 3 + 2] = 1.0; S[i] = -0.8; A[i] = 0.02 + 0.07 * r * r; }",
    "const t = Math.min(1, r * 1.1); C[i * 3] = 0.34 + 0.5 * t; C[i * 3 + 1] = 0.22 + 0.6 * t * t; C[i * 3 + 2] = 1.0; S[i] = 1.0e7 + 1.0e7 * ((i * 2654435761 % 1000) / 1000); A[i] = 0.006 + 0.03 * t * t; }")
# SDSS: gemessene Galaxien als etwas kleinere, helle grüne Lichtflecken
rep("C2[i * 3 + 2] = 0.7; S2[i] = -0.8; A2[i] = 0.07;","C2[i * 3 + 2] = 0.7; S2[i] = 0.7e7 + 0.6e7 * ((i * 2654435761 % 1000) / 1000); A2[i] = 0.012;")
rep("* (1 - 0.7 * cA);","* (1 - cA);")
rep("7.12.2026 · Nr. 9","7.12.2026 · Nr. 10")
open(p,'w').write(s)
s=open(p).read()
rep("{ id: 'cos', label: 'Kosmisches Netz',","{ id: 'cos', label: 'Unser Universum',")
rep("scale: 1 / 2.6e9, vr: [0, -0.1, 1.5], cam: [0.5, 0.4, 1.2],","scale: 1 / 2.0e9, vr: [0, -0.1, 1.5], cam: [0.5, 0.4, 1.2],")
rep("A2[i] = 0.012;","A2[i] = 0.03;")
rep("flight = { t: 0, dur: 1.3 * (id === 'sgra3'","flight = { t: 0, dur: id === 'cos' ? 150 : 1.3 * (id === 'sgra3'")
open(p,'w').write(s)
