"""python make_before_after_r4.py ROUND3_DIR [OUT]: round 3 (left) vs round 4 (right) sheets:
w3-before-after-r4.png      the three mock-ups side by side at x2 (three rows, round 3 left, round 4 right)
w3-fills-r3-r4-x4.png       the 16 fills of each round side by side (rows 0-125; M8 pens), the red tick = row 21, the white tick = the round-3 join (row 63)
w3-seam-r3-r4-x6.png        the lower part of a long flat wall (M8, round 3 vs round 4), zoomed
ROUND3_DIR holds the round-3 images (Downloads/world3-mockups/round3) and the round-3 fills come from ROUND3_FILLS (an npy written by
dump_fills.py in the round-3 tree)."""
import sys, os
import numpy as np
from PIL import Image
import w3lib as L, w3tiles as T

r3 = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else L.OUT
names = ["m7-foothills", "m8-high-pass", "m9-cliff-ledges"]
tiles = []
for n in names:
    a = Image.open(os.path.join(r3, "w3-%s.png" % n)).convert("RGB")
    b = Image.open(os.path.join(out, "w3-%s.png" % n)).convert("RGB")
    row = Image.new("RGB", (a.width * 4 + 8, a.height * 2), (255, 0, 255))
    row.paste(a.resize((a.width * 2, a.height * 2), Image.NEAREST), (0, 0))
    row.paste(b.resize((b.width * 2, b.height * 2), Image.NEAREST), (a.width * 2 + 8, 0))
    tiles.append(row)
sheet = Image.new("RGB", (tiles[0].width, sum(t.height for t in tiles) + 8 * 2), (255, 0, 255))
y = 0
for t in tiles:
    sheet.paste(t, (0, y))
    y += t.height + 8
sheet.save(os.path.join(out, "w3-before-after-r4.png"))
print("w3-before-after-r4.png", sheet.size)

# fills: round 3 from the npy, round 4 built now
old = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fills_r3.npy"))
new = np.stack([f[2] for f in T.build_fills()])
M = L.MISSIONS[1]
pal = [(0, 0, 0)] + [L.rgb12(c) for c in M["strip"]]


def render(fl, join=None):
    n = len(fl)
    img = np.zeros((126, n * 18 + 4, 3), np.uint8)
    img[:] = L.rgb12(0x334)
    for i, p in enumerate(fl):
        x0 = 4 + i * 18
        img[:, x0:x0 + 16] = np.array(pal, np.uint8)[p]
        img[21, x0 - 3:x0 - 1] = (255, 0, 0)
        if join:
            img[join, x0 - 3:x0 - 1] = (255, 255, 255)
    return img


a, b = render(old, 63), render(new)
sep = np.zeros((10, a.shape[1], 3), np.uint8)
sep[:] = (255, 0, 255)
im = Image.fromarray(np.vstack([a, sep, b]))
im.resize((im.width * 4, im.height * 4), Image.NEAREST).save(os.path.join(out, "w3-fills-r3-r4-x4.png"))
print("w3-fills-r3-r4-x4.png")

# a long flat wall: the same 5 columns of fill repeated is not the game; use the real M8 strip of both rounds (old strip dumped as npy)
olds = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "strip_m8_r3.npy"))
import w3scenes as S
news = S.build(1, with_far=False)["terrain"].strip


def strip_img(st, x0, x1, y0=40, y1=126):
    seg = st[y0:y1, x0:x1]
    im = np.array(pal, np.uint8)[seg]
    return im


A_ = strip_img(olds, 80, 400)
B_ = strip_img(news, 80, 400)
sep = np.zeros((6, A_.shape[1], 3), np.uint8)
sep[:] = (255, 0, 255)
im = Image.fromarray(np.vstack([A_, sep, B_]))
im.resize((im.width * 3, im.height * 3), Image.NEAREST).save(os.path.join(out, "w3-seam-r3-r4-x3.png"))
print("w3-seam-r3-r4-x3.png")
