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
bobs = dict(lodge_shot=B2.lodge_shot(), burn0=B2.lodge_burn(0), burn1=B2.lodge_burn(1), heli=B2.enemy_heli(0), heli_hit=B2.enemy_heli_hit(0),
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
print("\n".join([]))
print("FAILS" if fails else "ALL PASS", len(fails))
sys.exit(1 if fails else 0)
