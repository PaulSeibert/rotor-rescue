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
import w4sky as SK   # noqa: E402

fails = 0
ARENA = 69832          # the world arena, src/main.c (SPEC 13.4); every mission file loads into it whole
ERR_MAX, ERR_MEAN = 1.1, 0.26      # the sky model's weighted colour error per line against the ideal curve (SPEC 14.9: measured worst 0.99, mean 0.23; the old model 3.4 and 0.58)
CHROMA_MAX, CHROMA_MEAN = 0.9, 0.22   # the hue error alone, per line (measured worst 0.82, mean 0.19; the old model 3.6 and 0.74: the coloured lines in a navy sky)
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


FAR_CONSUMERS = ("art/tools/make_world4_disk.py", "tools/check_w4disk.py", "tools/check_w4beams.py", "tools/check_w4sky.py", "art/world4/tools/check_world4.py")


OLD_NAME = "FAR_SQUASH" + "_M10"          # (the old per-M10 constant; spelled in two parts so this checker does not match itself)
CALL = "far_plane" + "("


def far_squash_rules(A):
    """SPEC 14.37: the far skyline's squash is one per-mission table (`FAR_SQUASH` in w4city.py), not a hard-coded M10 in each consumer.
    (1) the table has a row for every mission; (2) no consumer still names the old per-M10 constant, and every call that builds a far band in them reads the table;
    (3) a mission whose beams the engine turns on by default (main.c: `s_sGame.mission == N) w4BeamsOn()`) must have a squash (beams are COLOR00 behind
    the far city: SPEC 14.36); (4) the file's far band of a mission with a squash starts at line 112 or lower, of a beam-free mission at line 91 (unchanged)."""
    tab = getattr(A.C, "FAR_SQUASH", None)
    ok(isinstance(tab, dict) and set(tab) == {s[0] for s in M.MISSION_SPECS}, "far squash: one table row per mission (w4city.FAR_SQUASH)", "(table: %r)" % (tab,))
    tab = tab if isinstance(tab, dict) else {}
    bad = []
    for rel in FAR_CONSUMERS:
        src = open(os.path.join(root, *rel.split("/")), encoding="utf8").read()
        if OLD_NAME in src:
            bad.append(rel + ": " + OLD_NAME)
        for ln in src.splitlines():
            if CALL in ln and "FAR_SQUASH[" not in ln and "def far_plane" not in ln:
                bad.append(rel + ": " + ln.strip()[:60])
    ok(not bad, "far squash: no consumer hard-codes M10's squash, every far-band call reads the table", "(%s)" % "; ".join(bad))
    main_c = open(os.path.join(root, "src", "main.c"), encoding="utf8").read()
    beam_idx = [int(x) for x in re.findall(r"s_sGame\.mission == (\d+)\) w4BeamsOn\(\)", main_c)]
    ok(len(beam_idx) >= 1, "far squash: main.c names the missions whose beams are the default", "(%s)" % beam_idx)
    for key, idx, rawfar, shift, seed in M.MISSION_SPECS:
        beams = idx in beam_idx
        ok(not beams or tab.get(key), "far squash: %s has beams by default, so its far band is squashed" % key if beams else "far squash: %s has no default beams (SPEC 14.37)" % key)


