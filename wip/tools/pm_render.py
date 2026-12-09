# Bild aus PM-Lauf (pm3d.py): dünne Scheibe, adaptive Glättung je Teilchen (SPH-artig, ~32 Nachbarn),
# Helligkeit = log Dichte, Farbe = Geschwindigkeitsstreuung (wie bei Springels Millennium-Bildern üblich).
# Eigene Rechnung, Modell.  python3 pm_render.py X.npy P.npy L cx cy cz W H THICK PXW OUT.png [Gamma] [Label]
import sys, numpy as np
from scipy.ndimage import gaussian_filter, uniform_filter
from PIL import Image, ImageDraw, ImageFont
from numba import njit
a = sys.argv
Xf, Pf, L, cx, cy, cz, Wd, Ht, TH, PXW, OUT = a[1], a[2], *map(float, a[3:10]), int(a[10]), a[11]
GAM = float(a[12]) if len(a) > 12 else 1.0
LABEL = a[13] if len(a) > 13 else ''
X = np.load(Xf, mmap_mode='r'); P = np.load(Pf, mmap_mode='r')
# Scheibe auswählen (periodisch), blockweise
sel_x = []; sel_v = []
B = 8_000_000
MG = max(0.06 * Wd, min(2.0, Wd))   # Rand, der nach dem Glätten abgeschnitten wird
Wd0, Ht0 = Wd, Ht
def wrap(d): return (d + L / 2) % L - L / 2
for s in range(0, X.shape[0], B):
    x = np.asarray(X[s:s + B]); dx = wrap(x[:, 0] - cx); dy = wrap(x[:, 1] - cy); dz = wrap(x[:, 2] - cz)
    mz = np.abs(dz) < TH / 2; pv = np.asarray(P[s:s + B])
    for sx in (-L, 0, L):          # periodische Bilder, falls der Ausschnitt fast die ganze Box zeigt
        for sy in (-L, 0, L):
            ex = dx + sx; ey = dy + sy
            m = mz & (np.abs(ex) < Wd / 2 + MG) & (np.abs(ey) < Ht / 2 + MG)
            if m.any():
                sel_x.append(np.stack([ex[m] + Wd / 2 + MG, ey[m] + Ht / 2 + MG, dz[m]], 1)); sel_v.append(pv[m])
x = np.concatenate(sel_x); v = np.concatenate(sel_v); del sel_x, sel_v
Wd += 2 * MG; Ht += 2 * MG
n = len(x); print('Teilchen in Scheibe', n, flush=True)
pix = Wd0 / PXW; PXW = int(round(Wd / pix)); PXH = int(round(Ht / pix)); CUT = int(round(MG / pix))
# lokale 3D-Dichte: Zählung im feinen Gitter, dann Kugelradius mit ~NNGB Nachbarn
c3 = max(pix * 2, Wd / 1200, TH / 150)
nz = max(1, int(np.ceil(TH / c3)))
gx, gy = int(np.ceil(Wd / c3)) + 1, int(np.ceil(Ht / c3)) + 1
idx = np.stack([np.clip(((x[:, 0]) / c3).astype(int), 0, gx - 1), np.clip(((x[:, 1]) / c3).astype(int), 0, gy - 1),
                np.clip(((x[:, 2] + TH / 2) / c3).astype(int), 0, nz - 1)], 1)
