import sys, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg')
import ehtim as eh, ehtim.scattering.stochastic_optics as so
D='/tmp/claude-0/eht/2022-D02-01/uvfits_norm/'
day, combo, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
p = pd.read_csv(f'/tmp/claude-0/eht/2022-D02-02/eht-imaging/params/eht-imaging_{day}_params.csv').iloc[combo]
def prep(f):
    o = eh.obsdata.load_uvfits(f).avg_coherent(inttime=60)
    if p.syserr > 0: o = o.add_fractional_noise(p.syserr)
    o = o.switch_polrep('stokes')
    nf = 1e-2*p.ref_scale/2.27  # 'dime' Rauschboden
    for k in ['sigma','qsigma','usigma','vsigma']: o.data[k] = np.sqrt(o.data[k]**2+nf**2)
    if p.psd_noise:
        a,u0,b,c = p.psd_a,p.psd_u0,p.psd_b,p.psd_c
        uv = o.unpack('uvdist')['uvdist']
        for k in ['sigma','qsigma','usigma','vsigma']:
            o.data[k] = (o.data[k]**2 + np.abs(a**2*((4./u0)**c/(1.+(4./u0)**(b+c)))**(-1)*(uv/(u0*1e9))**c/(1.+(uv/(u0*1e9))**(b+c))))**0.5
    if p.deblurr: o = so.ScatteringModel().Deblur_obs(o)
    return o.switch_polrep('stokes')
o1 = prep(D+f'ER6_SGRA_2017_{day}_lo_hops_netcal-LMTcal-norm_StokesI.uvfits')
o2 = prep(D+f'ER6_SGRA_2017_{day}_hi_hops_netcal-LMTcal-norm_StokesI.uvfits')
o2.data['time'] += 0.00002718
obs = o1.copy(); obs.data = np.concatenate([o1.data, o2.data])
res = obs.res(); fov = 150*eh.RADPERUAS
pr = eh.image.make_square(obs, 80, fov).add_tophat(1, p.fwhm*eh.RADPERUAS/2.).blur_circ(res)
im = eh.imager.Imager(obs, pr, prior_im=pr, flux=1,
    data_term={'amp':p.amp,'cphase':1,'logcamp':1},
    reg_term={'simple':p.simple,'tv':p.tv,'tv2':p.tv2,'flux':1},
    maxit=500, norm_reg=True, epsilon_tv=1e-10, ttype='fast', stop=1e-6)
for i in range(5):
    im.make_image_I(show_updates=False); im.init_next = im.out_last().blur_circ(res)
im.out_last().save_fits(out)
