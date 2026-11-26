"""python make_sheets.py [OUTDIR]: tile sheet, BOB sheet (3 moods), searchlight and fire states, silhouettes, palette sheet, scroll sheets, transitions, cards."""
import sys, os
import numpy as np
from PIL import Image
import w4lib as L, w4bank as B, w4city as C, w4bobs as BO, w4bobs2 as B2, w4bobs3 as B3, w4scene as S, w4scenes as SC, w4maps as MP

OUT = sys.argv[1] if len(sys.argv) > 1 else L.OUT
os.makedirs(OUT, exist_ok=True)
PF1_LUT = np.array([(0, 0, 0)] + [L.rgb12(c) for c in L.PF1], np.uint8)


def label(img, x, y, s):
    L.draw_text(img, x, y, s, [0xFFF] * 8)


def save(img, name, zooms=(1, 3)):
    im = Image.fromarray(img)
    for z in zooms:
        p = os.path.join(OUT, name + ("" if z == 1 else "-x%d" % z) + ".png")
        (im if z == 1 else L.zoom(im, z)).save(p)


# ------------------------------------------------------------------------------------------------ tile sheet
def tileset():
    tops, fills = C.bank()
    M = L.M10
    lut = np.array([(0, 0, 0)] + [L.rgb12(c) for c in M["strip"]], np.uint8)
    bg = np.array(L.rgb12(M["H"]), np.uint8)
    names_f = list(fills)
    names_t = list(tops)
    wcell = 16 * 3 + 6
    W = max(len(names_f), len(names_t)) * wcell + 8
    img = np.zeros((14 + 126 + 20 + 10 + 24 + 14 + 40 + 14, W, 3), np.uint8)
    img[:] = bg
    y0 = 12
    for i, n in enumerate(names_f):
        f = fills[n]
        for rep in range(3):
            rgb = lut[f]
            rgb[f == 0] = bg
            img[y0:y0 + 126, 4 + i * wcell + rep * 16:4 + i * wcell + rep * 16 + 16] = rgb
    y1 = y0 + 126 + 10
    for i, n in enumerate(names_t):
        t = tops[n]
        # a fill under the tile: a mid body (B1) or the water fill, so the join reads as in the strip
        fill = fills["WATER"] if n.startswith("water") or n.startswith("quay") else (fills["WARE"] if n.startswith("saw") else (fills["CONT"] if n.startswith("cont") else fills["B1"]))
        for rep in range(3):
            x = 4 + i * wcell + rep * 16
            for y in range(24):
                m = t[y] > 0
                row = np.zeros((16, 3), np.uint8)
                row[:] = bg
                row[m] = lut[t[y][m]]
                img[y1 + y, x:x + 16] = row
            for y in range(24, 24 + 40):
                f = fill[40 + y - 24]
                rgb = lut[f]
                rgb[f == 0] = bg
                img[y1 + y, x:x + 16] = rgb
    img = img[:y1 + 24 + 40 + 6]
    return img


# ------------------------------------------------------------------------------------------------ BOB sheet
def bob_items():
    return [("PENT", B3.penthouse("closed")), ("OPEN", B3.penthouse("open")), ("SHOT", B3.penthouse("shot")), ("BURN", B3.penthouse("burn")),
            ("SLBASE", B3.sl_base()), ("L", B3.sl_head(0)), ("UP", B3.sl_head(1)), ("R", B3.sl_head(2)), ("TELL", B3.sl_head(3)), ("DEAD", B3.sl_head(4)),
            ("CRANE", B3.crane()), ("FIRE1", B3.fire(1)), ("FIRE2", B3.fire(2)), ("FIRE3", B3.fire(3)), ("FIRE4", B3.fire(4)), ("SMOKE", B3.smoke_col()),
            ("FLARE", B3.flare()), ("POOL", B3.pool()), ("LOCK", B3.pool(True)), ("BEACON", B3.beacon(0)), ("BCN2", B3.beacon(1)),
            ("GUN0", B3.gunship(0)), ("GUN1", B3.gunship(1)), ("GUN2", B3.gunship(2)), ("GUN3", B3.gunship(3)),
            ("ROTOR", B3.gunship_rotor(0)), ("ROTOR2", B3.gunship_rotor(1)),
            ("HELI", B2.enemy_heli(0, False, "right")), ("HELI2", B2.enemy_heli(1, False, "right")), ("TELL", B2.enemy_heli(0, True, "right")),
            ("HIT", B2.enemy_heli_hit(0, "right")), ("NEST", BO.aa_nest(0)), ("NESTT", BO.aa_nest(1)), ("PAD48", BO.pad(48)), ("PAD96", BO.pad(96))]


