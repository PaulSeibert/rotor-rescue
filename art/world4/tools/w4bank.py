"""World 4 "Harbour City" tile bank: top tiles (16 x 24, parapet line at tile row 12), full-height fills (16 x 126, altitude baked) and the far skyline.

Strip pens (PF2, 7 per mission, same roles in all three missions, only the palette differs):
  1 deep wall / silhouette   2 shaded wall   3 wall body   4 lit rim (left edges, parapet top)   5 dim light / fire wash / glow
  6 lit window (shared with far)   7 hot light: lamp core (shared with far)
Everything is deterministic (no random state outside hash01) and rebuilt from the Retro Diffusion facade close-ups in raw/.
"""
import os, math
import numpy as np
from PIL import Image
import w4lib as L

H = L.STRIP_H            # 126 rows
FIRST = 21               # rows 0-20 of a fill are never visible (highest roof furniture row 6 + 24-row top tile + ...) and are not stored
GROUND_ROW = L.GROUND_Y - L.STRIP_Y     # 106: the street surface
WATER_ROW = 106                          # water and quay tiles are placed on the kerb row; the water surface is tile row 15 = strip row 109 (17 rows of harbour)
TOP_H, SURF = 24, 12                     # top tile height; the parapet's top row inside the tile
hash01 = L.hash01

PEN_PAL = [0x011, 0x123, 0x234, 0x456, 0xC93, 0xFC6, 0xFFD]      # the palette the RD calls carried (M10 strip pens)


# ------------------------------------------------------------------------------------------------ source loading
def load_pens(name, rawdir=None):
    rawdir = rawdir or L.RAW
    im = Image.open(os.path.join(rawdir, name + ".png")).convert("RGB")
    px = im.load()
    pal = [L.rgb12(c) for c in PEN_PAL]
    a = np.zeros((im.height, im.width), np.uint8)
    for y in range(im.height):
        for x in range(im.width):
            a[y, x] = L.nearest(px[x, y], pal) + 1
    return a


def R(a, pen, x0, y0, x1, y1):
    h, w = a.shape
    a[max(0, y0):min(h, y1 + 1), max(0, x0):min(w, x1 + 1)] = pen


def P(a, pen, pts):
    h, w = a.shape
    for (x, y) in pts:
        if 0 <= x < w and 0 <= y < h:
            a[y, x] = pen


