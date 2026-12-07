# SDSS-Galaxien (Uwe, SkyServer DR18: ra,dec,z) -> sdss.b64.txt (x,y,z in pc, Sonne im Ursprung); entfernt die Simulationspunkte im SDSS-Himmelsausschnitt aus cos.b64.txt
# Entfernung: mitbewegte Entfernung, flaches ΛCDM, H0=70, Ωm=0,3.  Aufruf: prep_sdss.py <csv> <ordner mit meta.json, cos.b64.txt>
import sys,json,base64,numpy as np
src,OUT=sys.argv[1],sys.argv[2]
a=np.genfromtxt(src,delimiter=',',skip_header=2); a=a[np.isfinite(a).all(1)]
ra,dec,z=a.T
zz=np.linspace(0,0.5,5001); E=1/np.sqrt(0.3*(1+zz)**3+0.7); dc=np.concatenate([[0],np.cumsum((E[1:]+E[:-1])/2*np.diff(zz))])*299792.458/70.0  # Mpc
d=np.interp(z,zz,dc)*1e6
AG=np.array([[-0.0548755604162154,-0.8734370902348850,-0.4838350155487132],[0.4941094278755837,-0.4448296299600112,0.7469822444972189],[-0.8676661490190047,-0.1980763734312015,0.4559837761750669]])
def sc(ra,dec,d):
    r,de=np.radians(ra),np.radians(dec); e=np.stack([np.cos(de)*np.cos(r),np.cos(de)*np.sin(r),np.sin(de)]); g=(AG@e)*d; return np.stack([g[0],g[2],-g[1]],1)
P=sc(ra,dec,d).astype(np.float32); print('SDSS',len(P),'max d Mpc',d.max()/1e6)
buf=b''.join(P[:,j].tobytes() for j in range(3)); open(f'{OUT}/sdss.b64.txt','w').write(base64.b64encode(buf).decode())
# Himmelsausschnitt: 3°-Zellen mit mindestens 20 Galaxien
cell=lambda r,de:(np.floor(r/3).astype(int)*100+np.floor((de+90)/3).astype(int))
cnt={};
for c in cell(ra,dec): cnt[c]=cnt.get(c,0)+1
foot={c for c,n in cnt.items() if n>=20}
m=json.load(open(f'{OUT}/meta.json')); n=m['cos']['count']; raw=np.frombuffer(base64.b64decode(open(f'{OUT}/cos.b64.txt').read()),dtype=np.float32).reshape(4,n)
import os
if not os.path.exists('/tmp/cos_orig.npy'): np.save('/tmp/cos_orig.npy',raw)   # Ausgangsdaten der Simulation (prep_cos.py) sichern
raw=np.load('/tmp/cos_orig.npy'); n=raw.shape[1]
x,zs,ny,rho=raw; y=-ny; zg=zs   # zurück: (x, z, -y) -> galaktisch (x,y,z)
gx,gy,gz=x,y,zg
# galaktisch -> ICRS
v=np.stack([gx,gy,gz]); e=AG.T@v; rr=np.degrees(np.arctan2(e[1],e[0]))%360; dd=np.degrees(np.arctan2(e[2],np.hypot(e[0],e[1])))
dist=np.sqrt(gx**2+gy**2+gz**2); keep=np.array([cell(np.array([r]),np.array([q]))[0] not in foot for r,q in zip(rr,dd)])
print('Simulation behalten',keep.sum(),'von',n,'Zellen im Ausschnitt',len(foot))
r2=raw[:,keep]; buf=b''.join(r2[j].astype(np.float32).tobytes() for j in range(4)); open(f'{OUT}/cos.b64.txt','w').write(base64.b64encode(buf).decode())
m['cos']['count']=int(keep.sum()); m['cos']['bytes']=len(buf)
m['sdss']={'count':len(P),'columns':[{'name':n_,'type':'f32'} for n_ in ('x','y','z')],'bytes':len(buf_) if False else len(buf)*0+P.nbytes}
json.dump(m,open(f'{OUT}/meta.json','w'))