def bobsheet(M):
    items = bob_items()
    Wd = 640
    pos, x, y, rowh = [], 4, 4, 0
    for n, a in items:
        h, w = a.shape
        cw = max(w, len(n) * 8) + 6
        if x + cw > Wd:
            x, y, rowh = 4, y + rowh + 4, 0
        pos.append((n, a, x, y))
        x += cw
        rowh = max(rowh, h + 10)
    Hh = y + rowh + 4
    img = np.zeros((Hh, Wd, 3), np.uint8)
    sky = L.grad3(M["sky_top"], M["sky_mid"], M["H"], Hh)
    for yy in range(Hh):
        img[yy] = L.rgb12(sky[yy])
    for n, a, x, y in pos:
        m = a > 0
        sub = img[y:y + a.shape[0], x:x + a.shape[1]]
        sub[m] = PF1_LUT[a][m]
        label(img, x, y + a.shape[0] + 1, n[:9])
    return img


# ------------------------------------------------------------------------------------------------ searchlight states
def fallback_beam(plane, hx, hy, ang, ln, w0=3.0, spread=5.0):
    """the fallback if the copper cannot take the beams: a PF1 wedge of cream pen-4 pixels, blue-noise stippled (dense at the core, thinning to the
    rim and with height); costs a BOB blit per frame instead of copper entries, but covers buildings"""
    t = np.tan(np.radians(ang))
    for k in range(ln):
        y = hy - k
        if y < 24:
            break
        cx = hx + k * t
        hw = w0 + k * np.tan(np.radians(spread)) * 0.5
        fade = max(0.0, 1.0 - (k / float(ln)) ** 1.5)
        for x in range(int(cx - hw - 3), int(cx + hw + 4)):
            if 0 <= x < 320:
                d = abs(x - cx) / (hw + 3)
                keep = (1 - d ** 1.6) * fade * 0.8
                if keep > 0 and L.bn(x, y) < keep:
                    plane[y, x] = 4


