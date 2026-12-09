# Zoom-Nachrechnung: lineares Startfeld eines Teilwürfels des großen Laufs (gleiche Zufallszahlen, gleiche großen Wellen),
# per Fourier verfeinert und um neue kleinskalige Wellen ergänzt.  Modell.
# python3 ic_zoom.py OUT.npy  NBIG LBIG SEED  cx cy cz  NSUB(Zellen des großen Gitters)  NFINE SEED2
import sys, numpy as np, scipy.fft as sfft
out = sys.argv[1]; N, L, SEED = int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
c = np.array(list(map(float, sys.argv[5:8]))); NS = int(sys.argv[8]); NF = int(sys.argv[9]); SEED2 = int(sys.argv[10])
src = open(__file__.replace('ic_zoom.py', 'pm3d.py')).read()
# Spektrum und Kosmologie aus pm3d.py übernehmen
pre = src.split('# ---------- Anfangsbedingungen')[0].split('os.makedirs')[0].replace('OUT, N, M, L, SEED = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])', '').replace("NST = int(sys.argv[6]) if len(sys.argv) > 6 else 48", '')
g = {}; exec(pre, g); exec(src.split('# ---------- Anfangsbedingungen')[0].split('os.makedirs')[1].split('\n', 1)[1], g)
Pk = g['Pk']; W = 4
kf = 2 * np.pi / L
k1 = (sfft.fftfreq(N, 1.0 / N) * kf).astype(np.float32); kz1 = (sfft.rfftfreq(N, 1.0 / N) * kf).astype(np.float32)
K2 = k1[:, None, None]**2 + k1[None, :, None]**2 + kz1[None, None, :]**2; K2[0, 0, 0] = 1
rng = np.random.default_rng(SEED)
wn = rng.standard_normal((N, N, N), dtype=np.float32)
dk = sfft.rfftn(wn, workers=W); del wn
dk *= (np.sqrt(Pk(np.sqrt(K2)) / L**3) * N**1.5).astype(np.float32); dk[0, 0, 0] = 0
dk[N // 2, :, :] = 0; dk[:, N // 2, :] = 0; dk[:, :, -1] = 0
d = sfft.irfftn(dk, s=(N, N, N), workers=W).astype(np.float32); del dk, K2
dB = L / N
st = np.round(c / dB - NS / 2).astype(int)
sub = d[np.ix_(*[np.arange(st[i], st[i] + NS) % N for i in range(3)])]
print('Teilwürfel-Start (Zellen)', st, 'Ursprung des Zoom-Würfels im großen Lauf (Mpc/h):', (st + 0.375 * 4 / (NF // NS)) * dB if False else None)
LS = NS * dB; R = NF // NS
# Fourier-Verfeinerung
sk = sfft.fftn(sub)
big = np.zeros((NF, NF, NF), np.complex64)
h = NS // 2
idx = np.r_[0:h, NF - h:NF]; sidx = np.r_[0:h, NS - h:NS]
big[np.ix_(idx, idx, idx)] = sk[np.ix_(sidx, sidx, sidx)] * R**3
fine = sfft.ifftn(big, workers=W).real.astype(np.float32); del big
# neue kleinskalige Wellen (außerhalb des Würfels |k_i| < k_Nyquist des großen Gitters)
kf2 = 2 * np.pi / LS
k1 = (sfft.fftfreq(NF, 1.0 / NF) * kf2).astype(np.float32); kz1 = (sfft.rfftfreq(NF, 1.0 / NF) * kf2).astype(np.float32)
kn = np.pi / dB * (h - 0.5) / h
K2 = k1[:, None, None]**2 + k1[None, :, None]**2 + kz1[None, None, :]**2; K2[0, 0, 0] = 1
hi = ~((np.abs(k1)[:, None, None] < kn) & (np.abs(k1)[None, :, None] < kn) & (np.abs(kz1)[None, None, :] < kn))
r2 = np.random.default_rng(SEED2)
wk = sfft.rfftn(r2.standard_normal((NF, NF, NF), dtype=np.float32), workers=W)
wk *= (np.sqrt(Pk(np.sqrt(K2)) / LS**3) * NF**1.5).astype(np.float32); wk *= hi
fine += sfft.irfftn(wk, s=(NF, NF, NF), workers=W).astype(np.float32)
np.save(out, fine)
origin = (st + 0.5 - 0.5 / R) * dB    # Lage von Zoom-Koordinate 0 im großen Lauf
open(out.replace('.npy', '_info.txt'), 'w').write(f'LS={LS} origin={origin.tolist()} R={R}\n')
print('LS', LS, 'origin', origin, 'sigma', fine.std())
