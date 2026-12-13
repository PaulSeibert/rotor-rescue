#!/usr/bin/env python3
"""How much of World 4's searchlight beams does each layer hide? (job 6i; the measure for a fix of the beams' look against the far skyline)

The beams are COLOR00 spans (src/main.c cwBeamSpans: every chain MOVE writes COLOR00), so a beam only shows on backdrop pixels: every PF1 and PF2 pixel is in
front of it. Since SPEC 14.29 each beam stands on a lamp baked into the strip (A line 138, B 160), below the far skyline (PF2, lines 88-129, silhouettes on
91-125), so the light of a near lamp passes BEHIND the far city.

Per shot of tests/w4beams.agk (or --dir DIR, `agk run -o DIR`): the checker's model of the chains (tools/check_w4beams.py: what the copper would show on a bare
backdrop; the sweep frame and lock found from lines 24-87 as the checker does) against the picture; every model beam pixel is classed by what covers it:
  shown   the picture has the model's beam colour (the backdrop shows),
  far     the far skyline's raster has a pen there (PF2 in front),
  strip   the strip's raster has a pen there (PF1/PF2 tiles: the baked towers, lamps, crane, buildings),
  other   anything else (BOBs, the chopper's sprites, text).
Prints the shares per band: the sky (36-87), the far skyline (88-129), the haze and strip (130-160).

    python3 tools/check_w4layers.py [--dir DIR] [--out DIR] [--min-far N] [PROFILE] [SHOT ...]
      --min-far N   exit 1 when any shot shows less than N % of its beam pixels in the far skyline band (the red check for a beam in front of PF2)
      --out DIR     also write per shot a 3x false-colour map (shown white, far magenta, strip cyan, other orange) and the unoccluded model
"""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_w4beams as C   # noqa: E402

LAYER_RGB = {"shown": (255, 255, 255), "far": (255, 0, 255), "strip": (0, 200, 255), "other": (255, 160, 0)}
BANDS = (("sky 36-87", 36, 88), ("far 88-129", 88, 130), ("haze 130-160", 130, 161))
SHOTS = ["still1", "caught", "locked", "freed", "leave1", "leave2", "enter1", "fly2", "back", "east2"]


def camera(im, strip, spal):
    """the camera x of a picture: the strip's raster against lines 143-255 (as check_w4beams)"""
    part = im[143:256]
    best = None
    sub = slice(0, 113, 4)
    for cam in range(0, strip.shape[1] - 320 + 1):
        w = strip[143 - C.STRIP_Y:, cam:cam + 320][sub]
        cnt = int((((spal[w] != part[sub]).any(axis=2)) & (w > 0)).sum())
        if best is None or cnt < best[0]:
            best = (cnt, cam)
    return best[1]


def classify(sky, strip, far, im, cam, frame, lock):
    """-> (img, beam, classes): the model with the beams, the model's beam pixels, and their class masks (rows from line 24)"""
    img, _ = sky.predict(frame, lock, C.NROWS, cam)
    base, _ = sky.predict(None, 0, C.NROWS, cam)
    beam = (img != base).any(axis=2)
    act = im[24:24 + C.NROWS]
    shown = beam & (act == img).all(axis=2)
    farm = np.zeros_like(beam)
    cols = (np.arange(320) + (cam >> 2)) % 320
    for r in range(far.shape[0]):
        if 0 <= C.FAR_Y + r - 24 < C.NROWS:
            farm[C.FAR_Y + r - 24] = far[r, cols] > 0
    stripm = np.zeros_like(beam)
    for r in range(strip.shape[0]):
        if 0 <= C.STRIP_Y + r - 24 < C.NROWS:
            stripm[C.STRIP_Y + r - 24] = strip[r, cam:cam + 320] > 0
    lost = beam & ~shown
    cls = {"shown": shown, "strip": lost & stripm, "far": lost & ~stripm & farm}
    cls["other"] = lost & ~cls["strip"] & ~cls["far"]
    return img, beam, cls


def main(argv):
    argv = list(argv)
    opts = {}
    for k in ("--dir", "--out", "--min-far"):
        if k in argv:
            i = argv.index(k)
            opts[k] = argv[i + 1]
            del argv[i:i + 2]
    profile = argv[0] if argv else "a500"
    shots = argv[1:] or SHOTS
    base_dir = opts.get("--dir") or os.path.join(C.root, "build", "agk", profile, "w4beams")
    out = opts.get("--out")
    min_far = int(opts["--min-far"]) if "--min-far" in opts else None
    sky = C.Sky(profile)
    strip, far, spal, *_ = C.load_world(profile)
    fails = 0
    for name in shots:
        p = os.path.join(base_dir, name + ".screen.png")
        if not os.path.exists(p):
            continue
        im = np.array(Image.open(p).convert("RGB"))
        cam = camera(im, strip, spal)
        cands = [(0, 0)] if name in C.FROZEN else [(f, lk) for f in range(512) for lk in (0, 1)]
        best = None
        for f, lk in cands:
            img, _ = sky.predict(f, lk, 64, cam)
            n = int((im[24:88] != img[:64]).any(axis=2).sum())
            if best is None or n < best[0]:
                best = (n, f, lk)
        _n, frame, lock = best
        img, beam, cls = classify(sky, strip, far, im, cam, frame, lock)
        line = "%-7s cam %4d frame %3d lock %d" % (name, cam, frame, lock)
        far_shown = None
        for bn, a, b in BANDS:
            sl = slice(a - 24, b - 24)
            tot = int(beam[sl].sum())
            if not tot:
                continue
            pc = {k: 100 * int(m[sl].sum()) // tot for k, m in cls.items()}
            line += " | %s: %d px, shown %d%%, far %d%%, strip %d%%, other %d%%" % (bn, tot, pc["shown"], pc["far"], pc["strip"], pc["other"])
            if a == 88:
                far_shown = pc["shown"]
        ok = min_far is None or far_shown is None or far_shown >= min_far
        print(("" if min_far is None else ("PASS " if ok else "FAIL ")) + line)
        fails += not ok
        if out:
            os.makedirs(out, exist_ok=True)
            vis = (im.astype(np.int32) // 3).astype(np.uint8)
            for k, m in cls.items():
                vis[24:24 + C.NROWS][m] = LAYER_RGB[k]
            Image.fromarray(vis).resize((960, 768), Image.NEAREST).save(os.path.join(out, "layers-%s-x3.png" % name))
            mi = im.copy()
            mi[24:24 + C.NROWS][beam] = img[beam]
            Image.fromarray(mi).resize((960, 768), Image.NEAREST).save(os.path.join(out, "unoccluded-%s-x3.png" % name))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
