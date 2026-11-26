"""python make_before_after_r3.py OUTDIR ROUND2DIR: round 2 (left) against round 3 (right): the harbour, the wisps, the cards and the long-run rhythm."""
import sys, os
import numpy as np
from PIL import Image
import w4lib as L

out, r2 = sys.argv[1], sys.argv[2]


def load(d, n):
    return np.array(Image.open(os.path.join(d, n + ".png")).convert("RGB"))


def pair(a, b):
    h = max(a.shape[0], b.shape[0])
    pad = lambda x: np.concatenate([x, np.zeros((h - x.shape[0], x.shape[1], 3), np.uint8)]) if x.shape[0] < h else x
    return np.concatenate([pad(a), np.zeros((h, 4, 3), np.uint8) + 255, pad(b)], axis=1)


def save(img, name, z=(1, 2)):
    im = Image.fromarray(img)
    for k in z:
        (im if k == 1 else L.zoom(im, k)).save(os.path.join(out, name + ("" if k == 1 else "-x%d" % k) + ".png"))


# the harbour and the wisps: the M10 scene's top (sky and haze) and the round-2 harbour strip against the new crossing
save(pair(load(r2, "w4-m10-lit-gauntlet"), load(out, "w4-m10-lit-gauntlet")), "w4-before-after-r3-wisps")
a = load(r2, "w4-m10-district-transitions")[:156]
b = load(out, "w4-m10-water-crossing")
save(pair(a, b), "w4-before-after-r3-harbour")
# the cards
rows = []
for n in ("w4-card-m11", "w4-card-m12"):
    rows.append(pair(load(r2, n), load(out, n)))
save(np.concatenate([rows[0], np.zeros((4, rows[0].shape[1], 3), np.uint8) + 255, rows[1]]), "w4-before-after-r3-cards")
# the rhythm: the M11 scroll sheet
save(pair(load(r2, "w4-scroll-m11-burning-block"), load(out, "w4-scroll-m11-burning-block")), "w4-before-after-r3-rhythm", z=(1,))
print("ok")
