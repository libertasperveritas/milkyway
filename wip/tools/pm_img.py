# Bild aus dem PM-Lauf (/tmp/pm_x.npy): dünne Scheibe projizieren, Farbskala dunkelblau→violett→orange→gelbweiß
import sys, numpy as np, json, base64
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]; L = 120.0; SL = float(sys.argv[2]) if len(sys.argv) > 2 else 5.0
x = np.load('/tmp/pm_x.npy'); W, Hh = 640, 480; ext = L * 0.8   # Bildbreite 96 Mpc
def layer(z0, z1, bins=(W, Hh)):
    m = (x[:, 2] >= z0) & (x[:, 2] < z1)
    H, _, _ = np.histogram2d(x[m, 0], x[m, 1], bins=[int(L / ext * W) + 1, int(L / ext * W) + 1], range=[[0, L], [0, L]])
    return H.T[::-1][:Hh, :W].astype(float)
def blur(a, s):
    kx_ = np.fft.fftfreq(a.shape[1])[None, :] * 2 * np.pi; ky_ = np.fft.fftfreq(a.shape[0])[:, None] * 2 * np.pi
    return np.fft.ifft2(np.fft.fft2(a) * np.exp(-0.5 * (kx_**2 + ky_**2) * s * s)).real
def norm(D, sm, un, g=1.0):
    v = np.log10(blur(D, sm) + 1.0); v = v + un * (v - blur(v, 6.0)); lo, hi = np.percentile(v, 0.5), np.percentile(v, 99.9); return np.clip((v - lo) / (hi - lo), 0, 1) ** g
tA = norm(layer(0, 16.0), 0.7, 0.9, 0.75)       # dünne Scheibe: scharfe Fäden
tB = norm(layer(16.0, 60.0), 0.9, 0.6, 1.0)    # dicke Scheibe: dichtes Netz im Hintergrund
t = np.clip(0.3 * tB + 0.8 * tA, 0, 1) ** 0.85; xs = np.zeros(1)
stops = [(0.0, (6, 4, 28)), (0.25, (36, 14, 96)), (0.5, (112, 32, 134)), (0.72, (212, 70, 110)), (0.88, (252, 150, 70)), (1.0, (255, 245, 190))]
xk = [a for a, _ in stops]; img = np.zeros(t.shape + (3,))
for c in range(3): img[..., c] = np.interp(t, xk, [col[c] for _, col in stops])
im = Image.fromarray(img.astype(np.uint8)).convert('RGB').resize((1600, 1200), Image.BICUBIC).filter(ImageFilter.UnsharpMask(radius=2, percent=90, threshold=2))
d = ImageDraw.Draw(im); fnt = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 26)
bar = int(1600 * 20 / ext); y0 = 1120; d.line([(60, y0), (60 + bar, y0)], fill=(255, 255, 255), width=4); d.line([(60, y0 - 10), (60, y0 + 10)], fill=(255, 255, 255), width=4); d.line([(60 + bar, y0 - 10), (60 + bar, y0 + 10)], fill=(255, 255, 255), width=4)
d.text((60, y0 - 44), '20 Mpc ≈ 65 Mio. Lichtjahre', fill=(255, 255, 255), font=fnt); d.text((60, 1150), 'Simulation (Modell), keine Messung', fill=(220, 220, 255), font=fnt)
im.save(f'{OUT}/cosimg.jpg', quality=86); im.save('/home/user/shots/cosimg_preview.png')
buf = open(f'{OUT}/cosimg.jpg', 'rb').read(); open(f'{OUT}/cosimg.b64.txt', 'w').write(base64.b64encode(buf).decode())
m_ = json.load(open(f'{OUT}/meta.json')); m_['cosimg'] = {'count': 0, 'columns': [], 'bytes': len(buf), 'raw': True}; json.dump(m_, open(f'{OUT}/meta.json', 'w')); print(len(buf))
