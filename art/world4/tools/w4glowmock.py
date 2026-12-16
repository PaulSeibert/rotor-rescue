"""Job 6j (SPEC 14.33): the lens glow reference crops. Windows or WSL Python (Pillow, numpy), no network, deterministic.
   python w4glowmock.py OUTDIR [TOOLS_DIR_OF_THE_OLD_CODE]

Writes, for each baked lamp (T0, T2 and T1 with its base), a 3x crop of the strip with the engine's beam (a COLOR00 span, behind every tile pixel) ending on the lamp's lens at a steep
and a shallow angle, in the plain state and in the lock state: glow-<tower>-<state>-x3.png. With a second argument (the tools directory of the build before the glow) each crop is
written as before (top) over after (bottom): glow-compare-<tower>-<state>-x3.png.  Run the module twice (once per code tree) to get the two halves; compare.py-style joining is done here.
"""
import os
import sys
import copy

here = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("W4_ROOT", os.path.normpath(os.path.join(here, "..", "..", "..")))
sys.path.insert(0, here)
import numpy as np
from PIL import Image
import w4lib as L
import w4city as C
import w4scene as S
import w4maps as MP
import w4bake as K
import w4bakemock as MK

M = L.MISSIONS[0]
CROPS = {"T0": (K.T0_COL, 3264, 138), "T2": (K.T2_COL, 2040, 142), "T1": (K.T1_COL, 3264, 160)}


def frames(outdir):
    out = {}
    city = MK.planned_city()
    far = S.far_plane(M, *MK.SPEC_FAR)
    xt, _ = K.build()
    for tag, (col, cam, lens) in CROPS.items():
        for state in ("plain", "lock"):
            c2 = copy.deepcopy(city)
            if state == "lock":
                x0 = col * 16
                r0 = c2.artrow.get(col, c2.surface[col]) - K.SURF
                c2.strip[r0:r0 + 24, x0:x0 + 16] = xt["sl_head_tell" if tag == "T1" else "lamp_tell"]
            tiles = []
            for ang in (-24, 24, -55, 55):          # two steep, two shallow (the engine's slopes run about 20-70 degrees from vertical)
                bl = [C.Beam(MK.lens_x(col, cam), lens, ang, ln=100, state=("lock" if state == "lock" else "sweep"))]
                img, pl = MK.frame(c2, far, cam, beams=bl, top=lens - 34, bottom=lens + 22)
                x = col * 16 - cam
                tiles.append(img[:, max(0, x - 40):x + 56])
            w = min(t.shape[1] for t in tiles)
            out[(tag, state)] = np.concatenate([t[:, :w] for t in tiles], axis=1)
    return out


def main(argv):
    outdir = argv[0]
    os.makedirs(outdir, exist_ok=True)
    for (tag, state), img in frames(outdir).items():
        Image.fromarray(img).resize((img.shape[1] * 3, img.shape[0] * 3), Image.NEAREST).save(os.path.join(outdir, "glow-%s-%s-x3.png" % (tag, state)))
        np.save(os.path.join(outdir, "glow-%s-%s.npy" % (tag, state)), img)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
