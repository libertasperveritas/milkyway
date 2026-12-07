# Stufe 1b: 3D-Staubdichte aus Gaia DR3 GSP-Phot (Extinktion A_G je Stern, Entfernung distance_gspphot).
# Die Gaia-Abfragen (dust_query.py) liefern je Himmelszelle (HEALPix Ebene 5, 1,8°) und 100-pc-Entfernungsschale Anzahl und Mittelwert von A_G.
# Staubdichte ~ Anstieg von A_G mit der Entfernung. Ausgabe dust.b64.txt (x, y, z heliozentrisch in pc, Alpha, Größe) und Meta-Eintrag.
import sys, glob, json, math, base64
import numpy as np
from astropy_healpix import HEALPix
ind, outdir = sys.argv[1], sys.argv[2]
NB = 50
N = np.zeros((12288, NB)); S = np.zeros((12288, NB))
for f in glob.glob(ind + '/h*.csv'):
    for l in open(f).read().strip().split('\n')[1:]:
        p = l.split(',')
        hp, db, n, ag = int(p[0]), int(p[1]), float(p[2]), float(p[3])
        if 0 <= db < NB: N[hp, db] += n; S[hp, db] += n * ag
print('Sterne', int(N.sum()))
M = np.where(N > 0, S / np.maximum(N, 1), np.nan)
# glätten: n-gewichtet über 3 Schalen
k = np.array([0.25, 0.5, 0.25]); num = np.zeros_like(N); den = np.zeros_like(N)
for i, w in enumerate(k):
    sh = i - 1
    a = np.roll(np.nan_to_num(S), sh, axis=1); b = np.roll(N, sh, axis=1)
    num += w * a; den += w * b
E = np.where(den >= 8, num / np.maximum(den, 1e-9), np.nan)
# monoton steigende Extinktionskurve je Zelle (fehlende Schalen übernehmen den letzten Wert), Basis = Wert der ersten gültigen Schale
dE = np.zeros_like(E)
for c in range(12288):
    e = E[c].copy(); ok = np.isfinite(e)
    if ok.sum() < 6: continue
    first = np.argmax(ok); base = e[first]
    last = base
    for j in range(NB):
        if not np.isfinite(e[j]): e[j] = last
        e[j] = max(e[j], last); last = e[j]
    dE[c, :] = np.diff(np.concatenate([[base], e]))
dE = np.clip(dE, 0, None)
print('Zellen mit Daten', int((dE.sum(1) > 0).sum()), 'max dE/100pc', float(dE.max()))
hp = HEALPix(nside=32, order='nested'); lon, lat = hp.healpix_to_lonlat(np.arange(12288))
ra, dec = lon.rad, lat.rad
AG = np.array([[-0.0548755604162154,-0.8734370902348850,-0.4838350155487132],[0.4941094278755837,-0.4448296299600112,0.7469822444972189],[-0.8676661490190047,-0.1980763734312015,0.4559837761750669]])
e3 = np.stack([np.cos(dec)*np.cos(ra), np.cos(dec)*np.sin(ra), np.sin(dec)])   # ICRS
g3 = (AG @ e3).T                                                              # galaktisch (heliozentrisch, Einheitsvektor)
rng = np.random.default_rng(7)
cell = 0.0307   # Zellgröße in rad
P, W, Z = [], [], []
cs, js = np.nonzero(dE > 0.012)
for c, j in zip(cs, js):
    w = dE[c, j]
    for t in range(2):
        r = (j + 0.5 + rng.uniform(-0.5, 0.5)) * 100
        u = g3[c] + rng.normal(0, cell * 0.28, 3); u /= np.linalg.norm(u)
        p = u * r
        P.append((p[0], p[2], -p[1])); W.append(w); Z.append(40 + 0.9 * r * cell)
P = np.array(P); W = np.array(W); Z = np.array(Z)
if len(P) > 170000:
    idx = np.argsort(-W)[:170000]; P, W, Z = P[idx], W[idx], Z[idx]
al = np.clip(W / 0.25, 0, 1) ** 0.8 * 0.05 + 0.004
print(len(P), 'Staubpunkte')
cols = np.vstack([P.T, al, Z]).astype('<f4')
b = cols.tobytes(); open(outdir + '/dust.b64.txt', 'w').write(base64.b64encode(b).decode())
meta = json.load(open(outdir + '/meta.json'))
meta['dust'] = {'count': len(P), 'columns': [{'name': c, 'type': 'f32'} for c in ('x', 'y', 'z', 'a', 's')], 'bytes': len(b)}
json.dump(meta, open(outdir + '/meta.json', 'w')); print(len(b), 'Byte')
