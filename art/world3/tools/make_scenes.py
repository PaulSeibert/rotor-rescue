"""python make_scenes.py [OUTDIR]: the three mock-up screens at true size and x3 (out/w3-m7-foothills.png ...)"""
import sys, os
from PIL import Image
import w3lib as L, w3scenes as S

out = sys.argv[1] if len(sys.argv) > 1 else L.OUT
names = ["m7-foothills", "m8-high-pass", "m9-cliff-ledges"]
for mi in range(3):
    sc = S.build(mi)
    img, tag = S.frame(sc, 0)
    im = Image.fromarray(img, "RGB")
    im.save(os.path.join(out, "w3-%s.png" % names[mi]))
    L.zoom(im, 3).save(os.path.join(out, "w3-%s-x3.png" % names[mi]))
    print(names[mi], "ok")
