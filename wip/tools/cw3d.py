# Kosmisches Netz als 3D-Punktwolken (Stufen cw1/cw2/cw3) aus dem PM-Lauf (pm3d.py). Eigene Rechnung, MODELL.
# 1) Knoten (Dichtemaxima) finden, 2) Paar mit kräftigem Faden dazwischen wählen, 3) Koordinaten: Ursprung = Fadenmitte,
# x = Richtung Knoten A -> B, 4) Stufen exportieren: x,y,z u16 (Position = (u/65535-0.5)*ext, Mpc/h), d u8 (log-Dichte), a u8 (Randausblendung).
# Aufruf: python3 cw3d.py SIMDIR L OUTDIR [N1 N2 N3] [R1 R2 R3] [PICK]
import sys, os, json, base64, time, numpy as np
from numba import njit, prange
from scipy.ndimage import gaussian_filter, maximum_filter, map_coordinates
from scipy.spatial import cKDTree
a = sys.argv
SIM, L, OUT = a[1], float(a[2]), a[3]
NS = [int(v) for v in (a[4:7] if len(a) > 6 else (500_000, 1_000_000, 1_500_000))]
RS = [float(v) for v in (a[7:10] if len(a) > 9 else (8.0, 30.0, L / 2))]
PICK = int(a[10]) if len(a) > 10 else 0
MMIN, SMIN, SMAX = float(os.environ.get('MMIN', 1.5e14)), float(os.environ.get('SMIN', 12)), float(os.environ.get('SMAX', 24))
os.makedirs(OUT, exist_ok=True); t0 = time.time()
log = lambda *x: print(f'[{time.time()-t0:6.0f}s]', *x, flush=True)
X = np.load(f'{SIM}/x_z0.npy', mmap_mode='r'); NP = X.shape[0]
h = 0.6766; Om = 0.3111; MP = 2.775e11 * Om * L**3 / NP   # Teilchenmasse in Msun/h
log('Teilchen', NP, 'Masse je Teilchen %.3g Msun/h' % MP)

@njit(fastmath=True)
def cic(X, M, L, rho):
    s = M / L
    for n in range(X.shape[0]):
        x = X[n, 0] * s - 0.5; y = X[n, 1] * s - 0.5; z = X[n, 2] * s - 0.5
        i = int(np.floor(x)); j = int(np.floor(y)); k = int(np.floor(z)); dx = x - i; dy = y - j; dz = z - k
        for oi in range(2):
            wx = dx if oi else 1 - dx
            for oj in range(2):
                wy = dy if oj else 1 - dy
                for ok in range(2):
                    rho[(i + oi) % M, (j + oj) % M, (k + ok) % M] += wx * wy * (dz if ok else 1 - dz)

MG = 512
rho = np.zeros((MG, MG, MG), np.float32)
for s in range(0, NP, 16_000_000): cic(np.asarray(X[s:s + 16_000_000]), MG, L, rho)
rho /= rho.mean(); cell = L / MG
log('Dichtegitter', MG, 'Zelle %.3f Mpc/h' % cell)
rhoS = gaussian_filter(rho, 0.6 / cell, mode='wrap')          # für Teilchendichte (Farbe)
rhoN = gaussian_filter(rho, 1.2 / cell, mode='wrap')          # für Knoten und Fäden
def samp(f, P):  # P in Mpc/h (beliebig), periodisch
    g = (np.asarray(P) / cell - 0.5) % MG
    return map_coordinates(f, g.T, order=1, mode='grid-wrap')
# ---- Knoten ----
pk = (rhoN == maximum_filter(rhoN, size=int(3 / cell) | 1, mode='wrap')) & (rhoN > 30)
idx = np.argwhere(pk); val = rhoN[pk]
o = np.argsort(-val)[:400]; nodes = (idx[o] + 0.5) * cell; nval = val[o]
# Masse grob: Teilchen im Radius 1,5 Mpc/h (aus Gitter)
r_m = int(np.ceil(1.5 / cell)); gg = np.arange(-r_m, r_m + 1); GX, GY, GZ = np.meshgrid(gg, gg, gg, indexing='ij'); ball = (GX**2 + GY**2 + GZ**2) * cell**2 <= 1.5**2
def mass(i):
    c = idx[o[i]]; sl = rho.take(range(c[0] - r_m, c[0] + r_m + 1), 0, mode='wrap').take(range(c[1] - r_m, c[1] + r_m + 1), 1, mode='wrap').take(range(c[2] - r_m, c[2] + r_m + 1), 2, mode='wrap')
    return float(sl[ball].sum() * NP / MG**3 * MP)
