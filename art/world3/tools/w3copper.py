"""Round 3: the copper model. The mock-ups are rendered THROUGH the band table, the way the A500 copper list shows them.

A frame is three index planes plus the sprite and the HUD text, never RGB:
    pf2   PF2 band pens 0-7 (ceiling, far range, terrain strip: ONE bitmap per line range, its own 7-colour palette per range)
    pf1   PF1 pens 0-7 (BOBs: the fixed outline / olive / stone / cream / red / yellow / blue)
    spr   the chopper sprite, 12-bit RGB (3 sprite channels x 3 colours + shared, loaded once) with a mask
    hud   the HUD band: text pixels with their glyph row (ink ramp colour per line) or shadow
and the render applies, for every screen line y:
    COLOR00(y)                      the line-dithered gradient (HUD_BG, sky_top -> H, H -> V), one 12-bit MOVE per line
    pf2 pen p on line y             BAND_PALETTE[band_of(y)][p]   (loaded in the blank rows 43 / 87 / 129)
    pf1 pen p                       PF1[p]
Priority: sprite over PF1 over PF2 over COLOR00 (the game's dual-playfield order).
"""
import numpy as np
import w3lib as L

# (name, first line, last line, palette key): the PF2 band table. Lines 85-87 carry no PF2 pixel (blank rows: far palette loads at 87).
BANDS = [("ceil", L.CEIL_Y, L.CEIL_Y + L.CEIL_H - 1, "ceil"),
         ("far", L.FAR_Y, L.FAR_Y + L.FAR_H - 1, "far"),
         ("strip", L.STRIP_Y, L.STRIP_Y + L.STRIP_H - 1, "strip")]


def band_of(y):
    for i, (nm, y0, y1, key) in enumerate(BANDS):
        if y0 <= y <= y1:
            return i
    return None


def color00(M):
    """COLOR00 per line 24..255 (the HUD lines use HUD_BG): list of 256 12-bit values"""
    sky = L.grad12(M["sky_top"], M["H"], L.STRIP_Y - L.HUD_END)
    val = L.grad12(M["H"], M["V"], L.STRIP_H)
    return list(L.HUD_BG) + [sky[y - L.HUD_END] if y < L.STRIP_Y else val[y - L.STRIP_Y] for y in range(L.HUD_END, 256)]


def render(M, pf2, pf1, spr_rgb, spr_mask, hud_img=None, hud_mask=None):
    """-> RGB uint8 256 x 320 from the index planes, through the band table"""
    c0 = color00(M)
    img = np.zeros((256, 320, 3), np.uint8)
    for y in range(256):
        img[y, :] = L.rgb12(c0[y])
    for y in range(256):
        b = band_of(y)
        row = pf2[y]
        m = row > 0
        if not m.any():
            continue
        assert b is not None, "PF2 pixel on line %d outside every band" % y
        lut = np.array([(0, 0, 0)] + [L.rgb12(c) for c in M[BANDS[b][3]]], np.uint8)
        img[y][m] = lut[row[m]]
    m1 = pf1 > 0
    lut1 = np.array([(0, 0, 0)] + [L.rgb12(c) for c in L.PF1], np.uint8)
    img[m1] = lut1[pf1[m1]]
    if spr_mask is not None:
        img[spr_mask] = spr_rgb[spr_mask]
    if hud_mask is not None:
        img[hud_mask] = hud_img[hud_mask]
    return img


def allowed_colours(M, y, hud_rows=True):
    """the set of 12-bit colours that may appear on line y: COLOR00(y), the line's band palette, PF1, the chopper sprite, and on the HUD lines
    the ink ramp / shadow / route dots"""
    c0 = color00(M)
    s = {c0[y]}
    b = band_of(y)
    if b is not None:
        s |= set(M[BANDS[b][3]])
    s |= set(L.PF1) | set(L.CHOPPER.values()) | set(M["dots"])      # the sky wisps are sprite channel 6 (3 colours)
    if y < L.HUD_END:
        s |= set(L.HUD_INK) | {0x001, 0x69B, 0xFC3}
    return s
