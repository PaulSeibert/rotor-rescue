"""World 3 compositor: builds the layers (ceiling strip, far range, terrain strip, BOBs, chopper, HUD) and composes a 320 x 256 frame
for a mission at a camera offset with the real per-layer speeds (far /4, strips 1:1) and per-line palettes (copper model)."""
import os, math
import numpy as np
from PIL import Image
import w3lib as L, w3tiles as T, w3bobs as BO, w3bobs2 as B2

# ------------------------------------------------------------------------------------------------ terrain strip
SLOPE_CLASSES = [-44, -28, -16, -9, -4, 0, 4, 9, 16, 28, 44]


def pick_fill_sequence(fams, seed, counts=None, first_col=0):
    """Round 3: the neighbour-aware, position-hashed fill picker. fams: the flank family of every column ('L', 'R', 'F', 'LR', 'RL');
    -> list of variant numbers (0..counts[fam]-1), one per column.
    Rules, strictest first (a rule is dropped only when it leaves no candidate): (1) never the previous column's variant; (2) the last 2k
    columns never form a square u u for k = 1..4 (so no AA, ABAB, ABCABC, ABCDABCD: the sequence is never periodic with a short period);
    (3) the last three columns (a triple) did not occur in the previous 20 columns (no repeat inside one 20-column screen); (4) not the
    variant two columns back either. Among the candidates left the choice is position-hashed: hash01(column, seed, 7). Deterministic."""
    counts = counts or {"L": 4, "R": 4, "F": 4, "LR": 2, "RL": 2}
    hist = []                              # tokens (fam, variant)
    out = []
    for c, fam in enumerate(fams):
        n = counts[fam]
        cands = list(range(n))

        def ok_level(v, lvl, hist=hist, fam=fam):
            tok = (fam, v)
            h = hist + [tok]
            if lvl <= 3 and hist and hist[-1] == tok:
                return False
            if lvl <= 2:
                for k in (1, 2, 3, 4):
                    if len(h) >= 2 * k and h[-k:] == h[-2 * k:-k]:
                        return False
            if lvl <= 1 and len(h) >= 3:
                tri = tuple(h[-3:])
                for j in range(max(0, len(h) - 23), len(h) - 3):
                    if tuple(h[j:j + 3]) == tri:
                        return False
            if lvl <= 0 and len(hist) >= 2 and hist[-2] == tok:
                return False
            return True

        def feasible(v):
            """the next column (same family) still has a candidate at level 1 after v (one step look-ahead: no dead ends)"""
            nxt = fams[c + 1] if c + 1 < len(fams) else None
            if nxt is None or nxt != fam:
                return True
            h2 = hist + [(fam, v)]
            return any(ok_level(u, 1, hist=h2, fam=fam) for u in range(counts[fam]))
        pool = []
        for lvl in (0, 1, 2, 3, 4):
            pool = [v for v in cands if ok_level(v, lvl) and (lvl > 1 or feasible(v))]
            if pool:
                break
        v = pool[int(L.hash01(c + first_col, seed, 7) * len(pool)) % len(pool)]
        hist.append((fam, v))
        out.append(v)
    return out


