import sys, numpy as np, pandas as pd
d = pd.read_csv(sys.argv[1])
n=len(d); print('Zeilen', n, 'eindeutige IDs', d.source_id.nunique())
dist = 1000/d.parallax
print('Entfernung pc min/median/max', round(dist.min(),2), round(dist.median(),1), round(dist.max(),1))
print('naechste 5:', [(r.source_id, round(1000/r.parallax*3.26156,2), r.hip, r.phot_g_mean_mag) for r in d.nsmallest(5,'dist' if 'dist' in d else 'source_id').itertuples()][:0])
d['dly']=dist*3.26156
for r in d.nsmallest(8,'dly').itertuples(): print('  ', round(r.dly,2),'Lj  G=',r.phot_g_mean_mag,' hip=',r.hip)
for lim in [10,25,50,100,150,200]: print(f'bis {lim} Lj:', int((d.dly<=lim).sum()))
print('mit Radialgeschw.', int(d.radial_velocity.notna().sum()))
print('mit Teff', int(d.teff_gspphot.notna().sum()))
print('mit HIP', int(d.hip.notna().sum()))
print('G min/max', d.phot_g_mean_mag.min(), d.phot_g_mean_mag.max())
print('mit blossem Auge (G<6)', int((d.phot_g_mean_mag<6).sum()), ' G<4:', int((d.phot_g_mean_mag<4).sum()))
M = d.phot_g_mean_mag + 5*np.log10(d.parallax) - 10; c=d.bp_rp
ms = np.where(c<=1.5, 1+4.4*c, 7.6+2.2*(c-1.5))
wd = (M>ms+4)&(c<1.6); gi=(M<ms-2.5)&(c>0.7)
print('Weisse Zwerge ~', int(wd.sum()), ' Riesen ~', int(gi.sum()), ' Hauptreihe ~', int(n-wd.sum()-gi.sum()))
def spec(t): return 'O' if t>=30000 else 'B' if t>=10000 else 'A' if t>=7500 else 'F' if t>=6000 else 'G' if t>=5200 else 'K' if t>=3700 else 'M'
th=0.4929+0.5092*c-0.0353*c*c; T=np.where(d.teff_gspphot.notna(), d.teff_gspphot, np.clip(5040/np.maximum(th,0.12),2300,40000))
print(pd.Series([spec(t) for t in T]).value_counts().to_dict())
hips=set(d.hip.dropna().astype(int))
want={32349:'Sirius',71683:'aCen A',71681:'aCen B',70890:'Proxima',37279:'Prokyon',91262:'Wega',69673:'Arktur',24608:'Kapella',97649:'Atair',21421:'Aldebaran',37826:'Pollux',113368:'Fomalhaut',49669:'Regulus',36850:'Kastor',87937:'Barnard',8102:'Tau Ceti',16537:'Eps Eri',54061:'Dubhe',53910:'Merak',58001:'Phekda',59774:'Megrez',62956:'Alioth',65378:'Mizar',67301:'Alkaid'}
print('vorhanden:', [v for k,v in want.items() if k in hips]); print('fehlen:', [v for k,v in want.items() if k not in hips])
print('Dateigroesse binaer ca MB', round(n*12*4/1e6,1))
