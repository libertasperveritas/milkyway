# Stufe 2: Lokale Gruppe und Nachbarschaft aus der Local Volume Database (Pace 2025, 940 Zwerggalaxien mit Entfernungsmodul)
# plus M31 und M33 nach McConnachie 2012. Ausgabe: lg.b64.txt, meta-Eintrag, lg_labels.json.
# Aufruf: python prep_lg.py <lvdb dwarf_all.csv> <ausgabeordner mw>
import csv, math, json, base64, sys
import numpy as np
src, outdir = sys.argv[1], sys.argv[2]
AG = np.array([[-0.0548755604162154,-0.8734370902348850,-0.4838350155487132],[0.4941094278755837,-0.4448296299600112,0.7469822444972189],[-0.8676661490190047,-0.1980763734312015,0.4559837761750669]])
R0, SUNY = 8178., 20.8
def scene(ra, dec, d):
    ra, dec = math.radians(ra), math.radians(dec)
    e = np.array([math.cos(dec)*math.cos(ra), math.cos(dec)*math.sin(ra), math.sin(dec)])
    g = (AG @ e) * d
    return [g[0], g[2], -g[1]]   # heliozentrisch, gal3: (x, z, -y)
f = lambda v: float(v) if v not in ('', None) else float('nan')
rows = []
for r in csv.DictReader(open(src)):
    if r['confirmed_real'] != '1': continue
    dm = f(r['distance_modulus'])
    if dm != dm: continue
    d = 10 ** (dm / 5 + 1)
    v = f(r['apparent_magnitude_v']); mv = v - dm if v == v else -6.0
    rh = f(r['rhalf'])   # Bogenminuten
    rpc = rh / 60 * math.pi / 180 * d if rh == rh else 120.0
    hi = 1.0 if f(r['flux_HI']) == f(r['flux_HI']) else 0.0
    rows.append(dict(name=r['name'], ra=f(r['ra']), dec=f(r['dec']), d=d, mv=mv, rpc=rpc, hi=hi, real=1.0 if r['confirmed_galaxy'] == '1' else 0.0))
# große Spiralgalaxien der Lokalen Gruppe (McConnachie 2012; M33 Entfernungsmodul 24,54, M31 24,47)
have = {r['name'].replace(' ', '') for r in rows}
for name, ra, dec, dm, mv, rpc in (('M 31', 10.6847, 41.2688, 24.47, -21.5, 5500.), ('M 33', 23.4621, 30.6599, 24.54, -19.0, 3000.)):
    if name.replace(' ', '') in have: continue
    rows.append(dict(name=name, ra=ra, dec=dec, d=10 ** (dm / 5 + 1), mv=mv, rpc=rpc, hi=1.0, real=1.0))
rows.append(dict(name='Milchstraße', ra=None, dec=None, xyz=[R0, -SUNY, 0.0], d=R0 + 0.0, mv=-20.9, rpc=4500., hi=1.0, real=1.0))   # Zentrum der Milchstraße (heliozentrisch)
rows.sort(key=lambda r: r['d'])
cols = ['x', 'y', 'z', 'd', 'mv', 'rpc', 'hi', 'real']
A = np.zeros((len(cols), len(rows)), dtype='<f4')
for i, r in enumerate(rows):
    A[0:3, i] = r['xyz'] if 'xyz' in r else scene(r['ra'], r['dec'], r['d']); A[3, i] = r['d']; A[4, i] = r['mv']; A[5, i] = r['rpc']; A[6, i] = r['hi']; A[7, i] = r['real']
b = A.tobytes()
open(outdir + '/lg.b64.txt', 'w').write(base64.b64encode(b).decode())
meta = json.load(open(outdir + '/meta.json'))
meta['lg'] = {'count': len(rows), 'columns': [{'name': c, 'type': 'f32'} for c in cols], 'bytes': len(b)}
json.dump(meta, open(outdir + '/meta.json', 'w'))
# Beschriftung: hellste Galaxien und die nahen Satelliten der Milchstraße
labels = [[i, r['name']] for i, r in enumerate(rows) if r['mv'] < -12.5 or (r['d'] < 300e3 and r['mv'] < -8.5 and r['real'] == 1.0)]
json.dump(labels, open(sys.argv[3] if len(sys.argv) > 3 else outdir + '/../tools/lg_labels.json', 'w'), ensure_ascii=False)
print(len(rows), 'Galaxien,', len(b), 'Byte,', len(labels), 'Beschriftungen')
print([r['name'] for r in rows if r['d'] > 2e5 and r['mv'] < -15][:12])
