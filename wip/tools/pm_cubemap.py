# Würfelpanorama (Cubemap) aus dem PM-Lauf: Beobachter in der periodischen Box, Strahlen sammeln die Dichte ein
# (Leuchten ~ Dichte, sanft abklingend mit der Entfernung). Eigene Rechnung, Modell.
# python3 pm_cubemap.py X.npy L NGRID ox oy oz FACEPX OUTPREFIX [RMAX] [LAMBDA] [REFJSON]
# Seiten nach OpenGL-Cubemap-Konvention: px nx py ny pz nz (wie three.js CubeTextureLoader-Reihenfolge).
import sys, os, json, numpy as np
from numba import njit, prange
from scipy.ndimage import gaussian_filter
from PIL import Image
a = sys.argv
X = np.load(a[1], mmap_mode='r'); L = float(a[2]); NG = int(a[3]); O = np.array(list(map(float, a[4:7])))
FP = int(a[7]); OUT = a[8]; RMAX = float(a[9]) if len(a) > 9 else 150.0; LAM = float(a[10]) if len(a) > 10 else 60.0
REF = a[11] if len(a) > 11 else ''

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
rho = np.zeros((NG, NG, NG), np.float32)
B = 8_000_000
for s in range(0, X.shape[0], B): cic(np.asarray(X[s:s + B]), NG, L, rho)
rho /= rho.mean()
rho = gaussian_filter(rho, 0.6, mode='wrap').astype(np.float32)
print('Gitter fertig', flush=True)

@njit(parallel=True, fastmath=True)
def march(rho, NG, L, O, face, FP, RMIN, RMAX, LAM, out):
    s = NG / L
    for py in prange(FP):
        for px in range(FP):
            u = (2 * (px + 0.5) / FP) - 1; v = (2 * (py + 0.5) / FP) - 1   # u: links->rechts, v: oben->unten
            if face == 0: dx, dy, dz = 1.0, -v, -u
            elif face == 1: dx, dy, dz = -1.0, -v, u
            elif face == 2: dx, dy, dz = u, 1.0, v
            elif face == 3: dx, dy, dz = u, -1.0, -v
            elif face == 4: dx, dy, dz = u, -v, 1.0
            else: dx, dy, dz = -u, -v, -1.0
            nrm = np.sqrt(dx * dx + dy * dy + dz * dz); dx /= nrm; dy /= nrm; dz /= nrm
            r = RMIN; acc = 0.0
            while r < RMAX:
                st = 0.2 + 0.004 * r
                x = (O[0] + dx * r) * s - 0.5; y = (O[1] + dy * r) * s - 0.5; z = (O[2] + dz * r) * s - 0.5
                i = int(np.floor(x)); j = int(np.floor(y)); k = int(np.floor(z)); fx = x - i; fy = y - j; fz = z - k
                val = 0.0
                for oi in range(2):
                    wx = fx if oi else 1 - fx
                    ii = (i + oi) % NG
                    for oj in range(2):
                        wy = fy if oj else 1 - fy
                        jj = (j + oj) % NG
                        for ok in range(2):
                            val += wx * wy * (fz if ok else 1 - fz) * rho[ii, jj, (k + ok) % NG]
                w = np.exp(-r / LAM) * min(1.0, (r - RMIN) / 2.0)
                acc += val * w * st
                r += st
            out[py, px] = acc

names = ['px', 'nx', 'py', 'ny', 'pz', 'nz']
faces = []
for f in range(6):
    o = np.zeros((FP, FP), np.float64); march(rho, NG, L, O, f, FP, 1.5, RMAX, LAM, o); faces.append(o); print('Seite', names[f], flush=True)
allv = np.log10(np.concatenate([f.ravel() for f in faces]))
if REF: lo, hi = json.load(open(REF))
else: lo, hi = float(np.percentile(allv, 0.5)), float(np.percentile(allv, 99.9))
json.dump([lo, hi], open(OUT + '_scale.json', 'w'))
k = np.array([0.0, 0.22, 0.45, 0.65, 0.82, 0.93, 1.0])   # gleiche Farbskala wie pm_render.py
cool = np.array([[10, 5, 30], [48, 26, 104], [112, 48, 160], [190, 76, 178], [240, 128, 160], [255, 208, 150], [255, 250, 228]], float)
hot = np.array([[8, 4, 22], [52, 20, 88], [140, 40, 130], [215, 80, 110], [250, 150, 70], [255, 225, 120], [255, 252, 230]], float)
GAM = float(os.environ.get('GAM', '1.0'))
for f, nm in zip(faces, names):
    t = np.clip((np.log10(f) - lo) / (hi - lo), 0, 1)**GAM
    warm = np.clip((t - 0.45) * 1.6, 0, 1) * 0.85
    img = np.empty(t.shape + (3,))
    for c in range(3): img[..., c] = np.interp(t, k, cool[:, c]) * (1 - warm) + np.interp(t, k, hot[:, c]) * warm
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(f'{OUT}_{nm}.jpg', quality=92)
print('fertig', lo, hi)
