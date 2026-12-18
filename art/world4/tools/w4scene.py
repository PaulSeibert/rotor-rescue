"""World 4 scenes: compose the mock-up screens (320 x 256 true size) through the copper model, and the mission card."""
import math
import numpy as np
from PIL import Image
import w4lib as L, w4bank as B, w4city as C, w4bobs as BO, w4bobs2 as B2, w4bobs3 as B3

FLASH = {}                      # chopper colours when lit (sprite colours swapped: +55 % toward white, 12 bit)


def lit_chopper(left=False):
    rgba = BO.chopper(left).copy()
    for y in range(rgba.shape[0]):
        for x in range(rgba.shape[1]):
            if rgba[y, x, 3]:
                r, g, b = [int(v) for v in rgba[y, x, :3]]
                r = r + (255 - r) * 0.55
                g = g + (255 - g) * 0.55
                b = b + (255 - b) * 0.55
                c12 = L.to12((int(r), int(g), int(b)))
                rgba[y, x, :3] = L.rgb12(c12)
    return rgba


def far_plane(M, raw="far_a_0", shift=0, squash=None):
    return C.far_band(M, raw, shift, squash=squash)


def blit(plane, arr, x, y):
    h, w = arr.shape
    for yy in range(h):
        py = y + yy
        if not (0 <= py < 256):
            continue
        for xx in range(w):
            px = x + xx
            if arr[yy, xx] and 0 <= px < 320:
                plane[py, px] = arr[yy, xx]