def main(argv):
    art = M.find_art(argv)
    A = M.Art(art)
    far_squash_rules(A)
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
        if key == "m10":   # (SPEC 14.23: the baked crane's mast tip is the one thing in the seam rows 3-5, its columns 61-63 only; SPEC 14.33 adds T0's lens glow, column 208, light pens only; rows 0-2 stay empty everywhere)
            ok(not art_strip[:3].any(), "%s strip rows 0-2 empty (seam rows)" % key)
            ok(not np.delete(art_strip[3:6], np.s_[np.r_[61 * 16:64 * 16, 208 * 16:209 * 16]], axis=1).any(), "%s strip rows 3-5 empty outside the crane's columns 61-63 and T0's lamp column 208" % key)
            ok(bool(np.isin(art_strip[3:6, 208 * 16:209 * 16], (0, 5, 6)).all()), "%s T0's lens glow in strip rows 3-5 is light only (pens 5 and 6, no outline; SPEC 14.33): 3 rows clear of the band edge" % key)
        else:
            ok(not art_strip[:6].any(), "%s strip rows 0-5 empty (seam rows)" % key)
        if key == "m10":   # (SPEC 14.23, 14.24) the engine's tables of the baked set, read back against the file and the art
            hsrc = open(os.path.join(root, "src", "world4_m10_map.h"), encoding="utf8").read()
            tiles, plan = ms.tiles(), ms.plan()
            tl = [tuple(int(v) for v in t) for t in re.findall(r"\{(\d+), (\d+), (\d+), (\d+)\}", re.search(r"g_pW4M10Tells\[\d+\]\[4\] = \{(.*?)\};", hsrc, re.S).group(1))]
            okt = len(tl) == 3
            for col, plain, tell, row in tl:
                okt &= plan[col][0] == plain and plan[col][2] == row                                  # the plan places the plain tile at the table's row
                okt &= np.array_equal(tiles[plain], art_strip[row:row + 24, col * 16:col * 16 + 16])   # and the file's plain tile is what the art shows
                dif = int((tiles[plain] != tiles[tell]).sum())
                okt &= 4 <= dif <= 120 and bool((tiles[tell] == 5).any() or (tiles[tell] == 7).any())   # the tell tile differs a little (lens, rim lamps), same silhouette
                okt &= bool(((tiles[plain] > 0) == (tiles[tell] > 0)).sum() >= 24 * 16 - 40)
            ok(okt, "m10 tells: 3 towers, the plan places each plain tile at its row, the tell tile is the same silhouette with the lens and rim lamps lit")
            bl = [tuple(int(v) for v in t) for t in re.findall(r"\{(\d+), (\d+), (\d+), (\d+), (\d+)\}", re.search(r"g_pW4M10Blinks\[\d+\]\[5\] = \{(.*?)\};", hsrc, re.S).group(1))]
            nw = int(re.search(r"W4_M10_BLINK_WINDOWS (\d+)", hsrc).group(1))
            badb = 0
            for i, (col, row, hp, mh, ml) in enumerate(bl):
                pen, rows, mask = hp >> 4, hp & 15, (mh << 8) | ml
                xs = [x for x in range(16) if mask & (1 << (15 - x))]
                for r in range(rows):
                    badb += sum(1 for x in xs if art_strip[row + r, col * 16 + x] != pen)
                    badb += sum(1 for x in (min(xs) - 1, max(xs) + 1) if 0 <= x < 16 and art_strip[row + r, col * 16 + x] == pen)   # (the whole run: no lit pixel beside it left lit)
                badb += int(pen != (6 if i < nw else 7))
            ok(badb == 0 and len(bl) >= 30, "m10 blinks: %d entries (%d windows), every masked pixel is the entry's pen (a window pen 6, a beacon pen 7) and the run is whole: %d wrong" % (len(bl), nw, badb))
        # ---- far
        far_art = A.S.far_plane(Mi, rawfar, shift, A.C.FAR_SQUASH[key])
        far640 = unplanar(ms.blob, ms.off("far"), M.FAR_H, M.FAR_W)
        ok(np.array_equal(far640[:, :320], far_art) and np.array_equal(far640[:, 320:], far_art), "%s far ring is the art's 320 px loop twice" % key)
        badf = 0
        for cam in offsets:
            x0 = (cam // 4) % 320
            badf += int((far640[:, x0:x0 + 320] != far_art[:, (np.arange(320) + cam // 4) % 320]).sum())
        ok(badf == 0, "%s far: the 320 px fetch window from the 640 px ring at 1/4 speed, %d offsets: 0 differing" % (key, len(offsets)), "(%d differ)" % badf)
        if True:   # (SPEC 14.36 / 14.37: a mission with a squash has its far skyline low so no beam crosses it: first art line 112 or lower; a beam-free one keeps line 91; rows 0-2 and 39-41 empty, pens 2-7 only; the file is read, not the art)
            fr = np.nonzero(far640[:, :320].any(axis=1))[0]
            first = int(fr[0]) + A.L.FAR_Y if len(fr) else -1
            if A.C.FAR_SQUASH[key]:
                ok(first >= 112, "%s far band: no pixel above line 112 (first art line %d)" % (key, first))
            else:
                ok(first == 91, "%s far band: no beams, not squashed: first art line 91 (first art line %d)" % (key, first))
            ok(not far640[:3].any() and not far640[39:].any() and set(np.unique(far640)) <= set(range(0, 8)) and not (far640 == 1).any(), "%s far band: rows 0-2 and 39-41 empty, pens 2-7 only" % key)
        # ---- gradients and palettes (SPEC 14.9: one curve for the 232 lines, OCS by vector error diffusion, AGA in 24 bits with the OCS mid stop)
        o = ms.off("skyocs")
        sky = [struct.unpack(">H", ms.blob[o + 2 * i:o + 2 * i + 2])[0] for i in range(M.SKY_LINES)]
        o = ms.off("hazeocs")
        haze = [struct.unpack(">H", ms.blob[o + 2 * i:o + 2 * i + 2])[0] for i in range(M.HAZE_LINES)]
        o = ms.off("skyaga")
        sky24 = [struct.unpack(">I", ms.blob[o + 4 * i:o + 4 * i + 4])[0] for i in range(M.SKY_LINES)]
        o = ms.off("hazeaga")
        haze24 = [struct.unpack(">I", ms.blob[o + 4 * i:o + 4 * i + 4])[0] for i in range(M.HAZE_LINES)]
        msky, mhaze, msky24, mhaze24 = SK.gradients(Mi)
        ok(sky == msky and haze == mhaze, "%s OCS gradient lines equal the sky model (w4sky.ocs12: one monotone cubic through the stops, vector error diffusion)" % key)
        errs = SK.line_error(Mi, sky + haze)
        ok(max(errs) <= ERR_MAX and sum(errs) / len(errs) <= ERR_MEAN,
           "%s OCS lines: weighted colour error against the ideal curve worst %.2f (limit %.2f), mean %.3f (limit %.2f)" % (key, max(errs), ERR_MAX, sum(errs) / len(errs), ERR_MEAN))
        def nib(c): return [(c >> s) & 15 for s in (8, 4, 0)]
        top12, h12, v12 = Mi["sky_top"], Mi["H"], Mi["V"]
        chro = SK.line_error(Mi, sky + haze, True)
        ok(max(chro) <= CHROMA_MAX and sum(chro) / len(chro) <= CHROMA_MEAN,
           "%s OCS lines: hue error alone worst %.2f (limit %.2f), mean %.3f (limit %.2f)" % (key, max(chro), CHROMA_MAX, sum(chro) / len(chro), CHROMA_MEAN))
        ok(sky[0] == top12 and all(abs(a - b) <= 1 for a, b in zip(nib(sky[-1]), nib(h12))) and all(abs(a - b) <= 1 for a, b in zip(nib(haze[-1]), nib(v12))),
           "%s OCS ends: first line %03X, the horizon line within a level of H %03X, the last line within a level of V %03X" % (key, top12, h12, v12))
        top, h, v = [int(x, 16) for x in Mi["aga"]]
        ok(sky24 == msky24 and haze24 == mhaze24 and sky24[0] == top and sky24[-1] == h and haze24[-1] == v,
           "%s AGA gradients equal the model, ends %06X / %06X / %06X, 24-bit" % (key, top, h, v))
        kx = int(round(M.SKY_LINES * SK.KNEE)) - 1
        mid = SK.aga_mid(Mi)
        got = [(sky24[kx] >> s) & 255 for s in (16, 8, 0)]
        ok(all(abs(got[i] - mid[i]) <= 1 for i in range(3)), "%s AGA ramp passes through the mid stop (line %d: %06X, wanted %02X%02X%02X)" % (key, kx, sky24[kx], round(mid[0]), round(mid[1]), round(mid[2])))
        # ---- wisps (SPEC 14.9): four 16 px x 8 row items, four different shapes, pens 1-3, a ragged lens
        o = ms.off("wisps")
        nitems = ms.D["WORLD4_%s_WISPS_BYTES" % key.upper()] // M.WISP_SPR_BYTES
        pens = []
        okw = nitems == 4
        for it in range(min(nitems, 4)):
            sp = ms.blob[o + it * M.WISP_SPR_BYTES:o + (it + 1) * M.WISP_SPR_BYTES]
            okw &= sp[:4] == b"\x00\x00\x00\x00" and sp[-4:] == b"\x00\x00\x00\x00"
            a = np.zeros((M.WISP_SPR_ROWS, 16), np.uint8)
            for rr in range(M.WISP_SPR_ROWS):
                lo, hi = struct.unpack(">HH", sp[4 + rr * 4:8 + rr * 4])
                for x in range(16):
                    a[rr, x] = ((lo >> (15 - x)) & 1) | (((hi >> (15 - x)) & 1) << 1)
            pens.append(a)
        ok(okw, "%s wisp part: four 16 px items of %d B (control and end words zero), %d B" % (key, M.WISP_SPR_BYTES, nitems * M.WISP_SPR_BYTES))
        if okw:
            shapes_ok = all(p.any() and set(np.unique(p)) <= {0, 1, 2, 3} and int((p > 0).sum(axis=1).max()) >= 12 and int((p > 0).sum(axis=1).max()) <= 16 for p in pens)
            ok(shapes_ok and len({p.tobytes() for p in pens}) == 4, "%s wisp shapes: four different lenses of pens 1-3, the widest row 12-16 px" % key)
            rows = [(p > 0).sum(axis=1) for p in pens]
            ok(all(r[0] < r.max() and r[7] < r.max() and (r[2] == r.max() or r[3] == r.max() or r[4] == r.max()) for r in rows) and all((p[0][p[0] > 0] == 1).all() and (p[7][p[7] > 0] == 3).all() for p in pens),
               "%s wisp shapes: lens profile (the first and last rows shorter than the middle), light top row, dark underside row" % key)
            if key == "m10":
                src = open(os.path.join(root, "src", "logic.c"), encoding="utf8").read()
                mt = re.search(r"g_pW4Wisp\[W4_WISP_COUNT\] = \{(.*?)\};", src)
                eng = [tuple(int(v) for v in t) for t in re.findall(r"\{(\d+), (\d+), (\d+), (-?\d+)\}", mt.group(1))] if mt else []
                hdr = open(os.path.join(root, "src", "world4_art.h"), encoding="utf8").read()
                mh = re.search(r"g_pW4WispPos\[4\]\[2\] = \{(.*?)\};", hdr)
                pos = [tuple(int(v) for v in t) for t in re.findall(r"\{(-?\d+), (\d+)\}", mh.group(1))] if mh else []
                ok(len(eng) == 4 and len(pos) == 4 and all(e[3] == p_[0] and e[0] == p_[1] and e[1] == 8 and e[2] == i for i, (e, p_) in enumerate(zip(eng, pos))),
                   "wisp positions: src/logic.c's g_pW4Wisp equals the header's g_pW4WispPos (x, line), one block item each", "(%s vs %s)" % (eng, pos))
            if hasattr(M, "wisp_items"):
                ok(all(np.array_equal(a, b) for a, b in zip(pens, M.wisp_items(A))), "%s wisp sprites decode to the converter's wisp shapes" % key)
            else:
                ok(False, "%s converter has wisp_items" % key)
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
        ok(len(pad_cols) > 0 and all(city.topname[c] in ("pad_bed", "pad_post", "pad_chev_r", "pad_chev_l", "pad_h_l", "pad_h_r") for c in pad_cols), "%s map: pad flags only on pad beds (%d columns)" % (key, len(pad_cols)))
        ok(max(heights) <= M.PEAK, "%s map: heights <= %d px" % (key, M.PEAK), "(max %d)" % max(heights))
    ok(M.STRIP_COLS == 224, "maps are 224 columns (3584 px)")
    print("FAILS", fails)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
