# Kosmisches Netz: eigene Rechnung in Zel'dovich-Näherung (ΛCDM-Spektrum, BBKS, Γ=0,21) in einer periodischen Box von 1000 Mpc.
# Keine Messdaten und kein N-Körper-Lauf. Ausgabe: cos.b64.txt (x,y,z,rho), Sonne im Ursprung.
import sys,json,base64,numpy as np
OUT=sys.argv[1]; N=320; L=1000.0; rng=np.random.default_rng(2027)
k1=np.fft.fftfreq(N,d=L/N)*2*np.pi; kx,ky,kz=np.meshgrid(k1,k1,np.fft.rfftfreq(N,d=L/N)*2*np.pi,indexing='ij'); k=np.sqrt(kx**2+ky**2+kz**2); k[0,0,0]=1
q=k/0.21/0.7; T=np.log(1+2.34*q)/(2.34*q)*(1+3.89*q+(16.1*q)**2+(5.46*q)**3+(6.71*q)**4)**-0.25
P=k**0.96*T**2; P[0,0,0]=0
W=np.exp(-0.5*(k*2.2)**2)                       # Glättung 2,2 Mpc
g=(rng.normal(size=k.shape)+1j*rng.normal(size=k.shape))*np.sqrt(P)*W
disp=[np.fft.irfftn(1j*kk/k**2*g,s=(N,N,N)) for kk in (kx,ky,kz)]
s=np.sqrt(np.mean(disp[0]**2+disp[1]**2+disp[2]**2)/3); f=7.5/s; disp=[d*f for d in disp]
ax=(np.arange(N)+0.5)*L/N; X,Y,Z=np.meshgrid(ax,ax,ax,indexing='ij')
pos=[((c+d)%L).astype(np.float32).ravel() for c,d in zip((X,Y,Z),disp)]
del disp,X,Y,Z
cs=L/N; ix=[np.minimum((p/cs).astype(np.int32),N-1) for p in pos]
rho=np.bincount((ix[0]*N+ix[1])*N+ix[2],minlength=N**3).reshape(N,N,N).astype(np.float64)
kk=np.fft.fftfreq(N)*2*np.pi; K2=kk[:,None,None]**2+kk[None,:,None]**2+kk[None,None,:]**2
rho=np.fft.ifftn(np.fft.fftn(rho)*np.exp(-0.5*K2*0.8**2)).real; rho=np.clip(rho,0,None)
r=rho[ix[0],ix[1],ix[2]]
t=np.clip(np.log10(np.maximum(r,1e-3)/0.15)/np.log10(40/0.15),0,1)       # 0 = Leerraum, 1 = Haufenknoten
rad=np.sqrt(((pos[0]-L/2)**2+(pos[1]-L/2)**2+(pos[2]-L/2)**2))
rng2=np.random.default_rng(5); keep=(rng2.random(len(t))<np.clip(0.0030+0.09*t**2.2,0,1))&(rad<L/2)
P3=np.stack(pos,1); r=t
w=None
print('Teilchen',len(t),'behalten',keep.sum())
sel=np.where(keep)[0]
if len(sel)>450000: sel=rng.choice(sel,450000,replace=False)
c=P3[sel]-L/2   # Sonne in der Mitte
c=c*1e6        # Mpc -> pc
rr=r[sel]
arr=np.c_[c[:,0],c[:,2],-c[:,1],rr].astype(np.float32)
buf=b''.join(arr[:,j].tobytes() for j in range(4))
open(f'{OUT}/cos.b64.txt','w').write(base64.b64encode(buf).decode())
m=json.load(open(f'{OUT}/meta.json')); m['cos']={'count':len(arr),'columns':[{'name':n,'type':'f32'} for n in ('x','y','z','rho')],'bytes':len(buf)}; json.dump(m,open(f'{OUT}/meta.json','w'))
print(len(arr),len(buf))
