#!/usr/bin/env python3
"""Do disk/data/w4_m10.bin, w4_m11.bin, w4_m12.bin hold the art? (SPEC 14; the unit-style proof, no emulator.)

Reads ONLY the per-mission files disk/data/w4_m10.bin, w4_m11.bin, w4_m12.bin (one block each, the whole file loads into the world
arena at the mission card; SPEC 14.2, v1.49) and the offsets in src/world4_art.h / src/world4_mNN_map.h, rebuilds each mission's terrain strip the way the engine will
(a ring of 22 columns of 16 px; a column is three blits: clear above the tile, the tile, the fill below), and compares it with the art pass's own
raster (`art/world4/tools/w4city.City`, the style pass's maps), pixel for pixel:
  * the strip at 15 camera offsets per mission (the ring refilled for each, and one streamed sweep from 0 to the end, a column a step, checked at
    every 11th step): 0 differing pixels of the 126 x 320 window is the pass mark;
  * the far skyline's 640 px ring at the camera's quarter speed (the window the copper fetches);
  * the gradients (OCS lines against the copper model `w4city.color00`; AGA against logicGrad24's rule and the header's ends);
  * the wisp sprites, every BOB (pens and masks), the maps' heights and flags against the art's own surface rows, offsets and alignment.

Also demands the file layout itself: one file per mission, none bigger than the arena (69,832 B), the header naming each file and its size,
no WORLD4_Mxx_START offsets, no leftover disk/world4.bin, and (when the kit's packer is reachable) each file's packed size.

    python tools/check_w4disk.py [--art DIR]      (Windows Python: Pillow and numpy; exit 1 on any FAIL)
"""
import os
import re
import struct
import sys

import numpy as np

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.normpath(os.path.join(here, ".."))
sys.path.insert(0, os.path.join(root, "art", "tools"))
import make_world4_disk as M   # noqa: E402

fails = 0
ARENA = 69832          # the world arena, src/main.c (SPEC 13.4); every mission file loads into it whole
PACKED_MAX = 20000     # one mission's packed file: three of them fit disk 1 with room (SPEC 14.3; measured about 16-17 KB)


def ok(cond, msg, info=""):
    global fails
    print(("PASS " if cond else "FAIL ") + msg + (" " + info if info else ""))
    if not cond:
        fails += 1


def defines(path):
    d = {}
    for line in open(path, encoding="utf8"):
        m = re.match(r"#define (\w+) (-?\d+)", line)
        if m:
            d[m.group(1)] = int(m.group(2))
    return d


