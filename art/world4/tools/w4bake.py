"""World 4 mission 10: the BAKED set (job 6c2): the dock crane, the three searchlight towers and the hangar door as strip tiles and fills instead of BOBs,
the penthouse's second flame frame and the water splash (hand-drawn, $0; nothing here calls an API).

Strip pens only (1 deep, 2 shaded, 3 body, 4 lit rim, 5 amber, 6 lit window, 7 hot light): the same roles as the BOB pens K O S W R Y B, so the approved BOB art
(w4bobs3) carries over pen for pen. Light from the top left, a 1-px pen-1 outline on every silhouette against the haze.

Placement (SPEC 14, STYLE-world4 section 4): a column is one top tile (16 x 24) at ring row r0, then a fill from row r0 + 24 to row 125.
A baked column draws ABOVE its logic roof (the art top is higher than the walkable surface), so `City.artrow[col]` is the tile's parapet row for the picture while
`City.surface[col]` stays the logic roof (heights, flags and the building list do not change). `apply(city)` rewrites those columns of a `City`/`PlanCity` and returns
the extra tiles and fills the converter must store; nothing changes in World 4's default build until the converter's `--bake` flag is used.

Band rule: strip rows 0-2 (lines 130-132) carry no pixel anywhere; the highest baked pixel is row 3 (the crane's mast tip outline, line 133).
"""
import numpy as np
import w4lib as L
import w4bank as B
import w4bobs as BO
import w4bobs3 as B3
from w4bank import R, P

TOP_H, SURF, STRIP_H = B.TOP_H, B.SURF, B.H

# columns of the pilot (map columns of M10, seed 40): see towers_lens_table.csv and the hand-over table
CRANE_COLS = (61, 62, 63)          # the quay's container stack, x 976-1023 (the crane's x moves 972 -> 976)
CRANE_TOP_ROW = 3                  # strip row of the crane's first pixel (line 133)
CRANE_H, CRANE_W = 76, 48
CRANE_ROW0 = CRANE_TOP_ROW         # tile ring row of the crane columns; fill from CRANE_ROW0 + 24 = 27
QUAY_ROW = 79                      # the container roof the crane stands on (line 209)
T2_COL, T0_COL, HANGAR_COL, T1_COL = 135, 208, 221, 222
BASE_ROW = 70                      # the base building's roof (line 200), logic height 36
T1_H = 44                          # base 30 + head 14
GLOW_ROWS = 3                      # job 6j (SPEC 14.33): headroom rows above the head for the lens glow; the tiles start 3 rows higher, the housing art 3 rows lower in them (the lens line does not move)
T1_TOP_ROW = BASE_ROW - T1_H - GLOW_ROWS   # 23 (line 153; the head's outline top is still line 156)
LENS_LINE = {"T0": 138, "T1": 160, "T2": 142}
DECK_LINE = 147                    # the crane's counterweight deck, lit top row
DECK_TOP_ROW = CRANE_TOP_ROW + 14  # 17

PAD_COLS = tuple(range(213, 221))   # the home pad bed (the map's widest, 8 columns, x 3408-3535; its centre is the chopper's start x 3472)
PAD_LAYOUT = ["pad_post", "pad_chev_r", "pad_chev_r", "pad_h_l", "pad_h_r", "pad_chev_l", "pad_chev_l", "pad_post"]   # a post at each end, ">> H <<" between (SPEC 14.23)
PAD_NAMES = ["pad_post", "pad_chev_r", "pad_chev_l", "pad_h_l", "pad_h_r"]
TOP_NAMES = ["crane_0", "crane_1", "crane_2", "lamp", "lamp_tell", "sl_head", "sl_head_tell", "hangar"] + PAD_NAMES
TELL_NAMES = ("lamp_tell", "sl_head_tell")     # stored for the engine's tell blit, not placed by the map
FILL_NAMES = ["CRANE0", "CRANE1", "CRANE2", "MAST", "LAMP0", "LAMP2"]
FILL_ROW0_OF = {"CRANE0": 27, "CRANE1": 27, "CRANE2": 27, "MAST": T1_TOP_ROW + 24, "LAMP0": 6 - GLOW_ROWS + 24, "LAMP2": 10 - GLOW_ROWS + 24}   # (LAMP0 / LAMP2: T0's and T2's own fill B9 with the three rows the raised tile no longer holds)


