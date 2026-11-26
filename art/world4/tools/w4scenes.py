"""The hero mock-ups of round 1 (all 320 x 256, true size): A M10 lit gauntlet, B M11 rooftop pad and winch, C M12 finale arena, D the M10 card."""
import numpy as np
from PIL import Image
import w4maps as MP
import w4lib as L, w4bank as B, w4city as C, w4bobs as BO, w4bobs2 as B2, w4bobs3 as B3, w4scene as S
from w4scene import ob, on_roof, people, rope

GY = L.STRIP_Y + B.GROUND_ROW          # 236, the street line


def seg(segs):
    return {r[0]: r for r in S.seg_table(segs)}


# ------------------------------------------------------------------------------------------------ A: M10 the lit gauntlet
def map_a():
    return [("water", 4, "boat"), ("quayL", 1), ("cont", 2, 2), ("street", 1), ("cont", 2, 3), ("street", 1), ("shed", 5, 78), ("street", 1),
            ("tower", 4, 24, {1: "flat_ant", 2: "flat_vent"}), ("mid", 1, 66), ("tower", 6, 50, {1: "pad_bed", 2: "pad_bed", 3: "pad_bed", 4: "pad_bed"}),
            ("mid", 1, 62), ("tower", 5, 22, {2: "flat_ant", 3: "flat_tank"}), ("mid", 2, 56), ("shed", 5, 72), ("street", 1),
            ("mid", 1, 68), ("tower", 4, 40, {1: "flat_vent"}), ("mid", 3, 60), ("tower", 4, 24, {}), ("mid", 2, 62), ("tower", 5, 44, {}),
            ("mid", 2, 66), ("tower", 4, 30, {2: "flat_ant"}), ("mid", 3, 58)]


def head_pos(roof_line, bx):
    """the searchlight head sits on the tower's platform: base top = roof_line - 28, head 16 x 14 centred on the platform (base x + 1)"""
    return bx + 1, roof_line - 28 - 12


def scene_a(cam=0, chop_xy=(84, 104), lit=True, with_beams=True):
    M = L.M10
    segs = map_a()
    city = C.City(segs, seed=5)
    far = S.far_plane(M, "far_a_0", 20)
    t = seg(segs)
    objs = []
    crane_x = 40
    objs.append(ob(B3.crane(), crane_x, GY - 84))
    objs.append(ob(BO.aa_nest(0), crane_x + 27, GY - 84 + 14 - 23))
    # the shed: a barracks (open, the lamp red) at the left end, the searchlight tower at the right end
    sh = t[6]
    sroof = L.STRIP_Y + 78
    objs.append(ob(B3.penthouse("open"), sh[2] + 6, sroof - 29))
    sbx = sh[2] + 62
    objs.append(ob(B3.sl_base(), sbx, sroof - 30 + 2))
    h1x, h1y = head_pos(sroof + 2, sbx)
    objs.append(ob(B3.sl_head(3 if lit else 1), h1x, h1y))
    # the tall tower: the second searchlight
    tw = t[8]
    troof = L.STRIP_Y + 24
    tbx = tw[2] + 38
    objs.append(ob(B3.sl_base(), tbx, troof - 30 + 2))
    h2x, h2y = head_pos(troof + 2, tbx)
    objs.append(ob(B3.sl_head(0), h2x, h2y))
    cx, cy = chop_xy
    beams = []
    if with_beams:
        hx, hy = h1x - cam + 8, h1y + 5
        ang = np.degrees(np.arctan2((cx + 16) - hx, hy - (cy + 10)))
        assert C.beam_angle_ok(ang), ang        # the design rule: a tower never aims within 20 degrees of vertical or past 70
        beams.append(C.Beam(hx, hy, ang, ln=int(hy - 26), w0=3.0, spread=5.0, state="lock" if lit else "sweep", strength=0.92))
        hx2, hy2 = h2x - cam + 8, h2y + 5
        beams.append(C.Beam(hx2, hy2, -23, ln=int(hy2 - 26), w0=3.0, spread=5.0, state="sweep", strength=0.88))
    if lit:
        objs.append(ob(B3.flare(), cx + 70 + cam, cy - 46))
    img, pl = S.compose(M, cam, city, far, objs, (cx, cy, False, lit), beams)
    return img, pl, dict(city=city, objs=objs, beams=beams, segs=segs)