nmass = np.array([mass(i) for i in range(len(nodes))])
log('Knoten', len(nodes), 'größte Masse %.3g' % nmass.max())
# ---- Paare mit Faden ----
def wrap(d): return (d + L / 2) % L - L / 2
cands = []
for i in range(len(nodes)):
    for j in range(i + 1, len(nodes)):
        d = wrap(nodes[j] - nodes[i]); sep = np.linalg.norm(d)
        if not (SMIN <= sep <= SMAX) or min(nmass[i], nmass[j]) < MMIN: continue
        t = np.linspace(0, 1, 80); P = nodes[i] + t[:, None] * d
        prof = samp(rhoN, P); inner = prof[(t * sep > 2.5) & ((1 - t) * sep > 2.5)]
        # Faden: durchgehend dicht, aber kein dritter Knoten auf dem Weg
        if inner.max() > 0.5 * min(prof[0], prof[-1]): continue
        cands.append((float(np.exp(np.log(inner).mean()) * inner.min()**0.5), i, j, sep, float(inner.min()), float(np.median(inner))))
cands.sort(reverse=True)
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
def ridge(i, j):
    # Fadenverlauf: billigster Weg durch die geglättete Dichte (Kosten ~ 1/rho) zwischen den Knoten
    A0 = nodes[i]; d = wrap(nodes[j] - A0); M0 = A0 + d / 2; hw = np.linalg.norm(d) / 2 + 5
    n = int(2 * hw / cell) | 1; g0 = np.round(M0 / cell - 0.5).astype(int) - n // 2
    sub = rhoN.take(range(g0[0], g0[0] + n), 0, mode='wrap').take(range(g0[1], g0[1] + n), 1, mode='wrap').take(range(g0[2], g0[2] + n), 2, mode='wrap')
    w = 1.0 / np.maximum(sub, 0.05); ids = np.arange(n**3).reshape(n, n, n); rows = []; cols = []; vals = []
    for ox in (-1, 0, 1):
        for oy in (-1, 0, 1):
            for oz in (-1, 0, 1):
                if (ox, oy, oz) <= (0, 0, 0): continue
                sa = tuple(slice(max(0, -o), n - max(0, o)) for o in (ox, oy, oz)); sb = tuple(slice(max(0, o), n - max(0, -o) if max(0, -o) else n) for o in (ox, oy, oz))
                ln = np.sqrt(ox * ox + oy * oy + oz * oz) * cell
                rows.append(ids[sa].ravel()); cols.append(ids[sb].ravel()); vals.append((0.5 * (w[sa] + w[sb]) * ln).ravel())
    G = coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n**3, n**3)).tocsr()
    ia = np.round((A0 - (g0 + 0.5) * cell) / cell).astype(int) % L; ib = np.round((A0 + d - (g0 + 0.5) * cell) / cell).astype(int)
    ia = np.clip(np.round((wrap(A0 - (g0 + 0.5) * cell)) / cell).astype(int), 0, n - 1); ib = np.clip(ia + np.round(d / cell).astype(int), 0, n - 1)
    a_ = ids[tuple(ia)]; b_ = ids[tuple(ib)]
    _, pr = dijkstra(G, directed=False, indices=a_, return_predecessors=True)
    path = [b_]
    while path[-1] != a_ and path[-1] >= 0: path.append(pr[path[-1]])
    path = np.array(path[::-1]); P = (np.stack(np.unravel_index(path, (n, n, n)), 1) + g0 + 0.5) * cell
    P = gaussian_filter(P, (2, 0), mode='nearest'); seg = np.linalg.norm(np.diff(P, axis=0), axis=1); s_ = np.concatenate([[0], np.cumsum(seg)])
    return P, s_, samp(rhoN, P)