def _line(a, x0, y0, x1, y1, pen):
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(n + 1):
        x = int(round(x0 + (x1 - x0) * i / n))
        y = int(round(y0 + (y1 - y0) * i / n))
        if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]:
            a[y, x] = pen


def _outline(a):
    return BO.outline(a, edge=1)


# ------------------------------------------------------------------------------------------------ the crane, 48 x 76
def crane_art():
    """48 wide x 76 high, pens 1-7 (0 = transparent: the haze shows between the lattice). Local row 14 is the counterweight deck's lit top (= line 147):
    the AA nest stands on it. Local row 75 is the last row (line 208), the container roof (line 209) is under it."""
    a = np.zeros((CRANE_H, CRANE_W), np.uint8)
    # portal base: two splayed legs, a cross beam, wheel bogies
    for y in range(50, 74):
        t = (y - 50) / 23.0
        lx = int(round(17 - 7 * t))
        rx = int(round(28 + 7 * t))
        R(a, 3, lx, y, lx + 2, y)
        R(a, 2, rx - 2, y, rx, y)
        a[y, lx] = 4
        a[y, lx + 2] = 2
        a[y, rx] = 1
    R(a, 2, 5, 73, 14, 74); R(a, 3, 5, 73, 14, 73); R(a, 4, 5, 73, 6, 73)
    R(a, 2, 31, 73, 40, 74); R(a, 3, 31, 73, 40, 73)
    R(a, 1, 8, 75, 11, 75); R(a, 1, 34, 75, 37, 75)
    R(a, 3, 12, 58, 33, 60); R(a, 4, 12, 58, 33, 58); R(a, 2, 12, 60, 33, 60)       # cross beam (a lorry passes under)
    # tower: lattice shaft with horizontal struts and X braces
    for y in range(18, 50):
        R(a, 3, 17, y, 19, y)
        R(a, 2, 26, y, 28, y)
        a[y, 17] = 4
        a[y, 19] = 2
        a[y, 28] = 1
    for k in range(18, 48, 6):
        _line(a, 20, k, 25, k + 6, 2)
        _line(a, 25, k, 20, k + 6, 3)
        R(a, 3, 17, k, 28, k)
        R(a, 4, 17, k, 19, k)
    # cab with a lit window, left of the shaft
    R(a, 3, 5, 24, 18, 38)
    R(a, 4, 5, 24, 18, 24)
    R(a, 4, 5, 25, 5, 38)
    R(a, 2, 5, 37, 18, 38)
    R(a, 1, 11, 26, 17, 32); R(a, 6, 12, 27, 16, 31); a[27, 12] = 7; a[27, 13] = 7
    R(a, 2, 6, 33, 10, 36); R(a, 1, 6, 33, 10, 33)
    # stays from the mast head to the boom's end and the counterweight deck (drawn first, the boom and deck cover their ends)
    _line(a, 22, 2, 2, 13, 1)
    _line(a, 23, 2, 46, 13, 1)
    # boom: a horizontal truss reaching left over the water, with a diagonal web
    R(a, 3, 1, 14, 30, 16)
    R(a, 4, 1, 14, 30, 14)
    for x in range(1, 30, 4):
        _line(a, x, 16, x + 4, 14, 2)
    R(a, 2, 1, 17, 30, 17)
    # counterweight deck on the right, and the block that hangs under it
    R(a, 3, 28, 14, 47, 18); R(a, 4, 28, 14, 47, 14); R(a, 2, 28, 18, 47, 18)
    R(a, 2, 31, 19, 46, 30); R(a, 3, 31, 19, 46, 19)
    for y in (22, 25, 28):
        R(a, 1, 31, y, 46, y)
    R(a, 3, 31, 19, 31, 30)
    # mast, stays, warning lamp
    R(a, 3, 22, 2, 23, 14); R(a, 4, 22, 2, 22, 14)
    a[1, 22] = 7; a[1, 23] = 5
    # boom end: lamp, the hook's line and block
    a[17, 1] = 6; a[17, 2] = 6
    R(a, 1, 3, 18, 3, 33)
    R(a, 2, 1, 34, 5, 37); R(a, 3, 1, 34, 5, 34); R(a, 4, 1, 34, 1, 37)
    return _outline(a)               # the outline over the mast lamp lands on local row 0 = ring row 3 = line 133


