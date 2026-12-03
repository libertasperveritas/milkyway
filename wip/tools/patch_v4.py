import sys
p=sys.argv[1]; s=open(p,encoding='utf-8').read()
def rep(o,n):
    global s
    assert s.count(o)==1,(s.count(o),o[:80]); s=s.replace(o,n)
rep("    const close = near.dist[i] < 3.0;\n","""    const close = near.dist[i] < 3.0;
    if (close) { const P = [near.pos[i * 3], near.pos[i * 3 + 1], near.pos[i * 3 + 2]]; if (closeSeen.some(q => Math.hypot(q[0] - P[0], q[1] - P[1], q[2] - P[2]) < 0.4)) continue; closeSeen.push(P); }
""")
rep("  const seen = new Set();\n  for (const [h, name] of Object.entries(NAMES)) {","  const seen = new Set(), closeSeen = [];\n  for (const [h, name] of Object.entries(NAMES)) {")
rep("[1 / 20000, 1 / 700], { color: '#ffe0a0', size: 40","[1 / 6000, 1 / 700], { color: '#ffe0a0', size: 40")
rep("[1 / 600000, 1 / 6000], { color: '#cfd8ff'","[1 / 600000, 1 / 15000], { color: '#cfd8ff'")
open(p,'w',encoding='utf-8').write(s)
