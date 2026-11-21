"""The three mock-up scenes and their long maps (1280 px each, used for the scrolled proof strips)."""
import numpy as np
import w3lib as L, w3tiles as T, w3compose as C

M7, M8, M9 = L.MISSIONS


def _walk(seed, n, lo, hi, start=1):
    """a random walk of deck classes (steps of 0/+-1, so every joint has a tile); long runs of one class are cut"""
    out = []
    c = start
    run = 0
    for i in range(n):
        r = L.hash01(seed, i, 3)
        if r < 0.38 or run > 5:
            c = max(lo, c - 1) if (L.hash01(seed, i, 4) < 0.5 or c == hi) and c > lo else min(hi, c + 1)
            run = 0
        else:
            run += 1
        out.append(c)
    return out


def build(mi, with_far=True):
    """-> dict(M, terrain, ceiling, far, objects, chopper, flakes)"""
    M = L.MISSIONS[mi]
    far = C.far_band(M, "far_a_1.png") if with_far else None
    if mi == 0:
        pts = [(0, 168), (16, 150), (30, 140), (46, 142), (62, 162), (78, 170), (94, 170), (110, 196), (136, 212), (144, 214),
               (208, 214), (224, 206), (236, 192), (246, 188), (296, 188), (310, 172), (330, 150), (348, 140), (370, 146),
               (400, 170), (430, 196), (470, 210), (520, 218), (560, 200), (600, 178), (640, 168), (680, 180), (720, 206),
               (760, 216), (800, 214), (840, 196), (880, 176), (920, 150), (950, 142), (990, 150), (1030, 180), (1080, 208),
               (1140, 216), (1200, 204), (1280, 190)]
        forced = {5: "rock-flat", 6: "rock-flat", 9: "rock-bench", 10: "rock-bench", 11: "rock-bench", 12: "rock-bench",
                  15: "rock-bench", 16: "rock-bench", 17: "rock-bench", 18: "rock-bench"}
        ter = C.Terrain(M, pts, forced, ncols=80, seed=11, pines=True)
        ceil = None
        objects = [dict(kind="pad", x=144, w=64), dict(kind="nest", x=81, frame=0), dict(kind="lodge", x=246)]
        chopper = (160, 128, False)
        fl = 0
    elif mi == 1:
        pts = [(0, 190), (24, 186), (96, 184), (120, 178), (150, 182), (176, 184), (200, 184), (208, 184), (224, 140), (260, 140),
               (290, 150), (330, 176), (380, 188), (440, 184), (500, 176), (560, 170), (600, 160), (640, 152), (690, 150),
               (740, 170), (790, 186), (850, 190), (900, 186), (960, 176), (1020, 160), (1060, 148), (1100, 146), (1140, 160),
               (1200, 184), (1280, 188)]
        forced = {2: "snow-bench", 3: "snow-bench", 4: "snow-bench", 5: "snow-bench", 14: "snow-flat", 15: "snow-flat",
                  16: "snow-flat"}
        ter = C.Terrain(M, pts, forced, ncols=80, seed=21)
        ceil = C.Ceiling([0, 0, 0, 1, 1, 2, 3, 3, 3, 2, 1] + _walk(5, 70, 0, 3), rock_from=10, rock_to=34, ncols=80)
        objects = [dict(kind="pad", x=32, w=64), dict(kind="windsock", x=102, frame=0),
                   dict(kind="portal", x=162), dict(kind="nest", x=240, frame=0)]
        chopper = (112, 100, False)
        fl = 0
    else:
        pts = [(0, 232), (20, 226), (60, 206), (90, 190), (100, 180), (148, 178), (150, 160), (166, 142), (180, 138), (196, 142),
               (214, 168), (232, 178), (264, 178), (280, 200), (300, 226), (330, 232), (380, 226), (430, 214), (480, 196),
               (520, 176), (560, 160), (600, 150), (640, 148), (680, 160), (720, 184), (760, 206), (820, 226), (900, 232),
               (960, 220), (1020, 200), (1080, 176), (1130, 160), (1180, 150), (1230, 170), (1280, 200)]
        forced = {6: "snow-bench", 7: "snow-bench", 8: "snow-bench", 9: "snow-bench", 14: "snow-flat", 15: "snow-flat",
                  16: "snow-flat"}
        ter = C.Terrain(M, pts, forced, ncols=80, seed=31)
        ceil = C.Ceiling([0, 0, 1, 2, 2, 1, 0, 0, 0, 1, 2, 3, 2, 1, 0, 0] + _walk(9, 65, 0, 3, start=0), ncols=80)
        objects = [dict(kind="people", x=104), dict(kind="flag", x=150), dict(kind="nest", x=240, frame=1),
                   dict(kind="heli", x=236, y=88, tell=True),
                   dict(kind="rope", x=108, y0=146, y1=168)]
        chopper = (92, 126, False)
        fl = 75
    return dict(M=M, terrain=ter, ceiling=ceil, far=far, objects=objects, chopper=chopper, flakes=fl)


def frame(sc, cam=0, **kw):
    return C.compose(sc["M"], cam, sc["terrain"], sc["ceiling"], sc["far"], sc["objects"],
                     sc["chopper"], flakes_n=sc["flakes"], **kw)
