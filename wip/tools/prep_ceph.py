# Gaia-DR3-Cepheiden (vari_cepheid) in LMC und SMC: Entfernung aus Perioden-Leuchtkraft-Beziehung (Wesenheit W=G-1.90(BP-RP)),
# an der LMC-Ebene geeicht (vdM&K 2014, D0=49,59 kpc), SMC-Mittel auf 62,44 kpc (Graczyk 2020). Ausgabe: ceph.b64.txt (x,y,z,logP,cloud)
import csv,sys,json,base64,numpy as np
OUT=sys.argv[1]; CSV=sys.argv[2]
AG=np.array([[-0.0548755604162154,-0.8734370902348850,-0.4838350155487132],[0.4941094278755837,-0.4448296299600112,0.7469822444972189],[-0.8676661490190047,-0.1980763734312015,0.4559837761750669]])
def sc(ra,dec,d):
    ra,dec=np.radians(ra),np.radians(dec); e=np.stack([np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]); g=(AG@e)*d; return np.stack([g[0],g[2],-g[1]],1)
def fl(v):
    try: return float(v)
    except: return np.nan
def rp(ra,de,r0,d0):
    ra,de,r0,d0=map(np.radians,(ra,de,r0,d0)); c=np.sin(de)*np.sin(d0)+np.cos(de)*np.cos(d0)*np.cos(ra-r0); rho=np.arccos(np.clip(c,-1,1))
    return rho,np.arctan2(np.cos(de)*np.sin(ra-r0),np.cos(d0)*np.sin(de)-np.sin(d0)*np.cos(de)*np.cos(ra-r0))
R=[r for r in csv.DictReader(open(CSV)) if r['typ']=='DCEP']
A=[]
for r in R:
    pf,p1=fl(r['pf']),fl(r['p1_o']); P=pf if pf==pf else (p1/0.716 if p1==p1 else np.nan)
    g,bp,rr=fl(r['g']),fl(r['bp']),fl(r['rp'])
    if P==P and g==g and bp==bp and rr==rr: A.append((fl(r['ra']),fl(r['dec']),np.log10(P),g-1.90*(bp-rr)))
A=np.array(A); rl,pl=rp(A[:,0],A[:,1],81.28,-69.78); rs,ps=rp(A[:,0],A[:,1],13.19,-72.83)
isl=(np.degrees(rl)<10)&(rl<rs); iss=(np.degrees(rs)<6)&(rs<rl)
inc,th=np.radians(26.2),np.radians(154.5)
dpl=49590*np.cos(inc)/(np.cos(inc)*np.cos(rl)-np.sin(inc)*np.sin(rl)*np.sin(pl-th))
Wc=A[:,3]-5*np.log10(dpl/49590); ok=isl.copy()
for _ in range(6):
    b,a=np.polyfit(A[ok,2],Wc[ok],1); res=Wc-(a+b*A[:,2]); s=res[ok].std(); ok=isl&(abs(res)<3*s)
dL=dpl*10**(res/5)
dS=10**((A[:,3]-(a+b*A[:,2]))/5)*49590*(62.44/65.29)
m=np.median(dS[iss]); sd=1.4826*np.median(abs(dS[iss]-m)); oks=iss&(abs(dS-m)<3.5*sd)
sel=ok|oks; d=np.where(isl,dL,dS)[sel]; cl=np.where(isl,1,2)[sel]
p=sc(A[sel,0],A[sel,1],d)
rows=np.c_[p,A[sel,2],cl].astype(np.float32)
print('Cepheiden',len(rows),'LMC',(cl==1).sum(),'SMC',(cl==2).sum(),'mittl. Abstand SMC',d[cl==2].mean(),'LMC',d[cl==1].mean())
buf=b''.join(rows[:,j].tobytes() for j in range(5))
open(f'{OUT}/ceph.b64.txt','w').write(base64.b64encode(buf).decode())
json.dump({'ceph':{'count':len(rows),'columns':[{'name':n,'type':'f32'} for n in ('x','y','z','logp','cloud')],'bytes':len(buf)}},open(f'{OUT}/meta_ceph.json','w'))