class Terrain:
    def __init__(self, M, pts, forced=None, ncols=80, seed=3, pines=False, snowline=None):
        self.M = M
        self.bank = T.build_bank()
        self.fills = T.build_fills()
        self.byname = {}
        for t in self.bank:
            self.byname.setdefault(t["name"], []).append(t)
        self.pts = pts
        self.forced = forced or {}
        self.ncols = ncols
        self.snowline = snowline if snowline is not None else M["snowline"]
        self.pines = pines
        self.seed = seed
        self.cols = []
        self._chain()
        self._raster()

    def target(self, x):
        p = self.pts
        if x <= p[0][0]:
            return p[0][1]
        for (x0, y0), (x1, y1) in zip(p, p[1:]):
            if x <= x1:
                return y0 + (y1 - y0) * (x - x0) / float(x1 - x0)
        return p[-1][1]

    def _tile(self, name, c):
        lst = self.byname[name]
        return lst[int(L.hash01(c, self.seed, 5) * len(lst)) % len(lst)]

    def _chain(self):
        yl = int(round(self.target(0)))
        prev_d = 0
        for c in range(self.ncols):
            f = self.forced.get(c)
            if f:
                tile = self._tile(f, c)
            else:
                want = self.target(16 * (c + 1))
                delta = yl - want
                best = min(SLOPE_CLASSES, key=lambda d: abs(d - delta) + (1.5 if d == 0 and abs(delta) > 3 else 0))
                if abs(delta) < 2.5:
                    best = 0
                while yl - best < L.SUMMIT_Y + 4 and best > -44:
                    best = SLOPE_CLASSES[SLOPE_CLASSES.index(best) - 1]
                while yl - best > L.GROUND_Y and best < 44:
                    best = SLOPE_CLASSES[SLOPE_CLASSES.index(best) + 1]
                snow = yl - max(best, 0) <= self.snowline
                nm = ("snow-" if snow else "rock-") + ("flat" if best == 0 else ("up%d" if best > 0 else "dn%d") % abs(best))
                if self.pines and not snow and abs(best) <= 4 and yl > 186 and L.hash01(c, self.seed, 9) < 0.55:
                    nm = "rock-" + ("pines3" if False else "") + ""
                    nm = {0: "rock-flat-pines3", 4: "rock-up4-pines2", -4: "rock-dn4-pines2"}[best]
                if nm not in self.byname:
                    nm = "rock-" + nm.split("-", 1)[1] if ("rock-" + nm.split("-", 1)[1]) in self.byname else "rock-flat"
                tile = self._tile(nm, c)
            Y = yl - tile["lrow"]
            deff = tile["lrow"] - tile["rrow"]
            self.cols.append(dict(tile=tile, Y=Y, yl=yl, yr=Y + tile["rrow"], d=deff))
            yl = Y + tile["rrow"]
            prev_d = deff

    def _families(self):
        """the flank family of every column (as the converter reads it): bench/spike/notch = F, else by the tile's slope; a lit-to-shade
        change across a ridge is LR, shade-to-lit across a valley RL"""
        fams = []
        prev = 0
        for c, col in enumerate(self.cols):
            t = col["tile"]
            d = col["d"]
            if t["name"].find("bench") >= 0 or t["name"].find("spike") >= 0 or t["name"].find("notch") >= 0:
                fam = "F"
            else:
                fam = "L" if d > 0 else "R" if d < 0 else "F"
            if prev > 0 and d < 0:
                fam = "LR"
            elif prev < 0 and d > 0:
                fam = "RL"
            prev = d if d != 0 else prev
            fams.append(fam)
        return fams

    def _raster(self):
        W = self.ncols * 16
        a = np.zeros((L.STRIP_H, W), np.uint8)
        self.top = np.full(W, L.STRIP_Y + L.STRIP_H, int)           # first rock line per world column
        fams = self._families()
        counts = {}
        for f in self.fills:
            counts[f[0]] = counts.get(f[0], 0) + 1
        picks = pick_fill_sequence(fams, self.seed, counts)
        self.fams, self.picks = fams, picks
        for c, col in enumerate(self.cols):
            t = col["tile"]; arr = t["arr"]
            r0 = col["Y"] - L.STRIP_Y
            fam = fams[c]
            opts = [i for i, f in enumerate(self.fills) if f[0] == fam]
            fi = opts[picks[c]]
            col["fam"], col["fi"] = fam, fi                          # fill table index of this column (the converter reads these)
            fill = self.fills[fi][2]
            rb = r0 + arr.shape[0]
            x0 = c * 16
            if rb < L.STRIP_H:
                a[rb:, x0:x0 + 16] = fill[rb:, :]
            for y in range(arr.shape[0]):
                yy = r0 + y
                if 0 <= yy < L.STRIP_H:
                    m = arr[y] > 0
                    a[yy, x0:x0 + 16][m] = arr[y][m]
        self.strip = a
        for x in range(W):
            nz = np.nonzero(a[:, x])[0]
            self.top[x] = L.STRIP_Y + (nz[0] if len(nz) else L.STRIP_H)

    def surface(self, x0, x1):
        return int(np.median(self.top[x0:x1]))