def unplanar(blob, off, rows, w):
    return M.unplanar_rows(blob[off:off + rows * (w // 8) * 3], rows, w)


class Mission:
    """one mission block read back from its own file with the header's offsets (offsets are relative to the start of the file)"""

    def __init__(self, blob, D, K):
        self.K = K
        self.size = D["WORLD4_%s_BYTES" % K]
        self.ntiles = D["W4_%s_TILE_COUNT" % K]
        self.nfills = D["W4_%s_FILL_COUNT" % K]
        self.D = D
        self.blob = blob

    def off(self, part):
        return self.D["WORLD4_%s_%s_OFFS" % (self.K, part.upper())]

    def tiles(self):
        tab = self.blob[self.off("tiletab"):self.off("tiletab") + 4 * self.ntiles]
        out = []
        for i in range(self.ntiles):
            o, rows, _ = struct.unpack(">HBB", tab[i * 4:i * 4 + 4])
            out.append(unplanar(self.blob, self.off("tiles") + o, rows, 16))
        return out

    def fills(self):
        tab = self.blob[self.off("filltab"):self.off("filltab") + 4 * self.nfills]
        out = []
        for i in range(self.nfills):
            o, r0, rows = struct.unpack(">HBB", tab[i * 4:i * 4 + 4])
            out.append((r0, unplanar(self.blob, self.off("fills") + o, rows, 16)))
        return out

    def plan(self):
        p = self.blob[self.off("plan"):self.off("plan") + 3 * M.STRIP_COLS]
        return [tuple(p[i * 3:i * 3 + 3]) for i in range(M.STRIP_COLS)]


class Ring:
    """the engine's strip ring: 22 columns of 16 px x 126 rows, a column drawn by three blits into slot (column mod 22)"""
    COLS = 22

    def __init__(self, ms):
        self.tiles, self.fills, self.plan = ms.tiles(), ms.fills(), ms.plan()
        self.ring = np.zeros((M.STRIP_ROWS, self.COLS * 16), np.uint8)
        self.held = [None] * self.COLS

    def draw(self, c):
        ti, fi, r0 = self.plan[c]
        s = c % self.COLS
        x0 = s * 16
        t = self.tiles[ti]
        self.ring[:r0, x0:x0 + 16] = 0                                       # blit 1: clear above the tile
        rows = min(t.shape[0], M.STRIP_ROWS - r0)
        self.ring[r0:r0 + rows, x0:x0 + 16] = t[:rows]                       # blit 2: the tile
        fr0, f = self.fills[fi]
        yb = r0 + t.shape[0]
        if yb < M.STRIP_ROWS:                                                # blit 3: the fill below (its stored rows start at fr0)
            assert yb >= fr0, "fill row %d not stored (starts at %d)" % (yb, fr0)
            self.ring[yb:, x0:x0 + 16] = f[yb - fr0:]
        self.held[s] = c

    def need(self, cam):
        c0 = cam // 16
        for c in range(c0, min(M.STRIP_COLS, c0 + self.COLS)):
            if self.held[c % self.COLS] != c:
                self.draw(c)

    def window(self, cam):
        out = np.zeros((M.STRIP_ROWS, 320), np.uint8)
        for x in range(320):
            c = (cam + x) // 16
            assert self.held[c % self.COLS] == c, "column %d missing from the ring at camera %d" % (c, cam)
            out[:, x] = self.ring[:, (c % self.COLS) * 16 + (cam + x) % 16]
        return out


def strings(path):
    d = {}
    for line in open(path, encoding="utf8"):
        m = re.match(r'#define (\w+) "([^"]*)"', line)
        if m:
            d[m.group(1)] = m.group(2)
    return d


def packed_size(data):
    """the kit's own packer (what agk build writes to the ADF), or None when it is not reachable from this Python"""
    for kit in (os.path.join(os.path.expanduser("~"), "amiga-game-kit"), "//wsl.localhost/Ubuntu-24.04/home/amiga/amiga-game-kit"):
        pk = os.path.join(kit, "harness", "agk", "pack.py")
        if os.path.exists(pk):
            ns = {"__name__": "agkpack"}
            exec(compile(open(pk, encoding="utf8").read(), pk, "exec"), ns)
            return len(ns["pack"](data))
    return None


OLDER = ("world2.bin", "world2x.bin", "world2x5.bin", "world2x6.bin", "world3.bin")   # worlds 2 and 3's data files (SPEC 14.2, v1.50)


def older_layout():
    """worlds 2 and 3's data files live in disk/data/ too: fewer root-directory entries for AROS's boot walk (SPEC 14.2, v1.50)"""
    main_c = open(os.path.join(root, "src", "main.c"), encoding="utf8").read()
    for f in OLDER:
        ok(os.path.exists(os.path.join(root, "disk", "data", f)), "disk/data/%s exists" % f)
        ok(not os.path.exists(os.path.join(root, "disk", f)), "no flat disk/%s (its header block would be in the floppy's root)" % f)
        ok(('"data/%s.pk"' % f) in main_c and ('"%s.pk"' % f) not in main_c, "src/main.c loads data/%s.pk" % f)


def file_layout(D, S):
    """-> {K: file bytes} and the layout checks that do not need the art: red until the converter writes one file a mission"""
    blobs = {}
    older_layout()
    ok(not os.path.exists(os.path.join(root, "disk", "world4.bin")), "no disk/world4.bin (114,880 B cannot load into the 69,832 B arena as one file)")
    ok(not any(k.endswith("_START") and k.startswith("WORLD4_") for k in D) and "WORLD4_BYTES" not in D, "the header has no whole-world offsets (WORLD4_Mxx_START, WORLD4_BYTES)")
    ok(D.get("WORLD4_ARENA_BYTES") == ARENA, "header states the arena it was sized for", "(%s)" % D.get("WORLD4_ARENA_BYTES"))
    for spec in M.MISSION_SPECS:
        key = spec[0]
        K = key.upper()
        name = "data/w4_%s.bin" % key        # a subdirectory of disk/: its own directory on the floppy (SPEC 14.2, AROS walks the root at boot)
        path = os.path.join(root, "disk", "data", "w4_%s.bin" % key)
        ok(os.path.exists(path), "disk/%s exists" % name)
        ok(not os.path.exists(os.path.join(root, "disk", "world4_%s.bin" % key)), "%s: no flat disk/world4_%s.bin (it would put a header block in the floppy's root)" % (key, key))
        if not os.path.exists(path):
            continue
        blob = open(path, "rb").read()
        blobs[K] = blob
        ok(S.get("WORLD4_%s_FILE" % K) == name + ".pk", "%s: the header names the packed file the engine loads" % key, "(%s)" % S.get("WORLD4_%s_FILE" % K))
        ok(len(blob) == D.get("WORLD4_%s_BYTES" % K), "%s: file size matches the header" % key, "(%d bytes)" % len(blob))
        ok(len(blob) <= ARENA, "%s: the file fits the world arena (%d B)" % (key, ARENA), "(%d bytes)" % len(blob))
        ok(len(blob) % 8 == 0, "%s: file is a multiple of 8 bytes" % key)
        pk = packed_size(blob)
        if pk is not None:
            print("INFO %s packs to %d bytes (the .pk the engine loads)" % (key, pk))
            ok(pk <= PACKED_MAX, "%s: packed size is under %d B (the disk budget, SPEC 14.3)" % (key, PACKED_MAX), "(%d)" % pk)
        mp = os.path.join(root, "src", "world4_%s_map.h" % key)
        ok(os.path.exists(mp), "src/world4_%s_map.h exists (this mission's map only: the engine includes the maps it loads)" % key)
    return blobs


def main(argv):
    art = M.find_art(argv)
    A = M.Art(art)
    D = defines(os.path.join(root, "src", "world4_art.h"))
    S = strings(os.path.join(root, "src", "world4_art.h"))
    blobs = file_layout(D, S)
    if len(blobs) != len(M.MISSION_SPECS):
        print("FAILS", fails, "(per-mission files missing: nothing more to check)")
        return 1
    cam_max = M.STRIP_COLS * 16 - 320
    offsets = sorted(set([0, 1, 15, 16, 17, 100, 777, 1234, 1500, 2000, 2345, 2999, 3000, cam_max - 1, cam_max]))
    for spec in M.MISSION_SPECS:
        key, idx, rawfar, shift, seed = spec
        K = key.upper()
        Mi = A.L.MISSIONS[idx]
        ms = Mission(blobs[K], D, K)
        city = M.plan_city(A, key, idx, seed)
        art_strip = city.strip
        ok(all(ms.off(p) % 8 == 0 for p in ("far", "tiles", "fills", "plan", "wisps")), "%s block and parts 8-byte aligned" % key)
        # ---- the strip, from the file only
        bad_total = 0
        for cam in offsets:
            r = Ring(ms)
            r.need(cam)
            win = r.window(cam)
            bad_total += int((win != art_strip[:, cam:cam + 320]).sum())
        ok(bad_total == 0, "%s strip: %d camera offsets, ring refilled each time: 0 differing pixels" % (key, len(offsets)), "(%d differ)" % bad_total)
        r = Ring(ms)
        bad_sweep, checks = 0, 0
        for cam in range(0, cam_max + 1, 3):                 # streamed: a column drawn only when it enters the ring, as the engine does
            r.need(cam)
            if (cam // 3) % 11 == 0 or cam == cam_max:
                bad_sweep += int((r.window(cam) != art_strip[:, cam:cam + 320]).sum())
                checks += 1
        ok(bad_sweep == 0, "%s strip: one streamed sweep, %d checked windows: 0 differing pixels" % (key, checks), "(%d differ)" % bad_sweep)
        ok(not art_strip[:6].any(), "%s strip rows 0-5 empty (seam rows)" % key)
        # ---- far
        far_art = A.S.far_plane(Mi, rawfar, shift)
        far640 = unplanar(ms.blob, ms.off("far"), M.FAR_H, M.FAR_W)
        ok(np.array_equal(far640[:, :320], far_art) and np.array_equal(far640[:, 320:], far_art), "%s far ring is the art's 320 px loop twice" % key)
        badf = 0
        for cam in offsets:
            x0 = (cam // 4) % 320
            badf += int((far640[:, x0:x0 + 320] != far_art[:, (np.arange(320) + cam // 4) % 320]).sum())
        ok(badf == 0, "%s far: the 320 px fetch window from the 640 px ring at 1/4 speed, %d offsets: 0 differing" % (key, len(offsets)), "(%d differ)" % badf)
        # ---- gradients and palettes
        c00 = A.C.color00(Mi)
        o = ms.off("skyocs")
        sky = [struct.unpack(">H", ms.blob[o + 2 * i:o + 2 * i + 2])[0] for i in range(M.SKY_LINES)]
        o = ms.off("hazeocs")
        haze = [struct.unpack(">H", ms.blob[o + 2 * i:o + 2 * i + 2])[0] for i in range(M.HAZE_LINES)]
        ok(sky == c00[24:130] and haze == c00[130:256], "%s OCS gradient lines equal the copper model (COLOR00, lines 24-255)" % key)
        o = ms.off("skyaga")
        sky24 = [struct.unpack(">I", ms.blob[o + 4 * i:o + 4 * i + 4])[0] for i in range(M.SKY_LINES)]
        o = ms.off("hazeaga")
        haze24 = [struct.unpack(">I", ms.blob[o + 4 * i:o + 4 * i + 4])[0] for i in range(M.HAZE_LINES)]
        top, h, v = [int(x, 16) for x in Mi["aga"]]
        ok(sky24[0] == top and sky24[-1] == h and haze24[0] == h and haze24[-1] == v and sky24 == M.grad24(top, h, M.SKY_LINES) and haze24 == M.grad24(h, v, M.HAZE_LINES),
           "%s AGA gradients: ends %06X / %06X / %06X, logicGrad24's rule, 24-bit" % (key, top, h, v))
        # ---- wisps
        shapes, _ = M.wisp_shapes(A)
        o = ms.off("wisps")
        okw = True
        for si, shape in enumerate(shapes):
            for k in range(4):
                sp = ms.blob[o + (si * 4 + k) * M.WISP_SPR_BYTES:o + (si * 4 + k + 1) * M.WISP_SPR_BYTES]
                okw &= sp[:4] == b"\0\0\0\0" and sp[-4:] == b"\0\0\0\0"
                for rr in range(M.WISP_SPR_ROWS):
                    lo, hi = struct.unpack(">HH", sp[4 + rr * 4:8 + rr * 4])
                    for x in range(16):
                        pen = ((lo >> (15 - x)) & 1) | (((hi >> (15 - x)) & 1) << 1)
                        okw &= pen == int(shape[rr, k * 16 + x])
        ok(okw, "%s wisp sprites: two shapes x four 16 px sprites decode to the art's wisp pens" % key)
        spec_w = A.C.wisp_shape(A.C.HAZE_WISPS[0][2], A.C.HAZE_WISPS[0][3])
        inside = all(shapes[0][r, x] == 0 or any(rr == r and x0 <= x < x1 and p == shapes[0][r, x] for (rr, x0, x1, p) in spec_w) for r in range(8) for x in range(64))
        ok(inside, "%s wisp shape 0 lies inside the style pass's wisp_shape spans" % key)
        # ---- BOBs
        sets = M.bob_sets(A)
        okb = True
        names = [(n, fr, mk) for (n, fr, mk) in sets[key]] + ([(n, fr, mk) for (n, fr, mk) in sets["m12_gunship"]] if key == "m12" else [])
        for (n, frames, masked) in names:
            arrs = [M.pad_to_words(f) for f in frames]
            h, w = arrs[0].shape
            o = ms.off(n)
            for i, a in enumerate(arrs):
                got = unplanar(ms.blob, o + i * h * (w // 8) * 3, h, w)
                okb &= np.array_equal(got, a)
                if masked:
                    om = ms.off(n + "mask") + i * h * (w // 8) * 3
                    gm = unplanar(ms.blob, om, h, w)
                    okb &= np.array_equal(gm > 0, a > 0) and np.array_equal(gm, (a > 0).astype(np.uint8) * 7)
        ok(okb, "%s BOBs (%d sets) decode to the art's frames, masks equal the pens" % (key, len(names)))
        # ---- maps
        mp = open(os.path.join(root, "src", "world4_%s_map.h" % key), encoding="utf8").read()

        def arr(name):
            m = re.search(r"%s\[\d+\] = \{(.*?)\};" % name, mp, re.S)
            return [int(x) for x in re.findall(r"\d+", m.group(1))]
        heights, flags = arr("g_pW4%sHeight" % K.title()), arr("g_pW4%sFlags" % K.title())
        eh, ef = M.mission_map(A, city)
        ok(heights == eh and flags == ef and len(heights) == M.STRIP_COLS, "%s map: heights and flags equal the art's surface rows and tiles" % key)
        pad_cols = [c for c in range(M.STRIP_COLS) if flags[c] & M.F_PAD]
        ok(len(pad_cols) > 0 and all(city.topname[c] == "pad_bed" for c in pad_cols), "%s map: pad flags only on pad beds (%d columns)" % (key, len(pad_cols)))
        ok(max(heights) <= M.PEAK, "%s map: heights <= %d px" % (key, M.PEAK), "(max %d)" % max(heights))
    ok(M.STRIP_COLS == 224, "maps are 224 columns (3584 px)")
    print("FAILS", fails)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