# ------------------------------------------------------------------------------------------------ B: M11 rooftop pad and winch
def map_b():
    return [("mid", 1, 66), ("ruin", 4, 44, {}), ("mid", 1, 70), ("tower", 3, 84, {0: "cornerL", 1: "roof_rail", 2: "cornerR"}),
            ("tower", 6, 56, {1: "pad_bed", 2: "pad_bed", 3: "pad_bed", 4: "pad_bed"}), ("mid", 1, 62), ("tower", 4, 22, {1: "flat_ant", 2: "flat_tank"}),
            ("mid", 2, 58), ("ruin", 3, 40, {}), ("mid", 2, 64), ("tower", 5, 30, {2: "flat_vent"}), ("mid", 2, 60), ("tower", 4, 40, {}), ("mid", 3, 64)]


def scene_b(cam=0, climb=0, man_y=20):
    M = L.M11
    segs = map_b()
    city = C.City(segs, seed=8)
    far = S.far_plane(M, "far_a_1", 90)
    t = seg(segs)
    objs = []
    ru = t[1]
    rroof = L.STRIP_Y + 44
    objs.append(ob(B3.fire(4), ru[2] + 4, rroof - 27))
    objs.append(ob(B3.fire(3), ru[2] + 36, rroof - 24))
    objs.append(ob(B3.fire(2), ru[2] + 20, rroof + 26))
    objs.append(ob(B3.fire(1), ru[2] + 40, rroof + 38))
    for (dx, dy, dr) in ((6, -64, 1), (14, -108, 1), (24, -152, 1)):
        objs.append(ob(B3.smoke_col(dr), ru[2] + dx, rroof + dy + 8))
    rr = t[3]
    rroof2 = L.STRIP_Y + 84
    objs.append(ob(people(3, 13), rr[2] + 4, rroof2 - 12))
    objs.append(ob(B3.beacon(1), rr[2] + 38, rroof2 - 18))
    cx, cy = rr[2] - cam + 8, 151
    objs.append(ob(rope(1, climb, man_y), cx + 12 - 8 + cam, cy + 17))
    pt = t[4]
    objs.append(ob(BO.pad(64), pt[2] + 24, L.STRIP_Y + 56 - 46))
    objs.append(ob(BO.shared("windsock")[1], pt[2] + 84, L.STRIP_Y + 56 - 20))
    tw = t[6]
    objs.append(on_roof(city, B3.penthouse("burn"), tw[2] + 8))
    objs.append(ob(B2.enemy_heli(0, True, "left"), cam + 196, 66))
    img, pl = S.compose(M, cam, city, far, objs, (cx, cy, False, False), [])
    return img, pl, dict(city=city, objs=objs, segs=segs)


# ------------------------------------------------------------------------------------------------ C: M12 the finale arena
def map_c():
    return [("tower", 4, 26, {2: "flat_ant"}), ("mid", 1, 60), ("tower", 5, 44, {1: "flat_vent", 3: "flat_ac"}), ("mid", 1, 66),
            ("tower", 10, 78, {i: "pad_bed" for i in range(1, 9)}),
            ("mid", 1, 62), ("tower", 4, 32, {1: "flat_sign", 2: "flat_ac"}), ("mid", 1, 58), ("tower", 5, 20, {2: "flat_tank", 3: "flat_ant"}),
            ("mid", 2, 64), ("tower", 4, 40, {}), ("mid", 3, 60)]


def scene_c(cam=60, gframe=1, gx=None):
    M = L.M12
    segs = map_c()
    city = C.City(segs, seed=12)
    far = S.far_plane(M, "far_a_0", 200)
    t = seg(segs)
    hq = t[4]
    objs = []
    roof = L.STRIP_Y + 78
    objs.append(ob(BO.pad(64), hq[2] + 12, roof - 46))
    objs.append(ob(B3.penthouse("open"), hq[2] + 112, roof - 29))
    objs.append(ob(people(5, 13), hq[2] + 82, roof - 12))
    l = t[2]
    objs.append(on_roof(city, BO.aa_nest(0), l[2] + 40))
    r_ = t[6]
    objs.append(on_roof(city, BO.aa_nest(1), r_[2] + 16))
    gx = hq[2] + 28 if gx is None else gx
    gy = 60
    objs.append(ob(B3.gunship(gframe), gx, gy))
    objs.append(ob(B3.gunship_rotor(0), gx - 2, gy - 6))
    objs.append(ob(B3.pool(True), hq[2] + 20, roof - 5))
    chop = (hq[2] - cam - 58, 112)
    img, pl = S.compose(M, cam, city, far, objs, (chop[0], chop[1], False, False), [])
    return img, pl, dict(city=city, objs=objs, segs=segs)


