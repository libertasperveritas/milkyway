# Feines Netz als 2D-Zel'dovich-Karte (Kaustiken-Netz), Modell. Ausgabe: /tmp/web2d.npy (Dichte, 1536x2048)
import numpy as np, sys
rng = np.random.default_rng(77); N = 2048; M = 2048; Hh = 1536
k1 = np.fft.fftfreq(N) * 2 * np.pi; kx, ky = np.meshgrid(k1, k1, indexing='ij'); k = np.sqrt(kx**2 + ky**2); k[0, 0] = 1
def field(slope, kc, amp):
    P = k**slope * np.exp(-(k / kc)**2); P[0, 0] = 0
    g = (rng.normal(size=k.shape) + 1j * rng.normal(size=k.shape)) * np.sqrt(P)
    d = [np.fft.ifft2(1j * kk / k**2 * g).real for kk in (kx, ky)]
    s = np.sqrt(np.mean(d[0]**2 + d[1]**2)); return [x * amp / s for x in d]
# großskalig + kleinskalig überlagert (hierarchisches Netz)
dA = field(-1.4, 0.35, 70.0); dB = field(-0.6, 1.4, 12.0)
X, Y = np.meshgrid(np.arange(N, dtype=np.float32), np.arange(N, dtype=np.float32), indexing='ij')
px = (X + dA[0] + dB[0]) % N; py = (Y + dA[1] + dB[1]) % N
H, _, _ = np.histogram2d(px.ravel(), py.ravel(), bins=[M, M], range=[[0, N], [0, N]])
np.save('/tmp/web2d.npy', H[:Hh, :].astype(np.float32).T if False else H.astype(np.float32))
print(H.max(), H.mean())