# ------------------------------------------------------------------------------------------------ small helpers for tiles and fills
def _tops():
    return C_bank()[0]


def C_bank():
    import w4city as C
    return C.bank()


def _flat():
    return _tops()["flat"]


def _on_flat(furn):
    """a roof-furniture tile: the plain parapet (tile rows 12-23 of 'flat', so the cornice joins any neighbour) with `furn` drawn in rows 0-11"""
    a = _flat().copy()
    a[:12] = 0
    furn(a)
    return a


def _housing(tell):
    """a 12 px searchlight lamp housing standing on the parapet (T0, T2): a drum, a shoulder, a hood and the lens slit on row 2 (line 138 / 142).
    tell: lens red-hot (pen 5 core), four rim lamps lit (pen 6)"""
    def f(a):
        R(a, 1, 2, 11, 13, 11)                       # plinth, lit rim on the parapet
        R(a, 2, 3, 8, 12, 10)
        R(a, 3, 3, 8, 3, 10)
        R(a, 1, 3, 7, 12, 7)
        R(a, 3, 4, 3, 11, 6)                         # drum body
        R(a, 4, 4, 3, 5, 6)
        R(a, 2, 10, 3, 11, 6)
        R(a, 1, 4, 2, 11, 2)                         # the hood
        R(a, 1, 5, 1, 10, 1)
        R(a, 1, 6, 0, 9, 0)
        R(a, 4, 6, 1, 7, 1)
        # lens slit: row 2 is the lens line; hot core, warm shoulders
        R(a, 7, 6, 2, 9, 2)
        P(a, 6, [(5, 2), (10, 2)])
        # a service door and a bolt line on the drum
        P(a, 1, [(7, 4), (8, 4), (7, 5), (8, 5)])
        if tell:
            R(a, 5, 6, 2, 9, 2)
            P(a, 6, [(3, 4), (12, 4), (3, 9), (12, 9)])
    return _on_flat(f)


def _head_art(tell):
    """the T1 head, 16 x 14 (frame 1 aims up): a lamp can on a pivot; the lens line is row 4 of the head (line 160 once the head top is line 156)"""
    a = np.zeros((14, 16), np.uint8)
    R(a, 3, 4, 3, 11, 11)                            # housing
    R(a, 4, 4, 3, 11, 3)
    R(a, 4, 4, 4, 4, 11)
    R(a, 2, 10, 4, 11, 11)
    R(a, 2, 5, 12, 10, 13)                           # pivot yoke
    R(a, 3, 5, 12, 10, 12)
    R(a, 1, 3, 2, 12, 2)
    R(a, 1, 5, 1, 10, 1)                             # the hood: a domed cap, rows 0-2
    R(a, 1, 6, 0, 9, 0)
    R(a, 7, 5, 4, 10, 4)                             # the lens: a hot slit on row 4
    R(a, 6, 5, 5, 10, 5)
    P(a, 1, [(4, 4), (11, 4)])
    R(a, 1, 7, 7, 8, 9)                              # a vent
    P(a, 4, [(7, 8)])
    if tell:
        R(a, 5, 5, 4, 10, 4)
        R(a, 5, 6, 5, 9, 5)
        for (x, y) in ((2, 3), (13, 3), (2, 9), (13, 9)):
            a[y, x] = 6
    out = _outline(a)
    return out


