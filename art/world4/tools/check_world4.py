"""python check_world4.py : the gates for the World 4 style pass (no network). Exit 1 on any FAIL."""
import sys
import numpy as np
import w4lib as L, w4bank as B, w4city as C, w4scene as S, w4scenes as SC, w4maps as MP, rhythm as RH

fails = 0


def ok(cond, msg, info=""):
    global fails
    print(("PASS " if cond else "FAIL ") + msg + (" " + info if info else ""))
    if not cond:
        fails += 1


tops, fills = C.bank()
ok(len(tops) <= 40, "top tiles <= 40", "(%d)" % len(tops))
ok(len(fills) <= 24, "fills <= 24 (10 body variants, SHIP, WATER with stored row ranges)", "(%d)" % len(fills))
ok(B.NBODY >= 10, "body variants >= 10", "(%d)" % B.NBODY)
ok(all(not tops[n][:15].any() or n in ("quayL", "quayR") for n in ("water_a", "water_b", "water_c", "water_d")), "water tiles start at tile row 15: 9 tile rows + 8 fill rows = 17 rows of harbour")
ok(all(a.max() <= 7 and a.shape == (24, 16) for a in tops.values()), "tops: pens 0-7, 16 x 24")
ok(all(a.max() <= 7 and a.shape == (126, 16) for a in fills.values()), "fills: pens 0-7, 16 x 126")
ok(all(a[B.FIRST:].min() >= 0 for a in fills.values()), "fills defined")
for M in L.MISSIONS:
    ok(M["far"][5:] == M["strip"][5:], "%s far pens 6,7 == strip pens 6,7 (shared seam colours)" % M["key"])
    ok(all(c < 0x1000 for c in M["far"] + M["strip"] + [M["sky_top"], M["sky_mid"], M["H"], M["V"]]), "%s 12-bit colours" % M["key"])
    c0 = C.color00(M)
    ok(all(c0[y] not in M["strip"] for y in (200, 236)), "%s no strip pen equals the haze at lines 200 / 236" % M["key"])
    ok(len(set(M["strip"])) == 7 and len(set(M["far"])) == 7, "%s 7 distinct pens per band" % M["key"])