best = None
for c in cands[:40]:
    _, i, j, sep, _, _ = c
    if sep < SMIN: continue
    P, s_, pr = ridge(i, j); Ltot = s_[-1]; mid = np.searchsorted(s_, Ltot / 2)
    inner = (s_ > 3) & (s_ < Ltot - 3); win = (np.abs(s_ - Ltot / 2) < 6)
    ch = np.linalg.norm(P[win][-1] - P[win][0]); arc = s_[win][-1] - s_[win][0]
    score = float(np.exp(np.log(pr[inner]).mean())) * (ch / arc)**4 * min(1, Ltot / 18)
    log('  Pfad A=%d B=%d: Bogen %.1f, Sehne %.1f, mitte gerade %.2f, Dichte min %.1f geo %.1f -> %.1f' % (i, j, Ltot, sep, ch / arc, pr[inner].min(), np.exp(np.log(pr[inner]).mean()), score))
    if best is None or score > best[0]: best = (score, i, j, P, s_, pr)
ranked = []  # PICK = Rang nach Pfad-Bewertung
for c in cands[:40]:
    if c[3] >= SMIN: ranked.append(c)
_, i, j, Pp, s_, pr = best
if os.environ.get('FORCE'):
    i, j = map(int, os.environ['FORCE'].split(',')); Pp, s_, pr = ridge(i, j)
if PICK:
    sc_list = []
    for c in ranked:
        P, ss, pp = ridge(c[1], c[2]); Lt = ss[-1]; inner = (ss > 3) & (ss < Lt - 3); win = np.abs(ss - Lt / 2) < 6
        sc_list.append((float(np.exp(np.log(pp[inner]).mean())) * (np.linalg.norm(P[win][-1] - P[win][0]) / (ss[win][-1] - ss[win][0]))**4 * min(1, Lt / 18), c[1], c[2], P, ss, pp))
    sc_list.sort(key=lambda t: -t[0]); _, i, j, Pp, s_, pr = sc_list[PICK]
sep = float(np.linalg.norm(wrap(nodes[j] - nodes[i]))); Ltot = s_[-1]
mn = float(pr[(s_ > 3) & (s_ < Ltot - 3)].min()); md = float(np.median(pr[(s_ > 3) & (s_ < Ltot - 3)]))
km = np.searchsorted(s_, Ltot / 2); C = Pp[km] % L
k0 = np.searchsorted(s_, Ltot / 2 - 4); k1 = np.searchsorted(s_, Ltot / 2 + 4)
A = Pp[0]; B = Pp[-1]
e1 = (Pp[k1] - Pp[k0]) / np.linalg.norm(Pp[k1] - Pp[k0]); tmp = np.array([0, 0, 1.0]) if abs(e1[2]) < 0.9 else np.array([1.0, 0, 0])
e2 = np.cross(tmp, e1); e2 /= np.linalg.norm(e2); e3 = np.cross(e1, e2); Rm = np.stack([e1, e2, e3])   # Zeilen = neue Achsen
log('Gewählt: Faden Bogen %.1f Mpc/h (Sehne %.1f), Knoten %.2g und %.2g Msun/h, Mitte' % (Ltot, sep, nmass[i], nmass[j]), C)
def loc(P): return wrap(np.asarray(P, np.float64) - C) @ Rm.T
# Teilchen im Radius R um C (periodisch, ohne Doppelte, da R <= L/2)
def grab(R, p=1.0, seed=1):
    rng = np.random.default_rng(seed); out = []
    for s in range(0, NP, 16_000_000):
        x = np.asarray(X[s:s + 16_000_000]); d = wrap(x - C); m = (d * d).sum(1) < R * R
        if p < 1: m &= rng.random(len(x)) < p
        out.append(x[m])
    return np.concatenate(out)
BETA = float(os.environ.get('BETA', 0.8))
def thin(dens, target, seed):
    # Auswahl mit p = min(1, (rho/c)^BETA): dichte Bereiche ganz, Leerräume ausgedünnt (Fäden treten hervor, Voids bleiben dunkel)
    if len(dens) <= target: return np.arange(len(dens))
    lo, hi = 1e-3, 1e6
    for _ in range(60):
        c = np.sqrt(lo * hi); n = np.minimum(1, (dens / c)**BETA).sum()
        lo, hi = (c, hi) if n > target else (lo, c)
    p = np.minimum(1, (dens / c)**BETA); return np.nonzero(np.random.default_rng(seed).random(len(dens)) < p)[0]
