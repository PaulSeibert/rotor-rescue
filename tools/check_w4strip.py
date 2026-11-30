#!/usr/bin/env python3
"""Does World 4's terrain strip stream without popping or a missing column? (SPEC 14.7; the strip renderer's proof in vAmiga.)

Takes the screenshots of tests/w4strip.agk (`agk test -p a500 w4strip` leaves build/agk/<profile>/w4strip/<shot>.screen.png), finds for each the camera x
at which the art pass's own raster of mission 10's strip (art/world4 `w4city.City`, the style pass's column planner: the same columns the converter packs into
disk/data/w4_m10.bin) matches the picture best, and reports the mismatching pixels of lines 143-255 (the chopper's box left out where it is low). A column that
was not drawn, a stale column, a wrong tile or fill, or a seam shows as a block of mismatches at a 16 px edge.

    python tools/check_w4strip.py [--dir DIR] [PROFILE] [SHOT ...]       (Windows Python: Pillow and numpy; exit 1 on a mismatch over 0.05 %)
"""
import os
import sys

import numpy as np
from PIL import Image

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.normpath(os.path.join(here, ".."))
sys.path.insert(0, os.path.join(root, "art", "tools"))
import make_world4_disk as M   # noqa: E402

STRIP_Y, ROWS = 130, 126
CHECK_FROM = 143
# the shots with the chopper low (on the pad bed): its box in screen px (x0, y0, x1, y1), not the strip
CHOPPER_LOW = {"start": (180, 165, 250, 215), "end": (180, 165, 250, 215)}
SHOTS = ["start"] + ["fly%d" % i for i in range(1, 9)] + ["end"]


def main(argv):
    argv = list(argv)
    base = None
    if "--dir" in argv:                                 # the screenshots of an `agk run -o DIR` instead of an `agk test`
        i = argv.index("--dir")
        base = argv[i + 1]
        del argv[i:i + 2]
    profile = argv[0] if argv else "a500"
    art = M.find_art([])
    A = M.Art(art)
    key, idx, rawfar, shift, seed = M.MISSION_SPECS[0]
    strip = M.plan_city(A, key, idx, seed).strip        # 126 x 3584 pens
    L = A.L
    pal = np.array([(0, 0, 0)] + [L.rgb12(c) for c in L.MISSIONS[idx]["strip"]], np.uint8)
    base = base or os.path.join(root, "build", "agk", profile, "w4strip")
    shots = argv[1:] or SHOTS
    cols_total = strip.shape[1]
    bad_total = 0
    for name in shots:
        path = os.path.join(base, name + ".screen.png")
        im = np.array(Image.open(path).convert("RGB"))
        part = im[CHECK_FROM:256]                       # 113 x 320 x 3
        best = None
        sub = slice(0, 113, 4)                          # a quarter of the rows to find the camera, all of them to count
        for cam in range(0, cols_total - 320 + 1):
            win = strip[CHECK_FROM - STRIP_Y:, cam:cam + 320]
            w = win[sub]
            n = int((((pal[w] != part[sub]).any(axis=2)) & (w > 0)).sum())
            if best is None or n < best[0]:
                best = (n, cam)
        cam = best[1]
        win = strip[CHECK_FROM - STRIP_Y:, cam:cam + 320]
        m = win > 0
        diff = (pal[win] != part).any(axis=2) & m
        if name in CHOPPER_LOW:
            x0, y0, x1, y1 = CHOPPER_LOW[name]
            diff[max(0, y0 - CHECK_FROM):max(0, y1 - CHECK_FROM), x0:x1] = False
        total = int(m.sum())
        bad = int(diff.sum())
        pct = 100.0 * bad / max(1, total)
        cols_bad = sorted({(cam + int(x)) // 16 for x in np.nonzero(diff.any(axis=0))[0]})
        print("%-7s cam %4d: %5d of %6d rock pixels differ (%.3f %%)%s" % (name, cam, bad, total, pct,
              ("; map columns %s" % cols_bad) if bad else ""))
        if pct > 0.05:
            bad_total += 1
    print("check_w4strip:", "FAIL" if bad_total else "ok")
    return 1 if bad_total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