# ------------------------------------------------------------------------------------------------ plinth and ground floor (rows 93-125)
def ground_floor(a, seed, shop=0, plinth=0):
    """rows 93-105 shopfronts / dock doors, row 106 kerb, rows 106-125 masonry plinth with basement slots. Written into the 16 x 126 fill `a`."""
    # cornice line over the shops
    a[92, :] = 2
    a[93, :] = 4
    a[94, :] = 3
    a[95:106, :] = 1
    if shop == 0:                               # two lit shop windows, a door
        for k, x0 in enumerate((1, 9)):
            R(a, 5, x0, 97, x0 + 5, 104)
            R(a, 6, x0, 97, x0 + 5, 99)
            R(a, 2, x0 + 2, 97, x0 + 2, 104) if k else None
            P(a, 2, [(x0 + 5, 97), (x0, 104)])
        R(a, 3, 0, 96, 15, 96)
    elif shop == 1:                             # one wide shop window and a lit sign
        R(a, 5, 2, 98, 13, 104)
        R(a, 6, 2, 98, 13, 100)
        R(a, 1, 7, 98, 7, 104)
        R(a, 6, 3, 95, 12, 95)
    elif shop == 2:                             # closed: shutters (ribs) with a lamp
        for x in range(0, 16, 2):
            R(a, 2, x, 97, x, 105)
        R(a, 3, 0, 97, 15, 97)
        P(a, 7, [(7, 96), (8, 96)])
        P(a, 5, [(6, 96), (9, 96), (7, 95), (8, 95)])
    else:                                       # open arcade: dark with a lit far window
        R(a, 2, 1, 97, 5, 105); R(a, 2, 10, 97, 14, 105)
        R(a, 5, 6, 99, 9, 104)
    a[105, :] = np.where(a[105, :] == 1, 2, a[105, :])
    # kerb and plinth
    a[106, :] = 4
    a[107, :] = 3
    for y in range(108, 126):
        t = (y - 108) / 17.0
        for x in range(16):
            a[y, x] = 3 if t < 0.25 else 2 if t < 0.6 else 1
    # stone courses: mortar rows every 5-6 rows, staggered vertical joints, chipped lit corners
    yy = 109
    k = 0
    while yy < 126:
        a[yy, :] = 1
        off = (k * 5 + int(hash01(seed, k, 1) * 6)) % 8
        for x in range(off, 16, 8):
            R(a, 1, x, yy + 1, x, min(125, yy + 5))
            if yy + 1 < 126 and hash01(seed, x, yy) < 0.5:
                a[yy + 1, (x + 1) % 16] = 4 if yy < 116 else 3
        yy += 5 + (k % 2)
        k += 1
    if plinth == 1:                              # two arches with a lamp inside (a service passage), jambs lit on the left
        for x0 in (1, 9):
            R(a, 1, x0, 110, x0 + 5, 125)
            R(a, 1, x0 + 1, 109, x0 + 4, 109)
            R(a, 4, x0 - 1, 110, x0 - 1, 117); R(a, 3, x0 - 1, 118, x0 - 1, 124)
            P(a, 6, [(x0 + 2, 113), (x0 + 3, 113)]); P(a, 5, [(x0 + 1, 113), (x0 + 4, 113), (x0 + 2, 114), (x0 + 3, 114)])
    elif plinth == 2:                            # a grating with lit slots over the cellar
        R(a, 1, 2, 111, 13, 118)
        for x in range(3, 13, 2):
            R(a, 5, x, 112, x, 117)
        R(a, 4, 1, 110, 14, 110)
    elif plinth == 3:                            # pipes along the wall, a drain, a stain
        R(a, 4, 0, 111, 15, 111); R(a, 3, 0, 112, 15, 113); R(a, 1, 0, 114, 15, 114)
        R(a, 3, 4, 114, 5, 124); R(a, 4, 4, 114, 4, 124); R(a, 1, 6, 114, 6, 124)
        R(a, 5, 12, 118, 14, 118)
    elif plinth == 4:                            # three steps down to a lit basement door
        for k in range(3):
            R(a, 4, 2 + k * 2, 110 + k * 3, 3 + k * 2, 110 + k * 3)
            R(a, 3, 2 + k * 2, 111 + k * 3, 3 + k * 2, 112 + k * 3)
        R(a, 1, 9, 112, 14, 125); R(a, 5, 10, 113, 13, 124); R(a, 6, 10, 113, 13, 114); R(a, 1, 11, 113, 11, 124)
    elif plinth == 5:                            # a vent grille cluster and a lit slot sign
        for x0 in (2, 9):
            R(a, 1, x0, 112, x0 + 4, 117)
            for yy in range(113, 117, 2):
                R(a, 3, x0, yy, x0 + 4, yy)
        R(a, 5, 4, 120, 11, 121); R(a, 6, 6, 120, 9, 120)
    # stains: dark blotches over the courses, never the same twice
    for k in range(2):
        cx, cy = int(hash01(seed, k, 5) * 16), 110 + int(hash01(seed, k, 6) * 8)
        rx, ry = 2 + int(hash01(seed, k, 7) * 3), 1 + int(hash01(seed, k, 8) * 2)
        for yy in range(cy - ry, cy + ry + 1):
            for xx in range(cx - rx, cx + rx + 1):
                if 108 <= yy < 126 and ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1.0 - 0.3 * hash01(xx, yy, seed):
                    a[yy, xx % 16] = 1
    # darken toward the bottom with a broken pen-1 edge (no straight row)
    for x in range(16):
        d = 120 + int(hash01(seed, x, 3) * 4)
        a[d:, x] = 1
    # a lit basement slot every other fill
    if shop in (0, 2):
        R(a, 5, 6, 111, 9, 112)
        R(a, 6, 7, 111, 8, 111)


# ------------------------------------------------------------------------------------------------ body fills from the RD facades
BODIES = [("fac_b_0", 40, 6), ("fac_b_1", 52, 6), ("fac_b_2", 56, 4), ("fac_b_3", 28, 12), ("fac_a_0", 16, 6), ("fac_b_1", 76, 6),
          ("fac_c_1", 44, 6), ("fac_c_3", 52, 8), ("fac_d_1", 40, 4), ("fac_d_3", 36, 6)]
NBODY = len(BODIES)


def _despeckle(a):
    out = a.copy()
    h, w = a.shape
    for y in range(1, h - 1):
        for x in range(w):
            v = a[y, x]
            if v in (5, 6, 7):
                nb = [a[y - 1, x], a[y + 1, x], a[y, (x - 1) % w], a[y, (x + 1) % w]]
                if sum(1 for n in nb if n in (5, 6, 7)) == 0:
                    out[y, x] = 2           # an isolated lit pixel is noise
    return out


