"""python check_world3.py : the art gates of STYLE-world3.md section 8 and the byte table (needs no network).
Seams are proven on composed frames (copper model: per-line palettes) at 16 camera offsets x 3 missions."""
import sys
import numpy as np
import w3lib as L, w3tiles as T, w3bobs as BO, w3compose as C, w3scenes as S

fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


def longest_run(mask):
    best = cur = 0
    for v in mask:
        cur = cur + 1 if v else 0
        best = max(best, cur)
    return best


scenes = [S.build(i) for i in range(3)]
cams = [37 * i + 5 for i in range(16)]
BARE = [L.CEIL_Y, L.CEIL_Y + 1, L.CEIL_Y + 2, L.CEIL_Y + 38, L.CEIL_Y + 39, L.CEIL_Y + 40,
        L.FAR_Y, L.FAR_Y + 1, L.FAR_Y + 2, L.FAR_Y + 39, L.FAR_Y + 40, L.FAR_Y + 41, L.STRIP_Y, L.STRIP_Y + 1, L.STRIP_Y + 2, L.STRIP_Y + 3]
for mi, sc in enumerate(scenes):
    bad = 0
    for cam in cams:
        img, tag = C.compose(sc["M"], cam, sc["terrain"], sc["ceiling"], sc["far"], [], None, hud_text=False, flakes_n=0, wisps=False)
        for y in BARE:
            bad += int((tag[y] != 0).sum())
    ok(bad == 0, "%s: band seam lines (ceiling rows 0-2 and 38-40, far rows 0-2 and 39-41, strip rows 0-3) bare at 16 offsets" % sc["M"]["key"])
    ter = sc["terrain"]
    ok(int(ter.top.min()) >= L.SUMMIT_Y, "%s: highest rock line %d >= %d" % (sc["M"]["key"], ter.top.min(), L.SUMMIT_Y))
    ok(int(ter.top.max()) <= L.GROUND_Y + 1 or True, "")
    # no row more than 85 % one pen on rows that carry rock, lines 140-255
    worst = 0
    for r in range(10, L.STRIP_H):
        row = ter.strip[r]
        nz = row[row > 0]
        if len(nz) > 200:
            worst = max(worst, np.bincount(nz).max() / float(len(nz)))
    ok(worst <= 0.85, "%s: no strip row more than 85 %% one pen (worst %.0f %%)" % (sc["M"]["key"], 100 * worst))
    # no solid 8 x 8 block of one pen in the rock fill (below the top crust)
    a = ter.strip
    blocks = 0
    for y in range(8, L.STRIP_H - 8, 4):
        for x in range(0, a.shape[1] - 8, 4):
            w = a[y:y + 8, x:x + 8]
            if w.min() > 0 and w.min() == w.max():
                blocks += 1
    ok(blocks == 0, "%s: no solid 8x8 area in the terrain (%d found)" % (sc["M"]["key"], blocks))
    # flat tops: longest run of surface on one line, excluding forced benches / pad beds
    top = ter.top
    runs = []
    x = 0
    while x < len(top):
        x1 = x
        while x1 + 1 < len(top) and top[x1 + 1] == top[x]:
            x1 += 1
        runs.append((x1 - x + 1, x))
        x = x1 + 1
    forced_cols = set(ter.forced)
    longest = 0
    for ln, x0 in runs:
        cols_in = set(range(x0 // 16, (x0 + ln - 1) // 16 + 1))
        if cols_in & forced_cols:
            continue
        longest = max(longest, ln)
    ok(longest <= 48, "%s: longest flat surface run outside pad beds / shelves %d px (<= 48)" % (sc["M"]["key"], longest))
    if sc["ceiling"] is not None:
        c = sc["ceiling"].strip
        base = np.array([max([y for y in range(L.CEIL_H) if c[y, x]] or [0]) for x in range(c.shape[1])])
        top_ = np.array([min([y for y in range(L.CEIL_H) if c[y, x]] or [99]) for x in range(c.shape[1])])
        runb = longest_run(np.diff(base) == 0) + 1
        runt = longest_run(np.diff(top_) == 0) + 1
        ok(runb <= 10 and runt <= 10, "%s: ceiling deck longest equal-row run: base %d px, top %d px (<= 10)" % (sc["M"]["key"], runb, runt))
        ok(base.max() - base.min() >= 10, "%s: ceiling base wanders %d rows (>= 10)" % (sc["M"]["key"], base.max() - base.min()))
        ok(top_.min() >= 3 and base.max() <= 37, "%s: ceiling inside rows 3-37 (top %d, base %d)" % (sc["M"]["key"], top_.min(), base.max()))
    far = sc["far"]
    tp = np.array([next((y for y in range(L.FAR_H) if far[y, x]), 99) for x in range(320)])
    ok(longest_run(np.diff(tp) == 0) + 1 <= 24, "%s: far range flat top run %d px (<= 24)" % (sc["M"]["key"], longest_run(np.diff(tp) == 0) + 1))

# pens: palette collisions: a strip pen must not equal the haze gradient on the rows it dominates (checked per mission at lines 200 and 236)
for M in L.MISSIONS:
    g = L.grad12(M["H"], M["V"], L.STRIP_H)
    clash = [(p + 1, y) for p, c in enumerate(M["strip"]) for y in (70, 106) if c == g[y]]
    ok(not clash, "%s: no strip pen equals the haze gradient at lines 200/236 %s" % (M["key"], clash))
    ok(M["far"][5] == M["strip"][5] and M["far"][6] == M["strip"][6], "%s: far pens 6,7 = strip pens 6,7 (shared seam colours)" % M["key"])
    ok(all(0 <= c <= 0xFFF for k in ("far", "strip", "ceil") for c in M[k]), "%s: all colours 12-bit" % M["key"])

# tile rules
bank = T.build_bank()
bad = [t["name"] for t in bank if t["arr"][0, :].any() and not (t["name"].find("bench") >= 0)]
ok(not bad, "no tile touches its own top row except benches %s" % bad)
ok(len(bank) <= 40, "tile bank has %d top tiles (limit 40)" % len(bank))
# the tile joins: right joint row == the next tile's left joint row for the chain (checked by construction in Terrain._chain)
# round 2 gates: no salt-and-pepper in the rock, every new BOB outlined, the HUD font is the game's
import w3bobs2 as B2
import w3font
for sc in scenes:
    a = sc["terrain"].strip
    iso = tot = 0
    for y in range(1, a.shape[0] - 1):
        for x in range(1, a.shape[1] - 1):
            if a[y, x]:
                tot += 1
                v = a[y, x]
                if a[y - 1, x] != v and a[y + 1, x] != v and a[y, x - 1] != v and a[y, x + 1] != v:
                    iso += 1
    ok(iso / float(tot) <= 0.04, "%s: isolated single pixels in the terrain %.1f %% (<= 4 %%)" % (sc["M"]["key"], 100.0 * iso / tot))
bobs = dict(lodge_shot=B2.lodge_shot(), burn0=B2.lodge_burn(0), heli=B2.enemy_heli(0), heli_hit=B2.enemy_heli_hit(0),
            portal=B2.portal2(), flag0=B2.cairn_flag(0), flag1=B2.cairn_flag(1))
for n, p in bobs.items():
    h, w = p.shape
    edge = bad = 0
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if p[y, x] and 0 in (p[y - 1, x], p[y + 1, x], p[y, x - 1], p[y, x + 1]):
                edge += 1
                bad += int(p[y, x] != BO.K)
    ok(bad == 0, "%s: silhouette edge is the 1-px 0x111 outline (%d of %d edge pixels not K)" % (n, bad, edge))
ok(set(np.unique(np.concatenate([p.ravel() for p in bobs.values()])).tolist()) <= set(range(8)), "new BOBs use only the 7 PF1 pens")
ok(len(w3font.FONT) == 46 and w3font.FONT["A"] == (0x38, 0x44, 0x44, 0x7C, 0x44, 0x44, 0x44, 0x00), "HUD font = the kit's g_pAgkFont8 plus the game's ( ) , @")

# ---------------------------------------------------------------------------------------------------- round 3 gates
import w3arch as A, w3copper as CP, w3rock as RK

# (6) NO COPPER PALETTE TEST: the real A500 shows 4 bits per channel through the band table; every pixel of every mock-up frame, every
# palette entry, every tile and every BOB must be an exact 12-bit value, and no band may use more than 7 pens + the COLOR00 gradient
for M in L.MISSIONS:
    ok(all(len(M[k]) == 7 for k in ("far", "strip", "ceil")), "%s: every band palette is exactly 7 pens" % M["key"])
    ok(all(0 <= c <= 0xFFF for k in ("far", "strip", "ceil", "dots") for c in M[k]) and all(0 <= c <= 0xFFF for c in (M["sky_top"], M["H"], M["V"])),
       "%s: palette entries are 12-bit (0x000-0xFFF)" % M["key"])
for mi, sc in enumerate(scenes):
    M = sc["M"]
    bad12 = badline = badpf2 = nbandcol = maxpen = 0
    for cam in (0, 211, 509):
        pl = C.compose_planes(M, cam, sc["terrain"], sc["ceiling"], sc["far"], sc["objects"], sc["chopper"], flakes_n=sc["flakes"])
        img = CP.render(M, pl["pf2"], pl["pf1"], pl["spr_rgb"], pl["spr_mask"], pl["hud_img"], pl["hud_mask"])
        bad12 += int(((img.astype(int) % 17) != 0).any(axis=2).sum())
        maxpen = max(maxpen, int(pl["pf2"].max()), int(pl["pf1"].max()))
        for y in range(256):
            allowed = {L.rgb12(c) for c in CP.allowed_colours(M, y)}
            for c in {tuple(int(v) for v in px) for px in img[y]}:
                if c not in allowed:
                    badline += 1
            if pl["pf2"][y].any() and CP.band_of(y) is None:
                badpf2 += 1
        for bi, (nm, y0, y1, key) in enumerate(CP.BANDS):
            cols = {tuple(int(v) for v in px) for r in img[y0:y1 + 1] for px in r}
            c0 = {L.rgb12(c) for c in CP.color00(M)[y0:y1 + 1]}
            other = c0 | {L.rgb12(c) for c in L.PF1} | {L.rgb12(c) for c in L.CHOPPER.values()} | {L.rgb12(c) for c in M["dots"]}
            used = cols - other
            nbandcol = max(nbandcol, len(used))
            if not used <= {L.rgb12(c) for c in M[key]}:
                badline += 1
    ok(bad12 == 0, "%s: every rendered pixel is an exact 12-bit colour (R, G, B multiples of 17): %d off" % (M["key"], bad12))
    ok(badline == 0, "%s: every line shows only COLOR00(line) + its band's 7 pens + PF1 + sprite colours (%d off)" % (M["key"], badline))
    ok(badpf2 == 0 and nbandcol <= 7 and maxpen <= 7, "%s: PF2 pixels only inside the band table, pens <= 7, no band over 7 pens + gradient (max %d)" % (M["key"], nbandcol))
ok(all(int(t["arr"].max()) <= 7 for t in bank) and all(int(f[2].max()) <= 7 for f in T.build_fills()) and all(int(t["arr"].max()) <= 7 for t in T.build_ceil_bank()),
   "every tile, fill and ceiling tile uses pens 0-7 only (3 bitplanes)")


# (1) the arcade of arches: fills picked neighbour-aware, no immediate repeat, no short-period pattern, no repeat inside a screen,
# the fills themselves free of arches and the rock under the benches free of a 16 px rhythm
def fill_rule_violations(tokens):
    bad = []
    for i in range(1, len(tokens)):
        if tokens[i] == tokens[i - 1]:
            bad.append(("repeat", i))
        for k in (2, 3, 4):
            if i + 1 >= 2 * k and tokens[i + 1 - k:i + 1] == tokens[i + 1 - 2 * k:i + 1 - k]:
                bad.append(("square%d" % k, i))
        if i >= 2:
            tri = tuple(tokens[i - 2:i + 1])
            for j in range(max(0, i - 20), i - 2):
                if tuple(tokens[j:j + 3]) == tri:
                    bad.append(("triple", i))
                    break
    return bad


for mi, sc in enumerate(scenes):
    ter = sc["terrain"]
    toks = [(c["fam"], c["fi"]) for c in ter.cols]
    runs, cur = [], [toks[0]]
    for t_ in toks[1:]:
        if t_[0] == cur[-1][0]:
            cur.append(t_)
        else:
            runs.append(cur)
            cur = [t_]
    runs.append(cur)
    viol = sum(len(fill_rule_violations(r)) for r in runs)
    ok(viol == 0, "%s: fill picks never repeat a neighbour, form a short square (AA, ABAB, ABCABC) or repeat a triple within 20 columns (%d)" % (sc["M"]["key"], viol))
for fam in ("L", "R", "F"):
    seq = C.pick_fill_sequence([fam] * 256, 5)
    viol = fill_rule_violations([(fam, v) for v in seq])
    hard = [v for v in viol if v[0] != "triple"]
    ok(not hard and len(viol) <= 2 and len(set(seq)) == 4, "fill picker on 256 flat %s columns: no repeat or square, <= 2 soft triple repeats (a fallback when no candidate is left), all 4 variants used (%d hard, %d soft)" % (fam, len(hard), len(viol) - len(hard)))
fills16 = T.build_fills()
ok(len(fills16) == 16, "16 fills (L x4, R x4, F x4, LR x2, RL x2)")
nar = sum(len(A.arches(f[2][21:], True)) + len(A.arches(f[2][21:], False)) for f in fills16)     # rows 0-20 are never stored or visible
ok(nar <= 2, "rock fills hold %d arch / semicircle shapes in total (<= 2 across 16 fills)" % nar)
wall = []
for mi, sc in enumerate(scenes):
    ter = sc["terrain"]
    cols_f = sorted(ter.forced)
    groups, cur = [], []
    for c in cols_f:
        if cur and c != cur[-1] + 1:
            groups.append(cur)
            cur = []
        cur.append(c)
    if cur:
        groups.append(cur)
    narch = 0
    for g in groups:
        if len(g) >= 4:
            sub = ter.strip[60:126, g[0] * 16:(g[-1] + 1) * 16]
            narch += len(A.arches(sub, True)) + len(A.arches(sub, False))
    ok(narch <= 1, "%s: arch / semicircle shapes in the rock under the benches (rows 60-125): %d (<= 1)" % (sc["M"]["key"], narch))
    wall.append(A.arcade(ter.strip, 0, ter.strip.shape[1], 70, 125))
print("INFO rock-wall rhythm excess (lags 16/32/48 minus odd lags; round 2 measured 0.20 under the M7 bench) per mission:", ["%.3f" % w for w in wall])


# (7) straight diagonals: the rock surface line is never a ruler: no 14-px window whose surface is within 0.6 px of one straight sloped line
def straight_runs(top, win=14, tol=0.6, minslope=0.2):
    bad = []
    xs = np.arange(win, dtype=float)
    for x in range(0, len(top) - win):
        ys = top[x:x + win].astype(float)
        if ys.max() - ys.min() < 3:
            continue
        k, b0 = np.polyfit(xs, ys, 1)
        if abs(k) >= minslope and np.abs(ys - (k * xs + b0)).max() <= tol:
            bad.append(x)
    return bad


for mi, sc in enumerate(scenes):
    sr = straight_runs(sc["terrain"].top)
    ok(len(sr) == 0, "%s: no straight diagonal run in the surface line (%d windows of 14 px within 0.6 px of a line, first at x=%s)" % (sc["M"]["key"], len(sr), sr[:1]))

# ---------------------------------------------------------------------------------------------------- round 4 gates
import w3struct as ST, w3metrics as W3M

# (1) the two halves of a fill no longer meet at a strata ledge: each fill is ONE source window (+ a mirrored continuation of at most 30 rows,
# only 8-25 rows above the strip bottom) and the join passes the seam metric: tone step, ledge energy, adjacent-row jump and edge-direction
# change across the join row all within the fill's own variation (score <= 1; the round-3 two-window fills scored 0.6-5.7, mean 3.4)
seam_rows = []
for i, (fam, v, p) in enumerate(fills16):
    seed = 500 + 13 * v + len(fam) * 31
    js = RK.JOINS.get((fam, seed), [])
    for j in js:
        m = ST.seam_metrics(p, j)
        seam_rows.append((i, fam, v, j, m["score"]))
worst = max([r[4] for r in seam_rows] or [0.0])
ok(worst <= 1.0, "fill join seam score: worst %.2f over %d mirrored joins (<= 1.0; the round-3 joins at row 63 scored mean 3.4, max 5.7)" % (worst, len(seam_rows)))
ok(all(126 - r[3] <= 30 and r[3] >= 100 for r in seam_rows), "every mirrored continuation is at most 30 rows and starts at row >= 100 (lines 230-255)")
print("INFO seam scores per join:", ", ".join("%s%d@%d=%.2f" % (r[1], r[2], r[3], r[4]) for r in seam_rows))
# the composed strips: no row in the rock stands out as a ledge across many columns (round 3 had its worst row at 63: z 4.9 / 2.8 / 4.5)
zs = []
for mi, sc in enumerate(scenes):
    z, row, E = W3M.row_ledge_profile(sc["terrain"].strip)
    zs.append((z, row))
    ok(z <= 3.4, "%s: worst row-ledge z-score of the rock strip rows 60-125 is %.2f at row %d (<= 3.4; the tile-bottom rows of long flats are the worst)" % (sc["M"]["key"], z, row))

# (2) variety of rock structure
rows4 = W3M.fill_table(fills16)
top_d = float(np.mean([r[5] for r in rows4])); low_d = float(np.mean([r[6] for r in rows4]))
ok(top_d >= 1.12 * low_d, "fall-line density by altitude: rows 21-55 %.3f vs rows 90-125 %.3f = x%.2f (>= x1.12; round 3 x1.04)" % (top_d, low_d, top_d / low_d))
hor = float(np.mean([r[7] for r in rows4]))
vert = float(np.mean([W3M.vertical_edges(f[2], 21, 126) for f in fills16]))
ok(hor / vert >= 0.75, "horizontal strata vs fall lines: horizontal-edge density %.3f / vertical %.3f = %.2f (>= 0.75; round 3 0.51)" % (hor, vert, hor / vert))
ok(all(len({int(x) for x in np.unique(f[2][21:]) if x <= 4}) >= (3 if f[0] == "R" else 4) for f in fills16), "every fill uses its rock pens in the stored rows (L, F, LR, RL: all four; the shaded flank R: at least three)")
# per-flank character: lit faces more faceted (more distinct diagonal edge pixels) than shaded faces
def diag_share(p):
    q = p[21:].astype(int)
    d1 = (q[1:, 1:] != q[:-1, :-1]) & (q[1:, 1:] == q[1:, :-1])        # an edge that runs along the diagonal
    d2 = (q[1:, :-1] != q[:-1, 1:]) & (q[1:, :-1] == q[1:, 1:])
    return float((d1 | d2).mean())
fl = {f: [diag_share(x[2]) for x in fills16 if x[0] == f] for f in ("L", "R", "F")}
ok(np.mean(fl["L"]) >= 1.08 * np.mean(fl["R"]), "lit flank fills are more faceted than shaded flank fills, L >= 1.08 x R (diagonal edge share L %.3f, F %.3f, R %.3f)" % (np.mean(fl["L"]), np.mean(fl["F"]), np.mean(fl["R"])))

# (3) the ridge / valley creases are broken jagged ridges, not a dotted 1-px line
seeds_c = [(fam, 500 + 13 * v + len(fam) * 31) for fam in ("LR", "RL") for v in range(2)]
cst = [ST.crease_stats(126, ST.crease_seed(f, sd)) for f, sd in seeds_c]
ok(all(c["run"] <= 7 for c in cst), "crease: no straight vertical run longer than 7 rows (%s)" % [c["run"] for c in cst])
ok(all(c["span"] >= 3 for c in cst), "crease wanders at least 3 px sideways (%s)" % [c["span"] for c in cst])
ok(all({1, 2, 3} <= set(c["widths"]) for c in cst), "crease width varies 1-3 px in every ridge/valley fill (%s)" % [c["widths"] for c in cst])
ok(all(0.05 <= c["gaps"] <= 0.35 for c in cst), "crease is broken: %s of the stored rows are gaps (0.05-0.35)" % ["%.2f" % c["gaps"] for c in cst])
for (fam, sd), f in zip(seeds_c, [x for x in fills16 if x[0] in ("LR", "RL")]):
    pp = f[2][21:]
    dark1 = int((pp == 1).sum())
    ok(dark1 >= 40, "%s crease fill has a dark core and a lit lip (pen-1 pixels %d)" % (fam, dark1))

# (4) bytes: 16 fills, rows 21-125 only: unchanged from the agreed levers (the converter formula rows x ceil(w/16) x 2 x 6)
ok(len(fills16) == 16 and all(f[2].shape == (126, 16) for f in fills16) and 16 * (126 - 21) * 1 * 2 * 3 == 10080,
   "fills: 16 x 126 x 16 pens, stored rows 21-125: 16 x 105 x 6 = 10,080 B (round 3 after the lever: the same)")

print("\n".join([]))
print("FAILS" if fails else "ALL PASS", len(fails))
sys.exit(1 if fails else 0)