def _headroom(a):
    """GLOW_ROWS blank rows over the art (the glow's room; the art's outline top is then tile row GLOW_ROWS)"""
    return np.concatenate([np.zeros((GLOW_ROWS, a.shape[1]), a.dtype), a], axis=0)


def t1_art():
    """the whole tower, 16 x 44: head 16 x 14 on the lamp platform, the splayed lattice legs down to the roof (the BOB base 18 x 30 cut to 16 columns)"""
    base = B3.sl_base()[:, 1:17]
    head = _head_art(False)
    return _headroom(_outline(np.concatenate([head, base], axis=0)))      # re-outline the join (the yoke is narrower than the platform)


def t1_art_tell():
    base = B3.sl_base()[:, 1:17]
    return _headroom(_outline(np.concatenate([_head_art(True), base], axis=0)))


def _glow(tile, lens_row, tell, up=0):
    """the lens glow (job 6j, SPEC 14.33): a bloom (centred `up` rows over the lens row: the T1 head's hood stands 4 rows over its lens) drawn only on TRANSPARENT pixels of a 24 x 16 tile, round the lens (centre between columns 7 and 8, row `lens_row`), above and
    beside the housing, in strip pens 5-7 only. An ellipse 7.5 px wide and 5.2 px high: inside 0.5 the cream pen 7, to 0.64 the hot pen 6, to 0.8 the dim pen 5, the outer ring a sparse dither (one pixel in four) so the haze
    and the beam's end still show through it. A lock (`tell`) is the amber pen 5, wider and solid, with no hot pen: the lens goes red-hot, not white. Pixels below the lens row stay clear."""
    h, w = tile.shape
    cy = lens_row - up
    for y in range(max(0, cy - 6), lens_row + 1):
        for x in range(w):
            if tile[y, x]:
                continue
            dx, dy = x - 7.5, y - cy
            rho = (dx * dx / 56.25 + dy * dy / 27.04) ** 0.5
            if rho > 1.0:
                continue
            if tell:
                pen = 5 if (rho < 0.85 or (min(x, 15 - x) + 2 * y) % 4 == 0) else 0
            elif rho < 0.5:
                pen = 7
            elif rho < 0.64:
                pen = 6
            elif rho < 0.8:
                pen = 5
            else:
                pen = 5 if (min(x, 15 - x) + 2 * y) % 4 == 0 else 0
            if pen:
                tile[y, x] = pen
    if cy - 5 >= 0:
        tile[cy - 5, 7:9] = 5                    # the flare's tip: two centred pixels on the glow's top row


def _lamp_tile(tell):
    """T0's and T2's lamp tile: the legacy housing (_housing) moved down GLOW_ROWS rows, its lens on tile row 2 + GLOW_ROWS, the glow in the headroom and beside the hood. The legacy
    tile's last GLOW_ROWS rows (plain wall: 'flat' rows 21-23) no longer fit and come from the column's custom fill (LAMP0, LAMP2)."""
    old = _housing(tell)
    t = np.zeros((TOP_H, 16), np.uint8)
    t[GLOW_ROWS:] = old[:TOP_H - GLOW_ROWS]
    _glow(t, 2 + GLOW_ROWS, tell)
    return t


def _lamp_fill(fillname, r0_old):
    """the column's own fill with the legacy tile's last GLOW_ROWS rows put back (stored from the raised tile's first row under it)"""
    f = C_bank()[1][fillname].copy()
    yb = r0_old - GLOW_ROWS + TOP_H
    f[yb:yb + GLOW_ROWS] = _flat()[TOP_H - GLOW_ROWS:]
    f[:yb] = 0
    return f


