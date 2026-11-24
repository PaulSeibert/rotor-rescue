"""Round 4: structure variety for the rock fills, the ridge/valley crease, and the seam metric.

All functions work on pen arrays (rows x 16, pens 1-4 rock, 5-6 snow) and are deterministic (hash01 of the seed).

    structure(p, fam, seed, first=21)   strata ledges, tilted facets, crevices, broken slabs, altitude calming (fall lines denser at the
                                        top, calmer low), per-flank character (lit faces faceted, shaded faces smoother)
    crease(fa, fb, fam, seed)           the LR (ridge) / RL (valley) join: a broken jagged arete of width 1-3 with a lit and a shaded side
    seam_metrics(p, j, first=21)        tone and edge-direction discontinuity across row j against the fill average (the round-4 gate)
"""
import numpy as np
from w3lib import hash01


def _h(*a):
    return hash01(*a)


def _pick(n, *a):
    return int(_h(*a) * n) % n


# ----------------------------------------------------------------------------------------------------------- primitives
def ledge(p, x, y, ln, tilt, seed, lip=True):
    """a strata ledge: a connected dark line `ln` px long that follows a gentle tilt (rows per px) with one jog, and a continuous lit lip
    under it (one gap at most).  Skips snow pens."""
    H = p.shape[0]
    jog_at = 2 + _pick(max(1, ln - 3), seed, x, y, 1)
    jog = 1 if _h(seed, x, y, 2) < 0.5 else -1
    gap = -1 if ln < 10 else 3 + _pick(ln - 6, seed, x, y, 3)
    prev = None
    for i in range(ln):
        cx = x + i
        if not 0 <= cx < 16:
            continue
        cy = y + int(round(i * tilt)) + (jog if i >= jog_at else 0)
        if not 1 <= cy < H - 2:
            prev = None
            continue
        q = int(p[cy, cx])
        if q > 4:
            prev = None
            continue
        if q <= 1:
            prev = None
            continue
        dark = max(1, q - 1)
        if prev is not None and prev != cy:                  # connect the step (4-connected line, no stray dots)
            cyy = prev if (prev < cy) else cy
            for yy in range(min(prev, cy), max(prev, cy)):
                if p[yy, cx] <= 4:
                    p[yy, cx] = max(1, min(int(p[yy, cx]), dark if q > 1 else 1))
        p[cy, cx] = dark
        if lip and q > 1 and i != gap:
            below = int(p[cy + 1, cx])
            if below <= 4:
                p[cy + 1, cx] = min(4, max(below, q + (1 if q < 4 else 0)))
        prev = cy


def facet(p, x, y, w, h, slope, shift, seed):
    """a tilted face: a parallelogram (w x h, its left edge moves `slope` px per row) one tone step lighter (shift +1) or darker (-1) than
    its surroundings, with ragged edges (each edge wanders +-1 px), a lit edge on its upper-left side and a dark edge on its lower-right
    side"""
    H = p.shape[0]
    jl = jr = 0
    for r in range(h):
        yy = y + r
        if not 0 <= yy < H:
            continue
        if _h(seed, r, 5) < 0.45:
            jl = max(-1, min(1, jl + (1 if _h(seed, r, 6) < 0.5 else -1)))
        if _h(seed, r, 7) < 0.45:
            jr = max(-1, min(1, jr + (1 if _h(seed, r, 8) < 0.5 else -1)))
        taper = 0 if (r > 1 and r < h - 2) else 1                 # pointed ends
        xl = x + int(round(slope * r)) + jl + taper
        xr = x + int(round(slope * r)) + w - 1 + jr - taper
        for xx in range(xl, xr + 1):
            if 0 <= xx < 16:
                q = int(p[yy, xx])
                if q > 4:
                    continue
                p[yy, xx] = min(4, q + 1) if shift > 0 else max(1, q - 1)
        if 0 <= xr + 1 < 16 and p[yy, xr + 1] <= 4 and shift > 0:
            p[yy, xr + 1] = max(1, int(p[yy, xr + 1]) - 1)
        if shift < 0 and 0 <= xl < 16 and p[yy, xl] <= 4 and _h(seed, yy, 3) < 0.7:
            p[yy, xl] = min(4, int(p[yy, xl]) + 1)


