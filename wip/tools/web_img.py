# Endbild aus der 2D-Zel'dovich-Karte (/tmp/web2d.npy): Farbskala dunkelblau→violett→orange→gelbweiß
import sys, numpy as np, json, base64
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]
H = np.load('/tmp/web2d.npy').astype(float)[:, :]      # 2048x2048
H = H[:, :1536].T[:1536, :2048] if H.shape[1] >= 1536 else H
H = np.load('/tmp/web2d.npy').astype(float); H = H[:2048, :1536].T    # 1536 Zeilen x 2048 Spalten
def blur(a, s):
    kx = np.fft.fftfreq(a.shape[1])[None, :] * 2 * np.pi; ky = np.fft.fftfreq(a.shape[0])[:, None] * 2 * np.pi
    return np.fft.ifft2(np.fft.fft2(a) * np.exp(-0.5 * (kx**2 + ky**2) * s * s)).real
def nrm(v, p0, p1): lo, hi = np.percentile(v, p0), np.percentile(v, p1); return np.clip((v - lo) / (hi - lo), 0, 1)
fine = nrm(np.log10(blur(H, 0.8) + 1.0), 2, 99.7)
mid = nrm(np.log10(blur(H, 4.0) + 0.5), 5, 99.9)
glow = nrm(blur(H, 7.0), 30, 99.95) ** 1.6
t = np.clip(0.62 * fine + 0.42 * mid + 0.32 * glow, 0, 1) ** 0.8
stops = [(0.0, (22, 12, 70)), (0.22, (62, 26, 128)), (0.45, (112, 36, 140)), (0.68, (206, 66, 118)), (0.86, (252, 150, 78)), (1.0, (255, 246, 196))]
xk = [a for a, _ in stops]; img = np.zeros(t.shape + (3,))
for c in range(3): img[..., c] = np.interp(t, xk, [col[c] for _, col in stops])
im = Image.fromarray(img.astype(np.uint8)).convert('RGB').resize((1600, 1200), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.5, percent=60, threshold=2))
d = ImageDraw.Draw(im); fnt = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 26)
d.text((50, 1146), 'Simulation (Modell), keine Messung', fill=(230, 225, 255), font=fnt)
im.save(f'{OUT}/cosimg.jpg', quality=88); im.save('/home/user/shots/cosimg_preview.png')
buf = open(f'{OUT}/cosimg.jpg', 'rb').read(); open(f'{OUT}/cosimg.b64.txt', 'w').write(base64.b64encode(buf).decode())
m = json.load(open(f'{OUT}/meta.json')); m['cosimg'] = {'count': 0, 'columns': [], 'bytes': len(buf), 'raw': True}; json.dump(m, open(f'{OUT}/meta.json', 'w')); print(len(buf))
