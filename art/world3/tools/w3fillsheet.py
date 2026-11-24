"""python w3fillsheet.py OUT.png [mission 0-2] [zoom] [tile]: the 16 fills side by side (rows 0-125; a tick marks row 21 = first stored row),
and, below, each fill tiled 3 columns wide in a strip, so joins and structure can be judged at real size and zoomed."""
import sys
import numpy as np
from PIL import Image
import w3lib as L, w3tiles as T

out = sys.argv[1]
mi = int(sys.argv[2]) if len(sys.argv) > 2 else 1
zm = int(sys.argv[3]) if len(sys.argv) > 3 else 4
M = L.MISSIONS[mi]
pal = [(0, 0, 0)] + [L.rgb12(c) for c in M["strip"]]
fills = T.build_fills()
if len(sys.argv) > 4:
    a_, b_ = [int(v) for v in sys.argv[4].split("-")]
    fills = fills[a_:b_ + 1]
W = len(fills) * 18 + 4
img = np.zeros((126, W, 3), np.uint8)
img[:] = L.rgb12(0x334)
for i, f in enumerate(fills):
    p = f[2]
    x0 = 4 + i * 18
    for y in range(126):
        for x in range(16):
            img[y, x0 + x] = pal[p[y, x]]
    img[21, x0 - 3:x0 - 1] = (255, 0, 0)
Image.fromarray(img).resize((W * zm, 126 * zm), Image.NEAREST).save(out)
print(out, img.shape)
