# Zoomkette für das Endbild: gleiche 2D-Zel'dovich-Felder wie web2d.py (gleiche Zufallszahlen), Teilchen nur im Fenster um einen Haufen, fein abgetastet.
import sys, numpy as np, json, base64
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]
rng = np.random.default_rng(77); N = 2048
k1 = np.fft.fftfreq(N) * 2 * np.pi; kx, ky = np.meshgrid(k1, k1, indexing='ij'); k = np.sqrt(kx**2 + ky**2); k[0, 0] = 1
def field(slope, kc, amp):
    P = k**slope * np.exp(-(k / kc)**2); P[0, 0] = 0
    g = (rng.normal(size=k.shape) + 1j * rng.normal(size=k.shape)) * np.sqrt(P)
    d = [np.fft.ifft2(1j * kk / k**2 * g).real for kk in (kx, ky)]
    s = np.sqrt(np.mean(d[0]**2 + d[1]**2)); return [(x * amp / s).astype(np.float32) for x in d]
dA = field(-1.4, 0.35, 70.0); dB = field(-0.6, 1.4, 12.0)
D = [dA[0] + dB[0], dA[1] + dB[1]]
H = np.load('/tmp/web2d.npy').astype(float)[:2048, :1536]
def blur(a, s):
    kx_ = np.fft.fftfreq(a.shape[1])[None, :] * 2 * np.pi; ky_ = np.fft.fftfreq(a.shape[0])[:, None] * 2 * np.pi
    return np.fft.ifft2(np.fft.fft2(a) * np.exp(-0.5 * (kx_**2 + ky_**2) * s * s)).real
Hb = blur(H, 8.0); m = np.zeros_like(Hb); m[500:1548, 400:1136] = 1
nx, ny = np.unravel_index(np.argmax(Hb * m), Hb.shape); print('Knoten', nx, ny, flush=True)
def bil(F, x, y):
    x = x % N; y = y % N; x0 = np.floor(x).astype(np.int64); y0 = np.floor(y).astype(np.int64); fx = x - x0; fy = y - y0; x1 = (x0 + 1) % N; y1 = (y0 + 1) % N
    return F[x0, y0] * (1 - fx) * (1 - fy) + F[x1, y0] * fx * (1 - fy) + F[x0, y1] * (1 - fx) * fy + F[x1, y1] * fx * fy
def render(f, dots):
    We, He = 2048 / f, 1536 / f; ex0, ey0 = nx - We / 2, ny - He / 2; sp = 1.0 / f; pad = 420
    qx = np.arange(ex0 - pad, ex0 + We + pad, sp, dtype=np.float32); Hm = np.zeros((2048, 1536))
    for ys in np.array_split(np.arange(ey0 - pad, ey0 + He + pad, sp, dtype=np.float32), 24):
        X, Y = np.meshgrid(qx, ys, indexing='ij'); px = X + bil(D[0], X, Y); py = Y + bil(D[1], X, Y)
        h, _, _ = np.histogram2d(px.ravel(), py.ravel(), bins=[2048, 1536], range=[[ex0, ex0 + We], [ey0, ey0 + He]]); Hm += h
    return Hm * sp * sp * f * f           # Massendichte pro Bildpixel in L1-Einheiten ≈ 1 im Mittel
# Referenz-Normierung aus Stufe 1
def tonemap_params(Hx):
    return None
def nrm(v, lo, hi): return np.clip((v - lo) / (hi - lo), 0, 1)
fine1 = np.log10(blur(H, 0.8) + 1.0); mid1 = np.log10(blur(H, 4.0) + 0.5); gl1 = blur(H, 7.0)
P = dict(f_lo=np.percentile(fine1, 2), f_hi=np.percentile(fine1, 99.7), m_lo=np.percentile(mid1, 5), m_hi=np.percentile(mid1, 99.9), g_lo=np.percentile(gl1, 30), g_hi=np.percentile(gl1, 99.95))
stops = [(0.0, (22, 12, 70)), (0.22, (62, 26, 128)), (0.45, (112, 36, 140)), (0.68, (206, 66, 118)), (0.86, (252, 150, 78)), (1.0, (255, 246, 196))]
xk = [a for a, _ in stops]
def colour(Hx, sig=(0.8, 4.0, 7.0), gboost=1.0):
    fine = nrm(np.log10(blur(Hx, sig[0]) + 1.0), P['f_lo'], P['f_hi']); mid = nrm(np.log10(blur(Hx, sig[1]) + 0.5), P['m_lo'], P['m_hi']); glow = nrm(blur(Hx, sig[2]), P['g_lo'], P['g_hi']) ** 1.6
    t = np.clip(0.62 * fine + 0.42 * mid + 0.32 * glow * gboost, 0, 1) ** 0.8
    img = np.zeros(t.shape + (3,))
    for c in range(3): img[..., c] = np.interp(t, xk, [col[c] for _, col in stops])
    return Image.fromarray(img.astype(np.uint8)).convert('RGB').resize((1600, 1200), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.5, percent=60, threshold=2))
for name, f, dots in (('cosimg2', 2.6, 8000), ('cosimg3', 6.5, 14000)):
    Hm = render(f, dots).T[:1536, :2048] if False else render(f, dots)
    Hm = Hm[:2048, :1536].T
    # Teilhalos: Punkte zufällig ∝ Dichte^1,5
    w = Hm.ravel()**1.5; w /= w.sum(); idx = np.random.default_rng(5).choice(w.size, dots, p=w); dd = np.zeros_like(Hm).ravel(); np.add.at(dd, idx, 1.0); dd = dd.reshape(Hm.shape)
    Hm2 = Hm + blur(dd, 1.2) * 40.0
    im = colour(Hm2 * 1.0, sig=(0.9 + 0.1 * f, 4.0 * f ** 0.5, 7.0 * f ** 0.5), gboost=1.0)
    im.save(f'{OUT}/{name}.jpg', quality=86)
    buf = open(f'{OUT}/{name}.jpg', 'rb').read(); open(f'{OUT}/{name}.b64.txt', 'w').write(base64.b64encode(buf).decode())
    m_ = json.load(open(f'{OUT}/meta.json')); m_[name] = {'count': 0, 'columns': [], 'bytes': len(buf), 'raw': True}; json.dump(m_, open(f'{OUT}/meta.json', 'w')); print(name, len(buf), flush=True)
json.dump({'nx': float(nx) / 2048, 'ny': float(ny) / 1536}, open('/tmp/web_node.json', 'w')); print('fertig')