def _hangar():
    """the base roof's hangar door at the stair head (col 221): a roll-up door, lit slit under it, a lamp over it; 12 px high on the parapet"""
    def f(a):
        R(a, 1, 1, 11, 14, 11)
        R(a, 3, 1, 3, 14, 10)                        # hut body
        R(a, 4, 1, 3, 13, 3)
        R(a, 4, 1, 4, 1, 10)
        R(a, 2, 13, 4, 14, 10)
        R(a, 1, 3, 5, 12, 11)                        # door frame
        R(a, 2, 4, 6, 11, 10)                        # roll-up slats
        for y in (7, 9):
            R(a, 1, 4, y, 11, y)
        R(a, 6, 4, 10, 11, 10)                       # the lit slit under the door (light spilling out)
        R(a, 7, 7, 10, 8, 10)
        R(a, 1, 1, 2, 14, 2)                         # roof edge of the hut
        P(a, 7, [(7, 1)]); P(a, 5, [(6, 1), (8, 1)]) # lamp over the door
        R(a, 1, 7, 0, 7, 0)
    return _on_flat(f)


def _pad_tile(kind):
    """one 16 px tile of the home pad bed, baked (SPEC 14.23; it was a 64 x 46 BOB, 5 points, behind Ctrl+L, W, P): the bed's plank face ('pad_bed', parapet row 12) with a raised slab
    over it, its lit lip on row 10 (two rows over the roof: the BOB's slab top, where the skids rest), a face with the marking in rows 11-16, the old underside from row 17.
    kind: post (a lamp post 10 px high with a hot lamp, at the bed's two ends), chev_r / chev_l (an amber chevron), h_l / h_r (the two halves of the H, lit)"""
    a = _tops()["pad_bed"].copy()
    a[:12] = 0
    R(a, 4, 0, 10, 15, 10)                           # the lit lip: the landing floor
    R(a, 3, 0, 11, 15, 16)                           # the slab face: dark steel, the amber marking lit on it
    R(a, 1, 0, 17, 15, 17)                           # its underside line
    P(a, 2, [(x, 16) for x in range(0, 16, 4)])      # plank joints
    if kind == "post":
        R(a, 2, 5, 9, 10, 9)                         # foot
        R(a, 4, 7, 3, 7, 8)                          # the pole, lit side
        R(a, 3, 8, 3, 8, 8)
        R(a, 1, 5, 2, 10, 2)                         # lamp cap
        R(a, 7, 6, 0, 9, 1)                          # the hot lamp (pen 7: the beacon colour of the roofs), 4 x 2
        P(a, 5, [(5, 1), (10, 1), (5, 0), (10, 0)])
    elif kind in ("chev_r", "chev_l"):
        pts = [(3, 11), (4, 11), (5, 12), (6, 12), (7, 13), (8, 13), (9, 13), (7, 14), (8, 14), (9, 14), (5, 15), (6, 15), (3, 16), (4, 16)]
        if kind == "chev_l":
            pts = [(15 - x, y) for x, y in pts]
        P(a, 5, pts)
    elif kind == "h_l":
        R(a, 6, 8, 11, 9, 16)
        R(a, 6, 10, 13, 15, 14)
    elif kind == "h_r":
        R(a, 6, 6, 11, 7, 16)
        R(a, 6, 0, 13, 5, 14)
    return a


def _crane_tile_fill(i):
    """column i of the crane (0-2): the tile = art rows 0-23, the fill = rows 24-75 over the container roof, stored from ring row 27"""
    art = crane_art()
    x0 = i * 16
    col = art[:, x0:x0 + 16]
    tops, fills = C_bank()
    tile = np.zeros((TOP_H, 16), np.uint8)
    tile[:] = col[:TOP_H]
    fill = np.zeros((STRIP_H, 16), np.uint8)
    r = CRANE_ROW0 + TOP_H                                           # 27
    fill[r:r + (CRANE_H - TOP_H)] = col[TOP_H:]
    y = r + (CRANE_H - TOP_H)                                        # 79: the container roof
    cont = tops["cont_b"]
    fill[y:y + 12] = cont[12:24]
    fill[y + 12:] = fills["CONT"][y + 12:]
    return tile, fill


_CACHE = {}


