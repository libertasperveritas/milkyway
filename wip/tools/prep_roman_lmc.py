# Roman-Erstbild LMC-Balken (NASA, STScI, Caltech/IPAC; 25%-Fassung 13051x7793):
# Sterne im Bild erkannt (lokale Maxima, im Browser), Pixel->Himmel per Affin-Fit an 5.819 Gaia-DR3-Sterne (rms 0,27"),
# Tiefe wie prep_mc_ir.py (geneigte LMC-Scheibe, Modell). Helligkeit: aus Bildhelligkeit an Gaia-G geeicht (grob).
# Aufruf: python3 prep_roman_lmc.py <ordner mit stars.npz, wcs.json, g16.csv> <ausgabeordner> [N]
import numpy as np,json,csv,math,base64,sys
IN,OUT=sys.argv[1],sys.argv[2]; N=int(sys.argv[3]) if len(sys.argv)>3 else 300000
S=np.load(f"{IN}/stars.npz"); x,y,fl,rgb=S['x'],S['y'],S['fl'].astype(float),S['rgb'].astype(float)
w=json.load(open(f"{IN}/wcs.json")); A=np.array(w['A']); ra0,de0=np.radians(w['ra0']),np.radians(w['de0'])
M=np.linalg.inv(np.vstack([A.T,[0,0,1]]))
xi,eta,_=M@np.stack([x,y,np.ones_like(x)])
xi,eta=np.radians(xi/3600),np.radians(eta/3600)
rho=np.hypot(xi,eta); cc=np.arctan(rho); 
den=np.cos(de0)-eta*np.sin(de0); ra=ra0+np.arctan2(xi,den); dec=np.arctan2(np.sin(de0)+eta*np.cos(de0),np.hypot(xi,den))
ra,dec=np.degrees(ra)%360,np.degrees(dec)
# Gaia-Abgleich: Sterne, die Gaia schon hat, weglassen; Helligkeit eichen
G=np.array([[float(r['ra']),float(r['dec']),float(r['phot_g_mean_mag'])] for r in csv.DictReader(open(f"{IN}/g16.csv"))])
gx,gy,_=np.linalg.inv(M)@np.vstack([*[np.degrees(v)*3600 for v in (
    np.cos(np.radians(G[:,1]))*np.sin(np.radians(G[:,0])-ra0)/(np.sin(de0)*np.sin(np.radians(G[:,1]))+np.cos(de0)*np.cos(np.radians(G[:,1]))*np.cos(np.radians(G[:,0])-ra0)),
    (np.cos(de0)*np.sin(np.radians(G[:,1]))-np.sin(de0)*np.cos(np.radians(G[:,1]))*np.cos(np.radians(G[:,0])-ra0))/(np.sin(de0)*np.sin(np.radians(G[:,1]))+np.cos(de0)*np.cos(np.radians(G[:,1]))*np.cos(np.radians(G[:,0])-ra0)))],np.ones(len(G))])
cell=lambda a,b:(np.floor(a/4).astype(np.int64)*100000+np.floor(b/4).astype(np.int64))
gk={}
for k,(a,b) in enumerate(zip(gx,gy)):
    for da in (-4,0,4):
        for db in (-4,0,4): gk.setdefault(int(cell(np.array([a+da]),np.array([b+db]))[0]),[]).append(k)
match=np.full(len(x),-1)
ck=cell(x,y)
for i in range(len(x)):
    for k in gk.get(int(ck[i]),()):
        if (gx[k]-x[i])**2+(gy[k]-y[i])**2<4: match[i]=k; break
