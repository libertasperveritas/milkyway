# Bild des kosmischen Netzes: eigene Zel'dovich-Rechnung (Modell, kein N-Körper-Lauf, keine Messung), Scheibe projiziert, Farbskala dunkelblau→violett→orange→gelbweiß.
import sys, numpy as np, json, base64, os
from PIL import Image, ImageDraw, ImageFont
OUT = sys.argv[1]; N = 448; L = 250.0; rng = np.random.default_rng(20261208)
k1 = np.fft.fftfreq(N, d=L / N) * 2 * np.pi; kz1 = np.fft.rfftfreq(N, d=L / N) * 2 * np.pi
kx, ky, kz = np.meshgrid(k1, k1, kz1, indexing='ij'); k = np.sqrt(kx**2 + ky**2 + kz**2); k[0, 0, 0] = 1
q = k / 0.21 / 0.7; T = np.log(1 + 2.34 * q) / (2.34 * q) * (1 + 3.89 * q + (16.1 * q)**2 + (5.46 * q)**3 + (6.71 * q)**4)**-0.25
P = k**0.96 * T**2; P[0, 0, 0] = 0; W = np.exp(-0.5 * (k * 0.35)**2)
g = (rng.normal(size=k.shape) + 1j * rng.normal(size=k.shape)) * np.sqrt(P) * W
slabN = int(N * 0.10)
ax = (np.arange(N) + 0.5) * L / N
H = np.zeros((800, 600))   # x: 250 Mpc, y: 187,5 Mpc
pos_all = []
disp = [np.fft.irfftn(1j * kk / k**2 * g, s=(N, N, N)).astype(np.float32) for kk in (kx, ky, kz)]
del g
s = np.sqrt(np.mean(disp[0]**2 + disp[1]**2 + disp[2]**2) / 3); f = 17.0 / s; disp = [d * f for d in disp]
# Scheibe: z-Index 0..slabN am Gitter; verschobene Positionen projizieren auf x,y
Xg = ax[:, None, None].astype(np.float32); Yg = ax[None, :, None].astype(np.float32)
for iz in range(0, N):
    # Teilchen der Gitterebenen iz, deren verschobene z im Intervall [0, 40) liegt
    zz = (ax[iz] + disp[2][:, :, iz]) % L
    m = zz < 8.0
    if not m.any(): continue
    x = ((Xg[:, :, 0] + disp[0][:, :, iz]) % L)[m]; y = ((Yg[:, :, 0] + disp[1][:, :, iz]) % L)[m]
    h, _, _ = np.histogram2d(x, y * (L / L), bins=[800, 800], range=[[0, L], [0, L]]); H += h[:, :600]
D = H.T[::-1]                     # Zeilen = y
from numpy.fft import fft2, ifft2
def blur(a, s):
    kx_ = np.fft.fftfreq(a.shape[1])[None, :] * 2 * np.pi; ky_ = np.fft.fftfreq(a.shape[0])[:, None] * 2 * np.pi
    return ifft2(fft2(a) * np.exp(-0.5 * (kx_**2 + ky_**2) * s * s)).real
D = np.clip(blur(D, 0.8), 0, None)
v = np.log10(D + 1.0); v = v + 1.1 * (v - blur(v, 6.0)); lo, hi = np.percentile(v, 1), np.percentile(v, 99.9); t = np.clip((v - lo) / (hi - lo), 0, 1) ** 1.15
stops = [(0.0, (6, 4, 28)), (0.25, (36, 14, 96)), (0.5, (112, 32, 134)), (0.72, (212, 70, 110)), (0.88, (252, 150, 70)), (1.0, (255, 245, 190))]
xs = [a for a, _ in stops]; img = np.zeros(t.shape + (3,))
for c in range(3): img[..., c] = np.interp(t, xs, [col[c] for _, col in stops])
im = Image.fromarray(img.astype(np.uint8)).convert('RGB').resize((1600, 1200), Image.LANCZOS); d = ImageDraw.Draw(im)
try: fnt = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 26)
except Exception: fnt = ImageFont.load_default()
bar = int(1600 * 50 / 250); y0 = 1120; d.line([(60, y0), (60 + bar, y0)], fill=(255, 255, 255), width=4); d.line([(60, y0 - 10), (60, y0 + 10)], fill=(255, 255, 255), width=4); d.line([(60 + bar, y0 - 10), (60 + bar, y0 + 10)], fill=(255, 255, 255), width=4)
d.text((60, y0 - 44), '50 Mpc ≈ 163 Mio. Lichtjahre', fill=(255, 255, 255), font=fnt)
d.text((60, 1150), 'Simulation (Modell), keine Messung', fill=(220, 220, 255), font=fnt)
im.save(f'{OUT}/cosimg.jpg', quality=86); im.save('/home/user/shots/cosimg_preview.png')
buf = open(f'{OUT}/cosimg.jpg', 'rb').read(); open(f'{OUT}/cosimg.b64.txt', 'w').write(base64.b64encode(buf).decode())
m = json.load(open(f'{OUT}/meta.json')); m['cosimg'] = {'count': 0, 'columns': [], 'bytes': len(buf), 'raw': True}; json.dump(m, open(f'{OUT}/meta.json', 'w')); print(len(buf))