def build():
    """-> (tops {name: 24 x 16}, fills {name: 126 x 16 (rows below FILL_ROW0_OF[name] are blank)})"""
    if "b" in _CACHE:
        return _CACHE["b"]
    tops, fills = {}, {}
    for i in range(3):
        t, f = _crane_tile_fill(i)
        tops["crane_%d" % i], fills["CRANE%d" % i] = t, f
    tops["lamp"] = _lamp_tile(False)
    tops["lamp_tell"] = _lamp_tile(True)
    fills["LAMP0"] = _lamp_fill("B9", 6)       # T0: surface 18, tile row 0 was strip row 6
    fills["LAMP2"] = _lamp_fill("B9", 10)      # T2: surface 22, tile row 0 was strip row 10
    tops["hangar"] = _hangar()
    for nm in PAD_NAMES:
        tops[nm] = _pad_tile(nm[4:])
    for nm, art in (("sl_head", t1_art()), ("sl_head_tell", t1_art_tell())):
        t = np.zeros((TOP_H, 16), np.uint8)
        t[:] = art[:TOP_H]
        _glow(t, 4 + GLOW_ROWS, nm.endswith("tell"), up=2)
        tops[nm] = t
    _CACHE["b"] = (tops, fills)
    return _CACHE["b"]


def mast_fill(city):
    """the T1 column's fill: mast rows 24-43 of the tower art (ring rows 50-69), the base roof's cornice (the plain 'flat' tile's rows 12-23 = ring rows 70-81), then the
    building's own body fill below row 82. Stored from ring row 50."""
    tops, fills = C_bank()
    art = t1_art()
    f = np.zeros((STRIP_H, 16), np.uint8)
    f[T1_TOP_ROW + TOP_H:BASE_ROW] = art[TOP_H:]
    f[BASE_ROW:BASE_ROW + 12] = tops["flat"][12:24]
    own = fills[city.fillname[T1_COL]]
    f[BASE_ROW + 12:] = own[BASE_ROW + 12:]
    return f


def apply(city):
    """Rewrite the pilot's columns of a planned M10 `city` (City or the converter's PlanCity) with the baked art. Sets `city.artrow` {col: tile parapet row for the picture}
    for the columns whose art rises above the logic roof (the crane's three and T1), `city.topname` / `city.fillname`, the strip pixels, `tops_used` / `fills_used`.
    Returns (tops, fills) = the extra tiles and fills for the converter (the whole baked set, the tells included)."""
    tops, fills = build()
    fills = dict(fills)
    fills["MAST"] = mast_fill(city)
    allt = dict(C_bank()[0]); allt.update(tops)
    allf = dict(C_bank()[1]); allf.update(fills)
    if not hasattr(city, "artrow"):
        city.artrow = {}
    plan = [(c, "crane_%d" % i, "CRANE%d" % i, CRANE_ROW0 + SURF) for i, c in enumerate(CRANE_COLS)]
    plan += [(T2_COL, "lamp", "LAMP2", 22 - GLOW_ROWS), (T0_COL, "lamp", "LAMP0", 18 - GLOW_ROWS),
             (HANGAR_COL, "hangar", city.fillname[HANGAR_COL], None), (T1_COL, "sl_head", "MAST", T1_TOP_ROW + SURF)]
    plan += [(c, nm, city.fillname[c], None) for c, nm in zip(PAD_COLS, PAD_LAYOUT)]
    for c, top, fill, art_row in plan:
        row = art_row if art_row is not None else city.surface[c]
        r0 = row - SURF
        x0 = c * 16
        city.strip[:, x0:x0 + 16] = 0
        rows = min(TOP_H, STRIP_H - r0)
        city.strip[r0:r0 + rows, x0:x0 + 16] = allt[top][:rows]
        yb = r0 + TOP_H
        if yb < STRIP_H:
            city.strip[yb:, x0:x0 + 16] = allf[fill][yb:]
        city.topname[c] = top
        city.fillname[c] = fill
        if art_row is not None:
            city.artrow[c] = art_row
    city.tops_used = set(city.topname)
    city.fills_used = set(city.fillname.values()) if hasattr(city, "fillname") else city.fills_used
    return tops, fills