DLO, DHI = -1.0, 3.0  # log10(rho/mean) -> 0..255, gleiche Skala für alle Stufen
def dq(r): return np.clip((np.log10(np.maximum(r, 1e-3)) - DLO) / (DHI - DLO) * 255, 0, 255).astype(np.uint8)
def fade(r, R, f0=0.75): t = np.clip((R - r) / (R * (1 - f0)), 0, 1); return (255 * t * t * (3 - 2 * t)).astype(np.uint8)
meta = {}; prev = {}
def export(key, Pl, dens, R, note):
    n = len(Pl); ext = 2 * R * 1.0001
    q = np.clip(np.round((Pl / ext + 0.5) * 65535), 0, 65535).astype(np.uint16)
    r = np.linalg.norm(Pl, axis=1); al = fade(r, R)
    o = np.argsort(-dens) if False else np.random.default_rng(7).permutation(n)   # zufällige Reihenfolge: App kann vorn abschneiden (Ausdünnen)
    buf = q[o, 0].tobytes() + q[o, 1].tobytes() + q[o, 2].tobytes() + dq(dens)[o].tobytes() + al[o].tobytes()
    open(f'{OUT}/{key}.b64.txt', 'w').write(base64.b64encode(buf).decode())
    meta[key] = {'count': n, 'columns': [{'name': 'x', 'type': 'u16'}, {'name': 'y', 'type': 'u16'}, {'name': 'z', 'type': 'u16'}, {'name': 'd', 'type': 'u8'}, {'name': 'a', 'type': 'u8'}],
                 'bytes': len(buf), 'ext': round(ext, 4), 'R': R, 'unit': 'Mpc/h', 'pcPerUnit': round(1e6 / h, 1), 'dLog10': [DLO, DHI], 'model': True, 'note': note}
    prev[key] = (Pl, dens, R); log(key, n, 'Punkte', '%.1f MB b64' % (len(buf) * 4 / 3 / 1e6))