def states_sheet():
    """four searchlight moments on the M10 sky, the same tower: sweep, lock (warm beam, red lens, rim lamps), flare pop, shot dead; plus the PF1 fallback"""
    M = L.M10
    segs = [("shed", 6, 78)]
    panels = []
    for st in range(5):
        city = C.City([("mid", 1, 60), ("shed", 5, 78), ("mid", 1, 60), ("tower", 4, 40, {1: "flat_vent"}), ("mid", 14, 64)], seed=3)
        far = S.far_plane(M, "far_a_0", 20)
        sroof = L.STRIP_Y + 78
        sbx = 20 + 24
        objs = [S.ob(B3.sl_base(), sbx, sroof - 30 + 2)]
        h1x, h1y = SC.head_pos(sroof + 2, sbx)
        beams = []
        chop = (200, 70)
        lit = st in (1, 2)
        if st == 0:
            objs.append(S.ob(B3.sl_head(2), h1x, h1y))
            beams.append(C.Beam(h1x + 8, h1y + 5, 25, ln=110, state="sweep", strength=0.9))
        elif st == 1:
            objs.append(S.ob(B3.sl_head(3), h1x, h1y))
            ang = np.degrees(np.arctan2((chop[0] + 16) - (h1x + 8), (h1y + 5) - (chop[1] + 10)))
            beams.append(C.Beam(h1x + 8, h1y + 5, ang, ln=int(h1y - 40), state="lock", strength=0.95))
        elif st == 2:
            objs.append(S.ob(B3.sl_head(3), h1x, h1y))
            ang = np.degrees(np.arctan2((chop[0] + 16) - (h1x + 8), (h1y + 5) - (chop[1] + 10)))
            beams.append(C.Beam(h1x + 8, h1y + 5, ang, ln=int(h1y - 40), state="lock", strength=0.95))
            objs.append(S.ob(B3.flare(), chop[0] + 8, chop[1] - 22))
        elif st == 3:
            objs.append(S.ob(B3.sl_head(4), h1x, h1y))
        else:
            objs.append(S.ob(B3.sl_head(2), h1x, h1y))
        img, pl = S.compose(M, 0, city, far, objs, (chop[0], chop[1], False, lit) if st < 4 else (chop[0], chop[1], False, False), beams, hud_text=False)
        if st == 4:
            pf1 = pl["pf1"]
            fallback_beam(pf1, h1x + 8, h1y + 5, 25, 110)
            img = C.render(M, pl["pf2"], pf1, pl["spr_rgb"], pl["spr_mask"], None, None, [])
        panels.append(img[24:256])
    return np.concatenate([np.concatenate(panels[:3], axis=1), np.concatenate(panels[3:] + [np.zeros_like(panels[0])], axis=1)], axis=0)



def angle_sheet():
    """the beam design rule: seven beams from one row of towers at 8, 14, 20, 30, 45, 62 and 72 degrees from vertical: stair step length (lines) under each;
    the rule allows 20-70 degrees (a step of at most 5.5 lines) and leaves a dead cone of 20 degrees straight above a tower"""
    M = L.M10
    angs = [8, 14, 20, 30, 45, 62, 72]
    city = C.City([("shed", 20, 78)], seed=3)
    far = S.far_plane(M, "far_a_0", 20)
    sroof = L.STRIP_Y + 78
    objs, beams = [], []
    xs = [10 + i * 44 for i in range(7)]
    for a, x in zip(angs, xs):
        objs.append(S.ob(B3.sl_base(), x, sroof - 30 + 2))
        hx, hy = SC.head_pos(sroof + 2, x)
        objs.append(S.ob(B3.sl_head(1), hx, hy))
        sgn = 1 if a < 40 else -1
        beams.append(C.Beam(hx + 8, hy + 5, a, ln=90, w0=3.0, spread=4.0, state="sweep", strength=0.9))
    img, pl = S.compose(M, 0, city, far, objs, None, beams, hud_text=False, wisps=False)
    img = img[24:256].copy()
    for a, x in zip(angs, xs):
        ok = C.beam_angle_ok(a)
        ink = [0xFFF] * 8 if ok else [0xF65] * 8
        L.draw_text(img, x - 4, 8, "%d" % a, ink)
        run = C.beam_stair_run(a)
        L.draw_text(img, x - 4, 20, ("%.0f" % run) if run < 99 else "-", ink)
    return img


def fire_sheet():
    M = L.M11
    Hh = 70
    img = np.zeros((Hh + 4, 8 * 36 + 8, 3), np.uint8)
    sky = L.grad3(M["sky_top"], M["sky_mid"], M["H"], Hh + 4)
    for yy in range(Hh + 4):
        img[yy] = L.rgb12(sky[yy])
    x = 4
    for s in (1, 2, 3, 4):
        a = B3.fire(s)
        m = a > 0
        sub = img[Hh - 30:Hh, x:x + 24]
        sub[m] = PF1_LUT[a][m]
        x += 30
    for d in (0, 1):
        a = B3.smoke_col(1)
        m = a > 0
        sub = img[Hh - 48 + 4:Hh + 4, x:x + 24]
        sub[m] = PF1_LUT[a][m]
        x += 30
    return img


