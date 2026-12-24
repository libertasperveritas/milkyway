# Aufruf-Reihenfolge: pm3d.py OUT 384 768 400 20261224 28, dann netz_huelle_render.py 4, dann netz_huelle_farben.py (Pfade oben anpassen)
# Lagrange-Interpolation der Teilchen (feine Fäden ohne Körnung), daraus: zwei Nahbilder und ein Würfelpanorama (Hülle)
import numpy as np, sys
from numba import njit
from scipy.ndimage import gaussian_filter, zoom
from PIL import Image
N, L, F = 384, 400.0, 2048
X = np.load('/tmp/t/sim2/x_z0.npy').reshape(N, N, N, 3)
m = int(sys.argv[1]) if len(sys.argv) > 1 else 4
# größter Haufen
H = np.zeros((100, 100, 100), np.float32)
ix = (X[::2, ::2, ::2].reshape(-1, 3) / L * 100).astype(int) % 100
np.add.at(H, (ix[:, 0], ix[:, 1], ix[:, 2]), 1); H = gaussian_filter(H, 1.0, mode='wrap')
C = (np.array(np.unravel_index(H.argmax(), H.shape)) + 0.5) * (L / 100)
R, T = 170.0, 22.0
O = (C - np.array([0, 0, R])) % L
print('Haufen', C.round(1))
WA, HA, WB, HB = 62.0, 7.0, 185.0, 9.0

@njit
def dep(img, u, v, w):
    n = img.shape[0]; x = u * n - 0.5; y = v * n - 0.5; i = int(np.floor(x)); j = int(np.floor(y)); dx = x - i; dy = y - j
    for a in range(2):
        for b in range(2):
            jj = j + a; ii = i + b
            if 0 <= jj < n and 0 <= ii < n:
                img[jj, ii] += w * (dy if a else 1 - dy) * (dx if b else 1 - dx)

@njit
def run(X, m, C, O, A, B, P):
    N = X.shape[0]; d = np.empty((2, 2, 2, 3))
    for i in range(N):
        for j in range(N):
            for k in range(N):
                b0 = X[i, j, k]
                near = False
                rz = (b0[2] - C[2] + 200.0) % 400.0 - 200.0
                rx = b0[0] - O[0]; ry = b0[1] - O[1]; rzz = b0[2] - O[2]
                rx = (rx + 200.0) % 400.0 - 200.0; ry = (ry + 200.0) % 400.0 - 200.0; rzz = (rzz + 200.0) % 400.0 - 200.0
                r0 = np.sqrt(rx * rx + ry * ry + rzz * rzz)
                inA = abs(rz) < 30.0; inP = 130.0 < r0 < 210.0
                if not (inA or inP): continue
                for a in range(2):
                    for b in range(2):
                        for c in range(2):
                            q = X[(i + a) % N, (j + b) % N, (k + c) % N]
                            for e in range(3):
                                d[a, b, c, e] = (q[e] - b0[e] + 200.0) % 400.0 - 200.0
                for s in range(m):
                    fx = (s + np.random.random()) / m
                    for t in range(m):
                        fy = (t + np.random.random()) / m
                        for u in range(m):
                            fz = (u + np.random.random()) / m
                            p0 = 0.0; p1 = 0.0; p2 = 0.0
                            for a in range(2):
                                for b in range(2):
                                    for c in range(2):
                                        w = (fx if a else 1 - fx) * (fy if b else 1 - fy) * (fz if c else 1 - fz)
                                        p0 += w * d[a, b, c, 0]; p1 += w * d[a, b, c, 1]; p2 += w * d[a, b, c, 2]
                            p0 += b0[0]; p1 += b0[1]; p2 += b0[2]
                            x = (p0 - C[0] + 200.0) % 400.0 - 200.0; y = (p1 - C[1] + 200.0) % 400.0 - 200.0; z = (p2 - C[2] + 200.0) % 400.0 - 200.0
                            if abs(z) < 7.0 and abs(x) < 31.0 and abs(y) < 31.0: dep(A, x / 62.0 + 0.5, 0.5 - y / 62.0, 1.0)
                            if abs(z) < 9.0 and abs(x) < 92.5 and abs(y) < 92.5: dep(B, x / 185.0 + 0.5, 0.5 - y / 185.0, 1.0)
                            vx = (p0 - O[0] + 200.0) % 400.0 - 200.0; vy = (p1 - O[1] + 200.0) % 400.0 - 200.0; vz = (p2 - O[2] + 200.0) % 400.0 - 200.0
                            r = np.sqrt(vx * vx + vy * vy + vz * vz)
                            if abs(r - 170.0) < 11.0:
                                ax = abs(vx); ay = abs(vy); az = abs(vz)
                                if ax >= ay and ax >= az:
                                    f = 0 if vx > 0 else 1; sc = -vz if vx > 0 else vz; tc = -vy; ma = ax
                                elif ay >= az:
                                    f = 2 if vy > 0 else 3; sc = vx; tc = vz if vy > 0 else -vz; ma = ay
                                else:
                                    f = 4 if vz > 0 else 5; sc = vx if vz > 0 else -vx; tc = -vy; ma = az
                                su = sc / ma; tv = tc / ma
                                # gleiche Raumwinkel: Würfelecken sind sonst dunkler
                                g = (1.0 + su * su + tv * tv) ** -1.5
                                dep(P[f], 0.5 * su + 0.5, 0.5 * tv + 0.5, 1.0 / g * (170.0 / r) ** 2)

A = np.zeros((F, F), np.float32); B = np.zeros((F, F), np.float32); P = np.zeros((6, F, F), np.float32)
run(X, m, C, O, A, B, P)
np.save('/tmp/t/hull/A.npy', A); np.save('/tmp/t/hull/B.npy', B); np.save('/tmp/t/hull/P.npy', P)
print('fertig', A.mean(), B.mean(), P.mean())
