"""Overlay a metric grid (metres above ground, metres from axis) on the 1928 elevation scan."""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
src, out = sys.argv[1], sys.argv[2]
z0, z1, half = float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
im = Image.open(src).convert("L")
a = np.asarray(im).astype(float)
# tick rows (px) -> level (m above ground), from the section's dimension column
ticks = [(484, 101.50), (925, 95.92), (1125, 93.32), (1624, 86.92), (2412, 76.62), (2737, 72.47),
         (3423, 63.47), (4119, 54.47), (4797, 45.47), (5515, 36.47), (6209, 27.47)]
y = np.array([t[0] for t in ticks]); z = np.array([t[1] for t in ticks])
b, c = np.polyfit(z, y, 1)          # y = b*z + c
ppm = -b
# elevation axis: symmetry of the shaft between z 40..55
rows = a[int(b * 55 + c):int(b * 40 + c), 2600:3600] < 128
prof = rows.mean(0)
best = min(range(300, 700), key=lambda k: np.abs(prof[k - 300:k] - prof[k:k + 300][::-1]).sum())
ax = 2600 + best
print(f"px/m {ppm:.2f}  axis x {ax}  ground y {c:.0f}")
Y0, Y1 = int(b * z1 + c), int(b * z0 + c)
X0, X1 = int(ax - half * ppm), int(ax + half * ppm)
crop = im.crop((X0, Y0, X1, Y1)).convert("RGB")
d = ImageDraw.Draw(crop)
for zz in np.arange(np.ceil(z0), z1 + 0.01, 1.0):
    yy = b * zz - Y0 + c
    d.line([(0, yy), (crop.width, yy)], fill=(255, 0, 0) if zz % 5 == 0 else (255, 160, 160), width=1)
    d.text((2, yy - 12), f"{zz:.0f}", fill=(255, 0, 0))
for xx in np.arange(-np.floor(half), half + 0.01, 1.0):
    px = ax + xx * ppm - X0
    d.line([(px, 0), (px, crop.height)], fill=(0, 0, 255) if xx % 5 == 0 else (150, 150, 255), width=1)
    d.text((px + 2, 2), f"{xx:.0f}", fill=(0, 0, 255))
s = min(1.0, 1800 / max(crop.size))
crop.resize((int(crop.width * s), int(crop.height * s))).save(out, quality=90)
