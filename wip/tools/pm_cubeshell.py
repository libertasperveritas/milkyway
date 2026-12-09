# Würfelpanorama aus einer dünnen Kugelschale um den Beobachter: Teilchen mit RMIN < r < RMAX werden auf die
# Würfelseiten projiziert (gnomonisch, je Seite mit Rand, damit Splats über die Kanten laufen), adaptive Gauß-Splats
# (~48 Nachbarn), Helligkeit log Dichte mit Deckel, Farbe aus Geschwindigkeitsstreuung wie pm_render.py. Modell.
# python3 pm_cubeshell.py X.npy P.npy L ox oy oz RMIN RMAX FACEPX OUTPREFIX
import sys, os, json, numpy as np
from numba import njit
from scipy.ndimage import gaussian_filter, zoom
from PIL import Image
a = sys.argv
Xf, Pf, L = a[1], a[2], float(a[3]); O = np.array(list(map(float, a[4:7]))); RMIN, RMAX = float(a[7]), float(a[8])
FP = int(a[9]); OUT = a[10]
HIP = float(os.environ.get('HIP', '99.6')); GAM = float(os.environ.get('GAM', '0.9')); NNGB = int(os.environ.get('NNGB', '48'))
LOP = float(os.environ.get('LOP', '1.0')); SIGF = float(os.environ.get('SIGF', '0.55')); GLOW = float(os.environ.get('GLOW', '0.3'))
X = np.load(Xf, mmap_mode='r'); P = np.load(Pf, mmap_mode='r'); NP = X.shape[0]

# lokale Dichte aus Gitter (ganze Box), für Glättungslängen
NG = 768
@njit
def cic(X, NG, L, rho):
    s = NG / L
    for n in range(X.shape[0]):
        x = X[n, 0] * s - 0.5; y = X[n, 1] * s - 0.5; z = X[n, 2] * s - 0.5
        i = int(np.floor(x)); j = int(np.floor(y)); k = int(np.floor(z)); dx = x - i; dy = y - j; dz = z - k
        for oi in range(2):
            wx = dx if oi else 1 - dx
            for oj in range(2):
                wy = dy if oj else 1 - dy
                for ok in range(2):
                    rho[(i + oi) % NG, (j + oj) % NG, (k + ok) % NG] += wx * wy * (dz if ok else 1 - dz)
rho3 = np.zeros((NG, NG, NG), np.float32)
B = 8_000_000
sx = []; sv = []
for s in range(0, NP, B):
    x = np.asarray(X[s:s + B]); cic(x, NG, L, rho3)
    d = (x - O + L / 2) % L - L / 2; r = np.sqrt((d * d).sum(1)); m = (r > RMIN) & (r < RMAX)
    sx.append(d[m]); sv.append(np.asarray(P[s:s + B])[m])
d = np.concatenate(sx); v = np.concatenate(sv); del sx, sv
rho3 = gaussian_filter(rho3, 1.0, mode='wrap'); cell = L / NG
pos = ((d + O) % L / cell).astype(int) % NG
n3 = rho3[pos[:, 0], pos[:, 1], pos[:, 2]] / cell**3; del rho3
h = (NNGB / (4 / 3 * np.pi * np.maximum(n3, 1e-3)))**(1 / 3) * SIGF   # Gauß-Sigma in Mpc/h
r = np.sqrt((d * d).sum(1)); print('Teilchen in der Schale', len(d), 'Sigma Median', np.median(h), flush=True)
vm = v - v.mean(0); v2 = (vm**2).sum(1)

@njit
def dep(u, w, val, img):
    H, W = img.shape
    for i in range(u.shape[0]):
        a_ = u[i] - 0.5; b_ = w[i] - 0.5; i0 = int(np.floor(a_)); j0 = int(np.floor(b_)); fa = a_ - i0; fb = b_ - j0
        for oi in range(2):
            for oj in range(2):
                ii = i0 + oi; jj = j0 + oj
                if 0 <= ii < W and 0 <= jj < H:
                    img[jj, ii] += val[i] * (fa if oi else 1 - fa) * (fb if oj else 1 - fb)

