# Teilchen-Gitter-N-Körper-Lauf (PM) für das "Kosmische Netz" – eigene Rechnung, MODELL, keine Messung.
# ΛCDM (Planck 2018), Eisenstein-Hu-Spektrum, 2LPT-Anfangsbedingungen, FastPM-Zeitschritte (Feng et al. 2016),
# CIC-Massenverteilung, Kraftgitter doppelt so fein wie das Teilchengitter.
# Aufruf: python3 pm3d.py OUTDIR NPART NMESH BOXSIZE[Mpc/h] SEED [NSTEPS]
import sys, os, time, numpy as np, scipy.fft as sfft
from numba import njit, prange
OUT, N, M, L, SEED = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])
NST = int(sys.argv[6]) if len(sys.argv) > 6 else 48
os.makedirs(OUT, exist_ok=True)
Om, Ob, h, ns, s8 = 0.3111, 0.049, 0.6766, 0.9665, 0.8102
W = os.cpu_count(); t0 = time.time()
log = lambda *a: print(f'[{time.time()-t0:7.0f}s]', *a, flush=True)
E = lambda a: np.sqrt(Om / a**3 + 1 - Om)
# Wachstumsfaktor D(a) (normiert D(1)=1) und Ableitung
ag = np.geomspace(1e-4, 1.0, 20000)
Ig = np.concatenate([[0], np.cumsum(0.5 * (1 / (ag[1:] * E(ag[1:]))**3 + 1 / (ag[:-1] * E(ag[:-1]))**3) * np.diff(ag))])
Dun = 2.5 * Om * E(ag) * (Ig + 0.4 * ag[0]**2.5 / Om**1.5 * 0)  # Integral ab 1e-4 (Fehler vernachlässigbar)
Dun = Dun / Dun[-1]
D = lambda a: np.interp(a, ag, Dun)
dD = lambda a: (D(a * 1.0005) - D(a / 1.0005)) / (a * 1.0005 - a / 1.0005)
gp = lambda a: a**3 * E(a) * dD(a)        # p = a^2 dx/dt (H0=1) im Wachstumsmodus = gp * Psi
# Eisenstein & Hu (1998), ohne Baryonenwellen
def T_eh(k):  # k in h/Mpc
    om = Om * h * h; fb = Ob / Om; s = 44.5 * np.log(9.83 / om) / np.sqrt(1 + 10 * (Ob * h * h)**0.75)
    aG = 1 - 0.328 * np.log(431 * om) * fb + 0.38 * np.log(22.3 * om) * fb**2
    G = Om * h * (aG + (1 - aG) / (1 + (0.43 * k * h * s)**4))
    q = k * (2.7255 / 2.7)**2 / G; L0 = np.log(2 * np.e + 1.8 * q); C0 = 14.2 + 731 / (1 + 62.5 * q)
    return L0 / (L0 + C0 * q * q)
kk = np.geomspace(1e-5, 1e3, 200000); x8 = kk * 8.0; Wt = 3 * (np.sin(x8) - x8 * np.cos(x8)) / x8**3
Praw = kk**ns * T_eh(kk)**2; A = s8**2 / np.trapezoid(Praw * Wt**2 * kk**2 / (2 * np.pi**2), kk)
Pk = lambda k: A * k**ns * T_eh(k)**2      # (Mpc/h)^3, z=0, linear

# ---------- Anfangsbedingungen ----------
kf = 2 * np.pi / L
k1 = (sfft.fftfreq(N, 1.0 / N) * kf).astype(np.float32); kz1 = (sfft.rfftfreq(N, 1.0 / N) * kf).astype(np.float32)
KX, KY, KZ = k1[:, None, None], k1[None, :, None], kz1[None, None, :]
K2 = KX**2 + KY**2 + KZ**2; K2[0, 0, 0] = 1
rng = np.random.default_rng(SEED)
if os.environ.get('ICFILE'):   # fertiges lineares Dichtefeld (z=0) aus ic_zoom.py
    dk = sfft.rfftn(np.load(os.environ['ICFILE']).astype(np.float32), workers=W); dk[0, 0, 0] = 0
else:
    wn = rng.standard_normal((N, N, N), dtype=np.float32)
    dk = sfft.rfftn(wn, workers=W); del wn
    dk *= (np.sqrt(Pk(np.sqrt(K2)) / L**3) * N**1.5).astype(np.float32); dk[0, 0, 0] = 0
