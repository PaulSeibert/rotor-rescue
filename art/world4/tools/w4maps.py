"""World 4 long maps (224 columns = 3584 px each, the plan's battlefield length) for the scrolled proof strips and the seam checks. They are the
MOCK-UP maps: a district plan with every district boundary a 2-4 column strip (a feathered, irregular join, connectors crossing: the street columns and
the quay lip run through it), generated deterministically; real level design comes after approval.

M10 Night Docks (left to right): harbour mouth (water, the lights are off over it) / the quay / docks (containers, cranes, sheds) / a transition strip
(sheds give way to low blocks, the road crosses) / the city (towers, alleys) / the base roof at the right end.
M11 Burning Block: city with gutted blocks (ruins) and low rescue roofs between towers, a harbour edge at the left end.
M12 Last Light: city, the HQ roof (wide, low) near the right end.
"""
import w4lib as L
from w4lib import hash01

FURN = ["flat_vent", "flat_ac", "flat_tank", "flat_stair", "flat_sign", "flat_ant"]


def _town(n, seed, tall=(18, 40), low=(52, 78), ruin_p=0.0, rescue_p=0.0, prev0=None):
    """n columns of towers separated by alleys: -> segments, exact width n"""
    segs, left, k, prev_row = [], n, 0, prev0
    while left > 0:
        r = hash01(k, seed, 1)
        w = 3 + int(hash01(k, seed, 2) * 4)                 # 3-6 columns
        if left - w < 2:
            w = left
        if w < 2:
            segs.append(("mid", left, 60))
            break
        row = tall[0] + int(hash01(k, seed, 3) * (tall[1] - tall[0]))
        if hash01(k, seed, 9) < 0.25:
            row = low[0] + int(hash01(k, seed, 10) * 14)
        if prev_row is not None and abs(row - prev_row) < 5:
            row = prev_row + 6 if prev_row + 6 <= 74 else prev_row - 6
        prev_row = row
        kind = "ruin" if hash01(k, seed, 11) < ruin_p else "tower"
        furn = {}
        if kind == "tower" and w >= 4 and hash01(k, seed, 12) < 0.55:
            furn[1 + int(hash01(k, seed, 13) * (w - 2))] = FURN[int(hash01(k, seed, 14) * len(FURN))]
        if kind == "tower" and hash01(k, seed, 15) < rescue_p and w >= 3:
            row = 84
            furn = {0: "cornerL", 1: "roof_rail", w - 1: "cornerR"} if w == 3 else {}
        segs.append((kind, w, row, furn))
        left -= w
        k += 1
        if left > 0:
            aw = 1 + int(hash01(k, seed, 16) * 2)
            aw = min(aw, left)
            segs.append(("mid", aw, 54 + int(hash01(k, seed, 17) * 18)))
            left -= aw
    return segs


def _count(segs):
    return sum((len(s[1]) if s[0] == "sea" else s[1]) for s in segs)


def _fit(segs, total):
    n = _count(segs)
    if n < total:
        segs = segs + [("mid", total - n, 62)]
    assert _count(segs) == total, (_count(segs), total)
    return segs


# the M10 water crossing (map columns 0-27 = 448 px, x 0-447 of 3584: 12.5 percent of the map): open water with its own pace. One character a column:
# a b = plain surface, c = wake, d = lit-tower reflection, u = buoy with a lamp, p = marker pile, BB = a moored barge (2 columns), P = pier deck on piles.
CROSSING = "abdcSssHTbaucdbPPPPPbdcaBBbpudbab"


def map_m10():
    s = [("sea", CROSSING), ("quayL", 1)]
    # docks
    s += [("cont", 3, 2), ("street", 1), ("cont", 2, 3), ("street", 2), ("shed", 6, 78), ("street", 1), ("cont", 4, 2), ("street", 1),
          ("shed", 5, 72), ("street", 2), ("cont", 3, 3), ("street", 1), ("shed", 4, 76), ("street", 1)]
    # the transition strip (4 columns): a low brick block, a shed end and a mid block interleave, the street runs on through
    s += [("shed", 2, 74), ("tower", 2, 66, {}), ("street", 1), ("tower", 3, 58, {})]
    s += _town(224 - _count(s) - 13, 10, prev0=58)
    # the base: a wide roof with the pad bed
    s += [("mid", 1, 60), ("tower", 12, 70, {i: "pad_bed" for i in range(1, 9)})]
    return _fit(s, 224)


def map_m11():
    s = [("water", 6), ("quayL", 1), ("street", 2), ("shed", 3, 74), ("street", 1)]
    s += _town(190, 11, ruin_p=0.22, rescue_p=0.18)
    s += [("mid", 1, 60), ("tower", 8, 62, {i: "pad_bed" for i in range(1, 6)})]
    return _fit(s, 224)


def map_m12():
    s = _town(120, 12)
    s += [("mid", 1, 64), ("tower", 14, 78, {i: "pad_bed" for i in range(1, 12)}), ("mid", 1, 60)]
    s += _town(224 - _count(s), 13)
    return _fit(s, 224)


MAPS = {"m10": map_m10, "m11": map_m11, "m12": map_m12}