# ------------------------------------------------------------------------------------------------ ceiling strip
class Ceiling:
    """classes: cloud class per joint (0 thick, 1 medium, 2 thin); the rock stretch [rock_from, rock_to) is a tunnel roof: the cloud class
    is 1 at both ends and the rock level steps 0,1/2,...,1,0 (see w3tiles.ROCK_EXTRA)"""
    def __init__(self, classes, rock_from=None, rock_to=None, ncols=80, seed=5):
        self.bank = T.build_ceil_bank()
        self.by = {t["name"]: t for t in self.bank}
        cls = [classes[i % len(classes)] for i in range(ncols + 1)]
        levels = [0] * (ncols + 1)
        if rock_from is not None:
            cls[rock_from] = 1
            cls[rock_to] = 1
            for cc in (rock_from, rock_to):                    # keep every joint's neighbour one class away (a tile exists for it)
                for nb in (cc - 1, cc + 1):
                    if 0 <= nb <= ncols:
                        cls[nb] = max(0, min(2, cls[nb]))
            for c in range(rock_from + 1, rock_to):
                levels[c] = 1 if (L.hash01(c, seed, 2) < 0.55 or c in (rock_from + 1, rock_to - 1)) else 2
        a = np.zeros((L.CEIL_H, ncols * 16), np.uint8)
        self.names = []
        for c in range(ncols):
            if levels[c] or levels[c + 1]:
                key = "rock-%d%d" % (levels[c], levels[c + 1])
                if key in ("rock-11", "rock-22") and L.hash01(c, seed, 4) < 0.5:
                    key += "b"
            else:
                key = "cloud-%d%d" % (cls[c], cls[c + 1])
                opts = [key] + [key + v for v in "bc" if key + v in self.by]
                key = opts[int(L.hash01(c, seed, 4) * len(opts)) % len(opts)]
            self.names.append(key)
            a[:, c * 16:c * 16 + 16] = self.by[key]["arr"]
        self.strip = a


# ------------------------------------------------------------------------------------------------ far range
def far_band(M, raw_name="far_a_1.png", rawdir=L.RAW):
    """42 x 320 pens 1-7 from the Retro Diffusion silhouette (generated with the M7 far palette): sky cut out, squashed to the band height,
    re-lit (lifted, lit on left edges, shade on right), foot dissolved into the haze by blue noise on a wandering start row,
    pointed apexes (no flat tops), rows 0-2 and 39-41 empty."""
    im = Image.open(os.path.join(rawdir, raw_name)).convert("RGBA")
    pal = [L.rgb12(c) for c in L.MISSIONS[0]["far"]]
    raw = np.zeros((64, 320), np.uint8)
    px = im.load()
    for y in range(64):
        for x in range(320):
            raw[y, x] = L.nearest(px[x, y][:3], pal) + 1
    land = raw <= 4
    # flood the light pens from the top: everything reachable is sky (clouds and snow tips are re-made below)
    sky = np.zeros((64, 320), bool)
    stack = [(0, x) for x in range(320)]
    while stack:
        y, x = stack.pop()
        if y < 0 or y > 63 or sky[y, x] or raw[y, x] <= 4:
            continue
        sky[y, x] = True
        stack += [(y + 1, x), (y - 1, x), (y, (x + 1) % 320), (y, (x - 1) % 320)]
    land = ~sky
    first = min(int(np.nonzero(land[:, x])[0][0]) if land[:, x].any() else 64 for x in range(320))
    band = np.zeros((L.FAR_H, 320), np.uint8)
    n = 36
    src_rows = np.linspace(first, 62, n)
    for yb in range(n):
        yr = int(round(src_rows[yb]))
        for x in range(320):
            if land[yr, x]:
                p = raw[yr, x]
                q = min(5, p + 1)
                left = (x == 0 or not land[yr, x - 1]) or (yb > 0 and not land[int(round(src_rows[yb - 1])), x])
                right = (x < 319 and not land[yr, x + 1])
                if left and q < 6:
                    q = min(6, q + 1)
                elif right:
                    q = max(2, q - 1)
                band[yb + 3, x] = q
    # carve flat tops into apexes
    tops = np.array([next((y for y in range(L.FAR_H) if band[y, x]), L.FAR_H) for x in range(320)])
    x = 0
    while x < 320:
        if tops[x] < 36:
            x1 = x
            while x1 + 1 < 320 and abs(tops[x1 + 1] - tops[x]) <= 1:
                x1 += 1
            if x1 - x + 1 >= 5:
                cx = (x + x1) / 2.0; tmin = tops[x:x1 + 1].min()
                for xx in range(x, x1 + 1):
                    lim = tmin + int(round(1.15 * abs(xx - cx))) - 1
                    band[:max(0, lim), xx] = 0
            x = x1 + 1
        else:
            x += 1
    # haze foot: dissolve with blue noise from a wandering start row, lift pens toward the haze by up to 2
    for x in range(320):
        r0 = 30 + 2.5 * math.sin(x * 2 * math.pi / 320 * 3 + 0.8) + 2.0 * math.sin(x * 2 * math.pi / 320 * 7 + 2.1)
        for y in range(26, 39):
            if band[y, x]:
                t = (y - r0) / (38 - r0)
                if t > 0:
                    keep = 1 - min(1.0, t * 1.1) ** 1.4
                    if L.bn(x, y) > keep:
                        band[y, x] = 0
                    else:
                        band[y, x] = min(6, band[y, x] + int(t * 2.4))
    band[:3] = 0
    band[39:] = 0
    return band


