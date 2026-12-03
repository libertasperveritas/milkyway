import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
a = s.index("addLabel('Sonne', SUN.clone(), [0.4, 50]")
endmark = "labels.push({ s: m, pc: SUN.clone(), range: [0.012, 2.5], aspect: 1, ang: 0.045, always: true });\n  }"
b = s.index(endmark) + len(endmark)
s = s[:a] + "addLabel('Sonne', SUN.clone(), [0.004, 50], { color: '#ffe08a', weight: 600, name: true });" + s[b:]
def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old)
    s = s.replace(old, new)
rep("flight = { t: 0, dur: 4.2,", "flight = { t: 0, dur: 9,")
rep("flight = { t: 0, dur: 3,", "flight = { t: 0, dur: 6,")
assert 'Unser Sonnensystem' not in s.replace("Distanz von Zuhause","")  # Label ist weg
open(p, 'w', encoding='utf-8').write(s); print('ok', p)