m=match>=0; print("Gaia-Treffer",m.sum())
# Eichung fl -> G (Median je Stufe, monoton)
# Bildhelligkeit ist gestreckt und gesättigt -> Rang-Eichung: Anzahl Sterne heller als G wächst wie 10^(0,35 (G-16)),
# verankert an der Zahl der Gaia-Sterne mit G<16 im Bildfeld (Modell, grob)
inside=(gx>0)&(gx<13051)&(gy>0)&(gy<7793); N16=int((G[inside,2]<16).sum())
rank=np.empty(len(fl)); rank[np.argsort(-fl,kind='stable')]=np.arange(1,len(fl)+1)
gest=16+np.log10(np.maximum(rank,1)/N16)/0.35; print("N16",N16)
# Rand weich machen: Abstand zum Bildrand (gezackte Kachelgrenze) über ein Belegungsgitter, am Rand bis 3 mag dunkler
C=100; occ=np.zeros((7793//C+3,13051//C+3),bool); occ[(y//C).astype(int)+1,(x//C).astype(int)+1]=True
dist=np.where(occ,0,-1); k=0
while (dist<0).any() and k<60:
    k+=1; nb=np.zeros_like(occ)
    z=dist>=0; nb[1:]|=z[:-1]; nb[:-1]|=z[1:]; nb[:,1:]|=z[:,:-1]; nb[:,:-1]|=z[:,1:]
    dist[(dist<0)&nb]=k
# dist ist jetzt Abstand von belegten Zellen nach außen; nach innen: Abstand der belegten Zellen zur nächsten leeren
inner=np.full(occ.shape,-1); inner[~occ]=0; k=0
while (inner<0).any() and k<60:
    k+=1; z=inner>=0; nb=np.zeros_like(occ); nb[1:]|=z[:-1]; nb[:-1]|=z[1:]; nb[:,1:]|=z[:,:-1]; nb[:,:-1]|=z[:,1:]
    inner[(inner<0)&nb]=k
edge=inner[(y//C).astype(int)+1,(x//C).astype(int)+1]*C   # Pixel bis zum Rand
gest=gest+3.0*np.clip(1-edge/1500,0,1)**2
keep=~m; idx=np.where(keep)[0]; idx=idx[np.argsort(-fl[idx])][:N]
ra,dec,gest,rgb=ra[idx],dec[idx],np.maximum(gest[idx],16.0),rgb[idx]
# Tiefe: geneigte LMC-Scheibe (wie prep_mc_ir.py)
def angsep(ra,dec,ra0,de0):
    ra,dec,ra0,de0=map(np.radians,(ra,dec,ra0,de0))
    c=np.sin(dec)*np.sin(de0)+np.cos(dec)*np.cos(de0)*np.cos(ra-ra0)
    return np.arccos(np.clip(c,-1,1)),np.arctan2(np.cos(dec)*np.sin(ra-ra0),np.cos(de0)*np.sin(dec)-np.sin(de0)*np.cos(dec)*np.cos(ra-ra0))
r0,d0,D0,inc,th=81.28,-69.78,49590.,math.radians(26.2),math.radians(154.5)
rh,ph=angsep(ra,dec,r0,d0)
d=D0*math.cos(inc)/(math.cos(inc)*np.cos(rh)-math.sin(inc)*np.sin(rh)*np.sin(ph-th))
red=rgb[:,0]>rgb[:,2]*1.15
rng=np.random.default_rng(21); d=d+rng.normal(0,1,len(d))*np.where(red,800.,300.)
AG=np.array([[-0.0548755604162154,-0.8734370902348850,-0.4838350155487132],[0.4941094278755837,-0.4448296299600112,0.7469822444972189],[-0.8676661490190047,-0.1980763734312015,0.4559837761750669]])
e=np.stack([np.cos(np.radians(dec))*np.cos(np.radians(ra)),np.cos(np.radians(dec))*np.sin(np.radians(ra)),np.sin(np.radians(dec))])
g=(AG@e)*d; pos=np.stack([g[0],g[2],-g[1]],1).astype(np.float32)
c=rgb/np.maximum(rgb.max(1,keepdims=True),1); c8=(c*255).astype(np.uint8)
gq=np.clip((gest-10)*10,0,255).astype(np.uint8)   # G-Schätzung in 0,1-mag-Schritten ab 10
buf=pos[:,0].tobytes()+pos[:,1].tobytes()+pos[:,2].tobytes()+np.float32(d).tobytes()+c8[:,0].tobytes()+c8[:,1].tobytes()+c8[:,2].tobytes()+gq.tobytes()
cols=[("x","f32"),("y","f32"),("z","f32"),("d","f32"),("r","u8"),("g","u8"),("b","u8"),("gm","u8")]
open(f"{OUT}/rmc.b64.txt","w").write(base64.b64encode(buf).decode())
meta={"rmc":{"count":len(idx),"columns":[{"name":a,"type":b} for a,b in cols],"bytes":len(buf)}}
json.dump(meta,open(f"{OUT}/meta_rmc.json","w")); print(meta, "G-Spanne",gest.min(),gest.max(),"d",d.min(),d.max())