# ------------------------------------------------------------------------------------------------ compose
def layer_pixels(pf2, tag, y0, strip, cam, speed_div, band_id, wrap=None):
    """a band's strip scrolled by the camera into the PF2 index plane (pens 1-7); the pens meet their palette only in the copper render"""
    h, w = strip.shape
    for r in range(h):
        y = y0 + r
        if not (L.HUD_END <= y < 256):
            continue
        xs = (np.arange(320) + cam // speed_div)
        xs = xs % wrap if wrap else xs
        row = strip[r][xs]
        m = row > 0
        pf2[y][m] = row[m]
        tag[y][m] = band_id * 8 + row[m]


def compose_planes(M, cam, terrain, ceiling=None, far=None, objects=(), chopper=None, hud_text=True, flakes_n=0, wisps=True):
    """-> dict(pf2, pf1, spr_rgb, spr_mask, hud_img, tag): the index planes of the frame (see w3copper)"""
    pf2 = np.zeros((256, 320), np.uint8)
    pf1 = np.zeros((256, 320), np.uint8)
    tag = np.zeros((256, 320), np.int32)
    wisp = np.zeros((256, 320), np.uint8)          # sky wisps: sprite channel 6 pixels (3 colours), drawn over COLOR00
    wisp_rgb = np.zeros((256, 320, 3), np.uint8)
    if wisps:
        for i, (yy, xx, ln) in enumerate([(30, 70, 12), (36, 250, 10), (52, 150, 9)]):
            if ceiling is None or yy < L.CEIL_Y:
                for k in range(ln):
                    wisp[yy, (xx + k - cam // 8) % 320] = 1
                    wisp_rgb[yy, (xx + k - cam // 8) % 320] = L.rgb12(M["dots"][1] if 3 < k < ln - 3 else M["dots"][0])
    if ceiling is not None:
        layer_pixels(pf2, tag, L.CEIL_Y, ceiling.strip, cam, 1, 1)
    if far is not None:
        layer_pixels(pf2, tag, L.FAR_Y, far, cam, 4, 2, wrap=320)
    layer_pixels(pf2, tag, L.STRIP_Y, terrain.strip, cam, 1, 3)
    for ob in objects:
        draw_object(pf1, tag, ob, terrain, cam)
    if flakes_n:
        for (x, y, s_) in BO.flakes(1009, flakes_n):
            for k in range(s_):
                xx, yy = (x - k) % 320, y + k
                if yy < 256:
                    pf1[yy, xx] = 4
                    if s_ == 3 and k == 1:
                        pf1[yy, (xx + 1) % 320] = 4
    m = pf1 > 0
    tag[m] = 4 * 8 + 1
    spr_rgb = wisp_rgb.copy()
    spr_mask = wisp > 0
    if chopper is not None:
        cx, cy, left = chopper
        spr = BO.chopper(left)
        h, w = spr.shape[:2]
        for y in range(h):
            for x in range(w):
                if spr[y, x, 3] and 0 <= cy + y < 256 and 0 <= cx + x < 320:
                    spr_rgb[cy + y, cx + x] = spr[y, x, :3]
                    spr_mask[cy + y, cx + x] = True
                    tag[cy + y, cx + x] = 5 * 8 + 1
    hud_img = np.zeros((256, 320, 3), np.uint8)
    hud_mask = np.zeros((256, 320), bool)
    if hud_text:
        L.hud(hud_img, "SAVED 00 ABOARD 00 LOST 00 SCORE 000000", ("HELI 3", "SKILL 3"),
              route=[(120 + 14 * i, 0x69B if i != 4 else 0xFC3) for i in range(11)])
        hud_mask[:L.HUD_END] = True
    return dict(pf2=pf2, pf1=pf1, spr_rgb=spr_rgb, spr_mask=spr_mask, hud_img=hud_img, hud_mask=hud_mask, tag=tag)


def compose(M, cam, terrain, ceiling=None, far=None, objects=(), chopper=None, hud_text=True, flakes_n=0, wisps=True, bob_layer=True):
    """-> (RGB uint8 256 x 320 rendered THROUGH the band table (w3copper), tag int [256][320]: band*8+pen, 0 = backdrop;
    band 1 ceiling, 2 far, 3 strip, 4 BOB, 5 sprite)"""
    import w3copper as CP
    pl = compose_planes(M, cam, terrain, ceiling, far, objects, chopper, hud_text, flakes_n, wisps)
    img = CP.render(M, pl["pf2"], pl["pf1"], pl["spr_rgb"], pl["spr_mask"], pl["hud_img"], pl["hud_mask"] if hud_text else None)
    return img, pl["tag"]


def draw_object(pf1, tag, ob, terrain, cam):
    kind = ob["kind"]
    wx = ob["x"]
    pens = None
    if kind == "pad":
        pens = BO.pad(ob["w"])
    elif kind == "lodge":
        st = ob.get("state", "open" if ob.get("open") else "closed")
        pens = {"closed": lambda: BO.lodge(False), "open": lambda: BO.lodge(True), "shot": B2.lodge_shot,
                "burn0": lambda: B2.lodge_burn(0), "burn1": lambda: B2.lodge_burn(0)}[st]()
    elif kind == "nest":
        pens = BO.aa_nest(ob.get("frame", 0))
    elif kind == "portal":
        pens = B2.portal2()
    elif kind == "flag":
        pens = B2.cairn_flag(ob.get("frame", 0))
    elif kind == "windsock":
        pens = BO.shared("windsock")[ob.get("frame", 0)]
    elif kind == "radar":
        pens = BO.shared("radar")[ob.get("frame", 0)]
    elif kind == "people":
        fr = BO.shared("hostage")
        pens = np.zeros((12, 16 * 3 - 4), np.uint8)
        for i, fi in enumerate(ob.get("frames", (3, 0, 4))):
            p = fr[fi]
            pens[:, i * 14:i * 14 + 16][p > 0] = p[p > 0]
    elif kind == "heli":
        face = "left" if ob.get("flip") else "right"
        pens = B2.enemy_heli_hit(ob.get("rotor", 0), face) if ob.get("hit") else B2.enemy_heli(ob.get("rotor", 0), ob.get("tell", False), face)
    elif kind == "rope":
        # the REAL winch art of world 2 (art/world3/ref = branch w2-art-cd): ladder frame 1 hangs from the skid hook-up (BOB top-left =
        # chopper x + 12, y + 17), the climber sits at ladder_x + 3 - 7 (ladder frames); canvas origin is 8 px left of the ladder
        rope = B2.winch("winch_rope")[ob.get("frame", 1)]
        man = B2.winch("man_climb")[ob.get("climb", 0)]
        cv = np.zeros((40, 16), np.uint8)
        cv[:, 8:16] = rope[:, :8]
        my = ob.get("man_y", 24)
        sub = cv[my:my + man.shape[0], 4:4 + man.shape[1]]
        m_ = man[:sub.shape[0], :sub.shape[1]] > 0
        sub[m_] = man[:sub.shape[0], :sub.shape[1]][m_]
        pens = cv
        wx = wx - 8
        ob = dict(ob); ob["y"] = ob["y0"]
    h, w = pens.shape
    x0 = wx - cam
    if "y" in ob:
        y0 = ob["y"]
    else:
        y0 = terrain.surface(max(0, wx + 4), wx + w - 4) - h + ob.get("sink", 0)
    for y in range(h):
        for x in range(w):
            if pens[y, x] and 0 <= y0 + y < 256 and 0 <= x0 + x < 320:
                pf1[y0 + y, x0 + x] = pens[y, x]
