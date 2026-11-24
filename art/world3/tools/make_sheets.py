"""python make_sheets.py [OUTDIR]
  w3-tileset.png / -x3.png        the terrain tile set at true size (top-edge slopes, snow caps, special tiles, fills, ceiling tiles,
                                  a pass, a cliff face, a summit, 3x repeats), in the High Pass palette
  w3-bobs.png / -x3.png           the BOB set against the three mission backdrops
  w3-scroll-<m>.png               12 camera offsets (73 px apart, so no offset is a multiple of 16) of lines 24-255 for each mission
"""
import sys, os
import numpy as np
from PIL import Image
import w3lib as L, w3tiles as T, w3bobs as BO, w3bobs2 as B2, w3compose as C, w3scenes as S

OUT = sys.argv[1] if len(sys.argv) > 1 else L.OUT


def label(img, x, y, s, col=0xFFF):
    L.draw_text(img, x, y, s, [col] * 8, shadow=0x000)


def paste_pens(canvas, pens, x, y, pal, bg=None):
    h, w = pens.shape
    for yy in range(h):
        for xx in range(w):
            p = pens[yy, xx]
            if p and 0 <= y + yy < canvas.shape[0] and 0 <= x + xx < canvas.shape[1]:
                canvas[y + yy, x + xx] = L.rgb12(pal[p - 1])


def tileset():
    M = L.MISSIONS[1]
    W, H = 700, 560
    img = np.zeros((H, W, 3), np.uint8)
    for y in range(H):
        img[y, :] = L.rgb12(0x223) if False else L.rgb12(L.grad12(M["H"], M["V"], H)[y])
    bank = T.build_bank()
    fills = T.build_fills()
    cb = T.build_ceil_bank()
    y = 6
    label(img, 6, y, "TOP-EDGE TILES 16 PX: RISE 4 9 16 28 44 PX = 15-70 DEG", 0x000); y += 12
    x = 6
    base_y = y + 70
    names = []
    for t in bank:
        if t["snow"] or t["name"].find("spike") >= 0 or t["name"].find("notch") >= 0 or t["name"].find("bench") >= 0 or t["name"].find("pines") >= 0:
            continue
        paste_pens(img, t["arr"], x, base_y - t["arr"].shape[0], M["strip"])
        x += 19
    y = base_y + 8
    label(img, 6, y, "SNOW CAPS, SPIRES, NOTCH, BENCHES, PINES", 0x000); y += 12
    base_y = y + 70
    x = 6
    for t in bank:
        if t["snow"] or t["name"].find("spike") >= 0 or t["name"].find("notch") >= 0 or t["name"].find("bench") >= 0 or t["name"].find("pines") >= 0:
            paste_pens(img, t["arr"], x, base_y - t["arr"].shape[0], M["strip"])
            x += 19
    y = base_y + 8
    label(img, 6, y, "FILLS 16X126: L LIT, R SHADE, F FRONT, LR, RL", 0x000); y += 12
    x = 6
    for fam, v, f in fills:
        paste_pens(img, f[:100], x, y, M["strip"])
        x += 19
    # 3x repeats of an L, R and F fill and the flat tile
    x += 14
    for fam in ("L", "R", "F"):
        f = [q for q in fills if q[0] == fam][0][2]
        for k in range(3):
            paste_pens(img, f[:100], x + 16 * k, y, M["strip"])
        x += 52
    f = [q for q in fills if q[0] == "F"][1][2]
    for k in range(3):
        paste_pens(img, f[:100], x + 16 * k, y, M["strip"])
    y += 106
    label(img, 6, y, "CEILING TILES 16X41: CLOUD DECK, ROCK ROOF", 0x000); y += 12
    x = 6
    for t in cb:
        paste_pens(img, t["arr"], x, y, M["ceil"])
        x += 19
    y += 46
    # composed samples: a pass, a cliff face, a snow-capped summit, a ledge
    label(img, 6, y, "SAMPLES: PASS, CLIFF FACE, SUMMIT, LEDGE", 0x000); y += 12
    samples = [("pass", (0, 150), [(0, 150), (32, 160), (64, 188), (96, 200), (130, 200), (160, 188), (192, 158), (224, 150)], {}),
               ("cliff", (0, 0), [(0, 190), (30, 190), (46, 146), (110, 146)], {}),
               ("summit", (0, 0), [(0, 200), (40, 170), (80, 146), (100, 142), (120, 148), (160, 190), (200, 204)], {}),
               ("ledge", (0, 0), [(0, 200), (40, 170), (60, 168), (100, 168), (110, 144), (150, 140)], {})]
    x = 6
    for nm, _, pts, forced in samples:
        n = 10
        pts = [(int(px * 0.7), py) for px, py in pts]
        ter = C.Terrain(M, pts, {3: "snow-bench", 4: "snow-bench"} if nm == "ledge" else {}, ncols=n, seed=40 + len(nm))
        ys = ter.strip
        h = 70
        top = int(min(ter.top)) - L.STRIP_Y
        piece = ys[max(0, top - 4):max(0, top - 4) + h, :]
        for r in range(piece.shape[0]):
            row = piece[r]
            for cx in range(piece.shape[1]):
                if row[cx]:
                    img[y + r, x + cx] = L.rgb12(M["strip"][row[cx] - 1])
        x += n * 16 + 8
    return img[:y + 78]


