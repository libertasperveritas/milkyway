import sys
sys.path.insert(0,'/home/user/milkyway/wip/tools')
import tap, os
k=int(sys.argv[1]); out=f'/tmp/claude-0/ds/dust/h{k:03d}.csv'
if os.path.exists(out): sys.exit(0)
a=k*2**55; b=(k+1)*2**55
q=f"""SELECT source_id/562949953421312 AS hp5, CAST(distance_gspphot/100 AS INTEGER) AS db, COUNT(*) AS n, AVG(ag_gspphot) AS ag, AVG(ag_gspphot*ag_gspphot) AS ag2
FROM gaiadr3.astrophysical_parameters
WHERE source_id >= {a} AND source_id < {b} AND ag_gspphot IS NOT NULL AND distance_gspphot BETWEEN 50 AND 5000
GROUP BY hp5, db"""
for t in range(3):
    try: tap.run(q,out+'.tmp'); os.rename(out+'.tmp',out); break
    except SystemExit as e: print(k,'fail',str(e)[:100],flush=True)