# ------------------------------------------------------------------------------------------------ the penthouse's second flame frame
def burn_b():
    """48 x 30, the 4th frame of the penthouse BOB (Paul 2026-12-02: STRENGTHEN the flicker): the same burnt building as `B3.penthouse('burn')`, but the flames are the
    other way round. Frame A has its tall tongues at x 10, 22, 33, 42 and two stubs at 16 and 28; frame B has its tall tongues in A's valleys (16, 28, 39, plus
    one at the left end) and stubs where A's were tall, and the window glow is inverted (A: red rim, amber glass, white core; B: amber rim, white glass, red core).
    Everything below the roof line is otherwise identical (same footprint), so frame 2 <-> 3 every 6-8 frames reads as a flame dancing, not a shimmer."""
    return _penthouse_burn_base()


def _penthouse_burn_base():
    from w4bobs2 import _flame, blob, put
    from w4bobs import blank, rect
    hash01 = L.hash01
    a = B3._penthouse_base(True)
    for x in range(2, 46):
        cut = int(hash01(x // 2, 17, 3) * 3)
        a[7:7 + cut, x] = 0
    for wx in (7, 36):
        rect(a, wx, 15, wx + 5, 20, 6)
        rect(a, wx + 1, 16, wx + 4, 19, 4)
        a[17, wx + 2] = 5
        a[18, wx + 3] = 5
        rect(a, wx, 12, wx + 1, 14, 1)
    for (cx, cy, rx, ry, sd) in ((13, 25, 3.5, 2.5, 21), (31, 21, 3.0, 2.2, 22), (41, 26, 3.5, 2.0, 23)):
        blob(a, cx, cy, rx, ry, 1, sd, 0.5)
    # flames: tall tongues in A's valleys, stubs under A's tall ones
    for i, (fx, fy, fh, fw) in enumerate([(5, 9, 8, 5), (16, 9, 15, 8), (28, 8, 14, 9), (39, 9, 13, 8)]):
        _flame(a, fx, fy, fh, fw, i + 4, None)
    for (fx, fy, fh, fw) in [(10, 9, 4, 4), (22, 8, 4, 5), (33, 9, 5, 4), (44, 8, 5, 4)]:
        _flame(a, fx, fy, fh, fw, 3, None)
    return BO.outline(a)


# ------------------------------------------------------------------------------------------------ the water splash, 16 x 16 x 3 frames
# World 2's splash (24 x 24, five frames) cut to 16 x 16 and three frames: column, crown with droplets, ring with falling drops. Pens 3 stone, 4 cream, 7 blue (PF1 BOB pens);
# no outline (a bright fringe on dark water, as World 2). The engine puts the bottom rows (13) on the water surface.
SPLASH = [
    ["................",
     "................",
     "................",
     "................",
     "................",
     ".......W........",
     ".......WW.......",
     ".......WWS......",
     "......BWWS......",
     "......BWWS......",
     "......BWWS......",
     "......BWWSS.....",
     ".....SBWWSS.....",
     "....SSSSSSSSS...",
     "................",
     "................"],
    ["................",
     "................",
     ".......W........",
     ".....W.WW.W.....",
     "....W.WWWW..W...",
     "......WWWWS.....",
     ".....WBWWWSS....",
     ".......BWWS.....",
     ".......BWWS.....",
     "......BBWWSS....",
     "......BBWWSS....",
     "...WW.BBWWSS.WW.",
     ".WWWSSSSSSSSSSWW",
     ".SSSSSSSSSSSSSS.",
     "................",
     "................"],
    ["................",
     "................",
     "................",
     "....W.....W.....",
     "...S..W....S....",
     "..............W.",
     ".W..........S...",
     "...S......W.....",
     ".......W........",
     "..S.........W...",
     ".....W.....S....",
     "..W.............",
     ".WWWW.WW.WWWWW..",
     "SS.SSSS.SSS.SSS.",
     "................",
     "................"],
]


def splash_frames():
    pen = {".": 0, "S": 3, "W": 4, "B": 7}
    return [np.array([[pen[ch] for ch in row] for row in f], np.uint8) for f in SPLASH]
