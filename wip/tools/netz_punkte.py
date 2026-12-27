# Galaxienpunkte zum Netz-Übergang: echte 3D-Teilchen rund um den großen Haufen, aus demselben Lauf wie die Hülle (netz_huelle_render.py).
# Aufruf: python3 netz_punkte.py SIMDIR wip/mw [ANZAHL]; danach stimmen Punkte und Bilder beim Rausfliegen überein.
import numpy as np, sys, json, base64
from numba import njit
from scipy.ndimage import gaussian_filter
SIM, W = sys.argv[1], sys.argv[2]; NZ = int(sys.argv[3]) if len(sys.argv) > 3 else 340000
N, L, M = 384, 400.0, 400
X = np.load(f'{SIM}/x_z0.npy').reshape(N, N, N, 3)
# größter Haufen: gleiche Bestimmung wie in netz_huelle_render.py
H = np.zeros((100, 100, 100), np.float32)
ix = (X[::2, ::2, ::2].reshape(-1, 3) / L * 100).astype(int) % 100
np.add.at(H, (ix[:, 0], ix[:, 1], ix[:, 2]), 1); H = gaussian_filter(H, 1.0, mode='wrap')
C = ((np.array(np.unravel_index(H.argmax(), H.shape)) + 0.5) * (L / 100)).astype(np.float32)
print('Haufen', C.round(1))
X = X.reshape(-1, 3)
@njit
def dichte(X, M, L, r):
    for n in range(X.shape[0]):
        r[int(X[n, 0] / L * M) % M, int(X[n, 1] / L * M) % M, int(X[n, 2] / L * M) % M] += 1
@njit
def gewicht(X, C, r, M, L, w, d):
    for n in range(X.shape[0]):
        a = 0.0
        for c in range(3):
            v = (X[n, c] - C[c] + L / 2) % L - L / 2; a += v * v
        a = np.sqrt(a)
        rho = r[int(X[n, 0] / L * M) % M, int(X[n, 1] / L * M) % M, int(X[n, 2] / L * M) % M]
        d[n] = rho
        k = min(1.0, max(0.0, (195.0 - a) / 60.0)) # weicher Rand
        # Fäden bevorzugt, Haufen gedeckelt (sonst überstrahlt der Kern), Leerräume dünn
        w[n] = min(rho, 10.0) ** 0.7 * min(1.0, 12.0 / max(rho, 1e-3)) ** 0.75 / (a * a + 120.0) ** 0.85 * k if rho > 0.3 else 0.0
r = np.zeros((M, M, M), np.float32); dichte(X, M, L, r); r /= r.mean(); r = gaussian_filter(r, 0.7, mode='wrap')
w = np.zeros(len(X), np.float32); d = np.zeros(len(X), np.float32); gewicht(X, C, r, M, L, w, d)
lo, hi = 1e-6, 1e9
for _ in range(50):
    m = np.sqrt(lo * hi); lo, hi = (m, hi) if np.minimum(1, w[::7] * m).sum() * 7 < NZ else (lo, m)
sel = np.flatnonzero(np.random.default_rng(5).random(len(w)) < w * lo)
sel = np.random.default_rng(6).permutation(sel)
P = (X[sel] - C + L / 2) % L - L / 2
q = np.clip(np.round((P / L + 0.5) * 65535), 0, 65535).astype(np.uint16)
t = np.clip(np.log10(d[sel] + 0.1) / 2.6, 0, 1); t8 = (t * 255).astype(np.uint8)
buf = q[:, 0].tobytes() + q[:, 1].tobytes() + q[:, 2].tobytes() + t8.tobytes()
open(f'{W}/netzp.b64.txt', 'w').write(base64.b64encode(buf).decode())
m = json.load(open(f'{W}/meta.json'))
m['netzp'] = {'count': len(sel), 'columns': [{'name': c, 'type': 'u16'} for c in 'xyz'] + [{'name': 't', 'type': 'u8'}], 'bytes': len(buf), 'ext': L, 'unit': 'Mpc/h', 'model': True, 'note': 'N-Körper-Teilchen rund um den großen Haufen (gleicher Lauf wie netza/netzb/huelle), dichteabhängig ausgewählt, Modell'}
json.dump(m, open(f'{W}/meta.json', 'w'), ensure_ascii=False)
rr = np.linalg.norm(P, axis=1); print(len(sel), 'Radien', np.percentile(rr, [1, 10, 25, 50, 75, 90]).round(1), 't', np.percentile(t, [5, 25, 50, 75, 95]).round(2))
