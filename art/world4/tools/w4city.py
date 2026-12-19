"""World 4 compositor: the near cityscape (terrain strip, 16 px columns), the far skyline band, the searchlight beams (COLOR00 copper spans),
BOB objects, the chopper sprite and the HUD, rendered THROUGH the copper model: COLOR00 per line (+ beam spans), one 7-pen palette per PF2 band
(far lines 88-129, strip lines 130-255), fixed PF1 pens, sprite colours.
"""
import math, os
import numpy as np
from PIL import Image
import w4lib as L, w4bank as B

FAR_Y, FAR_H = L.FAR_Y, L.FAR_H
STRIP_Y, STRIP_H = L.STRIP_Y, L.STRIP_H
BANDS = [("far", FAR_Y, FAR_Y + FAR_H - 1, "far"), ("strip", STRIP_Y, STRIP_Y + STRIP_H - 1, "strip")]

_BANK = {}


def bank():
    if not _BANK:
        _BANK["tops"] = B.build_tops()
        _BANK["fills"] = B.build_fills()
    return _BANK["tops"], _BANK["fills"]


# ------------------------------------------------------------------------------------------------ the strip
class City:
    """A map is a list of segments laid left to right, 16 px per column:
        ("tower", n, roof_row, furniture)   building n columns wide (n >= 2), parapet top at strip row `roof_row`; furniture = {col: top name}
        ("shed", n, roof_row)               dock shed, sawtooth roof
        ("cont", n, rows)                   container stack, `rows` of boxes high (each 9 rows)
        ("street", n)                       alley or road, lamps every 5th column
        ("water", n)                        harbour (quays are added by the neighbours)
        ("ruin", n, roof_row, furniture)    gutted tower (mission 11)
    Rooftop pad beds and flat roofs are marked by furniture "pad_bed" / "roof_rail".
    The result is `strip` (126 x ncols*16 pens 0-7) plus per-column bookkeeping (`surface[col]`: strip row of the walkable top, `tops_used`, `fills_used`)."""

    def __init__(self, segs, seed=1):
        self.tops, self.fills = bank()
        self.segs = segs
        self.seed = seed
        self.ncols = sum((len(s[1]) if s[0] == "sea" else s[1]) for s in segs)
        self.strip = np.zeros((STRIP_H, self.ncols * 16), np.uint8)
        self.surface = [None] * self.ncols
        self.kind = [""] * self.ncols
        self.tops_used, self.fills_used = set(), set()
        self.topname = [""] * self.ncols
        self.fillname = getattr(self, "fillname", {})
        self.body_hist = []
        self.body_log = []
        self.buildings = []
        self._plain = {}
        self._build()

    def _body(self, col, burnt=False):
        """a body fill that is not one of the last three, and that does not make a column triple already seen in the last 20 bodies"""
        names = ["BURN0", "BURN1"] if burnt else ["B%d" % i for i in range(B.NBODY)]
        if burnt:
            cands = [n for n in names if n not in self.body_hist[-1:]] or names
        else:
            cands = [n for n in names if n not in self.body_hist[-3:]]
            log = self.body_log[-22:]
            ok = []
            for n in cands:
                tri = tuple(self.body_log[-2:]) + (n,)
                seen = any(tuple(log[j:j + 3]) == tri for j in range(len(log) - 2))
                big = tuple(self.body_log[-1:]) + (n,)
                seen2 = len(self.body_log) >= 1 and any(tuple(self.body_log[-13:][j:j + 2]) == big for j in range(len(self.body_log[-13:]) - 1))
                if len(self.body_log) < 2 or not (seen or seen2):
                    ok.append(n)
            cands = ok or cands or names
        n = cands[int(L.hash01(col, self.seed, 5) * len(cands)) % len(cands)]
        self.body_hist.append(n)
        if not burnt:
            self.body_log.append(n)
        return n

    def _put(self, col, top, fill, row):
        """top tile with its parapet row at `row`, the fill from the tile's bottom to row 125"""
        t = self.tops[top]
        f = self.fills[fill]
        x0 = col * 16
        r0 = row - B.SURF
        for y in range(B.TOP_H):
            yy = r0 + y
            if 0 <= yy < STRIP_H:
                m = t[y] > 0
                self.strip[yy, x0:x0 + 16][m] = t[y][m]
        yb = r0 + B.TOP_H
        if yb < STRIP_H:
            self.strip[yb:, x0:x0 + 16] = f[yb:]
        self.tops_used.add(top)
        self.topname[col] = top
        self.fills_used.add(fill)
        self.fillname[col] = fill
        self.surface[col] = row

    def _build(self):
        col = 0
        for s in self.segs:
            kind = s[0]
            n = len(s[1]) if kind == "sea" else s[1]
            if kind in ("tower", "ruin"):
                row = s[2]
                furn = s[3] if len(s) > 3 else {}
                # a setback: wide towers (5+ columns, roof row >= 30, no pad bed) often carry a taller inner block 6-12 rows higher
                stepped = (kind == "tower" and n >= 5 and row >= 30 and L.hash01(col, self.seed, 21) < 0.75)
                d = 6 + int(L.hash01(col, self.seed, 22) * 7)
                self.buildings.append((col, col + n - 1, row, stepped))
                for i in range(n):
                    burnt = kind == "ruin"
                    rrow = max(18, row - d) if (stepped and 1 <= i <= n - 2) else row
                    if stepped and i in (1, n - 2):
                        top, fill = ("cornerL", "EL%d" % (int(L.hash01(col, self.seed, 2) * 2))) if i == 1 else ("cornerR", "ER%d" % (int(L.hash01(col, self.seed, 3) * 2)))
                        self._put(col, top, fill, rrow)
                        self._plain[col] = True
                        self.kind[col] = kind
                        col += 1
                        continue
                    if i == 0:
                        top, fill = ("cornerL", "EL%d" % (int(L.hash01(col, self.seed, 2) * 2))) if not burnt else ("ruin_a", "BURN0")
                    elif i == n - 1:
                        top, fill = ("cornerR", "ER%d" % (int(L.hash01(col, self.seed, 3) * 2))) if not burnt else ("ruin_c", "BURN1")
                    else:
                        top = furn.get(i)
                        if top is None:
                            if burnt:
                                top = "ruin_b"
                            else:
                                # a roof never runs flat for more than two columns: furniture breaks it (no ruler-straight roofline)
                                furniture = ["flat_vent", "flat_ac", "flat_tank", "flat_stair", "flat_sign", "flat_vent", "flat_ac"]
                                plain = i >= 2 and all(furn.get(j) is None and self._plain.get(col - (i - j)) for j in (i - 1, i - 2))
                                if plain or L.hash01(col, self.seed, 4) < 0.45:
                                    top = furniture[int(L.hash01(col, self.seed, 6) * len(furniture)) % len(furniture)]
                                else:
                                    top = "flat"
                        fill = self._body(col, burnt)
                    if i in furn and i in (0, n - 1):
                        top = furn[i]
                    self._put(col, top, fill, rrow)
                    self._plain[col] = top in ("flat", "cornerL", "cornerR")
                    self.kind[col] = kind
                    col += 1
            elif kind == "shed":
                row = s[2]
                for i in range(n):
                    top = ("saw_a", "saw_b")[i % 2]
                    if i == 0:
                        self._put(col, "cornerL", "WARE", row)
                    elif i == n - 1:
                        self._put(col, "cornerR", "WARE", row)
                    else:
                        self._put(col, top, "WARE", row)
                    self.kind[col] = "shed"
                    col += 1
            elif kind == "cont":
                rows = s[2]
                row = B.GROUND_ROW - 9 * rows
                for i in range(n):
                    self._put(col, ("cont_a", "cont_b")[(col + i) % 2], "CONT", row)
                    self.kind[col] = "cont"
                    col += 1
            elif kind == "street":
                for i in range(n):
                    top = "street_lamp" if (i % 5 == 2) else "street"
                    self._put(col, top, self._body(col), B.GROUND_ROW)
                    self.kind[col] = "street"
                    col += 1
            elif kind == "water":
                boat = s[2] if len(s) > 2 else None
                i = 0
                while i < n:
                    if boat == "boat" and i == 1 and n >= 4:
                        self._put(col, "boat_a", "WATER", B.WATER_ROW)
                        self._put(col + 1, "boat_b", "WATER", B.WATER_ROW)
                        self.kind[col] = self.kind[col + 1] = "water"
                        col += 2; i += 2
                        continue
                    top = "water_a" if i % 2 == 0 else "water_b"
                    self._put(col, top, "WATER", B.WATER_ROW)
                    self.kind[col] = "water"
                    col += 1; i += 1
            elif kind == "sea":
                seq = s[1] if isinstance(s[1], str) else ""
                i = 0
                while i < len(seq):
                    ch = seq[i]
                    if ch == "B" and i + 1 < len(seq) and seq[i + 1] == "B":
                        self._put(col, "boat_a", "WATER", B.WATER_ROW); self._put(col + 1, "boat_b", "WATER", B.WATER_ROW)
                        self.kind[col] = self.kind[col + 1] = "water"
                        col += 2; i += 2
                        continue
                    if ch in "SsHT":
                        top, row = {"S": ("ship_bow", 92), "s": ("ship_deck", 86), "H": ("ship_bridge", 66), "T": ("ship_stern", 74)}[ch]
                        self._put(col, top, "SHIP", row)
                        self.kind[col] = "water"
                        col += 1; i += 1
                        continue
                    top = {"a": "water_a", "b": "water_b", "c": "water_c", "d": "water_d", "u": "buoy", "p": "pile", "P": "pier_a"}[ch]
                    self._put(col, top, "WATER", B.WATER_ROW)
                    self.kind[col] = "pier" if ch == "P" else "water"
                    col += 1; i += 1
            elif kind == "pier":
                for i in range(n):
                    self._put(col, "pier_a", "WATER", B.WATER_ROW)
                    self.kind[col] = "pier"
                    col += 1
            elif kind == "mid":        # a distant block down an alley: ("mid", n, roof_row)
                row = s[2]
                for i in range(n):
                    top = ["flat", "flat_ant", "flat_tank", "flat", "flat_vent"][int(L.hash01(col, self.seed, 9) * 5)]
                    if i == 0:
                        top = "cornerL"
                    elif i == n - 1:
                        top = "cornerR"
                    self._put(col, top, "MID", row)
                    self.kind[col] = "mid"
                    col += 1
            elif kind == "quayL":      # street -> harbour
                self._put(col, "quayL", "WATER", B.GROUND_ROW)
                self.kind[col] = "quay"
                col += 1
            elif kind == "quayR":      # harbour -> street
                self._put(col, "quayR", "WATER", B.GROUND_ROW)
                self.kind[col] = "quay"
                col += 1
            else:
                raise KeyError(kind)
        self.width = self.ncols * 16

    def surface_y(self, x0, x1):
        """screen line of the highest walkable surface under x0..x1 (the parapet top)"""
        c0, c1 = max(0, x0 // 16), min(self.ncols - 1, (x1 - 1) // 16)
        return L.STRIP_Y + min(self.surface[c] for c in range(c0, c1 + 1))


# ------------------------------------------------------------------------------------------------ the far skyline
# SPEC 14.36 / 14.37: the far skyline's vertical squash per mission (key as in make_world4_disk.MISSION_SPECS). A mission whose beams are on by default MUST have a number
# (the beams are COLOR00 behind the far city): M10 0.42 = variant A, first art line 112. M11 and M12 have no beams (STYLE-world4: "M11 and M12 have no beams"; main.c turns
# them on by default for mission index 0 only), so they stay None = the band as drawn, first art line 91; the number comes from the same beam-hiding measure as M10's
# (w4opt2mock.measure, aim about 8 % of the beam pixels hidden) the day a mission gets towers.
FAR_SQUASH = {"m10": 0.42, "m11": None, "m12": None}
FAR_FOOT = 38                                            # the band's last art row


def squash_band(band, k):
    """Vertical squash of the far band about its foot row (the foot stays dissolved in the haze). Output-driven: each destination row takes the source block it covers;
    a block with any art keeps the first pen from the top (roofs and left rims survive), a lit window pen 5-7 wins where blue noise (0.8) allows, an all-sky block
    stays sky. Pens are not changed, per column, so the 320 px loop seam is unchanged. Rows 0-2 and 39-41 stay empty."""
    out = np.zeros_like(band)
    n = int(math.ceil((FAR_FOOT - 3 + 1) * k))
    for d in range(FAR_FOOT, FAR_FOOT - n, -1):
        s_lo = max(3, FAR_FOOT - int(round((FAR_FOOT - d + 1) / k)) + 1)      # source rows s_lo..s_hi, inclusive
        s_hi = FAR_FOOT - int(round((FAR_FOOT - d) / k))
        blk = band[s_lo:s_hi + 1]
        for x in range(320):
            col = blk[:, x]
            nz = col[col > 0]
            if not nz.size:
                continue
            win = nz[nz >= 5]
            if win.size and L.bn(x, d) < 0.8:
                out[d, x] = int(win.max())
            else:
                body = nz[nz <= 4]
                out[d, x] = int(body[0]) if body.size else int(nz[0])
    out[:3] = 0
    out[39:] = 0
    return out


def far_band(M, raw_name="far_a_0", x_shift=0, rawdir=None, squash=None):
    """42 x 320 pens 1-7 from a Retro Diffusion skyline (generated with the far pens as input palette): sky cut out by a flood from the top (pens >= 4),
    the buildings kept pixel for pixel (windows become pens 5-7), re-lit one pen up with a lit left edge, the foot dissolved into the haze by blue noise
    from a wandering start row, rows 0-2 and 39-41 empty. `squash` (SPEC 14.36, variant A = FAR_SQUASH["m10"], 0.42) lowers the finished band about its foot row
    so that no beam crosses a tall skyline: same raw, same pens, same loop seam (the squash is per column); None leaves the band as it was."""
    rawdir = rawdir or L.RAW
    im = Image.open(os.path.join(rawdir, raw_name + ".png")).convert("RGB")
    px = im.load()
    pal = [L.rgb12(c) for c in L.M10["far"]]
    raw = np.zeros((64, 320), np.uint8)
    for y in range(64):
        for x in range(320):
            raw[y, x] = L.nearest(px[(x + x_shift) % 320, y], pal) + 1
    sky = np.zeros((64, 320), bool)
    stack = [(0, x) for x in range(320)]
    while stack:
        y, x = stack.pop()
        if y < 0 or y > 63 or sky[y, x] or raw[y, x] <= 3:
            continue
        sky[y, x] = True
        stack += [(y + 1, x), (y - 1, x), (y, (x + 1) % 320), (y, (x - 1) % 320)]
    land = ~sky
    tops = [int(np.nonzero(land[:, x])[0][0]) if land[:, x].any() else 64 for x in range(320)]
    first = max(0, min(tops) - 1)
    band = np.zeros((FAR_H, 320), np.uint8)
    rows = FAR_H - 5                                    # 37 rows (3 .. 39 is the foot's last row; rows 39-41 stay empty)
    last = 63
    src_rows = np.linspace(first, last, rows)
    for yb in range(rows):
        yr = int(round(src_rows[yb]))
        for x in range(320):
            if land[yr, x]:
                p = int(raw[yr, x])
                left = (not land[yr, x - 1]) or (yb > 0 and not land[int(round(src_rows[yb - 1])), x])
                if p <= 4:
                    q = min(4, p + 1)
                    if left:
                        q = min(4, q + 1)
                else:
                    q = p
                band[yb + 3, x] = q
    # foot: blue-noise dissolve from a wandering start row, lifting the pens toward the haze
    for x in range(320):
        r0 = 30 + 2.5 * math.sin(x * 2 * math.pi / 320 * 3 + 0.8) + 2.0 * math.sin(x * 2 * math.pi / 320 * 7 + 2.1)
        for y in range(26, 39):
            if band[y, x]:
                t = (y - r0) / (38 - r0)
                if t > 0:
                    keep = 1 - min(1.0, t * 1.1) ** 1.4
                    if L.bn(x, y) > keep:
                        band[y, x] = 0
                    elif band[y, x] <= 4:
                        band[y, x] = min(4, band[y, x] + int(t * 2.4))
    band[:3] = 0
    band[39:] = 0
    if squash:
        band = squash_band(band, squash)
    return band


# ------------------------------------------------------------------------------------------------ copper model
def color00(M):
    sky = L.grad3(M["sky_top"], M["sky_mid"], M["H"], STRIP_Y - L.HUD_END)
    val = L.grad12(M["H"], M["V"], STRIP_H)
    return list(L.HUD_BG) + [sky[y - L.HUD_END] if y < STRIP_Y else val[y - STRIP_Y] for y in range(L.HUD_END, 256)]


def blend12(c0, c1, a):
    ch = []
    for sh in (8, 4, 0):
        v0, v1 = (c0 >> sh) & 15, (c1 >> sh) & 15
        ch.append(int(round(v0 + (v1 - v0) * a)))
    return (ch[0] << 8) | (ch[1] << 4) | ch[2]


class Beam:
    """a searchlight beam from (hx, hy) (a head on a roof) aiming `ang` degrees from straight up (positive = right), `ln` lines long.
    The beam is drawn by the copper as COLOR00 spans (4-pixel granularity: WAIT x resolution) in two steps, a halo and a core, fading toward its end.
    `state`: "sweep" (cool white-blue), "lock" (warm white: it has found the chopper), `pool` = the ground footprint (a PF1 BOB) if it reaches the ground."""

    def __init__(self, hx, hy, ang, ln=96, w0=3.0, spread=7.0, state="sweep", strength=0.85):
        self.hx, self.hy, self.ang, self.ln, self.w0, self.spread, self.state, self.strength = hx, hy, ang, ln, w0, spread, state, strength

    def spans(self, M):
        """-> {line: [(x0, x1, colour12), ...]} halo first, core second (the copper order); edges quantised to 4 px"""
        out = {}
        c0 = color00(M)
        cs = M["beam"]
        core, halo = cs
        if self.state == "lock":
            core, halo = blend12(core, 0xFFF, 0.5), blend12(halo, 0xFE9, 0.55)
        t = math.tan(math.radians(self.ang))
        for k in range(self.ln):
            y = self.hy - k
            if y < L.HUD_END + 1:
                break
            cx = self.hx + k * t
            hw = self.w0 + k * math.tan(math.radians(self.spread)) * 0.5
            fade = max(0.0, 1.0 - (k / float(self.ln)) ** 1.6)
            a = self.strength * fade
            if a < 0.12:
                break
            base = c0[y]
            hc = blend12(base, halo, min(1, a * 0.55))
            cc = blend12(base, core, min(1, a))
            def q(v):
                return int(round(v / 4.0)) * 4
            st = 2.0 if (y % 2) else 0.0        # staggered edges: odd lines sit half a copper step over, so the 4 px stairs read as 2 px
            hl, hr = q(cx - hw - 6 + st), q(cx + hw + 6 + st)
            cl, cr = q(cx - hw + st), q(cx + hw + st)
            if cr <= cl:
                cr = cl + 4
            out[y] = [(hl, hr, hc), (cl, cr, cc)]
        return out


def render(M, pf2, pf1, spr_rgb, spr_mask, hud_img=None, hud_mask=None, beams=(), wisps=()):
    c0 = color00(M)
    img = np.zeros((256, 320, 3), np.uint8)
    for y in range(256):
        img[y, :] = L.rgb12(c0[y])
    for b in beams:
        for y, spans in b.spans(M).items():
            for (x0, x1, c) in spans:
                x0, x1 = max(0, x0), min(320, x1)
                if x1 > x0:
                    img[y, x0:x1] = L.rgb12(c)
    for (wx, wy, wl, seed) in wisps:
        draw_wisp(img, M, wx, wy, wl, seed)
    for y in range(256):
        band = None
        for i, (nm, y0, y1, key) in enumerate(BANDS):
            if y0 <= y <= y1:
                band = i
        row = pf2[y]
        m = row > 0
        if not m.any():
            continue
        assert band is not None, "PF2 pixel on line %d outside every band" % y
        lut = np.array([(0, 0, 0)] + [L.rgb12(c) for c in M[BANDS[band][3]]], np.uint8)
        img[y][m] = lut[row[m]]
    m1 = pf1 > 0
    lut1 = np.array([(0, 0, 0)] + [L.rgb12(c) for c in L.PF1], np.uint8)
    img[m1] = lut1[pf1[m1]]
    if spr_mask is not None:
        img[spr_mask] = spr_rgb[spr_mask]
    if hud_mask is not None:
        img[hud_mask] = hud_img[hud_mask]
    return img


def wisp_colours(M):
    """the three sprite colours of the haze wisps (sprites 6 and 7 share colours 29-31): light top, body, dark underside, per mission"""
    return M["wisp"]


def wisp_shape(wl, seed):
    """8 rows of a ragged lens, <= 64 px (four 16 px sprites 4-7 side by side): -> list of (row, x0, x1, pen) pen 1 light, 2 body, 3 dark"""
    out = []
    prof = (0.35, 0.65, 0.90, 1.0, 1.0, 0.90, 0.65, 0.35)
    pens = (1, 1, 1, 2, 2, 2, 3, 3)
    for r in range(8):
        w = int(wl * prof[r] * (0.85 + 0.3 * L.hash01(seed, r, 1)))
        x0 = (wl - w) // 2 + int((L.hash01(seed, r, 2) - 0.5) * 8)
        out.append((r, max(0, x0), min(64, x0 + w), pens[r]))
    return out


def draw_wisp(img, M, wx, wy, wl, seed):
    cols = [L.rgb12(c) for c in wisp_colours(M)]
    for (r, x0, x1, pen) in wisp_shape(wl, seed):
        y = wy + r
        for x in range(x0, x1):
            xx = wx + x
            # ragged ends: blue noise eats the last two pixels
            if (x < x0 + 4 or x > x1 - 5) and L.bn(xx, y) < 0.55:
                continue
            if 0 <= xx < 320 and 24 <= y < 256:
                img[y, xx] = cols[pen - 1]


HAZE_WISPS = [(60, 100, 56, 1), (215, 118, 48, 2), (10, 140, 64, 3), (150, 160, 52, 4)]


def wisps_at(cam, spec=None):
    """four wisps drifting at 1/8 of the camera (sprite channels 6 and 7 re-positioned by the copper between them: lines 104, 121, 142, 163)"""
    out = []
    for (bx, y, ln, sd) in (spec or HAZE_WISPS):
        x = (bx - cam // 8 + 64) % 384 - 64
        out.append((x, y, ln, sd))
    return out


# ---- beam design rule (round 3): the copper grid is 4 px, staggered to 2 px; a beam edge moves tan(angle) px a line, so a stair step lasts 2 / tan(angle) lines
BEAM_MIN_DEG, BEAM_MAX_DEG = 20.0, 70.0


def beam_stair_run(angle_deg):
    """lines one 2 px stair step of a staggered beam edge lasts at this angle from vertical"""
    t = math.tan(math.radians(abs(angle_deg)))
    return 99.0 if t < 1e-6 else 2.0 / t


def beam_angle_ok(angle_deg):
    return BEAM_MIN_DEG <= abs(angle_deg) <= BEAM_MAX_DEG
