B=https://archive.stsci.edu/hlsps/phangs-jwst/v1p1
for g in ngc0628 ngc1365 ngc1300; do for f in miri:f770w miri:f1130w nircam:f335m; do i=${f%:*}; b=${f#*:}; curl -sS --retry 5 -C - -L -o jwst/${g}_$b.fits $B/$g/hlsp_phangs-jwst_jwst_${i}_${g}_${b}_v1p1_img.fits && echo ok $g $b || echo FAIL $g $b; done; done
