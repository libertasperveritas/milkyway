# Beschriftung (Maßstab, "Simulation (Modell)") für pm_render-Bilder.  python3 pm_label.py IN.png OUT.jpg WIDTH_Mpc_h BAR_Mpc_h "Titel" "Zeile2"
import sys
from PIL import Image, ImageDraw, ImageFont
src, out, W, bar, t1, t2 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5], sys.argv[6]
im = Image.open(src).convert('RGB'); w, h = im.size; d = ImageDraw.Draw(im); fs = w // 60
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
f = ImageFont.truetype(F, fs); fsm = ImageFont.truetype(F, int(fs * 0.8))
mpc = bar / 0.6766; mly = mpc * 3.2616
lab = f'{mpc:.0f} Mpc ≈ {mly:.0f} Mio. Lichtjahre' if mly < 1000 else f'{mpc:.0f} Mpc ≈ {mly/1000:.2f} Mrd. Lichtjahre'.replace('.', ',')
bl = bar / W * w; x0 = fs * 2; y0 = h - fs * 4.2
d.line([(x0, y0), (x0 + bl, y0)], fill=(255, 255, 255), width=max(3, fs // 6))
for xx in (x0, x0 + bl): d.line([(xx, y0 - fs * 0.35), (xx, y0 + fs * 0.35)], fill=(255, 255, 255), width=max(3, fs // 6))
d.text((x0, y0 - fs * 1.6), lab, fill=(255, 255, 255), font=f)
d.text((x0, y0 + fs * 0.9), t1, fill=(230, 220, 245), font=fsm)
d.text((x0, y0 + fs * 2.0), t2, fill=(200, 190, 225), font=fsm)
im.save(out, quality=90)
