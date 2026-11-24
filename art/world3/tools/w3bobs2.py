"""World 3 BOB art, round 2 (hand-placed point lists and ragged shapes on the round-1 bases; seven PF1 pens only, 1-px 0x111 outline):

    lodge_shot()            52 x 32  frame 1: roof torn open in three places, chimney broken, strafing pocks, one window blown, scorch, smoke
    lodge_burn(phase)       52 x 32  frames 2, 3: roof gone to charred rafters, flames in the walls and above them (two flicker phases)
    enemy_heli(...)         36 x 22  facing RIGHT is the drawn facing (lit top-left); LEFT is its mirror (the lit rim flips, Paul 2026-11-24)
    enemy_heli_hit(rotor)   36 x 22  shot / hit frame: cracked canopy, drooping rotor, smoking engine, flame at the tail, smoke plume
    portal2()               46 x 40  tunnel portal with depth: voussoir ring, stepped reveal, receding rib rings, lit floor, lamp deep inside
    cairn_flag(frame)       10 x 18  frames 0, 1: the cloth flies flat / ripples
    winch_*                 the real world 2 rope art (art/world3/ref/winch_rope.txt, winch_hook.txt, man_climb.txt, from branch w2-art-cd)
"""
import os
import math
import numpy as np
import w3lib as L
import w3bobs as BO
from w3bobs import K, O, S, W, R, Y, B, blank, rect, line, outline, mirror
hash01 = L.hash01


def blob(a, cx, cy, rx, ry, pen, seed, rag=0.35):
    h, w = a.shape
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            if 0 <= y < h and 0 <= x < w:
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 1.0 - rag * hash01(x, y, seed):
                    a[y, x] = pen


def put(a, pts, pen):
    for (x, y) in pts:
        if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]:
            a[y, x] = pen


def raw_lodge(open_=True):
    """the round-1 lodge without its outline pass (we outline once at the end, after the damage)"""
    a = BO.lodge(open_)
    return a


def strip_outline(a):
    """remove the K outline ring of an outlined BOB that has not been drawn over yet: pixels K that touch transparent and were added by outline()
    cannot be told apart from drawn K, so the damage frames are built from the un-outlined pens instead"""
    return a


def _lodge_base(open_=True):
    # rebuild without the final outline() of BO.lodge
    import types
    src_outline = BO.outline
    BO.outline = lambda arr, edge=K: arr
    try:
        a = BO.lodge(open_)
    finally:
        BO.outline = src_outline
    return a


def _flame(a, x, yb, h, w, ph, clip=None):
    """a flame tongue: base row yb, height h, base width w, sway by phase; pens R body, Y inner, W core"""
    for r in range(h):
        t = r / float(h)
        y = yb - r
        half = (w / 2.0) * (1 - t) ** 0.85
        sway = math.sin((t * 2.1 + ph) * math.pi) * (1.0 + 1.4 * t) + 0.9 * t * (1 if ph % 2 else -1)
        for xx in range(int(x - half + sway - 1), int(x + half + sway + 2)):
            if abs(xx - (x + sway)) <= half and 0 <= y < a.shape[0] and 0 <= xx < a.shape[1]:
                if clip is not None and not clip(xx, y):
                    continue
                d = abs(xx - (x + sway)) / max(0.6, half)
                if t < 0.55 and d < 0.35 and half > 2.5:
                    p = W
                elif t < 0.8 and d < 0.62:
                    p = Y
                else:
                    p = R
                a[y, xx] = p


