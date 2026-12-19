#!/usr/bin/env python3
"""Does World 4's sky show the block's gradient and its four wisps, and nothing else? (SPEC 14.9; the sky's proof in vAmiga.)

Takes the screenshots of tests/w4sky.agk (`agk test -p a500 --only w4sky` leaves build/agk/<profile>/w4sky/<shot>.screen.png, 320 x 256 game coordinates; or
`--dir DIR` for an `agk run -o DIR`) and checks, per shot and for the OCS profiles and the A1200 alike:
  1. every pixel of the sky rows 24-87 (nothing but the sky there: the far skyline starts at line 88) is the colour of its line in the block's gradient
     (disk/data/w4_m10.bin: the OCS words as nibbles x 17, the AGA long words on the A1200), except the chopper's colours: World 3's far-sky dashes (6 items,
     3 rows, y 27-112, drawn in the wisp colours) are gone from World 4;
  2. the haze: every pixel of the rows 130-255 that the terrain strip leaves empty (the strip's own raster at the camera that matches the picture, as
     tools/check_w4strip.py finds it) is the colour of its line, or a wisp's, or the chopper's;
  3. the wisps (ECS and AGA: a500-ks31, a1200): the pixels in the wisp colours (colours 29-31, the mission's `wisp` palette) that are not simply the
     line's own colour lie in the four 16 x 8 boxes on game lines 100, 118, 140 and 160 and every one of them is the pen of that wisp's shape (the block's wisp
     part) at one x per wisp; the x of each visible wisp says the camera / 8 it was placed for, and these agree with each other and with the camera of the strip
     (+-1: the sprite list is written a picture after the map moves); where the terrain strip is solid under a wisp the pixel is the strip's, not the wisp's (the
     wisps are behind both playfields). OCS (a500, a500-aros): channel 6 loses its second DMA slot at DDFSTRT $30 (SPEC 14.9), so NO wisp is drawn: no pixel of the
     rows 24-255 may be in the wisp colours unless the line's own gradient colour is that colour.

    python tools/check_w4sky.py [--dir DIR] [PROFILE] [SHOT ...]       (Windows Python: Pillow and numpy; exit 1 on a failed check)
"""
import os
import re
import struct
import sys

import numpy as np
from PIL import Image

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.normpath(os.path.join(here, ".."))
sys.path.insert(0, os.path.join(root, "art", "tools"))
import make_world4_disk as M   # noqa: E402

STRIP_Y, ROWS = 130, 126
SHOTS = ["sky1", "sky2", "sky3", "sky4", "sky5"]
STILL = {"sky1", "sky5"}      # the camera is not moving: the wisps must be exactly where logicW4WispX puts them (the others may lag a picture)
WISP_COLOURS_OCS = None
CHOPPER = {0x111, 0x445, 0x778, 0xAAB, 0xEEE, 0xD22, 0x811, 0x38D, 0xBEF, 0xF70, 0xFE4}   # the chopper's colours 17-27 (art/chopper.txt): never the sky's


def defines(path):
    d = {}
    for line in open(path, encoding="utf8"):
        m = re.match(r"#define (\w+) (-?\d+)", line)
        if m:
            d[m.group(1)] = int(m.group(2))
    return d


def rgb12(c):
    return ((c >> 8) & 15) * 17, ((c >> 4) & 15) * 17, (c & 15) * 17


