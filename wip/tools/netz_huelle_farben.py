# Dichte -> Farben nach dem Vorbild der Millennium-Bilder
import numpy as np, base64, json
from scipy.ndimage import gaussian_filter, zoom
from PIL import Image
S = [0, .16, .34, .50, .65, .77, .88, 1.0]
CL = np.array([[6, 3, 20], [30, 18, 72], [70, 32, 118], [128, 48, 142], [190, 70, 128], [232, 118, 92], [252, 188, 88], [255, 252, 200]], np.float32)
def tone(H, mean, sig):
    d = gaussian_filter(H, sig) / mean
    v = np.log10(d + 0.12)
    lo, md, hi = np.percentile(v[::3, ::3], [1.5, 55, 99.92])
    t = np.interp(v, [lo, md, hi], [0.06, 0.36, 0.99]).astype(np.float32)
    rgb = np.stack([np.interp(t, S, CL[:, k]).astype(np.float32) for k in range(3)], -1)
    # Schein um Haufen (in Viertelauflösung)
    hot = np.clip((t - 0.72) / 0.28, 0, 1); q = hot[::4, ::4]
    glow = zoom(gaussian_filter(q, 4.0), 4, order=1)[:H.shape[0], :H.shape[1]]
    rgb += glow[..., None] * np.array([120, 66, 40], np.float32)
    return np.clip(rgb, 0, 255).astype(np.uint8)
A = np.load('/tmp/t/hull/A.npy'); B = np.load('/tmp/t/hull/B.npy'); P = np.load('/tmp/t/hull/P.npy')
out = {'netza': tone(A, A.mean(), 2.6), 'netzb': tone(B, B.mean(), 1.1)}
pm = float(P.mean())
for f in range(6): out[f'huelle{f}'] = tone(P[f], pm, 0.8)
for k, v in out.items():
    Image.fromarray(v).save(f'/tmp/t/hull/{k}.jpg', quality=86, subsampling=1)
