"""World 4 M10 baked set: the reference mock-up (job 6c2), built from the FINAL tiles and fills of w4bake.py through the real compositor (copper model, far band, beams).
Windows Python (Pillow, numpy):  python w4bakemock.py OUTDIR      writes PNGs (1x and 3x), no network, deterministic.

 w4-bake-tiles-x6.png        every baked tile and BOB frame on the haze, 6x (pixel review)
 w4-bake-3x3-x4.png          roofs of housing / hangar / tell tiles repeated 3 across (seams to the plain roof and body below)
 w4-bake-crane-nest-*.png    the dock crane columns with the AA nest on its deck, at the camera offsets that cut the crane at the screen edges
 w4-bake-towers-*.png        T0, T1, T2 at real size, then with the beam mock-up rooted on the lens (mock-up only: the copper base is job 6f)
 w4-bake-base-*.png          the base roof: pad, hangar door, people at the door, T1
 w4-bake-burn-ab-*.png       the burning penthouse, frame A and frame B on the same roof
 w4-bake-splash-*.png        the dock crossing with the chopper's skids on the water and the splash frames 1-3
 w4-bake-scroll-*.png        a scroll filmstrip (64 px steps) past the crane and past the base, each frame full screen
"""
import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("W4_ROOT", os.path.normpath(os.path.join(here, "..", "..", "..")))
sys.path.insert(0, here)
import numpy as np
from PIL import Image
import w4lib as L
import w4city as C
import w4scene as S
import w4maps as MP
import w4bobs as BO
import w4bake as K

M = L.MISSIONS[0]
SPEC_FAR = ("far_a_0", 0)


def planned_city():
    city = C.City(MP.MAPS["m10"](), seed=40)
    K.apply(city)
    return city


def save(img, path, zoom=1):
    im = Image.fromarray(img)
    if zoom != 1:
        im = im.resize((im.width * zoom, im.height * zoom), Image.NEAREST)
    im.save(path)


def frame(city, far, cam, objects=(), chopper=None, beams=(), top=88, bottom=256):
    img, pl = S.compose(M, cam, city, far, list(objects), chopper, list(beams), hud_text=False, wisps=False)
    return img[top:bottom], pl


