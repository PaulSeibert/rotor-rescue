"""World 3 compositor: builds the layers (ceiling strip, far range, terrain strip, BOBs, chopper, HUD) and composes a 320 x 256 frame
for a mission at a camera offset with the real per-layer speeds (far /4, strips 1:1) and per-line palettes (copper model)."""
import os, math
import numpy as np
from PIL import Image
import w3lib as L, w3tiles as T, w3bobs as BO, w3bobs2 as B2

# ------------------------------------------------------------------------------------------------ terrain strip
SLOPE_CLASSES = [-44, -28, -16, -9, -4, 0, 4, 9, 16, 28, 44]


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

    def _fill(self, fam, c):
        opts = [f for f in self.fills if f[0] == fam]
        return opts[int(L.hash01(c, self.seed, 7) * len(opts)) % len(opts)][2]

    def _raster(self):
        W = self.ncols * 16
        a = np.zeros((L.STRIP_H, W), np.uint8)
        self.top = np.full(W, L.STRIP_Y + L.STRIP_H, int)           # first rock line per world column
        prev = 0
        for c, col in enumerate(self.cols):
            t = col["tile"]; arr = t["arr"]
            r0 = col["Y"] - L.STRIP_Y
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
            fill = self._fill(fam, c)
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
def layer_pixels(img, tag, y0, strip, pal, cam, speed_div, band_id, wrap=None):
    h, w = strip.shape
    for r in range(h):
        y = y0 + r
        if not (L.HUD_END <= y < 256):
            continue
        xs = (np.arange(320) + cam // speed_div)
        xs = xs % wrap if wrap else xs
        row = strip[r][xs]
        m = row > 0
        lut = np.array([(0, 0, 0)] + [L.rgb12(c) for c in pal], np.uint8)
        img[y][m] = lut[row[m]]
        tag[y][m] = band_id * 8 + row[m]


def compose(M, cam, terrain, ceiling=None, far=None, objects=(), chopper=None, hud_text=True, flakes_n=0, wisps=True, bob_layer=True):
    """-> (RGB uint8 256 x 320, tag int [256][320]: band*8+pen, 0 = backdrop; band 1 ceiling, 2 far, 3 strip, 4 BOB, 5 sprite)"""
    img = np.zeros((256, 320, 3), np.uint8)
    tag = np.zeros((256, 320), np.int32)
    sky = L.grad12(M["sky_top"], M["H"], L.STRIP_Y - L.HUD_END)
    val = L.grad12(M["H"], M["V"], L.STRIP_H)
    for y in range(L.HUD_END, 256):
        c = sky[y - L.HUD_END] if y < L.STRIP_Y else val[y - L.STRIP_Y]
        img[y, :] = L.rgb12(c)
    if wisps:
        for i, (yy, xx, ln) in enumerate([(30, 70, 12), (36, 250, 10), (52, 150, 9)]):
            if ceiling is None or yy < L.CEIL_Y:
                for k in range(ln):
                    img[yy, (xx + k - cam // 8) % 320] = L.rgb12(M["dots"][1] if 3 < k < ln - 3 else M["dots"][0])
    if ceiling is not None:
        layer_pixels(img, tag, L.CEIL_Y, ceiling.strip, M["ceil"], cam, 1, 1)
    if far is not None:
        layer_pixels(img, tag, L.FAR_Y, far, M["far"], cam, 4, 2, wrap=320)
    layer_pixels(img, tag, L.STRIP_Y, terrain.strip, M["strip"], cam, 1, 3)
    # PF1 BOBs
    rgba = np.zeros((256, 320, 4), np.uint8)
    for ob in objects:
        draw_object(rgba, tag, ob, terrain, cam)
    if flakes_n:
        for (x, y, s) in BO.flakes(1009, flakes_n):
            for k in range(s):
                xx, yy = (x - cam // 1 // 7 * 0 + k * -1) % 320, y + k
                if yy < 256:
                    rgba[yy, xx] = (*L.rgb12(0xFEC), 255)
                    if s == 3 and k == 1:
                        rgba[yy, (xx + 1) % 320] = (*L.rgb12(0xFEC), 255)
    m = rgba[..., 3] > 0
    img[m] = rgba[..., :3][m]
    tag[m] = 4 * 8 + 1
    if chopper is not None:
        cx, cy, left = chopper
        spr = BO.chopper(left)
        h, w = spr.shape[:2]
        for y in range(h):
            for x in range(w):
                if spr[y, x, 3] and 0 <= cy + y < 256 and 0 <= cx + x < 320:
                    img[cy + y, cx + x] = spr[y, x, :3]
                    tag[cy + y, cx + x] = 5 * 8 + 1
    if hud_text:
        L.hud(img, "SAVED 00 ABOARD 00 LOST 00 SCORE 000000", ("HELI 3", "SKILL 3"),
              route=[(120 + 14 * i, 0x69B if i != 4 else 0xFC3) for i in range(11)])
    return img, tag


def draw_object(rgba, tag, ob, terrain, cam):
    kind = ob["kind"]
    wx = ob["x"]
    pens = None
    if kind == "pad":
        pens = BO.pad(ob["w"])
    elif kind == "lodge":
        st = ob.get("state", "open" if ob.get("open") else "closed")
        pens = {"closed": lambda: BO.lodge(False), "open": lambda: BO.lodge(True), "shot": B2.lodge_shot,
                "burn0": lambda: B2.lodge_burn(0), "burn1": lambda: B2.lodge_burn(1)}[st]()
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
    px = BO.rgba_from_pens(pens)
    for y in range(h):
        for x in range(w):
            if pens[y, x] and 0 <= y0 + y < 256 and 0 <= x0 + x < 320:
                rgba[y0 + y, x0 + x] = px[y, x]