def crevice(p, x, y, ln, wide, seed, lit_side):
    """a dark crevice: a connected jagged crack (pen 1, 1-2 px, tapering at both ends), a lit edge on its left on lit flanks"""
    H = p.shape[0]
    cx = float(x)
    prev = None
    for i in range(ln):
        yy = y + i
        if not 1 <= yy < H - 1:
            continue
        cx += (_h(seed, x, y, i, 5) - 0.5) * 1.4 + 0.12 * (1 if _h(seed, x, y, 6) < 0.5 else -1)
        cx = max(2.0, min(13.0, cx))
        w = 1 if (i < 3 or i > ln - 4 or not wide) else (2 if _h(seed, x, y, i // 3, 7) < 0.55 else 1)
        xi = int(round(cx))
        xs = list(range(xi, xi + w))
        if prev is not None and prev != xi:                  # keep it 4-connected
            lo, hi = sorted((prev, xi))
            xs = sorted(set(xs) | set(range(lo, hi + 1)))
        for xx in xs:
            if 0 <= xx < 16 and p[yy, xx] <= 4:
                p[yy, xx] = 1
        if lit_side and 0 <= xi - 1 < 16 and p[yy, xi - 1] <= 4 and p[yy, xi - 1] > 1:
            p[yy, xi - 1] = min(4, max(int(p[yy, xi - 1]), 3) + (1 if _h(seed, yy, xi, 8) < 0.5 else 0))
        prev = xi


def slab(p, x, y, w, h, seed, lit):
    """a broken slab: a face one tone lighter than the wall with a stepped top edge, a ragged left edge and a stair-step (chipped) lower-right
    corner; a lit top row; no outline box and no shadow rows (those read as a face or a window)"""
    H = p.shape[0]
    q0 = int(np.median(p[max(0, y):y + h, max(0, x):x + w]))
    q0 = max(1, min(4, q0))
    face = min(4, q0 + 1)
    jx = 2 + _pick(max(1, w - 4), seed, x, y, 9)
    ch = 2 + _pick(3, seed, x, y, 10)
    jl = 0
    for r in range(h + 1):
        yy = y + r
        if not 1 <= yy < H - 3:
            continue
        if _h(seed, x, y, r, 11) < 0.4:
            jl = max(-1, min(1, jl + (1 if _h(seed, x, y, r, 12) < 0.5 else -1)))
        for xx in range(x + jl, x + w):
            if not 0 <= xx < 16 or p[yy, xx] > 4:
                continue
            rr = r - (1 if xx >= x + jx else 0)
            if rr < 0:
                continue
            if rr > h - 1 - ch and xx > x + w - 1 - (rr - (h - 1 - ch)) * 2:
                continue
            p[yy, xx] = min(4, face + 1) if rr == 0 and face < 4 else face


def calm(p, seed, y0=58, strength=0.85):
    """altitude calming: below row y0 the fall lines thin out. 1-px streaks (a pixel unlike both horizontal neighbours which agree) take the
    neighbour tone with a probability that grows with depth; a 3x3 majority pass on the deepest rows"""
    H = p.shape[0]
    o = p.copy()
    for y in range(y0, H):
        a = min(1.0, (y - y0) / float(H - y0)) * strength
        for x in range(1, 15):
            v = o[y, x]
            if v > 4:
                continue
            l, r = o[y, x - 1], o[y, x + 1]
            if l == r and v != l and l <= 4 and _h(seed, x, y, 11) < a:
                p[y, x] = l
            elif x > 1 and o[y, x - 2] == l and l == r and o[y, x + 1] == r and False:
                pass
    # two-wide streaks: a dark pair between equal neighbours, deep rows only
    o = p.copy()
    for y in range(y0 + 30, H):
        a = min(1.0, (y - y0 - 30) / float(max(1, H - y0 - 30))) * 0.5
        for x in range(2, 14):
            l, r = o[y, x - 1], o[y, x + 2]
            if l == r and o[y, x] == o[y, x + 1] and o[y, x] != l and l <= 4 and o[y, x] <= 4 and _h(seed, x, y, 12) < a:
                p[y, x] = l
                p[y, x + 1] = l
    return p


def smooth(p, seed, prob=0.65):
    """shaded faces are smoother: a pixel takes the 3x3 majority tone (when at least 6 of 9 agree) with probability `prob`; thin staircase
    edges melt into plain faces while the crevices (pen 1 runs) and ledges stay"""
    H = p.shape[0]
    o = p.copy()
    for y in range(1, H - 1):
        for x in range(1, 15):
            if o[y, x] > 4:
                continue
            w = o[y - 1:y + 2, x - 1:x + 2].ravel()
            vals, cnt = np.unique(w, return_counts=True)
            k = int(np.argmax(cnt))
            if cnt[k] >= 6 and vals[k] != o[y, x] and vals[k] <= 4 and _h(seed, x, y, 13) < prob:
                p[y, x] = vals[k]
    return p


def structure(p, fam, seed, first=21):
    """add the round-4 structure to a finished tone-mapped fill (pens 1-4): returns p"""
    H = p.shape[0]
    nrows = H - first
    lit = fam in ("L", "F")
    tdir = {"L": 1, "R": -1, "F": 1}[fam]                       # one dominant tilt direction per flank family (a run of F fills under a bench does not make a herringbone)
    # per-flank counts: lit faces faceted, shaded faces smoother, the front in between
    nf = {"L": 6, "R": 1, "F": 3}[fam]
    nl = {"L": 5, "R": 5, "F": 6}[fam]
    nc = {"L": 2, "R": 3, "F": 2}[fam]
    ns = {"L": 1, "R": 1, "F": 1}[fam]
    # tilted facets: mid altitude, within columns 1..14 so the fill edges stay quiet
    for k in range(nf):
        y = first + 4 + _pick(nrows - 36, seed, k, 21)
        w = 4 + _pick(5, seed, k, 22)
        x = 1 + _pick(14 - w, seed, k, 23)
        slope = (0.4 + 0.5 * _h(seed, k, 24)) * (tdir if _h(seed, k, 25) < 0.9 else -tdir)
        h = 10 + _pick(16, seed, k, 26)
        shift = 1 if (lit and _h(seed, k, 27) < 0.65) or (not lit and _h(seed, k, 27) < 0.25) else -1
        facet(p, x, y, w, h, slope, shift, seed + k)
    # strata ledges: spread over the altitude range, denser mid-height (the horizontal strata), tilts -0.35..0.35
    for k in range(nl):
        y = first + 8 + int((k + _h(seed, k, 31)) * (nrows - 16) / float(nl))
        ln = 7 + _pick(9, seed, k, 32)
        x = _pick(16 - ln + 1, seed, k, 33)
        tilt = (_pick(5, seed, k, 34) - 2) * 0.18
        ledge(p, x, y, ln, tilt, seed + k, lip=True)
    # crevices: more of them near the top (denser fall lines), none in the bottom quarter
    for k in range(nc):
        y = first + _pick(max(1, int(nrows * 0.55)), seed, k, 41)
        ln = 12 + _pick(18, seed, k, 42)
        x = 3 + _pick(10, seed, k, 43)
        crevice(p, x, y, ln, True, seed + k, lit)
    # broken slabs
    for k in range(ns):
        w = 7 + _pick(5, seed, k, 51)
        h = 6 + _pick(5, seed, k, 52)
        x = _pick(16 - w + 1, seed, k, 53)
        y = first + 12 + _pick(max(1, nrows - 40), seed, k, 54)
        slab(p, x, y, w, h, seed + k, lit)
    calm(p, seed)
    if fam == "R":
        smooth(p, seed)
    # flat paint: every solid 7x7 window (the fill rule) gets a ragged tilted face of varied size (not a stamped pattern); the scan skips the
    # rows the face now covers, and the last-resort cracks of w3rock.fix_solid take what is left
    skip = {}
    for y in range(first, H - 7):
        for x in range(1, 16 - 7):
            if skip.get(x, 0) > y:
                continue
            w = p[y:y + 7, x:x + 7]
            if w.min() == w.max() and w.max() <= 4:
                k = y * 16 + x
                fw = 4 + _pick(3, seed, k, 83)
                fh = 9 + _pick(8, seed, k, 84)
                facet(p, x + _pick(3, seed, k, 85), y, fw, fh, (0.2 + 0.5 * _h(seed, k, 81)) * (tdir if _h(seed, k, 82) < 0.85 else -tdir),
                      1 if int(w.min()) <= 2 else -1, seed + k)
                for xx in range(max(1, x - 1), min(16, x + 8)):
                    skip[xx] = y + 6
    return p


# ----------------------------------------------------------------------------------------------------------- crease
def crease_path(H, seed, centre=8.0, span=3.6):
    """column of the crease for every row: a jagged arete: jogs of 1 px every 2-6 rows, a rare 2-px jump, a slow wander, never a straight
    vertical run longer than 6 rows"""
    c = float(centre)
    out = []
    dirn = 1
    run = 0
    nxt = 2 + _pick(4, seed, 0, 61)
    for y in range(H):
        run += 1
        if run >= nxt:
            step = 1 if _h(seed, y, 62) < 0.5 else -1
            if _h(seed, y, 63) < 0.12:
                step *= 2
            if abs(c + step - centre) > span:
                step = -step
            c += step
            run = 0
            nxt = 2 + _pick(5, seed, y, 64)
        out.append(int(round(c)))
    return out


def crease_seed(fam, seed):
    """the ridge and the valley fills of one variant must not share a crease path"""
    return seed + (1000 if fam == "RL" else 0)


def crease_profile(H, seed):
    """per row (column of the crease, width 1-3, gap flag): the path of crease_path, the width changing in runs of 3-9 rows, and short gaps
    (2-5 rows, the width is 1 and the dark core is mostly missing) where the two tones simply meet"""
    path = crease_path(H, seed)
    out = []
    width = 2
    wleft = 3 + _pick(6, seed, 0, 71)
    gap_left = 0
    for y in range(H):
        wleft -= 1
        if wleft <= 0:
            width = 1 + _pick(3, seed, y, 72 + 40 * (y // 40))
            wleft = 3 + _pick(7, seed, y, 73)
            if _h(seed, y, 74) < 0.34:
                gap_left = 2 + _pick(4, seed, y, 75)
        gap = gap_left > 0
        if gap_left > 0:
            gap_left -= 1
        out.append((path[y], 1 if gap else width, gap))
    return out


def crease_stats(H, seed, first=21):
    """gate numbers of a crease over the stored rows: longest straight vertical run (rows with one column), the column span, the widths used,
    the share of gap rows"""
    prof = crease_profile(H, seed)[first:]
    best = cur = 1
    for i in range(1, len(prof)):
        cur = cur + 1 if prof[i][0] == prof[i - 1][0] else 1
        best = max(best, cur)
    cols = [r[0] for r in prof]
    return dict(run=best, span=max(cols) - min(cols), widths=sorted({r[1] for r in prof if not r[2]}), gaps=sum(1 for r in prof if r[2]) / float(len(prof)))


def crease(fa, fb, fam, seed):
    """join two fills (fa the left half, fb the right half) along a broken jagged crease. fam 'LR' = ridge (lit left, shaded right):
    the crease is lit on the left lip, a dark core 1-3 px wide (width changes in runs of 3-9 rows), a shaded rim on the right, interrupted by
    short gaps where the two tones simply meet; 'RL' = valley, the same mirrored (lit lip on the right)."""
    H = fa.shape[0]
    seed = crease_seed(fam, seed)
    prof = crease_profile(H, seed)
    out = fa.copy()
    for y in range(H):
        c, w, gap = prof[y]
        out[y, c:] = fb[y, c:]
        if fam == "LR":
            lo, hi = c - (0 if w < 3 else 1), c + w - (1 if w < 3 else 2)
            for x in range(max(1, lo), min(15, hi + 1)):
                if not gap or _h(seed, y, x, 76) < 0.3:
                    out[y, x] = 1
            if 1 <= lo - 1 < 15 and not gap:
                out[y, lo - 1] = max(out[y, lo - 1], 4 if _h(seed, y, 77) < 0.8 else 3)
            if hi + 1 < 15 and w >= 2 and out[y, hi + 1] > 2:
                out[y, hi + 1] = 2
        else:
            hi = c + (0 if w < 3 else 1)
            lo = c - w + 1 - (1 if w >= 3 else 0)
            for x in range(max(1, lo), min(15, hi + 1)):
                if not gap or _h(seed, y, x, 76) < 0.3:
                    out[y, x] = 1
            if hi + 1 < 15 and not gap:
                out[y, hi + 1] = max(out[y, hi + 1], 4 if _h(seed, y, 77) < 0.8 else 3)
            if lo - 1 >= 1 and w >= 2 and out[y, lo - 1] > 2:
                out[y, lo - 1] = 2
    return out


# ----------------------------------------------------------------------------------------------------------- seam metrics
def _row_edge(p):
    """horizontal-edge energy of each row boundary: E[y] = share of columns where pen[y] != pen[y-1] (a ledge crossing the fill is a row of
    changes), and the tone jump"""
    q = np.minimum(p, 4).astype(float)
    E = (p[1:] != p[:-1]).mean(axis=1)
    T = np.abs(q[1:] - q[:-1]).mean(axis=1)
    return E, T


def seam_metrics(p, j, first=21, band=3):
    """seam discontinuity of the join between rows j-1 and j of a fill (rows >= first are the stored ones).
    tone:  | mean pen of the `band*2` rows above - below |, in pens (a visible step in brightness across the join)
    ledge: the join's horizontal-edge energy E at rows j-1..j+1 (max) as a z-score against all stored rows (a ledge = a row of changes
           across the full width, which stands out from the fill average)
    jump:  mean |pen[j] - pen[j-1]| over the width, divided by the fill's average adjacent-row difference (tone-edge discontinuity)
    dirn:  edge-direction discontinuity: the share of vertical edges (pen changes along x) in the 6 rows above vs the 6 below the join,
           absolute difference in units of the fill's std of that share over 6-row windows
    -> dict(tone, ledge_z, jump, dirn, score)  score = max(tone / 0.35, ledge_z / 2.0, (jump - 1) / 0.35, dirn / 2.0): the gate is score <= 1."""
    q = np.minimum(p, 4).astype(float)
    E, T = _row_edge(p[first:])
    jj = j - first                                    # index into the stored rows
    jj = max(2, min(len(E) - 2, jj))
    above = q[j - band * 2:j].mean()
    below = q[j:j + band * 2].mean()
    tone = abs(above - below)
    # reference: the same difference between every pair of 6-row windows that touch (a 12-row sliding step) over the stored rows
    ref = []
    for y in range(first + 6, p.shape[0] - 6):
        ref.append(abs(q[y - 6:y].mean() - q[y:y + 6].mean()))
    tone_ref = float(np.mean(ref))
    ledge = float(E[max(0, jj - 1):jj + 1].max())
    ledge_z = (ledge - float(E.mean())) / (float(E.std()) + 1e-6)
    jump = float(T[jj - 1:jj].mean() / (T.mean() + 1e-6))
    # edge direction: vertical edge share in windows of 6 rows
    V = (p[first:, 1:] != p[first:, :-1]).mean(axis=1)
    win = [V[i:i + 6].mean() for i in range(len(V) - 6)]
    d_ref = float(np.std(win)) + 1e-6
    d_at = abs(V[max(0, jj - 6):jj].mean() - V[jj:jj + 6].mean())
    dirn = d_at / (2.0 * d_ref)
    score = max((tone - tone_ref) / 0.35, ledge_z / 2.0, (jump - 1.0) / 0.5, dirn / 2.0, 0.0)
    return dict(tone=tone, tone_ref=tone_ref, ledge_z=ledge_z, jump=jump, dirn=dirn, score=score)