# ---- Stufe 1: Fadenausschnitt, Unterteilchen aus SPH-Kernen ----
R1, R2, R3 = RS
p1 = grab(R1 + 2); P1 = loc(p1); G1 = 160; ext1 = 2 * (R1 + 1); c1 = ext1 / G1
H1, _ = np.histogramdd(P1, bins=G1, range=[[-ext1 / 2, ext1 / 2]] * 3)
rho1 = gaussian_filter(H1, float(os.environ.get('S1', 0.3)) / c1) / (c1**3 * NP / L**3)
gx = (np.arange(G1) + 0.5) * c1 - ext1 / 2; inb = (gx[:, None, None]**2 + gx[None, :, None]**2 + gx[None, None, :]**2) < R1 * R1
rl = loc(Pp); tt = np.linspace(0, 1, 20)[:, None]; rl = np.concatenate([rl[k_] + tt * (rl[k_ + 1] - rl[k_]) for k_ in range(len(rl) - 1)])
GX_ = np.stack(np.meshgrid(gx, gx, gx, indexing='ij'), -1).reshape(-1, 3); dR = cKDTree(rl).query(GX_)[0].reshape(G1, G1, G1); del GX_
TW0, TW1, TFL = float(os.environ.get('TW0', 1.5)), float(os.environ.get('TW1', 4.0)), float(os.environ.get('TFL', 0.12))
u_ = np.clip((dR - TW0) / (TW1 - TW0), 0, 1); tube = 1 - (1 - TFL) * u_ * u_ * (3 - 2 * u_)   # Faden voll, Umgebung schwach (TFL)
w1 = np.where(inb & (rho1 > float(os.environ.get('T1', 3))), np.maximum(rho1, 0)**float(os.environ.get('B1', 1.0)) * tube, 0).ravel(); rng = np.random.default_rng(3)
cell_i = rng.choice(len(w1), NS[0], p=w1 / w1.sum()); ijk = np.stack(np.unravel_index(cell_i, (G1,) * 3), 1)
C1 = (ijk + rng.random((NS[0], 3))) * c1 - ext1 / 2; d1 = rho1.ravel()[cell_i]
log('Stufe 1: Teilchen', len(P1), 'Feldgitter', G1, 'Zelle %.3f' % c1)
export('cw1', C1, d1, R1, 'Fadenausschnitt um die Mitte des Fadens; Punkte aus dem geglätteten Dichtefeld der N-Körper-Teilchen (Gauß 0,3 Mpc/h), Anzahl ~ rho; Umgebung abseits der Fadenachse (> 4 Mpc/h) auf 12 % abgeschwächt')
# ---- Stufe 2: Knoten und Fäden, echte Teilchen ----
p2 = grab(R2); n2 = len(p2); r2 = samp(rhoS, p2); s = thin(r2, NS[1], 4)
export('cw2', loc(p2[s]), r2[s], R2, f'Knoten und Fäden, N-Körper-Teilchen, dichteabhängig ausgewählt (p ~ rho^{BETA}, {len(s)} von {n2})')
# ---- Stufe 3: ganzes Netz als Kugel, zufällige Teilchenauswahl (massentreu), periodisch ohne Wiederholung ----
pf = min(1, 12 * NS[2] / (NP * 4 / 3 * np.pi * R3**3 / L**3))
p3 = grab(R3, pf, 5); r3 = samp(rhoS, p3); s = thin(r3, NS[2], 6); n3 = len(p3); p3, r3 = p3[s], r3[s]
export('cw3', loc(p3), r3, R3, f'Ganzes Netz als Kugel, dichteabhängig ausgewählte Teilchen (p ~ rho^{BETA}, aus Vorauswahl {pf:.3f}), periodische Box ohne Wiederholung')
info = {'sim': open(f'{SIM}/info.txt').read().strip(), 'L': L, 'particleMass': MP, 'center': C.tolist(), 'axes': Rm.tolist(),
        'nodeA': {'pos': loc(A[None])[0].round(3).tolist(), 'mass': nmass[i]}, 'nodeB': {'pos': loc(B[None])[0].round(3).tolist(), 'mass': nmass[j]}, 'ridge': loc(Pp[::3]).round(3).tolist(),
        'filamentLength': float(Ltot), 'nodeDistance': sep, 'filamentMinDensity': mn, 'filamentMedianDensity': md}
for kk in meta: meta[kk]['frame'] = 'Ursprung = Fadenmitte, x = Knoten A -> B'
json.dump({'meta': meta, 'info': info}, open(f'{OUT}/cw-meta.json', 'w'), indent=1, ensure_ascii=False)
np.save(f'{OUT}/_prev.npy', np.array([prev[k_][0].astype(np.float32) for k_ in ('cw1',)], dtype=object), allow_pickle=True)
# ---- Vorschaubilder (Projektion entlang z, Helligkeit additiv wie in der App) ----
from PIL import Image
def img(key, W=1400, th=None):
    Pl, d, R = prev[key]; m = np.ones(len(Pl), bool) if th is None else np.abs(Pl[:, 2]) < th
    ext = 2 * R; H, xe, ye = np.histogram2d(Pl[m, 1], Pl[m, 0], bins=W, range=[[-R, R], [-R, R]], weights=(0.3 + np.asarray(d)[m].clip(0.1, 1e4)**0.0) * (fade(np.linalg.norm(Pl[m], axis=1), R) / 255))
    H = gaussian_filter(H, 0.8); v = np.sqrt(H / np.percentile(H[H > 0], 99.5))
    v = v.clip(0, 1)[::-1]; rgb = np.stack([0.15 + 0.85 * v**0.9, 0.25 * v + 0.65 * v**2.2, 0.45 * v + 0.5 * v**3], -1) * (v[..., None] > 0.003)
    Image.fromarray((rgb.clip(0, 1) * 255).astype(np.uint8)).save(f'{OUT}/vorschau-{key}.png')
img('cw1'); img('cw2', th=8); img('cw3', th=30)
log('fertig')