def body_fill(idx, rawdir=None):
    """one 126-row fill: rows 21-91 from a 16-px slice of an RD facade (windows, pilasters, floor bands), ground floor and plinth in code.
    The slice is picked so its left and right columns continue each other (the wrap error was minimised over x offsets by w4pick)."""
    name, x0, y0 = BODIES[idx]
    src = load_pens(name, rawdir)
    a = np.zeros((H, 16), np.uint8)
    n = 92 - FIRST
    sl = src[y0:y0 + n, x0:x0 + 16].copy()
    sl[sl == 7] = 6
    sl = _despeckle(sl)
    a[FIRST:FIRST + n] = sl
    # rows above FIRST are never stored: mirror for completeness
    a[:FIRST] = a[FIRST:FIRST + FIRST][::-1]
    ground_floor(a, 100 + idx, shop=idx % 4, plinth=(0, 1, 2, 3, 4, 5, 3, 1, 5, 4)[idx % 10])
    return a


def edge_fill(body, side):
    """left edge (lit rim: pen 4 then 3) or right edge (shade: pen 2 then 1) of a building: a body with its outer two columns re-toned"""
    a = body.copy()
    if side == "L":
        a[FIRST:106, 0] = 4
        a[FIRST:106, 1] = 3
        a[93, 0] = 4
    else:
        a[FIRST:106, 15] = 1
        a[FIRST:106, 14] = np.where(a[FIRST:106, 14] > 4, a[FIRST:106, 14], 1)
    return a


