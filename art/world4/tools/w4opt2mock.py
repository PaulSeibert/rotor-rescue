"""World 4 option 2 (SPEC open question 19): no searchlight beam crosses the far skyline.  MOCK-UP ONLY: no game code, no converter change.
Windows or WSL Python (Pillow, numpy), no network, deterministic.   python w4opt2mock.py OUTDIR

The beams are COLOR00 spans, behind every PF2 pixel (SPEC 14.32), so a beam is hidden wherever the far skyline (lines 88-129, art on 91-125) has a pixel.
Variants built here from the SAME far raw and the SAME far pens (no new colour, no copper entry; the far band keeps its 320 x 42 ring and rows 0-2 and 39-41 empty):
  before   the shipped far band (far_band of w4city.py)
  A        "low skyline": the band squashed vertically to k = 0.42 about its foot row (the foot stays dissolved in the haze), tops on lines 111-126
  B        "horizon line": k = 0.26, tops on lines 117-126 (a thin line of distant roofs)
The measure counts, per beam pixel (the engine's spans), what covers it: the far skyline, the strip (a near tile: correct) or nothing, over every tower, camera and angle.
Writes: w4opt2-before-after-716x285.png (T0, T1, T2 rows; before | after A), w4opt2-variants-716x285.png (before | A | B), w4opt2-ring-x2.png (the far ring, three variants),
        w4opt2-measure.txt
"""
import os
import sys
import math

here = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("W4_ROOT", os.path.normpath(os.path.join(here, "..", "..", "..")))
sys.path.insert(0, here)
import numpy as np
from PIL import Image, ImageDraw
import w4lib as L
import w4city as C
import w4scene as S
import w4bake as K
import w4bakemock as MK

M = L.MISSIONS[0]
LENS = K.LENS_LINE
LENS_X = {"T0": K.T0_COL * 16 + 8, "T1": K.T1_COL * 16 + 8, "T2": K.T2_COL * 16 + 8}
FOOT = 38                                    # the band's last art row (rows 39-41 stay empty)


def squash(band, k):
    """vertical squash of the far band about its foot row. Output-driven: each destination row takes the source block it covers; a block with any art keeps the art
    (the first pen from the top, so roofs and left rims survive; a lit window pen 5-7 wins where blue noise lets it), an all-sky block stays sky. Pens are untouched."""
    out = np.zeros_like(band)
    n = int(math.ceil((FOOT - 3 + 1) * k))
    for d in range(FOOT, FOOT - n, -1):
        s_lo = FOOT - int(round((FOOT - d + 1) / k)) + 1       # inclusive
        s_hi = FOOT - int(round((FOOT - d) / k))               # inclusive
        s_lo = max(3, s_lo)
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


def far_variants():
    base = S.far_plane(M, *MK.SPEC_FAR)
    return {"before": base, "A": squash(base, 0.42), "B": squash(base, 0.26), "A55": squash(base, 0.55)}


def far_checks(name, band, base):
    assert band.shape == base.shape == (42, 320)
    assert band.max() <= 7 and band.min() >= 0
    assert not band[:3].any() and not band[39:].any(), name + ": rows 0-2 and 39-41 must stay empty (band rule)"
    used = set(np.unique(band)) - {0}
    assert used <= set(np.unique(base)) - {0}, name + ": a pen the shipped band does not use"
    top = int(np.argmax(band.any(axis=1)))
    return top


def beams_for(tag, cam, angs, state="sweep"):
    return [C.Beam(LENS_X[t] - cam, LENS[t], a, ln=min(140, LENS[t] - 25), state=state) for t, a in zip(tag, angs)]


def render(city, far, cam, beams, hud=True):
    img, pl = S.compose(M, cam, city, far, [], None, beams, hud_text=hud, wisps=True)
    return img, pl


def to716(img):
    """320 x 256 game picture -> 716 x 285 screenshot frame (lowres pixel 2 px wide, 256 lines, overscan 38 px left and right, 18 lines above): border = the backdrop of its line"""
    c0 = C.color00(M)
    canvas = np.zeros((285, 716, 3), np.uint8)
    for y in range(285):
        gy = min(255, max(0, y - 18))
        canvas[y, :] = L.rgb12(c0[gy])
    wide = np.repeat(img, 2, axis=1)
    canvas[18:18 + 256, 38:38 + 640] = wide
    return canvas


