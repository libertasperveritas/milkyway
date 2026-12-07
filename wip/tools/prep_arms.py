# Stufe 1: Spiralarme aus den Masern von Reid et al. 2019 (BeSSeL, VLBI-Parallaxen, 199 Maser; VizieR J/ApJ/885/131/table1).
# Pro Arm eine logarithmische Spirale ln R = a + b*beta an die gemessenen Maser angepasst (beta = galaktozentrischer Azimut ab Sonne, wächst mit l).
# Ausgabe: arms.json (Anpassungen) und masers.json (Maserpositionen heliozentrisch, Szenenkoordinaten, mit Arm). Aufruf: prep_arms.py <votable> <ausgabe-ordner>
import sys, json, math, collections
import numpy as np
src, out = sys.argv[1], sys.argv[2]
AG = np.array([[-0.0548755604162154,-0.8734370902348850,-0.4838350155487132],[0.4941094278755837,-0.4448296299600112,0.7469822444972189],[-0.8676661490190047,-0.1980763734312015,0.4559837761750669]])
R0 = 8.178
L = open(src).read().split('<![CDATA[')[1].split(']]>')[0].strip().split('\n')
M = []
for l in L[3:]:
    r = l.split(';'); ra, dec, plx, eplx = float(r[0]), float(r[1]), float(r[7]), float(r[8]); arm = r[15].strip()
    d = 1 / plx; e = np.array([math.cos(math.radians(dec))*math.cos(math.radians(ra)), math.cos(math.radians(dec))*math.sin(math.radians(ra)), math.sin(math.radians(dec))])
    g = (AG @ e) * d
    X, Y = g[0] - R0, g[1]
    M.append(dict(name=r[3].strip(), arm=arm, d=d, ed=d * eplx / plx, g=g, R=math.hypot(X, Y), beta=math.degrees(math.atan2(Y, -X)), z=g[2]))
FAM = [  # Name, Codes, Farbe (RGB 0-1)
  ('Scutum-Centaurus-Arm', ('ScN', 'ScF', 'CtN'), (1.0, 0.62, 0.35)),
  ('Sagittarius-Carina-Arm', ('SgN', 'SgF', 'CrN'), (0.35, 0.9, 0.75)),
  ('Perseus-Arm', ('Per',), (0.55, 0.7, 1.0)),
  ('Orion-Arm (Lokaler Arm)', ('Loc', 'LoS'), (1.0, 0.93, 0.5)),
  ('Norma-Arm', ('Nor',), (1.0, 0.5, 0.55)),
  ('Äußerer Arm', ('Out',), (0.8, 0.6, 1.0)),
]
arms = []
for name, codes, col in FAM:
    P = [m for m in M if m['arm'] in codes]
    b = np.radians([m['beta'] for m in P]); lnR = np.log([m['R'] for m in P]); w = 1 / np.maximum(np.array([m['ed'] / m['d'] for m in P]), 0.03)
    A = np.vstack([np.ones_like(b), b]).T * w[:, None]
    # robust: zweimal anpassen, Ausreißer (>2,5 Sigma) verwerfen
    keep = np.ones(len(b), bool)
    for it in range(2):
        coef = np.linalg.lstsq(A[keep], (lnR * w)[keep], rcond=None)[0]
        res = lnR - (coef[0] + coef[1] * b); s = np.std(res[keep]); keep = np.abs(res) < 2.5 * s + 1e-9
    a, bb = coef
    psi = math.degrees(math.atan(-bb))
    scat = float(np.std((np.exp(lnR) - np.exp(a + bb * b))[keep]))
    arms.append(dict(name=name, a=float(a), b=float(bb), b0=float(np.degrees(b[keep]).min()), b1=float(np.degrees(b[keep]).max()), n=int(keep.sum()), nall=len(P), psi=psi, scatter_kpc=scat, color=list(col)))
    print('%-26s n=%2d/%2d  Pitch %5.1f°  beta %4.0f..%4.0f  Streuung %.2f kpc  R(beta=0)=%.1f kpc' % (name, keep.sum(), len(P), psi, np.degrees(b[keep]).min(), np.degrees(b[keep]).max(), scat, math.exp(a)))
json.dump(arms, open(out + '/arms.json', 'w'))
# Maser in heliozentrischen Szenenkoordinaten (x, z, -y), in pc
code2fam = {c: i for i, (_, codes, _) in enumerate(FAM) for c in codes}
mas = [[round(m['g'][0] * 1000, 1), round(m['g'][2] * 1000, 1), round(-m['g'][1] * 1000, 1), code2fam.get(m['arm'], -1), m['name']] for m in M]
json.dump(mas, open(out + '/masers.json', 'w'), ensure_ascii=False)
print(len(mas), 'Maser,', sum(1 for m in mas if m[3] >= 0), 'in Armgruppen')
