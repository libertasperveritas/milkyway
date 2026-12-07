import glob, base64, io, numpy as np, ehtim as eh
from PIL import Image
from scipy.ndimage import zoom
fs = sorted(glob.glob('/tmp/claude-0/eht/my/c*.fits')) + ['/tmp/claude-0/eht/my/t0.fits']
ims = [eh.image.load_fits(f) for f in fs]
a = np.mean([i.imvec.reshape(i.ydim, i.xdim) / i.imvec.max() for i in ims], axis=0)
a = zoom(a, 1.6, order=3).clip(0); a /= a.max()
print(len(fs), 'Bilder, FOV µas', ims[0].fovx()/eh.RADPERUAS, a.shape)
im = Image.fromarray((255*a**0.85).astype('uint8'), 'L')
b = io.BytesIO(); im.save(b, 'PNG', optimize=True)
open('/tmp/claude-0/eht/my/eht.b64', 'w').write(base64.b64encode(b.getvalue()).decode())
im.resize((384,384)).save('/tmp/claude-0/eht/my/avg.png'); print(len(b.getvalue()), 'Byte')
