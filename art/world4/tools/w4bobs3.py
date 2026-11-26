"""World 4 BOB art (PF1 pens 1-7 = outline, olive, stone, cream, red, yellow, blue; 1-px 0x111 outline; light from the top left).

    penthouse(state)            48 x 30   the rooftop barracks: closed / open / shot / burn
    sl_base()                   18 x 30   searchlight tower base (steel lattice and a lamp platform)
    sl_head(frame)              16 x 14   head: 0 aims up-left, 1 up, 2 up-right, 3 tell (red lens), 4 dead (dark, smoke)
    crane()                     56 x 84   dock gantry crane (the AA nest stands on its counterweight deck)
    fire(stage)                 24 x 30   fire on a roof or in a window, stages 1-4 (the timed rescue's bar), one flicker phase (the mirror is the other)
    smoke_col()                 24 x 48   rising smoke column, outlined union of puffs
    flare()                     16 x 16   the flare that pops over a lit chopper (starburst, trail)
    pool(lock)                  40 x 8    the beam's footprint on a roof or the street (blue-noise stipple, cream), lock = red rim
    gunship(frame)              80 x 40   the finale boss body: 0 idle, 1 tell (nose gun and rocket pods lit), 2 core open (belly hatch glowing), 3 hit
    gunship_rotor(frame)        96 x 8    its rotor, 2 frames
    beacon(frame)               10 x 18   roof rescue beacon: a signal lamp on a post (2 frames), replaces world 3's cairn flag
"""
import math
import numpy as np
import w4lib as L
import w4bobs as BO
import w4bobs2 as B2
from w4bobs import K, O, S, W, R, Y, B, blank, rect, line, outline, mirror
from w4bobs2 import blob, put, _flame
hash01 = L.hash01


