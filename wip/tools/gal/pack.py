# Sterne -> kompaktes Scheibenformat: int16 u, int16 v (in step pc), u8 Helligkeit, u8 Farbe (je 6 Byte)
import numpy as np, glob, csv, base64, json
rng=np.random.default_rng(7)
def vec(ra,de):
    ra,de=np.radians(ra),np.radians(de); return np.stack([np.cos(de)*np.cos(ra),np.cos(de)*np.sin(ra),np.sin(de)],-1)
def sky(ra,de):  # Nord- und Ost-Einheitsvektor am Himmel
    ra,de=np.radians(ra),np.radians(de)
    N=np.array([-np.sin(de)*np.cos(ra),-np.sin(de)*np.sin(ra),np.cos(de)]); E=np.array([-np.sin(ra),np.cos(ra),0.]); return N,E
def disk(ra0,de0,D0,a_pa,near_pa,inc):
    n0=vec(ra0,de0); N,E=sky(ra0,de0); P=lambda pa: np.cos(np.radians(pa))*N+np.sin(np.radians(pa))*E
    a=P(a_pa); m=P(near_pa); i=np.radians(inc)
    b=np.cos(i)*m-np.sin(i)*n0   # in der Scheibe, zur nahen Seite
    c=np.cross(a,b); return n0*D0,a,b,c
def project(ra,de,C,a,b,c):
    n=vec(ra,de); t=(C@c)/(n@c); P=n*t[:,None]-C; return P@a,P@b
def save(name,u,v,br,col,step,head):
    ok=(np.abs(u)<32000*step)&(np.abs(v)<32000*step); u,v,br,col=u[ok],v[ok],br[ok],col[ok]
    o=rng.permutation(len(u)); n=len(u)
    buf=np.round(u[o]/step).astype('<i2').tobytes()+np.round(v[o]/step).astype('<i2').tobytes()+br[o].astype('u1').tobytes()+col[o].astype('u1').tobytes()
    open(name+'.b64.txt','w').write(base64.b64encode(buf).decode())
    head.update(count=n,step=step); json.dump(head,open(name+'.json','w')); print(name,n,len(buf)/1e6,'MB', {k:head[k] for k in head if k!='count'})
def rank(x,gamma=1.0):  # hellste = 255
    r=np.empty(len(x)); r[np.argsort(-x,kind='stable')]=np.linspace(0,1,len(x)); return np.round(255*r**gamma)
def head(ra,de,D,C,a,b,c): return dict(ra=ra,dec=de,dist=D,a=a.tolist(),b=b.tolist(),c=c.tolist())
# ---- Große Magellansche Wolke (Gaia DR3) ----
rows=[]
for f in ('lmc1.csv','lmc3.csv','lmc5.csv'):
    rows.append(np.genfromtxt(f,delimiter=',',skip_header=1,filling_values=np.nan))
R=np.concatenate(rows); ra,de,g,bprp=R.T
ra0,de0,D0,inc,th=81.28,-69.78,49590.,26.2,154.5
# Ebene wie in prep_mc_ir.py (van der Marel & Kallivayalil 2014)
def lmc_d(ra,de):
    r,d,r0,d0=map(np.radians,(ra,de,ra0,de0))
    rho=np.arccos(np.clip(np.sin(d)*np.sin(d0)+np.cos(d)*np.cos(d0)*np.cos(r-r0),-1,1))
    phi=np.arctan2(np.cos(d)*np.sin(r-r0),np.cos(d0)*np.sin(d)-np.sin(d0)*np.cos(d)*np.cos(r-r0))
    i,t=np.radians(inc),np.radians(th)
    return D0*np.cos(i)/(np.cos(i)*np.cos(rho)-np.sin(i)*np.sin(rho)*np.sin(phi-t))
C=vec(ra0,de0)*D0; P=vec(ra,de)*lmc_d(ra,de)[:,None]-C
_,_,Vt=np.linalg.svd(P[::100],full_matrices=False); a,b,c=Vt
if c@vec(ra0,de0)>0: c=-c
b=np.cross(c,a)
col=np.clip(np.nan_to_num(bprp,nan=0.9)/2.4,0,1)*255
save('gal_lmc',P@a,P@b,rank(-g,0.9),np.round(col),0.5,head(ra0,de0,D0,C,a,b,c))
# ---- Andromeda (Hubble PHAT + PHAST) ----
A=np.load('phat.npy'); B=np.load('phast.npy')
A[:,0]-=2.21e-5; A[:,1]-=1.67e-5   # Angleich PHAT an PHAST (README PHAST)
tot=2_000_000; wa=len(A)*137852215/6000000; wb=len(B)*12; na=int(tot*wa/(wa+wb)); nb=tot-na
S=np.concatenate([A[rng.choice(len(A),na,replace=False)],B[rng.choice(len(B),nb,replace=False)]])
ra,de,m475,m814=S.T; ok=(m814<30)&(m475<32)&np.isfinite(m814); ra,de,m475,m814=ra[ok],de[ok],m475[ok],m814[ok]
ra0,de0,D=10.6847,41.2690,776000.
C,a,b,c=disk(ra0,de0,D,37.7,307.7,77.0)
u,v=project(ra,de,C,a,b,c)
# Rand des Hubble-Gebiets weich auslaufen lassen (sonst Sägezahnkante)
from scipy.ndimage import gaussian_filter, binary_closing
H,xe,ye=np.histogram2d(u,v,bins=(360,360),range=[[-27000,27000],[-27000,27000]])
M=gaussian_filter(binary_closing(H>0,iterations=2).astype(float),6)
iu=np.clip(((u+27000)/150).astype(int),0,359); iv=np.clip(((v+27000)/150).astype(int),0,359)
keep=rng.random(len(u))<np.clip((M[iu,iv]-0.45)/0.5,0,1)**1.3
# Ueberlappung PHAT/PHAST nicht doppelt zaehlen
isb=(np.arange(len(S))>=na)[ok]
Ha=np.histogram2d(u[~isb],v[~isb],bins=(360,360),range=[[-27000,27000],[-27000,27000]])[0]
Pa=gaussian_filter(binary_closing(Ha>2,iterations=1).astype(float),1.0)
keep&=~(isb&(rng.random(len(u))<Pa[iu,iv]))
# Raender zusaetzlich verwischen
sig=np.clip(1-M[iu,iv],0,1)*900+35
u=u+rng.normal(0,1,len(u))*sig; v=v+rng.normal(0,1,len(v))*sig
u,v,m475,m814=u[keep],v[keep],m475[keep],m814[keep]
col=np.clip((m475-m814-0.2)/3.2,0,1)*255
save('gal_m31',u,v,rank(-m814,1.0),np.round(col),1.0,head(ra0,de0,D,C,a,b,c))
print('PHAT',na,'PHAST',nb,'u',np.percentile(u,[0,1,50,99,100]),'v',np.percentile(v,[1,50,99]))