def footprint(city, far, cam, beams):
    """-> (beam pixels as a mask, covered by far, covered by strip)   the engine's spans on the bare backdrop vs what the planes hold there"""
    pl = S.compose_planes(M, cam, city, far, [], None, beams, hud_text=False)
    fp = np.zeros((256, 320), bool)
    for b in beams:
        for y, spans in b.spans(M).items():
            for (x0, x1, c) in spans:
                x0, x1 = max(0, x0), min(320, x1)
                if x1 > x0:
                    fp[y, x0:x1] = True
    tag = pl["tag"] >> 3
    return fp, fp & (tag == 1), fp & (tag == 2)


bandtot, bandhid = [0], [0]


def measure(city, far):
    """every tower, camera (lamp on screen) and angle (20-70 degrees from vertical, both sides)"""
    res = {}
    bandtot[0] = bandhid[0] = 0
    for t, lensx in LENS_X.items():
        tot = hid = hid_strip = lines_hit = nlines = 0
        for cam in range(max(0, lensx - 316), min(3264, lensx - 3) + 1, 40):
            for a in (-70, -55, -40, -25, -20, 20, 25, 40, 55, 70):
                bl = beams_for((t,), cam, (a,))
                fp, hf, hs = footprint(city, far, cam, bl)
                bandtot[0] += int(fp[88:130].sum())
                bandhid[0] += int(hf[88:130].sum())
                tot += int(fp.sum())
                hid += int(hf.sum())
                hid_strip += int(hs.sum())
                rows = fp.any(axis=1)
                nlines += int(rows.sum())
                lines_hit += int((hf.any(axis=1)).sum())
        res[t] = (tot, hid, hid_strip, lines_hit, nlines)
    return res


def label(img, text):
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 270, 230, 284], fill=(0, 0, 0))
    d.text((3, 272), text, fill=(255, 255, 255))
    return np.array(im)


