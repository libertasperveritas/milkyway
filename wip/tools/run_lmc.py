import sys;sys.path.insert(0,"/home/user/tools");import tiles
D="/home/user/data"
Q="SELECT source_id,ra,dec,phot_g_mean_mag,bp_rp,pmra,pmdec FROM gaiadr3.gaia_source_lite WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({ra},{dec},{r})) AND phot_g_mean_mag<{g} AND parallax_over_error<5 AND pmra BETWEEN {a1} AND {a2} AND pmdec BETWEEN {b1} AND {b2}"
which=sys.argv[1]
if which=="lmc":tiles.main("lmc",Q.replace("{g}","17").replace("{a1}","0.6").replace("{a2}","3.1").replace("{b1}","-0.9").replace("{b2}","1.6"),80.89,-69.76,8.5,1.2,D)
if which=="smc":tiles.main("smc",Q.replace("{g}","17.5").replace("{a1}","0.0").replace("{a2}","1.5").replace("{b1}","-2.0").replace("{b2}","-0.5"),13.19,-72.83,4.5,1.2,D)
if which=="gc":tiles.main("gc","SELECT tmass_oid,ra,dec,j_m,h_m,ks_m FROM gaiadr1.tmass_original_valid WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({ra},{dec},{r})) AND ks_m<10",266.4168,-29.0078,3.0,1.0,D)
