"""World 3 rock fills from Retro Diffusion structure (round 2).

The RD rock close-ups in raw/rk_env_*.png (rd_plus__environment, palette = the strip's pens 1-4, seeds 7211, 7221) carry the real rock
structure: stacked slabs, strata ledges, cracks, lit left edges.  This module turns a 16-px wide slice of such a source into a fill for
one flank family: tone-shifted for the light (L lit, R shaded, F front), cleaned (no single-pixel noise), altitude baked, snow as whole
clusters (connected lit patches) instead of pepper, and every solid 5x5 window broken by a strata crack or a chip that follows the
local slab edge (not random pebbles).  Deterministic; no network.
"""
import os
import numpy as np
from PIL import Image
from w3lib import RAW, hash01

_PAL = [(0x11, 0x22, 0x33), (0x44, 0x44, 0x55), (0x88, 0x77, 0x66), (0xCC, 0xBB, 0x88)]
SRC = {}


def src(name):
    """-> tone array (128 x 128, values 1-4) of raw/<name>.png"""
    if name not in SRC:
        a = np.array(Image.open(os.path.join(RAW, name + ".png")).convert("RGB"))
        t = np.zeros(a.shape[:2], np.uint8)
        for i, c in enumerate(_PAL):
            t[(a == c).all(axis=2)] = i + 1
        SRC[name] = t
    return SRC[name]


def box(a, r):
    """mean over a (2r+1)^2 window, edge-clamped"""
    p = np.pad(a.astype(float), r, mode="edge")
    out = np.zeros(a.shape)
    for dy in range(2 * r + 1):
        for dx in range(2 * r + 1):
            out += p[dy:dy + a.shape[0], dx:dx + a.shape[1]]
    return out / float((2 * r + 1) ** 2)


def despeckle(t):
    """a pixel that differs from all four neighbours and equals none of them takes the majority (1-px noise out; 1-px lines stay,
    they have a neighbour of their own tone along the line)"""
    t = t.copy()
    h, w = t.shape
    for _ in range(2):
        o = t.copy()
        for y in range(h):
            for x in range(w):
                v = o[y, x]
                nb = [o[y2, x2] for y2, x2 in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)) if 0 <= y2 < h and 0 <= x2 < w]
                if v not in nb:
                    vals, cnt = np.unique(nb, return_counts=True)
                    t[y, x] = vals[np.argmax(cnt)]
    return t


def components(mask):
    """4-connected components of a boolean mask -> label array (0 none) and count"""
    h, w = mask.shape
    lab = np.zeros((h, w), np.int32)
    n = 0
    for y in range(h):
        for x in range(w):
            if mask[y, x] and not lab[y, x]:
                n += 1
                st = [(y, x)]
                lab[y, x] = n
                while st:
                    cy, cx = st.pop()
                    for y2, x2 in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                        if 0 <= y2 < h and 0 <= x2 < w and mask[y2, x2] and not lab[y2, x2]:
                            lab[y2, x2] = n
                            st.append((y2, x2))
    return lab, n


def tone_map(t, fam, H):
    """source tones (H x 16, 1-4) -> fill pens 1-4 for the flank family, altitude baked (higher rows lighter)"""
    m = box(t, 3)
    out = t.astype(float).copy()
    yy = (np.arange(H)[:, None] / float(H)) * np.ones((1, 16))
    if fam == "L":                                   # lit flank: body 3, lit 4, cracks stay dark where the neighbourhood is bright
        lut = np.array([0, 2, 3, 3, 4], float)           # body 3, only the brightest slab faces reach the lit pen 4
        out = lut[t]
        out[(out == 4) & (m < 3.0)] = 3
        crack = (t <= 2) & (m > 2.3)
        out[crack] = t[crack]
        out -= 0.5 * yy                              # darker towards the valley
    elif fam == "R":                                 # shaded flank: 1-3, only the brightest ledges reach 3
        out = out - 1.0
        out[(t == 4) & (m > 2.6)] = 3
        out -= 0.3 * yy
    else:                                            # front
        out = np.array([0, 1, 2, 3, 3], float)[t]        # front: the same slabs one step quieter, pen 4 only in the brightest cores
        out[(t == 4) & (m > 3.1)] = 4
        out -= 0.4 * yy
    return np.clip(np.floor(out + 0.5), 1, 4).astype(np.uint8)


def _crack(p, x, y, ww, hh, seed):
    """a strata ledge through a solid window (x, y, ww x hh): 4-11 px, a step at a random point, lit lip under it"""
    H = p.shape[0]
    q = int(p[y, x])
    dark = max(1, q - 1)
    lite = min(4, q + 1) if q < 4 else 3
    if q == 1:
        dark, lite = 1, 2
    yy = y + 1 + int(hash01(x, y, seed, 71) * max(1, hh - 3))
    ln = min(15 - x + 1, min(ww + 3, 6 + int(hash01(x, y, seed, 72) * 6)))
    x0 = max(0, min(15 - ln + 1, x - 1 + int(hash01(x, y, seed, 73) * 3)))
    at = 1 + int(hash01(x, y, seed, 75) * max(1, ln - 3))
    step = 1 if hash01(x, y, seed, 74) < 0.5 else -1
    for i in range(ln):
        cx = x0 + i
        if cx > 15:
            break
        cy = min(H - 1, yy + (step if i >= at else 0))
        p[cy, cx] = dark if q > 1 else 2
        if cy + 1 < H and (i % 3 != 2) and q > 1:
            p[cy + 1, cx] = lite