def burnt_fill(idx, rawdir=None):
    """a gutted facade (mission 11): windows blown, some glowing with the fire inside (pen 5), soot streaks above every window"""
    base = body_fill(idx)
    a = base.copy()
    for y in range(FIRST, 92):
        for x in range(16):
            v = base[y, x]
            if v in (5, 6, 7):
                glow = hash01(x // 3, y // 8, 40 + idx) < 0.45
                a[y, x] = 5 if glow else 1
    # soot: a dark streak 1-2 px wide above each window block, rising 4-9 rows
    for y in range(FIRST + 6, 92):
        for x in range(16):
            if base[y, x] in (5, 6) and base[y - 1, x] not in (5, 6):
                ln = 4 + int(hash01(x, y, 41) * 6)
                for k in range(1, ln):
                    if y - k >= FIRST and a[y - k, x] in (2, 3, 4):
                        a[y - k, x] = 1
    # scorched rim and a few cracks
    for x in range(16):
        for y in range(FIRST, 92):
            if a[y, x] == 4:
                a[y, x] = 3
    return a


def ware_fill(seed=7):
    """dock shed wall: vertical corrugation (period 4: lit, body, shade, body), a roller door with a lit slit, small high lit windows"""
    a = np.zeros((H, 16), np.uint8)
    for x in range(16):
        a[FIRST:106, x] = (3, 2, 1, 2)[x % 4]
    for y in range(FIRST, 106):
        for x in range(16):
            if x % 4 == 0 and hash01(x, y, seed) < 0.18:
                a[y, x] = 4
    # high windows band (rows 40-45) lit in two of four bays
    for x0 in (1, 9):
        R(a, 5, x0, 40, x0 + 4, 44)
        R(a, 6, x0, 40, x0 + 4, 41)
        R(a, 1, x0 + 2, 40, x0 + 2, 44)
    # roller door
    R(a, 2, 2, 78, 13, 105)
    for y in range(80, 105, 3):
        R(a, 1, 2, y, 13, y)
    R(a, 5, 3, 104, 12, 105)
    R(a, 6, 5, 105, 10, 105)
    a[:FIRST] = a[FIRST:2 * FIRST][::-1]
    ground_floor_lite(a)
    return a


def ground_floor_lite(a):
    """kerb + plinth only (rows 106-125), for dock walls whose door reaches the ground"""
    tmp = np.zeros_like(a)
    ground_floor(tmp, 31, shop=3)
    a[106:] = tmp[106:]


def cont_fill(seed=9):
    """stacked shipping containers (each 8 rows tall, 16 or 8 px of an end/side), ribbed, three pens, lit top rims, broken joints"""
    a = np.zeros((H, 16), np.uint8)
    pat = [3, 2, 4, 2, 3, 1]
    for y in range(FIRST, 106):
        row = (y - FIRST) // 9
        r = (y - FIRST) % 9
        body = pat[(row * 2 + int(hash01(row, seed, 1) * 3)) % len(pat)]
        for x in range(16):
            v = body
            if r == 0:
                v = 4 if body != 1 else 2          # lit top rim
            elif r == 8:
                v = 1                              # joint
            elif x % 3 == 1:
                v = 1 if body in (3, 4) else 2     # ribs
            a[y, x] = v
        if hash01(row, seed, 2) < 0.5:
            a[y, (row * 5) % 16] = 1               # a stagger joint between containers
    a[:FIRST] = a[FIRST:2 * FIRST][::-1]
    ground_floor_lite(a)
    return a


def mid_fill(idx=0, seed=61):
    """a distant block seen down an alley: dim wall (pens 2-3 with a lit left rim), tiny dim windows (pen 5, rare 6), no pilasters;
    the ground floor is the same baked row structure as every fill, shops dim"""
    a = np.zeros((H, 16), np.uint8)
    for y in range(FIRST, 92):
        for x in range(16):
            r = hash01(x, y, seed + idx)
            a[y, x] = 3 if r < 0.12 else 2
    for fy in range(FIRST + 3, 90, 7):                   # floors of small windows, two bays per fill, a few lit
        for bx in (1, 9):
            for k in range(2):
                x0 = bx + k * 3
                lit = hash01(x0, fy, seed + 3 + idx)
                p = 5 if lit < 0.40 else (6 if lit < 0.46 else 1)
                R(a, p, x0, fy, x0 + 1, fy + 2)
    for y in range(FIRST, 92):
        a[y, 0] = 3
    a[:FIRST] = a[FIRST:2 * FIRST][::-1]
    ground_floor(a, 71 + idx, shop=3, plinth=0)
    a[95:105, :] = np.where(a[95:105, :] == 5, 5, 1)
    return a



WATER_SRC = [("water_a_0", 8), ("water_a_3", 36), ("water_a_1", 52), ("water_a_3", 84)]


def water_slice(k):
    """a 9-row, 16-px cut of an RD night-harbour close-up (lamp reflections, ripples), pens 1-7; the last two rows fade into pen 1 (the deep)"""
    name, x0 = WATER_SRC[k % len(WATER_SRC)]
    try:
        src = load_pens(name)
    except FileNotFoundError:
        return None
    y0 = 52
    sl = src[y0:y0 + 9, x0:x0 + 16].copy()
    sl[sl == 7] = 6
    for r in (7, 8):
        for x in range(16):
            if sl[r, x] >= 4 and hash01(x, r, 90 + k) < 0.55 + 0.2 * (r - 7):
                sl[r, x] = 1
    sl[sl == 0] = 1
    return sl


def water_fill2(seed=6):
    """WATER2: the deep: dark, short broken amber reflection dashes thinning with depth (only rows 118-125 are ever visible)"""
    a = np.ones((H, 16), np.uint8)
    for y in range(118, H):
        for x in range(16):
            r = hash01(x, y, seed)
            if r < 0.10 and (y + x) % 2 == 0:
                a[y, x] = 2
    for x0 in (2, 6, 11):
        for y in (118, 120, 123):
            if hash01(x0, y, seed + 2) < 0.7:
                a[y, x0:x0 + 1 + int(hash01(y, x0, seed) * 2)] = 5
    return a


def ship_fill(seed=71):
    """freighter hull: dark steel plating with riveted seams and a row of lit portholes (rows 40-108), the deep water below the waterline (rows 109-125);
    stored rows 40-125 only (the top 40 rows of the fill are always under the tile or the sky)"""
    a = np.ones((H, 16), np.uint8)
    for y in range(FIRST, 109):
        for x in range(16):
            a[y, x] = 2 if hash01(x, y, seed) < 0.82 else 3
    for y in range(FIRST + 3, 109, 9):
        a[y, :] = 1
    for x in range(0, 16, 8):
        a[FIRST:109, x] = 1
    for x in (2, 6, 10, 14):
        for y in (96, 100):
            R(a, 5, x, y, x + 1, y + 1)
        a[96, x] = 6
    R(a, 4, 0, 106, 15, 106)
    R(a, 1, 0, 108, 15, 108)
    for x in range(16):                             # round 3b: foam along the waterline (a hull's wash), broken
        if hash01(x, 109, seed + 5) < 0.6:
            a[109, x] = 4
        if hash01(x, 110, seed + 6) < 0.35:
            a[110, x] = 3
    for y in range(109, H):
        for x in range(16):
            a[y, x] = 1 if hash01(x, y, seed + 1) < 0.85 else 2
    for x0 in (3, 9):
        for y in range(110, H, 3):
            a[y, x0:x0 + 1 + int(hash01(x0, y, seed) * 2)] = 5
    return a


def water_fill(seed=5):
    """the harbour: dark deep water with broken amber reflections (a lamp's column of dashes), lit ripple dashes thinning with depth"""
    a = np.ones((H, 16), np.uint8)
    for y in range(FIRST, H):
        d = (y - FIRST) / (H - FIRST)
        for x in range(16):
            r = hash01(x, y, seed)
            if r < 0.20 * (1 - d) and (y + x // 3) % 3 == 0:
                a[y, x] = 2
            if r > 0.985 - 0.02 * (1 - d):
                a[y, x] = 3
    for x0 in (3, 11):
        for y in range(FIRST + 4, H - 6, 4):
            w = 1 + int(hash01(x0, y, seed + 1) * 3)
            a[y, x0:x0 + w] = 5 if hash01(y, x0, seed) < 0.7 else 6
    return a


# ------------------------------------------------------------------------------------------------ top tiles (16 x 24, parapet top at row 12)
def _parapet(a, x0=0, x1=15, dent=False, lit_left=False):
    """cornice rows 12-15 and plain wall to row 23 between x0 and x1"""
    R(a, 4, x0, 12, x1, 12)
    R(a, 3, x0, 13, x1, 14)
    R(a, 1, x0, 15, x1, 15)
    R(a, 2, x0, 16, x1, 23)
    for x in range(x0, x1 + 1):
        if (x * 7 + 3) % 5 == 0:
            a[18 + (x % 3), x] = 3
    if dent:
        for x in range(x0, x1 + 1, 4):
            a[14, x] = 2
    a[12, x1] = 3                                  # the right end of the lit edge falls into shade


def _sil(a, pen_body, x0, y0, x1, y1, lit_left=True, lit_top=True):
    """a roof-furniture silhouette: body pen, lit top and left rim"""
    R(a, pen_body, x0, y0, x1, y1)
    if lit_top:
        R(a, 4, x0, y0, x1 - 1, y0)
    if lit_left:
        R(a, 3, x0, y0 + 1, x0, y1)


def make_top(name):
    a = np.zeros((TOP_H, 16), np.uint8)
    if name == "flat":
        _parapet(a, dent=True)
    elif name == "flat_ac":
        _parapet(a)
        _sil(a, 1, 3, 6, 11, 11)
        R(a, 2, 4, 8, 4, 10); R(a, 2, 7, 8, 7, 10); R(a, 2, 10, 8, 10, 10)
        R(a, 3, 12, 9, 13, 11)
    elif name == "flat_vent":
        _parapet(a, dent=True)
        _sil(a, 1, 2, 4, 4, 11); _sil(a, 1, 8, 6, 10, 11)
        R(a, 4, 1, 3, 5, 3); R(a, 4, 7, 5, 11, 5)
        R(a, 2, 13, 9, 14, 11)
    elif name == "flat_stair":
        _parapet(a)
        _sil(a, 1, 3, 4, 12, 11)
        R(a, 5, 6, 8, 9, 11); R(a, 6, 7, 8, 8, 9)       # lit door
        R(a, 1, 8, 8, 8, 11)
        R(a, 7, 5, 6, 5, 6)                            # roof lamp
    elif name == "flat_tank":
        _parapet(a)
        R(a, 1, 4, 10, 4, 11); R(a, 1, 11, 10, 11, 11)  # legs
        R(a, 1, 3, 4, 12, 9)
        R(a, 3, 3, 4, 3, 9); R(a, 4, 4, 3, 11, 3)        # lit rim, domed lid
        R(a, 2, 5, 2, 10, 2)
        for y in (5, 7):
            R(a, 2, 4, y, 12, y)                         # hoops
    elif name == "flat_ant":
        _parapet(a)
        R(a, 1, 8, 0, 8, 11)
        R(a, 3, 7, 5, 7, 11)
        R(a, 1, 6, 4, 10, 4)
        P(a, 7, [(8, 0)])                                # the warning lamp, one hot pixel
        P(a, 5, [(7, 0), (9, 0), (8, 1)])
        P(a, 1, [(5, 11), (6, 10), (6, 11), (10, 10), (11, 11)])
    elif name == "flat_sign":
        _parapet(a)
        R(a, 1, 3, 3, 12, 10)                            # a roof sign board seen edge-on: lit letters
        R(a, 4, 3, 3, 12, 3)
        for x in (5, 7, 9, 11):
            R(a, 6, x, 5, x, 8)
        R(a, 5, 4, 9, 11, 9)
        R(a, 1, 4, 11, 4, 11); R(a, 1, 11, 11, 11, 11)
    elif name == "cornerL":
        _parapet(a, 2, 15, dent=True)
        R(a, 4, 0, 12, 1, 23)
        R(a, 3, 1, 14, 1, 23)
        a[12, 0:2] = 4
    elif name == "cornerR":
        _parapet(a, 0, 13, dent=True)
        R(a, 1, 14, 12, 15, 23)
        R(a, 2, 14, 12, 14, 12)
    elif name == "saw_a" or name == "saw_b":
        ph = 0 if name == "saw_a" else 5
        for x in range(16):
            t = (x + ph) % 10
            top = 12 - (t if t < 8 else 8 - (t - 8) * 4) // 1
            top = max(5, top)
            R(a, 1, x, top, x, 23)
            a[top, x] = 4 if t < 8 else 3                # the lit sloping face
        for x in range(16):
            t = (x + ph) % 10
            if t == 9:
                R(a, 1, x, 4, x, 12)
                a[3 if False else 4, x] = 1
        R(a, 2, 0, 16, 15, 23)
    elif name == "cont_a" or name == "cont_b":
        R(a, 3, 0, 12, 15, 23)
        R(a, 4, 0, 12, 15, 12)
        for x in range(1, 16, 3):
            R(a, 1, x, 14, x, 22)
        R(a, 1, 0, 23, 15, 23)
        if name == "cont_b":
            R(a, 2, 0, 12, 7, 23); R(a, 4, 0, 12, 7, 12)
            R(a, 1, 8, 12, 8, 23)
    elif name == "street":
        # kerb, pavement, a drain; the surface row of a street column is GROUND_ROW
        R(a, 4, 0, 12, 15, 12)
        R(a, 3, 0, 13, 15, 13)
        R(a, 2, 0, 14, 15, 15)
        R(a, 1, 0, 16, 15, 23)
        for x in range(0, 16, 8):
            R(a, 1, x, 13, x, 15)
        a[12, 11] = 3; a[12, 12] = 3
    elif name == "street_lamp":
        R(a, 4, 0, 12, 15, 12); R(a, 3, 0, 13, 15, 13); R(a, 2, 0, 14, 15, 15); R(a, 1, 0, 16, 15, 23)
        R(a, 1, 7, 2, 7, 11)                            # pole
        R(a, 1, 5, 1, 9, 1)                             # arm
        R(a, 7, 4, 2, 5, 2)                             # sodium lamp core
        P(a, 5, [(3, 2), (3, 3), (4, 3), (5, 3), (6, 3), (2, 2)])
        a[11, 6] = 3; a[11, 8] = 3
    elif name in ("quayL", "quayR"):
        # street surface on one side, the harbour on the other: a stone lip, a bollard, the water 3 rows lower (tile row 15)
        for x in range(16):
            street = x < 9 if name == "quayL" else x >= 7
            if street:
                R(a, 4, x, 12, x, 12); R(a, 3, x, 13, x, 13); R(a, 2, x, 14, x, 15); R(a, 1, x, 16, x, 23)
            else:
                R(a, 1, x, 15, x, 23)
                a[15, x] = 2
        ex = 9 if name == "quayL" else 6
        R(a, 3, ex, 13, ex, 18); R(a, 2, ex, 19, ex, 23)
        if name == "quayL":
            R(a, 3, 6, 9, 7, 12); R(a, 4, 6, 9, 6, 9)
        else:
            R(a, 3, 8, 9, 9, 12); R(a, 4, 8, 9, 8, 9)
    elif name in ("water_a", "water_b", "water_d", "water_c"):
        k = {"water_a": 0, "water_b": 1, "water_d": 2, "water_c": 3}[name]
        sl = water_slice(k)
        if sl is None:
            sl = np.ones((9, 16), np.uint8)
        a[15:24] = sl
        if name == "water_c":                       # a wake: a V of pale foam dashes opening to the right, broken by hash
            for r in range(9):
                for x in range(16):
                    d = abs(r - 3.0 - 0.0)
                    if abs((x * 0.45) - d) < 0.7 and hash01(x, r, 95) < 0.8 and x > 1:
                        a[15 + r if r < 9 else 23, x] = 4 if r < 4 else 3
            for x in (1, 6, 12):
                a[15, x] = 4
        a[15, :] = np.where(a[15, :] < 2, 2, a[15, :])
        if name == "water_b":                       # round 3b: the wake's foam folded into the plain tile (no extra tile): broken pale dashes on two rows
            for x in range(16):
                if (x * 5 + 2) % 7 in (0, 1, 2) and hash01(x, 15, 97) < 0.85:
                    a[15, x] = 4
                if (x * 3 + 5) % 9 in (0, 1) and hash01(x, 17, 98) < 0.8:
                    a[17, x] = 3
    elif name == "buoy":
        # a channel buoy riding the water: red-white body shape in dark pens with a lit lamp on a mast, the reflection below
        R(a, 3, 6, 8, 9, 14); R(a, 4, 6, 8, 6, 14); R(a, 1, 9, 9, 9, 14); R(a, 2, 5, 14, 10, 14)
        R(a, 1, 7, 4, 8, 8); P(a, 7, [(7, 3), (8, 3)]); P(a, 5, [(6, 3), (9, 3), (7, 2), (8, 2), (7, 4), (8, 4)])
        sl = water_slice(1)
        if sl is not None:
            a[15:24] = sl
        for y in range(15, 22, 2):
            a[y, 7:9] = 5 if y < 19 else 6
    elif name == "pile":
        # a channel marker pile: a tall post with a lamp, standing in the water
        R(a, 3, 7, 3, 7, 15); R(a, 2, 8, 3, 8, 15); R(a, 1, 9, 3, 9, 15)
        R(a, 1, 6, 1, 10, 2); P(a, 7, [(7, 1), (8, 1)]); P(a, 5, [(6, 0), (9, 0), (5, 1), (10, 1)])
        R(a, 3, 6, 8, 6, 8)
        sl = water_slice(0)
        if sl is not None:
            a[15:24] = sl
        for y in range(16, 23, 2):
            a[y, 7:9] = 5
    elif name in ("ship_bow", "ship_deck", "ship_bridge", "ship_stern"):
        # a moored freighter riding on the harbour: hull plating (rim lit pen 4), deck cargo, a bridge house with lit windows and a mast, a funnel with an amber band
        for y in range(12, 24):
            a[y, :] = 2
        R(a, 4, 0, 12, 15, 12)
        R(a, 1, 0, 13, 15, 13)
        for x in range(0, 16, 4):
            a[14, x] = 3
        if name == "ship_bow":
            a[:, :] = 0
            for x in range(16):
                top = 12 + max(0, (8 - x) // 2 + 2) if x < 10 else 12
                top = 22 - (x * 10) // 15 if x < 15 else 12
                R(a, 2, x, top, x, 23)
                a[top, x] = 4
            R(a, 1, 3, 3, 3, 14); P(a, 3, [(3, 3)]); R(a, 4, 4, 4, 8, 6) if False else None
            R(a, 5, 4, 4, 6, 5)                      # a flag at the stem
        elif name == "ship_deck":
            R(a, 3, 1, 5, 6, 11); R(a, 4, 1, 5, 6, 5); R(a, 1, 1, 8, 6, 8)
            R(a, 2, 8, 6, 14, 11); R(a, 4, 8, 6, 14, 6); R(a, 1, 11, 6, 11, 11)
            R(a, 1, 0, 12, 0, 12)
        elif name == "ship_bridge":
            R(a, 3, 1, 1, 14, 11); R(a, 4, 1, 1, 14, 1); R(a, 1, 14, 2, 14, 11)
            for x in (3, 6, 9, 12):
                R(a, 6, x, 4, x + 1, 6); R(a, 5, x, 7, x + 1, 7)
            R(a, 1, 8, 0, 8, 0)
            R(a, 2, 1, 8, 14, 9)
        else:
            R(a, 3, 3, 1, 10, 11); R(a, 4, 3, 1, 10, 1); R(a, 5, 3, 5, 10, 6); R(a, 1, 10, 2, 10, 11)
            R(a, 2, 12, 8, 14, 11); R(a, 4, 12, 8, 14, 8)
    elif name == "pier_a":
        # a deck on piles over the water: planks, three piles with a lit left edge, tide marks, a lamp on one post
        R(a, 4, 0, 12, 15, 12); R(a, 3, 0, 13, 15, 13); R(a, 2, 0, 14, 15, 14); R(a, 1, 0, 15, 15, 15)
        for x in range(0, 16, 4):
            a[13, x] = 2
        for x0 in (1, 7, 13):
            R(a, 3, x0, 16, x0, 23); R(a, 2, x0 + 1, 16, x0 + 1, 23); R(a, 1, x0 + 2 if x0 < 13 else 15, 16, x0 + 2 if x0 < 13 else 15, 23)
            a[19, x0:x0 + 2] = 4
        R(a, 1, 7, 6, 8, 11); P(a, 7, [(7, 5), (8, 5)]); P(a, 5, [(6, 5), (9, 5), (7, 4), (8, 4)])
        for y in range(20, 24):
            for x in range(16):
                if a[y, x] == 0:
                    a[y, x] = 1 if hash01(x, y, 14) < 0.7 else 2
        for x in range(16):
            if a[16, x] == 0:
                a[16, x] = 1
    elif name in ("boat_a", "boat_b"):
        # a moored barge / tug riding on the water: hull in two tones, a cabin with a lit window, a lamp, a waterline
        sl = water_slice(2 if name == "boat_a" else 0)
        a[15:24] = sl if sl is not None else 1
        if name == "boat_a":
            R(a, 3, 0, 9, 15, 15); R(a, 4, 0, 9, 15, 9); R(a, 1, 0, 14, 15, 15)
            R(a, 2, 2, 10, 13, 13)
            R(a, 2, 3, 2, 12, 8); R(a, 4, 3, 2, 12, 2); R(a, 1, 3, 3, 3, 8)
            R(a, 5, 5, 4, 7, 6); R(a, 6, 5, 4, 7, 4); R(a, 5, 9, 4, 11, 6)
            R(a, 1, 13, 0, 13, 2); P(a, 7, [(13, 0)])
            R(a, 1, 7, 0, 8, 1)
        else:
            for x in range(16):
                top = 9 + (x * 3) // 8
                R(a, 3, x, top, x, 15); a[top, x] = 4
                R(a, 1, x, 15, x, 15)
            R(a, 1, 1, 6, 1, 9); P(a, 3, [(1, 6)])
            R(a, 2, 3, 12, 9, 13)
            P(a, 6, [(5, 11), (6, 11)])
    elif name in ("ruin_a", "ruin_b", "ruin_c"):
        # a burnt top: jagged broken parapet, charred rafters, fire glow behind the wall
        seed = {"ruin_a": 21, "ruin_b": 22, "ruin_c": 23}[name]
        for x in range(16):
            top = 12 + int(hash01(x // 2, seed, 1) * 7)
            if name == "ruin_b" and 5 <= x <= 9:
                top = 8
            R(a, 1, x, top, x, 23)
            a[top, x] = 3
            if hash01(x, seed, 2) < 0.4:
                a[top + 1, x] = 5
        for x in (3, 8, 12):
            if hash01(x, seed, 3) < 0.7:
                R(a, 1, x, 6 + int(hash01(x, seed, 4) * 3), x, 12)
                a[6 + int(hash01(x, seed, 4) * 3), x] = 3
        for y in range(16, 22):
            for x in range(16):
                if a[y, x] == 1 and hash01(x, y, seed) < 0.22:
                    a[y, x] = 5
    elif name == "pad_bed":
        # reinforced roof with a lit kerb: flat on purpose, the pad BOB sits on it
        R(a, 4, 0, 12, 15, 12); R(a, 3, 0, 13, 15, 14); R(a, 1, 0, 15, 15, 15); R(a, 2, 0, 16, 15, 23)
        for x in range(0, 16, 4):
            a[13, x] = 1
        for x in range(2, 16, 4):
            a[18, x] = 3
    elif name == "roof_rail":
        _parapet(a)
        R(a, 3, 0, 8, 15, 8)
        for x in range(0, 16, 5):
            R(a, 3, x, 8, x, 11)
        R(a, 1, 0, 9, 15, 9)
    else:
        raise KeyError(name)
    return a


TOP_NAMES = ["flat", "flat_ac", "flat_vent", "flat_stair", "flat_tank", "flat_ant", "flat_sign", "cornerL", "cornerR", "saw_a", "saw_b",
             "cont_a", "cont_b", "street", "street_lamp", "quayL", "quayR", "water_a", "water_b", "pier_a", "boat_a", "boat_b", "water_d", "buoy", "pile", "ship_bow", "ship_deck", "ship_bridge", "ship_stern", "ruin_a", "ruin_b", "ruin_c",
             "pad_bed", "roof_rail"]


def build_tops():
    return {n: make_top(n) for n in TOP_NAMES}


FILL_NAMES = ["B0", "B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8", "B9", "EL0", "EL1", "ER0", "ER1", "WARE", "CONT", "BURN0", "BURN1", "WATER", "MID", "SHIP"]


def build_fills():
    f = {}
    for i in range(NBODY):
        f["B%d" % i] = body_fill(i)
    f["EL0"] = edge_fill(f["B1"], "L")
    f["EL1"] = edge_fill(f["B3"], "L")
    f["ER0"] = edge_fill(f["B0"], "R")
    f["ER1"] = edge_fill(f["B2"], "R")
    f["WARE"] = ware_fill()
    f["CONT"] = cont_fill()
    f["BURN0"] = burnt_fill(0)
    f["BURN1"] = burnt_fill(7)
    f["WATER"] = water_fill2()
    f["SHIP"] = ship_fill()
    f["MID"] = mid_fill()
    return f
