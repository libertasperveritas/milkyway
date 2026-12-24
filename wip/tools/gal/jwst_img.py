import sys,json,numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import map_coordinates,gaussian_filter
from PIL import Image
CEN={'ngc0628':(24.17405,15.78364),'ngc1365':(53.40152,-36.14040),'ngc1300':(49.92085,-19.41126)}
def load(g,b):
    with fits.open('jwst/%s_%s.fits'%(g,b),memmap=True) as h:
        d=np.nan_to_num(h['SCI'].data.astype('f4')); w=WCS(h['SCI'].header)
    valid=d!=0
    return d,valid,w
def scale(w): return np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix)))
for g,(ra0,de0) in CEN.items():
    if not all(__import__('os').path.exists('jwst/%s_%s.fits'%(g,b)) for b in ('f770w','f1130w','f335m')): continue
    data={b:load(g,b) for b in ('f770w','f1130w','f335m')}
    d,val,w=data['f770w']; yy,xx=np.nonzero(val[::8,::8]); ra,de=w.pixel_to_world_values(xx*8,yy*8)
    e=(ra-ra0)*np.cos(np.radians(de0)); n=de-de0; half=float(max(np.percentile(abs(e),99.5),np.percentile(abs(n),99.5)))
    N=1024; t=(np.arange(N)+0.5)/N*2-1
    E,No=np.meshgrid(-t*half,-t*half)    # Osten links, Norden oben
    RA=ra0+E/np.cos(np.radians(de0)); DE=de0+No
    out={}; foot={}
    for b,(d,val,w) in data.items():
        f=max(1,int((2*half/N)/scale(w)))  # erst mitteln, dann abtasten
        ny,nx=(d.shape[0]//f)*f,(d.shape[1]//f)*f
        s=d[:ny,:nx].reshape(ny//f,f,nx//f,f).mean((1,3)); v=val[:ny,:nx].reshape(ny//f,f,nx//f,f).all((1,3))
        x,y=w.world_to_pixel_values(RA,DE); c=[(y-(f-1)/2)/f,(x-(f-1)/2)/f]
        out[b]=map_coordinates(s,c,order=1); foot[b]=map_coordinates(v.astype('f4'),c,order=1)>0.99
    def st(a,m,q=99.3,soft=8.0):
        if g=='ngc1365': q,soft=q-1.0,soft*2.5
        bg=np.percentile(a[m],2); x=np.clip(a-bg,0,None)/(np.percentile(a[m],q)-bg)
        return np.clip(np.arcsinh(x*soft)/np.arcsinh(soft),0,1)
    R=st(out['f1130w'],foot['f1130w']); G=st(out['f770w'],foot['f770w']); B=st(out['f335m'],foot['f335m'],99.0,12.0)
    B=np.where(foot['f335m'],B,G*0.55)
    rgb=np.stack([np.clip(R*1.05+0.25*B*0,0,1),np.clip(0.55*G+0.3*B,0,1),np.clip(0.85*B+0.12*G,0,1)],-1)
    fm=gaussian_filter((foot['f770w']&foot['f1130w']).astype('f4'),28); fade=np.clip((fm-0.5)*2,0,1)**1.3
    rr=np.hypot(E,No)/half; fade*=np.clip((1.05-rr)/0.3,0,1)
    im=(np.clip(rgb*fade[...,None],0,1)**1.05*255).astype('u1')
    Image.fromarray(im).save('gal_%s.jpg'%g,quality=86); Image.fromarray((np.clip((fm-0.5)*2,0,1)*255).astype('u1')).resize((256,256)).save('gal_%s_m.jpg'%g,quality=80); json.dump({'half':half},open('gal_%s.json'%g,'w'))
    print(g,'half arcmin',half*60)
