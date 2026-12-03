import sys
p=sys.argv[1]; s=open(p,encoding='utf-8').read()
def rep(o,n):
    global s
    assert s.count(o)==1,(s.count(o),o[:80]); s=s.replace(o,n)
# Ringbeschriftungen nur bis 200 Lj
rep("    addLabel(fmtInt(ly) + ' Lichtjahre', SUN.clone()","    if (ly <= 200) addLabel(fmtInt(ly) + ' Lichtjahre', SUN.clone()")
# Arme: nur die wichtigsten
rep("for (const a of model.arms) addLabel(a.name,","for (const a of model.arms) if (/Perseus|Scutum/.test(a.name)) addLabel(a.name,")
# Gaia-Messbereich-Label raus
rep("  addLabel('Gaia-Messbereich (≈ 10.000 Lj)', SUN.clone().add(new THREE.Vector3(0, 0, -3000)), [1 / 5000, 1 / 900], { color: '#ffc46b', size: 36 });\n","")
# Nächste Sterne hervorheben
rep("""    addLabel(name + (near.src[i] === 1 ? ' *' : ''), SUN.clone()""","""    const close = near.dist[i] < 3.0;
    addLabel(name + (near.src[i] === 1 ? ' *' : '') + (close ? ' · ' + fmtLy(near.dist[i] * LY) : ''), SUN.clone()""")
rep("[Math.max(0.012, 0.35 / near.dist[i]), 50], { name: true });","[close ? 0.004 : Math.max(0.012, 0.35 / near.dist[i]), 50], close ? { name: true, color: '#ffd9a0', weight: 600, ang: 0.04 } : { name: true });")
rep("addLabel('Sonne', SUN.clone(), [0.004, 50], { color: '#ffe08a', weight: 600, name: true });","addLabel('Sonne', SUN.clone(), [0.004, 50], { color: '#ffe08a', weight: 700, ang: 0.055, name: true });")
# langsames Zoomen
rep("if (Math.abs(ay) > 0.2) zoomBy(Math.exp(-ay * dt * 1.4), head);","if (Math.abs(ay) > 0.25) { const m = (Math.abs(ay) - 0.25) / 0.75; zoomBy(Math.exp(-Math.sign(ay) * m * m * dt * 0.6), head); }")
open(p,'w',encoding='utf-8').write(s)
