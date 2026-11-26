"""python make_scenes.py [OUTDIR]: the hero mock-ups (1x and x3), the cards, the district transitions and the full M10 map strip."""
import sys, os
import numpy as np
from PIL import Image
import w4lib as L, w4city as C, w4scene as S, w4scenes as SC, w4maps as MP

OUT = sys.argv[1] if len(sys.argv) > 1 else L.OUT


def save(img, name):
    im = Image.fromarray(img)
    im.save(os.path.join(OUT, name + ".png"))
    L.zoom(im, 3).save(os.path.join(OUT, name + "-x3.png"))


def main():
    save(SC.scene_a(0)[0], "w4-m10-lit-gauntlet")
    save(SC.scene_b(0)[0], "w4-m11-rooftop-pad-winch")
    save(SC.scene_c(60)[0], "w4-m12-finale-arena")
    save(SC.scene_d(20)[0], "w4-m10-water-crossing")
    save(SC.card(L.M10, 10, "NIGHT DOCKS", "64 HELD ON 4 ROOFS AND DOCKS", "SEARCHLIGHTS CALL IN FIRE"), "w4-card-m10")
    save(SC.card(L.M11, 11, "BURNING BLOCK", "32 IN 2 ROOFS, 32 ON 4 LEDGES", "FIRES BURN, HELICOPTERS HUNT"), "w4-card-m11")
    save(SC.card(L.M12, 12, "LAST LIGHT", "64 AT THE HQ ROOF, 2 TRIPS", "THE GUNSHIP HOLDS THE ROOF"), "w4-card-m12")
    # transitions in the M10 long map: harbour -> quay -> docks, docks -> city
    M = L.M10
    city = C.City(MP.map_m10(), seed=40)
    far = S.far_plane(M, "far_a_0", 0)
    firsts = {}
    for c in range(city.ncols):
        firsts.setdefault(city.kind[c], c)
    t1 = max(0, firsts["quay"] * 16 - 120)
    t2 = max(0, firsts["tower"] * 16 - 200)
    crops = []
    for cam in (t1, t2):
        img, pl = S.compose(M, cam, city, far, [], (150, 120, False, False), [], hud_text=False)
        crops.append(img[100:256])
    strip = np.concatenate([crops[0], np.zeros((4, 320, 3), np.uint8), crops[1]], axis=0)
    save(strip, "w4-m10-district-transitions")
    # the full map, strip layer + far band, no HUD, at 1x
    W = city.width
    full = np.zeros((232, W, 3), np.uint8)
    for x0 in range(0, W, 320):
        cam = min(x0, W - 320)
        img, pl = S.compose(M, cam, city, far, [], None, [], hud_text=False)
        full[:, cam:cam + 320] = img[24:256]
    Image.fromarray(full).save(os.path.join(OUT, "w4-m10-fullmap.png"))
    print("scenes ok", firsts)


main()
