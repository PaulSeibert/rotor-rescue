"""World 3 BOB art (PF1 pens 1-7: outline, olive, stone, cream, red, yellow, blue) built in code, plus loaders for the pieces
World 3 SHARES with worlds 1/2 unchanged (pad parts, radar, windsock, hostages, chopper).  Pen arrays: uint8, 0 = transparent."""
import os
import numpy as np
import w3lib as L

K, O, S, W, R, Y, B = 1, 2, 3, 4, 5, 6, 7


def blank(w, h):
    return np.zeros((h, w), np.uint8)


def line(a, x0, y0, x1, y1, pen, thick=1):
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(n + 1):
        x = int(round(x0 + (x1 - x0) * i / n)); y = int(round(y0 + (y1 - y0) * i / n))
        for t in range(thick):
            xx = x + t
            if 0 <= y < a.shape[0] and 0 <= xx < a.shape[1]:
                a[y, xx] = pen


def rect(a, x0, y0, x1, y1, pen):
    a[max(0, y0):y1 + 1, max(0, x0):x1 + 1] = pen


def outline(a, edge=K):
    h, w = a.shape
    out = a.copy()
    for y in range(h):
        for x in range(w):
            if a[y, x] == 0:
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < h and 0 <= xx < w and a[yy, xx] not in (0, edge):
                        out[y, x] = edge
                        break
    return out


def pad_to(a, w, h, ox=0, oy=0):
    o = blank(w, h)
    o[oy:oy + a.shape[0], ox:ox + a.shape[1]] = a
    return o


def mirror(a):
    return a[:, ::-1].copy()


# ------------------------------------------------------------------------------------------------ mountain AA nest, 30 x 24
def aa_nest(frame):
    """frame 0 idle (barrels low, blue lamp), 1 tell (barrels raised, red lamp), 2 fire/tell held (flash). Symmetric, no facing:
    the tell is the barrel angle AND the lamp colour (a tell must differ in silhouette, not only colour)."""
    a = blank(30, 24)
    a[:] = 0
    for y in range(15, 24):                                   # sandbag mound
        half = 9 + (y - 15) * 0.6
        for x in range(int(15 - half), int(15 + half) + 1):
            row = (y - 15)
            bag = (x + (3 if row % 2 else 0)) % 6
            p = W if row % 3 == 0 else S
            if bag == 5:
                p = O
            a[y, x] = p
    for x in range(8, 22):                                    # turret block
        a[11, x] = W; a[12, x] = S
        for y in range(13, 16):
            a[y, x] = O if x > 14 else S
    rect(a, 13, 12, 16, 13, K)
    lamp = {0: B, 1: R, 2: R}[frame]
    rect(a, 14, 12, 15, 13, lamp)
    if frame == 0:                                            # idle: the barrels lie low (30 degrees)
        line(a, 11, 11, 2, 6, W, 2); line(a, 17, 11, 8, 6, W, 2)
        line(a, 11, 12, 2, 7, S, 1); line(a, 17, 12, 8, 7, S, 1)
    else:                                                     # tell: both barrels rise to 80 degrees, tips lit
        line(a, 11, 11, 9, 0, W, 2); line(a, 17, 11, 15, 0, W, 2)
        line(a, 11, 12, 9, 1, S, 1); line(a, 17, 12, 15, 1, S, 1)
        if frame == 2:                                        # fire: muzzle flash
            for (cx, cy) in ((9, 0), (15, 0)):
                rect(a, cx - 1, cy, cx + 2, cy + 1, Y); a[cy, cx] = W
    return outline(a)