def main(outdir):
    os.makedirs(outdir, exist_ok=True)
    city = MK.planned_city()
    fv = far_variants()
    tops = {k: far_checks(k, v, fv["before"]) for k, v in fv.items()}
    lines = ["far band art: first art row / line  " + "  ".join("%s %d / %d" % (k, t, L.FAR_Y + t) for k, t in tops.items())]
    px = {k: int((v > 0).sum()) for k, v in fv.items()}
    lines.append("far band art pixels (of 13,440): " + "  ".join("%s %d" % (k, v) for k, v in px.items()))
    lines.append("far pens used: " + "  ".join("%s %s" % (k, sorted(set(int(p) for p in np.unique(v)) - {0})) for k, v in fv.items()))
    fv["E"] = np.zeros_like(fv["before"])           # the strict reading, for the measure only: no far skyline at all
    try:
        sys.path.insert(0, os.path.join(here, "..", "..", "tools"))
        import make_world4_disk as MW
        pk = MW.packer()
        raw = {k: len(MW.planar_rows(np.concatenate([v, v], axis=1))) for k, v in fv.items()}
        pkd = {k: len(pk(MW.planar_rows(np.concatenate([v, v], axis=1)))) for k, v in fv.items()} if pk else None
        lines.append("far block raw bytes (the arena counts these): " + "  ".join("%s %d" % kv for kv in raw.items()))
        if pkd:
            lines.append("far block packed bytes (floppy only): " + "  ".join("%s %d" % kv for kv in pkd.items()))
    except Exception as e:                                  # the converter or the packer is not reachable: the numbers are then left out
        lines.append("far block bytes: not measured (%s)" % e)
    for k, v in fv.items():
        res = measure(city, v)
        t_all = sum(r[0] for r in res.values())
        h_all = sum(r[1] for r in res.values())
        s_all = sum(r[2] for r in res.values())
        bt, bh = bandtot[0], bandhid[0]
        lh = sum(r[3] for r in res.values())
        nl = sum(r[4] for r in res.values())
        lines.append("%-6s beam pixels hidden by the far skyline %5.1f %%  (T0 %4.1f  T1 %4.1f  T2 %4.1f), by near strip tiles %4.1f %% (unchanged, correct), beam lines with a far pixel on them %4.1f %%, of the beam inside lines 88-129 %4.1f %%"
                     % (k, 100.0 * h_all / t_all, *(100.0 * res[t][1] / res[t][0] for t in ("T0", "T1", "T2")), 100.0 * s_all / t_all, 100.0 * lh / nl, 100.0 * bh / max(1, bt)))
    # frames: T0 (+T1's beam from the right), T1 (T0's beam coming in from the left), T2
    spec = [("T0", 3150, ("T0",), (-30,)),
            ("T1", 3264, ("T1", "T0"), (-45, 30)),
            ("T2", 2060, ("T2",), (-34,))]
    rows2, rows3 = [], []
    for nm, cam, tw, an in spec:
        pics = {}
        for k in ("before", "A", "B", "A55"):
            img, pl = render(city, fv[k], cam, beams_for(tw, cam, an))
            pics[k] = label(to716(img), "%s  %s   cam %d" % (nm, {"before": "BEFORE (shipped)", "A": "AFTER (A low skyline)", "B": "VARIANT B (horizon line)", "A55": "VARIANT A55 (taller low skyline)"}[k], cam))
        rows2.append(np.concatenate([pics["before"], pics["A"]], axis=1))
        rows3.append(np.concatenate([pics["before"], pics["A55"], pics["A"], pics["B"]], axis=1))
        Image.fromarray(np.concatenate([pics["before"], pics["A"]], axis=1)).save(os.path.join(outdir, "w4opt2-%s-before-after-716x285.png" % nm))
    Image.fromarray(np.concatenate(rows2, axis=0)).save(os.path.join(outdir, "w4opt2-before-after-716x285.png"))
    Image.fromarray(np.concatenate(rows3, axis=0)).save(os.path.join(outdir, "w4opt2-variants-716x285.png"))
    ladder = []
    for k in ("before", "A55", "A", "B", "E"):
        img, pl = render(city, fv[k], 3264, beams_for(("T1", "T0"), 3264, (-45, 30)))
        ladder.append(label(to716(img), "T1  %s" % {"before": "BEFORE (shipped far band)", "A55": "A55 (k 0.55, tops line 107)", "A": "A (k 0.42, tops line 112)", "B": "B (k 0.26, tops line 117)", "E": "E (no far skyline: strict zero, measure only)"}[k]))
    Image.fromarray(np.concatenate(ladder, axis=0)).save(os.path.join(outdir, "w4opt2-ladder-716x285.png"))
    # a scrolled filmstrip of option A across T2 (the far band moves at 1/4: a far building never meets a beam twice the same way), 4 cameras, 716 x 285 each
    cells = []
    for cam, ang in ((1900, -30), (1990, -45), (2080, 25), (2170, 40)):
        img, pl = render(city, fv["A"], cam, beams_for(("T2",), cam, (ang,)))
        cells.append(label(to716(img), "A, T2 scroll, cam %d, beam %+d deg" % (cam, ang)))
    Image.fromarray(np.concatenate([np.concatenate(cells[:2], axis=1), np.concatenate(cells[2:], axis=1)], axis=0)).save(os.path.join(outdir, "w4opt2-scroll-A-T2-716x285.png"))
    # the far ring, three variants, on the haze (2x), 320 px of the ring at offset 0 and 160
    c0 = C.color00(M)
    strips = []
    for k in ("before", "A55", "A", "B"):
        img = np.zeros((42, 320, 3), np.uint8)
        for y in range(42):
            img[y, :] = L.rgb12(c0[L.FAR_Y + y])
        lut = np.array([(0, 0, 0)] + [L.rgb12(c) for c in M["far"]], np.uint8)
        m = fv[k] > 0
        img[m] = lut[fv[k][m]]
        strips.append(np.repeat(np.repeat(img, 2, axis=0), 2, axis=1))
        strips.append(np.zeros((6, 640, 3), np.uint8))
    Image.fromarray(np.concatenate(strips, axis=0)).save(os.path.join(outdir, "w4opt2-ring-x2.png"))
    with open(os.path.join(outdir, "w4opt2-measure.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "out", "opt2")))