def splat(u, w, val, sg, S):
    # große Kerne auf verkleinertem Gitter falten, dann hochskalieren (spart Zeit)
    f = max(1, int(sg / 4))
    Sd = S // f + 2
    t = np.zeros((Sd, Sd)); dep(u / f, w / f, val, t)
    t = gaussian_filter(t, sg / f, mode='constant', truncate=3.5)
    if f > 1: t = zoom(t, f, order=1)[:S, :S] / (f * f)
    out = np.zeros((S, S)); out[:t.shape[0], :t.shape[1]] = t[:S, :S]; return out

MGN = int(0.08 * FP); S = FP + 2 * MGN
faces = {}
# (Achse, Vorzeichen) und u/v nach OpenGL-Konvention
defs = {'px': lambda q: (q[:, 0], -q[:, 2], -q[:, 1]), 'nx': lambda q: (-q[:, 0], q[:, 2], -q[:, 1]),
        'py': lambda q: (q[:, 1], q[:, 0], q[:, 2]), 'ny': lambda q: (-q[:, 1], q[:, 0], -q[:, 2]),
        'pz': lambda q: (q[:, 2], q[:, 0], -q[:, 1]), 'nz': lambda q: (-q[:, 2], -q[:, 0], -q[:, 1])}
for nm, fn in defs.items():
    dd, cu, cv = fn(d)
    m = dd > 0.3 * r
    uu = cu[m] / dd[m]; vv = cv[m] / dd[m]; lim = 1 + 2.2 * MGN / FP
    k = (np.abs(uu) < lim) & (np.abs(vv) < lim)
    idx = np.where(m)[0][k]; uu = uu[k]; vv = vv[k]
    sec = np.sqrt(1 + uu**2 + vv**2)
    sgp = h[idx] / r[idx] * (FP / 2) * sec**1.5             # Sigma in Pixeln
    sgp = np.clip(sgp, 0.7, FP * 0.3)
    px = (uu + 1) * FP / 2 + MGN; py = (vv + 1) * FP / 2 + MGN
    bins = np.digitize(sgp, np.geomspace(0.7, FP * 0.3, 30))
    R = np.zeros((S, S)); S2 = np.zeros((S, S))
    for b in np.unique(bins):
        q = bins == b; sg = float(np.median(sgp[q]))
        R += splat(px[q], py[q], np.ones(q.sum()), sg, S); S2 += splat(px[q], py[q], v2[idx][q].astype(np.float64), sg, S)
    faces[nm] = (R[MGN:-MGN, MGN:-MGN], np.sqrt(S2 / np.maximum(R, 1e-12))[MGN:-MGN, MGN:-MGN])
    print('Seite', nm, flush=True)
allr = np.log10(np.concatenate([f[0].ravel() for f in faces.values()]) + 1e-9)
lo, hi = float(np.percentile(allr, LOP)), float(np.percentile(allr, HIP))
alld = np.log10(np.concatenate([f[1].ravel() for f in faces.values()]) + 1e-9)
dlo, dhi = float(np.percentile(alld, 5)), float(np.percentile(alld, 99.5))
k = np.array([0.0, 0.22, 0.45, 0.65, 0.82, 0.93, 1.0])   # Farbskala wie pm_render.py (netz-1)
cool = np.array([[10, 5, 30], [48, 26, 104], [112, 48, 160], [190, 76, 178], [240, 128, 160], [255, 208, 150], [255, 250, 228]], float)
hot = np.array([[8, 4, 22], [52, 20, 88], [140, 40, 130], [215, 80, 110], [250, 150, 70], [255, 225, 120], [255, 252, 230]], float)
for nm, (R, Dp) in faces.items():
    t = np.clip((np.log10(R + 1e-9) - lo) / (hi - lo), 0, 1)**GAM
    t = np.clip(t + GLOW * gaussian_filter(t**3, FP / 600, mode='nearest'), 0, 1)
    warm = np.clip((np.log10(Dp + 1e-9) - dlo) / (dhi - dlo), 0, 1) * 0.85 * np.clip(t * 3, 0, 1)
    img = np.empty(t.shape + (3,))
    for c in range(3): img[..., c] = np.interp(t, k, cool[:, c]) * (1 - warm) + np.interp(t, k, hot[:, c]) * warm
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(f'{OUT}_{nm}.jpg', quality=92)
print('fertig', lo, hi)