def bobs():
    W = 640
    rows = []
    items = [("PAD 48", BO.pad(48)), ("PAD 64", BO.pad(64)), ("PAD 96", BO.pad(96)),
             ("LODGE", BO.lodge(False)), ("LODGE OPEN", BO.lodge(True)), ("LODGE SHOT", B2.lodge_shot()),
             ("BURN", B2.lodge_burn(0)),
             ("PORTAL", B2.portal2()), ("NEST IDLE", BO.aa_nest(0)), ("NEST TELL", BO.aa_nest(1)), ("NEST FIRE", BO.aa_nest(2)),
             ("HELI R", B2.enemy_heli(0)), ("HELI R1", B2.enemy_heli(1)), ("HELI TELL", B2.enemy_heli(1, True)), ("HELI HIT", B2.enemy_heli_hit(0)),
             ("HELI L", B2.enemy_heli(0, facing="left")), ("HELI L HIT", B2.enemy_heli_hit(0, "left")),
             ("RADAR", BO.shared("radar")[0]), ("WINDSOCK", BO.shared("windsock")[1]),
             ("FLAG 0", B2.cairn_flag(0)), ("FLAG 1", B2.cairn_flag(1)),
             ("ROPE", B2.winch("winch_rope")[0]), ("LADDER", B2.winch("winch_rope")[1]), ("HOOK", B2.winch("winch_hook")[0]),
             ("CLIMB", B2.winch("man_climb")[0])]
    img = np.zeros((6 * 76 + 10, W, 3), np.uint8)
    for i, M in enumerate(L.MISSIONS):
        pass
    # three backdrops side by side strips
    bw = W // 3
    for k, M in enumerate(L.MISSIONS):
        g = L.grad12(M["H"], M["V"], img.shape[0])
        for y in range(img.shape[0]):
            img[y, k * bw:(k + 1) * bw] = L.rgb12(g[y])
    x, y, rowh = 4, 6, 0
    for nm, p in items:
        h, w = p.shape
        if x + w + 4 > bw:
            x = 4; y += rowh + 10; rowh = 0
        for k in range(3):
            rgba = BO.rgba_from_pens(p)
            for yy in range(h):
                for xx in range(w):
                    if p[yy, xx]:
                        img[y + yy, k * bw + x + xx] = rgba[yy, xx, :3]
        label(img, x, y + h + 1, nm[:int(w / 6) + 2] if w > 20 else nm[:4], 0x000)
        x += max(w, 36) + 6
        rowh = max(rowh, h)
    ch = BO.chopper(False)
    return img[:y + rowh + 20]


def scroll(mi):
    sc = S.build(mi)
    cams = [73 * i for i in range(12)]
    tiles = []
    for cam in cams:
        img, tag = C.compose(sc["M"], cam, sc["terrain"], sc["ceiling"], sc["far"], sc["objects"], sc["chopper"], hud_text=False,
                             flakes_n=sc["flakes"])
        tiles.append(img[40:256])
    cols = 2
    rows = (len(tiles) + 1) // 2
    w, h = 320, 216
    sheet = np.full((rows * (h + 12), cols * (w + 6), 3), 24, np.uint8)
    for i, t in enumerate(tiles):
        r, c = divmod(i, cols)
        sheet[r * (h + 12) + 12:r * (h + 12) + 12 + h, c * (w + 6):c * (w + 6) + w] = t
        label(sheet, c * (w + 6) + 2, r * (h + 12) + 2, "CAMERA %d" % cams[i], 0xFFF)
    return sheet


if __name__ == "__main__":
    Image.fromarray(tileset(), "RGB").save(os.path.join(OUT, "w3-tileset.png"))
    L.zoom(Image.open(os.path.join(OUT, "w3-tileset.png")), 3).save(os.path.join(OUT, "w3-tileset-x3.png"))
    Image.fromarray(bobs(), "RGB").save(os.path.join(OUT, "w3-bobs.png"))
    L.zoom(Image.open(os.path.join(OUT, "w3-bobs.png")), 3).save(os.path.join(OUT, "w3-bobs-x3.png"))
    for mi, nm in enumerate(["m7-foothills", "m8-high-pass", "m9-cliff-ledges"]):
        Image.fromarray(scroll(mi), "RGB").save(os.path.join(OUT, "w3-scroll-%s.png" % nm))
    print("sheets ok")
