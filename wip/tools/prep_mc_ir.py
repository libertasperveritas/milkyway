# Bereitet Magellan-Sterne (Gaia DR3) und Infrarot-Sterne ums Zentrum (2MASS) als Binärdaten auf.
import csv,glob,math,json,base64,struct,sys
import numpy as np
D="/home/user/data"; OUT=sys.argv[1]
AG=np.array([[-0.0548755604162154,-0.8734370902348850,-0.4838350155487132],[0.4941094278755837,-0.4448296299600112,0.7469822444972189],[-0.8676661490190047,-0.1980763734312015,0.4559837761750669]])
def icrs_scene(ra,dec,d):
    ra,dec=np.radians(ra),np.radians(dec)
    e=np.stack([np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)])
    g=(AG@e)*d
    return np.stack([g[0],g[2],-g[1]],1)  # gal3: (x, z, -y)
def load(pat,key):
    rows={}
    for f in glob.glob(f"{D}/{pat}_*.csv"):
        with open(f) as fh:
            for r in csv.DictReader(fh): rows[r[key]]=r
    return list(rows.values())
fl=lambda v:float(v) if v not in("",None) else float('nan')
# ---- Magellansche Wolken ----
def angsep(ra,dec,ra0,de0):
    ra,dec,ra0,de0=map(np.radians,(ra,dec,ra0,de0))
    c=np.sin(dec)*np.sin(de0)+np.cos(dec)*np.cos(de0)*np.cos(ra-ra0)
    rho=np.arccos(np.clip(c,-1,1))
    phi=np.arctan2(np.cos(dec)*np.sin(ra-ra0),np.cos(de0)*np.sin(dec)-np.sin(de0)*np.cos(dec)*np.cos(ra-ra0))  # Positionswinkel N über O
    return rho,phi
sets={}
mc=[]
for name,cl in (("lmc",1),("smc",2)):
    R=load(name,"source_id")
    a=np.array([[fl(r["ra"]),fl(r["dec"]),fl(r["phot_g_mean_mag"]),fl(r["bp_rp"]),fl(r["pmra"]),fl(r["pmdec"]),int(r["source_id"])>>32,int(r["source_id"])&0xffffffff] for r in R])
    ra,dec=a[:,0],a[:,1]
    if cl==1:
        # LMC als geneigte Scheibe: van der Marel & Kallivayalil 2014 (i=26,2°, Knotenlinie 154,5°), D0 = 49,59 kpc (Pietrzyński et al. 2019)
        ra0,de0,D0,inc,th=81.28,-69.78,49590.,math.radians(26.2),math.radians(154.5)
        rho,phi=angsep(ra,dec,ra0,de0)
        d=D0*math.cos(inc)/(math.cos(inc)*np.cos(rho)-math.sin(inc)*np.sin(rho)*np.sin(phi-th))
        # Dicke der Scheibe (Modell): junge/blaue Sterne dünn (σ 0,3 kpc), alte/rote dicker (σ 0,8 kpc); Gaia-Cepheiden zeigen eine dünne Scheibe
        rng=np.random.default_rng(11); sg=np.where(a[:,3]>1.0,800.,300.); d=d+rng.normal(0,1,len(d))*sg
        pm0=(1.85,0.33); keep=rho<np.radians(9.5)
    else:
        # SMC: alle Sterne in der mittleren Entfernung 62,44 kpc (Graczyk et al. 2020)
        # SMC in 3D: Entfernungsebene aus Gaia-Cepheiden (Perioden-Leuchtkraft-Beziehung, an der LMC geeicht, Mittel auf 62,44 kpc nach Graczyk 2020 gesetzt),
        # dazu Tiefe (Modell) mit σ 4,9 kpc, wie aus der Streuung der Cepheiden folgt (Ripepi et al. 2017: ~5 kpc)
        rho,phi=angsep(ra,dec,13.19,-72.83); xw=-np.degrees(rho)*np.sin(phi); yn=np.degrees(rho)*np.cos(phi)
        f=62.44/65.29; rng=np.random.default_rng(12)
        d=1000*f*(65.98+2.02*xw-0.92*yn)+rng.normal(0,4900.,len(a))
        pm0=(0.69,-1.23); keep=rho<np.radians(5)
    keep&=np.hypot(a[:,4]-pm0[0],a[:,5]-pm0[1])<(0.9 if cl==1 else 0.7)
    a,d=a[keep],d[keep]
    print(name,len(R),"->",len(a))
    p=icrs_scene(a[:,0],a[:,1],d)
    for k in range(len(a)): mc.append((p[k,0],p[k,1],p[k,2],a[k,2],a[k,3],a[k,4],a[k,5],d[k],cl,a[k,6],a[k,7]))
# gemeinsame Grenze in absoluter Helligkeit, hellste NMC Sterne beider Wolken
NMC=int(sys.argv[3]) if len(sys.argv)>3 else 80000
mc.sort(key=lambda r:r[3]-5*math.log10(r[7])+5); mc=mc[:NMC]
print("mc",len(mc),"LMC",sum(r[8]==1 for r in mc),"SMC",sum(r[8]==2 for r in mc),"G-Grenze abs",mc[-1][3]-5*math.log10(mc[-1][7])+5)
cols=[("x","f32"),("y","f32"),("z","f32"),("g","f32"),("bprp","f32"),("pmra","f32"),("pmdec","f32"),("d","f32"),("cloud","f32"),("sid_hi","u32"),("sid_lo","u32")]
sets["mc"]=(mc,cols)
# ---- 2MASS ums Zentrum ----
R=load("gc","tmass_oid")
R0=8178.
a=np.array([[fl(r["ra"]),fl(r["dec"]),fl(r["j_m"]),fl(r["h_m"]),fl(r["ks_m"])] for r in R])
# nur Messungen mit gültigem Ks; nach Helligkeit sortieren, hellste behalten
a=a[np.isfinite(a[:,4])]
# runder Ausschnitt 2,9° um Sgr A* (die Abfrage-Kacheln decken 3° sicher ab)
rho,_=angsep(a[:,0],a[:,1],266.4168,-29.0078); a=a[rho<np.radians(2.9)]; a=a[np.argsort(a[:,4])]
NMAX=int(sys.argv[2]) if len(sys.argv)>2 else 160000
a=a[:NMAX]
print("gc",len(R),"->",len(a),"Ks max",a[-1,4])
p=icrs_scene(a[:,0],a[:,1],np.full(len(a),R0))
ir=[(p[k,0],p[k,1],p[k,2],a[k,4],a[k,2]-a[k,4],a[k,3]-a[k,4]) for k in range(len(a))]
sets["ir"]=(ir,[("x","f32"),("y","f32"),("z","f32"),("ks","f32"),("jk","f32"),("hk","f32")])
meta={}
for k,(rows,cols) in sets.items():
    n=len(rows); buf=b""
    for j,(cn,t) in enumerate(cols):
        arr=np.array([r[j] for r in rows],dtype=np.float32 if t=="f32" else np.uint32); buf+=arr.tobytes()
    open(f"{OUT}/{k}.b64.txt","w").write(base64.b64encode(buf).decode())
    meta[k]={"count":n,"columns":[{"name":c,"type":t} for c,t in cols],"bytes":len(buf)}
json.dump(meta,open(f"{OUT}/meta_extra.json","w"))
print(meta)
