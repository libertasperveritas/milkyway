import sys, numpy as np, pandas as pd
d = pd.read_csv(sys.argv[1])
ra0, de0 = np.radians(66.7), np.radians(15.9)
ra, de = np.radians(d.ra), np.radians(d.dec)
sep = np.degrees(np.arccos(np.clip(np.sin(de)*np.sin(de0)+np.cos(de)*np.cos(de0)*np.cos(ra-ra0),-1,1)))
dist = 1000/d.parallax
# 3D positions (pc)
x=dist*np.cos(de)*np.cos(ra); y=dist*np.cos(de)*np.sin(ra); z=dist*np.sin(de)
c0=47.5*np.array([np.cos(de0)*np.cos(ra0),np.cos(de0)*np.sin(ra0),np.sin(de0)])
r3=np.sqrt((x-c0[0])**2+(y-c0[1])**2+(z-c0[2])**2)
# space velocity from pm + rv (km/s), compare to Hyades mean (-6.3, 45.2, 5.3) in equatorial xyz approx
va=4.74047*d.pmra/d.parallax; vd=4.74047*d.pmdec/d.parallax
ex,ey,ez=np.cos(de)*np.cos(ra),np.cos(de)*np.sin(ra),np.sin(de)
cand=(r3<15)
pm_ok=(d.pmra.between(40,160))&(d.pmdec.between(-80,10))
mem=cand&pm_ok
print('Kandidaten im 15-pc-Kugelraum', int(cand.sum()), ' davon passende Bewegung', int(mem.sum()))
print('Kern (r<3 pc)', int((mem&(r3<3)).sum()), ' bis 10 pc', int((mem&(r3<10)).sum()))
print('Entfernung Lj median', round(float(dist[mem].median()*3.26156),1), ' Tiefe 10-90%', np.round(np.percentile(dist[mem]*3.26156,[10,90]),1))
print('Hellste G', d.phot_g_mean_mag[mem].nsmallest(5).round(2).tolist(), ' HIP', d.hip[mem].notna().sum())
print('mit RV', int(d.radial_velocity[mem].notna().sum()))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(1,2,figsize=(13,5.6),facecolor='#04060c')
for a in ax: a.set_facecolor('#04060c'); a.tick_params(colors='#8f9ab4'); [s.set_color('#31406a') for s in a.spines.values()]
bg=(sep<25)&~mem
a=ax[0]; a.scatter(d.ra[bg],d.dec[bg],s=2,c='#55607a',lw=0); a.scatter(d.ra[mem],d.dec[mem],s=6,c='#ffc46b',lw=0)
a.quiver(d.ra[mem][::2],d.dec[mem][::2],d.pmra[mem][::2],d.pmdec[mem][::2],color='#ffc46b',alpha=.5,scale=3000,width=.002)
a.quiver(d.ra[bg][::6],d.dec[bg][::6],d.pmra[bg][::6],d.pmdec[bg][::6],color='#8f9ab4',alpha=.35,scale=3000,width=.0015)
a.invert_xaxis(); a.set_title('Himmel: Hyaden (gelb) und Umgebung, Pfeile = Bewegung',color='#e4e8f3'); a.set_xlabel('Rektaszension °',color='#8f9ab4'); a.set_ylabel('Deklination °',color='#8f9ab4')
a=ax[1]; X=dist*3.26156
a.scatter(d.ra[bg],X[bg],s=2,c='#55607a',lw=0); a.scatter(d.ra[mem],X[mem],s=6,c='#ffc46b',lw=0)
a.invert_xaxis(); a.set_ylim(0,220); a.set_title('Seitenansicht: Entfernung von der Sonne',color='#e4e8f3'); a.set_xlabel('Rektaszension °',color='#8f9ab4'); a.set_ylabel('Lichtjahre',color='#8f9ab4')
plt.tight_layout(); plt.savefig(sys.argv[2],dpi=110,facecolor='#04060c')
