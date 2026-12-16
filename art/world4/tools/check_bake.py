"""Pixel checks for the baked M10 set (w4bake.py), job 6c2. Windows Python (Pillow, numpy):  python check_bake.py [--no-bake]

--no-bake runs the same checks on the plain M10 plan (what main builds today): they must FAIL there (the red run of the test-first rule).
Exit code 1 on any failure. No network, no engine."""
import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("W4_ROOT", os.path.normpath(os.path.join(here, "..", "..", "..")))
sys.path.insert(0, here)
import numpy as np
import w4lib as L
import w4bank as B
import w4city as C
import w4maps as MP

FAILS = []


def check(ok, msg):
    print(("ok   " if ok else "FAIL ") + msg)
    if not ok:
        FAILS.append(msg)


def main(argv):
    no_bake = "--no-bake" in argv
    city = C.City(MP.MAPS["m10"](), seed=40)
    tops, fills = C.bank()
    if not no_bake:
        import w4bake as K
        xt, xf = K.apply(city)
        tops = dict(tops); tops.update(xt)
        fills = dict(fills); fills.update(xf)
    else:
        try:
            import w4bake as K          # imports fine, but nothing is applied
        except ImportError:
            print("FAIL w4bake missing (the red run before the module existed)")
            return 1
    S = city.strip
    row = lambda line: line - L.STRIP_Y

    def px(col, line, x):               # pen at (screen line, x within a column)
        return int(S[row(line), col * 16 + x])

    # --- the band-edge rule: nothing in strip rows 0-2 (lines 130-132) on the whole map; the highest baked pixel is row 3
    check(not S[:3].any(), "strip rows 0-2 (lines 130-132) empty over the whole map")
    top_rows = [int(np.argmax(S[:, c * 16:c * 16 + 16].any(axis=1))) for c in (61, 62, 63)]
    check(min(top_rows) == 3, "crane's first pixel is line 133 (strip row 3), got row %d" % min(top_rows))

    # --- lens lines (hot pen 7 on the lens row of each tower, centred on the column)
    check(all(px(135, 142, x) == 7 for x in (7, 8)), "T2 lens: pen 7 at line 142 centre of col 135")
    check(all(px(208, 138, x) == 7 for x in (7, 8)), "T0 lens: pen 7 at line 138 centre of col 208")
    check(all(px(222, 160, x) == 7 for x in (7, 8)), "T1 lens: pen 7 at line 160 centre of col 222")
    # head tops: the first row with an outline pen (1) in the column: the silhouette's top (the lens glow of job 6j sits above it, in pens 5-7)
    def first_line(col):
        return L.STRIP_Y + int(np.argmax((S[:, col * 16:col * 16 + 16] == 1).any(axis=1)))
    check(first_line(208) == 136, "T0 head top (outline) line 136, got %d" % first_line(208))
    check(first_line(135) == 140, "T2 head top (outline) line 140, got %d" % first_line(135))
    check(first_line(222) == 156, "T1 head top (outline) line 156, got %d" % first_line(222))

    # --- the lens glow (job 6j, SPEC 14.33): the beam's last lines sit behind the housing, so the lens needs a bloom that stands in front of the beam's end.
    # Pens 5-7 only (no new colour), on pixels that were transparent, above and beside the housing, never in strip rows 0-2.
    def glow_ok(tag, col, lens, tile_pens=None):
        x0 = col * 16
        reg = S[lens - 5 - L.STRIP_Y:lens + 1 - L.STRIP_Y, x0:x0 + 16]
        slit = S[lens - L.STRIP_Y, x0 + 6:x0 + 10]
        n = int(np.isin(reg, (5, 6, 7)).sum()) - int(np.isin(S[lens - L.STRIP_Y, x0:x0 + 16], (5, 6, 7)).sum())
        check(n >= 14, "%s lens glow: %d pen 5-7 pixels in the 5 rows above the lens (>= 14)" % (tag, n))
        # the beam's visible end: walk each axis ray (20..70 degrees from vertical, both sides) out from the lens; the outermost opaque pixel within 9 px is what the beam stops at
        bad = []
        cx, cy = x0 + 7.5, lens - L.STRIP_Y
        for side in (-1, 1):
            for ang in (20, 30, 40, 50, 60, 70):
                a = np.radians(ang)
                last = None
                for k in range(0, 37):
                    r = k * 0.25
                    x, y = int(np.floor(cx + side * r * np.sin(a))), int(np.floor(cy - r * np.cos(a)))
                    if 0 <= y < S.shape[0] and 0 <= x < S.shape[1] and S[y, x] > 0:
                        last = int(S[y, x])
                if last is not None and last not in (5, 6, 7):
                    bad.append((side * ang, last))
                if last is None:
                    bad.append((side * ang, 0))
        check(not bad, "%s: every beam axis (20-70 degrees, both sides) ends on the lens glow (pens 5-7), not on the dark housing; offenders %s" % (tag, bad))
    glow_ok("T0", 208, 138)
    glow_ok("T2", 135, 142)
    glow_ok("T1", 222, 160)

    # --- the crane's deck: lit top (pen 4) on line 147 under the nest, x 28-47 of the crane = cols 62 (x 12-15) and 63
    check(all(px(63, 147, x) == 4 for x in range(0, 16)) and all(px(62, 147, x) == 4 for x in range(12, 16)), "crane deck lit top on line 147 (x 28-47)")
    check(int(np.argmax(S[:, 63 * 16:63 * 16 + 16].any(axis=1))) + L.STRIP_Y <= 147, "crane col 63 above the deck")
    # the crane stands on the container roof: its last row 78 is non-empty, row 79 is the container's lit top
    check(S[78, 62 * 16:62 * 16 + 16].any() and (S[79, 61 * 16:64 * 16] == 4).sum() >= 40, "crane feet on the quay roof, container top on row 79")

    # --- the logic did not move: surfaces, so the heights table is unchanged
    base = C.City(MP.MAPS["m10"](), seed=40)
    check(city.surface == base.surface, "city.surface (logic heights) unchanged by the bake")

    # --- the tile/fill split reproduces the art (what the converter simulates): re-blit every baked column from its tile and fill
    ok = True
    for c in range(city.ncols):
        r0 = getattr(city, "artrow", {}).get(c, city.surface[c]) - B.SURF
        col = np.zeros((C.STRIP_H, 16), np.uint8)
        rows = min(B.TOP_H, C.STRIP_H - r0)
        col[r0:r0 + rows] = tops[city.topname[c]][:rows]
        if r0 + B.TOP_H < C.STRIP_H:
            col[r0 + B.TOP_H:] = fills[city.fillname[c]][r0 + B.TOP_H:]
        if not np.array_equal(col, S[:, c * 16:c * 16 + 16]):
            ok = False
            print("   column %d differs" % c)
    check(ok, "tile + fill re-blit equals the strip, every one of %d columns" % city.ncols)
    if not no_bake:
        for nm, fr0 in K.FILL_ROW0_OF.items():
            used = [c for c in range(city.ncols) if city.fillname[c] == nm]
            check(all(city.artrow.get(c, city.surface[c]) - B.SURF + B.TOP_H >= fr0 for c in used), "fill %s used only below its stored row %d" % (nm, fr0))
            check(not fills[nm][:fr0].any(), "fill %s: rows above its stored row %d are blank" % (nm, fr0))
        for nm in K.TOP_NAMES:
            t = tops[nm]
            check(t.shape == (24, 16) and t.max() <= 7, "tile %s is 24 x 16, pens <= 7" % nm)
        # seams: a housing/hangar/tell tile's parapet is the plain roof's, so it joins any neighbour. The lamp tiles sit GLOW_ROWS higher (job 6j): their parapet rows are flat's rows 12-20
        # moved down, and flat's last three rows come from the column's own custom fill (LAMP0, LAMP2)
        flat = tops["flat"]
        g = K.GLOW_ROWS
        for nm in ("lamp", "lamp_tell"):
            check(np.array_equal(tops[nm][12 + g:], flat[12:24 - g]), "tile %s parapet rows %d-23 equal 'flat' rows 12-%d (3x3 repeat seam)" % (nm, 12 + g, 23 - g))
        check(np.array_equal(tops["hangar"][12:], flat[12:]), "tile hangar parapet rows 12-23 equal 'flat' (3x3 repeat seam)")
        for nm, col in (("LAMP0", 208), ("LAMP2", 135)):
            r0 = city.artrow[col] - B.SURF
            check(np.array_equal(fills[nm][r0 + 24:r0 + 24 + g], flat[24 - g:]), "fill %s: its first %d rows are flat's plain wall rows 21-23 under the raised tile" % (nm, g))
            check(np.array_equal(fills[nm][r0 + 24 + g:], fills["B9"][r0 + 24 + g:]), "fill %s equals B9 below those rows" % nm)
        # the housing keeps its place: lamp tile rows GLOW_ROWS.. are the legacy housing (every legacy pixel but the three dropped wall rows, none moved)
        old_lamp = K._housing(False)
        check(np.array_equal(np.where(old_lamp[:24 - g] > 0, tops["lamp"][g:], 0), old_lamp[:24 - g]), "lamp tile: the legacy housing is intact, only moved down %d rows" % g)
        check(np.isin(tops["lamp"][:g + 12][tops["lamp"][:g + 12] != np.pad(old_lamp, ((g, 0), (0, 0)))[:g + 12][:, :16]], (5, 6)).all(), "lamp tile: the only new pixels are glow pens 5 and 6")
        # the housing's outline top is still tile row GLOW_ROWS (line 136 / 140), the glow's first row is tile row 0 and never above strip row 3
        check(bool(tops["lamp"][0].any()) and bool((tops["lamp"][g] == 1).any()), "lamp tile: glow from tile row 0, the outline top on tile row %d" % g)
        # tell tiles: same silhouette footprint on the parapet, lens colour differs, four rim lamps (pen 6) added
        for a, b in (("lamp", "lamp_tell"), ("sl_head", "sl_head_tell")):
            d = int((tops[a] != tops[b]).sum())
            check(6 <= d <= 90, "%s vs %s differ in %d px (red lens, 4 rim lamps, the lock glow amber instead of cream)" % (a, b, d))
            check(((tops[a] > 0) != (tops[b] > 0)).sum() <= 20, "%s / %s: the silhouette differs only by the rim lamps (<= 20 px)" % (a, b))
        # outline rule: no body pixel (pen 2-7) touches a transparent pixel without a pen-1 edge, on the crane and T1 art
        art = {"crane": K.crane_art(), "T1": K.t1_art()}
        for nm, a in art.items():
            bad = 0
            h, w = a.shape
            for y in range(h):
                for x in range(w):
                    if a[y, x] > 1:
                        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                            yy, xx = y + dy, x + dx
                            if 0 <= yy < h and 0 <= xx < w and a[yy, xx] == 0:
                                bad += 1
                                break
            check(bad == 0, "%s art: every silhouette edge has a pen-1 outline (%d open pixels)" % (nm, bad))
        # burn B
        import w4bobs3 as B3
        A_, B_ = B3.penthouse("burn"), K.burn_b()
        d = int((A_ != B_).sum())
        check(B_.shape == (30, 48) and B_.max() <= 7, "burn B is 48 x 30, pens <= 7")
        check(300 <= d <= 600, "burn B differs from burn A in %d px (Paul 2026-12-02: a clearly visible flicker, not a new picture)" % d)
        top = int((A_[:10] != B_[:10]).sum())
        check(top >= 250, "burn B flame rows 0-9 differ from A in %d px: the tongues move and re-colour, not a shimmer" % top)
        check(not (A_ != B_)[24:].any(), "burn A/B identical in rows 24-29 (the building's foot does not move)")
        n_a, n_b = int((A_ > 0).sum()), int((B_ > 0).sum())
        check(abs(n_a - n_b) <= 0.12 * n_a, "burn B coverage %d vs A %d within 12 percent" % (n_b, n_a))
        # the home pad (SPEC 14.23): 8 baked columns, a lit lip two rows over the roof, posts with a hot lamp at both ends, amber chevrons and the H between
        r0 = city.surface[K.PAD_COLS[0]] - B.SURF
        lip = L.STRIP_Y + r0 + 10
        check(all(px(c, lip, x) == 4 for c in K.PAD_COLS for x in range(16)) and all(city.surface[c] == city.surface[K.PAD_COLS[0]] for c in K.PAD_COLS), "home pad: one level bed of 8 columns, the lit lip (pen 4) on line %d, two rows over the roof" % lip)
        check(all(tops[n].any() for n in K.PAD_NAMES) and all(city.topname[c] == n for c, n in zip(K.PAD_COLS, K.PAD_LAYOUT)), "home pad: the layout post, 2 chevrons, H, 2 chevrons, post is in the strip")
        check(all((tops[n] == 7).any() for n in ("pad_post",)) and (tops["pad_h_l"] == 6).any() and (tops["pad_h_r"] == 6).any() and (tops["pad_chev_r"] == 5).any() and (tops["pad_chev_l"] == 5).any(), "home pad: hot lamp pen 7, H pen 6, chevrons pen 5")
        check(np.array_equal((tops["pad_chev_l"] == 5), (tops["pad_chev_r"] == 5)[:, ::-1]), "home pad: the left chevron is the right one mirrored")
        check(all(not tops[n][:10].any() for n in K.PAD_NAMES if n != "pad_post"), "home pad: only the posts rise above the slab (tile rows 0-9)")
        # splash
        fr = K.splash_frames()
        check(len(fr) == 3 and all(f.shape == (16, 16) and f.max() <= 7 for f in fr), "splash: 3 frames of 16 x 16, pens <= 7")
        check(all((f > 0).sum() >= 14 for f in fr) and len({f.tobytes() for f in fr}) == 3, "splash frames are non-empty and distinct")
        # splash colour policy: cream/stone/blue only, no outline pen (a fringe on dark water, as World 2)
        check(all(set(np.unique(f)) <= {0, 3, 4, 7} for f in fr), "splash uses pens 3, 4, 7 only")
    print("%d failure(s)" % len(FAILS))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