def silhouettes():
    """at real size, as pure ink on the three skies: the player's chopper, the enemy helicopter, its tell, the gunship, the searchlight head, the crane"""
    rows = []
    for mi, M in enumerate(L.MISSIONS):
        Hh = 90
        img = np.zeros((Hh, 640, 3), np.uint8)
        sky = L.grad3(M["sky_top"], M["sky_mid"], M["H"], Hh)
        for yy in range(Hh):
            img[yy] = L.rgb12(sky[yy])
        items = [BO.chopper(False)[:, :, 3] > 0, B2.enemy_heli(0, False, "left") > 0, B2.enemy_heli(0, True, "left") > 0, B3.gunship(0) > 0,
                 B3.gunship(2) > 0, B3.sl_head(1) > 0, B3.sl_base() > 0, B3.fire(3) > 0, B3.penthouse("open") > 0]
        x = 6
        for it in items:
            h, w = it.shape
            sub = img[8:8 + h, x:x + w]
            sub[it] = (8, 8, 16)
            x += w + 10
        rows.append(img)
    return np.concatenate(rows, axis=0)


def palettes():
    cw = 18
    img = np.zeros((3 * 150, 760, 3), np.uint8)
    img[:] = (24, 24, 24)
    for mi, M in enumerate(L.MISSIONS):
        y = mi * 150
        label(img, 4, y + 2, M["name"].upper()[:18])
        for i, c in enumerate(M["strip"]):
            img[y + 14:y + 14 + 14, 4 + i * cw:4 + i * cw + cw - 2] = L.rgb12(c)
        for i, c in enumerate(M["far"]):
            img[y + 30:y + 30 + 14, 4 + i * cw:4 + i * cw + cw - 2] = L.rgb12(c)
        for i, c in enumerate(L.PF1):
            img[y + 46:y + 46 + 14, 4 + i * cw:4 + i * cw + cw - 2] = L.rgb12(c)
        sky = L.grad3(M['sky_top'], M['sky_mid'], M['H'], 106)
        val = L.grad12(M['H'], M['V'], 126)
        col = sky + val
        # gradient chips: OCS as vertical line-dither (one 12-bit colour per line), AGA as a smooth 24-bit ramp, both 100 px tall x 120 wide
        for yy in range(100):
            t = yy / 99.0
            c12 = col[int(t * (len(col) - 1))]
            img[y + 6 + yy, 330:380] = L.rgb12(c12)
            a0, a1, a2 = [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in M["aga"]]
            # AGA: 3-stop smooth
            if t < 0.55:
                u = t / 0.55
                c = tuple(int(round(a0[k] + (a1[k] - a0[k]) * u)) for k in range(3))
            else:
                u = (t - 0.55) / 0.45
                c = tuple(int(round(a1[k] + (L.rgb12(M["V"])[k] - a1[k]) * u)) for k in range(3))
            img[y + 6 + yy, 390:440] = c
    return img


def main():
    save(tileset(), "w4-tileset", zooms=(1, 2))
    for mi, n in enumerate(("m10", "m11", "m12")):
        save(bobsheet(L.MISSIONS[mi]), "w4-bobs-%s" % n, zooms=(1, 3))
    save(states_sheet(), "w4-searchlight-states", zooms=(1, 2))
    save(fire_sheet(), "w4-fire-smoke", zooms=(1, 3))
    save(angle_sheet(), "w4-beam-angle-rule", zooms=(1, 3))
    save(silhouettes(), "w4-silhouettes", zooms=(1, 3))
    save(palettes(), "w4-palettes", zooms=(1, 2))
    names = {"m10": "w4-scroll-m10-night-docks", "m11": "w4-scroll-m11-burning-block", "m12": "w4-scroll-m12-last-light"}
    import make_scroll_probe as MS
    for key, mi in (("m10", 0), ("m11", 1), ("m12", 2)):
        MS.sheet(key, mi, os.path.join(OUT, names[key] + ".png"))
    print("sheets ok")


if __name__ == "__main__":
    main()
