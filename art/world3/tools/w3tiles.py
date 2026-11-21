"""World 3 terrain tile bank (pen arrays, 0 = transparent, 1-4 rock, 5-7 snow), the rock fills and the ceiling-strip tiles.

A top-edge tile is 16 px wide; its left joint is surface row `lrow`, its right joint `rrow` (rows inside the tile, y down).
d > 0 rises to the right (a left flank: faces the light, lit); d < 0 falls to the right (a right flank: shade).
Shading is baked, there are NO mirrored tiles (the light would flip).
A rock fill is 16 x 126 (the strip's rows, altitude baked: lighter and snow-streaked high, darker low), drawn from just below a top tile.
"""
import math
import numpy as np
from w3lib import STRIP_H, CEIL_H, hash01, bn
L_CEIL_H = CEIL_H

SLOPES = [-44, -28, -16, -9, -4, 0, 4, 9, 16, 28, 44]


def _noise2(x, y, seed, blk=2):
    return hash01(x // blk, y // blk, seed)


def smooth_noise(H, seed, sx=4, sy=8):
    """bilinear lattice noise, wraps in x (16 = 4 cells of 4): big soft clusters, no per-pixel speckle -> [0,1)"""
    nx, ny = 16 // sx, H // sy + 2
    lat = np.array([[hash01(seed, i, j, 41) for i in range(nx)] for j in range(ny)])
    out = np.zeros((H, 16))
    for y in range(H):
        fy = y / float(sy); j = int(fy); ty = fy - j; ty = ty * ty * (3 - 2 * ty)
        for x in range(16):
            fx = x / float(sx); i = int(fx); tx = fx - i; tx = tx * tx * (3 - 2 * tx)
            a = lat[j][i % nx] * (1 - tx) + lat[j][(i + 1) % nx] * tx
            b = lat[j + 1][i % nx] * (1 - tx) + lat[j + 1][(i + 1) % nx] * tx
            out[y, x] = a * (1 - ty) + b * ty
    return out


# ---------------------------------------------------------------------------------------------------- rock fills
def rock_fill(fam, seed, H=STRIP_H):
    """fam: L (lit flank), R (shade flank), F (front/flat), LR (ridge: lit to shade), RL (valley: shade to lit). -> H x 16 pens 1-6"""
    t = np.zeros((H, 16), float)
    yy = np.arange(H)[:, None] / float(H)
    baseL = 3.6 - 1.0 * yy
    baseR = 2.55 - 0.85 * yy
    baseF = 3.0 - 1.0 * yy
    if fam == "L":
        t[:] = baseL
    elif fam == "R":
        t[:] = baseR
    elif fam == "F":
        t[:] = baseF
    else:
        a, b = (baseL, baseR) if fam == "LR" else (baseR, baseL)
        jag = 0.0
        for y in range(H):
            jag += (hash01(y, seed, 3) - 0.5) * 2.2
            jag = max(-3.5, min(3.5, jag))
            cut = 8 + jag + 3.5 * math.sin(y / 9.0 + seed)
            for x in range(16):
                t[y, x] = (a if x < cut else b)[y, 0]
    lean = {"L": -1, "R": 1, "F": 0, "LR": 0, "RL": 0}[fam]
    nstreak = 5 if fam in ("L", "R") else 3
    for s in range(nstreak):
        x0 = hash01(seed, s, 1) * 16
        y0 = hash01(seed, s, 2) * H
        ln = 14 + hash01(seed, s, 3) * (22 if fam == 'F' else 34)
        if fam in ("LR", "RL"):
            lean_s = -1 if x0 < 8 else 1
        elif fam == "F":
            lean_s = -1 if hash01(seed, 99, 8) < 0.5 else 1
        else:
            lean_s = lean
        dx = lean_s * ((0.45 if fam == 'F' else 0.35) + 0.6 * hash01(seed, s, 4)) if lean_s else (hash01(seed, s, 4) - 0.5) * 0.3
        for i in range(int(ln)):
            xi = x0 + dx * i
            yi = int(y0 + i)
            if yi >= H:
                break
            xc = int(round(xi)) % 16
            t[yi, xc] += 0.95
            t[yi, (xc + 1) % 16] -= 0.8
            if hash01(seed, s, i, 9) < 0.35:
                t[yi, (xc - 1) % 16] += 0.45
    for c in range(int(5 + 3 * hash01(seed, 77))):      # short strata cracks
        x0 = int(hash01(seed, c, 11) * 14); y0 = int(hash01(seed, c, 12) * H); ln = 3 + int(hash01(seed, c, 13) * 4)
        for i in range(ln):
            t[min(H - 1, y0 + (1 if i > ln // 2 else 0)), (x0 + i) % 16] -= 0.75
    t += (smooth_noise(H, seed, 4, 8) - 0.5) * 1.5
    t += (smooth_noise(H, seed + 1, 2, 4) - 0.5) * 0.6
    pens = np.clip(np.floor(t + 0.5), 1, 4).astype(np.uint8)
    for y in range(0, H - 5, 2):                       # no solid area: a 5x5 window of one pen gets a pebble cluster of the next pen
        for x in range(0, 12):
            w = pens[y:y + 5, x:x + 5]
            if w.min() == w.max():
                q = w[0, 0]
                n = q + 1 if q < 3 else q - 1
                cx, cy = x + 1 + int(hash01(x, y, seed, 61) * 2), y + 1 + int(hash01(x, y, seed, 62) * 2)
                pens[cy:cy + 2, cx:cx + 3] = n
    # snow high up: lit streak pixels become snow (6 lit side, 5 shade side), thinning with depth below the summit
    for y in range(0, 44):
        p = max(0.0, 0.46 - y / 90.0)
        for x in range(16):
            if t[y, x] > (3.0 if fam in ("L", "F", "RL") else 2.2) and hash01(x, y, seed, 5) < p:
                pens[y, x] = 6 if fam in ("L", "F", "RL") else 5
    return pens


# ---------------------------------------------------------------------------------------------------- pines
def pine(h, lean=0):
    """a small dark pine as (rows, w) pen array 0/1/2, tip at row 0; trunk 2 px"""
    w = 2 * (h // 3) + 3
    a = np.zeros((h, w), np.uint8)
    cx = w // 2
    for y in range(h - 2):
        half = int(1 + (y * (w // 2 - 1)) / max(1, h - 3))
        if y % 3 == 2:
            half = max(1, half - 1)
        for x in range(cx - half, cx + half + 1):
            a[y, x] = 2 if x > cx else 1
        a[y, cx - half] = 2 if y % 2 == 0 else 1
    a[0, cx] = 2
    a[h - 2:, cx:cx + 2] = 1
    return a


# ---------------------------------------------------------------------------------------------------- top tiles
def profile(d, var, flatbump=False, amp=None):
    """integer surface rows s[0..15] for the tile; the left joint row is s0, the right joint row is s0 - d"""
    ad = abs(d)
    amp = amp if amp is not None else (0.9 if ad <= 4 else 1.5 if ad <= 16 else 2.2)
    ph1, ph2 = hash01(var, d, 1) * 6.28, hash01(var, d, 2) * 6.28
    s = []
    for x in range(16):
        v = -d * (x + 0.5) / 16.0
        env = math.sin(math.pi * (x + 0.5) / 16.0)
        v += amp * env * (0.6 * math.sin(x * 0.9 + ph1) + 0.4 * math.sin(x * 2.1 + ph2))
        if ad >= 16:
            v += env * 1.6 * (hash01(x, var, d, 17) - 0.5) * 2 + env * 0.45 * ad * 0.1 * math.sin(x * 1.3 + ph2)
        if flatbump and d == 0:
            v += -2.4 * math.exp(-((x - 4 - 7 * hash01(var, 5)) ** 2) / 5.0)
        s.append(v)
    return [max(v, 1 - (2.0 if d == 0 else 0)) if False else v for v in s]


def make_top(d, var, snow=False, pines=0, bench=False, spike=False, notch=False):
    """-> dict(arr, lrow, rrow, name). arr rows = |d| + 14 (+ pines), row 0 = tile top."""
    ad = abs(d)
    extra = 0
    pn = []
    if pines:
        ph = [14, 20, 17][:pines]
        extra = max(ph)
        pn = [pine(h) for h in ph]
    if spike:
        TH = 52
    elif notch:
        TH = 36
    else:
        TH = ad + 15 + extra
    top_margin = 3 + extra
    base = profile(d, var, flatbump=(var == 2 and d == 0 and not bench))
    if spike:
        # a narrow pointed crag: apex near x 6-9, flanks 55 degrees, its own jag
        ap = 6 + int(hash01(var, 31) * 3)
        base = []
        for x in range(16):
            dist = abs(x + 0.5 - ap)
            base.append(40 - (24 - dist * 3.6) + 1.6 * math.sin(x * 1.7 + var) - 3)
            base[-1] = max(base[-1], 2)
        d = 0
        s0 = 0
    elif notch:
        base = []
        c = 7 + 2 * (var % 2)
        for x in range(16):
            base.append(2 + 20 - 20 * math.exp(-((x + 0.5 - c) ** 2) / 14.0) + 1.2 * math.sin(x * 1.3 + var))
        s0 = 0
    s0 = (2 + ad) if d > 0 else 2
    if not spike and not notch:
        surf = [max(1 + extra, int(round(s0 + v)) + (top_margin - 2)) for v in base]
        lrow = s0 + (top_margin - 2)
        rrow = lrow - d
    else:
        surf = [int(round(v)) for v in base]
        lrow = surf[0]; rrow = surf[-1]
    fam = "L" if d > 0 else "R" if d < 0 else "F"
    if spike:
        fam = "F"
    body = rock_fill(fam, 100 + var * 7 + (d + 50) * 3 + (1 if snow else 0), H=TH + 60)[56:56 + TH]
    arr = np.zeros((TH, 16), np.uint8)
    for x in range(16):
        sx = max(0, min(TH - 1, surf[x]))
        for y in range(sx, TH):
            arr[y, x] = body[y, x]
        k_thick = 3 + int(3 * hash01(x, var, d, 4)) + (1 if d == 0 else 0)
        for k in range(0, 3):                                   # crest light, by flank
            y = sx + k
            if y >= TH:
                break
            if d > 0:
                arr[y, x] = 4 if k < 2 else max(arr[y, x], 3)
            elif d < 0:
                arr[y, x] = 2 if (k == 0 or hash01(x, y, var) < 0.5) else arr[y, x]
                if k == 0 and hash01(x, var, 8) < 0.3:
                    arr[y, x] = 1
            else:
                arr[y, x] = 4 if (k == 0 and hash01(x, var, 6) < 0.6) else max(arr[y, x], 3 if k else 3)
        if snow:
            kt = k_thick + (2 if (spike and sx < 20) else 0)
            for k in range(kt):
                y = sx + k
                if y >= TH:
                    break
                if d > 0 or (d == 0 and spike):
                    arr[y, x] = 7 if k < 2 else 6
                elif d < 0:
                    arr[y, x] = 6 if k < 1 else 5
                else:
                    arr[y, x] = 7 if k < 1 else 6
            if sx + kt < TH:
                arr[sx + kt - 1, x] = 5 if hash01(x, var, 14) < 0.8 else arr[sx + kt - 1, x]
            if hash01(x, var, d, 21) < 0.25 and sx + kt + 1 < TH:        # drifts / gullies
                arr[sx + kt, x] = 5
    if bench:                                                    # cut-stone bench: straight lit lip, block joints (pad bed)
        for x in range(16):
            sx = top_margin
            arr[:sx + 1, x] = 0
            arr[sx, x] = 4
            arr[sx + 1, x] = 3 if (x % 8) else 4
            for y in range(sx + 2, min(TH, sx + 9)):
                arr[y, x] = 2 if (y - sx) % 4 == 0 or x % 8 == 0 else 3
            arr[sx + 8:sx + 9, x] = 1
        lrow = rrow = top_margin
    # pines stand on the surface, base row = surface, centred, left-lit
    for i, p in enumerate(pn):
        cx = 2 + i * 5 + (1 if i == 1 else 0)
        sx = surf[min(15, cx)]
        for yy in range(p.shape[0]):
            for xx in range(p.shape[1]):
                if p[yy, xx]:
                    X, Y = cx + xx - p.shape[1] // 2, sx - p.shape[0] + yy + 1
                    if 0 <= X < 16 and 0 <= Y < TH:
                        arr[Y, X] = int(p[yy, xx])
    name = ("snow-" if snow else "rock-") + ("spike" if spike else "notch" if notch else "bench" if bench else
                                             "flat" if d == 0 else ("up%d" if d > 0 else "dn%d") % ad)
    if pines:
        name += "-pines%d" % pines
    return dict(arr=arr, lrow=lrow, rrow=rrow, d=d, name=name, var=var, snow=snow, h=TH)


def build_bank():
    bank = []
    for var in range(3):
        bank.append(make_top(0, var))
    for d in (-4, 4, -9, 9):
        for var in range(2):
            bank.append(make_top(d, var))
    for d in (-16, 16, -28, 28, -44, 44):
        bank.append(make_top(d, 0))
    for var in range(2):
        bank.append(make_top(0, var, snow=True))
    for d in (-4, 4, -9, 9, -16, 16, -28, 28):
        bank.append(make_top(d, 0, snow=True))
    bank.append(make_top(0, 0, spike=True))
    bank.append(make_top(0, 1, spike=True, snow=True))
    bank.append(make_top(0, 0, notch=True))
    bank.append(make_top(0, 0, bench=True))
    bank.append(make_top(0, 1, bench=True, snow=True))
    bank.append(make_top(0, 0, pines=3))
    bank.append(make_top(4, 0, pines=2))
    bank.append(make_top(-4, 0, pines=2))
    return bank


def build_fills():
    fills = []
    for fam, n in (("L", 2), ("R", 2), ("F", 2), ("LR", 1), ("RL", 1)):
        for v in range(n):
            fills.append((fam, v, rock_fill(fam, 500 + 13 * v + len(fam) * 31)))
    return fills


# ---------------------------------------------------------------------------------------------------- ceiling strip tiles
CEIL_CLASSES = {0: (9, 33), 1: (11, 25), 2: (16, 24), 3: (21, 26)}   # class -> (cloud top row, cloud base row): thick, medium, thin, wisp
ROCK_EXTRA = {0: 0, 1: 4, 2: 7}                            # rock hanging below the cloud base at a joint (rows)


def make_ceil(cl, cr, rl, rr, var=0):
    """41 x 16 tile of the ceiling strip. Cumulus lobes lit top-left (pens 7 lit, 6 body, 5 shade, 4-3 belly, the belly dissolves by
    blue noise) and, where rl/rr > 0, a rock overhang under the cloud (pens 4 lit flank .. 1 deep, irregular crags) so a tunnel roof is
    a rock ridge poking out of the deck.  Rows 0-2 and 38-40 stay empty (the seams)."""
    a = np.zeros((L_CEIL_H, 16), np.uint8)
    topy, bot, rbot = [], [], []
    for x in range(16):
        u = (x + 0.5) / 16.0
        tt = CEIL_CLASSES[cl][0] * (1 - u) + CEIL_CLASSES[cr][0] * u
        env = math.sin(math.pi * u)
        lobe = (2.0 + 5.0 * hash01(var, 1)) * env ** 0.55 * (0.55 + 0.45 * abs(math.sin(x * (0.3 + 0.35 * hash01(var, 6)) + var))) + 1.0 * env * math.sin(x * 1.7 + var)
        topy.append(int(round(max(3, tt - lobe))))
        bb = CEIL_CLASSES[cl][1] * (1 - u) + CEIL_CLASSES[cr][1] * u
        bb += env * (4.6 * math.sin(x * 0.45 + 1.3 + var * 1.9) + 1.6 * math.sin(x * 1.3 + var * 3))
        bot.append(int(round(min(34, bb))))
        ex = ROCK_EXTRA[rl] * (1 - u) + ROCK_EXTRA[rr] * u
        crag = 3.2 * abs(math.sin(x * 0.36 + var * 2.0 + 0.7)) + 1.8 * abs(math.sin(x * 0.9 + var))
        crag += 2.0 if (x + var * 3) % 6 in (1, 2) else 0.0
        rbot.append(int(round(min(37, bot[-1] + ex + crag - 1.5))) if ex > 0.5 else 0)
    for x in range(16):
        t0, b0 = topy[x], bot[x]
        lit = x > 0 and topy[x - 1] >= topy[x]
        has_rock = rbot[x] > 0
        for y in range(t0, b0 + 1):
            k, kb = y - t0, b0 - y
            if k < 1:
                p = 7
            elif k < 3:
                p = 7 if (lit and hash01(x, y, var) < 0.75) else 6
            elif k < 6:
                p = 6 if hash01(x, y, var, 2) < (0.65 if lit else 0.35) else 5
            else:
                p = 5 if kb > 6 else 4 if kb > 3 else 3
                if hash01(x, y, var, 3) < 0.2:
                    p = max(3, p - 1)
            if kb < 5 and not has_rock:
                if bn(x + 16 * var, y) > 0.22 + 0.17 * kb:
                    continue
                p = max(3, p - (1 if kb < 3 else 0))
            a[y, x] = p
        if has_rock:
            dl = rbot[x] - (rbot[x - 1] if x > 0 and rbot[x - 1] else rbot[x])
            for y in range(max(t0 + 6, b0 - 3), rbot[x] + 1):
                kb = rbot[x] - y
                k = y - (b0 - 3)
                p = 3 if k < 2 else 2
                if k < 1:
                    p = 4 if hash01(x, var, 4) < 0.7 else 3
                if kb < 4:
                    if dl > 0:
                        p = 4 if kb < 2 else 3                 # left flank of a crag: lit
                    elif dl < 0:
                        p = 1 if kb < 3 else 2                 # right flank: shade
                    else:
                        p = 2 if kb else 1
                elif hash01(x, y, var, 7) < 0.22:
                    p = max(1, p - 1)
                a[y, x] = p
    return a


def build_ceil_bank():
    bank = []
    for cl, cr, var in ((0, 0, 0), (0, 0, 1), (0, 0, 2), (1, 1, 0), (1, 1, 1), (2, 2, 0), (2, 2, 1), (3, 3, 0), (0, 1, 0), (1, 0, 0), (1, 2, 0),
                        (2, 1, 0), (2, 3, 0), (3, 2, 0)):
        bank.append(dict(name="cloud-%d%d" % (cl, cr) + ("bc"[var - 1] if var else ""), cl=cl, cr=cr, rl=0, rr=0,
                         arr=make_ceil(cl, cr, 0, 0, var=cl * 4 + cr + 7 * var)))
    for rl, rr, var in ((0, 1, 0), (1, 2, 0), (2, 1, 0), (1, 1, 0), (1, 1, 1), (2, 2, 0), (2, 2, 1), (1, 0, 0)):
        nm = "rock-%d%d" % (rl, rr) + ("b" if var else "")
        bank.append(dict(name=nm, cl=1, cr=1, rl=rl, rr=rr, arr=make_ceil(1, 1, rl, rr, var=20 + rl * 3 + rr + var * 5)))
    return bank