def lodge_shot():
    a = _lodge_base(True)
    # chimney broken: top cut off in a jagged line
    a[1:4, 36:44] = 0
    put(a, [(38, 4), (40, 4), (41, 4), (39, 3)], S)
    put(a, [(38, 4), (41, 3)], K)
    # roof holes with broken rafters
    for (cx, cy, rx, ry, sd) in ((17, 10, 3.8, 2.6, 3), (34, 9, 3.2, 2.4, 5), (26, 7, 2.2, 1.7, 7)):
        blob(a, cx, cy, rx, ry, K, sd, 0.45)
    put(a, [(15, 9), (16, 10), (19, 10), (18, 11)], O)
    put(a, [(33, 8), (35, 9), (36, 9)], O)
    put(a, [(13, 12), (12, 13), (21, 12), (22, 13)], K)                      # torn edge below the hole
    put(a, [(14, 8), (15, 7), (21, 9), (32, 7), (37, 8), (38, 10)], W)       # snow and lit splinters on the rim
    # a torn corner at the right eave
    a[11:15, 44:52] = 0
    put(a, [(43, 11), (44, 12), (43, 13), (45, 13)], K)
    # strafing pocks across the wall, each a 2x2 hole with a lit lip
    for (px, py) in ((7, 17), (11, 19), (16, 21), (21, 23), (26, 25), (31, 22), (37, 20), (42, 24)):
        a[py:py + 2, px:px + 2] = K
        a[py - 1, px] = W if a[py - 1, px] != 0 else a[py - 1, px]
    # blown window (x 18-21): dark with a yellow shard and a white glint, frame bent
    rect(a, 18, 19, 21, 22, K)
    put(a, [(19, 20), (20, 21)], Y)
    a[19, 21] = W
    # scorch on the right wall around the second window (soot: K over S, flecks of O)
    blob(a, 38, 18, 3.8, 2.6, K, 11, 0.55)
    put(a, [(35, 17), (41, 19), (36, 21), (40, 16)], O)
    # cracks in the wall
    put(a, [(10, 22), (10, 23), (11, 24), (11, 25), (12, 26), (12, 27)], K)
    # smoke from the holes: two puffs and a thin trail (S body, W lit top-left, K outline)
    for (cx, cy, r) in ((16, 3, 2.3), (34, 3, 2.0)):
        blob(a, cx, cy, r, r * 0.85, S, int(cx), 0.15)
    put(a, [(15, 2), (16, 2), (15, 3), (33, 2), (34, 2)], W)
    return outline(a)


