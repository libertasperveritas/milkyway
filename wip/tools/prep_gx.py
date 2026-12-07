# Stufe 3: Galaxien des 2MASS Redshift Survey (2MRS, Huchra et al. 2012; VizieR J/ApJS/199/26) mit Rotverschiebung.
# Entfernung = Rotverschiebung im Ruhesystem der kosmischen Hintergrundstrahlung / H0 (70 km/s/Mpc). Für einige nahe Galaxien gerundete Literaturentfernungen.
# Aufruf: prep_gx.py <votable> <ausgabe-ordner>
import sys, math, json, base64
import numpy as np
src, outdir = sys.argv[1], sys.argv[2]
d = open(src).read().split('<![CDATA[')[1].split(']]>')[0].strip().split('\n')
H = d[0].split(';'); rows = [l.split(';') for l in d[3:]]; ix = {h: i for i, h in enumerate(H)}
def f(r, k):
    v = r[ix[k]].strip()
    try: return float(v)
    except: return float('nan')
H0 = 70.0
LIT = {  # gerundete Literaturentfernungen in Mpc (Cepheiden, Spitze des Roten-Riesen-Asts, Oberflächenhelligkeitsschwankungen)
  'MESSIER_081': 3.63, 'MESSIER_082': 3.53, 'NGC_0253': 3.56, 'NGC_4945': 3.72, 'NGC_5128': 3.8, 'MESSIER_083': 4.9, 'MESSIER_101': 6.9,
  'MESSIER_051': 8.6, 'MESSIER_063': 9.0, 'MESSIER_064': 7.0, 'MESSIER_094': 4.7, 'MESSIER_106': 7.6, 'MESSIER_104': 9.5, 'NGC_2403': 3.2, 'IC_0342': 3.3,
  'MESSIER_087': 16.4, 'MESSIER_049': 17.2, 'MESSIER_086': 16.8, 'MESSIER_084': 17.1, 'MESSIER_060': 16.7, 'MESSIER_100': 16.1}
lc, bc = math.radians(264.14), math.radians(48.26)   # CMB-Dipol
AG_ = None
X = []
nlit = 0
for r in rows:
    cz, l, b, K = f(r, 'cz'), math.radians(f(r, 'GLON')), math.radians(f(r, 'GLAT')), f(r, 'Kcmag')
    if not (cz == cz and K == K): continue
    czc = cz + 371 * (math.sin(b) * math.sin(bc) + math.cos(b) * math.cos(bc) * math.cos(l - lc))
    name = r[ix['CAT']].strip()
    if name in LIT: dm = LIT[name]; nlit += 1
    else:
        if czc < 500: continue          # Lokale Gruppe und nächste Nachbarn: Entfernung aus der Rotverschiebung unbrauchbar (dort die Local Volume Database)
        dm = czc / H0
    dpc = dm * 1e6
    x, y, z = dpc * math.cos(b) * math.cos(l), dpc * math.cos(b) * math.sin(l), dpc * math.sin(b)
    mk = K - 5 * math.log10(dpc / 10)
    ri = f(r, 'Riso'); rpc = (ri if ri == ri else 15.0) / 206265 * dpc
    t = f(r, 'type') if False else None
    ts = r[ix['type']].strip(); tt = ''.join(c for c in ts[:3] if c in '-0123456789')
    try: tv = float(tt) if tt else 98.0
    except: tv = 98.0
    X.append((x, z, -y, dpc, mk, rpc, tv, czc))
A = np.array(X, dtype='<f4').T
cols = ['x', 'y', 'z', 'd', 'mk', 'rpc', 't', 'cz']
b = np.ascontiguousarray(A).tobytes()
open(outdir + '/gx.b64.txt', 'w').write(base64.b64encode(b).decode())
meta = json.load(open(outdir + '/meta.json'))
meta['gx'] = {'count': A.shape[1], 'columns': [{'name': c, 'type': 'f32'} for c in cols], 'bytes': len(b)}
json.dump(meta, open(outdir + '/meta.json', 'w'))
print(A.shape[1], 'Galaxien,', nlit, 'mit Literaturentfernung,', len(b), 'Byte; d bis', float(A[3].max()) / 1e6, 'Mpc; Median', float(np.median(A[3])) / 1e6)