H3 = np.zeros((gx, gy, nz), np.float32); np.add.at(H3, (idx[:, 0], idx[:, 1], idx[:, 2]), 1)
NNGB = int(sys.argv[14]) if len(sys.argv) > 14 else 48
hs = np.zeros(n, np.float32); need = np.ones(n, bool)
for r in (1, 2, 3, 5, 8, 13, 21, 34, 55):   # Würfel mit Kantenlänge (2r+1) Zellen
    if not need.any(): break
    S = uniform_filter(H3, size=(2 * r + 1, 2 * r + 1, min(2 * r + 1, 2 * (nz // 2) + 1)), mode='constant') * (2 * r + 1)**2 * min(2 * r + 1, 2 * (nz // 2) + 1)
    cnt = S[idx[:, 0], idx[:, 1], idx[:, 2]]
    ok = need & (cnt >= NNGB)
    vol = (2 * r + 1)**2 * min(2 * r + 1, 2 * (nz // 2) + 1) * c3**3
    hs[ok] = (vol * NNGB / cnt[ok] * 3 / (4 * np.pi))**(1 / 3); need &= ~ok
hs[need] = (( (2 * 55 + 1)**2 * nz * c3**3) * NNGB / np.maximum(1, cnt[need]) * 3 / (4 * np.pi))**(1 / 3)
hp = np.clip(hs / pix * 0.55, 0.6, PXW * 0.5)   # Gauß-Sigma in Pixeln
print('Glättung px: min/median/max', hp.min(), np.median(hp), hp.max(), flush=True)
# Geschwindigkeit (Impuls) relativ: Streuung lokal
u = x[:, 0] / pix; w = x[:, 1] / pix
@njit
def dep(u, w, val, img):
    for i in range(u.shape[0]):
        a_ = u[i] - 0.5; b_ = w[i] - 0.5; i0 = int(np.floor(a_)); j0 = int(np.floor(b_)); fa = a_ - i0; fb = b_ - j0
        for oi in range(2):
            for oj in range(2):
                ii = i0 + oi; jj = j0 + oj
                if 0 <= ii < img.shape[1] and 0 <= jj < img.shape[0]:
                    img[jj, ii] += val[i] * (fa if oi else 1 - fa) * (fb if oj else 1 - fb)
lb = np.geomspace(0.6, max(400, PXW * 0.5), 34)
bins = np.digitize(hp, lb)
rho = np.zeros((PXH, PXW), np.float64); s1 = np.zeros_like(rho); s2 = np.zeros_like(rho)
vm = v - v.mean(0); v2 = (vm**2).sum(1)
for b in np.unique(bins):
    m = bins == b; sg = float(np.median(hp[m]))
    for arr, val in ((rho, np.ones(m.sum())), (s2, v2[m])):
        t = np.zeros_like(rho); dep(u[m], w[m], val.astype(np.float64), t)
        arr += gaussian_filter(t, sg, mode='constant', truncate=3.5)
disp = np.sqrt(s2 / np.maximum(rho, 1e-12))
rho = rho[CUT:-CUT, CUT:-CUT]; disp = disp[CUT:-CUT, CUT:-CUT]; PXH, PXW = rho.shape
np.save(OUT.replace('.png', '_rho.npy'), rho.astype(np.float32))
# Farbe
import os, json
if os.environ.get('GLOBALNORM'):   # Flächendichte relativ zum Mittel der ganzen Box (gleiche Skala über alle Zoomstufen)
    NP = float(os.environ['GLOBALNORM']); sig0 = NP / L**3 * TH * pix * pix
    lr = np.log10(np.maximum(rho, 1e-9) / sig0)
else:
    lr = np.log10(np.maximum(rho, 1e-6) / rho.mean() * (float(os.environ.get('RHOSCALE', '1'))))
if os.environ.get('REF'):
    lo, hi = json.load(open(os.environ['REF']))
else:
    lo, hi = float(np.percentile(lr, 1.0)), float(np.percentile(lr, float(os.environ.get('HIP', '99.97'))))
json.dump([lo, hi], open(OUT.replace('.png', '_scale.json'), 'w'))
t = np.clip((lr - lo) / (hi - lo), 0, 1)**GAM
GL = float(os.environ.get('GLOW', '1'))
t = np.clip(t + GL * 0.45 * gaussian_filter(t**3, PXW / 400) + GL * 0.25 * gaussian_filter(t**2, PXW / 120), 0, 1)   # Glühen um helle Knoten
ld = np.log10(np.maximum(disp, 1e-6)); dlo, dhi = np.percentile(ld[t > 0.25], 2), np.percentile(ld[t > 0.25], 99.5)
cd = np.clip((ld - dlo) / (dhi - dlo), 0, 1)
# Farbskala: tiefes Violett -> Magenta -> Orange -> Gelb -> Weiß (Helligkeit), Streuung verschiebt in Richtung warm
def lut(tt, warm):
    k = np.array([0.0, 0.22, 0.45, 0.65, 0.82, 0.93, 1.0])
    cool = np.array([[10, 5, 30], [48, 26, 104], [112, 48, 160], [190, 76, 178], [240, 128, 160], [255, 208, 150], [255, 250, 228]], float)
    hot = np.array([[8, 4, 22], [52, 20, 88], [140, 40, 130], [215, 80, 110], [250, 150, 70], [255, 225, 120], [255, 252, 230]], float)
    out = np.empty(tt.shape + (3,))
    for c in range(3):
        out[..., c] = np.interp(tt, k, cool[:, c]) * (1 - warm) + np.interp(tt, k, hot[:, c]) * warm
    return out
img = lut(t, cd * 0.85)
im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)[::-1])
if LABEL:
    d = ImageDraw.Draw(im); fs = max(14, PXW // 70)
    try: f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', fs)
    except Exception: f = ImageFont.load_default()
    d.text((fs * 1.5, PXH - fs * 2.2), LABEL, fill=(225, 215, 240), font=f)
im.save(OUT); print('gespeichert', OUT, im.size)
