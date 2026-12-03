import sys, json, numpy as np, pandas as pd
near_csv, far_csv, out = sys.argv[1], sys.argv[2], sys.argv[3]
A = np.array([[-0.0548755604162154,-0.8734370902348850,-0.4838350155487132],
              [ 0.4941094278755837,-0.4448296299600112, 0.7469822444972189],
              [-0.8676661490190047,-0.1980763734312015, 0.4559837761750669]])
def three(xg,yg,zg): return xg, zg, -yg   # galaktisch -> Szene (y = galakt. Nordpol)
def write(name, cols, u32=None):
    meta={'count':len(next(iter(cols.values()))),'columns':[]}; parts=[]
    for k,v in cols.items(): meta['columns'].append({'name':k,'type':'f32'}); parts.append(np.asarray(v,dtype=np.float32).tobytes())
    for k,v in (u32 or {}).items(): meta['columns'].append({'name':k,'type':'u32'}); parts.append(np.asarray(v,dtype=np.uint32).tobytes())
    b=b''.join(parts); open(f'{out}/{name}.bin','wb').write(b); meta['bytes']=len(b); return meta
# nah
d=pd.read_csv(near_csv)
ra,de=np.radians(d.ra.values),np.radians(d.dec.values); dist=1000/d.parallax.values
eq=np.vstack([np.cos(de)*np.cos(ra),np.cos(de)*np.sin(ra),np.sin(de)])*dist
g=A@eq; x,y,z=three(*g)
sid=d.source_id.values.astype(np.uint64)
mn=write('near',{'x':x,'y':y,'z':z,'g':d.phot_g_mean_mag,'bprp':d.bp_rp,'teff':d.teff_gspphot,'plx':d.parallax,'rv':d.radial_velocity,
   'pmra':d.pmra,'pmdec':d.pmdec},
   {'hip':d.hip.fillna(0).astype(np.int64),'sid_hi':(sid>>np.uint64(32)),'sid_lo':(sid&np.uint64(0xffffffff))})
# fern
f=pd.read_csv(far_csv)
l,b=np.radians(f.l.values),np.radians(f.b.values); r=f.r_med_geo.values
x,y,z=three(r*np.cos(b)*np.cos(l), r*np.cos(b)*np.sin(l), r*np.sin(b))
sid=f.source_id.values.astype(np.uint64)
mf=write('far',{'x':x,'y':y,'z':z,'g':f.phot_g_mean_mag,'bprp':f.bp_rp,'r':r,'rlo':f.r_lo_geo,'rhi':f.r_hi_geo,'rv':f.radial_velocity},
   {'sid_hi':(sid>>np.uint64(32)),'sid_lo':(sid&np.uint64(0xffffffff))})
json.dump({'near':mn,'far':mf},open(f'{out}/meta.json','w'))
print(mn['count'],mn['bytes'],mf['count'],mf['bytes'])
