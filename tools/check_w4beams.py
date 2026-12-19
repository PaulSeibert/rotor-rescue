#!/usr/bin/env python3
"""Do World 4's searchlight beams show what the engine's chain writer makes, over the block's own sky, and nothing else? (SPEC 14.11, 14.13)

Since 14.13 the beams stand on the map's towers: the base x of each beam is the tower's world x minus the CAMERA (found from each picture's terrain), a beam is
hidden when its centre (its axis at half its length) is more than 12 px outside the window (`place`, a port of logicW4BeamPlace), and a hidden beam's chain is parked at
x 500 with the line's own colour (`group_hidden`, a port of logicBeamGroupHidden). A full run demands that the shots between them show both beams, one hidden and both hidden.

Takes the screenshots of tests/w4beams.agk (`agk test -p a500 --only w4beams` leaves build/agk/<profile>/w4beams/<shot>.screen.png, 320 x 256 game coordinates; or
`--dir DIR` for an `agk run -o DIR`) and checks, per shot and profile (a500, a500-ks31, a500-aros, a1200):
  1. the model: the engine's beam geometry and writer ported from src/logic.c and src/main.c (logicBeamSlope, logicBeamAcc0 / AccStep, the start table of
     logicBeamStartTab, beamWriteChainC, the five-entry chain: WAIT, halo, core, halo, the line's own colour; a MOVE lands 3 px after its WAIT's x and a chained MOVE
     lasts 8 px in 3 planes (lines 24-87) and 16 px in 6 planes (88 on)). Since SPEC 14.19 each beam ends on its towers' lens line (g_pW4M10Towers: A lines 24-107,
     B 24-159, B alone below A's lens, through the strip's palette line 129 and the haze), a chain in a 6-plane line is three entries (WAIT, the core, the line's own
     colour: 16 px of core), and the halo and core are blended from the smoothed sky (logicBeamSmoothBg) with the falloff full from A's lens down. The frozen shot (still1) is the sweep at frame 0 (since SPEC 14.17 the sweep is free in caught, locked and freed: a beam rests on the chopper); in the others
     the sweep's frame (0-511) and the lock state are FOUND from the picture, as the pair with the fewest differing pixels in lines 24-87, and then every pixel must match;
  2. lines 24-87 (nothing there but the backdrop): every pixel is the line's block gradient colour or, inside a chain, exactly the halo / core colour the engine blends
     from that line's colour (12 bits: the OCS words as nibbles x 17; on the A1200 the 24-bit line left of the first chain, the 12-bit colours inside the chains and the
     line's high nibbles x 17 after a chain: a MOVE with LOCT clear writes both nibbles), except the chopper's colours; lines where two chains collide are not judged
     around the collision;
  3. lines 88-123 (the far skyline is in front of the backdrop): the same where the far skyline (the block's far raster, with the picture's lag) leaves the backdrop
     bare, and no pixel anywhere of a beam colour outside a chain; lines 124-129 and the haze (130-255, where the terrain strip is empty): the line's own colour, so no
     beam leaks below its last line or drops its restore;
  4. the sky's wisps are not lost to the beam list (SPEC 14.11 point 7): on a500-ks31 and the A1200 the pixels in the wisp colours are the four wisps where
     logicW4WispX puts them (as tools/check_w4sky.py), on a500 and a500-aros (OCS Agnus: channel 6 is the null sprite) there is none;
  5. `stip` (Ctrl+L, V once): no beam colour at all, the dotted PF1 lines in pen 4 (0xFEC) only on the beams' three lines; `off` (twice): the plain sky, job 3's picture.

    python tools/check_w4beams.py [--dir DIR] [--lens 0|1] [PROFILE] [SHOT ...]   (Windows Python: Pillow and numpy; exit 1 on a failed check)
    (--lens: the beams' ends; by default W4_BEAM_LENS of src/logic.h. 1 (SPEC 14.29): each slot's beam ends on its first tower's baked lamp, A line 138, B 160)
    python tools/check_w4beams.py --model PROFILE FRAME LOCK SHOT       (writes the model's picture as build/model-*.png, for looking at a failed shot)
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

# ---- the engine's constants (src/logic.h, src/main.c) ----
BEAM_TOP = 24
A_LINES, B_LINES, SIX_AT = 100, 87, 64
HP0, PX_OFF, HP_MIN, HP_MAX, HP_SWITCH = 0x40, 3, 0x30, 0xDA, 0xCC
Q3, Q6 = 8, 16
AGA_MIN_PX = -8                                     # px: the earliest an A1200 chain lands on the first beam line (line 24: the HUD's switch and the four sky MOVEs come first; measured)
AGA_PX = 1                                          # px: on the A1200 every chain lands one pixel later (measured on vAmiga, 3 planes)
CELL_MIN, TAB_CELLS = -96, 288
FAR_Y = 88
STRIP_Y, ROWS = 130, 126
PARK_X, HIDE_MARGIN, SCREEN_W = 500, 12, 320        # a hidden beam's chains are parked at x 500 (the writer's table clamps them right); hidden when its centre is 12 px outside the window (SPEC 14.13)
SWITCH_I = (FAR_Y - 3 - BEAM_TOP, FAR_Y - 1 - BEAM_TOP)   # the lines (61, 63) whose chain must end before a plane switch
CORE, HALO, CORE_LOCK, HALO_LOCK = 0xBDF, 0x7AD, 0xFFD, 0xFC8
SKY_ROWS = 106                                      # beam lines 0-105 are sky lines (24-129); 106 on are the haze's (130-)
CHOPPER = {0x111, 0x445, 0x778, 0xAAB, 0xEEE, 0xD22, 0x811, 0x38D, 0xBEF, 0xF70, 0xFE4, 0xFEC, 0xFC3}   # (0xFC3: the flare of SPEC 14.17, its rays) the chopper's colours 17-27 (art/chopper.txt) and the cream of its rotor dots
LIT_AFTER = ("locked", "freed", "stip", "off", "back")   # the shots in which a volley's puffs may still be in the air (14.17)
FROZEN = {"still1": 0}
LOCKED = {"caught": 1, "locked": 1}
FREE = ["caught", "locked", "freed", "leave1", "leave2", "fly1", "enter1", "fly2", "fly3", "back", "east1", "east2"]   # the sweep is free: the frame is found from the picture
SHOTS = ["still1", "caught", "locked", "freed", "leave1", "leave2", "fly1", "enter1", "fly2", "fly3", "stip", "off", "back", "east1", "east2"]
GAP = 6                                             # slots between the first chain's first MOVE and the second's, at least (3 MOVEs, the restore, the WAIT, then the MOVE): measured on vAmiga
GAP_N = 4                                           # the same for world 4's narrow chain in a 6-plane line (the core, the restore, the WAIT, then the MOVE): SPEC 14.19
# SPEC 14.25 (world 4's look): a chain the window's edges would clamp is parked in the line's blank (WAIT byte HIDE: it draws nothing); world 4's last byte on a line
# without a plane switch is HP_MAX_W4; where the pair's chains collide (centres closer than GAP3 / GAP6N cells) the beams take turns line by line (SPEC 14.33: cross_pick); the tints
# fade from the sky at the tip over FADE lines (logicBeamFade)
HIDE, HP_MAX_W4 = 0x01, 0xDC
GAP3_CELLS, GAP6N_CELLS = 12, 16
FADE = 40
LIGHT_TOL = 0.12                                    # SPEC 14.32: a 6-plane line's MOVE adds the 24 px chain's light a pixel within 12 %
FIRST = 12                                          # world 4's first beam line index (line 36, BEAM_FIRST_W4)


def defines(path):
    d = {}
    for line in open(path, encoding="utf8"):
        m = re.match(r"#define (\w+) (-?\d+)", line)
        if m:
            d[m.group(1)] = int(m.group(2))
    return d


def rgb12(c):
    return ((c >> 8) & 15) * 17, ((c >> 4) & 15) * 17, (c & 15) * 17


def blend12(a, b, t):
    """logicBeamBlend12: nibble-wise A toward B, t 0..255."""
    out = 0
    for s in (0, 4, 8):
        na, nb = (a >> s) & 15, (b >> s) & 15
        out |= (na + (((nb - na) * t + 128) >> 8)) << s
    return out


def falloff(dy, lines):
    return 255 - (dy * 159) // lines


def fade(i, n=FADE):
    """logicBeamFade: 0 at the tip line, full from n lines down"""
    return 255 if i >= n else (i * 255) // n


def cross(acc_a, st_a, acc_b, st_b, count, gap):
    """logicBeamCross: (first, n) of the pair lines whose centres are closer than gap cells (1/256 cell maths, the engine's rounding)"""
    d0, sl, g = (acc_a - acc_b) >> 8, (st_a - st_b) >> 8, gap << 8
    if sl == 0:
        return (0, count) if -g < d0 < g else (0, 0)
    if sl < 0:
        sl, d0 = -sl, -d0
    def first_above(n):
        if n < 0:
            return 0
        if n >= count * sl:
            return count
        return n // sl + 1
    def first_at_least(n):
        if n <= 0:
            return 0
        if n > count * sl:
            return count
        return (n + sl - 1) // sl
    lo, hi = first_above(-g - d0), first_at_least(g - d0)
    return (lo, hi - lo) if hi > lo else (0, 0)


def slope(frame, b):
    lo, hi = (23, -176)[b], (176, -23)[b]
    step, off = (1, 2)[b], (256, 128)[b]
    ph = (((frame * step) & 0xFFFF) + off) & 511
    tri = ph if ph < 256 else 511 - ph
    return lo + ((tri * (hi - lo)) >> 8)


def start_byte(cell, half, mx):
    """logicBeamStartTab[cell - CELL_MIN]: the chain's first WAIT byte, bit 0 set."""
    c = HP0 + 2 * cell
    w = c - half
    if w < HP_MIN:
        w = HP_MIN
    if w > mx - 2 * half:
        w = mx - 2 * half
    return w | 1


def start_byte_w4(cell, half, mx):
    """logicBeamStartTabW4: as start_byte, but a chain the clamps would move is parked in the blank (HIDE)"""
    w = HP0 + 2 * cell - half
    if w < HP_MIN or w > mx - 2 * half:
        return HIDE
    return w | 1


def load_towers():
    """g_pW4M10Towers of src/logic.c: (world x, building, slot, lens line, baked lens line)."""
    src = open(os.path.join(root, "src", "logic.c"), encoding="utf8").read()
    m = re.search(r"g_pW4M10Towers\[\d+\] = \{(.*?)\};", src, re.S)
    return [tuple(int(v) for v in t) for t in re.findall(r"\{(-?\d+), (\d+), (\d+), (\d+), (\d+)\}", m.group(1))]


def lens_on(argv):
    """W4_BEAM_LENS (src/logic.h, SPEC 14.29): 1 runs each beam down to its slot's first tower's baked lamp (bakedLens); `--lens 0|1` overrides it."""
    if "--lens" in argv:
        return int(argv[argv.index("--lens") + 1])
    m = re.search(r"#ifndef W4_BEAM_LENS\s*#define W4_BEAM_LENS (\d)", open(os.path.join(root, "src", "logic.h"), encoding="utf8").read())
    return int(m.group(1))


TOWERS = load_towers()
LENS_ON = lens_on(sys.argv)
if LENS_ON:   # (logicW4BeamBase: towers 0 and 1 are slots 0 and 1; slot A's other tower, T2, aims its axis at its own lamp through slot A's line, SPEC 14.25 decision 4)
    LENS = [TOWERS[s][4] for s in range(2)]
    assert all(t[2] == s for s, t in enumerate(TOWERS[:2]))
else:
    LENS = [min(t[3] for t in TOWERS if t[2] == s) for s in range(2)]
    assert all(t[3] == LENS[t[2]] for t in TOWERS)       # one base line a slot (logicW4BeamBase)
BEAMS = [LENS[s] - BEAM_TOP - FIRST + 1 for s in range(2)]   # world 4's lines of beam A and B from line 36 (SPEC 14.25)
PAIR, ALL = FIRST + min(BEAMS), FIRST + max(BEAMS)   # (line indices from BEAM_TOP: the ends)
SOLO = 1 if BEAMS[1] > BEAMS[0] else 0
SWITCH_I = SWITCH_I + (STRIP_Y - 1 - BEAM_TOP,)     # (and line 129: the strip's pointer switch after the chain)
CLAMPED = (SIX_AT - 2, SIX_AT - 1, SIX_AT)   # (SPEC 14.25: lines 86-88 keep the clamping tables and a hidden beam's colour)
FALL = PAIR                                          # the falloff: full from the pair's base (A's lens) down
NROWS = max(ALL, SKY_ROWS)                           # the model's rows: every beam line, and at least the sky's (lines 24-129: lines under a beam's lens are the line's own colour)


def load_tells():
    """g_pW4M10Tells of src/world4_m10_map.h: (strip column, the tile's ring row) of each tower's tell swap."""
    src = open(os.path.join(root, "src", "world4_m10_map.h"), encoding="utf8").read()
    m = re.search(r"g_pW4M10Tells\[\d+\]\[4\] = \{(.*?)\};", src, re.S)
    return [(int(c), int(r)) for c, _p, _t, r in re.findall(r"\{(\d+), (\d+), (\d+), (\d+)\}", m.group(1))]


def load_sites():
    """g_pW4M10Sites of src/logic.c: the first column of each penthouse roof (SPEC 14.15); a site's penthouse and pad BOBs stand in the 104 px from there."""
    src = open(os.path.join(root, "src", "logic.c"), encoding="utf8").read()
    m = re.search(r"g_pW4M10Sites\[\w+\] = \{(.*?)\};", src, re.S)
    return [int(v) for v in re.findall(r"\{(\d+)\}", m.group(1))]


SITES = load_sites()


def place(frame, cam):
    """logicW4BeamPlace: per slot the base x0 on the screen (tower x - camera) of the tower in view, or None where the beam is hidden (its centre, the axis at half
    its length, more than 12 px outside the window); and the hidden mask (bit b = beam b)."""
    out, mask = [], 0
    for s in range(2):
        sl = slope(frame, s)
        best = None
        for tx, _bld, slot, lens, baked in TOWERS:
            if slot != s:
                continue
            x0 = tx - cam + (((baked - LENS[s]) * sl) >> 6)   # (SPEC 14.25: the axis runs through the baked lens, crossing the slot's base line here)
            mid = x0 + (((BEAMS[s] >> 1) * sl) >> 6)
            if mid < -HIDE_MARGIN or mid >= SCREEN_W + HIDE_MARGIN:
                continue
            d = abs(mid - SCREEN_W // 2)
            if best is None or d < best[0]:
                best = (d, x0)
        if best is None:
            mask |= 1 << s
            out.append(None)
        else:
            out.append(best[1])
    return out, mask


def group_hidden(mask, g, pair, i=None):
    """logicBeamGroupHidden: is chain g of a line drawn in the line's own colour. World 4 (SPEC 14.25): only on line 88 (clamped, not parked); elsewhere a hidden
    beam's chains are parked in the blank."""
    if i not in CLAMPED and pair:   # (parked chains sort first: the first group carries the sky when either beam hides, the second when both do)
        return mask != 0 if g == 0 else mask == 3
    if not pair:
        return bool((mask >> SOLO) & 1)
    return mask != 0 if g else mask == 3


def chains(frame, cam, raw=None):
    """Per line i (0..99): the list of (hp byte, group) of the chains in the order the copper meets them (the leftmost first when two, a tie A first); and the hidden mask.
    A hidden beam is parked: x0 = PARK_X, no lean. raw: a list that gets (i, A's byte, B's byte, the byte drawn) for each line of a collision stretch."""
    x0s, mask = place(frame, cam)
    sl = [slope(frame, b) for b in range(2)]
    acc, st = [], []
    for b in range(2):
        x0, s = (PARK_X, 0) if x0s[b] is None else (x0s[b], sl[b])
        acc.append(((x0 + 2 - PX_OFF) << 14) + (((BEAMS[b] - 1) * s) << 8))
        st.append(-(s << 8))
    out = []
    cr = (0, 0)
    g6 = GAP6N_CELLS << 8
    w0 = (acc[0] - acc[1]) >> 8
    w1 = w0 + ((st[0] - st[1]) >> 8) * (PAIR - FIRST)
    if mask == 0 and not ((w0 >= g6 and w1 >= g6) or (w0 <= -g6 and w1 <= -g6)):   # (beamMayCross)
        cr = cross(acc[0], st[0], acc[1], st[1], PAIR - FIRST, GAP6N_CELLS)   # (one stretch, the 6-plane gap, for every pair line; from the first line)
        cr = (cr[0] + FIRST, cr[1])
    for i in range(NROWS):
        if i >= ALL or i < FIRST:
            out.append([])
            continue
        six = i >= SIX_AT
        half = 4 if six else 6   # (world 4: the narrow chain in the 6-plane lines, BEAM_CH_HALF6N)
        mx = HP_SWITCH if i in SWITCH_I else HP_MAX_W4
        if i < PAIR:
            sb = start_byte if i in CLAMPED else start_byte_w4   # (the lines after a switch keep the clamping table: SPEC 14.25)
            ba = sb(acc[0] >> 16, half, (HP_SWITCH if i in SWITCH_I else HP_MAX) if i in CLAMPED else mx)
            acc[0] += st[0]
            bb = sb(acc[1] >> 16, half, (HP_SWITCH if i in SWITCH_I else HP_MAX) if i in CLAMPED else mx)
            acc[1] += st[1]
            f, n = cr
            if f <= i < f + n:   # (the collision: the second chain draws cross_pick's beam; the first chain in the blank, on lines 86-88 the left border)
                pick = cross_pick(i, ba, bb)
                if raw is not None:
                    raw.append((i, ba, bb, pick))
                ba, bb = ((HP_MIN | 1) if i in CLAMPED else HIDE), pick
            elif bb < ba:
                ba, bb = bb, ba
            out.append([(ba, 0), (bb, 1)])
        else:
            out.append([((start_byte if i in CLAMPED else start_byte_w4)(acc[SOLO] >> 16, half, (HP_SWITCH if i in SWITCH_I else HP_MAX) if i in CLAMPED else mx), 0)])
            acc[SOLO] += st[SOLO]
    return out, mask


def cross_pick(i, ba, bb):
    """logicBeamCrossPick: the byte of the second chain on collision line i (from BEAM_TOP). SPEC 14.33 (amends 14.25 decision 1): the beams take turns, A on even
    lines, B on odd ones; where the one whose turn it is is parked (it has left the window), the other"""
    if i & 1:
        return ba if bb == HIDE else bb
    return bb if ba == HIDE else ba


def crossing_checks(ok):
    """SPEC 14.33: over a sweep of sweep frames and cameras, no beam that is in the window (its own byte not parked) is left out for more than one line of a
    collision stretch (14.25's rule left beam B out for the whole stretch: Paul's floating beam end)."""
    worst, where, stretches = 0, None, 0
    for cam in range(0, 3584 - 320, 24):
        for frame in range(0, 512, 4):
            raw = []
            chains(frame, cam, raw)
            if not raw:
                continue
            stretches += 1
            run = [0, 0]
            for i, ba, bb, got in raw:
                for k, own in enumerate((ba, bb)):
                    run[k] = run[k] + 1 if (own != HIDE and got != own) else 0
                    if run[k] > worst:
                        worst, where = run[k], (frame, cam, i + BEAM_TOP, "AB"[k])
    ok(stretches > 0, "the sweep has crossings (%d collision stretches)" % stretches)
    ok(worst <= 1, "at a crossing neither beam is left out for more than one line in a row: worst %d lines (sweep frame, camera, line, beam: %s)" % (worst, where))


def land(p0, six):
    """Where the chain's first MOVE lands for a WAIT whose x is p0 (screen px): 3 planes, 3 px after the WAIT (the engine's rule); 6 planes, the copper only gets some
    slots there, so the MOVE lands on the first slot of the 8 px grid (x = 7 mod 8) at or after p0 + 5 (measured on vAmiga, every line 88-112 of the frozen picture)."""
    if not six:
        return p0
    x = p0 + (LAND_OFF if p0 < 0 else 5)
    return x + (7 - x) % 8


LAND_OFF = 8   # (a 6-plane chain whose WAIT is left of the window, p0 < 0, lands its first MOVE on the first slot of the 8 px grid at or after p0 + 8; from the window on it is p0 + 5.
               # Was 4, measured at one chain parked at the left border (p0 -30, lands unseen either way); SPEC 14.30: the beams to the lamps cross the left edge in the
               # 6-plane lines, and vAmiga lands p0 -16 / -20 / -24 / -28 at -1 / -9 / -9 / -17 or before (tests/w4beams.agk enter1): an offset of 8 to 11 fits them all)
XF = 303   # px: in 6-plane lines the copper gets all its slots from here on (the bitplane fetch has ended), so a chained MOVE lasts 8 px, not 16 (measured on vAmiga, SPEC 14.14)


def advance(x, q, xf=XF):
    """Where the next chained MOVE lands after one that landed at x: q px later, but only half of q for the part of it past XF (6 planes; 3-plane lines are already at the copper's top speed)."""
    if q == Q3:
        return x + q
    if x >= xf:
        return x + q // 2
    if x + q <= xf:
        return x + q
    return x + (xf - x) + (q - (xf - x)) // 2


def smooth12(bg):
    """logicBeamSmoothBg: per nibble the rounded mean of lines i - 4 .. i + 3, clamped at the ends."""
    n = len(bg)
    out = []
    for i in range(n):
        w = 0
        for sh in (0, 4, 8):
            sm = sum((bg[min(max(k, 0), n - 1)] >> sh) & 15 for k in range(i - 4, i + 4))
            w |= ((sm + 4) >> 3) << sh
        out.append(w)
    return out


def span_colours_wide(i, lock, bg12):
    """the halo and core of a 24 px chain on beam line i, from its smoothed sky colour bg12"""
    t = fade(max(0, i - FIRST))   # (world 4: SPEC 14.25, from the first beam line)
    h = blend12(bg12, HALO_LOCK if lock else HALO, t)
    c = blend12(bg12, CORE_LOCK if lock else CORE, t)
    return h, c


def narrow12(h, c):
    """logicBeamNarrowLight: per nibble the rounded mean of halo, halo and core (SPEC 14.32)"""
    out = 0
    for sh in (0, 4, 8):
        out |= ((2 * ((h >> sh) & 15) + ((c >> sh) & 15) + 1) // 3) << sh
    return out


def span_colours(i, lock, bg12):
    """the halo and core the engine draws on beam line i: in a 6-plane line one 16 px MOVE of the chain's mean colour (halo, core, halo: SPEC 14.32)"""
    h, c = span_colours_wide(i, lock, bg12)
    return (h, narrow12(h, c)) if i >= SIX_AT else (h, c)


def luma12(c):
    """the light of a 12-bit colour on 0..255 (Rec. 601 weights)"""
    r, g, b = rgb12(c)
    return 0.299 * r + 0.587 * g + 0.114 * b


def beam_light(sky, i, lock):
    """(what a 24 px chain of line i adds to the line's light a pixel: the mean of halo, core, halo over its smoothed sky; what line i's drawn chain adds) (SPEC 14.32)"""
    bg = sky.sm12[i]
    h, c = span_colours_wide(i, lock, bg)
    wide = (2 * (luma12(h) - luma12(bg)) + luma12(c) - luma12(bg)) / 3
    hd, cd = span_colours(i, lock, bg)
    drawn = luma12(cd) - luma12(bg) if i >= SIX_AT else (2 * (luma12(hd) - luma12(bg)) + luma12(cd) - luma12(bg)) / 3
    return wide, drawn


def light_checks(sky, ok):
    """SPEC 14.32: across the skyline's top (line 88, where a chain becomes one 16 px MOVE) and down to the lamps the beam adds the light a pixel the 24 px chain
    would: no brighter, paler bar from the skyline down (Paul, WinUAE 2026-12-13: a flat pale-blue lower part against the banded upper part, a hard break)."""
    for lock in (0, 1):
        worst = (0.0, None)
        for i in range(SIX_AT, ALL):
            wide, drawn = beam_light(sky, i, lock)
            if wide > 4:
                r = drawn / wide
                if abs(r - 1) > abs(worst[0] - 1) or worst[1] is None:
                    worst = (r, i)
        ok(worst[1] is None or abs(worst[0] - 1) <= LIGHT_TOL, "the 6-plane lines add the 24 px chain's light a pixel (lock %d): worst ratio %.2f at line %s (allowed 1 +- %.2f)"
           % (lock, worst[0], None if worst[1] is None else worst[1] + BEAM_TOP, LIGHT_TOL))
        _w87, d87 = beam_light(sky, SIX_AT - 1, lock)
        _w88, d88 = beam_light(sky, SIX_AT, lock)
        r = d88 / d87 if d87 > 4 else 1.0
        ok(abs(r - 1) <= LIGHT_TOL, "no step of light at the skyline's top (lock %d): line 88 adds %.0f, line 87 %.0f a pixel (ratio %.2f)" % (lock, d88, d87, r))


class Sky:
    """The block's 232 gradient lines for a profile, and what a beam does to a line."""

    def __init__(self, profile):
        self.aga = profile == "a1200"
        D = defines(os.path.join(root, "src", "world4_art.h"))
        blob = open(os.path.join(root, "disk", "data", "w4_m10.bin"), "rb").read()
        o = D["WORLD4_M10_SKYAGA_OFFS" if self.aga else "WORLD4_M10_SKYOCS_OFFS"]
        n = M.SKY_LINES
        if self.aga:
            sky = [struct.unpack(">I", blob[o + 4 * i:o + 4 * i + 4])[0] for i in range(n)]
            o = D["WORLD4_M10_HAZEAGA_OFFS"]
            haze = [struct.unpack(">I", blob[o + 4 * i:o + 4 * i + 4])[0] for i in range(M.HAZE_LINES)]
            self.c24 = sky + haze
            self.lines = np.array([((c >> 16) & 255, (c >> 8) & 255, c & 255) for c in self.c24], np.uint8)
            # the high nibbles of each channel: what the copper's 12-bit word for the line is (cwSky24: uwHi), and what a LOCT-clear MOVE leaves
            self.hi12 = [(((c >> 20) & 15) << 8) | (((c >> 12) & 15) << 4) | ((c >> 4) & 15) for c in self.c24]
        else:
            sky = [struct.unpack(">H", blob[o + 2 * i:o + 2 * i + 2])[0] for i in range(n)]
            o = D["WORLD4_M10_HAZEOCS_OFFS"]
            haze = [struct.unpack(">H", blob[o + 2 * i:o + 2 * i + 2])[0] for i in range(M.HAZE_LINES)]
            self.hi12 = sky + haze
            self.lines = np.array([rgb12(c) for c in self.hi12], np.uint8)
        self.blob, self.D = blob, D
        self.sm12 = smooth12(self.hi12[:ALL]) + [0] * (NROWS - ALL)   # (the engine smooths the beam lines' own 12-bit words: sky, then haze)

    def hi_img(self):
        """The backdrop of the beam lines with every line in its high nibbles x 17 (what a LOCT-clear restore leaves)."""
        return np.array([[rgb12(self.hi12[i])] * 320 for i in range(NROWS)], np.uint8)

    def predict(self, frame, lock, nrows=NROWS, cam=0):
        """-> (img, judged): img[y - 24] for lines 24 .. 24 + 99 as a (100, 320, 3) array of the colours the backdrop shows, judged[y - 24, x] False where two chains
        collide (not predicted); the camera places the towers' beams, a hidden beam's chain has the line's own colour (SPEC 14.13)."""
        ch, mask = chains(frame, cam) if frame is not None else ([[] for _ in range(NROWS)], 0)
        img = np.zeros((NROWS, 320, 3), np.uint8)
        judged = np.ones((NROWS, 320), bool)
        for i in range(nrows):
            q = Q6 if i >= SIX_AT else Q3
            base = self.lines[i].copy()
            img[i, :] = base
            hi_rgb = rgb12(self.hi12[i])
            h, c = span_colours(i, lock, self.sm12[i])
            if self.aga and any(b == HIDE for b, _g in ch[i]):
                img[i, :] = hi_rgb   # (A1200: a chain parked in the blank restores with LOCT clear before the window: the whole line is its high nibbles x 17)
            ch_i = [(b, g) for b, g in ch[i] if b != HIDE]   # (a parked chain draws nothing)
            if self.aga and len(ch[i]) == 2 and all(b == HIDE for b, _g in ch[i]):
                judged[i, :48] = False   # (A1200, SPEC 14.26: two chains parked in one line's blank run after the line's four 24-bit sky MOVEs, so the second can show in the window's first 40 px; OCS keeps it in the border)
            hid = [group_hidden(mask, g, i < PAIR, i) for _b, g in ch_i]
            nar = i >= SIX_AT   # (world 4: one MOVE of core, then the restore)
            p0s = [((b & 0xFE) - HP0) * 2 + PX_OFF for b, _g in ch_i]
            ps = [land(p0, i >= SIX_AT) + (AGA_PX if self.aga else 0) for p0 in p0s]
            if self.aga and i == 0 and ps and ps[0] < AGA_MIN_PX:
                ps[0] = AGA_MIN_PX   # the line's four sky MOVEs are still being made: a chain wanted left of the window lands here
            gap = GAP_N if nar else GAP
            if len(ps) == 2 and ps[1] < ps[0] + gap * q:
                ps[1] = ps[0] + gap * q   # the copper is still busy with the first chain: its MOVEs, the restore, the second WAIT (met at once), then its first MOVE
            nm = 1 if nar else 3
            for k, p in enumerate(ps):
                xs = [p]
                for _j in range(nm):
                    xs.append(advance(xs[-1], q, XF + (AGA_PX if self.aga else 0)))   # (where each MOVE lands: 16 px apart in 6 planes, 8 px once the bitplane fetch has ended)
                cols = (c,) if nar else (h, c, h)
                for j, col in enumerate((self.hi12[i],) * nm if hid[k] else cols):   # (a hidden beam's chain: MOVEs of the line's own 12-bit colour)
                    x0, x1 = xs[j], xs[j + 1]
                    x0, x1 = max(0, x0), min(320, x1)
                    if x0 < x1:
                        img[i, x0:x1] = rgb12(col)
                end = max(0, min(320, xs[nm]))
                if self.aga and i == SIX_AT and p0s[k] < 0:
                    # (A1200, the first 6-plane line, a chain whose WAIT is left of the window, a beam pinned at the left edge: the first MOVE lands one 8 px slot earlier than the
                    # model says on this one line; not judged there, SPEC 14.14)
                    judged[i, :max(0, min(320, xs[nm] + 16))] = False
                if i >= SIX_AT and p0s[k] >= 0 and p0s[k] % 8 == 3:
                    # (a WAIT at x = 3 mod 8 in a 6-plane line: the first MOVE lands on the 8 px grid slot at p0 + 4 or the next one, p0 + 12, line by line: measured on two
                    # lines with the same WAIT byte; the chain's own pixels, the slot before and after, are not judged there: SPEC 14.14)
                    judged[i, max(0, xs[0] - 8):max(0, min(320, xs[nm] + 16))] = False
                if self.aga:   # the restore is a LOCT-clear write: both nibbles from the high ones, until the next line's own pair
                    img[i, end:] = hi_rgb
                # (OCS: the restore is the line's own colour, already there)
        return img, judged


def load_world(profile):
    """The strip's raster (126 x 3584 pens), the far skyline (42 x 320), the wisp shapes and positions, as tools/check_w4sky.py reads them."""
    art = M.find_art([])
    A = M.Art(art)
    L = A.L
    key, idx, rawfar, shift, seed = M.MISSION_SPECS[0]
    Mi = L.MISSIONS[idx]
    city = M.plan_city(A, key, idx, seed)      # (baked by default since 6c3: the crane, the towers' lamp housings and mast, the hangar door are in this raster)
    strip = city.strip
    far = A.S.far_plane(L.MISSIONS[idx], rawfar, shift, A.C.FAR_SQUASH[key])
    spal = np.array([(0, 0, 0)] + [L.rgb12(c) for c in Mi["strip"]], np.uint8)
    wpal = [None] + [L.rgb12(c) for c in Mi["wisp"]]
    # the same raster while a lock is on: the three towers' tiles swapped for their tell tiles (SPEC 14.23; the engine's stripTell), at the rows of g_pW4M10Tells
    strip_t = strip.copy()
    tells = []
    tops = city.bake[0] if getattr(city, "bake", None) else {}
    for col, row in load_tells():
        nm = "sl_head_tell" if col == 222 else "lamp_tell"
        if nm in tops:
            strip_t[row:row + 24, col * 16:col * 16 + 16] = tops[nm]
            tells.append((col, row))
    return strip, far, spal, wpal, strip_t, tells


def main(argv):
    argv = list(argv)
    if "--lens" in argv:   # (read at import: lens_on)
        i = argv.index("--lens")
        del argv[i:i + 2]
    print("check_w4beams: beams end on lines %d (A) and %d (B)%s" % (LENS[0], LENS[1], ", the baked lamps (W4_BEAM_LENS 1, SPEC 14.29)" if LENS_ON else ""))
    base = None
    if "--dir" in argv:
        i = argv.index("--dir")
        base = argv[i + 1]
        del argv[i:i + 2]
    model_only = None
    if "--model" in argv:
        i = argv.index("--model")
        model_only = argv[i + 1:i + 6]
        del argv[i:i + 6]
    profile = argv[0] if argv else "a500"
    shots = argv[1:] or SHOTS
    sky = Sky(profile)
    if model_only:
        prof, frame, lock, name, mcam = model_only[0], int(model_only[1]), int(model_only[2]), model_only[3], int(model_only[4])
        img, _ = Sky(prof).predict(frame, lock, cam=mcam)
        Image.fromarray(img).save(os.path.join(root, "build", "model-%s.png" % name))
        return 0
    strip, far, spal, wpal, strip_t, tells = load_world(profile)
    tell_seen = set()   # (lit, column): the towers whose tiles were compared in a shot, with the lock on and off
    D = sky.D
    blob = sky.blob
    wisps_on = profile in ("a500-ks31", "a1200")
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
    chop = {rgb12(c) for c in CHOPPER} | {rgb12(blend12(c, 0xFFF, 140)) for c in CHOPPER}   # (and the lock's flash: 55 % toward white, SPEC 14.19)
    base = base or os.path.join(root, "build", "agk", profile, "w4beams")
    fails = 0
    masks_seen = set()   # the hidden masks the shots were found to have (SPEC 14.13: every state of the towers is looked at)

    def ok(cond, msg):
        nonlocal fails
        print(("PASS " if cond else "FAIL ") + msg)
        if not cond:
            fails += 1

    light_checks(sky, ok)
    crossing_checks(ok)

    def camera(im):
        part = im[143:256]
        best = None
        sub = slice(0, 113, 4)
        for cam in range(0, strip.shape[1] - 320 + 1):
            w = strip[143 - STRIP_Y:, cam:cam + 320][sub]
            cnt = int((((spal[w] != part[sub]).any(axis=2)) & (w > 0)).sum())
            if best is None or cnt < best[0]:
                best = (cnt, cam)
        return best[1]

    def far_cover(cam):
        """far_cover[r, x]: the far skyline may hide the backdrop at line 88 + r (its offset may lag the strip's by a few px)."""
        cov = np.zeros((far.shape[0], 320), bool)
        for d in (0, -1, 1, -2, 2, -3, 3):
            cols = (np.arange(320) + (cam >> 2) + d) % 320
            cov |= far[:, cols] > 0
        return cov

    lit_positions = []   # the flares of the run ("AGK flare x=3472 y=58": world x, the aim point's y): where the volley's puffs burst
    try:
        for ln in open(os.path.join(base, "serial.txt")):
            mm = re.search(r"AGK flare x=(-?\d+) y=(-?\d+)", ln)
            if mm:
                lit_positions.append((int(mm.group(1)), int(mm.group(2))))
    except OSError:
        pass
    exempt_cols = np.array(sorted(chop | set(wcols)), np.uint8)   # the chopper's and the wisps' colours are not the backdrop's

    def exempt_of(a):
        m = np.zeros(a.shape[:2], bool)
        for c in exempt_cols:
            m |= (a == c).all(axis=2)
        return m

    def mismatch(im, img, judged, rows, cover=None, exempt=None):
        """pixels in lines 24 + rows[0] ... that differ from the prediction (chopper and wisp colours and covered pixels excepted)."""
        r0, r1 = rows
        a = im[24 + r0:24 + r1]
        e = img[r0:r1]
        bad = (a != e).any(axis=2) & judged[r0:r1]
        if cover is not None:
            for r in range(r0, r1):
                line = 24 + r
                if line >= FAR_Y and line - FAR_Y < cover.shape[0]:
                    bad[r - r0] &= ~cover[line - FAR_Y]
        return bad & ~(exempt[r0:r1] if exempt is not None else exempt_of(a))

    for name in shots:
        im = np.array(Image.open(os.path.join(base, name + ".screen.png")).convert("RGB"))
        cam = camera(im)
        win = strip[:, cam:cam + 320]
        lk = 0
        cover = far_cover(cam)
        ex = exempt_of(im[24:24 + NROWS])
        if name in LIT_AFTER:   # the nest's volley (SPEC 14.17): ranging puffs and bursts (smoke and explosion BOBs) around each lit position, in the pictures after a lock: not modelled
            for fx, fy in lit_positions:
                x0, x1 = max(0, fx - cam - 44), min(320, fx - cam + 45)
                y0, y1 = max(24, fy - 44), min(24 + NROWS, fy + 35)
                if x0 < x1 and y0 < y1:
                    ex[y0 - 24:y1 - 24, x0:x1] = True
        if name == "stip":
            # the stipple fallback: no beam colour, only pen 4 of PF1 (0xFEC, the cream of STYLE-world4) as dotted lines on the beams' own three lines, +-3 px
            pen4 = rgb12(0xFEC)
            # (the chopper's own cream rotor dots are pen 4's colour too: not counted inside the box of its other colours)
            others = np.zeros((256, 320), bool)
            for c in {rgb12(0xD22), rgb12(0x811), rgb12(0xF70), rgb12(0x38D), rgb12(0xFE4)}:   # (the chopper's red, orange, yellow and blue: no sky or skyline colour)
                others |= (im == np.array(c, np.uint8)).all(axis=2)
            ys, xs = np.nonzero(others[24:140])
            box = (xs.min() - 6, xs.max() + 6, ys.min() + 24 - 6, ys.max() + 24 + 6) if len(xs) else (0, -1, 0, -1)
            seen = [(y, x) for y in range(24, 124) for x in range(320) if tuple(int(v) for v in im[y, x]) == pen4 and not (y >= FAR_Y and cover[y - FAR_Y, x])
                    and not (box[0] <= x <= box[1] and box[2] <= y <= box[3])]
            best = None
            for f in range(0, 512, 1):
                sl = [slope(f, b) for b in range(2)]
                lines = []
                x0s, _mask = place(f, cam)
                for b, n in enumerate(BEAMS):
                    x0 = x0s[b]
                    if x0 is None:
                        continue   # (hidden: the stipple draws nothing for it)
                    yb = BEAM_TOP + FIRST + n - 1   # (the base line: the lens; the beam starts on line 36)
                    for k in (-1, 0, 1):
                        def e(dy, k=k, b=b, x0=x0):
                            cx = x0 + ((dy * sl[b]) >> 6)
                            hc = 2 + (dy >> 4)
                            hh = hc + 6 + (dy >> 5)
                            return (cx - hh, (cx - hc + cx + hc) // 2, cx + hh)[k + 1]
                        lines.append((yb, n, e(0), e(n - 1)))
                bad = 0
                for y, x in seen:
                    near = False
                    for yb, n, e0, e1 in lines:
                        if yb - n + 1 <= y <= yb:
                            xx = e0 + (e1 - e0) * (yb - y) / (n - 1)
                            if abs(x - xx) <= 3.5:
                                near = True
                                break
                    bad += not near
                if best is None or bad < best[0]:
                    best = (bad, f)
                if bad == 0:
                    break
            ok(len(seen) >= 40, "%s: the stipple draws its dotted pen-4 lines in lines 24-123 (%d pixels)" % (name, len(seen)))
            ok(best[0] == 0, "%s: every pen-4 pixel lies on one of the beams' three lines (sweep frame %d, %d stray)" % (name, best[1], best[0]))
            img0, judged0 = sky.predict(None, 0)
            bad = mismatch(im, img0, judged0, (0, SKY_ROWS), cover, ex)
            if sky.aga:   # (the chains stay in the list with the line's own colour: right of one the sky is the line's high nibbles x 17: either is the sky)
                bad &= mismatch(im, sky.hi_img(), judged0, (0, SKY_ROWS), cover, ex)
            pen4mask = np.array([[tuple(int(v) for v in im[24 + y, x]) == pen4 for x in range(320)] for y in range(SKY_ROWS)])
            bad &= ~pen4mask
            ok(int(bad.sum()) == 0, "%s: lines 24-123 are the block's sky but for the stipple: no beam colour, %d pixels differ" % (name, int(bad.sum())))
        else:
            if name == "off":
                cands = [(None, 0)]
            elif name in FROZEN:
                cands = [(0, LOCKED.get(name, 0))]
            else:
                cands = [(f, lk) for f in range(512) for lk in (0, 1)]
            best = None
            for f, lk in cands:
                img, judged = sky.predict(f, lk, 64, cam)
                n = int(mismatch(im, img, judged, (0, 64), None, ex).sum())
                if best is None or n < best[0]:
                    best = (n, f, lk)
                if n == 0 and len(cands) > 1 and False:
                    break
            n, f, lk = best
            img, judged = sky.predict(f, lk, NROWS, cam)
            hide = chains(f, cam)[1] if f is not None else 3   # (the hidden mask at the found sweep frame and camera: the towers' beams outside the window)
            if f is not None:
                masks_seen.add(hide)
            what = "no beams" if f is None else "sweep frame %d, %s, beams hidden mask %d" % (f, "locked" if lk else "free", hide)
            bad = mismatch(im, img, judged, (0, 64), None, ex)
            if sky.aga and f is None:
                bad &= mismatch(im, sky.hi_img(), judged, (0, 64), None, ex)
            ok(int(bad.sum()) == 0, "%s (camera %d, %s): lines 24-87 are the block's sky and the beams' chains, %d of %d pixels differ" % (name, cam, what, int(bad.sum()), 64 * 320))
            bad = mismatch(im, img, judged, (64, SKY_ROWS), cover, ex)
            if sky.aga and f is None:
                bad &= mismatch(im, sky.hi_img(), judged, (64, SKY_ROWS), cover, ex)
            if sky.aga and f is not None and hide:
                # (A1200, a beam hidden: its parked chain's restore MOVE, LOCT clear, is late enough to land in the start of the next line, so line 88's first 16 px are the
                # line's high nibbles x 17 until the line's own 24-bit MOVE: the deferred AGA edge of SPEC 14.11 point 6, one line, 16 px, one level of green)
                bad[0, :16] &= mismatch(im, sky.hi_img(), judged, (64, SKY_ROWS), cover, ex)[0, :16]
            if bad.any() and os.environ.get("W4B_VERBOSE"):
                for yy, xx in list(zip(*np.nonzero(bad)))[:60]:
                    print("   line %d x %d seen %s predicted %s" % (88 + yy, xx, tuple(int(v) for v in im[88 + yy, xx]), tuple(int(v) for v in img[64 + yy, xx])))
            ok(int(bad.sum()) == 0, "%s: lines 88-129 (the beams over the far skyline's gaps) %d pixels differ" % (name, int(bad.sum())))
            if f is not None:
                # a chain really is there: in the lines where a beam is predicted the beam's core colour appears (a checker that predicts nothing proves nothing)
                # (only lines whose core differs from the line's own colour: the faded tip's core is the sky, SPEC 14.25)
                rows = [i for i in range(SKY_ROWS) if span_colours(i, lk, sky.sm12[i])[1] not in (sky.hi12[i],)]
                core_px = sum(int(((im[24 + i] == rgb12(span_colours(i, lk, sky.sm12[i])[1])).all(axis=1)).sum()) for i in rows)
                core_model = sum(int(((img[i] == rgb12(span_colours(i, lk, sky.sm12[i])[1])).all(axis=1)).sum()) for i in rows)
                if hide == 3:   # both beams hidden: nothing of a beam anywhere (the parked chains have the line's own colour)
                    ok(core_px == 0 and core_model == 0, "%s: both beams hidden: %d core-coloured pixels in lines 24-129 (none)" % (name, core_px))
                else:
                    ok(core_model >= 40 and core_px >= min(200, core_model * 6 // 10),
                       "%s: %d core-coloured pixels in lines 24-129 (the model has %d; at least 60 %% of it, up to 200)" % (name, core_px, core_model))
        # the haze (lines 130-255) where the terrain is empty: beam B's chains down to its lens (the model), then the line's own colour; nothing below the lens
        lines = sky.lines
        hz = im[STRIP_Y:256]
        hexp = np.array(np.broadcast_to(lines[M.SKY_LINES:, None, :], hz.shape))
        if name in ("off", "stip"):
            hmod, hjud = None, None
        else:
            hmod, hjud = sky.predict(f, lk, NROWS, cam)
            hexp[:NROWS - SKY_ROWS] = hmod[SKY_ROWS:]
        win = (strip_t if lk else strip)[:, cam:cam + 320]   # (the lock's tell tiles are in the ring while the beams are warm)
        # the baked towers, pixel for pixel: each tower's 16 x 24 tile (the plain one, or the tell tile while locked) where it is wholly in the window; the chopper may cover it
        amb = name in ("stip", "off")   # (these shots' lock state is not in the beams' colours - the stipple has none, the beams are off - and the tell tiles may still be in the ring from the lock before)
        for col, row in tells:
            x0 = col * 16 - cam
            if x0 < 0 or x0 + 16 > 320:
                continue
            got = im[STRIP_Y + row:STRIP_Y + row + 24, x0:x0 + 16]
            best = None
            for variant, raster in ((0, strip), (1, strip_t)) if amb else ((lk, strip_t if lk else strip),):
                exp_pens = raster[row:row + 24, x0 + cam:x0 + cam + 16]
                bad = ((got != spal[exp_pens]).any(axis=2)) & (exp_pens > 0)
                for yy, xx in zip(*np.nonzero(bad)):
                    if tuple(int(v) for v in got[yy, xx]) in chop:
                        bad[yy, xx] = False
                if best is None or int(bad.sum()) < best[0]:
                    best = (int(bad.sum()), variant, int((exp_pens > 0).sum()))
            ok(best[0] == 0, "%s: the tower tile of column %d is the %s one, pixel for pixel: %d of %d pixels differ" % (name, col, "tell" if best[1] else "plain", best[0], best[2]))
            if not amb:
                tell_seen.add((bool(lk), col))
        empty = ((strip[:, cam:cam + 320] == 0) & (strip_t[:, cam:cam + 320] == 0)) if amb else win == 0
        bad = (hz != hexp).any(axis=2) & empty
        if hjud is not None:
            bad[:NROWS - SKY_ROWS] &= hjud[SKY_ROWS:]
        if name == "stip" or name == "off":   # (no beam colour: the chains carry the line's own colour; on the A1200 right of a chain the high nibbles)
            if sky.aga and NROWS > SKY_ROWS:   # (only when a beam reaches the haze)
                hi = np.array([[rgb12(sky.hi12[SKY_ROWS + r])] * 320 for r in range(NROWS - SKY_ROWS)], np.uint8)
                bad[:NROWS - SKY_ROWS] &= (hz[:NROWS - SKY_ROWS] != hi).any(axis=2)
        for yy, xx in zip(*np.nonzero(bad)):
            c = tuple(int(v) for v in hz[yy, xx])
            if c in wcols or c in chop:
                bad[yy, xx] = False
        for col in SITES:   # a penthouse and its pad bed (BOBs, 104 px from the roof's first column) stand over the terrain's empty rows: not the haze's
            x0 = col * 16 - cam
            bad[:, max(0, x0):max(0, min(320, x0 + 104))] = False
        ok(int(bad.sum()) == 0, "%s: the haze (130-255) where the terrain is empty is the block's lines and the beams' chains to their ends (%d, %d): %d of %d pixels differ" % (name, LENS[0], LENS[1], int(bad.sum()), int(empty.sum())))
        # the wisps
        img_for_wisp, _ = sky.predict(None if name == "off" else f if name != "stip" else None, lk if name != "stip" else 0, NROWS, cam)
        def bgp(line, x):
            return tuple(int(v) for v in (img_for_wisp[line - 24, x] if line - 24 < NROWS else lines[line - 24]))

        if not wisps_on:
            full = np.concatenate([img_for_wisp, np.broadcast_to(lines[NROWS:, None, :], (232 - NROWS, 320, 3))])   # the backdrop of lines 24-255
            is_w = np.zeros((232, 320), bool)
            for c in wcols:
                is_w |= (im[24:256] == np.array(c, np.uint8)).all(axis=2)
            stray = is_w & (im[24:256] != full).any(axis=2)
            stray[STRIP_Y - 24:] &= ~(win > 0)
            strays = int(stray.sum())
            ok(strays == 0, "%s: OCS draws no wisp (channel 6 is the null sprite), and nothing else in the wisp colours: %d stray pixels" % (name, strays))
            continue
        far_alt = [(np.arange(320) + (cam >> 2) + d) % 320 for d in (0, -1, 1, -2, 2, -3, 3)]
        still = name in ("still1", "caught", "locked", "freed", "off") or name in FROZEN
        for i, (y0, h, item, bx) in enumerate(wisps):
            def observed():
                out = set()
                for r in range(h):
                    for x in range(320):
                        c = tuple(int(v) for v in im[y0 + r, x])
                        if c in wcols and c != tuple(int(v) for v in lines[y0 + r - 24]) and c != bgp(y0 + r, x):
                            out.add((x, r, wcols[c]))
                return out

            def predicted(x0, far_cols):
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
                        if tuple(int(v) for v in im[y0 + r, sx]) in chop:
                            continue   # (the chopper is in front of the wisps)
                        pc = tuple(int(v) for v in wpal[pen])
                        if pc == tuple(int(v) for v in lines[line - 24]) or pc == bgp(line, sx):
                            continue
                        out.add((sx, r, pen))
                return out
            obs = observed()
            got = None
            for c8 in ((cam >> 3,) if still else (cam >> 3, (cam >> 3) - 1, (cam >> 3) + 1)):
                x = (bx - c8 + 64) % 384 - 64
                x0 = x if -16 <= x < 320 else None
                for fc in (far_alt[:1] if still else far_alt):
                    pred = predicted(x0, fc) if x0 is not None else set()
                    if pred == obs:
                        got = (c8, x0)
                        break
                if got:
                    break
            if got is None and os.environ.get("W4B_VERBOSE"):
                x = (bx - (cam >> 3) + 64) % 384 - 64
                pr = predicted(x, far_alt[0]) if -16 <= x < 320 else set()
                print("   wisp %d: seen-only %s  predicted-only %s" % (i, sorted(obs - pr)[:12], sorted(pr - obs)[:12]))
            ok(got is not None, "%s wisp %d (line %d): %s" % (name, i, y0, ("x %s, %d pixels = the prediction of logicW4WispX for camera/8 %d (behind the terrain, the skyline and the beams)" % (got[1], len(obs), got[0])) if got else
                                                         "the picture is not what logicW4WispX predicts (camera/8 %d): %d pixels seen" % (cam >> 3, len(obs))))
    if shots == SHOTS:   # (a full run: the towers were seen in every state: both beams shown (0), one hidden (2), both hidden (3))
        ok({0, 2, 3} <= masks_seen, "the shots show the beams with both towers in view, with one beam hidden and with both hidden (hidden masks seen: %s)" % sorted(masks_seen))
    if shots == SHOTS:   # (a full run saw the tower tiles plain and, with a lock on, swapped)
        ok(any(l for l, _c in tell_seen) and any(not l for l, _c in tell_seen), "the shots show the tower tiles both plain and swapped for the tell (seen: %s)" % sorted(tell_seen))
    print("check_w4beams:", "FAIL" if fails else "ok")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
