import sys, csv, json, numpy as np
src, outdir = sys.argv[1], sys.argv[2]
rows = list(csv.DictReader(open(src)))
f = lambda r,k: float(r[k]) if r.get(k) not in (None,'','null','NaN') else np.nan
n = len(rows)
F = ['ra','dec','plx','pmra','pmdec','rv','g','bprp','teff']
K = ['ra','dec','parallax','pmra','pmdec','radial_velocity','phot_g_mean_mag','bp_rp','teff_gspphot']
cols = {a: np.array([f(r,k) for r in rows], dtype=np.float32) for a,k in zip(F,K)}
sid = np.array([int(r['source_id']) for r in rows], dtype=np.uint64)
hip = np.array([int(float(r['hip'])) if r.get('hip') not in (None,'') else 0 for r in rows], dtype=np.uint32)
for k in ['pmra','pmdec']: cols[k] = np.nan_to_num(cols[k])
cols['ra']=np.array([float(r['ra']) for r in rows])  # keep precision then cast
cols['ra']=cols['ra'].astype(np.float32)
meta = {'count': n, 'columns': [{'name':a,'type':'f32'} for a in F] + [{'name':'hip','type':'u32'},{'name':'sid_hi','type':'u32'},{'name':'sid_lo','type':'u32'}]}
parts = [cols[a].tobytes() for a in F] + [hip.tobytes(), (sid>>np.uint64(32)).astype(np.uint32).tobytes(), (sid & np.uint64(0xffffffff)).astype(np.uint32).tobytes()]
data = b''.join(parts); meta['bytes'] = len(data)
open(outdir+'/stars.bin','wb').write(data); json.dump(meta, open(outdir+'/meta.json','w'))
print(n, len(data), 'hip matches', int((hip>0).sum()), 'with rv', int(np.isfinite(cols['rv']).sum()), 'teff', int(np.isfinite(cols['teff']).sum()))