# ------------------------------------------------------------------------------------------------ D: the card
def map_card():
    return [("water", 1), ("quayL", 1), ("cont", 2, 2), ("street", 1), ("shed", 3, 78), ("street", 1), ("mid", 1, 60),
            ("tower", 10, 62, {i: "pad_bed" for i in range(1, 8)}), ("mid", 3, 60)]


def draw_text_center(img, y, s, ink, shadow=0x001):
    x = (320 - 8 * len(s)) // 2
    L.draw_text(img, x, y, s, ink, shadow)


CARD_INK = [0xFFF, 0xFFE, 0xFFD, 0xFEB, 0xFD9, 0xFC7, 0xEB6, 0xDA5]


def start_scene(M=None, segs=None):
    """the M10 base view behind its card: the base roof pad with the chopper landed, the hangar, the dock crane and an idle beam"""
    M = M or L.M10
    segs = segs or map_card()
    city = C.City(segs, seed=10)
    far = S.far_plane(M, "far_a_0", 20)
    t = seg(segs)
    objs = []
    objs.append(ob(B3.crane(), 0, GY - 84))
    base = t[7]
    roof = L.STRIP_Y + 62
    objs.append(ob(BO.pad(64), base[2] + 8, roof - 46))
    hang = BO.shared("hangar")[0]
    objs.append(ob(hang, base[2] + 88, roof - hang.shape[0]))
    sh = t[4]
    sroof = L.STRIP_Y + 78
    sbx = sh[2] + 20
    objs.append(ob(B3.sl_base(), sbx, sroof - 30 + 2))
    h1x, h1y = head_pos(sroof + 2, sbx)
    objs.append(ob(B3.sl_head(1), h1x, h1y))
    beams = [C.Beam(h1x + 8, h1y + 5, 24, ln=int(h1y - 26), w0=3.0, spread=5.0, state="sweep", strength=0.85)]
    chop = (base[2] + 8 + 16, roof - 34)
    img, pl = S.compose(M, 0, city, far, objs, (chop[0], chop[1], False, False), beams)
    return img


def start_m11():
    """the M11 base view: the base roof on the right, the gutted tower burning to its left with a smoke plume, a helicopter far off (blue hour)"""
    M = L.M11
    segs = [("mid", 1, 66), ("ruin", 4, 44, {}), ("mid", 1, 70), ("tower", 3, 84, {0: "cornerL", 1: "roof_rail", 2: "cornerR"}),
            ("tower", 9, 58, {i: "pad_bed" for i in range(1, 7)}), ("mid", 4, 62)]
    city = C.City(segs, seed=18)
    far = S.far_plane(M, "far_a_1", 90)
    t = seg(segs)
    objs = []
    ru = t[1]
    rroof = L.STRIP_Y + 44
    objs.append(ob(B3.fire(3), ru[2] + 6, rroof - 24))
    objs.append(ob(B3.fire(2), ru[2] + 36, rroof - 20))
    for (dx, dy) in ((6, -64), (14, -108), (24, -152)):
        objs.append(ob(B3.smoke_col(1), ru[2] + dx, rroof + dy + 8))
    base = t[4]
    roof = L.STRIP_Y + 58
    objs.append(ob(BO.pad(64), base[2] + 8, roof - 46))
    hang = BO.shared("hangar")[0]
    objs.append(ob(hang, base[2] + 84, roof - hang.shape[0]))
    objs.append(ob(B2.enemy_heli(0, False, "left"), 214, 36))
    chop = (base[2] + 8 + 16, roof - 34)
    img, pl = S.compose(M, 0, city, far, objs, (chop[0], chop[1], False, False), [])
    return img