# ------------------------------------------------------------------------------------------------ mountain lodge (barracks), 52 x 32
def lodge(open_=False):
    a = blank(52, 32)
    for y in range(3, 15):                                    # steep gable roof, lit left, snow cap on top
        half = 2 + (y - 3) * 2.15
        for x in range(int(26 - half), int(26 + half) + 1):
            p = O
            if y - 3 < 3 or (x < 26 and (y - 3) < 5 + (26 - x) // 9):
                p = W if y - 3 < 3 else O
            if x < 26 - half + 1.2 and y > 5:
                p = S
            a[y, x] = p
    for y in range(3, 15):                                    # snow lumps along the eave
        for x in range(0, 52):
            if a[y, x] == O and L.hash01(x, y, 3) < 0.07 and y > 8:
                a[y, x] = W
    rect(a, 38, 1, 41, 8, S); rect(a, 38, 1, 41, 1, W)       # chimney
    for y in range(15, 29):                                   # walls: stone with timber posts
        for x in range(5, 47):
            a[y, x] = S if (x - 5) % 9 else O
        a[y, 5] = W
    rect(a, 5, 15, 46, 15, O)
    for wx in (9, 18, 33, 42):                                # windows
        rect(a, wx, 19, wx + 3, 22, K); rect(a, wx + 1, 20, wx + 2, 21, Y if open_ else B)
    rect(a, 23, 19, 29, 28, K)                                # door
    rect(a, 24, 17, 28, 17, R if open_ else B)                # lamp: blue closed, red open (the barracks rule)
    if open_:
        rect(a, 24, 20, 28, 28, Y)
    rect(a, 3, 29, 48, 30, K)
    a[29, 3:49] = O
    return outline(a)


# ------------------------------------------------------------------------------------------------ tunnel portal, 44 x 40
def portal():
    """tunnel portal 46 x 40: a rounded arch in coursed masonry (stone with olive joints, lit left), timber lintel and posts, a dark mouth
    with rock strata and a lamp deep inside (what you fly toward)"""
    w, h = 46, 40
    a = blank(w, h)
    cx = w / 2.0
    for y in range(3, h):                                     # the masonry mass: shoulders sloping up to a crown
        crown = 3 + int(abs(0 if y > 12 else 0))
        for x in range(w):
            top = 3 + int(5 * (abs(x - cx) / cx) ** 2.2)
            if y >= top:
                course = (y - 3) // 4
                joint = ((x + 5 * (course % 2) + 3 * course * course) % 9 == 0) or ((y - 3) % 4 == 3)
                a[y, x] = O if joint else S
                if (y - 3) % 4 == 0 and not joint:
                    a[y, x] = W if (x + course) % 3 else S
    for x in range(w):                                        # lit crown edge
        top = 3 + int(5 * (abs(x - cx) / cx) ** 2.2)
        a[top, x] = W
    ox0, ox1, oy0 = 10, w - 11, 14                           # the mouth: arched head, dark
    for y in range(oy0, h):
        for x in range(ox0, ox1 + 1):
            u = (x - (ox0 + ox1) / 2.0) / ((ox1 - ox0) / 2.0)
            head = oy0 + int(7 * u * u)
            if y >= head:
                a[y, x] = K
                if y > head + 3 and L.hash01(x, y, 5) < 0.07:
                    a[y, x] = O
    for x in range(ox0 + 4, ox1 - 3):                         # timber lintel across the head
        a[oy0 + 7, x] = O
    rect(a, ox0 - 2, oy0 + 3, ox0, h - 1, O); rect(a, ox1, oy0 + 3, ox1 + 2, h - 1, O)     # posts
    rect(a, 21, 27, 24, 28, R); rect(a, 22, 26, 23, 26, Y)    # the lamp deep inside
    return outline(a)


# ------------------------------------------------------------------------------------------------ enemy helicopter, 36 x 22, faces left
def enemy_heli(rotor=0, tell=False):
    cols, fr = L.read_art(os.path.join(L.ROOT, "art", "chopper.txt"))
    m = {"K": K, "D": K, "M": S, "L": S, "W": O, "R": R, "r": K, "B": Y, "G": W, "O": R, "Y": Y, ".": 0}
    f = fr[rotor % 2]
    a = np.zeros((22, 36), np.uint8)
    for y, row in enumerate(f):
        for x, c in enumerate(row):
            a[y + 1, x + 2] = m.get(c, 0)
    # armed stub wing with a rocket pod under the fuselage, a chin gun, a dark tail boom stripe
    rect(a, 12, 13, 22, 14, O); rect(a, 12, 15, 22, 15, K)
    rect(a, 11, 16, 16, 18, S); rect(a, 17, 16, 22, 18, S)
    rect(a, 11, 18, 16, 18, K); rect(a, 17, 18, 22, 18, K)
    a[16, 11] = R; a[16, 22] = R
    rect(a, 28, 14, 33, 15, S); rect(a, 30, 16, 33, 16, K)    # chin gun (nose is on the right before the flip)
    if tell:
        a[16:18, 33:35] = Y
    a = mirror(a)
    return a


# ------------------------------------------------------------------------------------------------ small things
def cairn_flag():
    a = blank(10, 18)
    rect(a, 2, 14, 7, 17, S); rect(a, 3, 11, 6, 13, S); rect(a, 4, 9, 5, 10, S)
    a[17, 2:8] = O
    line(a, 5, 1, 5, 9, K, 1)
    for y in range(1, 6):
        for x in range(6, 10 - (y > 3)):
            a[y, x] = R
    return outline(a)


def flakes(seed, n, w=320, h=232, y0=24):
    """snow streaks for M9: (x, y, size) with wind slant down-left; sizes 1-3 (more small ones far, fewer big near)"""
    out = []
    for i in range(n):
        x = int(L.hash01(seed, i, 1) * w); y = y0 + int(L.hash01(seed, i, 2) * h)
        s = 1 if L.hash01(seed, i, 3) < 0.55 else 2 if L.hash01(seed, i, 3) < 0.88 else 3
        out.append((x, y, s))
    return out


# ------------------------------------------------------------------------------------------------ shared pieces (worlds 1/2, unchanged)
def shared(name):
    path = os.path.join(L.W2ART, name + ".txt")
    if not os.path.exists(path):
        path = os.path.join(L.ROOT, "art", name + ".txt")          # world 1's art (hostage ...)
    cols, fr = L.read_art(path)
    return [L.pf1_pens(f) for f in fr]


def pad(width):
    """world 2's pad kit composed to `width` (48 .. 96, multiples of 8): caps 8 x 46, slab units 8 x 16, centre 16 x 16 (lit phase)"""
    caps = shared("pad_cap")
    slab = shared("pad_slab")
    centre = shared("pad_centre")[0]
    a = blank(width, 46)
    a[:, 0:8] = caps[0]
    a[:, width - 8:width] = caps[1]
    n = (width - 32) // 8
    nl = n // 2
    x = 8
    for i in range(nl):
        a[30:46, x:x + 8] = np.where(slab[0][0:16] > 0, slab[0][0:16], a[30:46, x:x + 8]); x += 8
    a[30:46, x:x + 16] = centre
    x += 16
    for i in range(n - nl):
        a[30:46, x:x + 8] = np.where(slab[1][0:16] > 0, slab[1][0:16], a[30:46, x:x + 8]); x += 8
    return a


def chopper(face_left=False):
    cols, fr = L.read_art(os.path.join(L.ROOT, "art", "chopper.txt"))
    rgba = L.chars_rgba(fr[0], {k: v for k, v in cols.items()})
    if face_left:
        rgba = rgba[:, ::-1].copy()
    return rgba


def rgba_from_pens(pens):
    return L.pen_rgba(pens, L.PF1)


def bob_bytes(w, h, planes=4):
    """chip bytes of a BOB: 3 planes + mask, word-aligned plus a shift word (the convention of STYLE-world3 section 7)"""
    return h * (((w + 15) // 16) + 1) * 2 * planes
