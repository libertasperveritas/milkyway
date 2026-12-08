# Kleiner Teilchen-Gitter-N-Körper-Lauf (PM, ΛCDM, CIC, Leapfrog) für das Endbild "Kosmisches Netz". Modell, keine Messung.
import sys, numpy as np, time, base64, json
from PIL import Image, ImageDraw, ImageFont
OUT = sys.argv[1]; N = 256; L = 120.0; M = 256; Om = 0.3; OL = 0.7; h = 0.7
rng = np.random.default_rng(20261209); t0 = time.time()
E = lambda a: np.sqrt(Om / a**3 + OL)
def Dg(a):
    aa = np.linspace(1e-4, a, 4000); return 2.5 * Om * E(a) * np.trapezoid(1 / (aa * E(aa))**3, aa)
D1 = Dg(1.0)
k1 = np.fft.fftfreq(N, d=L / N) * 2 * np.pi; kz1 = np.fft.rfftfreq(N, d=L / N) * 2 * np.pi
kx, ky, kz = np.meshgrid(k1, k1, kz1, indexing='ij'); k = np.sqrt(kx**2 + ky**2 + kz**2); k[0, 0, 0] = 1
q = k / 0.21 / 0.7; T = np.log(1 + 2.34 * q) / (2.34 * q) * (1 + 3.89 * q + (16.1 * q)**2 + (5.46 * q)**3 + (6.71 * q)**4)**-0.25
P = k**0.96 * T**2; P[0, 0, 0] = 0
g = (rng.normal(size=k.shape) + 1j * rng.normal(size=k.shape)) * np.sqrt(P)
# σ8-Normierung (Tophat 8/h Mpc) an diesem Feld; Box klein, deshalb Feld-σ geeicht
R8 = 8 / h; x8 = k * R8; Wt = 3 * (np.sin(x8) - x8 * np.cos(x8)) / x8**3
dl = np.fft.irfftn(g * Wt, s=(N, N, N), axes=(0, 1, 2)); g *= 0.8 / dl.std()   # linear, a=1
ai = 0.04; Di = Dg(ai) / D1
ps = [np.fft.irfftn(1j * kk / k**2 * g, s=(N, N, N), axes=(0, 1, 2)).astype(np.float32) for kk in (kx, ky, kz)]   # Verschiebung a=1
ax = (np.arange(N) + 0.5) * L / N
X = np.stack(np.meshgrid(ax, ax, ax, indexing='ij'), -1).reshape(-1, 3).astype(np.float32)
psi = np.stack([p.ravel() for p in ps], 1); del ps
x = (X + Di * psi) % L
f_i = (Om / ai**3 / E(ai)**2)**0.55
p = (ai**2 * E(ai) * f_i * Di) * psi * 1.0   # H0 = 1 (Einheiten: Mpc)
del psi, X
cell = L / M
kM = np.fft.fftfreq(M, d=cell) * 2 * np.pi; kzM = np.fft.rfftfreq(M, d=cell) * 2 * np.pi
KX, KY, KZ = np.meshgrid(kM, kM, kzM, indexing='ij'); K2 = KX**2 + KY**2 + KZ**2; K2[0, 0, 0] = 1
Kvec = (KX, KY, KZ)
def cic(xp):
    s = xp / cell; i0 = np.floor(s).astype(np.int64); d = (s - i0).astype(np.float32); rho = np.zeros(M**3, np.float32)
    for ox in (0, 1):
        for oy in (0, 1):
            for oz in (0, 1):
                w = (d[:, 0] if ox else 1 - d[:, 0]) * (d[:, 1] if oy else 1 - d[:, 1]) * (d[:, 2] if oz else 1 - d[:, 2])
                idx = (((i0[:, 0] + ox) % M) * M + (i0[:, 1] + oy) % M) * M + (i0[:, 2] + oz) % M
                rho += np.bincount(idx, weights=w, minlength=M**3).astype(np.float32)
    return rho.reshape(M, M, M), i0, d
def accel(xp, a):
    rho, i0, d = cic(xp); delta = rho / rho.mean() - 1
    dk = np.fft.rfftn(delta); phik = -1.5 * Om / a * dk / K2; phik[0, 0, 0] = 0
    acc = np.zeros_like(xp)
    for c in range(3):
        gk = np.fft.irfftn(-1j * Kvec[c] * phik, s=(M, M, M), axes=(0, 1, 2)).astype(np.float32).ravel()
        for ox in (0, 1):
            for oy in (0, 1):
                for oz in (0, 1):
                    w = (d[:, 0] if ox else 1 - d[:, 0]) * (d[:, 1] if oy else 1 - d[:, 1]) * (d[:, 2] if oz else 1 - d[:, 2])
                    idx = (((i0[:, 0] + ox) % M) * M + (i0[:, 1] + oy) % M) * M + (i0[:, 2] + oz) % M
                    acc[:, c] += w * gk[idx]
    return acc, rho
steps = np.geomspace(ai, 1.0, 36); a = ai
for n in range(len(steps) - 1):
    a0, a1 = steps[n], steps[n + 1]; am = np.sqrt(a0 * a1)
    acc, _ = accel(x, a0)    # Kick (halber Schritt, vereinfacht: Drift-Kick-Verfahren mit Mittenwert)
    p += acc * (a1 - a0) / (a0 * E(a0)) * 0.5
    x = (x + p / (am**3 * E(am)) * (a1 - a0)) % L
    acc, rho = accel(x, a1)
    p += acc * (a1 - a0) / (a1 * E(a1)) * 0.5
    print(n, round(a1, 3), round(time.time() - t0), 'max rho', float(rho.max() / rho.mean()), flush=True)
np.save('/tmp/pm_x.npy', x.astype(np.float32))