def start_m12():
    """the M12 base view: the HQ roof is the base: pad, hangar, people waiting, the penthouse, AA nests on the flank roofs (last light)"""
    M = L.M12
    segs = [("tower", 4, 26, {2: "flat_ant"}), ("mid", 1, 60), ("tower", 5, 44, {1: "flat_vent", 3: "flat_ac"}), ("mid", 1, 66),
            ("tower", 10, 64, {i: "pad_bed" for i in range(1, 9)}), ("mid", 3, 60)]
    city = C.City(segs, seed=22)
    far = S.far_plane(M, "far_a_0", 200)
    t = seg(segs)
    objs = []
    base = t[4]
    roof = L.STRIP_Y + 64
    objs.append(ob(BO.pad(64), base[2] + 6, roof - 46))
    hang = BO.shared("hangar")[0]
    objs.append(ob(hang, base[2] + 84, roof - hang.shape[0]))
    l = t[2]
    objs.append(on_roof(city, BO.aa_nest(0), l[2] + 40))
    chop = (base[2] + 6 + 16, roof - 34)
    img, pl = S.compose(M, 0, city, far, objs, (chop[0], chop[1], False, False), [])
    return img


def scene_d(cam=20):
    """M10's water crossing: the open-water stretch at the start of the map (columns 0-28, x 0-463): the harbour in 17 rows with a pier, barges, buoys, marker piles, a wake and reflections of lit towers; no beams over the water"""
    M = L.M10
    segs = [("sea", MP.CROSSING), ("quayL", 1), ("cont", 2, 2), ("street", 1), ("shed", 4, 78), ("street", 1), ("mid", 20, 62)]
    city = C.City(segs, seed=44)
    far = S.far_plane(M, "far_a_0", 20)
    objs = [ob(B3.crane(), 516, GY - 84), ob(BO.aa_nest(0), 516 + 27, GY - 84 + 14 - 23)]
    chop = (150, 128, False, False)
    img, pl = S.compose(M, cam, city, far, objs, chop, [])
    return img, pl, dict(city=city, objs=objs, beams=[], segs=segs)


CARD_BARRACKS = {10: (60, 112, 170, 222), 11: (90, 180), 12: (200, 224)}
CARD_TICKS = {10: (84, 150, 196), 11: (40, 70, 120, 150), 12: ()}


def card(M=None, number=10, name="NIGHT DOCKS", line1="64 HELD ON 4 ROOFS AND DOCKS", line2="SEARCHLIGHTS CALL IN FIRE", cam=0):
    img = {10: start_scene, 11: lambda *_: start_m11(), 12: lambda *_: start_m12()}[number](M).copy()
    draw_text_center(img, 70, "MISSION %d" % number, CARD_INK)
    draw_text_center(img, 82, name, CARD_INK)
    mx0, my0, mw = 32, 94, 256
    for y in range(my0, my0 + 12):
        img[y, mx0:mx0 + mw] = L.rgb12(0x112)
    img[my0, mx0:mx0 + mw] = L.rgb12(0x556)
    img[my0 + 11, mx0:mx0 + mw] = L.rgb12(0x556)
    rng = np.random.RandomState(4 + number)
    x = 0
    while x < mw:
        w_ = int(rng.randint(3, 9)); h_ = int(rng.randint(2, 8))
        if number == 10 and x < 22:
            h_ = 1
        img[my0 + 11 - h_:my0 + 11, mx0 + x:mx0 + x + w_] = L.rgb12(0x335 if (x // 7) % 2 else 0x446)
        x += w_ + int(rng.randint(0, 3))
    for bx in CARD_BARRACKS[number]:
        img[my0 + 3:my0 + 9, mx0 + bx:mx0 + bx + 4] = L.rgb12(0xD42)
    for sx_ in CARD_TICKS[number]:
        img[my0 + 1:my0 + 4, mx0 + sx_] = L.rgb12(0xBDF if number == 10 else 0xFC3)
    img[my0 + 5:my0 + 11, mx0 + 248:mx0 + 254] = L.rgb12(0x36B)
    for k in range(3):
        img[my0 - 3 + k, mx0 + 245 - k + 2:mx0 + 250 + k - 1] = L.rgb12(0xFC3)
    draw_text_center(img, 110, line1, CARD_INK)
    draw_text_center(img, 122, line2, CARD_INK)
    return img