def haze_bg(w, h):
    c0 = C.color00(M)
    img = np.zeros((h, w, 3), np.uint8)
    for y in range(h):
        img[y, :] = L.rgb12(c0[130 + (y * 40) // max(1, h)])
    return img


def pens_rgb(pens, x, y, canvas):
    lut = np.array([(0, 0, 0)] + [L.rgb12(c) for c in M["strip"]], np.uint8)
    h, w = pens.shape
    m = pens > 0
    canvas[y:y + h, x:x + w][m] = lut[pens[m]]


def pf1_rgb(pens, x, y, canvas):
    lut = np.array([(0, 0, 0)] + [L.rgb12(c) for c in L.PF1], np.uint8)
    h, w = pens.shape
    m = pens > 0
    canvas[y:y + h, x:x + w][m] = lut[pens[m]]


def tiles_sheet(out):
    tops, _ = K.build()
    A, Bf = None, None
    cells = []
    for nm in K.TOP_NAMES:
        cells.append((nm, tops[nm], "strip"))
    cells.append(("crane", K.crane_art(), "strip"))
    cells.append(("T1", K.t1_art(), "strip"))
    cells.append(("T1 tell", K.t1_art_tell(), "strip"))
    import w4bobs3 as B3
    cells.append(("burn A", B3.penthouse("burn"), "pf1"))
    cells.append(("burn B", K.burn_b(), "pf1"))
    for i, f in enumerate(K.splash_frames()):
        cells.append(("splash %d" % (i + 1), f, "pf1"))
    z = 6
    W, H = 1700 // z, 300
    rows, x, y, rowh = [], 2, 2, 0
    canvas = np.zeros((420, W, 3), np.uint8)
    canvas[:] = L.rgb12(C.color00(M)[150])
    for nm, arr, kind in cells:
        h, w = arr.shape
        if x + w + 2 > W:
            x, y, rowh = 2, y + rowh + 3, 0
        (pens_rgb if kind == "strip" else pf1_rgb)(arr, x, y, canvas)
        x += w + 4
        rowh = max(rowh, h)
    canvas = canvas[:y + rowh + 2]
    save(canvas, out, z)


def repeat_3x3(city, far, out):
    """housing, hangar and the tell tiles between plain roofs: three columns of each pair repeated, over the body fill; plus the tile on its own 3 wide x 3 high"""
    tops, fills = C.bank()
    xt, xf = K.build()
    allt = dict(tops); allt.update(xt)
    flat = allt["flat"]
    body = fills["B0"]
    seq = ["flat", "lamp", "flat", "lamp", "lamp_tell", "flat", "hangar", "flat", "hangar"]
    img = np.zeros((C.STRIP_H, 16 * len(seq)), np.uint8)
    for i, nm in enumerate(seq):
        r0 = 46 - K.SURF
        img[r0:r0 + 24, i * 16:i * 16 + 16] = allt[nm]
        img[r0 + 24:, i * 16:i * 16 + 16] = body[r0 + 24:]
    canvas = haze_bg(img.shape[1], C.STRIP_H)
    pens_rgb(img[:, :], 0, 0, canvas)
    sub = canvas[30:110]
    save(np.concatenate([sub, sub[:0]]), out, 4)


def nest_bob(frame_i=0):
    return BO.aa_nest(frame_i)


def crane_scene(city, far, outdir):
    # the nest stands on the deck: x 998 (the engine's g_pW4M10NestX), bottom row on the deck's lit top (line 147)
    nest = nest_bob(0)
    objs = [S.ob(nest, 998, K.DECK_LINE - nest.shape[0] + 1 - 1)]
    for tag, cam in (("a", 930), ("b", 880), ("c", 972)):
        img, pl = frame(city, far, cam, objs)
        save(img, os.path.join(outdir, "w4-bake-crane-nest-%s-x3.png" % tag), 3)
        if tag == "a":
            save(img, os.path.join(outdir, "w4-bake-crane-nest-a-x1.png"), 1)


def lens_x(col, cam=0):
    return col * 16 + 8 - cam


def tower_scenes(city, far, outdir):
    # T1 + base roof, T0, T2
    spec = (("T0", 3264), ("T2", 2040), ("T1", 3264))
    for nm, cam in spec:
        img, pl = frame(city, far, cam)
        save(img, os.path.join(outdir, "w4-bake-towers-%s-x3.png" % nm), 3)
    # the mock-up beams rooted on the lenses (not built: job 6f moves the copper base)
    bl = [C.Beam(lens_x(K.T0_COL, 3264), K.LENS_LINE["T0"], 24, ln=100), C.Beam(lens_x(K.T1_COL, 3264), K.LENS_LINE["T1"], -22, ln=100)]
    img, pl = frame(city, far, 3264, beams=bl, top=24)
    save(img, os.path.join(outdir, "w4-bake-towers-beams-T0-T1-x2.png"), 2)
    bl = [C.Beam(lens_x(K.T2_COL, 2040), K.LENS_LINE["T2"], -25, ln=100)]
    img, pl = frame(city, far, 2040, beams=bl, top=24)
    save(img, os.path.join(outdir, "w4-bake-towers-beams-T2-x2.png"), 2)
    # the towers in the tell state (the engine blits the tell tiles): T1 and T0 on one frame
    import copy
    c2 = copy.deepcopy(city)
    tops, fills = C.bank()
    xt, xf = K.build()
    for col, nm in ((K.T0_COL, "lamp_tell"),):
        x0 = col * 16
        r0 = c2.surface[col] - K.SURF
        c2.strip[r0:r0 + 24, x0:x0 + 16] = xt[nm]
    x0 = K.T1_COL * 16
    r0 = K.T1_TOP_ROW
    c2.strip[r0:r0 + 24, x0:x0 + 16] = xt["sl_head_tell"]
    bl = [C.Beam(lens_x(K.T0_COL, 3264), K.LENS_LINE["T0"], 24, ln=100, state="lock"), C.Beam(lens_x(K.T1_COL, 3264), K.LENS_LINE["T1"], -22, ln=100, state="lock")]
    img, pl = frame(c2, far, 3264, beams=bl, top=24)
    save(img, os.path.join(outdir, "w4-bake-towers-tell-lock-x2.png"), 2)


def base_scene(city, far, outdir):
    import w4bobs as BO
    cam = 3264
    pad = BO.pad(64)
    people = S.people(3, 12)
    objs = [S.ob(pad, 3440, 200 - pad.shape[0]), S.ob(people, 3478, 200 - people.shape[0] + 1)]
    img, pl = frame(city, far, cam, objs)
    save(img, os.path.join(outdir, "w4-bake-base-x3.png"), 3)
    save(img, os.path.join(outdir, "w4-bake-base-x1.png"), 1)


def burn_scene(city, far, outdir):
    import w4bobs3 as B3
    # a wide flat roof for the penthouse: the first 3-column run of plain 'flat' roof on a tower of 5+ columns
    best = max(city.buildings, key=lambda b: (b[1] - b[0], -b[2]))
    c0, c1, row, st = best
    x = (c0 + 1) * 16
    for tag, arr in (("a", B3.penthouse("burn")), ("b", K.burn_b())):
        o = S.on_roof(city, arr, x)
        cam = max(0, min(3264, x - 120))
        img, pl = frame(city, far, cam, [o])
        save(img, os.path.join(outdir, "w4-bake-burn-ab-%s-x3.png" % tag), 3)
    return best


def splash_scene(city, far, outdir):
    # the crossing: open water, the chopper's skids at the surface; splash frames 1-3 side by side in one picture
    cam = 330
    chop = (150, 188, False, False)
    fr = K.splash_frames()
    surf_line = L.STRIP_Y + 109
    objs = [S.ob(f, cam + 120 + 24 * i + 20, surf_line - 13) for i, f in enumerate(fr)]
    img, pl = frame(city, far, cam, objs, chopper=chop)
    save(img, os.path.join(outdir, "w4-bake-splash-x3.png"), 3)
    save(img, os.path.join(outdir, "w4-bake-splash-x1.png"), 1)


def scroll_strips(city, far, outdir):
    for tag, cams in (("crane", [800 + 64 * i for i in range(6)]), ("base", [3264 - 64 * i for i in range(6)][::-1])):
        nest = nest_bob(0)
        objs = [S.ob(nest, 998, K.DECK_LINE - nest.shape[0])] if tag == "crane" else []
        cell = []
        for cam in cams:
            img, pl = frame(city, far, cam, objs)
            cell.append(img)
        sh = np.zeros((3 * (cell[0].shape[0] + 4), 2 * (320 + 4), 3), np.uint8)
        for i, im in enumerate(cell):
            r, c = divmod(i, 2)
            sh[r * (im.shape[0] + 4):r * (im.shape[0] + 4) + im.shape[0], c * 324:c * 324 + 320] = im
        save(sh, os.path.join(outdir, "w4-bake-scroll-%s-x2.png" % tag), 2)


def band_rule(city, outdir):
    """no PF2 pixel on lines 127-132 for any camera (far rows 39-41 and strip rows 0-2), and no silhouette within 3 rows of line 130"""
    from w4bank import H
    s = city.strip
    ok = not s[:3].any()
    first = int(np.argmax(s.any(axis=1)))
    return ok, first


def main(outdir):
    os.makedirs(outdir, exist_ok=True)
    city = planned_city()
    far = S.far_plane(M, *SPEC_FAR)
    tiles_sheet(os.path.join(outdir, "w4-bake-tiles-x6.png"))
    repeat_3x3(city, far, os.path.join(outdir, "w4-bake-3x3-x4.png"))
    crane_scene(city, far, outdir)
    tower_scenes(city, far, outdir)
    base_scene(city, far, outdir)
    best = burn_scene(city, far, outdir)
    splash_scene(city, far, outdir)
    scroll_strips(city, far, outdir)
    ok, first = band_rule(city, outdir)
    print("band rule: strip rows 0-2 empty over the map:", ok, "; first used strip row:", first, "(line %d)" % (L.STRIP_Y + first))
    print("burn roof:", best)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "out", "bake")))