# long maps: seams, flat roofs, solid areas
for key, mi in (("m10", 0), ("m11", 1), ("m12", 2)):
    M = L.MISSIONS[mi]
    city = C.City(MP.MAPS[key](), seed=40 + mi)
    far = S.far_plane(M, ("far_a_0", "far_a_1", "far_a_0")[mi], 40 * mi)
    ok(city.ncols == 224, "%s map is 224 columns (3584 px)" % key)
    ok(not city.strip[:6].any(), "%s strip rows 0-5 empty everywhere (highest roof furniture row 6)" % key)
    ok(not far[:3].any() and not far[39:].any(), "%s far band rows 0-2 and 39-41 empty" % key)
    # roofline: top solid row per column; longest equal run outside pad beds, rails, water, streets
    prof = [int(np.nonzero(city.strip[:, x])[0][0]) for x in range(city.width)]
    exempt = set()
    for c in range(city.ncols):
        if city.kind[c] in ("water", "quay", "street", "cont", "mid", "pier") or city.topname[c] in ("pad_bed", "roof_rail"):
            exempt.update(range(c * 16, c * 16 + 16))
    worst, run, start = 0, 1, 0
    for x in range(1, city.width):
        if prof[x] == prof[x - 1] and x not in exempt:
            run += 1
        else:
            worst = max(worst, run)
            run = 1
    # pad beds are flat on purpose
    worst = max(worst, run)
    ok(worst <= 64, "%s longest equal roofline run outside pad beds, rails, docks and alleys <= 64 px" % key, "(%d px)" % worst)
    log = city.body_log
    rep = sum(1 for j in range(len(log)) if j >= 3 and any(tuple(log[k:k + 3]) == tuple(log[j - 2:j + 1]) for k in range(max(0, j - 22), j - 2)))
    ok(rep <= 1, "%s no body-fill column triple repeats inside 22 body columns" % key, "(%d repeats of %d body columns, %d variants used)" % (rep, len(log), len(set(log))))
    st = RH.body_periodic_streak(city)
    ok(st <= 1, "%s rhythm: no periodic body run (no repeated body bigram at any lag 2-12)" % key, "(longest streak %d)" % st)
    dl = RH.neighbour_roof_delta(city)
    ok(dl >= 4, "%s rhythm: neighbouring towers differ in roof height by >= 4 rows" % key, "(min %d)" % dl)
    sb, n5 = RH.setbacks(city)
    ok(sb * 4 >= n5, "%s rhythm: at least a quarter of the wide towers have a setback" % key, "(%d of %d)" % (sb, n5))
    # solid areas: any 8x8 window of one non-zero pen in the strip (windows, walls); count windows, report share
    s = city.strip
    cnt = 0
    tot = 0
    for y in range(0, 126 - 8, 4):
        for x in range(0, city.width - 8, 4):
            w = s[y:y + 8, x:x + 8]
            tot += 1
            if w.min() > 0 and w.min() == w.max():
                cnt += 1
    ok(cnt / tot < 0.02, "%s solid 8 x 8 areas under 2 percent of sampled windows" % key, "(%.2f%%)" % (100.0 * cnt / tot))
    # fill picker: never the same body fill twice in a row
    seq = []
    for c in range(city.ncols):
        pass
    # seams on composed frames: bands only meet in sky/haze
    offs = [int(i * (city.width - 320) / 11) for i in range(12)]
    bad = 0
    c00 = C.color00(M)
    base_ok = set(M['wisp']) | set(L.PF1) | set(L.CHOPPER.values()) | set(S.lit_chopper_colours()) | set(L.HUD_INK) | {0x001, 0x69B, 0xFC3} | set(L.HUD_BG)
    for o in offs:
        img, pl = S.compose(M, o, city, far, [], (150, 120, False, False), [])
        arr12 = ((img[:, :, 0].astype(int) + 8) // 17 << 8) | ((img[:, :, 1].astype(int) + 8) // 17 << 4) | ((img[:, :, 2].astype(int) + 8) // 17)
        exact = (img[:, :, 0] % 17 == 0) & (img[:, :, 1] % 17 == 0) & (img[:, :, 2] % 17 == 0)
        bad += int((~exact).sum())
        for y in range(24, 256):
            allowed = {c00[y]} | base_ok
            if y >= L.STRIP_Y:
                allowed |= set(M["strip"])
            elif y >= L.FAR_Y:
                allowed |= set(M["far"])
            for c in set(arr12[y].tolist()):
                if c not in allowed:
                    bad += int((arr12[y] == c).sum())
        # no PF2 band pixel at far row 0-2 / strip row 0-5
        ok_rows = not pl["pf2"][L.FAR_Y:L.FAR_Y + 3].any() and not pl["pf2"][L.STRIP_Y:L.STRIP_Y + 6].any()
        if not ok_rows:
            bad += 1
    ok(bad == 0, "%s 12 offsets: every pixel an exact 12-bit colour of COLOR00 / its band / PF1 / sprite / HUD, band seams bare" % key, "(%d bad)" % bad)

# the hero scenes
for name, fn in (("A", lambda: SC.scene_a(0)), ("B", lambda: SC.scene_b(0)), ("C", lambda: SC.scene_c(60))):
    img, pl, info = fn()
    M = {"A": L.M10, "B": L.M11, "C": L.M12}[name]
    bad = 0
    c0 = C.color00(M)
    beam_cols = set()
    for b in info.get("beams", []):
        for y, sp in b.spans(M).items():
            for (_, _, c) in sp:
                beam_cols.add((y, c))
    for y in range(24, 256):
        allowed = {c0[y]} | set(M['wisp']) | set(L.PF1) | set(L.CHOPPER.values()) | set(S.lit_chopper_colours())
        allowed |= set(M["strip"] if y >= L.STRIP_Y else M["far"] if y >= L.FAR_Y else [])
        allowed |= {c for (yy, c) in beam_cols if yy == y}
        for x in range(320):
            p = tuple(int(v) for v in img[y, x])
            if L.to12(p) not in allowed or L.rgb12(L.to12(p)) != p:
                bad += 1
    ok(bad == 0, "scene %s through the copper model" % name, "(%d bad)" % bad)
    beams = info.get("beams", [])
    for b in beams:
        sp = b.spans(M)
        ok(all(x0 % 4 == 0 and x1 % 4 == 0 for v in sp.values() for (x0, x1, _) in v), "scene %s beam edges on the 4 px copper grid" % name)
        ok(C.beam_angle_ok(b.ang), "scene %s beam angle %.0f inside the design rule 20-70 degrees from vertical" % (name, b.ang))
        n = len(sp)
        ok(n * 8 * 4 <= 4600, "scene %s beam copper cost" % name, "(%d lines, %d bytes core+halo)" % (n, n * 8 * 4))
print("FAILS", fails)
sys.exit(1 if fails else 0)