def fix_solid(p, seed, win=7):
    """no solid window: 7x7 anywhere (so no 8x8 inside a fill) and 4x8 at the left and right edge (so two neighbouring fills, which are
    arbitrary, never join into a solid 8x8 across their seam)"""
    H = p.shape[0]
    for y in range(0, H - win + 1):
        for x in range(0, 16 - win + 1):
            w = p[y:y + win, x:x + win]
            if w.min() == w.max():
                _crack(p, x, y, win, win, seed)
    for y in range(0, H - 8 + 1):
        for x in (0, 12):
            w = p[y:y + 8, x:x + 4]
            if w.min() == w.max():
                _crack(p, x, y, 4, 8, seed + 5)
    return p


# candidate source slices per family: (source, x0, y0), FOUR per family (round 3; scored by w3pool.py: arches, flat paint, edge density, tone;
# the shortlists are in pool_L/R/F.txt and the picks were looked at as a sheet).  Lit flanks take the bright slabs, shaded flanks the dark
# strata, the front mixes both.  Round 2 used two per family (rk_env_d_1 88/80, d_3 24, a_0 72 ...); the arch-bearing ones are gone.
CANDS = {
    "L": [(('rk_env_d_0', 56, 0), ('rk_env_a_0', 56, 0)), (('rk_env_d_2', 32, 0), ('rk_env_d_2', 56, 0)), (('rk_env_d_3', 24, 0), ('rk_r3a_0', 104, 0)), (('rk_r3a_0', 48, 0), ('rk_env_d_0', 32, 32))],
    "R": [(('rk_env_d_0', 56, 0), ('rk_env_d_3', 24, 16)), (('rk_r3a_2', 64, 0), ('rk_r3a_1', 40, 0)), (('rk_env_d_1', 80, 0), ('rk_r3a_0', 104, 0)), (('rk_env_d_2', 32, 0), ('rk_env_d_0', 32, 32))],
    "F": [(('rk_env_a_0', 56, 0), ('rk_r3a_0', 32, 32)), (('rk_env_d_0', 56, 0), ('rk_r3a_0', 48, 16)), (('rk_env_d_2', 32, 0), ('rk_env_d_2', 56, 0)), (('rk_env_d_3', 16, 16), ('rk_r3a_0', 104, 0))],
}
N_VARIANTS = {"L": 4, "R": 4, "F": 4, "LR": 2, "RL": 2}


def pick(fam, seed):
    c = CANDS[fam]
    return c[int(hash01(seed, 1, 90) * len(c))]


def fill(fam, seed, H=126, crop=None):
    """-> H x 16 pens 1-6 for a flank family ('L', 'R', 'F'; 'LR' and 'RL' are two halves joined along a jagged crease; for those `crop` is
    a pair of crops (first half, second half))"""
    if fam in ("LR", "RL"):
        a, b = ("L", "R") if fam == "LR" else ("R", "L")
        ca, cb = crop if crop else (None, None)
        fa, fb = fill(a, seed + 1, H, crop=ca), fill(b, seed + 2, H, crop=cb)
        out = fa.copy()
        jag = 0.0
        for y in range(H):
            jag += (hash01(y, seed, 3) - 0.5) * 1.6
            jag = max(-3.0, min(3.0, jag))
            cut = int(round(8 + jag))
            out[y, cut:] = fb[y, cut:]
            if 0 < cut < 15:                         # crease: a dark line on the shaded side, a lit lip on the lit side
                if fam == "LR":
                    out[y, cut] = 1
                    out[y, cut - 1] = max(out[y, cut - 1], 4)
                else:
                    out[y, cut - 1] = 1
                    out[y, cut] = max(out[y, cut], 4) if hash01(y, seed, 5) < 0.7 else out[y, cut]
        return out
    crop = crop or pick(fam, seed)
    if isinstance(crop[0], str):                       # one window of H rows (the safe-row rule does not apply: ceiling tiles, H <= 63)
        name, x0, y0 = crop
        s = src(name)
        ys = [(y0 + i) % 128 for i in range(H)]
        t = s[ys][:, x0:x0 + 16]
    else:                                              # round 3: two stacked windows from the SAFE rows (0-95) of two sources, joined at
        (n1, xa, ya), (n2, xb, yb) = crop              # a strata ledge: the canyon floors and root flares of the lower rows (arches) stay out
        h1 = H // 2
        t = np.vstack([src(n1)[ya:ya + h1, xa:xa + 16], src(n2)[yb:yb + H - h1, xb:xb + 16]])
    t = despeckle(t)
    p = tone_map(t, fam, H)
    p = fix_solid(p, seed)
    # snow: whole lit patches (connected clusters of pen 4 / 3 on the lit side), thinning with depth below the summit
    lit = fam in ("L", "F")
    mask = (p == 4) if lit else (p >= 3)
    lab, n = components(mask)
    snow_pen = 6 if lit else 5
    for k in range(1, n + 1):
        ys_, xs_ = np.nonzero(lab == k)
        if len(ys_) < 3 or len(ys_) > 70:
            continue
        y = ys_.mean()
        prob = max(0.0, 0.85 - y / 56.0)
        if y < 52 and hash01(seed, k, 17) < prob:
            p[ys_, xs_] = snow_pen
    return p
