# Wachstumskarte: kürzester Weg vom großen Haufen, billig entlang heller Fäden, teuer durch Leerräume
import numpy as np, base64, json, io, sys
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
W = sys.argv[1]  # wip/mw
TMAX, n = 1400.0, 384
def lum(name):
    im = Image.open(io.BytesIO(base64.b64decode(open(f'{W}/{name}.b64.txt').read()))).convert('L').resize((n, n), Image.BOX)
    return np.asarray(im, np.float32) / 255
def cost(L):
    lo, hi = np.percentile(L, [15, 97]); t = np.clip((L - lo) / (hi - lo), 0, 1)
    return 1.0 + 7.0 * (1 - t) ** 2
def solve(pos, c, I, J, src):
    d = np.linalg.norm(pos[I] - pos[J], axis=1) * 0.5 * (c[I] + c[J])
    G = coo_matrix((d, (I, J)), shape=(len(pos),) * 2).tocsr()
    return dijkstra(G, directed=False, indices=src, min_only=True)
def save(name, t):
    v = (np.sqrt(np.clip(t / TMAX, 0, 1)) * 255).astype(np.float32)
    v = gaussian_filter(v, 0.8)
    b = io.BytesIO(); Image.fromarray(v.round().astype(np.uint8)).save(b, 'JPEG', quality=92); raw = b.getvalue()
    open(f'{W}/{name}.b64.txt', 'w').write(base64.b64encode(raw).decode()); return len(raw)
sizes = {}
idx = np.arange(n * n).reshape(n, n)
I = np.concatenate([idx[:, :-1].ravel(), idx[:-1].ravel(), idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel()])
J = np.concatenate([idx[:, 1:].ravel(), idx[1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()])
for name, src_name, width in (('taua', 'netza', 62.0), ('taub', 'netzb', 185.0)):
    L = lum(src_name); yy, xx = np.mgrid[0:n, 0:n]
    pos = np.stack([xx.ravel(), yy.ravel()], 1) * (width / n)
    r = np.hypot(xx - n / 2, yy - n / 2) < 0.06 * n * 62 / width
    src = np.flatnonzero((r & (L >= np.percentile(L[r], 80))).ravel())
    sizes[name] = save(name, solve(pos, cost(L).ravel(), I, J, src).reshape(n, n))
# Würfel: Punkte auf der Kugel, Nachbarn auch über die Kanten
g = (np.arange(n) + 0.5) / n * 2 - 1; su, tv = np.meshgrid(g, g); one = np.ones_like(su)
F = [(one, -tv, -su), (-one, -tv, su), (su, one, tv), (su, -one, -tv), (su, -tv, one), (-su, -tv, -one)]
dirs = np.concatenate([np.stack(f, -1).reshape(-1, 3) for f in F]); dirs /= np.linalg.norm(dirs, axis=1)[:, None]
L = np.concatenate([lum(f'huelle{k}').ravel() for k in range(6)])
_, nb = cKDTree(dirs).query(dirs, 9)
I2 = np.repeat(np.arange(len(dirs)), 8); J2 = nb[:, 1:].ravel(); m = I2 < J2; I2, J2 = I2[m], J2[m]
src = np.flatnonzero((dirs[:, 2] > np.cos(0.035)) & (L > 0.5))
if not len(src): src = np.flatnonzero(dirs[:, 2] > np.cos(0.02))
t = solve(dirs * 170.0, cost(L), I2, J2, src).reshape(6, n, n)
for k in range(6): sizes[f'tau{k}'] = save(f'tau{k}', t[k])
m = json.load(open(f'{W}/meta.json'))
for k, v in sizes.items():
    m[k] = {'raw': True, 'count': v, 'bytes': v, 'columns': [{'name': 'jpg', 'type': 'u8'}], 'model': True, 'note': 'Wachstumskarte der Netz-Hülle (Weg vom großen Haufen entlang der Fäden)'}
json.dump(m, open(f'{W}/meta.json', 'w'), ensure_ascii=False)
print(sizes, np.percentile(t, [1, 50, 99]).round())