def compose_planes(M, cam, city, far, objects=(), chopper=None, beams=(), hud_text=True, line1=None):
    pf2 = np.zeros((256, 320), np.uint8)
    pf1 = np.zeros((256, 320), np.uint8)
    tag = np.zeros((256, 320), np.int32)
    for r in range(far.shape[0]):
        y = L.FAR_Y + r
        xs = (np.arange(320) + cam // 4) % 320
        row = far[r][xs]
        m = row > 0
        pf2[y][m] = row[m]
        tag[y][m] = 1 * 8 + row[m]
    for r in range(C.STRIP_H):
        y = L.STRIP_Y + r
        row = city.strip[r][np.arange(320) + cam]
        m = row > 0
        pf2[y][m] = row[m]
        tag[y][m] = 2 * 8 + row[m]
    for ob in objects:
        arr = ob["arr"]
        if ob.get("flip"):
            arr = arr[:, ::-1]
        blit(pf1, arr, ob["x"] - cam, ob["y"])
    m = pf1 > 0
    tag[m] = 3 * 8 + 1
    spr_rgb = np.zeros((256, 320, 3), np.uint8)
    spr_mask = np.zeros((256, 320), bool)
    if chopper is not None:
        cx, cy, left, lit = chopper
        spr = lit_chopper(left) if lit else BO.chopper(left)
        h, w = spr.shape[:2]
        for y in range(h):
            for x in range(w):
                if spr[y, x, 3] and 0 <= cy + y < 256 and 0 <= cx + x < 320:
                    spr_rgb[cy + y, cx + x] = spr[y, x, :3]
                    spr_mask[cy + y, cx + x] = True
                    tag[cy + y, cx + x] = 4 * 8 + 1
    hud_img = np.zeros((256, 320, 3), np.uint8)
    hud_mask = np.zeros((256, 320), bool)
    if hud_text:
        L.hud(hud_img, line1 or "SAVED 00 ABOARD 00 LOST 00 SCORE 000000", ("HELI 3", "SKILL 3"),
              route=[(120 + 14 * i, 0x69B if i != 4 else 0xFC3) for i in range(11)])
        hud_mask[:L.HUD_END] = True
    return dict(pf2=pf2, pf1=pf1, spr_rgb=spr_rgb, spr_mask=spr_mask, hud_img=hud_img, hud_mask=hud_mask, tag=tag, beams=list(beams))


def compose(M, cam, city, far, objects=(), chopper=None, beams=(), hud_text=True, line1=None, wisps=True):
    pl = compose_planes(M, cam, city, far, objects, chopper, beams, hud_text, line1)
    img = C.render(M, pl["pf2"], pl["pf1"], pl["spr_rgb"], pl["spr_mask"], pl["hud_img"], pl["hud_mask"] if hud_text else None, beams, C.wisps_at(cam) if wisps else ())
    return img, pl


def ob(arr, x, y, **kw):
    d = dict(arr=arr, x=x, y=y)
    d.update(kw)
    return d


def on_roof(city, arr, x, dx=0, sink=0):
    """a BOB standing on the roof under it: bottom row on the parapet row"""
    h, w = arr.shape
    y = city.surface_y(x + 2, x + w - 2) - h + sink
    return ob(arr, x, y)


def people(n=3, spacing=14, frames=(3, 0, 4, 1, 3, 4)):
    fr = BO.shared("hostage")
    pens = np.zeros((12, 16 + spacing * (n - 1)), np.uint8)
    for i in range(n):
        p = fr[frames[i % len(frames)]]
        sub = pens[:, i * spacing:i * spacing + 16]
        sub[p > 0] = p[p > 0]
    return pens


def rope(frame=1, climb=0, man_y=22):
    rp = B2.winch("winch_rope")[frame]
    man = B2.winch("man_climb")[climb]
    cv = np.zeros((40, 16), np.uint8)
    cv[:, 8:16] = rp[:, :8]
    sub = cv[man_y:man_y + man.shape[0], 4:4 + man.shape[1]]
    m_ = man[:sub.shape[0], :sub.shape[1]] > 0
    sub[m_] = man[:sub.shape[0], :sub.shape[1]][m_]
    return cv


# ------------------------------------------------------------------------------------------------ the maps
def map_m10():
    """Night Docks (3584 px = 224 columns in the game; the mock-up maps are the stretch that carries the scenes). A district boundary runs
    harbour -> docks -> sheds -> towers; roads (street columns) and the quay's bollards cross every boundary."""
    return [("water", 4), ("quayL", 1), ("cont", 3, 2), ("street", 1), ("cont", 2, 3), ("street", 2), ("shed", 6, 78), ("street", 1),
            ("shed", 4, 70), ("street", 1), ("mid", 1, 68), ("tower", 3, 40, {1: "flat_vent"}), ("mid", 1, 72),
            ("tower", 5, 20, {2: "flat_ant", 3: "flat_tank"}), ("mid", 2, 56), ("tower", 4, 34, {1: "flat_stair"}),
            ("mid", 1, 60), ("tower", 6, 46, {1: "pad_bed", 2: "pad_bed", 3: "pad_bed", 4: "pad_bed"}), ("mid", 2, 62),
            ("tower", 4, 26, {1: "flat_ac", 2: "flat_sign"}), ("mid", 1, 70), ("tower", 5, 38, {}), ("mid", 3, 54), ("tower", 4, 22, {2: "flat_ant"}),
            ("mid", 2, 64), ("tower", 5, 44, {2: "flat_vent"}), ("mid", 2, 66)]


def map_m11():
    return [("tower", 4, 30, {1: "flat_ant"}), ("mid", 1, 66), ("ruin", 4, 46, {}), ("mid", 1, 70),
            ("tower", 3, 82, {1: "roof_rail", 2: "roof_rail"}), ("tower", 5, 24, {2: "flat_tank", 3: "flat_ac"}),
            ("mid", 1, 62), ("tower", 6, 50, {1: "pad_bed", 2: "pad_bed", 3: "pad_bed", 4: "pad_bed"}), ("mid", 1, 66),
            ("tower", 5, 22, {2: "flat_ant"}), ("mid", 2, 58), ("ruin", 3, 38, {}), ("mid", 2, 64), ("tower", 5, 30, {2: "flat_vent"}),
            ("mid", 2, 60), ("tower", 4, 40, {}), ("mid", 3, 64), ("tower", 5, 26, {2: "flat_stair"}), ("mid", 2, 62)]


def map_m12():
    return [("tower", 4, 26, {2: "flat_ant"}), ("mid", 1, 60), ("tower", 5, 44, {1: "flat_vent", 3: "flat_ac"}), ("mid", 1, 66),
            ("tower", 10, 78, {1: "pad_bed", 2: "pad_bed", 3: "pad_bed", 4: "pad_bed", 5: "pad_bed", 6: "pad_bed", 7: "pad_bed", 8: "pad_bed"}),
            ("mid", 1, 62), ("tower", 4, 32, {1: "flat_sign", 2: "flat_ac"}), ("mid", 1, 58), ("tower", 5, 20, {2: "flat_tank", 3: "flat_ant"}),
            ("mid", 2, 64), ("tower", 4, 40, {}), ("mid", 3, 60), ("tower", 5, 28, {2: "flat_stair"}), ("mid", 2, 66)]


def seg_table(segs):
    """-> [(index, kind, x0, x1, roof_row)] in world pixels"""
    out, x = [], 0
    for i, sg in enumerate(segs):
        n = len(sg[1]) if sg[0] == "sea" else sg[1]
        row = sg[2] if len(sg) > 2 and sg[0] in ("tower", "ruin", "shed", "mid") else None
        out.append((i, sg[0], x, x + n * 16, row))
        x += n * 16
    return out


def lit_chopper_colours():
    rgba = lit_chopper(False)
    return sorted({L.to12(tuple(int(v) for v in rgba[y, x, :3])) for y in range(rgba.shape[0]) for x in range(rgba.shape[1]) if rgba[y, x, 3]})