# Nyquist-Ebene weg (vermeidet unpaarige Moden)
dk[N // 2, :, :] = 0; dk[:, N // 2, :] = 0; dk[:, :, -1] = 0
log('Feld fertig, sigma(delta)=', float(sfft.irfftn(dk, s=(N, N, N), workers=W).std()))
iK2 = (1.0 / K2).astype(np.float32); iK2[0, 0, 0] = 0
Kv = (KX, KY, KZ)
def ifft(a): return sfft.irfftn(a, s=(N, N, N), workers=W).astype(np.float32)
# 1. Ordnung: Psi1 = i k / k^2 delta ; phi1_ij = k_i k_j / k^2 delta
psi1 = [ifft(1j * Kv[c] * iK2 * dk) for c in range(3)]
# 2. Ordnung: Quelle = sum_{i<j} (phi_ii phi_jj - phi_ij^2)
pii = [ifft(Kv[c] * Kv[c] * iK2 * dk) for c in range(3)]
src = pii[0] * pii[1] + pii[1] * pii[2] + pii[0] * pii[2]; del pii
for (i, j) in ((0, 1), (0, 2), (1, 2)):
    pij = ifft(Kv[i] * Kv[j] * iK2 * dk); src -= pij * pij
del pij
sk = sfft.rfftn(src, workers=W); del src
psi2 = [ifft(1j * Kv[c] * iK2 * sk) for c in range(3)]   # = -grad(phi2)  mit lap phi2 = src  ->  Psi2 = -3/7 * (-grad phi2)... siehe unten
del sk, dk
log('2LPT-Felder fertig')
ai = 0.02
D1i = D(ai); D2i = -3.0 / 7.0 * D1i**2 * Om**(-1 / 143)
# x = q + D1 Psi1 + D2 grad phi2 ; grad phi2 = -psi2 (psi2 oben = i k/k^2 * src_k = -grad(lap^-1 src))
q = (np.arange(N, dtype=np.float32) + 0.5) * (L / N)
X = np.empty((N**3, 3), np.float32); P = np.empty((N**3, 3), np.float32)
f1 = dD(ai) * ai**3 * E(ai); f2 = 2 * D2i / D1i * dD(ai) * ai**3 * E(ai)   # dD2/da ≈ 2 D2/D1 dD1/da
for c in range(3):
    qq = np.broadcast_to(q[:, None, None] if c == 0 else (q[None, :, None] if c == 1 else q[None, None, :]), (N, N, N))
    s1 = psi1[c]; s2 = -psi2[c]
    X[:, c] = ((qq + D1i * s1 + D2i * s2) % L).ravel()
    P[:, c] = (f1 * s1 + f2 * s2).ravel()
del psi1, psi2, qq, s1, s2, K2, iK2
log('Teilchen gesetzt', N**3)

# ---------- PM-Kraft ----------
@njit(parallel=False, fastmath=True)
def cic_deposit(X, M, L, rho):
    s = M / L
    for n in range(X.shape[0]):
        x = X[n, 0] * s - 0.5; y = X[n, 1] * s - 0.5; z = X[n, 2] * s - 0.5
        i = int(np.floor(x)); j = int(np.floor(y)); k = int(np.floor(z))
        dx = x - i; dy = y - j; dz = z - k
        i0 = i % M; j0 = j % M; k0 = k % M; i1 = (i + 1) % M; j1 = (j + 1) % M; k1 = (k + 1) % M
        tx = 1 - dx; ty = 1 - dy; tz = 1 - dz
        rho[i0, j0, k0] += tx * ty * tz; rho[i1, j0, k0] += dx * ty * tz
        rho[i0, j1, k0] += tx * dy * tz; rho[i1, j1, k0] += dx * dy * tz
        rho[i0, j0, k1] += tx * ty * dz; rho[i1, j0, k1] += dx * ty * dz
        rho[i0, j1, k1] += tx * dy * dz; rho[i1, j1, k1] += dx * dy * dz

@njit(parallel=True, fastmath=True)
def grad_interp(X, phi, M, L, out):
    # Beschleunigung = -grad(phi), 4-Punkt-Differenz am Gitter, CIC-Interpolation zum Teilchen
    s = M / L; inv = s / 12.0
    for n in prange(X.shape[0]):
        x = X[n, 0] * s - 0.5; y = X[n, 1] * s - 0.5; z = X[n, 2] * s - 0.5
        i = int(np.floor(x)); j = int(np.floor(y)); k = int(np.floor(z))
        dx = x - i; dy = y - j; dz = z - k
        ax = 0.0; ay = 0.0; az = 0.0
        for oi in range(2):
            wx = dx if oi else 1 - dx
            ii = (i + oi) % M
            for oj in range(2):
                wy = dy if oj else 1 - dy
                jj = (j + oj) % M
                for ok in range(2):
                    w = wx * wy * (dz if ok else 1 - dz)
                    kk = (k + ok) % M
                    gx = 8 * (phi[(ii + 1) % M, jj, kk] - phi[(ii - 1) % M, jj, kk]) - (phi[(ii + 2) % M, jj, kk] - phi[(ii - 2) % M, jj, kk])
                    gy = 8 * (phi[ii, (jj + 1) % M, kk] - phi[ii, (jj - 1) % M, kk]) - (phi[ii, (jj + 2) % M, kk] - phi[ii, (jj - 2) % M, kk])
                    gz = 8 * (phi[ii, jj, (kk + 1) % M] - phi[ii, jj, (kk - 1) % M]) - (phi[ii, jj, (kk + 2) % M] - phi[ii, jj, (kk - 2) % M])
                    ax -= w * gx; ay -= w * gy; az -= w * gz
        out[n, 0] = ax * inv; out[n, 1] = ay * inv; out[n, 2] = az * inv

@njit(parallel=True)
def drift(X, P, f, L):
    for n in prange(X.shape[0]):
        for c in range(3):
            v = X[n, c] + f * P[n, c]
            v = v % L
            if v >= L: v -= L
            X[n, c] = v

@njit(parallel=True)
def kick(P, Acc, f):
    for n in prange(P.shape[0]):
        for c in range(3):
            P[n, c] += f * Acc[n, c]

kM = (sfft.fftfreq(M, 1.0 / M) * (2 * np.pi / L)).astype(np.float32); kzM = (sfft.rfftfreq(M, 1.0 / M) * (2 * np.pi / L)).astype(np.float32)
# Green-Funktion mit CIC-Entfaltung (Deposit) für -1/k^2
def sinc(x): return np.sinc(x / np.pi)
cell = L / M
wx = sinc(kM * cell / 2)**2; wz = sinc(kzM * cell / 2)**2
G = None
def greens():
    g = -1.0 / (kM[:, None, None]**2 + kM[None, :, None]**2 + kzM[None, None, :]**2 + 1e-30)
    g /= (wx[:, None, None] * wx[None, :, None] * wz[None, None, :])
    g[0, 0, 0] = 0
    return g.astype(np.float32)
G = greens()
rho = np.zeros((M, M, M), np.float32)
Acc = np.empty_like(X)
def force():
    rho[:] = 0; cic_deposit(X, M, L, rho)
    mean = N**3 / M**3
    np.divide(rho, mean, out=rho); np.subtract(rho, 1, out=rho)   # delta
    dk = sfft.rfftn(rho, workers=W, overwrite_x=False)
    dk *= G; dk *= 1.5 * Om
    phi = sfft.irfftn(dk, s=(M, M, M), workers=W, overwrite_x=True).astype(np.float32)
    del dk
    grad_interp(X, phi, M, L, Acc)
    return float(rho.max())

# ---------- Zeitschritte (FastPM, Kick-Drift-Kick) ----------
SNAP = {1 / 3.0: 'z2', 1 / 2.0: 'z1', 1.0: 'z0'}
agrid = np.linspace(ai, 1.0, NST + 1)
agrid = np.unique(np.concatenate([agrid, list(SNAP)]))
dmax = force(); log('Startkraft, max delta', dmax)
a = ai
for n in range(len(agrid) - 1):
    a0, a1 = agrid[n], agrid[n + 1]; ac = 0.5 * (a0 + a1)
    # Kick a0 -> ac (Kraft bei a0)
    kick(P, Acc, (gp(ac) - gp(a0)) / (1.5 * Om * D(a0)))
    # Drift a0 -> a1 (Impuls bei ac)
    drift(X, P, (D(a1) - D(a0)) / gp(ac), L)
    dmax = force()
    kick(P, Acc, (gp(a1) - gp(ac)) / (1.5 * Om * D(a1)))
    log(f'Schritt {n+1}/{len(agrid)-1}  a={a1:.4f}  z={1/a1-1:.2f}  max delta={dmax:.0f}')
    for sa, nm in SNAP.items():
        if abs(a1 - sa) < 1e-9:
            np.save(f'{OUT}/x_{nm}.npy', X); np.save(f'{OUT}/p_{nm}.npy', P)
            log('Schnappschuss', nm)
open(f'{OUT}/info.txt', 'w').write(f'N={N}^3 Mesh={M}^3 L={L} Mpc/h seed={SEED} steps={len(agrid)-1} Planck18 Om={Om} s8={s8} 2LPT ai={ai} FastPM\n')
log('fertig')