def main(argv):
    argv = list(argv)
    base = None
    if "--dir" in argv:
        i = argv.index("--dir")
        base = argv[i + 1]
        del argv[i:i + 2]
    profile = argv[0] if argv else "a500"
    shots = argv[1:] or SHOTS
    aga = profile == "a1200"
    wisps_on = profile in ("a500-ks31", "a1200")     # ECS Denise or AGA; OCS (a500, a500-aros) draws none
    D = defines(os.path.join(root, "src", "world4_art.h"))
    blob = open(os.path.join(root, "disk", "data", "w4_m10.bin"), "rb").read()
    o = D["WORLD4_M10_SKYAGA_OFFS" if aga else "WORLD4_M10_SKYOCS_OFFS"]
    n = M.SKY_LINES
    if aga:
        sky = [struct.unpack(">I", blob[o + 4 * i:o + 4 * i + 4])[0] for i in range(n)]
        o = D["WORLD4_M10_HAZEAGA_OFFS"]
        haze = [struct.unpack(">I", blob[o + 4 * i:o + 4 * i + 4])[0] for i in range(M.HAZE_LINES)]
        lines = [((c >> 16) & 255, (c >> 8) & 255, c & 255) for c in sky + haze]
    else:
        sky = [struct.unpack(">H", blob[o + 2 * i:o + 2 * i + 2])[0] for i in range(n)]
        o = D["WORLD4_M10_HAZEOCS_OFFS"]
        haze = [struct.unpack(">H", blob[o + 2 * i:o + 2 * i + 2])[0] for i in range(M.HAZE_LINES)]
        lines = [rgb12(c) for c in sky + haze]
    lines = np.array(lines, np.uint8)                    # 232 lines: game lines 24-255
    art = M.find_art([])
    A = M.Art(art)
    L = A.L
    key, idx, rawfar, shift, seed = M.MISSION_SPECS[0]
    Mi = L.MISSIONS[idx]
    strip = M.plan_city(A, key, idx, seed).strip         # 126 x 3584 pens
    far = A.S.far_plane(L.MISSIONS[idx], rawfar, shift, A.C.FAR_SQUASH[key])   # 42 x 320 pens, the far skyline's loop at 1/4 speed
    spal = np.array([(0, 0, 0)] + [L.rgb12(c) for c in Mi["strip"]], np.uint8)
    wpal = [None] + [L.rgb12(c) for c in Mi["wisp"]]
    wcols = {wpal[p]: p for p in (1, 2, 3)}
    wo = D["WORLD4_M10_WISPS_OFFS"]
    shapes = []
    for it in range(4):
        sp = blob[wo + it * M.WISP_SPR_BYTES:wo + (it + 1) * M.WISP_SPR_BYTES]
        a = np.zeros((8, 16), np.uint8)
        for r in range(8):
            lo, hi = struct.unpack(">HH", sp[4 + r * 4:8 + r * 4])
            for x in range(16):
                a[r, x] = ((lo >> (15 - x)) & 1) | (((hi >> (15 - x)) & 1) << 1)
        shapes.append(a)
    src = open(os.path.join(root, "src", "logic.c"), encoding="utf8").read()
    mt = re.search(r"g_pW4Wisp\[W4_WISP_COUNT\] = \{(.*?)\};", src)
    wisps = [tuple(int(v) for v in t) for t in re.findall(r"\{(\d+), (\d+), (\d+), (-?\d+)\}", mt.group(1))]   # (y, h, item, base x)
    chop = {rgb12(c) for c in CHOPPER}
    base = base or os.path.join(root, "build", "agk", profile, "w4sky")
    fails = 0

    def ok(cond, msg):
        nonlocal fails
        print(("PASS " if cond else "FAIL ") + msg)
        if not cond:
            fails += 1

    for name in shots:
        im = np.array(Image.open(os.path.join(base, name + ".screen.png")).convert("RGB"))
        # the camera: the strip's own raster, as check_w4strip finds it (rows 143-255, a quarter of them to search)
        part = im[143:256]
        best = None
        sub = slice(0, 113, 4)
        for cam in range(0, strip.shape[1] - 320 + 1):
            w = strip[143 - STRIP_Y:, cam:cam + 320][sub]
            cnt = int((((spal[w] != part[sub]).any(axis=2)) & (w > 0)).sum())
            if best is None or cnt < best[0]:
                best = (cnt, cam)
        cam = best[1]
        win = strip[:, cam:cam + 320]
        # 1. the sky rows
        rows = im[24:88]
        exp = np.broadcast_to(lines[:64, None, :], rows.shape)
        bad = (rows != exp).any(axis=2)
        notchop = np.array([[tuple(p) not in chop for p in r] for r in rows])
        bad &= notchop
        ok(int(bad.sum()) == 0, "%s (camera %d): the sky rows 24-87 are the block's gradient lines, %d of %d pixels differ" % (name, cam, int(bad.sum()), rows.size // 3))
        # 2. the haze where the strip is empty
        hz = im[STRIP_Y:256]
        hexp = np.broadcast_to(lines[M.SKY_LINES:, None, :], hz.shape)
        empty = win == 0
        bad2 = (hz != hexp).any(axis=2) & empty
        for yy, xx in zip(*np.nonzero(bad2)):
            c = tuple(int(v) for v in hz[yy, xx])
            if c in wcols or c in chop:
                bad2[yy, xx] = False
        ok(int(bad2.sum()) == 0, "%s: the haze rows 130-255 where the strip is empty are the block's gradient lines (or a wisp's or the chopper's), %d of %d pixels differ" % (name, int(bad2.sum()), int(empty.sum())))
        # 3. the wisps
        c8s = []
        if not wisps_on:
            strays = 0
            for y in range(24, 256):
                lc = tuple(int(v) for v in lines[y - 24])
                for x in range(320):
                    c = tuple(int(v) for v in im[y, x])
                    if c in wcols and c != lc and not (y >= STRIP_Y and win[y - STRIP_Y, x] > 0):
                        strays += 1
            ok(strays == 0, "%s: OCS draws no wisp, and nothing else in the wisp colours: %d stray pixels in lines 24-255" % (name, strays))
            continue
        # the camera/8 the wisps were placed for: the strip's, or one either side (the sprite list is written a picture after the map moved); the picture must
        # equal the prediction of logicW4WispX exactly: the pixels of the shape in a wisp colour that are not the line's own colour, minus what the terrain
        # strip or the far skyline covers (both playfields are in front of the wisps)
        far_cols = (np.arange(320) + (cam >> 2)) % 320
        far_alt = [(np.arange(320) + (cam >> 2) + d) % 320 for d in (0, -1, 1, -2, 2, -3, 3)]   # (the far band's offset may lag the strip's by a picture: 1 px a picture at 1/4 speed)
        for i, (y0, h, item, bx) in enumerate(wisps):
            def observed():
                out = set()
                for r in range(h):
                    for x in range(320):
                        c = tuple(int(v) for v in im[y0 + r, x])
                        if c in wcols and c != tuple(int(v) for v in lines[y0 + r - 24]):
                            out.add((x, r, wcols[c]))
                return out

            def predicted(x0, far_cols=far_cols):
                out = set()
                for r in range(h):
                    for xx in range(16):
                        sx = x0 + xx
                        pen = int(shapes[item][r, xx])
                        if not pen or not 0 <= sx < 320:
                            continue
                        line = y0 + r
                        if line >= STRIP_Y and win[line - STRIP_Y, sx] > 0:
                            continue
                        if 88 <= line < 88 + far.shape[0] and far[line - 88, far_cols[sx]] > 0:
                            continue
                        if tuple(int(v) for v in wpal[pen]) == tuple(int(v) for v in lines[line - 24]):
                            continue
                        out.add((sx, r, pen))
                return out
            obs = observed()
            got = None
            for c8 in ((cam >> 3,) if name in STILL else (cam >> 3, (cam >> 3) - 1, (cam >> 3) + 1)):
                x = (bx - c8 + 64) % 384 - 64
                x0 = x if -16 <= x < 320 else None
                for fc in (far_alt[:1] if name in STILL else far_alt):
                    pred = predicted(x0, fc) if x0 is not None else set()
                    if pred == obs:
                        got = (c8, x0)
                        break
                if got:
                    break
            if got is None:
                ok(False, "%s wisp %d (line %d): the picture is not what logicW4WispX predicts for camera/8 %d%s: %d pixels seen, %d predicted at x %s" % (
                    name, i, y0, cam >> 3, "" if name in STILL else " (+-1)", len(obs), len(predicted(((bx - (cam >> 3) + 64) % 384 - 64))), (bx - (cam >> 3) + 64) % 384 - 64))
                continue
            ok(True, "%s wisp %d (line %d): x %s, %d pixels seen = the %d predicted for camera/8 %d (shape %d, behind the terrain and the skyline)" % (
                name, i, y0, got[1], len(obs), len(obs), got[0], item))
            if obs:
                c8s.append(got[0])
        ok(bool(c8s) or not wisps_on, "%s: at least one wisp is on the screen (the camera/8 %s)" % (name, c8s))
    print("check_w4sky:", "FAIL" if fails else "ok")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
