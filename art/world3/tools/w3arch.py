"""Round 3: the arch / semicircle detector and the rhythm (arcade) detector for rock fills and composed terrain strips.

An ARCH is a tone region (a connected run of dark pens 1-2, or of light pens 3-4) whose top edge is one rounded hump: a single apex, both sides
falling away in a convex curve to at least MINH rows below the apex, the span MINW..MAXW px wide, with legs (the region continues below
the shoulders).  One arch in a long wall is rock; the same arch every 16 px is an arcade.  So there are two gates:

    arch_count(pens)                 arches in a fill or a strip (any region of pens 0 = empty)
    arcade(pens, x0, x1, y0, y1)     max over lags 16 / 32 / 48 of the normalised column-set similarity minus the baseline at the odd
                                     lags: a high value means the same shapes repeat at a 16 px rhythm
"""
import numpy as np


def _labels(mask):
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


MINW, MAXW, MINH = 6, 18, 4


def _hump(top, lo, hi):
    """top: dict x -> first row of the region in that column (lo..hi inclusive, every column present). Returns True for a single rounded hump"""
    xs = list(range(lo, hi + 1))
    t = np.array([top[x] for x in xs], float)
    a = int(np.argmin(t))
    # the apex may be a plateau: take the middle of the plateau
    pl = [i for i in range(len(t)) if t[i] <= t[a] + 0.5]
    ai = pl[len(pl) // 2]
    # monotone (with 1 px of slack) falling away on both sides
    for side in (-1, 1):
        run = t[ai]
        i = ai
        while 0 <= i + side < len(t):
            i += side
            if t[i] < run - 2.0:                        # rises again by more than a pixel: a second hump, not an arch
                return False
            run = max(run, t[i])
    left_drop = t[0] - t[ai]
    right_drop = t[-1] - t[ai]
    if left_drop < MINH or right_drop < MINH:
        return False
    # convex: the profile is steeper near the ends than near the apex (a dome, not a wedge): compare the mean slope of the outer third
    # with the inner third on each side
    n = len(t)
    for lo_i, hi_i in ((0, ai), (ai, n - 1)):
        seg = t[lo_i:hi_i + 1]
        if len(seg) < 3:
            continue
        if lo_i == 0:
            seg = seg[::-1]
        k = max(1, len(seg) // 3)
        inner = seg[k] - seg[0]
        outer = seg[-1] - seg[-1 - k]
        if outer + 1.5 < inner:
            return False
    return True


def _smooth_mask(p, dark):
    """tone regions on a 3x3-smoothed tone map (1-px jaggies and 1-px cracks do not break a region)"""
    q = np.where(p > 0, np.minimum(p, 4), 0).astype(float)
    pad = np.pad(q, 1, mode="edge")
    m = sum(pad[dy:dy + p.shape[0], dx:dx + p.shape[1]] for dy in range(3) for dx in range(3)) / 9.0
    if dark:
        return (m > 0) & (m < 2.0)
    return m >= 2.9


def arches(p, dark=True, region=None):
    """list of (x, y, w, h) arch boxes in pen array p (0 = empty). dark: regions of dark tone, else lit tone"""
    mask = _smooth_mask(p, bool(dark))
    lab, n = _labels(mask)
    out = []
    for k in range(1, n + 1):
        ys, xs = np.nonzero(lab == k)
        if len(ys) < 14:
            continue
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
        w, h = x1 - x0 + 1, y1 - y0 + 1
        if w < MINW or w > MAXW or h < MINH + 2:
            continue
        top = {}
        for x in range(x0, x1 + 1):
            col = ys[xs == x]
            if len(col) == 0:
                top = None
                break
            top[x] = int(col.min())
        if top is None:
            continue
        if _hump(top, x0, x1):
            out.append((int(x0), int(y0), int(w), int(h)))
    return out


def arch_count(p):
    return len(arches(p, True)) + len(arches(p, False))


def arcade(p, x0, x1, y0, y1, cols=16):
    """periodicity of the block p[y0:y1, x0:x1] at the column pitch: for lags L = 16, 32, 48 the fraction of equal pens between the block and
    itself shifted by L, minus the same for the odd lags 8, 24, 40 (a baseline of unrelated shapes); returns the worst excess, 0..1"""
    b = p[y0:y1, x0:x1].astype(int)
    h, w = b.shape

    def sim(L):
        if w - L < 16:
            return None
        return float((b[:, :w - L] == b[:, L:]).mean())
    base = [s for s in (sim(8), sim(24), sim(40)) if s is not None]
    per = [sim(L) for L in (cols, 2 * cols, 3 * cols)]
    per = [s for s in per if s is not None]
    if not base or not per:
        return 0.0
    return max(per) - float(np.mean(base))