# ------------------------------------------------------------------------------------------------ the rooftop barracks
def _penthouse_base(open_):
    a = blank(48, 30)
    # parapet of sandbags along the roof edge (the barracks rule: the lamp is blue closed, red open)
    for x in range(1, 47):
        a[5, x] = W if (x // 3) % 2 == 0 else S
        a[6, x] = S if (x // 3) % 2 == 0 else O
    # roof slab, lit top edge, shaded underside
    rect(a, 0, 7, 47, 7, W)
    rect(a, 0, 8, 47, 9, S)
    rect(a, 0, 10, 47, 10, O)
    # walls: stone, the right third in shade
    rect(a, 2, 11, 45, 29, S)
    rect(a, 31, 11, 45, 29, O)
    rect(a, 2, 11, 2, 29, W)                                     # lit left edge
    for y in range(13, 29, 5):                                   # shuttered ribs / panel joints
        for x in range(3, 45):
            if (x * 3 + y) % 7 == 0:
                a[y, x] = O if x < 31 else K
    # two windows, blue lit
    for wx in (7, 36):
        rect(a, wx, 15, wx + 5, 20, K)
        rect(a, wx + 1, 16, wx + 4, 19, B)
        a[16, wx + 1] = W
        rect(a, wx - 1, 21, wx + 6, 21, O)
    # door in the middle
    rect(a, 20, 14, 27, 29, K)
    if open_:
        rect(a, 21, 15, 26, 29, Y)
        rect(a, 22, 15, 25, 15, W)
        rect(a, 21, 22, 26, 29, Y)
        put(a, [(23, 23), (24, 23), (23, 24), (24, 24)], K)    # a figure in the door
        rect(a, 23, 22, 24, 22, K)
    else:
        rect(a, 21, 15, 26, 29, O)
        rect(a, 23, 15, 24, 29, K)
        put(a, [(21, 21), (26, 21)], S)
    # lamp over the door
    rect(a, 22, 11, 25, 13, K)
    rect(a, 23, 12, 24, 12, R if open_ else B)
    a[11, 23] = W
    # rooftop: an antenna and a vent
    rect(a, 38, 1, 38, 4, K)
    put(a, [(37, 3), (39, 3)], K)
    rect(a, 10, 3, 14, 4, O); rect(a, 10, 3, 14, 3, S)
    return a


def penthouse(state="closed"):
    if state in ("closed", "open"):
        a = _penthouse_base(state == "open")
        return outline(a)
    a = _penthouse_base(True)
    if state == "shot":
        # sandbags torn off, two holes in the slab, a blown window, strafing pocks, smoke
        a[5:7, 8:15] = 0
        put(a, [(7, 6), (15, 6), (9, 7), (14, 7)], K)
        for (cx, cy, rx, ry, sd) in ((20, 8, 3.4, 1.8, 3), (35, 9, 2.8, 1.6, 5)):
            blob(a, cx, cy, rx, ry, K, sd, 0.45)
        rect(a, 7, 15, 12, 20, K)
        put(a, [(9, 17), (10, 18)], Y)
        a[15, 11] = W
        for (px, py) in ((6, 24), (11, 26), (16, 23), (33, 24), (39, 26), (43, 22), (30, 17)):
            a[py:py + 2, px:px + 2] = K
            if a[py - 1, px] != 0:
                a[py - 1, px] = W
        blob(a, 38, 18, 3.5, 2.5, K, 11, 0.55)
        put(a, [(11, 24), (11, 25), (12, 26), (12, 27)], K)
        for (cx, cy, r) in ((19, 3, 2.3), (34, 3, 2.0)):
            blob(a, cx, cy, r, r * 0.85, S, int(cx), 0.15)
        put(a, [(18, 2), (19, 2), (18, 3), (33, 2), (34, 2)], W)
        return outline(a)
    # burn: roof slab broken, flames from the roof and the windows, soot
    for x in range(2, 46):
        cut = int(hash01(x // 2, 17, 3) * 3)
        a[7:7 + cut, x] = 0
    for wx in (7, 36):
        rect(a, wx, 15, wx + 5, 20, R)
        rect(a, wx + 1, 16, wx + 4, 19, Y)
        a[17, wx + 2] = W
        rect(a, wx, 12, wx + 1, 14, K)
    for (cx, cy, rx, ry, sd) in ((13, 25, 3.5, 2.5, 21), (31, 21, 3.0, 2.2, 22), (41, 26, 3.5, 2.0, 23)):
        blob(a, cx, cy, rx, ry, K, sd, 0.5)
    for i, (fx, fy, fh, fw) in enumerate([(10, 9, 13, 8), (22, 8, 15, 9), (33, 9, 12, 8), (42, 8, 9, 6)]):
        _flame(a, fx, fy, fh, fw, i + 1, None)
    for (fx, fy, fh, fw) in [(16, 9, 6, 4), (28, 8, 7, 4)]:
        _flame(a, fx, fy, fh, fw, 2, None)
    return outline(a)


# ------------------------------------------------------------------------------------------------ searchlight tower
def sl_base():
    a = blank(18, 30)
    # platform
    rect(a, 2, 0, 15, 1, S)
    rect(a, 2, 0, 15, 0, W)
    rect(a, 3, 2, 14, 2, O)
    # two splayed legs with zigzag braces
    for y in range(3, 30):
        t = (y - 3) / 26.0
        lx = int(round(5 - 3 * t))
        rx = int(round(12 + 3 * t))
        a[y, lx] = S
        a[y, lx + 1] = O
        a[y, rx - 1] = O
        a[y, rx] = S
    for k, y in enumerate(range(5, 29, 6)):
        t0 = (y - 3) / 26.0
        t1 = (y + 6 - 3) / 26.0
        l0, r0 = int(round(6 - 3 * t0)), int(round(11 + 3 * t0))
        l1, r1 = int(round(6 - 3 * t1)), int(round(11 + 3 * t1))
        if k % 2 == 0:
            line(a, l0, y, r1, min(29, y + 6), O, 1)
        else:
            line(a, r0, y, l1, min(29, y + 6), O, 1)
        rect(a, l0, y, r0, y, S)
    rect(a, 0, 28, 17, 29, S)
    rect(a, 0, 28, 17, 28, W)
    a[29, 0:18] = O
    return outline(a)


def sl_head(frame):
    """16 x 14. frame 0 aims up-left (-35 deg), 1 up, 2 up-right (+35), 3 tell (lens red, housing rim lit yellow), 4 dead (lens black, a wisp of smoke)"""
    a = blank(16, 14)
    ang = {0: -35, 1: 0, 2: 35, 3: 0, 4: 0}[frame]
    cx, cy = 8.0, 8.0
    t = math.radians(ang)
    ax, ay = math.sin(t), -math.cos(t)
    px, py = -ay, ax
    for y in range(14):
        for x in range(16):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            u = dx * ax + dy * ay
            v = dx * px + dy * py
            if -3.6 <= u <= 5.0 and abs(v) <= 3.7:
                p = S
                if v < -1.4:
                    p = W
                elif v > 1.4:
                    p = O
                if u > 3.7:
                    p = {3: R, 4: K}.get(frame, Y)
                    if frame in (0, 1, 2) and abs(v) < 2.2:
                        p = W
                a[y, x] = p
    rect(a, 6, 11, 9, 13, O)
    rect(a, 6, 11, 9, 11, S)
    if frame == 3:
        for (x, y) in ((1, 1), (14, 1), (0, 6), (15, 6), (8, 0)):
            if 0 <= x < 16 and 0 <= y < 14 and a[y, x] == 0:
                a[y, x] = Y
    if frame == 4:
        blob(a, 10, 2, 2.0, 1.8, S, 3, 0.2)
        put(a, [(9, 1)], W)
    return outline(a)


# ------------------------------------------------------------------------------------------------ dock crane
def crane():
    a = blank(56, 84)
    # portal base: two legs and a cross beam (vehicles pass under)
    for y in range(58, 84):
        t = (y - 58) / 25.0
        lx = int(round(22 - 7 * t)); rx = int(round(33 + 7 * t))
        for (x0, x1) in ((lx, lx + 2), (rx - 2, rx)):
            rect(a, x0, y, x1, y, S)
        a[y, lx] = W
        a[y, lx + 2] = O
        a[y, rx - 2] = S
        a[y, rx] = O
    rect(a, 11, 82, 20, 83, O); rect(a, 36, 82, 45, 83, O)               # wheel bogies
    rect(a, 14, 66, 41, 68, S); rect(a, 14, 66, 41, 66, W); rect(a, 14, 68, 41, 68, O)
    # tower: lattice shaft
    for y in range(20, 58):
        rect(a, 22, y, 24, y, S); rect(a, 31, y, 33, y, O)
        a[y, 22] = W
    for k in range(20, 56, 6):
        line(a, 24, k, 31, k + 6, O, 1)
        line(a, 31, k, 24, k + 6, S, 1)
        rect(a, 22, k, 33, k, S)
    # cab with a lit window, on the left of the shaft
    rect(a, 10, 26, 24, 40, S)
    rect(a, 10, 26, 24, 26, W)
    rect(a, 18, 28, 23, 33, K); rect(a, 19, 29, 22, 32, Y); a[29, 19] = W
    rect(a, 10, 39, 24, 40, O)
    rect(a, 11, 34, 17, 38, O)
    # boom: a horizontal truss over the water, left, with a hanging stay
    rect(a, 0, 14, 36, 16, S)
    rect(a, 0, 14, 36, 14, W)
    for x in range(0, 36, 4):
        line(a, x, 16, x + 4, 14, O, 1)
    rect(a, 0, 17, 36, 17, O)
    # counterweight deck on the right with the platform for the AA nest
    rect(a, 34, 14, 55, 18, S); rect(a, 34, 14, 55, 14, W); rect(a, 34, 18, 55, 18, O)
    rect(a, 38, 19, 54, 30, O); rect(a, 38, 19, 54, 19, S)
    for y in range(21, 30, 3):
        rect(a, 38, y, 54, y, K)
    # mast and stays
    rect(a, 27, 0, 28, 14, S); a[0, 27] = W
    line(a, 27, 2, 1, 14, O, 1)
    line(a, 28, 2, 54, 14, O, 1)
    put(a, [(27, 0), (28, 0)], R)                                         # warning lamp
    a[1, 27] = Y
    # boom end lamp and hook line
    rect(a, 0, 17, 1, 17, Y)
    rect(a, 2, 18, 2, 33, K)
    rect(a, 0, 34, 4, 37, O); rect(a, 0, 34, 4, 34, S)
    return outline(a)


# ------------------------------------------------------------------------------------------------ fire and smoke
def fire(stage):
    a = blank(24, 30)
    cfg = {1: [(8, 29, 8, 7), (15, 29, 6, 6)],
           2: [(6, 29, 12, 8), (13, 29, 15, 9), (19, 29, 9, 7)],
           3: [(5, 29, 15, 9), (12, 29, 21, 11), (19, 29, 14, 9), (9, 29, 9, 6)],
           4: [(4, 29, 18, 10), (11, 29, 28, 13), (19, 29, 20, 10), (7, 29, 12, 7), (16, 29, 12, 7)]}[stage]
    for i, (fx, fy, fh, fw) in enumerate(cfg):
        _flame(a, fx, fy, fh, fw, i + 1 + stage, None)
    if stage >= 3:                                                         # sparks
        put(a, [(2, 6), (21, 3), (23, 10)] if stage == 3 else [(1, 3), (22, 1), (23, 8), (3, 10)], Y)
    return outline(a)


def smoke_col(drift=1):
    """rising smoke: a plume of nine puffs that grows and drifts to the right, black body (dark smoke at night), stone lit rim top-left,
    body black, stone lit rim, outlined as one union; 24 x 48"""
    a = blank(24, 48)
    puffs = []
    for k in range(9):
        t = k / 8.0
        cx = 6.0 + 9.0 * t * drift + 1.6 * math.sin(k * 1.7)
        cy = 43.0 - 40.0 * t
        r = 3.2 + 3.4 * t
        puffs.append((cx, cy, r))
    U = np.zeros(a.shape, bool)
    for y in range(48):
        for x in range(24):
            for k, (cx, cy, r) in enumerate(puffs):
                d = ((x + 0.5 - cx) / r) ** 2 + ((y + 0.5 - cy) / (r * 0.8)) ** 2
                if d <= 1.0 - 0.28 * hash01(x, y, 70 + k):
                    U[y, x] = True
    for y in range(48):
        for x in range(24):
            if U[y, x]:
                ul = not (x > 0 and y > 0 and U[y - 1, x - 1] and U[y - 1, x] and U[y, x - 1])
                lr = not (x < 23 and y < 47 and U[y + 1, x + 1] and U[y + 1, x] and U[y, x + 1])
                a[y, x] = S if ul else (O if (lr and (x + y) % 2 == 0) else K)
    # a few lit flecks inside the lobes
    for k, (cx, cy, r) in enumerate(puffs[3:], 3):
        px, py = int(cx - r * 0.35), int(cy - r * 0.35)
        if 0 <= px < 24 and 0 <= py < 48 and U[py, px]:
            a[py, px] = S
    return outline(a)


def flare():
    a = blank(16, 16)
    for ang in range(0, 360, 45):
        t = math.radians(ang)
        ln = 7 if ang % 90 == 0 else 5
        for k in range(1, ln + 1):
            x = int(round(7.5 + math.cos(t) * k)); y = int(round(7.5 + math.sin(t) * k))
            if 0 <= x < 16 and 0 <= y < 16:
                a[y, x] = Y if k > 3 else W
    rect(a, 6, 6, 9, 9, W)
    rect(a, 7, 7, 8, 8, W)
    put(a, [(5, 7), (10, 8), (7, 5), (8, 10)], Y)
    return outline(a)


def pool(lock=False):
    """the footprint of a beam on a roof or the street: a flat ellipse stippled with blue noise (dense in the middle, thin at the rim);
    lock = a red rim pixel ring (the tell: it has you)"""
    a = blank(40, 8)
    for y in range(8):
        for x in range(40):
            d = ((x + 0.5 - 20) / 19.5) ** 2 + ((y + 0.5 - 4) / 3.8) ** 2
            if d <= 1.0:
                keep = 1.0 - d ** 0.8
                if L.bn(x, y) < keep * 1.05:
                    a[y, x] = W if d < 0.35 else S
    if lock:
        for x in range(1, 39):
            for y in (0, 7):
                if a[y, x] == 0 and ((x + y) % 3 == 0):
                    a[y, x] = R
        put(a, [(0, 3), (0, 4), (39, 3), (39, 4)], R)
    return a


# ------------------------------------------------------------------------------------------------ the gunship (M12 boss)
def _gunship_body():
    """80 x 40, nose to the right (faces right like the chopper), tail boom to the left; olive hull lit top-left"""
    a = blank(80, 40)
    # hull: a fat armoured ellipse
    for y in range(8, 34):
        for x in range(20, 76):
            d = ((x - 46.0) / 28.0) ** 2 + ((y - 21.0) / 12.0) ** 2
            if d <= 1.0:
                p = O
                if ((x - 36.0) + (y - 14.0)) < 0 and d > 0.30:
                    p = S                                   # lit upper left
                if y > 27:
                    p = K if d > 0.72 else O
                a[y, x] = p
    # canopy: ONE simple tinted glass wedge at the nose, a lit glint, one frame bar (simplified from round 1's hatching)
    for y in range(11, 24):
        for x in range(58, 77):
            if y >= 11 + (x - 58) * 0.30 and (x - 58) + (23 - y) * 0.8 <= 18:
                a[y, x] = B
    rect(a, 60, 12, 64, 13, W)
    put(a, [(66, 14), (65, 15)], W)
    line(a, 68, 12, 68, 22, K, 1)
    # tail boom with a dark stripe, fin and the tail rotor blur
    rect(a, 3, 17, 25, 21, O)
    rect(a, 3, 17, 25, 17, S)
    rect(a, 3, 21, 25, 21, K)
    for k in range(10):
        rect(a, 2 + k // 2, 8 + k, 5 + k // 2, 8 + k, S)
    rect(a, 3, 8, 5, 18, O)
    rect(a, 2, 8, 2, 17, S)
    for y in range(3, 19):
        a[y, 0] = S if y % 2 else O
    # stub wings under the hull with three rocket pods on each side (red tips)
    rect(a, 28, 30, 62, 32, S)
    rect(a, 28, 30, 62, 30, W)
    rect(a, 28, 32, 62, 32, K)
    for px in (30, 40, 50):
        rect(a, px, 33, px + 6, 37, S)
        rect(a, px, 33, px + 6, 33, W)
        rect(a, px, 37, px + 6, 37, K)
        put(a, [(px + 6, 34), (px + 6, 35), (px + 6, 36)], R)
    # chin cannon: a long barrel and a muzzle
    rect(a, 62, 31, 78, 33, K)
    rect(a, 62, 30, 72, 30, S)
    rect(a, 76, 31, 79, 33, S)
    # twin nacelles on the shoulders and the mast
    rect(a, 28, 5, 36, 10, O); rect(a, 28, 5, 36, 5, S); rect(a, 25, 6, 27, 9, K)
    rect(a, 48, 5, 56, 10, O); rect(a, 48, 5, 56, 5, S)
    put(a, [(57, 6), (57, 7), (57, 8)], K)
    rect(a, 41, 1, 44, 4, O)
    # armour plates and rivets
    for x in range(26, 70, 9):
        rect(a, x, 25, x + 6, 27, K)
        a[25, x] = S
    put(a, [(30, 14), (34, 13), (38, 13), (42, 13), (46, 14), (50, 14)], W)
    # belly hatch (the weak point), closed
    rect(a, 36, 28, 52, 29, S)
    a[14, 4] = R
    return a


def gunship(frame):
    """80 x 40. 0 idle, 1 tell (nose gun and rocket tips lit), 2 core open (belly hatch open, glowing red-yellow: the weak point), 3 hit (blasted hull, flames, a drooping tail)"""
    a = _gunship_body()
    if frame == 1:
        rect(a, 76, 31, 79, 33, Y)
        a[31, 79] = W
        for px in (30, 40, 50):
            put(a, [(px + 6, 34), (px + 6, 35), (px + 6, 36), (px + 7, 35)], Y)
            a[35, px + 6] = W
        rect(a, 62, 29, 72, 29, Y)
    elif frame == 2:
        rect(a, 36, 28, 52, 29, K)
        rect(a, 37, 29, 51, 31, R)
        rect(a, 40, 29, 48, 30, Y)
        rect(a, 42, 29, 46, 29, W)
        put(a, [(36, 32), (52, 32), (35, 31), (53, 31)], K)
    elif frame == 3:
        rect(a, 36, 28, 52, 29, K)
        rect(a, 37, 29, 51, 31, R)
        rect(a, 40, 29, 48, 30, Y)
        for (cx, cy, rx, ry, sd) in ((32, 18, 4.0, 3.0, 3), (56, 22, 3.6, 2.8, 5)):
            blob(a, cx, cy, rx, ry, K, sd, 0.5)
        for i, (fx, fy, fh, fw) in enumerate([(30, 17, 11, 7), (46, 10, 10, 7), (58, 18, 8, 6)]):
            _flame(a, fx, fy, fh, fw, i + 2, None)
        a[17:22, 3:11] = 0
        put(a, [(11, 17), (11, 18), (12, 19)], K)
        blob(a, 7, 14, 3.4, 3.0, S, 8, 0.2)
        put(a, [(6, 13), (7, 12), (5, 14)], W)
    return outline(a)


def gunship_rotor(frame):
    """96 x 8 main rotor edge-on with the blades' droop: frame 0 level blur, frame 1 tilted. Drawn over the mast (hub at x 42-53)."""
    a = blank(96, 8)
    for x in range(1, 95):
        d = abs(x - 48) / 47.0
        droop = int(round(d * d * 2.4))
        tilt = int(round((x - 48) * (0.04 if frame else 0.0)))
        y = 2 + droop + tilt
        for yy in (y, y + 1):
            if 0 <= yy < 8:
                a[yy, x] = S if yy == y else O
        if 0 <= y - 1 < 8 and (x + frame) % 3 == 0:
            a[y - 1, x] = W
    rect(a, 43, 0, 52, 5, O)
    rect(a, 43, 0, 52, 0, S)
    rect(a, 45, 1, 50, 1, W)
    return outline(a)


# ------------------------------------------------------------------------------------------------ rescue beacon on a roof
def beacon(frame=0):
    a = blank(10, 18)
    rect(a, 4, 6, 5, 17, S)                                  # post
    rect(a, 4, 6, 4, 17, W)
    rect(a, 2, 15, 7, 17, O); rect(a, 2, 15, 7, 15, S)
    rect(a, 3, 1, 6, 5, K)                                   # lamp housing
    lamp = (R, Y)[frame % 2]
    rect(a, 4, 2, 5, 4, lamp)
    a[2, 4] = W
    if frame % 2:
        put(a, [(1, 3), (8, 3), (2, 0), (7, 0)], Y)
    return outline(a)
