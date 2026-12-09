import numpy as np, sys
from PIL import Image
W,H = int(sys.argv[1]), int(sys.argv[2]); out=sys.argv[3]
inc = np.radians(float(sys.argv[4]) if len(sys.argv)>4 else 30.0)
Rcam = float(sys.argv[5]) if len(sys.argv)>5 else 20.0
fov = np.radians(float(sys.argv[6]) if len(sys.argv)>6 else 55.0)
TT = float(sys.argv[7]) if len(sys.argv)>7 else 0.0
KEP = 1.0
cam = Rcam*np.array([np.sin(inc),0,np.cos(inc)])
fwd = -cam/np.linalg.norm(cam); up0=np.array([0,0,1.0])
right = np.cross(fwd,up0); right/=np.linalg.norm(right); up=np.cross(right,fwd)
yy,xx = np.mgrid[0:H,0:W]
t = np.tan(fov/2); asp=W/H
px = (2*(xx+0.5)/W-1)*t*asp; py=(1-2*(yy+0.5)/H)*t
d = fwd[None,:]+px.reshape(-1,1)*right[None,:]+py.reshape(-1,1)*up[None,:]
d/=np.linalg.norm(d,axis=1,keepdims=True)
N=d.shape[0]
x=np.repeat(cam[None,:],N,0); v=d.copy()
I=np.zeros(N); idx=np.arange(N)
rng=np.random.default_rng(7)
M=14; ms=rng.integers(1,9,M); pk=rng.uniform(1.5,4.0,M); ph0=rng.uniform(0,2*np.pi,M); am=rng.uniform(0.4,1.0,M)/np.sqrt(ms)
kz=rng.uniform(0.5,2.0,M)
SPIN=-1  # Uhrzeigersinn von oben (Drehimpuls vom Betrachter weg, wie EHT-Bestfit 150 Grad)
ahs = 2.3 + SPIN*11**-1.5*TT
hs = np.array([11*np.cos(ahs),11*np.sin(ahs),0.0])  # Hotspot
def emis(p, dirv):
    r=np.linalg.norm(p,axis=1); R=np.hypot(p[:,0],p[:,1]); z=p[:,2]
    phi=np.arctan2(p[:,1],p[:,0])
    Hh=0.45*R+0.3
    base = r**-3.3*np.exp(-(r/22)**2)*np.exp(-0.5*(z/Hh)**2)
    base *= np.clip((r-2.0)/1.2,0,1)**1.5          # Einstrom verschwindet am Horizont
    OmK = SPIN*KEP*np.maximum(R,2.0)**-1.5
    phi = phi - OmK*TT
    s=np.zeros_like(r)
    for k in range(M):
        s+=am[k]*np.cos(ms[k]*(phi- SPIN*0) + pk[k]*np.log(R+1e-3)*ms[k]*0.5 + kz[k]*z/Hh + ph0[k])
    tur = np.exp(0.9*s/ np.sqrt((am**2).sum()))
    j = base*tur
    # Hotspot
    j += 0.02*np.exp(-np.sum((p-hs)**2,axis=1)/(2*0.8**2))
    # Geschwindigkeit: 70 % Kepler, azimutal
    Om = SPIN*KEP*np.maximum(R,2.0)**-1.5
    vel = np.stack([-p[:,1]*Om, p[:,0]*Om, np.zeros_like(R)],1)
    vv = np.minimum(np.linalg.norm(vel,axis=1),0.95)
    velN = vel/np.maximum(np.linalg.norm(vel,axis=1,keepdims=True),1e-9)*vv[:,None]
    gam=1/np.sqrt(1-vv**2)
    # Photon reist entlang -dirv zum Beobachter
    g = np.sqrt(np.clip(1-2/r,1e-4,1))/(gam*(1+np.sum(velN*dirv,1)))
    return j*np.clip(g,0,3)**3.5
def acc(p,h2):
    r=np.linalg.norm(p,axis=1,keepdims=True); return -1.5*h2[:,None]*p/r**5
h2=np.sum(np.cross(x,v)**2,1)
cap=np.zeros(N,bool)
for it in range(1200):
    r=np.linalg.norm(x,axis=1)
    ds=np.clip(0.06*(r-1.8)*r/ r,0.02,1.2)
    hh=h2
    # RK4 for x''=a, x'=v
    a1=acc(x,hh); x2=x+0.5*ds[:,None]*v; v2=v+0.5*ds[:,None]*a1
    a2=acc(x2,hh); x3=x+0.5*ds[:,None]*v2; v3=v+0.5*ds[:,None]*a2
    a3=acc(x3,hh); x4=x+ds[:,None]*v3; v4=v+ds[:,None]*a3
    a4=acc(x4,hh)
    xn=x+ds[:,None]/6*(v+2*v2+2*v3+v4); vn=v+ds[:,None]/6*(a1+2*a2+2*a3+a4)
    vn/=np.linalg.norm(vn,axis=1,keepdims=True)
    I[idx]+=emis(x2,v2/np.linalg.norm(v2,axis=1,keepdims=True))*ds
    x,v=xn,vn
    r=np.linalg.norm(x,axis=1)
    c = r<2.01
    e = (r>45)&(np.sum(x*v,1)>0)
    cap[idx[c]]=True
    keep=~(c|e)
    x,v,idx,h2=x[keep],v[keep],idx[keep],h2[keep]
    if len(idx)==0: break
print('steps',it,'left',len(idx))
np.save(out+"_cap.npy",cap.reshape(H,W))
import os
if not os.environ.get("KEEPFRONT"): I[cap]=0.0
I=I.reshape(H,W)
np.save(out+'.npy',I)