def lodge_burn(phase=0):
    a = _lodge_base(True)
    # the roof is gone: only charred rafters and the ridge stub stay
    a[0:15, :] = 0
    line(a, 26, 3, 9, 14, K, 1)
    line(a, 26, 3, 43, 14, K, 1)
    line(a, 26, 3, 26, 14, K, 1)
    put(a, [(24, 3), (25, 3), (27, 3), (28, 3), (25, 4), (27, 4)], K)
    put(a, [(17, 9), (18, 10), (33, 9), (34, 10), (22, 9), (30, 9)], O)
    # charred wall tops: jagged
    for x in range(5, 47):
        cut = int(hash01(x // 2, 17, 3) * 3)
        a[15:15 + cut, x] = 0
    # windows and door: full of fire; soot above them
    for wx in (9, 18, 33, 42):
        rect(a, wx, 19, wx + 3, 22, R)
        rect(a, wx + 1, 20, wx + 2, 21, Y)
        a[20, wx + 1] = W
        rect(a, wx, 15 + int(hash01(wx, 4, 1) * 2), wx + 1, 18, K)
    rect(a, 23, 19, 29, 28, K)
    rect(a, 24, 22, 28, 28, R); rect(a, 25, 24, 27, 28, Y)
    # scorch all over
    for (cx, cy, rx, ry, sd) in ((13, 25, 3.5, 2.5, 21), (31, 21, 3.0, 2.2, 22), (41, 26, 3.5, 2.0, 23)):
        blob(a, cx, cy, rx, ry, K, sd, 0.5)
    # flames: four tongues from the wall tops, two flicker phases (heights and sway differ so the silhouette changes)
    cfg = [[(10, 16, 12, 8), (21, 15, 15, 9), (31, 16, 13, 8), (42, 15, 10, 7)],
           [(10, 16, 14, 9), (21, 15, 12, 8), (31, 16, 15, 9), (42, 15, 12, 7)]][phase % 2]
    for i, (fx, fy, fh, fw) in enumerate(cfg):
        _flame(a, fx, fy, fh, fw, i + 1 + 2 * (phase % 2), None)
    # smaller licks between
    for (fx, fy, fh, fw) in ([(15, 16, 6, 4), (36, 16, 7, 4), (26, 15, 6, 4)] if phase % 2 == 0 else [(16, 16, 7, 4), (37, 16, 6, 4), (26, 15, 8, 5)]):
        _flame(a, fx, fy, fh, fw, 2 + phase, None)
    return outline(a)


# ------------------------------------------------------------------------------------------------ enemy helicopter
def enemy_heli(rotor=0, tell=False, facing="right"):
    """the drawn facing is RIGHT (chopper.txt faces right: lit rim top-left); LEFT is the mirror image"""
    a = BO.enemy_heli(rotor, tell)
    return a if facing == "right" else mirror(a)


def enemy_heli_hit(rotor=0, facing="right"):
    """shot / hit: facing right as drawn"""
    a = BO.enemy_heli(rotor, False, raw=True)
    # rotor droop: slide the blade pixels (row 1) down toward the tips
    blade = [(x, 1) for x in range(36) if a[1, x]]
    for (x, y) in blade:
        a[y, x] = 0
    for (x, y) in blade:
        d = 0
        if x < 11:
            d = 1 + (x < 7) + (x < 5)
        elif x > 28:
            d = 1 + (x > 31)
        if 0 <= y + d < 22:
            a[y + d, x] = K if x % 5 else S
    # cracked canopy: a yellow crack and a dark hole (the canopy is at x 24-31, y 5-10 in the right-facing frame)
    put(a, [(27, 6), (26, 7), (27, 8), (28, 8), (29, 9)], K)
    put(a, [(28, 7), (25, 6)], Y)
    # engine deck on fire: a small flame on the roof
    _flame(a, 17, 3, 4, 3, 1)
    put(a, [(15, 4), (16, 3), (14, 4)], R)
    # the tail boom burns: the tail fin and rotor are gone, a flame rises from the boom end
    a[2:8, 0:10] = 0
    a[8, 2:4] = 0
    _flame(a, 5.5, 8, 7, 6, 1)
    put(a, [(2, 7), (3, 6)], R)
    # smoke plume: ONE outlined union of ellipses falling away from the broken tail (it stays left of the fuselage, x <= 10, so it never
    # merges with the olive and stone body). Dark smoke near the fire (O body, S rim, K shade low right), lighter smoke further out
    # (S body, W rim top-left, O rim lower-right).
    ell_dark = [(7.0, 11.4, 1.9, 1.7), (4.4, 13.4, 2.6, 2.3)]
    ell_light = [(6.6, 16.2, 2.7, 2.7), (3.4, 17.8, 3.2, 2.9), (7.6, 19.8, 2.6, 1.9)]
    allell = ell_dark + ell_light
    def inside(x, y, lst):
        return any(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0 for (cx, cy, rx, ry) in lst)
    U = np.zeros(a.shape, bool)
    for y in range(22):
        for x in range(36):
            U[y, x] = inside(x + 0.5, y + 0.5, allell) and a[y, x] == 0
    D = np.zeros(a.shape, bool)
    for y in range(22):
        for x in range(36):
            D[y, x] = U[y, x] and inside(x + 0.5, y + 0.5, ell_dark)
    for y in range(22):
        for x in range(36):
            if not U[y, x]:
                continue
            ul = not (x > 0 and y > 0 and U[y - 1, x - 1] and U[y - 1, x] and U[y, x - 1])
            lr = not (x < 35 and y < 21 and U[y + 1, x + 1] and U[y + 1, x] and U[y, x + 1])
            if D[y, x]:                                    # dark smoke near the fire: S body, W rim top-left, K shade low right
                a[y, x] = K if (lr and (x + y) % 2 == 0) else (W if ul else S)
            else:                                          # pale smoke: W body (cream reads as smoke against the olive/stone hull), S shade low right, O flecks
                a[y, x] = S if lr else (O if (x * 5 + y * 3) % 11 == 0 else W)
    a = outline(a)
    return a if facing == "right" else mirror(a)


# ------------------------------------------------------------------------------------------------ tunnel portal with depth
def portal2():
    w, h = 46, 40
    a = blank(w, h)
    cx = w / 2.0
    # masonry mass with coursed blocks (lit left, open joints right)
    for y in range(3, h):
        for x in range(w):
            top = 3 + int(5 * (abs(x - cx) / cx) ** 2.2)
            if y >= top:
                course = (y - 3) // 4
                joint = ((x + 5 * (course % 2) + 3 * course * course) % 9 == 0) or ((y - 3) % 4 == 3)
                a[y, x] = O if joint else S
                if (y - 3) % 4 == 0 and not joint:
                    a[y, x] = W if (x + course) % 3 else S
                if x > cx + 8 and not joint and hash01(((x + 5 * (course % 2)) // 9), course, 2) < 0.45:
                    a[y, x] = O                                   # the shaded right side: darker blocks
    for x in range(w):
        a[3 + int(5 * (abs(x - cx) / cx) ** 2.2), x] = W
    mx0, mx1, my0 = 10, w - 11, 14                               # mouth bounds
    mcx = (mx0 + mx1) / 2.0
    def head(x, inset=0.0):
        u = (x - mcx) / ((mx1 - mx0) / 2.0 - inset)
        return my0 + inset * 0.8 + 7 * u * u if abs(u) <= 1.0 else 99
    # voussoir ring: radiating joints in the arch head, lit left stones
    for x in range(mx0 - 2, mx1 + 3):
        yh = my0 - 4 + int(7 * ((x - mcx) / ((mx1 - mx0) / 2.0 + 2)) ** 2)
        for k in range(0, 4):
            y = yh + k
            if 0 <= y < h and a[y, x] != 0:
                a[y, x] = W if (x < mcx and k % 2 == 0) else (S if k % 2 == 0 else O)
        if (x - mx0) % 4 == 0:
            for k in range(0, 4):
                y = yh + k
                if 0 <= y < h:
                    a[y, x] = K if k % 2 else O
    # stepped reveal: 2 px of dressed stone inside the ring (lit on the left jamb, shade on the right)
    for y in range(my0 + 2, h):
        for k in range(2):
            lx, rx = mx0 + k, mx1 - k
            if y >= head(lx):
                a[y, lx] = W if k == 0 else S
            if y >= head(rx):
                a[y, rx] = O if k == 0 else K
    # the dark mouth
    ix0, ix1 = mx0 + 2, mx1 - 2
    for y in range(my0 + 1, h):
        for x in range(ix0, ix1 + 1):
            if y >= head(x, 2.0):
                a[y, x] = K
    # receding rib rings: nested arches in olive, each smaller and lower (depth)
    for (sc, yo) in ((0.72, 3), (0.50, 6), (0.32, 8)):
        rx = (ix1 - ix0) / 2.0 * sc
        for x in range(int(mcx - rx), int(mcx + rx) + 1):
            u = (x - mcx) / rx
            y = my0 + 3 + yo + int(4 * sc * u * u)
            if 0 <= y < h and a[y, x] == K:
                a[y, x] = O
        for y in range(my0 + 3 + yo + 4, 34):                  # jambs of the ring down to the floor
            for xx in (int(mcx - rx), int(mcx + rx)):
                if 0 <= y < h and a[y, xx] == K and hash01(xx, y, 3) < 0.7:
                    a[y, xx] = O
    # lit floor converging to the vanishing point, sleepers across it
    vx, vy = int(mcx), 31
    for y in range(vy + 1, h):
        t = (y - vy) / float(h - 1 - vy)
        half = 1 + t * ((ix1 - ix0) / 2.0 - 1)
        for x in range(int(mcx - half), int(mcx + half) + 1):
            if a[y, x] == K:
                a[y, x] = S if (y - vy) % 3 else O
    put(a, [(int(mcx - 1 - (y - vy) * 0.55), y) for y in range(vy + 1, h)], W)      # lit left rail line
    # the lamp deep inside
    rect(a, int(mcx) - 1, vy - 4, int(mcx), vy - 3, R)
    a[vy - 5, int(mcx)] = Y
    a[vy - 4, int(mcx) - 1] = Y
    put(a, [(int(mcx) - 3, vy - 3), (int(mcx) + 2, vy - 3), (int(mcx) - 2, vy - 1), (int(mcx) + 1, vy - 1)], O)
    # timber lintel and posts outside the reveal
    for x in range(ix0 + 2, ix1 - 1):
        a[my0 + 9, x] = O
    rect(a, mx0 - 3, my0 + 3, mx0 - 2, h - 1, O); rect(a, mx1 + 2, my0 + 3, mx1 + 3, h - 1, O)
    a[my0 + 3:h, mx0 - 3] = W
    return outline(a)


# ------------------------------------------------------------------------------------------------ cairn flag
def cairn_flag(frame=0):
    a = blank(10, 18)
    rect(a, 2, 14, 7, 17, S); rect(a, 3, 11, 6, 13, S); rect(a, 4, 9, 5, 10, S)
    put(a, [(2, 14), (3, 11), (4, 9)], W)                              # lit left
    a[17, 2:8] = O
    line(a, 5, 1, 5, 9, K, 1)
    if frame == 0:                                                      # cloth flat, flying right
        for y in range(1, 6):
            for x in range(6, 10 - (y > 3)):
                a[y, x] = R
        put(a, [(7, 3), (8, 3)], K)
    else:                                                               # rippled: top edge rises, tail drops, a fold across
        for y in range(1, 7):
            for x in range(6, 10):
                top = 1 if x in (6, 7) else (0 if x == 8 else 1)
                bot = 5 if x in (6, 7) else (6 if x == 8 else 5)
                if top + 0 <= y <= bot and not (x == 9 and y in (1, 5, 6)):
                    a[y, x] = R
        put(a, [(7, 2), (7, 3), (8, 4), (8, 5)], K)
        a[0, 8] = R
    return outline(a)


# ------------------------------------------------------------------------------------------------ the real winch art
REF = os.path.join(L.W3, "ref")


def winch(name):
    cols, fr = L.read_art(os.path.join(REF, name + ".txt"))
    return [L.pf1_pens(f) for f in fr]
