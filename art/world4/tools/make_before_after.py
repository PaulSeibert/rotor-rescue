"""python make_before_after.py OUTDIR ROUND1DIR: round 1 (left) and round 2 (right) of the three hero scenes, stacked, 1x and x2; plus a plinth and water crop pair."""
import sys, os
import numpy as np
from PIL import Image
import w4lib as L
out, r1 = sys.argv[1], sys.argv[2]
rows = []
for n in ("w4-m10-lit-gauntlet", "w4-m11-rooftop-pad-winch", "w4-m12-finale-arena"):
    a = np.array(Image.open(os.path.join(r1, n + ".png")).convert("RGB"))
    b = np.array(Image.open(os.path.join(out, n + ".png")).convert("RGB"))
    rows.append(np.concatenate([a, np.zeros((256, 4, 3), np.uint8) + 255, b], axis=1))
im = np.concatenate([np.concatenate([r, np.zeros((4, r.shape[1], 3), np.uint8) + 255]) for r in rows])
Image.fromarray(im).save(os.path.join(out, "w4-before-after-r2.png"))
L.zoom(Image.fromarray(im), 2).save(os.path.join(out, "w4-before-after-r2-x2.png"))
# the fills: round 1 (6 bodies) and round 2 (10 bodies) over the same 40 columns, bottom half (plinth) and water, taken from the scroll sheets' source maps
a = np.array(Image.open(os.path.join(r1, "w4-m10-district-transitions.png")).convert("RGB"))
b = np.array(Image.open(os.path.join(out, "w4-m10-district-transitions.png")).convert("RGB"))
h = min(a.shape[0], b.shape[0])
c = np.concatenate([a[:h], np.zeros((h, 4, 3), np.uint8) + 255, b[:h]], axis=1)
Image.fromarray(c).save(os.path.join(out, "w4-before-after-transitions-r2.png"))
L.zoom(Image.fromarray(c), 3).save(os.path.join(out, "w4-before-after-transitions-r2-x3.png"))
print("ok")
